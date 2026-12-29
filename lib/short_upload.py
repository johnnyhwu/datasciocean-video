"""把衍生 Short（9:16，YT 版）上傳到 YouTube，一律上傳成私人；使用者定版後可排程公開。

複用 lib/upload.py 的 OAuth 憑證與安全邊界（PRIVACY 寫死 private，絕不直接設成公開）。

用法：
    uv run python lib/short_upload.py <影片 ID>                     # 預演：印出會上傳什麼，不連線
    uv run python lib/short_upload.py <影片 ID> --go                # 上傳成私人，結果寫 videos/<id>/short/upload-result.json
    uv run python lib/short_upload.py <影片 ID> --update-meta --go  # 僅更新標題／說明欄／標籤，不動隱私
    uv run python lib/short_upload.py <影片 ID> --schedule          # 預演排程：預設為主片公開時間 +1 天 09:00（台北）
    uv run python lib/short_upload.py <影片 ID> --schedule --go     # 真的排程
    uv run python lib/short_upload.py <影片 ID> --schedule --at 2026-12-06T09:00 --go
    uv run python lib/short_upload.py <影片 ID> --status            # 同步線上隱私與排程時間
    uv run python lib/short_upload.py <影片 ID> --comment           # 產生置頂留言文案與貼上步驟（永遠不連線、不發文）

一長片拆 2 支 Short 時，第 2 支（videos/<id>/short-2/）的每個指令都加 `--n 2`；不加就是第 1 支（short/）。
第 2 支預設排在主片公開後 +3 天 09:00，而且至少晚第 1 支 2 天。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upload as base_upload  # noqa: E402
from paths import ROOT, SHORT_DIRS, out_dir, video_dir  # noqa: E402

PRIVACY = base_upload.PRIVACY  # "private"
TZ = base_upload.TZ            # "Asia/Taipei"
SHORT_LEAD_DAYS = {1: 1, 2: 3}  # 第 n 支 Short 排在主片公開後幾天的 09:00：第 1 支二次點火，第 2 支隔 2 天、趕在下一支長片（+5 天）之前
SLOT_HOUR = 9
MIN_LEAD_H = 12


def short_dir(vid: str, n: int = 1) -> Path:
    return video_dir(vid) / SHORT_DIRS[n]


def short_out_dir(vid: str, n: int = 1) -> Path:
    return out_dir(vid) / SHORT_DIRS[n]


def next_short_slot(vid: str, n: int = 1) -> datetime:
    """預設排在主片排程／發布日期的 +1 天（第 2 支 +3 天）09:00（台北），且至少在現在起 MIN_LEAD_H 小時後。
    第 2 支另外保證比第 1 支的排程晚 2 天以上，補排舊片時兩支才不會撞在同一天。"""
    now = datetime.now(ZoneInfo(TZ))
    anchor: datetime | None = None
    main_res = video_dir(vid) / "upload-result.json"
    if main_res.exists():
        r = json.loads(main_res.read_text())
        if r.get("scheduled_at"):
            anchor = datetime.fromisoformat(r["scheduled_at"]).astimezone(ZoneInfo(TZ))
    if anchor is None:
        st_path = video_dir(vid) / "state.json"
        if st_path.exists():
            st = json.loads(st_path.read_text())
            if st.get("published_at"):
                anchor = datetime.fromisoformat(st["published_at"]).astimezone(ZoneInfo(TZ))
    if anchor is not None:
        t = (anchor + timedelta(days=SHORT_LEAD_DAYS[n])).replace(hour=SLOT_HOUR, minute=0, second=0, microsecond=0)
    else:
        t = (now + timedelta(days=1)).replace(hour=SLOT_HOUR, minute=0, second=0, microsecond=0)
    first = short_dir(vid) / "upload-result.json"
    if n > 1 and first.exists():
        at = json.loads(first.read_text()).get("scheduled_at")
        if at:
            gap = datetime.fromisoformat(at).astimezone(ZoneInfo(TZ)) + timedelta(days=SHORT_LEAD_DAYS[n] - SHORT_LEAD_DAYS[1])
            t = max(t, gap.replace(hour=SLOT_HOUR, minute=0, second=0, microsecond=0))
    while t - now < timedelta(hours=MIN_LEAD_H):
        t += timedelta(days=1)
    return t


def plan(vid: str, n: int = 1) -> tuple[Path, dict, dict, list[str]]:
    sd = short_dir(vid, n)
    spec_path = sd / "upload.json"
    if not spec_path.exists():
        sys.exit(f"找不到 {spec_path.relative_to(ROOT)}。請先照 make-short skill 準備 Short 上傳設定。")
    spec = json.loads(spec_path.read_text())
    video = ROOT / spec["video"] if spec.get("video") else short_out_dir(vid, n) / "short-yt.mp4"
    problems: list[str] = []
    if not video.exists():
        problems.append(f"找不到 Short 成片：{video.relative_to(ROOT)}")
    title = spec.get("title", "")
    if not title:
        problems.append("缺少標題 title")
    elif len(title) > 100:
        problems.append("標題超過 100 字元")
    if "#Shorts" not in title and "#shorts" not in title and "#Shorts" not in spec.get("description", ""):
        problems.append("標題或說明欄建議包含 #Shorts 標籤")
    from utm import tag_text_urls
    desc = tag_text_urls(spec.get("description", ""), source="youtube_short", medium="description", campaign=vid,
                         content=SHORT_DIRS[n] if n > 1 else None)
    if len(desc.encode("utf-8")) > 5000:
        problems.append("說明欄超過 5000 bytes")
    body = {
        "snippet": {
            "title": title,
            "description": desc,
            "tags": spec.get("tags", ["Shorts", "AI", "DataSci Ocean"]),
            "categoryId": str(spec.get("category_id", 28)),
            "defaultLanguage": spec.get("language", "zh-TW"),
            "defaultAudioLanguage": spec.get("language", "zh-TW"),
        },
        "status": {
            "privacyStatus": PRIVACY,
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": bool(spec.get("contains_synthetic_media", False)),
        },
    }
    return video, spec, body, problems


def chapters(vid: str) -> list[tuple[str, int, str]]:
    """長片 chapters.txt → [(時間文字, 秒, 章名)]"""
    p = video_dir(vid) / "chapters.txt"
    out = []
    for line in p.read_text().splitlines() if p.exists() else []:
        m = re.match(r"((?:\d+:)?\d+:\d\d)\s+(.+)", line.strip())
        if m:
            sec = 0
            for x in m.group(1).split(":"):
                sec = sec * 60 + int(x)
            out.append((m.group(1), sec, m.group(2)))
    return out


GENERIC = re.compile(r"記得訂閱|按讚|完整版(看|在)這|^更多(內容|細節)|觀念卡|卡上")


def pinned_comment(vid: str, n: int = 1) -> tuple[str, list[str]]:
    """置頂留言文案與問題清單。設定在 short/upload.json：
    "pinned_comment": {"lead": "這支沒講完的那個問題", "chapter": "長片章名"}
    探測 Short 升級成長片後，另外加 "long_video": "<長片的影片 ID>"（預設就是同資料夾的長片）。"""
    spec = json.loads((short_dir(vid, n) / "upload.json").read_text())
    long_vid = spec.get("long_video") or vid
    res_path, up_path = video_dir(long_vid) / "upload-result.json", video_dir(long_vid) / "upload.json"
    if not res_path.exists() or not up_path.exists():
        return "", [f"{long_vid} 沒有已上傳的長片。探測 Short 等升級的長片上傳後，在 upload.json 填 long_video 再產生"]
    res, title = json.loads(res_path.read_text()), json.loads(up_path.read_text()).get("title", "")
    problems = []
    c = spec.get("pinned_comment") or {}
    lead, name, chaps = c.get("lead", "").strip(), c.get("chapter", ""), chapters(long_vid)
    if len(lead) < 15:
        problems.append("pinned_comment.lead 沒寫或太短：寫出這支 Short 沒講完、長片有回答的那個具體問題")
    if len(lead) > 120:
        problems.append("lead 超過 120 字，手機上會被收起來")
    if GENERIC.search(lead):
        problems.append("lead 是罐頭文案或有內部用語，改成只有這支 Short 才會寫的內容")
    if re.search(r"https?://", lead):
        problems.append("lead 不要放連結，程式會自動帶長片連結")
    hit = next((x for x in chaps if x[2] == name), None)
    if not hit:
        problems.append("pinned_comment.chapter 要是長片的章名：" + "／".join(x[2] for x in chaps))
    at = datetime.fromisoformat(res["scheduled_at"]) if res.get("scheduled_at") else None
    if res.get("privacy") != "public" and (at is None or at > datetime.now(ZoneInfo(TZ))):
        problems.append(f"長片還沒公開（{res.get('scheduled_at', '未排程')}），先不要貼：觀眾會打不開")
    where = f"從 {hit[0]}「{hit[2]}」開始看" if hit else ""
    url = f"https://youtu.be/{res['video_id']}" + (f"?t={hit[1]}" if hit and hit[1] else "")
    return f"{lead}\n\n▶ 點影片左下角的「相關影片」看完整動畫，{where}\n《{title}》\n{url}", problems


def do_comment(a: argparse.Namespace) -> None:
    if a.go:
        sys.exit("--comment 沒有 --go：API 不能置頂，留言也是公開發言，所以一律由使用者在 YouTube 貼上並置頂。")
    if not (short_dir(a.vid, a.n) / "upload.json").exists():
        sys.exit(f"找不到 {SHORT_DIRS[a.n]}/upload.json")
    text, problems = pinned_comment(a.vid, a.n)
    if text:
        print(f"置頂留言文案（預演，沒有連線）：\n{'-' * 30}\n{text}\n{'-' * 30}")
    if problems:
        sys.exit("問題：\n" + "\n".join(f"  - {p}" for p in problems))
    res_path = short_dir(a.vid, a.n) / "upload-result.json"
    url = json.loads(res_path.read_text()).get("url", "") if res_path.exists() else "（Short 還沒上傳）"
    print(f"請使用者手動做（Short 和長片都公開之後）：\n"
          f"  1. 確認「相關影片」已綁好：Shorts 留言裡的網址點不開，真正能點的是左下角那顆\n"
          f"  2. 用 DataSci Ocean 頻道身分打開 {url}，貼上文案\n"
          f"  3. 留言右邊的選單 → 置頂；用另一個帳號或無痕視窗確認看得到")


def do_schedule(a: argparse.Namespace) -> None:
    res_path = short_dir(a.vid, a.n) / "upload-result.json"
    res = json.loads(res_path.read_text()) if res_path.exists() else {}
    if "video_id" not in res:
        sys.exit("Short 還沒上傳過，沒有影片可以排程。")
    if a.status:
        live = base_upload.service().videos().list(part="status", id=res["video_id"]).execute()["items"][0]["status"]
        res["privacy"] = live["privacyStatus"]
        if live.get("publishAt"):
            res["scheduled_at"] = datetime.fromisoformat(live["publishAt"].replace("Z", "+00:00")).astimezone(ZoneInfo(TZ)).isoformat(timespec="minutes")
        res_path.write_text(json.dumps(res, ensure_ascii=False, indent=1))
        print(f"Short 隱私：{live['privacyStatus']}；排程：{res.get('scheduled_at', '無')}")
        return
    t = datetime.fromisoformat(a.at).replace(tzinfo=ZoneInfo(TZ)) if a.at else next_short_slot(a.vid, a.n)
    if t <= datetime.now(ZoneInfo(TZ)):
        sys.exit(f"{t} 已經過了")
    print(f"Short 排程公開：{t.isoformat(timespec='minutes')}（台北，週{'一二三四五六日'[t.weekday()]}）；在那之前維持 private")
    if not a.go:
        print("這是預演，沒有連線。確認無誤後加 --go。")
        return
    yt = base_upload.service()
    live = yt.videos().list(part="status", id=res["video_id"]).execute()["items"][0]["status"]
    if live["privacyStatus"] != PRIVACY:
        sys.exit(f"線上隱私是 {live['privacyStatus']}，不是 private；不動。請到 Studio 確認：{res.get('studio', '')}")
    keep = {k: live[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in live}
    utc = t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    yt.videos().update(part="status", body={"id": res["video_id"], "status": {**keep, "privacyStatus": PRIVACY, "publishAt": utc}}).execute()
    for _ in range(5):
        after = yt.videos().list(part="status", id=res["video_id"]).execute()["items"][0]["status"]
        if after.get("publishAt"):
            break
        time.sleep(4)
    if after["privacyStatus"] != PRIVACY or not after.get("publishAt"):
        sys.exit(f"排程後狀態不對：{after.get('privacyStatus')}、publishAt={after.get('publishAt')}")
    res["scheduled_at"] = t.isoformat(timespec="minutes")
    res_path.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("Short 已排程（目前仍是 private）：", res["scheduled_at"], res.get("studio", ""))
    print("提醒：請在 YouTube Studio 的「相關影片（Related Video）」把這支 Short 連回原始長影片（API 尚未開放此欄位）。")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid", help="影片 ID，例如 v006-bash-vs-typed-tools")
    ap.add_argument("--n", type=int, choices=sorted(SHORT_DIRS), default=1, help="第幾支 Short：1＝short/（預設）、2＝short-2/")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--update-meta", action="store_true")
    ap.add_argument("--schedule", action="store_true")
    ap.add_argument("--at", default="")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--comment", action="store_true", help="產生置頂留言文案（只印出，不發文）")
    a = ap.parse_args()

    if a.comment:
        do_comment(a)
        return
    if a.schedule or a.status:
        do_schedule(a)
        return

    video, spec, body, problems = plan(a.vid, a.n)
    res_path = short_dir(a.vid, a.n) / "upload-result.json"
    res = json.loads(res_path.read_text()) if res_path.exists() else {}

    if a.update_meta:
        if "video_id" not in res:
            sys.exit("Short 還沒上傳過，無法 --update-meta。")
        print(f"預演更新 Short metadata：{res['video_id']}｜標題：{body['snippet']['title']}")
        if not a.go:
            print("這是預演，沒有連線。確認無誤後加 --go。")
            return
        yt = base_upload.service()
        before = yt.videos().list(part="status", id=res["video_id"]).execute()["items"][0]["status"]["privacyStatus"]
        yt.videos().update(part="snippet", body={"id": res["video_id"], "snippet": body["snippet"]}).execute()
        after = yt.videos().list(part="status", id=res["video_id"]).execute()["items"][0]["status"]["privacyStatus"]
        print(f"已更新 Short metadata（隱私維持 {before} -> {after}）")
        return

    print(f"Short 檔案：{video.relative_to(ROOT)}（{video.stat().st_size / 1048576:.1f} MB）" if video.exists() else f"Short 檔案：缺失 ({video})")
    print(f"標題：{body['snippet']['title']}")
    print(f"隱私：{PRIVACY}（固定私人）")
    if problems:
        print("問題：")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    if not a.go:
        print("這是預演，沒有連線。確認無誤後加 --go。")
        return

    from googleapiclient.http import MediaFileUpload
    yt = base_upload.service()
    if "video_id" not in res:
        media = MediaFileUpload(str(video), mimetype="video/mp4", resumable=True, chunksize=8 * 1024 * 1024)
        req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
        resp = None
        while resp is None:
            status, resp = req.next_chunk()
            if status:
                print(f"上傳進度：{int(status.progress() * 100)}%")
        vid_id = resp["id"]
        res = {
            "video_id": vid_id,
            "url": f"https://youtube.com/shorts/{vid_id}",
            "studio": f"https://studio.youtube.com/video/{vid_id}/edit",
            "privacy": PRIVACY,
            "uploaded_at": datetime.now(ZoneInfo(TZ)).isoformat(timespec="minutes"),
        }
        res_path.write_text(json.dumps(res, ensure_ascii=False, indent=1))
        print("Short 已上傳為私人：", res["url"])
        print("Studio 連結：", res["studio"])
        print("提醒：請於 Studio 設定「相關影片（Related Video）」連回原始長影片，確認沒問題後再執行 --schedule --go。")
    else:
        print("這支 Short 已經上傳過：", res["url"], res.get("studio", ""))


if __name__ == "__main__":
    main()
