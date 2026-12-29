"""產生 Short 的 upload.json 與 handoff.json（長片、Short 上傳後把網址填進 LONG、YT 再重跑）。
  .venv/bin/python videos/v014-agent-skills/short/mk_meta.py
"""
import datetime
import json
from pathlib import Path

H = Path(__file__).parent
V = H.parent.name
LONG = "https://youtu.be/54V3_7BUoug"
YT = "https://youtube.com/shorts/vJ_ysqJgAlA"
TL = json.loads((H / "timeline.json").read_text())
MIN = round(json.loads((H.parent / "timeline.json").read_text())["duration"] / 60)
TITLE = "寫 SKILL.md 真的有用嗎？治得好粗心，治不好判斷力"
LT = json.loads((H.parent / "upload.json").read_text())["title"]
link = LONG or "（長片上傳後補連結）"
up = {
    "video": f"out/{V}/short/short-yt.mp4", "title": f"{TITLE} #Shorts",
    "description": f"""現在很多人用 AI 寫程式，流行寫一份叫 Skill（SKILL.md）的工作說明書，以為規則寫清楚，AI 就不會犯錯。
論文《Demystifying Agent Skills》在終端機與工具操作任務上實測對照「什麼都不給」vs「給 Skill」，從失敗紀錄裡可以看到兩種完全不同的錯：
・粗心失誤大幅下降：環境沒弄好 5.3% → 0.2%（幾乎消失）、輸出格式不符 7.4% → 3.2%（減半以上）。
・當下判斷幾乎沒動：演算法邏輯寫錯 8.3% → 7.4%；就算 Skill 模板裡本來就有 Verify 段落，只做靜態檢查、沒實際跑過也只從 12.5% → 11.7%。
背後原因：研究團隊把同一道題目、三種做法的執行紀錄湊成一組（共 528 組，同一套 Codex 加 GPT-5.3-Codex、LLM 裁判標註）逐組判讀顯示，靠「補上 AI 不會的新知識」幫忙的只有 4.5%，超過六成五（65.7%）靠的是「把先做什麼、再做什麼的固定步驟釘死」。所以 Skill 治得好粗心，治不好判斷力。

▶ 完整 {MIN} 分鐘動畫（{LT}）：
{link}

原始論文：Demystifying Agent Skills: Why They Work-Until They Don't（arXiv 2608.14036）

#Shorts #AIAgent #AgentSkill #SKILLmd #LLM #DataSciOcean""",
    "language": "zh-TW", "category_id": 28,
    "tags": ["Shorts", "AI Agent", "Agent Skill", "SKILL.md", "Demystifying Agent Skills", "LLM", "DataSci Ocean"],
    "contains_synthetic_media": False, "long_video_url": LONG,
    "related_video_note": "長片排程公開後，請在 YouTube Studio 把這支 Short 的「相關影片」設為 v014 長片（short-yt.mp4 片尾箭頭指向左下角這顆按鈕）；長片還是私人時選單裡找不到",
}
ho = {
    "schema_version": 1, "video_id": V, "title": TITLE, "mp4_path": f"/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/out/{V}/short/short-social.mp4",
    "duration_sec": round(TL["totals"]["outro_social"], 2), "long_video_url": LONG, "yt_short_url": YT,
    "ig_caption": f"""寫一份 SKILL.md 工作說明書給 AI，它就不會再犯錯嗎？

論文《Demystifying Agent Skills》拿終端機與工具操作任務做實測，對照「什麼都不給」vs「給 Skill」，從失敗紀錄裡可以看到兩種完全不同的錯：

✅ 治得好「粗心」：
・環境沒弄好：5.3% → 0.2%（幾乎消失）
・輸出格式不符：7.4% → 3.2%（少了一半以上）

❌ 治不好「當下判斷」：
・演算法邏輯寫錯：8.3% → 7.4%（幾乎沒動）
・模板裡本來就有 Verify 段落，只做靜態檢查、沒實際跑過仍只從 12.5% → 11.7%

為什麼會這樣？研究把 528 組對照紀錄（Codex + GPT-5.3-Codex，LLM 裁判標註）拆開來看：真正靠「補新知識」幫上忙的只有 4.5%，超過六成五（65.7%）靠的其實是「把固定步驟釘死」。

固定步驟寫死很有用，但要 AI 自己判斷對不對，光靠說明書不夠。

想知道這篇論文完整拆解了哪些實驗、怎麼挑案例寫 Skill 才不會越寫越糟？完整 {MIN} 分鐘動畫在 YouTube 搜尋「DataSci Ocean Agent Skill」（連結放留言區／主頁）。

#AIAgent #AgentSkill #SKILLmd #CodingAgent #LLM #AI #DataSciOcean""",
    "threads_text": """寫一份 SKILL.md 給 AI，它就不會犯錯嗎？論文《Demystifying Agent Skills》拿終端機任務實測，結果反差超大：

✅ 粗心幾乎消失：環境失誤 5.3%→0.2%、格式不符 7.4%→3.2%
❌ 判斷力幾乎沒動：演算法錯 8.3%→7.4%、有 Verify 段落沒實際跑過仍是 12.5%→11.7%

因為 528 組對照（LLM 標註）裡，靠補新知識只有 4.5%，65.7% 是靠把固定步驟釘死。Skill 治得好粗心，治不好判斷力。""",
    "threads_reply_text": f"完整 {MIN} 分鐘動畫解說（{LT}）：\n{link}",
    "created_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
}
(H / "upload.json").write_text(json.dumps(up, ensure_ascii=False, indent=1) + "\n")
(H / "handoff.json").write_text(json.dumps(ho, ensure_ascii=False, indent=1) + "\n")
print(MIN, ho["duration_sec"], len(ho["threads_text"]), len(ho["ig_caption"]))
