"""批次修正**已公開舊影片**的說明欄（換掉死連結、首行加新片入口）。只改說明欄，不動標題、標籤、縮圖、隱私。

用法（<資料夾> 裡要先有 plan.json，範例見 state/ops/2026-12-27-yt-p0-1-dead-links/）：
    uv run python lib/fix_descriptions.py <資料夾> --backup      # 改之前：備份原始標題／說明／標籤＋近 28 天觀看＋UTM 基準 → before.json（已存在就拒絕覆寫）
    uv run python lib/fix_descriptions.py <資料夾>               # 預演（預設，等同 --dry-run）：印出每支的差異，檢查每個新連結都是 200
    uv run python lib/fix_descriptions.py <資料夾> --confirm     # 真的更新；逐支回讀驗證，明細寫 changes.json。可重跑，改過的會跳過
    uv run python lib/fix_descriptions.py <資料夾> --restore --confirm   # 還原成 before.json 的原始說明欄

plan.json：dead_domain（要清掉的網域）、entry（首行的新片入口：video_id、line）、videos（影片 ID → campaign、old、new；old 必須剛好出現一次）。
datasciocean.com 的連結自動依契約 6 附 UTM。首頁沒有點擊統計（沒有 data-metrics-slug），所以連結要指向文章頁，否則檢查不通過。
對外公開的改動：--confirm 前要先得到使用者同意。
"""
import argparse
import difflib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from utm import URL_RE, tag_text_urls  # noqa: E402

UTM_SUMMARY = "https://datasciocean-metrics.datasciocean.workers.dev/utm-summary?days=28"
SNIPPET_KEYS = ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")
UA = {"User-Agent": "Mozilla/5.0 (link-check)"}
LAG = 3   # YouTube Analytics 延遲天數


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def build(desc, item, plan):
    """回傳新的說明欄；對不上規則就丟 ValueError（寧可不改，也不改錯）。"""
    if desc.count(item["old"]) != 1:
        raise ValueError(f"原文出現 {desc.count(item['old'])} 次，應該剛好 1 次")
    new = tag_text_urls(item["new"], source="youtube", medium="description", campaign=item["campaign"])
    out = f"{plan['entry']['line']}\n\n{desc.replace(item['old'], new)}"
    if plan["dead_domain"] in out.lower():
        raise ValueError(f"改完仍有 {plan['dead_domain']}")
    if len(out.encode()) > 5000:
        raise ValueError("說明欄超過 5000 bytes")
    return out


def check_link(url):
    """回傳問題字串；None 表示直接 200（沒有轉址）且這一頁有點擊統計。"""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
            if r.status != 200 or r.url != url:
                return f"HTTP {r.status}，最後到 {r.url}"
            if not re.search(r"data-metrics-slug=[\"']?\w", r.read().decode("utf-8", "replace")):
                return "200，但這一頁沒有點擊統計，UTM 不會被記錄"
    except (urllib.error.URLError, TimeoutError) as e:
        return str(e)
    return None


def live_videos(yt, ids):
    out = {}
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,status,localizations,statistics", id=",".join(ids[k:k + 50])).execute()
        out.update({v["id"]: v for v in r["items"]})
    missing = set(ids) - set(out)
    if missing:
        sys.exit(f"線上找不到影片：{missing}")
    return out


def unchanged_part(v):
    """除了說明欄以外、更新前後必須一模一樣的東西。"""
    s = {k: v["snippet"].get(k) for k in SNIPPET_KEYS if k != "description"}
    s["thumbnails"] = sorted(v["snippet"].get("thumbnails", {}))
    return {"snippet": s, "status": v["status"], "loc_titles": {k: x["title"] for k, x in v.get("localizations", {}).items()}}


def scan_dead(yt, domain):
    """整個頻道說明欄（含各語言版本）仍有死網域的影片 ID。"""
    ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    pl, ids, tok = ch["contentDetails"]["relatedPlaylists"]["uploads"], [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    vs = live_videos(yt, ids)
    return [i for i in ids if domain in json.dumps([vs[i]["snippet"], vs[i].get("localizations")], ensure_ascii=False).lower()]


def backup(folder, plan, yt):
    path = folder / "before.json"
    if path.exists():
        sys.exit(f"{path} 已存在，不覆寫（它是改動前的唯一基準）")
    import analytics
    found = scan_dead(yt, plan["dead_domain"])
    if set(found) != set(plan["videos"]):
        sys.exit(f"線上含死網域的影片和 plan.json 不一致：只在線上 {set(found) - set(plan['videos'])}；只在 plan {set(plan['videos']) - set(found)}")
    ya = analytics.service()
    end = date.today() - timedelta(days=LAG)
    start = end - timedelta(days=27)
    target = plan["entry"]["video_id"]

    def q(vid, s, e, **kw):
        r = ya.reports().query(ids="channel==MINE", startDate=s.isoformat(), endDate=e.isoformat(), filters=kw.pop("filters", f"video=={vid}"), **kw).execute()
        return [dict(zip([h["name"] for h in r["columnHeaders"]], row)) for row in r.get("rows", [])]

    def stats(vid):
        return {"last_28d": (q(vid, start, end, metrics="views,estimatedMinutesWatched,averageViewPercentage,subscribersGained") or [{}])[0],
                "previous_28d_views": (q(vid, start - timedelta(days=28), start - timedelta(days=1), metrics="views") or [{}])[0].get("views", 0),
                "traffic_sources_28d": {r["insightTrafficSourceType"]: r["views"] for r in
                                        q(vid, start, end, metrics="views", dimensions="insightTrafficSourceType", sort="-views")}}

    live, videos = live_videos(yt, [*plan["videos"], target]), {}
    for vid in plan["videos"]:
        v = live[vid]
        videos[vid] = {"title": v["snippet"]["title"], "description": v["snippet"]["description"], "tags": v["snippet"].get("tags", []),
                       "published_at": v["snippet"]["publishedAt"], "privacy": v["status"]["privacyStatus"],
                       "lifetime_views": int(v["statistics"].get("viewCount", 0)), **stats(vid),
                       "raw": {k: v[k] for k in ("snippet", "status", "localizations") if k in v}}
    # 說明欄連結帶來的觀看歸在 RELATED_VIDEO，detail 是來源影片 ID
    related = q(target, start, end, metrics="views", dimensions="insightTrafficSourceDetail", sort="-views", maxResults=25,
                filters=f"video=={target};insightTrafficSourceType==RELATED_VIDEO")
    with urllib.request.urlopen(urllib.request.Request(UTM_SUMMARY, headers=UA), timeout=15) as r:
        utm = json.load(r)
    write(path, {"id": plan["id"], "captured_at": now(), "analytics_window": {"from": start.isoformat(), "to": end.isoformat()},
                 "total_views_28d": sum(v["last_28d"].get("views", 0) for v in videos.values()),
                 "total_views_previous_28d": sum(v["previous_28d_views"] for v in videos.values()),
                 "entry_target": {"video_id": target, "title": live[target]["snippet"]["title"], "lifetime_views": int(live[target]["statistics"].get("viewCount", 0)),
                                  **stats(target), "related_video_sources_28d": related},
                 "utm_summary_28d": utm, "videos": videos})
    print(f"已備份 {len(videos)} 支 → {path}")


def apply(folder, plan, yt, confirm, restore):
    before_path, log_path = folder / "before.json", folder / "changes.json"
    if not before_path.exists():
        sys.exit("還沒有 before.json：先跑 --backup，沒有基準不准改")
    before = json.loads(before_path.read_text())["videos"]
    target = plan["entry"]["video_id"]
    live = live_videos(yt, [*plan["videos"], target])
    problems, todo = [], []
    if live[target]["status"]["privacyStatus"] != "public":
        problems.append(f"新片入口 {target} 不是公開影片")
    for vid, item in plan["videos"].items():
        cur, orig = live[vid]["snippet"]["description"], before[vid]["description"]
        try:
            fixed = build(orig, item, plan)
        except ValueError as e:
            problems.append(f"{vid}：{e}")
            continue
        src, dst = (fixed, orig) if restore else (orig, fixed)
        if cur == dst:
            print(f"= {vid} 已經是目標內容，跳過")
        elif cur != src:
            problems.append(f"{vid}：線上說明欄和備份不同（有人改過），不動")
        else:
            todo.append((vid, cur, dst))
    urls = [] if restore else sorted({m.group(0) for _, _, d in todo for m in URL_RE.finditer(d)})
    with ThreadPoolExecutor(8) as ex:
        for u, bad in zip(urls, ex.map(check_link, urls)):
            print(f"{'✗' if bad else '✓ 200'} {u}{'  ' + bad if bad else ''}")
            if bad:
                problems.append(f"{u}：{bad}")
    for vid, old, new in todo:
        print(f"\n~ {vid} {live[vid]['snippet']['title']}")
        print("\n".join(x for x in difflib.unified_diff(old.split("\n"), new.split("\n"), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))))
    print(f"\n待改 {len(todo)} 支；連結 {len(urls)} 個；問題 {len(problems)} 個")
    if problems:
        sys.exit("\n".join("✗ " + p for p in problems) + "\n有問題，全部不改。")
    if not confirm:
        print("這是預演，沒有改任何東西。確認無誤後加 --confirm。")
        return
    log = json.loads(log_path.read_text()) if log_path.exists() else []
    for vid, old, new in todo:
        s = live[vid]["snippet"]
        # 只送 snippet；沒送的可寫欄位會被清空，所以標題、標籤、分類、語言原樣帶回。status 完全不送
        yt.videos().update(part="snippet", body={"id": vid, "snippet": {**{k: s[k] for k in SNIPPET_KEYS if k in s}, "description": new}}).execute()
        log.append({"video_id": vid, "title": s["title"], "action": "restore" if restore else "fix", "updated_at": now(), "verified": False,
                    "description_before": old, "description_after": new})
        write(log_path, log)   # 先記再驗，中途失敗也查得到改過哪支
        for _ in range(5):     # 剛寫入時回讀可能還沒同步
            after = live_videos(yt, [vid])[vid]
            if after["snippet"]["description"] == new:
                break
            time.sleep(3)
        if after["snippet"]["description"] != new:
            sys.exit(f"{vid}：回讀的說明欄和送出的不同，停止。請到 Studio 檢查")
        if unchanged_part(after) != unchanged_part(live[vid]):
            sys.exit(f"{vid}：說明欄以外的欄位變了，停止。\n前 {unchanged_part(live[vid])}\n後 {unchanged_part(after)}")
        log[-1]["verified"] = True
        write(log_path, log)
        print(f"✓ {vid} 已更新並回讀驗證（其他欄位沒變）")
    print(f"頻道上仍含 {plan['dead_domain']} 的影片：{scan_dead(yt, plan['dead_domain']) or '0 支'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="只預演（預設）")
    mode.add_argument("--confirm", action="store_true", help="真的更新線上說明欄（先得到使用者同意）")
    ap.add_argument("--backup", action="store_true", help="改之前備份原始內容與基準")
    ap.add_argument("--restore", action="store_true", help="還原成 before.json 的說明欄（一樣要加 --confirm 才會改）")
    a = ap.parse_args()
    if a.backup and (a.confirm or a.restore):
        ap.error("--backup 要單獨跑")
    plan = json.loads((a.folder / "plan.json").read_text())
    from upload import service
    yt = service()
    if a.backup:
        backup(a.folder, plan, yt)
    else:
        apply(a.folder, plan, yt, a.confirm, a.restore)


if __name__ == "__main__":
    main()
