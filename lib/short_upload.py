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

一長片拆 2 支 Short 時，第 2 支（videos/<id>/short-2/）的每個指令都加 `--n 2`；不加就是第 1 支（short/）。
第 2 支預設排在主片公開後 +3 天 09:00，而且至少晚第 1 支 2 天。
"""
from __future__ import annotations

import argparse
import json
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
    a = ap.parse_args()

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
