"""第二階段切句：prose.md（｜＝切句點）＋ beats.txt（每句的 hold、screen、visual）→ script.json。
用法：uv run python videos/v014-agent-skills/cut.py
唸法稿（say）由程式把數字、符號轉成國字；需要特別處理的寫在 SAY。"""
import json
import re
from pathlib import Path

D = Path(__file__).parent
CN = "零一二三四五六七八九"


def cn(n):
    if n < 10:
        return CN[n]
    if n < 100:
        return ("" if n < 20 else CN[n // 10]) + "十" + (CN[n % 10] if n % 10 else "")
    if n < 1000:
        r = n % 100
        tail = "" if r == 0 else ("零" + CN[r] if r < 10 else (CN[r // 10] + "十" + (CN[r % 10] if r % 10 else "")))
        return CN[n // 100] + "百" + tail
    raise ValueError(n)


def num(s):
    a, _, b = s.partition(".")
    return cn(int(a)) + ("點" + "".join(CN[int(c)] for c in b) if b else "")


def say_of(t):
    t = re.sub(r"(\d+(?:\.\d+)?)%", lambda m: "百分之" + num(m[1]), t)
    t = re.sub(r"\d+(?:\.\d+)?", lambda m: num(m[0]), t)
    t = t.replace("SKILL.md", "Skill 點 M D").replace("Promise.all", "Promise all")
    t = re.sub(r"(?<!第)二 ?(種|個|座|件)", r"兩\1", t)
    return re.sub(r"(?<=[一-鿿，。：？！；、]) +(?=[零一二三四五六七八九十百])|(?<=[零一二三四五六七八九十百]) +(?=[一-鿿])", "", t)


SCENES = [("sc01", "h", "只有 4.5% 靠補知識", False), ("sc02", "b", "Skill 到底是什麼", False),
          ("sc03", "c", "它釘的是步驟，不是知識", True), ("sc04", "d", "治得好粗心，治不好判斷", True),
          ("sc05", "e", "拿什麼來寫 Skill", True), ("sc06", "f", "塞到 100 個會怎樣", True),
          ("sc07", "g", "真的贏過什麼都不給嗎", False), ("sc08", "r", "三句帶走", False)]
SAY = {}
meta = {}
for ln in (D / "beats.txt").read_text().splitlines():
    if ln.strip() and not ln.startswith("#"):
        i, hold, screen, visual = [x.strip() for x in ln.split("|")]
        if i.startswith("say:"):
            continue
        meta[i] = (float(hold), [x for x in screen.split(";") if x], visual)

secs = (D / "prose.md").read_text().split("\n## ")[1:]
out = []
for (sid, pre, name, core), sec in zip(SCENES, secs):
    body = re.sub(r"<!--.*?-->", "", sec.split("\n", 1)[1])
    beat, n, sents = None, 0, []
    for p in re.split(r"｜|\n\n", body):
        p = p.strip()
        if not p:
            continue
        m = re.match(r"【(.*?)】", p)
        if m:
            beat, p = m[1], p[m.end():]
        mascot = p.startswith("（錘錘）")
        p = p.replace("（錘錘）", "")
        n += 1
        if f"{pre}{n}" == "g15":        # 成片審第 1 輪刪掉的句子；編號不遞補，查核紀錄才對得上
            n += 1
        i = "z1" if mascot else f"{pre}{n}"
        hold, screen, visual = meta.pop(i)
        s = {"id": i}
        if core:
            s["beat"] = beat
        s["display"] = p
        s["say"] = SAY.get(i) or say_of(p)
        if mascot:
            s["speaker"] = "mascot"
        s.update(hold=hold, screen=screen, visual=visual)
        sents.append(s)
    sc = {"id": sid, "name": name}
    if core:
        sc["core"] = True
    if sid == "sc01":
        sc["pad"] = [0.3, 0.4]
    else:
        sc["chapter"] = [len(out), name]
        if sid == "sc02":
            sc["pad"] = [0.4, 0.4]
        if sid == "sc08":
            sc["pad"] = [0.15, 2.4]
    sc["sentences"] = sents
    out.append(sc)
assert not meta, f"beats.txt 多出 {list(meta)}"
spec = {"title": "寫 SKILL.md 教 AI 新知識？只有 4.5% 靠這個，65.7% 靠的是步驟", "narrative": "v3", "gap": 0.22, "scene_pad": [0.15, 0.4],
        "end_screen": 20, "chapter0": SCENES[0][2], "concepts": {"Skill": 1, "執行紀錄": 2, "知識": 0, "Agent": 4},
        "speakers": {"mascot": {"label": "錘錘"}}, "scenes": out}
(D / "script.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
print(sum(len(s["sentences"]) for s in out), "句")
