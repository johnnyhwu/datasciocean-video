"""由 timeline.json 的實測章節產生 upload.json、upload.md、chapters.txt（三語）。改文案改這裡再重跑。
  .venv/bin/python videos/v015-bitter-lesson-tool-calling/mk_upload.py
"""
import json
from pathlib import Path

H = Path(__file__).parent
V = H.name
TL = json.loads((H / "timeline.json").read_text())
ART = "https://datasciocean.com/paper-intro/bitter-lesson-tool-calling/"
PAPER = "The Bitter Lesson of Tool Calling（arXiv 2608.06370）https://arxiv.org/abs/2608.06370"
CH = {
    "zh-TW": ["該把 JSON 換成寫 Code 嗎？", "三個模型暴跌，竟是同一個換行 Bug", "並行破 70 就斷崖？順便算清楚成本", "四個評測陷阱：論文教我們怎麼測", "實戰選型：到底什麼時候該換成寫 Code？", "三句帶走"],
    "zh-CN": ["该把 JSON 换成写 Code 吗？", "三个模型暴跌，竟是同一个换行 Bug", "并行破 70 就断崖？顺便算清楚成本", "四个评测陷阱：论文教我们怎么测", "实战选型：到底什么时候该换成写 Code？", "三句带走"],
    "en": ["Should you swap JSON for code?", "Three models crash, and it's the same newline bug", "A cliff past 70 parallel calls? And what it costs", "Four evaluation traps: what the paper teaches about testing", "In practice: when should you switch to code?", "Three takeaways"],
}
T = {
    "zh-TW": "別再用 JSON 呼叫工具了？讓 AI 直接寫 Code，真的比較強嗎",
    "zh-CN": "别再用 JSON 调用工具了？让 AI 直接写 Code，真的比较强吗",
    "en": "Stop using JSON for tool calls? Is letting AI write code really better?",
}
BODY = {
    "zh-TW": f"""大家都在說別再用 JSON 呼叫工具，直接讓 AI 寫 Code。可是一篇論文找 14 個模型實測，有三個改寫 Code 之後，準確率反而比 JSON 低了 19.8 到 26.9 個百分點。拆開一看，三個都栽在同一個換行 Bug。
這集講清楚：拿掉這個 Bug 之後誰比較準、為什麼 JSON 一次發太多呼叫會突然垮掉、哪四個評測陷阱會騙到你，以及什麼任務該寫 Code、什麼任務該留給 JSON。

延伸閱讀
完整文章：{ART}
原始論文：{PAPER}

實驗條件
・−26.9（GPT-4o）、−24.3（GPT-5.4-mini）、−19.8（GPT-4.1）：309 題 BFCL v4 子集，寫 Code（PTC）和 JSON 相比的百分點。
・連鎖呼叫 6 勝 6 敗 1 平：排除受換行 Bug 影響的 GPT-4.1 後的 13 個模型，多數 95% 信賴區間重疊。
・並行 70 次以內 100%、72 次 75%、100 次 0%：看的是有沒有把該發的呼叫發齊，只在 Claude Sonnet 5 上量到；GPT-5.6-Sol 在 100 次沒有崩潰。
・約 26 次的 Token 成本交叉點是這次實測的結果，換成你的工具要重算。
・連鎖考試的工具只把參數原樣包回；論文沒有用單一句話明寫 JSON 那組是否相同，但圖說與附錄都指向同一套工具。
・±16.6 個百分點：31 到 52 題的小樣本實驗，95% Wilson 信賴區間半寬的最大值。
""",
    "zh-CN": f"""大家都在说别再用 JSON 调用工具，直接让 AI 写 Code。可是一篇论文找 14 个模型实测，有三个改写 Code 之后，准确率反而比 JSON 低了 19.8 到 26.9 个百分点。拆开一看，三个都栽在同一个换行 Bug。
这集讲清楚：拿掉这个 Bug 之后谁比较准、为什么 JSON 一次发太多调用会突然垮掉、哪四个评测陷阱会骗到你，以及什么任务该写 Code、什么任务该留给 JSON。

延伸阅读
完整文章：{ART}
原始论文：{PAPER}

实验条件
・−26.9（GPT-4o）、−24.3（GPT-5.4-mini）、−19.8（GPT-4.1）：309 题 BFCL v4 子集，写 Code（PTC）和 JSON 相比的百分点。
・连锁调用 6 胜 6 败 1 平：排除受换行 Bug 影响的 GPT-4.1 后的 13 个模型，多数 95% 置信区间重叠。
・并行 70 次以内 100%、72 次 75%、100 次 0%：看的是有没有把该发的调用发齐，只在 Claude Sonnet 5 上测到；GPT-5.6-Sol 在 100 次没有崩溃。
・约 26 次的 Token 成本交叉点是这次实测的结果，换成你的工具要重算。
・连锁考试的工具只把参数原样包回；论文没有用单一句话明写 JSON 那组是否相同，但图说与附录都指向同一套工具。
・±16.6 个百分点：31 到 52 题的小样本实验，95% Wilson 置信区间半宽的最大值。
""",
    "en": f"""Everyone says to stop using JSON for tool calls and just let AI write code. But when a paper tested 14 models, three of them scored 19.8 to 26.9 percentage points lower than JSON after switching to code. Look closer, and all three tripped on the same newline bug.
This episode explains who is more accurate once that bug is set aside, why JSON can suddenly collapse when it sends too many calls at once, which four evaluation traps can fool you, and which tasks suit code and which should stay with JSON.

Further reading
Full article (in Chinese): {ART}
Paper: The Bitter Lesson of Tool Calling (arXiv 2608.06370) https://arxiv.org/abs/2608.06370

Experimental conditions
・−26.9 (GPT-4o), −24.3 (GPT-5.4-mini), −19.8 (GPT-4.1): percentage points, writing code (PTC) versus JSON, on a 309-question subset of BFCL v4.
・Chained calls, 6 wins, 6 losses, 1 tie: 13 models after excluding GPT-4.1, which was hit by the newline bug; most 95% confidence intervals overlap.
・100% up to 70 parallel calls, 75% at 72, 0% at 100: whether all required calls were sent, measured only on Claude Sonnet 5; GPT-5.6-Sol did not collapse at 100.
・The token cost crossover at about 26 calls is the result of this test; recalculate it for your own tools.
・In the chained test, tools only echoed their arguments back; the paper does not state in a single sentence whether the JSON side was the same, but the figure caption and appendix point to the same set of tools.
・±16.6 percentage points: the largest 95% Wilson confidence interval half-width in the small experiments of 31 to 52 questions.
""",
}
HEAD = {"zh-TW": "章節", "zh-CN": "章节", "en": "Chapters"}
stamp = [f"{int(s['start']) // 60}:{int(s['start']) % 60:02d}" for s in TL["scenes"]]
assert all(len(c) == len(stamp) for c in CH.values())
desc = {l: BODY[l] + "\n" + HEAD[l] + "\n" + "\n".join(f"{a} {b}" for a, b in zip(stamp, CH[l])) for l in T}
for l in T:
    assert len(T[l]) <= 100 and len(desc[l].encode()) <= 4800 and stamp[0] == "0:00", (l, len(T[l]), len(desc[l].encode()))
up = {
    "title": T["zh-TW"], "description": desc["zh-TW"], "language": "zh-TW", "category_id": 28,
    "tags": ["AI", "AI Agent", "Tool Calling", "Function Calling", "Programmatic Tool Calling", "PTC", "JSON", "Python", "BFCL", "GPT-4o", "GPT-5.6", "Claude Sonnet 5", "LLM", "DataSci Ocean"],
    "contains_synthetic_media": False,
    "localizations": {l: {"title": T[l], "description": desc[l]} for l in ("en", "zh-CN")},
    "video": f"out/{V}/deliver/{V}-nomusic.mp4", "thumbnail": f"videos/{V}/thumbs/A.png",
    "backup_package": {"title": "GPT-4o 改寫 Code 叫工具，準確率反而掉 26.9？", "thumbnail": f"videos/{V}/thumbs/B.png"},
    "captions": [{"language": l, "name": "", "file": f"out/{V}/deliver/subs.{l}.srt"} for l in ("zh-TW", "zh-CN")],
}
(H / "upload.json").write_text(json.dumps(up, ensure_ascii=False, indent=1) + "\n")
(H / "chapters.txt").write_text("\n".join(f"{a} {b}" for a, b in zip(stamp, CH["zh-TW"])) + "\n")
(H / "upload.md").write_text(f"""# v015 上傳清單（已上傳並排程，見 upload-result.json）

- 標題（關卡 2 核准）：**{T['zh-TW']}**
- 縮圖：`thumbs/A.png`（核准的方案 E）；`B.png`、`C.png` 可做 A/B 測試
- 備用包裝：「{up['backup_package']['title']}」＋ `B.png`（B 的盲測為第 7 名，沒有通過；成片審 4 位有 3 位排第一）
- AI use 建議答案：**否**（旁白是使用者本人的複製聲音，畫面是非寫實動畫）
- 論文連結查證：搜尋結果的標題與 arXiv 編號相符，沒有讀論文內容

## 說明欄（繁中；英文、簡中見 upload.json）

{desc['zh-TW']}

## 使用者在 Studio 要做的
- 片尾畫面、縮圖 A/B 測試；長片排程公開後，把 Short 的「相關影片」綁到長片。
""")
print(stamp, {l: (len(T[l]), len(desc[l].encode())) for l in T})
