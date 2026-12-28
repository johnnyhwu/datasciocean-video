"""Humanizer 朗讀去 AI 味閘門（v3 講稿，2026-12-26 使用者拍板；實驗 E4）。

用法：uv run python lib/checks/humanizer.py <影片 ID>              # 長片 → out/<id>/humanizer.txt，有 must 就 exit 1
      uv run python lib/checks/humanizer.py <影片 ID> --short 1    # 衍生 Short（short/；2＝short-2/）→ out/<id>/<dir>/humanizer.txt

程式只抓「讀起來像 AI 在唸報表」的可量測訊號；過了之後 Agent 還要照 write-script「Humanizer 閘門」
自己逐段出聲唸一遍。檢查項（規則出處：write-script「兩階段寫稿」「四拍解釋法」）：

must（擋下，回去改稿）
- 報表連唸：連續兩句都在唸數字，而且第二句沒有任何口語過渡或語境詞。
- 電報體：連續 3 句以上旁白都短於 10 個單位。
- AI 腔：AI 摘要腔用語全片 ≥ 3 處（每一處另列 should）。
- style 黑名單：放慢、落寞等會讓 TTS 變調的語氣詞（規則在 write-script「旁白語氣」）。
- v3 才檢查（script.json 頂層 "narrative": "v3"）：
  - 第一階段散文稿 videos/<id>/prose.md 不存在；
  - 沒有任何場景標 "core": true；
  - core 場景的句子 "beat" 沒有依序出現 誤解 → 比喻 → 本質 → 驗證 四拍；
  - 懸念迴圈（Open Loop）用語全片少於 2 句（Short 少於 1 句）。

should（預設要修，不修寫原因）
- 每一處 AI 腔用語；
- 4 句以上的場景，帶口語過渡詞的句子不到 30%；
- 一句的 screen 合計超過 6 個字詞（畫面字詞 ≤ 6 原則的近似檢查）。

舊稿（沒有 "narrative": "v3"）只跑通用項，而且全部降為 should、不擋。
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

UNIT_RE = re.compile(r"[一-鿿]|[A-Za-z0-9]+(?:[.\-][A-Za-z0-9]+)*")
DIGIT = re.compile(r"\d")

# 口語過渡與語境詞：句子裡有其中一個，就不算「乾唸數字」
CONNECTIVES = (
    "所以", "但", "可是", "不過", "結果", "其實", "換句話說", "也就是說", "說白了", "意思是", "換算", "這代表",
    "這表示", "等於", "就像", "好比", "比方說", "舉個例子", "假設", "想像", "你可能", "你會", "問題是", "關鍵",
    "重點是", "對吧", "欸", "那", "好，", "這時候", "接著", "然後", "再來", "更", "反而", "居然", "甚至", "而且",
    "因為", "如果", "要是", "聽起來", "看起來", "還記得", "回到", "原本", "本來", "直接", "整整", "足足", "光是",
    "也", "還", "才", "就", "呢", "吧", "啊",
)
# 懸念迴圈：先丟問題或先欠著，晚點才兌現
OPEN_LOOPS = ("等一下", "待會", "先賣個關子", "先記住", "先記著", "後面會", "之後會", "晚點", "先別急", "先留著",
              "先放著", "到底", "答案是", "先猜", "猜猜看", "你猜")
AI_PHRASES = ("值得注意的是", "總而言之", "綜上所述", "總的來說", "讓我們一起", "讓我們來", "深入探討", "至關重要",
              "不可或缺", "賦能", "在當今", "不僅僅是", "揭開", "一探究竟", "無縫", "顯著提升", "扮演著", "重要的角色",
              "此外，", "首先，", "其次，", "最後，", "毋庸置疑", "眾所周知")
STYLE_BAN = ("放慢", "拉長", "慢速", "模仿逐字", "無奈", "傷心", "落寞", "沉重", "遺憾", "可惜", "疲憊", "冷靜",
             "誇張", "得意", "溫和收尾")
BEATS = ("誤解", "比喻", "本質", "驗證")
SHORT_UNITS, TELEGRAPH_RUN, SCREEN_MAX, CONNECTIVE_RATIO = 10, 3, 6, 0.30


def units(s):
    return len(UNIT_RE.findall(s))


def spoken(s):
    return s.get("say") or s.get("display", "")


def has_connective(s):
    t = spoken(s) + s.get("display", "")
    return any(c in t for c in CONNECTIVES)


def screen_words(items):
    """畫面字詞數（近似）：中文用 jieba 切詞，英數串（含 %、單位）算一個，標點不算。"""
    import jieba
    jieba.setLogLevel(60)
    n = 0
    for it in items:
        for w in jieba.cut(str(it)):
            if UNIT_RE.search(w):
                n += 1
    return n


def check(spec, prose_exists=False, min_loops=2):
    """回傳 (musts, shoulds)，都是字串清單。spec 是 script.json 的內容（長片 scenes；Short 是 segments）。"""
    v3 = spec.get("narrative") == "v3"
    must, should = [], []
    scenes = spec.get("scenes") or spec.get("segments") or []
    flat = [(sc, s) for sc in scenes for s in sc["sentences"]]
    narr = [(sc, s) for sc, s in flat if s.get("speaker", "narrator") == "narrator"]

    for (_, a), (_, b) in zip(narr, narr[1:]):
        if DIGIT.search(a.get("display", "")) and DIGIT.search(b.get("display", "")) and not has_connective(b):
            must.append(f"報表連唸：{a['id']}→{b['id']} 連續兩句唸數字，{b['id']} 沒有口語過渡或語境（這對誰意味著什麼）")

    run = []
    for _, s in narr + [(None, {"id": "", "display": "x" * 99})]:
        if units(spoken(s)) < SHORT_UNITS:
            run.append(s["id"])
            continue
        if len(run) >= TELEGRAPH_RUN:
            must.append(f"電報體：{run[0]}～{run[-1]} 連續 {len(run)} 句都短於 {SHORT_UNITS} 個單位，合併成飽滿口語句")
        run = []

    hits = [(s["id"], p) for _, s in flat for p in AI_PHRASES if p in spoken(s) or p in s.get("display", "")]
    should += [f"AI 腔：{i} 用了「{p}」，改成工程師聊天的講法" for i, p in hits]
    if len(hits) >= 3:
        must.append(f"AI 腔：全片 {len(hits)} 處 AI 摘要腔用語（≥ 3），整段重寫成口語")

    for _, s in flat:
        bad = [w for w in STYLE_BAN if w in s.get("style", "")]
        if bad:
            must.append(f"style 黑名單：{s['id']} 的 style 有「{'、'.join(bad)}」（narrate v007 規範）")

    for sc in scenes:
        ss = [s for s in sc["sentences"] if s.get("speaker", "narrator") == "narrator"]
        if len(ss) >= 4:
            r = sum(map(has_connective, ss)) / len(ss)
            if r < CONNECTIVE_RATIO:
                should.append(f"過渡詞太少：{sc['id']} 只有 {r:.0%} 的句子有口語過渡（< {CONNECTIVE_RATIO:.0%}），像在唸條列")

    for _, s in flat:
        n = screen_words(s.get("screen", []))
        if n > SCREEN_MAX:
            should.append(f"畫面字太多：{s['id']} 的 screen 約 {n} 個字詞（原則 ≤ {SCREEN_MAX}），交給字幕或拆拍")

    if v3:
        if not prose_exists:
            must.append("v3 兩階段寫稿：缺第一階段散文稿 videos/<id>/prose.md（先寫口語散文，再切句）")
        cores = [sc for sc in scenes if sc.get("core")]
        if not cores:
            must.append("四拍解釋法：沒有場景標 \"core\": true（核心章節要標出來並套四拍）")
        for sc in cores:
            seq = [s.get("beat") for s in sc["sentences"] if s.get("beat") in BEATS]
            firsts = [seq.index(b) if b in seq else -1 for b in BEATS]
            missing = [b for b, i in zip(BEATS, firsts) if i < 0]
            if missing:
                must.append(f"四拍解釋法：{sc['id']} 缺「{'、'.join(missing)}」拍（每句可標 \"beat\"）")
            elif firsts != sorted(firsts):
                must.append(f"四拍解釋法：{sc['id']} 的四拍順序不是 誤解 → 比喻 → 本質 → 驗證")
        loops = [s["id"] for _, s in narr if any(w in spoken(s) for w in OPEN_LOOPS)]
        if len(loops) < min_loops:
            must.append(f"懸念迴圈：全片只有 {len(loops)} 句 Open Loop（至少 {min_loops} 句，開場欠下、後段兌現）")
    else:
        should += [f"（舊稿，不擋）{m}" for m in must]
        must = []
    return must, should


def main():
    import argparse
    from paths import SHORT_DIRS, out_dir, video_dir
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--short", type=int, choices=sorted(SHORT_DIRS), help="檢查第 N 支衍生 Short")
    a = ap.parse_args()
    vid = a.vid
    src, od = video_dir(vid), out_dir(vid)
    if a.short:
        src, od = src / SHORT_DIRS[a.short], od / SHORT_DIRS[a.short]
        od.mkdir(parents=True, exist_ok=True)
    spec = json.loads((src / "script.json").read_text())
    must, should = check(spec, (src / "prose.md").exists(), min_loops=1 if a.short else 2)
    tag = f"{vid} {SHORT_DIRS[a.short]}" if a.short else vid
    lines = [f"Humanizer {tag}：{'OK' if not must else f'{len(must)} 個 must'}，{len(should)} 個 should"]
    lines += [f"✗ must  {m}" for m in must] + [f"△ should {m}" for m in should]
    text = "\n".join(lines)
    (od / "humanizer.txt").write_text(text + "\n")
    print(text)
    sys.exit(1 if must else 0)


if __name__ == "__main__":
    main()
