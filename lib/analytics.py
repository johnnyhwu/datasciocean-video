"""發布後的成效追蹤：發布滿 7 天、28 天各抓一次 YouTube Analytics，存成 videos/<id>/d7.json、d28.json，並對照影片段落。

使用者 2026-11-16：成效「要由你自己 track」。Agent 沒辦法自己醒來，所以做法是：
每次開始工作都先跑 `--due`（AGENTS.md「每次開始工作先做三件事」），有到期的就抓，抓完把結果講給使用者聽。

用法：
    uv run python lib/analytics.py --due            # 列出每支已發布影片的 d7、d28 狀態（不連線）
    uv run python lib/analytics.py <影片 ID> d7      # 抓公開當天＋之後 7 個完整日的數據（d28：28 個）
    uv run python lib/analytics.py <影片 ID> d7 --show   # 只印已經存好的結果
    uv run python lib/analytics.py --overview       # 頻道總覽：最近 28 天哪些影片帶來觀看與訂閱＋我們每支影片的累計
    uv run python lib/analytics.py --triage-48h     # 48 小時包裝急診：公開 36～72 小時（沒診斷過的補到 120 小時）的長片，判換包裝還是檢討開頭
    uv run python lib/analytics.py --triage-48h <影片 ID>… [--show]   # 指定影片，不管時數；--show 只印存好的結果
    uv run python lib/analytics.py --ctr <影片 ID>… --since 2026-12-29 --until 2027-01-25   # 跨片合併點閱率＋95% 區間＋樣本數閘門（判讀實驗用）

只讀取（範圍 yt-analytics.readonly），授權存在 secrets/youtube_analytics_token.json（不進 git）。設定見 docs/youtube-upload.md。
曝光次數與點閱率：Analytics API 沒有，改用 Reporting API 的 reach 報表（`reach()`，`--overview` 會一起抓）。
GCP 專案要啟用兩個 API：YouTube Analytics API、YouTube Reporting API。
數據大約延遲 2～3 天，所以發布後第 N+3 天才算到期。
「一天」以 YouTube 報表的太平洋時間為準（`yt_day()`）：台北 09:00 公開，公開當天是太平洋的前一天。
"""
import argparse
import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ROOT, SHORT_DIRS, video_dir  # noqa: E402

SCOPES = ["https://www.googleapis.com/auth/yt-analytics.readonly"]
SECRET = ROOT / "secrets/youtube_client_secret.json"
TOKEN = ROOT / "secrets/youtube_analytics_token.json"
WINDOWS = {"d7": 7, "d28": 28}
LAG = 3   # 數據延遲的天數
# 樣本數閘門（YT-P0-4，2026-12-28；規則見 state/experiments.md「樣本數閘門」）
MIN_IMPRESSIONS = 2000   # 合併曝光不到這個數，點閱率只記「樣本不足」
MIN_VIEWS = 100          # 觀看不到這個數，留存（看完比例、流失位置）不判
# 48 小時包裝急診（YT-P1-10；規則見 retrospective skill 第 1.2 節）。這是「要不要動手」的門檻，不是實驗判讀
TRIAGE_HOURS = (36, 72)      # 正常診斷的時段
TRIAGE_LATE = 120            # reach 報表晚 1～2 天，沒診斷過的補到這個時數
TRIAGE_IMPRESSIONS = 100     # 「高曝光」：兩三天就拿到以往長片 28 天的平均曝光（v002～v004 平均 99）
BASE_CTR = 0.0223            # 長片合併點閱率基準（state/experiments.md 的 E1，v001～v010）
HOOK_DROP = 0.30             # 前 30 秒流失到這個比例算急跌（和 E4 的門檻相同）
YT_DAY = ZoneInfo("America/Los_Angeles")   # YouTube 報表的「一天」是太平洋時間：台北 09:00 公開，算在前一天


def releases():
    """[(影片 ID, 公開時間 datetime, YouTube ID)]"""
    out = []
    for d in sorted((ROOT / "videos").iterdir()):
        st, up = d / "state.json", d / "upload-result.json"
        if not st.exists() or not up.exists():
            continue
        s, r = json.loads(st.read_text()), json.loads(up.read_text())
        if s.get("status") == "已發布" and s.get("published_at"):
            out.append((d.name, datetime.fromisoformat(s["published_at"]).astimezone(), r["video_id"]))
        elif r.get("scheduled_at") and datetime.fromisoformat(r["scheduled_at"]) <= datetime.now().astimezone():
            # 排程時間已過、狀態還沒改：照排程時間算（提醒：跑 state.py set <id> 已發布）
            print(f"提醒：{d.name} 已在 {r['scheduled_at']} 排程公開，請跑 state.py set {d.name} 已發布", file=sys.stderr)
            out.append((d.name, datetime.fromisoformat(r["scheduled_at"]).astimezone(), r["video_id"]))
    return out


def published():
    """公開日期是台北日期，只用來顯示；查 YouTube 報表的起日要用 yt_day()。"""
    return [(n, at.date(), v) for n, at, v in releases()]


def yt_day(at):
    """公開時間（有時區的 datetime）落在 YouTube 報表的哪一天。用台北日期當起日會漏掉公開當天的觀看（v012 少算 120 多次）。"""
    return at.astimezone(YT_DAY).date()


def window_days(at, window):
    """d7／d28 的 (起日, 迄日, 到期日)。起迄是太平洋日期：公開當天（通常不滿一天）＋之後 N 個完整日。
    到期日是台北日期：太平洋的迄日在台北的隔天下午才結束，所以多加 1 天，再加數據延遲。"""
    start = yt_day(at)
    end = start + timedelta(days=WINDOWS[window])
    return start, end, end + timedelta(days=1 + LAG)


def _short_ids(short):
    """一個 short/（或 short-2/）資料夾裡記過的 YouTube 影片 ID：upload-result.json 的 video_id、handoff.json 的 yt_short_url。
    handoff.json 的 video_id 是主片的資料夾名稱（契約欄位），不是 YouTube ID，不能拿來對照。"""
    ids = set()
    res, hand = short / "upload-result.json", short / "handoff.json"
    if res.exists():
        ids.add(json.loads(res.read_text()).get("video_id"))
    if hand.exists():
        m = re.search(r"(?:/shorts/|youtu\.be/|[?&]v=)([\w-]{11})", json.loads(hand.read_text()).get("yt_short_url") or "")
        ids.add(m and m.group(1))
    return ids - {None, ""}


def _short_dirs():
    """所有影片的衍生 Short 資料夾：short/，以及一長片拆 2 支時的 short-2/。"""
    return sorted(d for name in SHORT_DIRS.values() for d in (ROOT / "videos").glob(f"*/{name}"))


def ours_by_id():
    """YouTube 影片 ID → 我們的名稱：長片是 `<影片 ID>`，衍生 Short 是 `<影片 ID> (short)`，第 2 支是 `<影片 ID> (short-2)`。"""
    out = {v: n for n, _, v in published()}
    for short in _short_dirs():
        for i in _short_ids(short):
            out.setdefault(i, f"{short.parent.name} ({short.name})")
    return out


def _short_published(short):
    """這支 Short 的公開日期；還沒公開或沒上傳過回 None。upload-result.json 的 privacy 在排程公開後不會自己更新，所以先看排程時間。"""
    p = short / "upload-result.json"
    if not p.exists():
        return None
    r = json.loads(p.read_text())
    if r.get("scheduled_at"):
        return datetime.fromisoformat(r["scheduled_at"]).date()
    if r.get("privacy") == "public" and r.get("uploaded_at"):
        return datetime.fromisoformat(r["uploaded_at"]).date()
    return None


def related_video_warnings(sources, to, fetched_at, short_views=None):
    """Short 已公開、長片卻沒有任何 Short 連結流量（SHORTS_CONTENT_LINKS）時，回傳要印的警告。

    「相關影片」只能在 Studio 人工綁定，API 讀不到有沒有綁，只能從長片的流量反推；0 也可能只是 Short 觀看太少，所以是提醒、不是判定。
    sources：{長片的影片 ID: {流量來源: 觀看數}}；to：數據涵蓋到哪一天；short_views：{Short 的 YouTube ID: 觀看數}，沒有就不印觀看數。
    數據涵蓋不到的 Short（剛公開，或 d7 抓太早）不警告。"""
    covered = min(date.fromisoformat(to), datetime.fromisoformat(fetched_at).date() - timedelta(days=LAG))
    out = []
    for short in _short_dirs():
        vid, pub = short.parent.name, _short_published(short)
        if vid not in sources or pub is None or pub > covered or sources[vid].get("SHORTS_CONTENT_LINKS"):
            continue
        yt = json.loads((short / "upload-result.json").read_text()).get("video_id", "")
        n = (short_views or {}).get(yt)
        seen = f"、觀看 {n} 次" if n is not None else ""
        out.append(f"⚠️  {vid} ({short.name}) 已於 {pub.isoformat()} 公開{seen}，但長片的 Short 連結流量（SHORTS_CONTENT_LINKS）是 0："
                   f"可能漏綁「相關影片」。請到 YouTube Studio 確認並補綁長片：https://studio.youtube.com/video/{yt}/edit"
                   "（API 不能代設；已經綁好的話，就是 Short 觀看太少或片尾沒讓人點）")
    return out


def due(today=None):
    today = today or date.today()
    rows = []
    for vid, at, _ in releases():
        for w in WINDOWS:
            ready = window_days(at, w)[2]
            have = (video_dir(vid) / f"{w}.json").exists()
            rows.append((vid, w, "已抓" if have else ("到期" if today >= ready else f"{ready.isoformat()} 到期")))
    return rows


# ---- 48 小時包裝急診 ----

def triage_due(now=None):
    """該急診的長片：[(影片 ID, 公開幾小時, 是不是補診)]。已經存過 triage48.json 的不列。"""
    now = now or datetime.now().astimezone()
    out = []
    for vid, at, _ in releases():
        h = (now - at).total_seconds() / 3600
        if TRIAGE_HOURS[0] <= h <= TRIAGE_LATE and not (video_dir(vid) / "triage48.json").exists():
            out.append((vid, h, h > TRIAGE_HOURS[1]))
    return out


def diagnose(impressions, clicks, views=0, lost30=None):
    """急診判別（純計算）→ {"verdict", "reasons"}。impressions 是 None 代表報表還沒到。

    點閱率低：95% 區間上限低於基準才算（和 state/experiments.md「樣本數閘門」的判法相同），100 次曝光 0 點擊還不算低。
    點閱率不低：點估計 ≥ 基準就看開頭，因為「檢討開頭」不改線上的東西，誤判成本低。"""
    if impressions is None:
        return {"verdict": "wait", "reasons": ["reach 報表還沒涵蓋到公開後第一個完整的一天"]}
    if impressions < TRIAGE_IMPRESSIONS:
        return {"verdict": "low_exposure", "reasons": [f"曝光 {impressions} < {TRIAGE_IMPRESSIONS}：YouTube 還沒推，看不出包裝好壞"]}
    ctr, (lo, hi) = clicks / impressions, wilson(clicks, impressions)
    rate = f"曝光 {impressions}、點閱率 {ctr * 100:.2f}%（95% 區間 {lo * 100:.2f}%～{hi * 100:.2f}%），基準 {BASE_CTR * 100:.2f}%"
    if hi < BASE_CTR:
        return {"verdict": "repackage", "reasons": [rate + "：區間上限低於基準"]}
    if ctr < BASE_CTR:
        return {"verdict": "unclear", "reasons": [rate + "：偏低，但區間還包含基準"]}
    if lost30 is None:
        return {"verdict": "no_retention", "reasons": [rate, "沒有留存曲線（觀看太少時 YouTube 不提供），開頭無法判斷"]}
    drop = f"前 30 秒流失 {lost30 * 100:.0f} 個百分點（門檻 {HOOK_DROP * 100:.0f}）"
    if lost30 < HOOK_DROP:
        return {"verdict": "ok", "reasons": [rate, drop]}
    if views < MIN_VIEWS:
        return {"verdict": "hook_hint", "reasons": [rate, drop, f"觀看 {views} < {MIN_VIEWS}，只當線索"]}
    return {"verdict": "hook", "reasons": [rate, drop]}


TRIAGE_ACTION = {
    "wait": "數據還沒到，沒有存檔。明天再跑一次。",
    "low_exposure": "不要換包裝。檢查題目有沒有掛到大詞（select-topic 需求四題）、Short 的「相關影片」有沒有綁。",
    "repackage": "【高曝光低點閱率】建議立刻換備用縮圖／標題：先把下面的備用包裝給使用者看，同意後用 lib/repackage.py（先 --backup，可還原）。",
    "unclear": "先不換，等 d7 再看。",
    "no_retention": "包裝沒問題，先不動。d7 再看留存。",
    "ok": "包裝和開頭都沒有警訊，不動。",
    "hook_hint": "【點閱率不低、開頭可能急跌】樣本太少，先記成線索，d7 再確認。",
    "hook": "【點閱率不低、前 30 秒急跌】檢討開頭：對照 write-script「前 30 秒」逐條看哪一格沒做到。影片不能換檔，改的是下一支；也檢查標題承諾有沒有在前 15 秒接住。",
}


def triage(vid):
    """抓公開至今的曝光、點閱率、觀看與前 30 秒流失並診斷。數據夠才存 videos/<id>/triage48.json。"""
    at, video_id = next((a, v) for n, a, v in releases() if n == vid)
    start, today = yt_day(at), datetime.now(YT_DAY).date()
    _, rows = reach_rows()
    newest = max((d for d, _ in rows), default="")
    imp = clicks = None
    if newest >= (start + timedelta(days=1)).strftime("%Y%m%d"):     # 公開當天只有幾小時，至少要多一個完整的一天
        r = reach_window(rows, start).get(video_id, {"impressions": 0, "clicks": 0})
        imp, clicks = r["impressions"], r["clicks"]
    views, lost30 = 0, None
    if imp is not None:
        ya = service()
        q = lambda **kw: ya.reports().query(ids="channel==MINE", startDate=start.isoformat(), endDate=today.isoformat(),
                                            filters=f"video=={video_id}", **kw).execute().get("rows") or []
        views = (q(metrics="views") or [[0]])[0][0]
        curve = [(r[0], r[1]) for r in q(metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio", sort="elapsedVideoTimeRatio")]
        if curve:
            lost30 = by_scene(curve, json.loads((video_dir(vid) / "timeline.json").read_text()))[2]
    out = {"video": vid, "video_id": video_id, "published_at": at.isoformat(timespec="minutes"),
           "fetched_at": datetime.now().astimezone().isoformat(timespec="minutes"),
           "hours": round((datetime.now().astimezone() - at).total_seconds() / 3600, 1), "reach_until": newest,
           "impressions": imp, "clicks": clicks, "views": views, "lost_first_30s": lost30, **diagnose(imp, clicks, views, lost30)}
    if out["verdict"] != "wait":
        (video_dir(vid) / "triage48.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def show_triage(o):
    print(f"{o['video']} 48 小時急診（公開 {o['hours']:.0f} 小時，reach 報表到 {o['reach_until'] or '—'}，抓取 {o['fetched_at']}）")
    for r in o["reasons"]:
        print(f"  {r}")
    print(f"  → {TRIAGE_ACTION[o['verdict']]}")
    if o["verdict"] == "repackage":
        up = video_dir(o["video"]) / "upload.json"
        b = json.loads(up.read_text()).get("backup_package") if up.exists() else None
        print(f"  備用包裝：標題「{b.get('title', '—')}」、縮圖 {b.get('thumbnail', '—')}" if b
              else "  備用包裝：upload.json 沒有 backup_package，從 review/gate4.md 的標題候選與 thumbs/ 通過盲測的另一張挑")


def service(api="youtubeAnalytics", version="v2"):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    if not SECRET.exists():
        sys.exit(f"找不到 {SECRET.relative_to(ROOT)}。設定步驟見 docs/youtube-upload.md。")
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:
            creds = None
    if not creds or not creds.valid:
        print("瀏覽器會開啟 Google 授權頁（只要求「查看 YouTube 數據分析報表」），請選擇頻道所屬的帳號並按同意。")
        creds = InstalledAppFlow.from_client_secrets_file(str(SECRET), SCOPES).run_local_server(port=0)
        TOKEN.write_text(creds.to_json())
        TOKEN.chmod(0o600)
    return build(api, version, credentials=creds)


# ---- 曝光次數與點閱率：YouTube Reporting API 的 reach 報表（2025-09 起提供） ----
# Analytics API（即時查詢）沒有曝光與點閱率；Reporting API 有，但它是「每天產生一份 CSV」的批次報表：
# 第一次要建立一個報表工作（job），之後 YouTube 每天自動產生，約 2 天後開始有檔案。只讀取，範圍同樣是 yt-analytics.readonly。
REACH_TYPE = "channel_reach_basic_a1"
REACH_DIR = ROOT / "out" / "_channel" / "reach"   # 原始 CSV（不進 git）


def merge_reports(files):
    """合併每日 CSV → {(日期 YYYYMMDD, 影片 ID): (曝光, 點閱率)}。files：[(產生時間, CSV 文字)]。
    YouTube 會對同一天重發報表（回補／修正），同一天同一支影片**只取最新產生的那一份**；直接相加會重複計算（2026-12-28 前的曝光數因此高估）。"""
    import csv
    import io
    rows = {}
    for _, text in sorted(files, key=lambda f: f[0]):
        for row in csv.DictReader(io.StringIO(text)):
            rows[(row["date"], row["video_id"])] = (float(row.get("video_thumbnail_impressions") or 0),
                                                    float(row.get("video_thumbnail_impressions_ctr") or 0))
    return rows


def reach_window(rows, start=None, end=None):
    """每支影片在 start～end（含，date；None 表示不限）的曝光、點擊、點閱率與有數據的天數。"""
    lo, hi = (d.strftime("%Y%m%d") if d else None for d in (start, end))
    per = {}
    for (day, v), (imp, ctr) in rows.items():
        if (lo and day < lo) or (hi and day > hi):
            continue
        a = per.setdefault(v, [0.0, 0.0, 0])
        a[0] += imp
        a[1] += imp * ctr
        a[2] += 1
    return {v: {"impressions": int(i), "clicks": round(c), "ctr": round(c / i, 4) if i else None, "days": d} for v, (i, c, d) in per.items()}


def wilson(clicks, n, z=1.96):
    """點閱率的 95% 區間（Wilson；點擊很少時不會算出負數）。"""
    if not n:
        return None
    p, d = clicks / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** .5) / d
    return round(max(0, mid - half), 4), round(min(1, mid + half), 4)


def pooled_ctr(stats):
    """跨片合併點閱率：總點擊 ÷ 總曝光（不是各片點閱率的平均）。enough 為 False 時只能記「樣本不足」。"""
    n, k = sum(s["impressions"] for s in stats), sum(s["clicks"] for s in stats)
    return {"impressions": n, "clicks": k, "ctr": round(k / n, 4) if n else None, "ci95": wilson(k, n), "enough": n >= MIN_IMPRESSIONS}


def fmt_ctr(p):
    if not p["impressions"]:
        return "曝光 0：樣本不足"
    lo, hi = p["ci95"]
    gate = "可以判讀" if p["enough"] else f"樣本不足（曝光 < {MIN_IMPRESSIONS:,}，不判高低）"
    return f"曝光 {p['impressions']:,}、點擊 {p['clicks']}、點閱率 {p['ctr'] * 100:.2f}%（95% 區間 {lo * 100:.2f}%～{hi * 100:.2f}%）→ {gate}"


def reach_rows():
    """建立（如果還沒有）reach 報表工作、下載所有新報表，回傳 (報表份數, merge_reports 的結果)。"""
    yr = service("youtubereporting", "v1")
    jobs = yr.jobs().list().execute().get("jobs", [])
    job = next((j for j in jobs if j["reportTypeId"] == REACH_TYPE), None)
    if not job:
        job = yr.jobs().create(body={"reportTypeId": REACH_TYPE, "name": "datasciocean reach"}).execute()
        print(f"已建立報表工作 {REACH_TYPE}。YouTube 約 2 天後開始產生每日報表，之後再跑一次。")
    REACH_DIR.mkdir(parents=True, exist_ok=True)
    reps, tok = [], None
    while True:
        r = yr.jobs().reports().list(jobId=job["id"], pageToken=tok).execute()
        reps += r.get("reports", [])
        tok = r.get("nextPageToken")
        if not tok:
            break
    # 報表 60 天後會從線上消失，所以把產生時間記在本機索引，之後才排得出同一天哪份最新
    idx_path = REACH_DIR / "index.json"
    idx = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    for rep in reps:
        f = REACH_DIR / f"{rep['startTime'][:10]}_{rep['id']}.csv"
        idx[f.name] = rep["createTime"]
        if f.exists():
            continue
        resp, content = yr._http.request(rep["downloadUrl"])
        if int(resp.status) != 200:
            raise RuntimeError(f"下載 reach 報表失敗：HTTP {resp.status}")
        f.write_bytes(content)
    idx_path.write_text(json.dumps(idx, indent=1, sort_keys=True))
    return len(reps), merge_reports([(idx.get(f.name, ""), f.read_text()) for f in REACH_DIR.glob("*.csv")])


def reach():
    """每支影片的累計曝光與點閱率。"""
    n, rows = reach_rows()
    return {"reports": n, "videos": reach_window(rows)}


def by_scene(curve, timeline):
    """留存曲線（[(影片位置 0～1, 還在看的比例)]）對到場景與句子：每場開頭與結尾的留存、掉最多的幾個位置。"""
    total = timeline["duration"]
    at = lambda sec: next((v for r, v in curve if r * total >= sec), curve[-1][1])
    scenes = []
    for sc in timeline["scenes"]:
        a, b = at(sc["start"]), at(sc["start"] + sc["duration"])
        scenes.append({"id": sc["id"], "name": sc.get("name", ""), "start_s": round(sc["start"], 1), "len_s": round(sc["duration"], 1),
                       "retention_start": round(a, 3), "retention_end": round(b, 3), "lost": round(a - b, 3),
                       "lost_per_min": round((a - b) / max(sc["duration"], 1) * 60, 3)})
    sents = [(sc["start"] + s["start"], sc["id"], s["id"], s["display"]) for sc in timeline["scenes"] for s in sc["sentences"]]
    drops = []
    for (r0, v0), (r1, v1) in zip(curve, curve[1:]):
        sec = r1 * total
        near = max((x for x in sents if x[0] <= sec), default=sents[0], key=lambda x: x[0])
        drops.append({"at_s": round(sec, 1), "drop": round(v0 - v1, 4), "scene": near[1], "sentence": near[2], "text": near[3]})
    # 開頭 30 秒的流失另外看（每支影片開頭都掉最多），之後的才排名
    after = sorted([d for d in drops if d["at_s"] > 30], key=lambda d: -d["drop"])[:8]
    first30 = round(curve[0][1] - at(30), 3)
    return scenes, after, first30


def fetch(vid, window):
    at, video_id = next((a, v) for n, a, v in releases() if n == vid)
    start, end, ready = window_days(at, window)
    if date.today() < ready:
        print(f"提醒：{window} 的數據要到 {ready.isoformat()} 才完整，現在抓到的是部分數據。")
    ya = service()
    q = lambda **kw: ya.reports().query(ids="channel==MINE", startDate=start.isoformat(), endDate=end.isoformat(),
                                        filters=f"video=={video_id}", **kw).execute()
    tot = q(metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares")
    names = [h["name"] for h in tot["columnHeaders"]]
    totals = dict(zip(names, tot["rows"][0])) if tot.get("rows") else {}
    ret = q(metrics="audienceWatchRatio,relativeRetentionPerformance", dimensions="elapsedVideoTimeRatio", sort="elapsedVideoTimeRatio")
    curve = [(r[0], r[1]) for r in ret.get("rows", [])]
    rel = [(r[0], r[2]) for r in ret.get("rows", [])]
    src = q(metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views")
    daily = q(metrics="views,estimatedMinutesWatched", dimensions="day", sort="day")
    out = {"video": vid, "video_id": video_id, "window": window, "from": start.isoformat(), "to": end.isoformat(),
           "fetched_at": datetime.now().astimezone().isoformat(timespec="minutes"), "totals": totals,
           "impressions_ctr": None, "_ctr_note": "來自 Reporting API 的 reach 報表（發布至今累計）；None 表示報表還沒產生",
           "traffic_sources": [dict(zip(["source", "views", "minutes"], r)) for r in src.get("rows", [])],
           "daily": [dict(zip(["day", "views", "minutes"], r)) for r in daily.get("rows", [])],
           "retention": curve, "relative_retention": rel}
    try:
        out["impressions_ctr"] = reach()["videos"].get(video_id)
    except Exception as e:  # noqa: BLE001
        out["_ctr_note"] = f"reach 報表沒抓到：{str(e)[:160]}"
    if curve:
        tl = json.loads((video_dir(vid) / "timeline.json").read_text())
        out["scenes"], out["steepest_drops"], out["lost_first_30s"] = by_scene(curve, tl)
    (video_dir(vid) / f"{window}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def overview(days=28):
    """整個頻道最近 days 天的總覽，加上我們每支已發布影片從發布到現在的累計。存成 state/performance.json，歷史附加在 state/performance.jsonl。
    目的：每支影片做完（使用者按公開後）、選下一個題目之前，看哪支帶來觀看和訂閱，帶進選題和包裝。"""
    end = date.today() - timedelta(days=LAG)
    start = end - timedelta(days=days - 1)
    ya = service()
    q = lambda s, e, **kw: ya.reports().query(ids="channel==MINE", startDate=s.isoformat(), endDate=e.isoformat(), **kw).execute()
    row = lambda r: dict(zip([h["name"] for h in r["columnHeaders"]], r["rows"][0])) if r.get("rows") else {}
    chan = row(q(start, end, metrics="views,estimatedMinutesWatched,subscribersGained,subscribersLost"))
    ours = ours_by_id()
    top = q(start, end, metrics="views,estimatedMinutesWatched,averageViewPercentage,subscribersGained", dimensions="video", sort="-views", maxResults=25)
    by_video = [dict(zip(["video_id", "views", "minutes", "avg_pct", "subs"], r), ours=ours.get(r[0])) for r in top.get("rows", [])]
    src = q(start, end, metrics="views", dimensions="insightTrafficSourceType", sort="-views")
    mine = []
    for vid, at, video_id in releases():
        first = yt_day(at)
        t = row(q(first, max(first, end), metrics="views,estimatedMinutesWatched,averageViewPercentage,subscribersGained", filters=f"video=={video_id}"))
        title = json.loads((video_dir(vid) / "upload.json").read_text()).get("title", "") if (video_dir(vid) / "upload.json").exists() else ""
        mine.append({"video": vid, "title": title, "published": at.date().isoformat(), "from": first.isoformat(), "days": (end - first).days + 1, **t})
    for m, (_, _, video_id) in zip(mine, published()):
        first = date.fromisoformat(m["from"])
        s = q(first, max(first, end), metrics="views",
              dimensions="insightTrafficSourceType", filters=f"video=={video_id}", sort="-views")
        m["traffic_sources"] = dict(s.get("rows", []))
        v = m.get("views") or 0
        m["subs_per_1k_views"] = round(1000 * (m.get("subscribersGained") or 0) / v, 1) if v else None
    try:
        rc = reach()
        for m, (_, _, video_id) in zip(mine, published()):
            m["reach"] = rc["videos"].get(video_id)
        for v in by_video:
            v["reach"] = rc["videos"].get(v["video_id"])
        reach_note = f"reach 報表 {rc['reports']} 份"
    except Exception as e:  # noqa: BLE001 — reach 抓不到不影響其他數字
        reach_note = f"reach 報表沒抓到：{str(e)[:200]}"
    out = {"fetched_at": datetime.now().astimezone().isoformat(timespec="minutes"), "from": start.isoformat(), "to": end.isoformat(),
           "channel": chan, "traffic_sources": [dict(zip(["source", "views"], r)) for r in src.get("rows", [])],
           "top_videos": by_video, "ours_lifetime": mine, "reach_note": reach_note,
           "_note": "top_videos 的 ours：長片是影片 ID，衍生 Short 是「影片 ID (short)」（第 2 支是 (short-2)），為空的是頻道轉型前的舊影片（程式教學）。ours_lifetime 只含長片；published 是台北日期，from 是累計的起日（太平洋日期，YouTube 的公開當天）。曝光與點閱率來自 Reporting API 的 reach 報表（每天一份，累計）。"}
    (ROOT / "state/performance.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    with open(ROOT / "state/performance.jsonl", "a") as f:
        f.write(json.dumps(out, ensure_ascii=False) + "\n")
    return out


def show_overview(o):
    c = o["channel"]
    print(f"頻道 {o['from']} ～ {o['to']}：觀看 {c.get('views')}；觀看時間 {c.get('estimatedMinutesWatched')} 分；"
          f"訂閱 +{c.get('subscribersGained')} −{c.get('subscribersLost')}")
    print("  流量來源：", "、".join(f"{s['source']} {s['views']}" for s in o["traffic_sources"][:6]))
    print("  觀看最多的影片：")
    for v in o["top_videos"][:10]:
        print(f"    {v['views']:>6} 次  {v['subs']:>3} 訂閱  {v['avg_pct']:.0f}%  {v['ours'] or '（舊影片）'}  {v['video_id']}")
    print("  我們的影片（發布至今）：")
    for m in o["ours_lifetime"]:
        r = m.get("reach") or {}
        ctr = f"曝光 {r['impressions']}、點閱率 {r['ctr'] * 100:.1f}%" if r.get("ctr") is not None else "曝光／點閱率：還沒有"
        print(f"    {m['video']}  第 {m['days']} 天  觀看 {m.get('views')}  訂閱 +{m.get('subscribersGained')}（每千次 {m.get('subs_per_1k_views')}）"
              f"  平均看完 {m.get('averageViewPercentage')}%  {ctr}  {m['title']}")
        if m.get("traffic_sources"):
            print("      來源：", "、".join(f"{k} {v}" for k, v in list(m["traffic_sources"].items())[:5]))
    pool = [m["reach"] for m in o["ours_lifetime"] if (m.get("reach") or {}).get("clicks") is not None]
    if pool:
        print(f"  我們的長片合併：{fmt_ctr(pooled_ctr(pool))}")
    print(f"  單片點閱率與觀看不到 {MIN_VIEWS} 次的看完比例只當線索，判讀看合併值（state/experiments.md「樣本數閘門」）")
    print(f"  {o.get('reach_note', '')}")
    # 沒有 traffic_sources 的紀錄（舊格式）無從判斷，不當成 0
    sources = {m["video"]: m["traffic_sources"] for m in o["ours_lifetime"] if "traffic_sources" in m}
    for w in related_video_warnings(sources, o["to"], o["fetched_at"], {v["video_id"]: v["views"] for v in o["top_videos"]}):
        print(w)


def show(o):
    show_window(o)
    # 放在最後、而且沒有數據時也要印：觀看是 0 的長片，正是最需要檢查 Short 有沒有綁好的
    for w in related_video_warnings({o["video"]: {s["source"]: s["views"] for s in o["traffic_sources"]}}, o["to"], o["fetched_at"]):
        print(w)


def show_window(o):
    t = o["totals"]
    print(f"{o['video']} {o['window']}（{o['from']} ～ {o['to']}，抓取 {o['fetched_at']}）")
    if not t:
        print("  沒有數據（觀看數太少時 YouTube 不提供）")
        return
    print(f"  觀看 {t.get('views')}；觀看時間 {t.get('estimatedMinutesWatched')} 分；平均觀看 {t.get('averageViewDuration')} 秒（{t.get('averageViewPercentage')}%）；"
          f"新訂閱 {t.get('subscribersGained')}；讚 {t.get('likes')}、留言 {t.get('comments')}、分享 {t.get('shares')}")
    print("  流量來源：", "、".join(f"{s['source']} {s['views']}" for s in o["traffic_sources"][:5]))
    if (t.get("views") or 0) < MIN_VIEWS:
        print(f"  留存：樣本不足（觀看 < {MIN_VIEWS}），下面的看完比例與流失位置只當線索，不判實驗、不改規則")
    if "scenes" not in o:
        print("  沒有留存曲線（觀看數太少時 YouTube 不提供）")
        return
    print(f"  前 30 秒流失 {o['lost_first_30s'] * 100:.0f} 個百分點")
    for s in o["scenes"]:
        print(f"  {s['id']} {s['name']:<10} 留存 {s['retention_start'] * 100:5.1f}% → {s['retention_end'] * 100:5.1f}%（每分鐘掉 {s['lost_per_min'] * 100:.1f}）")
    print("  30 秒之後掉最多的位置：")
    for d in o["steepest_drops"][:5]:
        print(f"    {int(d['at_s'] // 60)}:{int(d['at_s'] % 60):02d}  −{d['drop'] * 100:.1f}  {d['scene']}/{d['sentence']}  {d['text'][:24]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid", nargs="?")
    ap.add_argument("window", nargs="?", choices=list(WINDOWS))
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--overview", action="store_true", help="頻道總覽＋每支已發布影片的累計（每支影片做完、選下一題之前跑）")
    ap.add_argument("--ctr", nargs="+", metavar="ID", help="跨片合併點閱率（影片 ID 或 YouTube ID）")
    ap.add_argument("--triage-48h", dest="triage", nargs="*", metavar="ID", help="48 小時包裝急診（不給 ID 就診斷所有到時間的長片）")
    ap.add_argument("--since", type=date.fromisoformat, help="和 --ctr 一起用：起日（含）")
    ap.add_argument("--until", type=date.fromisoformat, help="和 --ctr 一起用：迄日（含）")
    a = ap.parse_args()
    if a.triage is not None:
        unknown = set(a.triage) - {n for n, _, _ in releases()}
        if unknown:
            sys.exit(f"不是已公開的長片：{'、'.join(sorted(unknown))}")
        ids = a.triage or [v for v, _, _ in triage_due()]
        if not ids:
            print(f"沒有要急診的影片（公開 {TRIAGE_HOURS[0]}～{TRIAGE_HOURS[1]} 小時，沒診斷過的補到 {TRIAGE_LATE} 小時）")
        for vid in ids:
            p = video_dir(vid) / "triage48.json"
            if a.show and not p.exists():
                print(f"{vid}：還沒有診斷結果")
                continue
            show_triage(json.loads(p.read_text()) if a.show else triage(vid))
        return
    if a.ctr:
        by_name = {n: v for v, n in ours_by_id().items()}
        ids = [by_name.get(i, i) for i in a.ctr]
        _, rows = reach_rows()
        w = reach_window(rows, a.since, a.until)
        stats = [w.get(i, {"impressions": 0, "clicks": 0, "ctr": None, "days": 0}) for i in ids]
        print(f"期間 {a.since or '最早'} ～ {a.until or '最新'}；報表最新到 {max((d for d, _ in rows), default='—')}")
        for name, x in zip(a.ctr, stats):
            print(f"  {name}：曝光 {x['impressions']}、點擊 {x['clicks']}（{x['days']} 天有數據）")
        print(f"合併：{fmt_ctr(pooled_ctr(stats))}")
        return
    if a.overview:
        p = ROOT / "state/performance.json"
        show_overview(json.loads(p.read_text()) if a.show and p.exists() else overview())
        return
    if a.due or not a.vid:
        rows = due()
        if not rows:
            print("沒有已發布的影片")
        for vid, w, st in rows:
            print(f"{'→' if st == '到期' else ' '} {vid}  {w}  {st}")
        for vid, h, late in triage_due():
            print(f"→ {vid}  48 小時急診{'（補診）' if late else ''}  已公開 {h:.0f} 小時：跑 `uv run python lib/analytics.py --triage-48h`")
        if any(st == "到期" for _, _, st in rows):
            print("有到期的：跑 `uv run python lib/analytics.py <id> <d7|d28>`，把結果講給使用者聽（見 retrospective skill）。")
        return
    if not a.window:
        sys.exit("要指定 d7 或 d28")
    p = video_dir(a.vid) / f"{a.window}.json"
    show(json.loads(p.read_text()) if a.show and p.exists() else fetch(a.vid, a.window))


if __name__ == "__main__":
    main()
