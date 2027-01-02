"""產生 Short 的 upload.json 與 handoff.json（長片、Short 上傳後重跑，網址自動帶入）。
  .venv/bin/python videos/v015-bitter-lesson-tool-calling/short/mk_meta.py
"""
import datetime
import json
from pathlib import Path

H = Path(__file__).parent
V = H.parent.name
_url = lambda p: json.loads(p.read_text()).get("url", "") if p.exists() else ""
LONG = _url(H.parent / "upload-result.json")      # 上傳後自動帶入
YT = _url(H / "upload-result.json")
TL = json.loads((H / "timeline.json").read_text())
MIN = round(json.loads((H.parent / "timeline.json").read_text())["duration"] / 60)
TITLE = json.loads((H / "script.json").read_text())["title"]
LT = "別再用 JSON 呼叫工具了？讓 AI 直接寫 Code，真的比較強嗎"
link = LONG or "（長片上傳後補連結）"
CORE = """同一份 309 題的考卷（BFCL v4 子集），叫工具的方法從填 JSON 單換成寫 Python：
・GPT-4o −26.9、GPT-5.4-mini −24.3、GPT-4.1 −19.8 個百分點

拆開來看，三款都栽在換行：多行程式的換行被寫成字面的「\\n」，整支腳本還沒跑就報語法錯誤，那題直接零分。

先把這三款拿掉：
・Anthropic 五款：跟 JSON 打平或小贏
・最新三款 GPT-5.6：反超 4.2～10.6 個百分點"""
up = {
    "video": f"out/{V}/short/short-yt.mp4", "title": f"{TITLE} #Shorts",
    "description": f"""{CORE}

所以看到「換個寫法，AI 就變笨」，先問一句：是真的不會，還是刀套沒拆？

▶ 完整 {MIN} 分鐘動畫（{LT}）：
{link}

原始論文：The Bitter Lesson of Tool Calling https://arxiv.org/abs/2608.06370

#Shorts #AIAgent #ToolCalling #Python #LLM #DataSciOcean""",
    "language": "zh-TW", "category_id": 28,
    "tags": ["Shorts", "AI Agent", "Tool Calling", "Programmatic Tool Calling", "JSON", "Python", "LLM", "DataSci Ocean"],
    "contains_synthetic_media": False, "long_video_url": LONG,
    "pinned_comment": {"lead": "JSON 一次發太多呼叫，為什麼有的模型不是慢慢變差，而是突然垮掉？", "chapter": "並行破 70 就斷崖？順便算清楚成本"},
    "related_video_note": "長片排程公開後，請在 YouTube Studio 把這支 Short 的「相關影片」設為 v015 長片；長片還是私人時選單裡找不到",
}
ho = {
    "schema_version": 1, "video_id": V, "title": TITLE,
    "mp4_path": f"/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/out/{V}/short/short-social.mp4",
    "duration_sec": round(TL["totals"]["outro_social"], 2), "long_video_url": LONG, "yt_short_url": YT,
    "ig_caption": f"""GPT-4o 改用寫 Code 叫工具，分數反而掉了 26.9 個百分點？

論文《The Bitter Lesson of Tool Calling》的實測。{CORE}

就像廚師忘了拆刀套，切不斷菜，不代表他不會切菜。

那哪些任務反而該留給 JSON？完整 {MIN} 分鐘動畫在 YouTube 搜尋「DataSci Ocean」（連結放留言區／主頁）。

#AIAgent #ToolCalling #Python #JSON #LLM #AI #DataSciOcean""",
    "threads_text": """GPT-4o 改用寫 Python 叫工具，分數比用 JSON 掉了 26.9 個百分點。是 AI 不會寫程式嗎？

論文《The Bitter Lesson of Tool Calling》拆開來看：大摔的三款模型都栽在換行。換行被寫成字面的「\\n」，腳本還沒跑就報錯，那題直接零分。

把這三款先拿掉，Anthropic 五款打平或小贏，最新三款 GPT-5.6 反超 4.2～10.6 個百分點。

下次看到「換個寫法 AI 就變笨」，先問：是真的不會，還是刀套沒拆？""",
    "threads_reply_text": f"完整 {MIN} 分鐘動畫解說（{LT}）：\n{link}",
    "created_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
}
(H / "upload.json").write_text(json.dumps(up, ensure_ascii=False, indent=1) + "\n")
(H / "handoff.json").write_text(json.dumps(ho, ensure_ascii=False, indent=1) + "\n")
print(MIN, ho["duration_sec"], len(ho["threads_text"]), len(ho["ig_caption"]))
