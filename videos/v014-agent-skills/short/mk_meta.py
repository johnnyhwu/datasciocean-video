"""產生 Short 的 upload.json 與 handoff.json（長片、Short 上傳後把網址填進 LONG、YT 再重跑）。
  .venv/bin/python videos/v014-agent-skills/short/mk_meta.py
"""
import datetime
import json
from pathlib import Path

H = Path(__file__).parent
V = H.parent.name
LONG = ""        # 例：https://youtu.be/xxxx（尚未上傳）
YT = ""
TL = json.loads((H / "timeline.json").read_text())
MIN = round(json.loads((H.parent / "timeline.json").read_text())["duration"] / 60)
TITLE = "寫 SKILL.md 教 AI 新知識？只有 4.5% 靠這個"
LT = json.loads((H.parent / "upload.json").read_text())["title"]
link = LONG or "（長片上傳後補連結）"
up = {
    "video": f"out/{V}/short/short-yt.mp4", "title": f"{TITLE} #Shorts",
    "description": f"""很多人寫 SKILL.md 想教 AI 新知識，可是 528 組執行紀錄由 LLM 裁判標下來，真正靠補知識幫上忙的只有 4.5%；最大宗的 65.7%，是把步驟釘住。
真實案例：React 結帳要問三個服務。直接塞舊紀錄的那版，等兩個都回來才往下查，915 毫秒，超過 800 毫秒上限；給 Skill 的那版，使用者一回來就查，大約 712 毫秒，測試全過。兩版都會用同時跑的語法，在我們看來，差在順序。

▶ 完整 {MIN} 分鐘動畫（{LT}）：
{link}

#Shorts #AIAgent #AgentSkill #SKILLmd #LLM #DataSciOcean""",
    "language": "zh-TW", "category_id": 28,
    "tags": ["Shorts", "AI Agent", "Agent Skill", "SKILL.md", "Codex", "LLM", "DataSci Ocean"],
    "contains_synthetic_media": False, "long_video_url": LONG,
    "related_video_note": "長片排程公開後，請在 YouTube Studio 把這支 Short 的「相關影片」設為 v014 長片（short-yt.mp4 片尾箭頭指向左下角這顆按鈕）；長片還是私人時選單裡找不到",
}
ho = {
    "schema_version": 1, "video_id": V, "title": TITLE, "mp4_path": f"out/{V}/short/short-social.mp4",
    "duration_sec": round(TL["totals"]["outro_social"], 2), "long_video_url": LONG, "yt_short_url": YT,
    "ig_caption": f"""很多人寫 SKILL.md 想教 AI 新知識，真正靠補知識幫上忙的，只有 4.5%。

528 組執行紀錄由 LLM 裁判標下來，最大宗的 65.7%，是把步驟釘住：先做什麼、什麼順序、中間檢查什麼。

真實案例：React 結帳要問三個服務。塞舊紀錄的那版等兩個都回來才往下查，915 毫秒超過上限；給 Skill 的那版，使用者一回來就查，約 712 毫秒，測試全過。兩版都會用同時跑的語法，在我們看來，差在順序。

那有 Skill，真的贏過什麼都不給嗎？完整 {MIN} 分鐘動畫在 YouTube 搜尋「DataSci Ocean Agent Skill」。

#AIAgent #AgentSkill #CodingAgent #LLM #AI #DataSciOcean""",
    "threads_text": """很多人寫 SKILL.md 想教 AI 新知識，真正靠補知識幫上忙的，只有 4.5%。

528 組執行紀錄由 LLM 裁判標下來，最大宗的 65.7%，是把步驟釘住。

同一題 React 結帳，兩版都會用同時跑的語法，一版 915 毫秒超過上限，一版約 712 毫秒過關。在我們看來，差在順序。""",
    "threads_reply_text": f"完整 {MIN} 分鐘動畫解說（{LT}）：\n{link}",
    "created_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
}
(H / "upload.json").write_text(json.dumps(up, ensure_ascii=False, indent=1) + "\n")
(H / "handoff.json").write_text(json.dumps(ho, ensure_ascii=False, indent=1) + "\n")
print(MIN, ho["duration_sec"], len(ho["threads_text"]), len(ho["ig_caption"]))
