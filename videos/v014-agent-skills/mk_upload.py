"""由 timeline.json 的實測章節產生 upload.json、upload.md、chapters.txt（三語）。改文案改這裡再重跑。
  .venv/bin/python videos/v014-agent-skills/mk_upload.py
"""
import json
from pathlib import Path

H = Path(__file__).parent
V = H.name
TL = json.loads((H / "timeline.json").read_text())
ART = "https://datasciocean.com/paper-intro/demystifying-agent-skills/"
ARX = "https://arxiv.org/abs/2608.14036"
PAPER = "Demystifying Agent Skills: Why They Work-Until They Don't"
CH = {
    "zh-TW": ["SKILL.md 不是在教知識？", "Skill 到底是什麼", "它釘的是步驟，不是知識", "治得好粗心，治不好判斷", "該拿什麼來寫 Skill", "塞到 100 個會怎樣", "真的贏過「什麼都不給」嗎", "三句帶走"],
    "zh-CN": ["SKILL.md 不是在教知识？", "Skill 到底是什么", "它钉的是步骤，不是知识", "治得好粗心，治不好判断", "该拿什么来写 Skill", "塞到 100 个会怎样", "真的赢过“什么都不给”吗", "三句带走"],
    "en": ["SKILL.md isn't teaching knowledge?", "What a Skill actually is", "It pins down steps, not knowledge", "Fixes slips, not judgment", "What to write a Skill from", "What happens at 100 Skills", "Does it really beat giving nothing?", "Three takeaways"],
}
T = {
    "zh-TW": "你的 SKILL.md 可能寫錯重點：拆開 528 組 AI 執行紀錄才發現",
    "zh-CN": "你的 SKILL.md 可能写错重点：拆开 528 组 AI 执行记录才发现",
    "en": "Your SKILL.md may focus on the wrong thing: what 528 sets of AI runs reveal",
}
BODY = {
    "zh-TW": f"""很多人寫 SKILL.md，是想教 AI 新知識。可是把 528 組執行紀錄一組一組標出來，真正靠補知識幫上忙的只有 4.5%；佔最大宗的 65.7%，是把先做什麼、再做什麼釘住。
這集用一個攀岩機器人，講清楚 Agent Skill 到底幫了什麼忙：為什麼它治得好粗心、治不好判斷；為什麼只拿失敗案例來寫，不如不寫；為什麼 Skill 塞到 100 個，選準率從 29.6% 掉到 3.3%，任務成功率卻幾乎沒動；還有，它到底有沒有贏過「什麼都不給」。

延伸閱讀
完整文章：{ART}
原始論文：{PAPER}（arXiv 2608.14036）{ARX}

實驗條件
・65.7%／4.5%：528 組配對（應該都來自 Codex 加 GPT-5.3-Codex），由 LLM 標註，沒有全部經過人工複核，裁判也不是盲測。
・短計畫 47.7%、Skill 79.2%：26 個 Terminal-Bench 2.0 任務，Gemini CLI。
・Skill 庫 5 個到 100 個：只在 SkillsBench 上測，每題只有 1 個正解；Codex 這裡用的是 GPT-5.4，不能和其他實驗的數字直接相比。
・只用失敗案例：2 種 Agent × 3 組考題，6 格全輸給什麼都不給；例外是把 Codex 的經驗搬到 Gemini CLI，仍有 62%，高於 56% 的基準線。
・Skill 比什麼都不給高 2.84 個百分點，95% 信賴區間跨過零；比 Workflow memory 高 6.06 個百分點，達到顯著。
・約 66% 對約 55%：我們用論文表格按題數加權算的，沒有信賴區間。
・Skill 從同一批題目練出來、再考同一批題目，沒有直接測到全新任務。
""",
    "zh-CN": f"""很多人写 SKILL.md，是想教 AI 新知识。可是把 528 组执行记录一组一组标出来，真正靠补知识帮上忙的只有 4.5%；占最大宗的 65.7%，是把先做什么、再做什么钉住。
这集用一个攀岩机器人，讲清楚 Agent Skill 到底帮了什么忙：为什么它治得好粗心、治不好判断；为什么只拿失败案例来写，不如不写；为什么 Skill 塞到 100 个，选准率从 29.6% 掉到 3.3%，任务成功率却几乎没动；还有，它到底有没有赢过“什么都不给”。

延伸阅读
完整文章：{ART}
原始论文：{PAPER}（arXiv 2608.14036）{ARX}

实验条件
・65.7%／4.5%：528 组配对（应该都来自 Codex 加 GPT-5.3-Codex），由 LLM 标注，没有全部经过人工复核，裁判也不是盲测。
・短计划 47.7%、Skill 79.2%：26 个 Terminal-Bench 2.0 任务，Gemini CLI。
・Skill 库 5 个到 100 个：只在 SkillsBench 上测，每题只有 1 个正解；Codex 这里用的是 GPT-5.4，不能和其他实验的数字直接相比。
・只用失败案例：2 种 Agent × 3 组考题，6 格全输给什么都不给；例外是把 Codex 的经验搬到 Gemini CLI，仍有 62%，高于 56% 的基准线。
・Skill 比什么都不给高 2.84 个百分点，95% 置信区间跨过零；比 Workflow memory 高 6.06 个百分点，达到显著。
・约 66% 对约 55%：我们用论文表格按题数加权算的，没有置信区间。
・Skill 从同一批题目练出来、再考同一批题目，没有直接测到全新任务。
""",
    "en": f"""Many people write SKILL.md to teach AI new knowledge. But when 528 sets of runs were labeled one by one, only 4.5% were helped by added knowledge; the largest share, 65.7%, came from pinning down what to do first and what to do next.
In this episode, a climbing robot shows what Agent Skills actually help with: why they fix slips but not judgment; why writing one only from failures is worse than writing none; why growing the library to 100 Skills drops selection precision from 29.6% to 3.3% while task success barely moves; and whether Skills really beat giving nothing at all.

Further reading
Full article (in Chinese): {ART}
Paper: {PAPER} (arXiv 2608.14036) {ARX}

Experimental conditions
・65.7% / 4.5%: 528 matched sets (which should all come from Codex with GPT-5.3-Codex), labeled by an LLM, not fully reviewed by humans, and the judge was not blind.
・Short plan 47.7%, Skill 79.2%: 26 Terminal-Bench 2.0 tasks, Gemini CLI.
・Library of 5 to 100 Skills: tested only on SkillsBench, with exactly 1 correct Skill per task; Codex used GPT-5.4 here, so the numbers are not directly comparable with the other experiments.
・Failures only: across 2 agents × 3 benchmarks, all 6 cells lost to giving nothing; the exception is moving Codex experience to Gemini CLI, which still reached 62%, above the 56% baseline.
・Skills were 2.84 percentage points above giving nothing, with a 95% confidence interval that crosses zero; 6.06 points above Workflow memory, which is significant.
・About 66% vs about 55%: our own task-weighted average from the paper's tables, without a confidence interval.
・Skills were distilled from and tested on the same tasks; brand-new tasks were not directly tested.
""",
}
HEAD = {"zh-TW": "章節", "zh-CN": "章节", "en": "Chapters"}
st = [s["start"] for s in TL["scenes"]]
stamp = [f"{int(t) // 60}:{int(t) % 60:02d}" for t in st]
desc = {l: BODY[l] + "\n" + HEAD[l] + "\n" + "\n".join(f"{a} {b}" for a, b in zip(stamp, CH[l])) for l in T}
for l in T:
    assert len(T[l]) <= 100 and len(desc[l].encode()) <= 5000 and stamp[0] == "0:00", (l, len(T[l]), len(desc[l].encode()))
up = {
    "title": T["zh-TW"], "description": desc["zh-TW"], "language": "zh-TW", "category_id": 28,
    "tags": ["AI", "AI Agent", "Agent Skill", "Agent Skills", "SKILL.md", "Claude Skills", "Codex", "Gemini CLI", "Coding Agent", "Workflow Memory", "Context Engineering", "SkillsBench", "Terminal-Bench", "LLM", "DataSci Ocean"],
    "contains_synthetic_media": False,
    "localizations": {l: {"title": T[l], "description": desc[l]} for l in ("en", "zh-CN")},
    "video": f"out/{V}/deliver/{V}-nomusic.mp4", "thumbnail": f"videos/{V}/thumbs/A.png",
    "captions": [{"language": l, "name": "", "file": f"out/{V}/deliver/subs.{l}.srt"} for l in ("zh-TW", "zh-CN")],
}
(H / "upload.json").write_text(json.dumps(up, ensure_ascii=False, indent=1) + "\n")
(H / "chapters.txt").write_text("\n".join(f"{a} {b}" for a, b in zip(stamp, CH["zh-TW"])) + "\n")
(H / "upload.md").write_text(f"""# v014 上傳清單（已上傳並排程，見 upload-result.json）

## 標題候選
1. **{T['zh-TW']}**（建議；配縮圖 A：具體工具＋雙數字＋反直覺）
2. Agent Skill 塞到 100 個：選準率 29.6% 掉到 3.3%，成功率卻沒掉？（配縮圖 B）
3. 只拿失敗案例寫 SKILL.md，6 組全輸給什麼都不寫（配縮圖 C）
4. SKILL.md 寫「記得驗證」有用嗎？12.5% 只降到 11.7%
5. Agent Skill 真的比什麼都不給好？528 組實驗拆給你看

## 縮圖 A/B/C
`thumbs/A.png`（建議）、`thumbs/B.png`、`thumbs/C.png`；公開後可在 Studio 開 A/B 測試。

## AI use 欄位
建議答案：**否**（`contains_synthetic_media: false`）。全片是程式畫的動畫，旁白用使用者自己錄音授權的本機語音合成，沒有擬真的人物、地點或事件。

## 說明欄（繁中；英文、簡中見 upload.json）

{desc['zh-TW']}

## 使用者在 Studio 要做的
- 片尾畫面、縮圖 A/B 測試、Short 的「相關影片」綁到這支長片（長片排程公開後）。
""")
print(stamp, {l: (len(T[l]), len(desc[l].encode())) for l in T})
