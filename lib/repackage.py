"""重包裝**已公開影片**的標題（含英文、簡體翻譯標題）與縮圖。說明欄、標籤、分類、隱私一律原樣帶回並逐支回讀比對。

用法（<資料夾> 裡要先有 plan.json，範例見 state/ops/2026-12-28-yt-p0-3-repackage/）：
    uv run python lib/repackage.py <資料夾> --backup              # 改之前：線上標題／說明／標籤／翻譯、縮圖檔、28 天曝光／觀看／點閱率 → before.json（已存在就拒絕覆寫）
    uv run python lib/repackage.py <資料夾>                       # 預演（預設）：檢查規格、印出每支改前改後，不改任何東西
    uv run python lib/repackage.py <資料夾> --confirm             # 真的更新；逐支回讀驗證，明細寫 changes.json。可重跑，改過的會跳過
    uv run python lib/repackage.py <資料夾> --restore --confirm   # 一鍵還原成備份的標題與縮圖（不加 --confirm 是預演）
    以上都可加 --only <YouTube ID>…，只處理其中幾支

plan.json：window（基準期間 from、to）、videos（YouTube ID → slug、title、localizations 的翻譯標題、thumbnail 新縮圖、thumbnail_before 目前縮圖的原始檔、evidence 承諾在片中哪幾句）。
對外公開的改動：--confirm 前要先得到使用者同意。改完要同步 videos/<slug>/upload.json，否則下次 upload.py --update-meta 會把舊標題蓋回去。
"""
import argparse
import json
import shutil
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix_descriptions import SNIPPET_KEYS, live_videos, now, write  # noqa: E402
from paths import ROOT  # noqa: E402

MAX_BYTES, SIZE = 2 * 1024 * 1024, (1280, 720)


def titles(v):
    """一支影片的所有標題：預設語言放在 title，其他語言放在 localizations。"""
    dl = v["snippet"].get("defaultLanguage")
    return {"title": v["snippet"]["title"], "localizations": {k: x["title"] for k, x in v.get("localizations", {}).items() if k != dl}}


def everything_else(v):
    """標題以外、更新前後必須一模一樣的東西。"""
    return {"snippet": {k: v["snippet"].get(k) for k in SNIPPET_KEYS if k != "title"}, "status": v["status"],
            "loc_descriptions": {k: x.get("description") for k, x in v.get("localizations", {}).items()}}


def check_png(path):
    from PIL import Image
    if not path.exists():
        return f"找不到縮圖 {path}"
    with Image.open(path) as im:
        if im.format != "PNG" or im.size != SIZE:
            return f"{path.name} 要是 1280×720 PNG，現在是 {im.format} {im.size}"
    return f"{path.name} 超過 2MB" if path.stat().st_size >= MAX_BYTES else None


def check_item(item, root=ROOT):
    """規格問題清單：標題長度與字元、縮圖規格、evidence 的句子真的在腳本裡。"""
    out = []
    for t in [item["title"], *item["localizations"].values()]:
        if len(t) > 100 or "<" in t or ">" in t:
            out.append(f"標題超過 100 字元或含 < >：{t}")
    out += [p for p in [check_png(root / item["thumbnail"])] if p]
    old = root / item["thumbnail_before"]      # 舊圖有 1920×1080 的，只要能原樣傳回去就好
    if not old.exists() or old.stat().st_size >= MAX_BYTES:
        out.append(f"還原用的舊縮圖不存在或超過 2MB：{old.name}")
    script = (root / "videos" / item["slug"] / "script.json").read_text()
    ids = set()

    def walk(o):
        if isinstance(o, dict):
            if "display" in o:
                ids.add(o.get("id"))
            for x in o.values():
                walk(x)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(json.loads(script))
    for part in ("title", "thumbnail"):
        refs = item["evidence"].get(part) or []
        if not refs or set(refs) - ids:
            out.append(f"{part} 的 evidence 沒寫或句子不存在：{sorted(set(refs) - ids)}")
    return out


def backup(folder, plan, yt):
    path = folder / "before.json"
    if path.exists():
        sys.exit(f"{path} 已存在，不覆寫（它是改動前的唯一基準）")
    import analytics
    start, end = (date.fromisoformat(plan["window"][k]) for k in ("from", "to"))
    live, ya = live_videos(yt, list(plan["videos"])), analytics.service()
    _, rows = analytics.reach_rows()
    if max(d for d, _ in rows) < end.strftime("%Y%m%d"):
        sys.exit("reach 報表還沒涵蓋到基準期間的最後一天")
    reach = analytics.reach_window(rows, start, end)

    def q(vid, **kw):
        r = ya.reports().query(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(), filters=f"video=={vid}", **kw).execute()
        return [dict(zip([h["name"] for h in r["columnHeaders"]], x)) for x in r.get("rows", [])]
    (folder / "thumbs-before").mkdir(exist_ok=True)
    videos = {}
    for vid, item in plan["videos"].items():
        v = live[vid]
        orig = folder / "thumbs-before" / f"{vid}.png"
        shutil.copyfile(ROOT / item["thumbnail_before"], orig)
        url = v["snippet"]["thumbnails"]["maxres"]["url"]
        with urllib.request.urlopen(url, timeout=20) as r:      # 線上實際顯示的版本（YouTube 壓過的 JPG），留作證據
            orig.with_name(f"{vid}-live.jpg").write_bytes(r.read())
        videos[vid] = {"slug": item["slug"], **titles(v), "privacy": v["status"]["privacyStatus"], "published_at": v["snippet"]["publishedAt"],
                       "thumbnail": f"thumbs-before/{vid}.png", "lifetime_views": int(v["statistics"].get("viewCount", 0)),
                       "reach_28d": reach.get(vid, {"impressions": 0, "clicks": 0, "ctr": None, "days": 0}),
                       "last_28d": (q(vid, metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained") or [{}])[0],
                       "traffic_sources_28d": {r["insightTrafficSourceType"]: r["views"] for r in
                                               q(vid, metrics="views", dimensions="insightTrafficSourceType", sort="-views")},
                       "raw": {k: v[k] for k in ("snippet", "status", "localizations") if k in v}}
    pool = analytics.pooled_ctr([v["reach_28d"] for v in videos.values()])
    write(path, {"id": plan["id"], "captured_at": now(), "window": plan["window"], "pooled_28d": pool,
                 "total_views_28d": sum(v["last_28d"].get("views", 0) for v in videos.values()), "videos": videos})
    print(f"已備份 {len(videos)} 支 → {path}\n  合併：{analytics.fmt_ctr(pool)}")


def retitle(yt, vid, live, want):
    """只改標題：snippet 其他欄位與各語言說明欄原樣帶回；status 完全不送。"""
    s, dl = live["snippet"], live["snippet"].get("defaultLanguage")
    locs = {k: dict(x) for k, x in live.get("localizations", {}).items()}
    for k, t in want["localizations"].items():
        locs[k]["title"] = t
    if dl in locs:
        locs[dl]["title"] = want["title"]
    yt.videos().update(part="snippet,localizations", body={
        "id": vid, "snippet": {**{k: s[k] for k in SNIPPET_KEYS if k in s}, "title": want["title"]}, "localizations": locs}).execute()
    for _ in range(5):     # 剛寫入時回讀可能還沒同步
        after = live_videos(yt, [vid])[vid]
        if titles(after) == want:
            break
        time.sleep(3)
    if titles(after) != want:
        sys.exit(f"{vid}：回讀的標題和送出的不同，停止。請到 Studio 檢查：{titles(after)}")
    if everything_else(after) != everything_else(live):
        sys.exit(f"{vid}：標題以外的欄位變了，停止。請到 Studio 檢查，原始內容在 before.json 的 raw")


def set_thumbnail(yt, vid, png):
    from googleapiclient.http import MediaFileUpload
    r = yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(png), mimetype="image/png")).execute()
    if not r.get("items"):
        sys.exit(f"{vid}：縮圖沒有設定成功，停止")


def apply(folder, plan, yt, confirm, restore):
    before_path, log_path = folder / "before.json", folder / "changes.json"
    if not before_path.exists():
        sys.exit("還沒有 before.json：先跑 --backup，沒有基準不准改")
    before = json.loads(before_path.read_text())["videos"]
    log = json.loads(log_path.read_text()) if log_path.exists() else []
    live, problems, todo = live_videos(yt, list(plan["videos"])), [], []
    for vid, item in plan["videos"].items():
        problems += [f"{vid}：{p}" for p in check_item(item)]
        old = {k: before[vid][k] for k in ("title", "localizations")}
        new = {"title": item["title"], "localizations": item["localizations"]}
        if set(new["localizations"]) != set(old["localizations"]):
            problems.append(f"{vid}：翻譯標題的語言和線上不同：{sorted(old['localizations'])}")
        cur, (src, dst) = titles(live[vid]), (new, old) if restore else (old, new)
        if cur not in (src, dst):
            problems.append(f"{vid}：線上標題和備份、計畫都不同（有人改過），不動：{cur}")
        if live[vid]["status"] != before[vid]["raw"]["status"]:
            problems.append(f"{vid}：隱私等狀態和備份不同，不動")
        # API 讀不到目前是哪張縮圖，所以看 changes.json 最後一次成功設定的紀錄；沒有紀錄就是備份時的原圖
        last = next((x["thumbnail"] for x in reversed(log) if x["video_id"] == vid and x.get("thumbnail")), "before")
        want_thumb = "before" if restore else "after"
        png = folder / before[vid]["thumbnail"] if restore else ROOT / item["thumbnail"]
        do_title, do_thumb = cur != dst, last != want_thumb
        print(f"\n{'~' if do_title or do_thumb else '='} {item['slug']} {vid}（{live[vid]['status']['privacyStatus']}）")
        for k, a, b in [("標題", cur["title"], dst["title"])] + [(k, cur["localizations"].get(k), t) for k, t in dst["localizations"].items()]:
            print(f"  [{k}] {b}（不變）" if a == b else f"  [{k}] - {a}\n  [{k}] + {b}")
        print(f"  [縮圖] {png}" + ("" if do_thumb else "（已設定，跳過）"))
        if do_title or do_thumb:
            todo.append((vid, dst if do_title else None, png if do_thumb else None, want_thumb))
    print(f"\n待改 {len(todo)} 支；問題 {len(problems)} 個")
    if problems:
        sys.exit("\n".join("✗ " + p for p in problems) + "\n有問題，全部不改。")
    if not confirm:
        print("這是預演，沒有改任何東西。確認無誤後加 --confirm。")
        return
    for vid, want, png, want_thumb in todo:
        entry = {"video_id": vid, "slug": plan["videos"][vid]["slug"], "action": "restore" if restore else "repackage", "started_at": now(),
                 "titles_before": titles(live[vid]), "titles_after": want, "thumbnail": None, "done": False}
        log.append(entry)
        write(log_path, log)       # 先記再改，中途失敗也查得到改過哪支
        if want:
            retitle(yt, vid, live[vid], want)
        if png:
            set_thumbnail(yt, vid, png)
            entry["thumbnail"] = want_thumb
            write(log_path, log)
        if everything_else(live_videos(yt, [vid])[vid]) != everything_else(live[vid]):
            sys.exit(f"{vid}：標題以外的欄位變了，停止。請到 Studio 檢查")
        entry.update(done=True, finished_at=now())
        write(log_path, log)
        print(f"✓ {vid} 已更新並回讀驗證（說明欄、標籤、隱私沒變）")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--backup", action="store_true", help="改之前備份原始標題、縮圖與 28 天基準")
    ap.add_argument("--confirm", action="store_true", help="真的更新線上標題與縮圖（先得到使用者同意）")
    ap.add_argument("--restore", action="store_true", help="還原成備份的標題與縮圖（一樣要加 --confirm 才會改）")
    ap.add_argument("--only", nargs="+", metavar="YouTube_ID", help="只處理這幾支")
    a = ap.parse_args()
    if a.backup and (a.confirm or a.restore or a.only):
        ap.error("--backup 要單獨跑")
    plan = json.loads((a.folder / "plan.json").read_text())
    if a.only:
        if set(a.only) - set(plan["videos"]):
            ap.error("--only 的影片不在 plan.json")
        plan["videos"] = {k: v for k, v in plan["videos"].items() if k in a.only}
    from upload import service
    yt = service()
    if a.backup:
        backup(a.folder, plan, yt)
    else:
        apply(a.folder, plan, yt, a.confirm, a.restore)


if __name__ == "__main__":
    main()
