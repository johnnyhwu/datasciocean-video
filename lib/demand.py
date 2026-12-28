"""選題需求閘門的查詢工具：觀眾有沒有在 YouTube 上找這個詞？（`select-topic`「需求四題」的 ②③）

用法：
    uv run python lib/demand.py "Claude Code" "Claude Code 太貴"     # 每個詞：自動完成＋近一年中文搜尋前 3 名
    uv run python lib/demand.py "RAG" --no-search                   # 只查自動完成（不用授權、不花配額）
    uv run python lib/demand.py "RAG" --json out/_channel/demand.json   # 另存原始結果

- 自動完成：YouTube 搜尋框的建議（公開端點，沒有官方文件，隨時可能失效；失效時印「查不到」，不當成沒有需求）。
- 搜尋：YouTube Data API `search.list`，限近 365 天、台灣、中文優先，再濾掉標題沒有中文的結果。**每個詞花 102 單位配額**（每天 10,000，和上傳共用），一次最多查 MAX_TERMS 個詞。
- 只讀取。結果是參考，不是判定：觀看數受頻道大小影響，所以一併印訂閱數；要不要做仍由四題一起判斷。
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

SUGGEST = "https://suggestqueries.google.com/complete/search"
UA = {"User-Agent": "Mozilla/5.0"}
DAYS, TOP, MAX_TERMS = 365, 3, 8
HAN = re.compile(r"[\u4e00-\u9fff]")
KANA = re.compile(r"[\u3040-\u30ff]")


def is_chinese(title):
    """標題有漢字、沒有日文假名。"""
    return bool(HAN.search(title)) and not KANA.search(title)


def parse_suggest(raw):
    """client=firefox 的格式：[查詢詞, [建議, …], …]。"""
    data = json.loads(raw)
    if not (isinstance(data, list) and len(data) > 1 and isinstance(data[1], list)):
        raise ValueError("自動完成的回應格式變了")
    return [s for s in data[1] if isinstance(s, str)]


def related(term, suggestions):
    """真的含有這個詞的建議。沒有人搜的詞，YouTube 會塞不相干的字串（查「Claude Code 帳單」得到「悠遊卡驗證碼」），不能算成有需求。
    英數詞比對完整單字（「rag」不算出現在「rage」裡），中文比對字串。"""
    def has(tok, s):
        return bool(re.search(rf"(?<![a-z0-9]){re.escape(tok)}(?![a-z0-9])", s)) if tok.isascii() else tok in s
    toks = term.lower().split()
    return [s for s in suggestions if all(has(t, s.lower()) for t in toks)]


def suggest(term):
    """YouTube 自動完成的建議；端點失效時回 None（和「沒有建議」的 [] 不同）。"""
    q = urllib.parse.urlencode({"client": "firefox", "ds": "yt", "hl": "zh-TW", "gl": "TW", "ie": "utf-8", "oe": "utf-8", "q": term})
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{SUGGEST}?{q}", headers=UA), timeout=15) as r:
            return parse_suggest(r.read().decode("utf-8", "replace"))
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        print(f"自動完成查不到「{term}」：{e}", file=sys.stderr)
        return None


def search(yt, term, now=None):
    """近一年、中文標題、照 YouTube 相關度排序的前 TOP 名。"""
    after = ((now or datetime.now(timezone.utc)) - timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = yt.search().list(part="snippet", q=term, type="video", order="relevance", publishedAfter=after,
                         regionCode="TW", relevanceLanguage="zh-Hant", maxResults=25).execute()
    ids = [i["id"]["videoId"] for i in r.get("items", [])]
    if not ids:
        return []
    live = {v["id"]: v for v in yt.videos().list(part="snippet,statistics", id=",".join(ids)).execute()["items"]}
    hits = [live[i] for i in ids if i in live and is_chinese(live[i]["snippet"]["title"])][:TOP]
    if not hits:
        return []
    chans = {c["id"]: c["statistics"] for c in
             yt.channels().list(part="statistics", id=",".join({v["snippet"]["channelId"] for v in hits})).execute().get("items", [])}
    out = []
    for v in hits:
        subs = chans.get(v["snippet"]["channelId"], {}).get("subscriberCount")
        out.append({"title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"], "url": f"https://youtu.be/{v['id']}",
                    "published": v["snippet"]["publishedAt"][:10], "views": int(v["statistics"].get("viewCount", 0)),
                    "subscribers": int(subs) if subs is not None else None})
    return out


def report(term, sug, hits):
    """貼進關卡 1 審查包的 Markdown。hits 是 None 表示沒有查搜尋。"""
    lines = [f"### 「{term}」"]
    if sug is None:
        lines.append("- 自動完成：查不到（端點失效，請手動在 YouTube 搜尋框確認）")
    else:
        rel = related(term, sug)
        lines.append(f"- 自動完成：{len(rel)} 個含這個詞" + ("：" + "、".join(rel) if rel else f"（另有 {len(sug)} 個不相干的建議）" if sug else "，沒有任何建議"))
    if hits is not None:
        lines.append(f"- 近一年中文搜尋前 {TOP} 名：" + ("" if hits else "沒有結果"))
        for n, h in enumerate(hits, 1):
            subs = "未公開" if h["subscribers"] is None else f"{h['subscribers']:,}"
            lines.append(f"  {n}. [{h['title']}]({h['url']})：{h['views']:,} 次觀看，{h['channel']}（訂閱 {subs}），{h['published']}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("terms", nargs="+", help="要查的詞，照觀眾會打的字寫")
    ap.add_argument("--no-search", action="store_true", help="只查自動完成，不花 API 配額")
    ap.add_argument("--json", type=Path, help="把原始結果另存成 JSON")
    a = ap.parse_args()
    if len(a.terms) > MAX_TERMS:
        ap.error(f"一次最多 {MAX_TERMS} 個詞（每個詞花 102 單位配額）")
    yt = None
    if not a.no_search:
        from upload import service
        yt = service()
    out = []
    for t in a.terms:
        sug, hits = suggest(t), None if yt is None else search(yt, t)
        out.append({"term": t, "suggestions": sug, "related": related(t, sug or []), "search": hits})
        print(report(t, sug, hits) + "\n")
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps({"queried_at": datetime.now().astimezone().isoformat(timespec="seconds"), "results": out}, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
