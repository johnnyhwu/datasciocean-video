"""TeachQuiz 理解度閘門（YT-P1-5，構想來自 Code2Video）：分鏡審時驗「沒讀論文的人，看完真的懂機制嗎」。

流程與派工見 write-script「TeachQuiz 理解度閘門」。題目放 videos/<id>/teachquiz/quiz.json，格式見 .agents/agents/quiz-maker.md。

用法（衍生 Short 都加 --short 1 或 2）：
  uv run python lib/checks/teachquiz.py check <影片 ID>    檢查題目格式、來源主張
  uv run python lib/checks/teachquiz.py pack  <影片 ID>    產生作答素材 out/<id>/teachquiz/baseline/、watched/（不含評分點）
  uv run python lib/checks/teachquiz.py blind <影片 ID>    把 answers/baseline.json、answers/watched.json 匿名成 grading/sheet.json
  uv run python lib/checks/teachquiz.py score <影片 ID>    讀 grading/grades.json 計分 → videos/<id>/teachquiz/result.json

計分：每題分數＝命中的評分點 ÷ 評分點數；正確率＝5 題平均。評分要附答案原文；看後組的答案要附有效的句 id，
沒附就算 0 分（那是作答員自己的常識，不是影片教會的）。
通過：看後 ≥ 80%，而且比對照組高 ≥ 30 pp。對照組 > 70% 時差距不可能到 30 pp，判「題目無效」，重出題，不是改腳本。
結束碼 0＝通過，1＝不通過或題目無效。state.py 進入「旁白」前會呼叫 gate() 檢查。
"""
import argparse
import hashlib
import json
import random
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from paths import ROOT, SHORT_DIRS  # noqa: E402

N_Q, PASS_AFTER, PASS_GAP = 5, 0.80, 0.30
KINDS = ("因果", "步驟", "條件", "預測", "比較")
EPS = 1e-9


def sha(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def sentences(spec):
    return [s for sc in spec.get("scenes") or spec.get("segments") or [] for s in sc["sentences"]]


def script_sha(spec):
    """只算觀眾看得到、聽得到的內容；改發音（say）、留白（hold）不會讓結果過期。"""
    return sha([[s["id"], s.get("display", ""), s.get("visual", ""), s.get("screen", [])] for s in sentences(spec)])


def squash(t):
    return re.sub(r"\s+", "", t)


def check_quiz(quiz, lookup, allowed=None):
    """回傳問題清單（空的＝通過）。lookup(卡, 主張) 回傳主張 dict，查不到丟例外；allowed 是可引用的卡。"""
    bad, qs = [], quiz.get("questions", [])
    if len(qs) != N_Q:
        bad.append(f"要剛好 {N_Q} 題，現在 {len(qs)} 題")
    if len({q.get("id") for q in qs}) != len(qs) or len({squash(q.get("q", "")) for q in qs}) != len(qs):
        bad.append("題目 id 或題幹重複")
    for q in qs:
        n = q.get("id") or "（沒有 id）"
        if not q.get("id") or not q.get("q", "").strip():
            bad.append(f"{n}：缺 id 或題幹")
        if q.get("kind") not in KINDS:
            bad.append(f"{n}：kind 要是 {'／'.join(KINDS)}（只考機制，不考背數字）")
        pts = q.get("rubric", [])
        if not 2 <= len(pts) <= 4 or len({p.get("id") for p in pts}) != len(pts):
            bad.append(f"{n}：評分點要 2～4 個，id 不重複")
        for p in pts:
            t = squash(p.get("point", ""))
            if len(re.findall(r"[^\W\d_]", t)) < 4:
                bad.append(f"{n}/{p.get('id')}：評分點太短或只是數字，要寫出機制")
            elif t in squash(q.get("q", "")):
                bad.append(f"{n}/{p.get('id')}：題幹直接寫出了答案")
            cid, _, clid = p.get("ref", "").partition("#")
            if allowed is not None and cid not in allowed:
                bad.append(f"{n}/{p.get('id')}：{cid or '（空）'} 不是這支影片的來源卡")
                continue
            try:
                st = lookup(cid, clid).get("status")
            except Exception:
                bad.append(f"{n}/{p.get('id')}：找不到主張 {p.get('ref')!r}")
                continue
            if st not in ("normal", "author_confirmed"):
                bad.append(f"{n}/{p.get('id')}：主張 {p['ref']} 是 {st}，不可用")
    return bad


def check_answers(quiz, ans, who):
    got = ans.get("answers", {})
    want = [q["id"] for q in quiz["questions"]]
    if sorted(got) != sorted(want) or not all(isinstance(v, dict) and str(v.get("a", "")).strip() for v in got.values()):
        raise ValueError(f"{who} 的答案要剛好包含 {'、'.join(want)}，每題都要有 a（不會就寫「不知道」）")


def make_sheet(quiz, baseline, watched, rng):
    """把兩組答案匿名成 X／Y。不帶 cites，評分員看不出哪一組看過影片。回傳 (sheet, key)。"""
    check_answers(quiz, baseline, "baseline")
    check_answers(quiz, watched, "watched")
    names = ["X", "Y"]
    rng.shuffle(names)
    key = dict(zip(names, ("baseline", "watched")))
    src = {"baseline": baseline, "watched": watched}
    sheet = {"questions": [{"id": q["id"], "q": q["q"], "rubric": [{"id": p["id"], "point": p["point"]} for p in q["rubric"]]}
                           for q in quiz["questions"]],
             "answers": {n: {q["id"]: src[key[n]]["answers"][q["id"]]["a"] for q in quiz["questions"]} for n in ("X", "Y")}}
    return sheet, key


def grade(quiz, sheet, key, grades, watched, sent_ids):
    """回傳每組每題的分數、漏掉的評分點與總判定。評分缺漏，或引文不在答案裡，丟 ValueError（要重新評分）。"""
    out, uncited = {}, []
    for n in ("X", "Y"):
        who, per = key[n], {}
        for q in quiz["questions"]:
            hits, miss = 0, []
            for p in q["rubric"]:
                g = grades.get(n, {}).get(q["id"], {}).get(p["id"])
                if not isinstance(g, dict) or not isinstance(g.get("hit"), bool):
                    raise ValueError(f"評分不完整：{n}/{q['id']}/{p['id']}")
                if g["hit"]:
                    quote = squash(str(g.get("quote", "")))
                    if len(quote) < 2 or quote not in squash(sheet["answers"][n][q["id"]]):
                        raise ValueError(f"評分無效：{n}/{q['id']}/{p['id']} 的引文不在答案原文裡")
                    hits += 1
                else:
                    miss.append(p["id"])
            if who == "watched":
                cites = watched["answers"][q["id"]].get("cites") or []
                if hits and not set(map(str, cites)) & set(sent_ids):
                    uncited.append(q["id"])
                    hits, miss = 0, [p["id"] for p in q["rubric"]]
            per[q["id"]] = {"score": round(hits / len(q["rubric"]), 3), "missed": miss}
            per[q["id"]]["_s"] = hits / len(q["rubric"])
        out[who] = {"rate": sum(x.pop("_s") for x in per.values()) / len(per), "questions": per}
    b, w = out["baseline"]["rate"], out["watched"]["rate"]
    verdict = ("invalid_quiz" if b > 1 - PASS_GAP + EPS
               else "pass" if w >= PASS_AFTER - EPS and w - b >= PASS_GAP - EPS else "fail")
    return {"verdict": verdict, "baseline": round(b, 3), "watched": round(w, 3), "gap": round(w - b, 3),
            "uncited": uncited, "detail": {k: v["questions"] for k, v in out.items()}}


class Paths:
    def __init__(self, vid, short=None, root=ROOT):
        self.v, self.o = root / "videos" / vid, root / "out" / vid
        self.state = self.v / "state.json"
        self.short = bool(short)
        if short:
            self.v, self.o = self.v / SHORT_DIRS[short], self.o / SHORT_DIRS[short]
        self.board = self.o / "board"
        self.script, self.quiz, self.result = self.v / "script.json", self.v / "teachquiz/quiz.json", self.v / "teachquiz/result.json"
        self.work = self.o / "teachquiz"


def read(p):
    if not p.exists():
        raise ValueError(f"缺 {p}")
    return json.loads(p.read_text())


def write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")


def pack(P, quiz, spec):
    """作答素材。題目沒換就保留 baseline 的答案（對照組沒看影片，改腳本不影響它）。"""
    stamp = P.work / "pack.json"
    old = json.loads(stamp.read_text()) if stamp.exists() else {}
    qmd = "# 題目\n\n" + "".join(f"- {q['id']}：{q['q']}\n" for q in quiz["questions"])
    sheets = sorted(P.board.glob("sheet-*.png"))
    if not sheets and not P.short:
        raise ValueError(f"沒有分鏡 {P.board}/sheet-*.png：先渲染 board.py 並跑 lib/checks/board.py")
    for d in ("baseline", "watched", "grading"):
        shutil.rmtree(P.work / d, ignore_errors=True)
    for d in ("baseline", "watched"):
        (P.work / d).mkdir(parents=True)
        (P.work / d / "questions.md").write_text(qmd)
    rows = "".join(f"| {s['id']} | {s.get('display', '')} | {s.get('visual', '')} | {'、'.join(map(str, s.get('screen', [])))} |\n"
                   for s in sentences(spec))
    (P.work / "watched/script.md").write_text("# 腳本（照播放順序）\n\n| 句 id | 旁白 | 畫面上發生的事 | 畫面上的字 |\n|---|---|---|---|\n" + rows)
    for f in sheets:
        (P.work / "watched/board").mkdir(exist_ok=True)
        shutil.copy(f, P.work / "watched/board" / f.name)
    (P.work / "answers").mkdir(exist_ok=True)
    (P.work / "answers/watched.json").unlink(missing_ok=True)
    keep = old.get("quiz") == sha(quiz) and (P.work / "answers/baseline.json").exists()
    if not keep:
        (P.work / "answers/baseline.json").unlink(missing_ok=True)
    write(stamp, {"quiz": sha(quiz), "script": script_sha(spec)})
    return keep


def fresh(P, quiz, spec):
    if read(P.work / "pack.json") != {"quiz": sha(quiz), "script": script_sha(spec)}:
        raise ValueError("題目或腳本在 pack 之後改過：重跑 pack，並派新的作答員")


def gate(vid, root=ROOT):
    """長片能不能進「旁白」。可以回 None，不行回原因。"""
    P = Paths(vid, root=root)
    if not P.result.exists():
        return "還沒跑 TeachQuiz 理解度閘門（write-script「TeachQuiz 理解度閘門」）"
    r = read(P.result)
    if r.get("verdict") != "pass":
        return f"TeachQuiz 沒通過（看後 {r.get('watched', 0):.0%}、對照 {r.get('baseline', 0):.0%}）"
    if not P.quiz.exists() or r.get("quiz") != sha(read(P.quiz)) or r.get("script") != script_sha(read(P.script)):
        return "TeachQuiz 的結果過期：通過之後又改了旁白、畫面或題目，重跑 pack → 作答 → 評分"
    return None


def main():
    import cards
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "pack", "blind", "score"])
    ap.add_argument("vid")
    ap.add_argument("--short", type=int, choices=sorted(SHORT_DIRS))
    a = ap.parse_args()
    P = Paths(a.vid, a.short)
    quiz, spec = read(P.quiz), read(P.script)
    if a.cmd in ("check", "pack"):
        if not (cards.WIKI / "concepts").is_dir():
            raise ValueError("concept-wiki 是空的：先照 docs/setup.md「Worktree」更新 submodule")
        bad = check_quiz(quiz, cards.claim, read(P.state)["cards"])
        if bad:
            raise ValueError("題目不合格：\n" + "\n".join(f"  - {b}" for b in bad))
        print(f"題目 OK：{N_Q} 題")
    if a.cmd == "pack":
        keep = pack(P, quiz, spec)
        print(f"→ {P.work}\n  看後組：派全新的 quiz-taker，只給 watched/"
              + ("\n  對照組：題目沒換，沿用上一輪的答案" if keep else "\n  對照組：派另一位全新的 quiz-taker，只給 baseline/"))
    if a.cmd == "blind":
        fresh(P, quiz, spec)
        sheet, key = make_sheet(quiz, read(P.work / "answers/baseline.json"), read(P.work / "answers/watched.json"), random.SystemRandom())
        (P.work / "grading/grades.json").unlink(missing_ok=True)
        write(P.work / "grading/sheet.json", sheet)
        write(P.work / "key.json", key)
        print(f"→ {P.work / 'grading/sheet.json'}：派全新的 quiz-grader，不要給 key.json")
    if a.cmd == "score":
        fresh(P, quiz, spec)
        sheet, key, watched = read(P.work / "grading/sheet.json"), read(P.work / "key.json"), read(P.work / "answers/watched.json")
        base = read(P.work / "answers/baseline.json")
        for n, who in key.items():                  # blind 之後答案不能再換
            if sheet["answers"][n] != {q: v["a"] for q, v in (base if who == "baseline" else watched)["answers"].items()}:
                raise ValueError("答案在 blind 之後改過：重跑 blind 並重新評分")
        r = grade(quiz, sheet, key, read(P.work / "grading/grades.json"), watched, [s["id"] for s in sentences(spec)])
        prev = read(P.result) if P.result.exists() else {}
        r |= {"quiz": sha(quiz), "script": script_sha(spec)}
        r["rounds"] = prev.get("rounds", []) + [{k: r[k] for k in ("verdict", "baseline", "watched", "quiz", "script")}]
        write(P.result, r)
        print(f"對照 {r['baseline']:.0%} → 看後 {r['watched']:.0%}（+{r['gap'] * 100:.0f} pp）；門檻：看後 ≥ {PASS_AFTER:.0%}、差距 ≥ {PASS_GAP * 100:.0f} pp")
        for q in quiz["questions"]:
            d = r["detail"]["watched"][q["id"]]
            if d["missed"]:
                pts = {p["id"]: p["point"] for p in q["rubric"]}
                print(f"  {q['id']} 看後 {d['score']:.0%}，沒教會：{'；'.join(pts[m] for m in d['missed'])}" + ("（沒附句 id，算 0 分）" if q["id"] in r["uncited"] else ""))
        if prev.get("verdict") == "fail" and prev.get("quiz") != r["quiz"]:
            print("⚠ 上一輪沒過之後換過題目：在 selfreview.md 寫明原因")
        print({"pass": "通過", "fail": "不通過：分鏡審阻擋項，改腳本或分鏡再驗", "invalid_quiz": "題目無效：沒看影片就答得出來，請 quiz-maker 重出題"}[r["verdict"]])
        sys.exit(0 if r["verdict"] == "pass" else 1)


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        sys.exit(f"✗ {e}")
