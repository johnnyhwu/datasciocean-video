"""TeachQuiz 理解度閘門（不需要 concept-wiki）：uv run pytest lib/test_teachquiz.py"""
import copy
import json
import random
import subprocess
import sys
from pathlib import Path

import pytest

LIB = Path(__file__).resolve().parent
sys.path.insert(0, str(LIB))
from checks import teachquiz as Q  # noqa: E402

VID = "v999-demo"
CLAIMS = {("card", "c1"): {"status": "normal"}, ("card", "c2"): {"status": "pending_author_confirmation"}}


def lookup(cid, clid):
    return CLAIMS[cid, clid]


def quiz():
    return {"questions": [{"id": f"q{i}", "kind": "因果", "q": f"第 {i} 個設定改了，結果為什麼會變？",
                           "rubric": [{"id": "p1", "point": f"因為前一步先佔掉空間{i}", "ref": "card#c1"},
                                      {"id": "p2", "point": f"所以後一步讀到的內容變少{i}", "ref": "card#c1"}]} for i in range(1, 6)]}


SPEC = {"scenes": [{"id": "sc01", "sentences": [{"id": f"a{i}", "display": f"第 {i} 句", "say": "x", "visual": "小球滾下去", "screen": ["5%"]}
                                                for i in range(1, 6)]}]}


def answers(tag, cites=True):
    return {"answers": {f"q{i}": {"a": f"{tag}第 {i} 題的回答", **({"cites": [f"a{i}"]} if cites else {})} for i in range(1, 6)}}


def run(base_hits, watch_hits, watched=None):
    """base_hits／watch_hits：10 個評分點裡命中前幾個。"""
    z, b, w = quiz(), answers("猜的", cites=False), watched or answers("看完")
    sheet, key = Q.make_sheet(z, b, w, random.Random(1))
    grades = {}
    for n, who in key.items():
        left = base_hits if who == "baseline" else watch_hits
        grades[n] = {}
        for q in z["questions"]:
            grades[n][q["id"]] = {}
            for p in q["rubric"]:
                grades[n][q["id"]][p["id"]] = {"hit": left > 0, "quote": "的回答" if left > 0 else ""}
                left -= 1
    return z, sheet, key, grades, w


def verdict(*a, **k):
    z, sheet, key, grades, w = run(*a, **k)
    return Q.grade(z, sheet, key, grades, w, [f"a{i}" for i in range(1, 6)])


@pytest.mark.parametrize("b,w,want", [(2, 9, "pass"), (5, 8, "pass"),      # 剛好 80%、剛好 +30 pp
                                      (2, 7, "fail"),                      # 看後 70%
                                      (6, 8, "fail"),                      # 80% 但只 +20 pp
                                      (7, 10, "pass"),                     # 對照剛好 70% 還有機會
                                      (8, 10, "invalid_quiz")])            # 沒看也會：題目無效
def test_thresholds(b, w, want):
    r = verdict(b, w)
    assert (r["verdict"], r["baseline"], r["watched"]) == (want, b / 10, w / 10)


def test_watched_answers_without_valid_cites_score_zero():
    for w in (answers("看完", cites=False), {"answers": {k: {**v, "cites": ["zz"]} for k, v in answers("看完")["answers"].items()}}):
        r = verdict(0, 10, watched=w)
        assert r["verdict"] == "fail" and r["watched"] == 0 and len(r["uncited"]) == 5


def test_bad_grading_is_rejected():
    z, sheet, key, grades, w = run(2, 9)
    ids = [f"a{i}" for i in range(1, 6)]
    fake = copy.deepcopy(grades)
    fake["X"]["q1"]["p1"] = {"hit": True, "quote": "答案裡沒有這句"}
    with pytest.raises(ValueError, match="引文"):
        Q.grade(z, sheet, key, fake, w, ids)
    del fake["X"]["q1"]["p1"]
    with pytest.raises(ValueError, match="不完整"):
        Q.grade(z, sheet, key, fake, w, ids)


def test_sheet_is_anonymous():
    z = quiz()
    orders = set()
    for s in range(8):
        sheet, key = Q.make_sheet(z, answers("甲", False), answers("乙"), random.Random(s))
        text = json.dumps(sheet, ensure_ascii=False)
        assert not any(t in text for t in ("cites", "baseline", "watched", "card#"))
        orders.add(key["X"])
    assert orders == {"baseline", "watched"}
    broken = answers("甲")
    del broken["answers"]["q3"]
    with pytest.raises(ValueError, match="baseline"):
        Q.make_sheet(z, broken, answers("乙"), random.Random(1))


def test_quiz_ok():
    assert Q.check_quiz(quiz(), lookup, ["card"]) == []


@pytest.mark.parametrize("edit,msg", [
    (lambda z: z["questions"].pop(), "剛好 5 題"),
    (lambda z: z["questions"][0].update(kind="背數字"), "kind"),
    (lambda z: z["questions"][0]["rubric"].pop(), "2～4"),
    (lambda z: z["questions"][0]["rubric"][0].update(point="65.7%"), "只是數字"),
    (lambda z: z["questions"][0].update(q="是不是因為前一步先佔掉空間1？"), "寫出了答案"),
    (lambda z: z["questions"][0]["rubric"][0].update(ref="card#c2"), "不可用"),
    (lambda z: z["questions"][0]["rubric"][0].update(ref="card#c9"), "找不到主張"),
    (lambda z: z["questions"][0]["rubric"][0].update(ref="other#c1"), "不是這支影片"),
    (lambda z: z["questions"][1].update(q=z["questions"][0]["q"]), "重複"),
])
def test_bad_quiz_blocked(edit, msg):
    z = quiz()
    edit(z)
    assert any(msg in b for b in Q.check_quiz(z, lookup, ["card"]))


def make_video(root, short=None):
    P = Q.Paths(VID, short, root)
    Q.write(P.script, SPEC)
    Q.write(P.quiz, quiz())
    if not short:
        P.board.mkdir(parents=True)
        (P.board / "sheet-01.png").write_bytes(b"png")
    return P


def test_pack_hides_rubric_and_isolates_groups(tmp_path):
    P = make_video(tmp_path)
    assert Q.pack(P, quiz(), SPEC) is False
    assert [p.name for p in (P.work / "baseline").iterdir()] == ["questions.md"]
    assert (P.work / "watched/board/sheet-01.png").exists()
    for f in P.work.rglob("*.md"):
        assert "佔掉空間" not in f.read_text() and "card#" not in f.read_text()
    assert "小球滾下去" in (P.work / "watched/script.md").read_text()


def test_pack_keeps_baseline_only_when_quiz_unchanged(tmp_path):
    P = make_video(tmp_path)
    Q.pack(P, quiz(), SPEC)
    for n in ("baseline", "watched"):
        Q.write(P.work / f"answers/{n}.json", {})
    assert Q.pack(P, quiz(), SPEC) is True
    assert (P.work / "answers/baseline.json").exists() and not (P.work / "answers/watched.json").exists()
    z = quiz()
    z["questions"][0]["q"] = "換一題，為什麼？"
    assert Q.pack(P, z, SPEC) is False and not (P.work / "answers/baseline.json").exists()
    with pytest.raises(ValueError, match="改過"):
        Q.fresh(P, quiz(), SPEC)


def test_board_required_for_long_but_not_short(tmp_path):
    P = make_video(tmp_path)
    (P.board / "sheet-01.png").unlink()
    with pytest.raises(ValueError, match="分鏡"):
        Q.pack(P, quiz(), SPEC)
    S = make_video(tmp_path, 1)
    segs = {"segments": SPEC["scenes"]}
    Q.pack(S, quiz(), segs)
    assert S.work == tmp_path / "out" / VID / "short/teachquiz" and "第 5 句" in (S.work / "watched/script.md").read_text()


def test_gate_blocks_missing_failed_and_stale(tmp_path):
    P = make_video(tmp_path)
    assert "還沒跑" in Q.gate(VID, tmp_path)
    ok = {"verdict": "pass", "baseline": .2, "watched": .9, "quiz": Q.sha(quiz()), "script": Q.script_sha(SPEC)}
    Q.write(P.result, {**ok, "verdict": "fail"})
    assert "沒通過" in Q.gate(VID, tmp_path)
    Q.write(P.result, ok)
    assert Q.gate(VID, tmp_path) is None
    spec = copy.deepcopy(SPEC)
    spec["scenes"][0]["sentences"][0]["say"] = "只改發音"
    Q.write(P.script, spec)
    assert Q.gate(VID, tmp_path) is None
    spec["scenes"][0]["sentences"][0]["display"] = "改了旁白"
    Q.write(P.script, spec)
    assert "過期" in Q.gate(VID, tmp_path)


def test_state_refuses_narration_until_gate_passes(tmp_path, monkeypatch):
    import state
    P = make_video(tmp_path)
    Q.write(P.state, {"video": VID, "status": "查核", "cards": ["card"], "approvals": {}, "history": []})
    monkeypatch.setattr(state, "video_dir", lambda v: tmp_path / "videos" / v)
    gate = Q.gate
    monkeypatch.setattr(state.teachquiz, "gate", lambda v: gate(v, tmp_path))
    monkeypatch.setattr(sys, "argv", ["state.py", "set", VID, "旁白"])
    with pytest.raises(SystemExit, match="TeachQuiz"):
        state.main()
    assert state.load(VID)["status"] == "查核"
    Q.write(P.result, {"verdict": "pass", "quiz": Q.sha(quiz()), "script": Q.script_sha(SPEC)})
    state.main()
    assert state.load(VID)["status"] == "旁白"


def test_cli_reports_missing_quiz():
    r = subprocess.run([sys.executable, str(LIB / "checks/teachquiz.py"), "check", "v000-none"], capture_output=True, text=True)
    assert r.returncode == 1 and "quiz.json" in r.stderr and "Traceback" not in r.stderr
