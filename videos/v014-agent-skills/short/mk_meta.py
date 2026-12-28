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
TITLE = "幫 AI 寫規則檔，其實不是教知識，是釘住順序"
LT = json.loads((H.parent / "upload.json").read_text())["title"]
link = LONG or "（長片上傳後補連結）"
up = {
    "video": f"out/{V}/short/short-yt.mp4", "title": f"{TITLE} #Shorts",
    "description": f"""幫 AI 寫工作規則檔（SKILL.md），很多人以為在教它新知識，其實它多半不是不懂，是步驟順序搞錯。
真實結帳案例：要查使用者、設定、個人檔案三樣資料，得先拿到使用者才能查個人檔案。直接塞舊紀錄給 AI，它等前兩個都回來才往下查，花 915 毫秒超時（上限 800 毫秒）；整理成 Skill 給它，拿到使用者立刻往下查，約 712 毫秒過關。兩版都會同時查，在我們看來，它缺的不是語法知識，是把順序釘住。
論文拆了 528 組紀錄（同一套 Codex、LLM 標註）也發現：靠補知識的只佔 4.5%，超過六成五（65.7%）都是靠釘住步驟。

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
    "ig_caption": f"""幫 AI 寫工作規則檔（SKILL.md），以為在教它新知識？其實它多半不是不懂，是順序搞錯。

真實結帳案例：要查使用者、設定、個人檔案，得先拿到使用者才能查個人檔案。
直接塞舊紀錄給 AI，它傻等前兩個都回來才往下查，915 毫秒超時；
整理成 Skill 給它，拿到使用者立刻往下查，約 712 毫秒過關。
兩版其實都會同時查，在我們看來，它缺的不是語法知識，是把順序釘住。

528 組紀錄（LLM 裁判標註）裡，靠補知識只佔 4.5%，超過六成五（65.7%）都是靠釘住步驟。

你也在幫 AI 寫規則檔嗎？完整 {MIN} 分鐘動畫拆解它何時有用、何時幫倒忙，在 YouTube 搜尋「DataSci Ocean Agent Skill」。

#AIAgent #AgentSkill #CodingAgent #LLM #AI #DataSciOcean""",
    "threads_text": """幫 AI 寫工作規則檔（SKILL.md），以為在教它新知識？其實它多半不是不懂，是順序搞錯。

真實結帳案例：兩版都會同時查，直接塞舊紀錄卻傻等，915 毫秒超時；整理成 Skill 拿到使用者立刻往下查，約 712 毫秒過關。

528 組紀錄（LLM 標註）裡，靠補知識只有 4.5%，超過六成五（65.7%）都是靠釘住步驟。""",
    "threads_reply_text": f"完整 {MIN} 分鐘動畫解說（{LT}）：\n{link}",
    "created_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
}
(H / "upload.json").write_text(json.dumps(up, ensure_ascii=False, indent=1) + "\n")
(H / "handoff.json").write_text(json.dumps(ho, ensure_ascii=False, indent=1) + "\n")
print(MIN, ho["duration_sec"], len(ho["threads_text"]), len(ho["ig_caption"]))
