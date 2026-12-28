"""demand.py 的單元測試（不連線）：uv run pytest lib/test_demand.py"""
import json
import sys
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demand  # noqa: E402


def test_parse_suggest():
    assert demand.parse_suggest(json.dumps(["rag", ["rag 教學", "rag 是什麼"], [], {}])) == ["rag 教學", "rag 是什麼"]
    with pytest.raises(ValueError):
        demand.parse_suggest('{"error": 1}')


def test_related_drops_unrelated_suggestions():
    assert demand.related("RAG", ["rag 教學", "rage", "ragebait"]) == ["rag 教學"]
    assert demand.related("Claude Code 帳單", ["悠遊卡驗證碼", "claude code"]) == []
    assert demand.related("知識庫", ["rag 知識庫", "知識"]) == ["rag 知識庫"]


def test_is_chinese():
    assert demand.is_chinese("RAG 是什麼") and not demand.is_chinese("What is RAG") and not demand.is_chinese("RAGとは何か 解説")


def test_suggest_failure_is_none_not_empty(monkeypatch):
    def boom(*a, **k):
        raise urllib.error.URLError("down")
    monkeypatch.setattr(demand.urllib.request, "urlopen", boom)
    assert demand.suggest("x") is None
    assert "查不到" in demand.report("x", None, None)
    assert "0 個含這個詞" in demand.report("x", ["別的"], None)


class FakeYT:
    def __init__(self, titles):
        self.t, self.args = titles, None

    def search(self):
        self.kind = "search"
        return self

    def videos(self):
        self.kind = "videos"
        return self

    def channels(self):
        self.kind = "channels"
        return self

    def list(self, **kw):
        if self.kind == "search":
            self.args = kw
        return self

    def execute(self):
        if self.kind == "search":
            return {"items": [{"id": {"videoId": str(i)}} for i in range(len(self.t))]}
        if self.kind == "videos":       # 回傳順序故意相反：結果要照搜尋排名，不是照 videos.list 的順序
            return {"items": [{"id": str(i), "snippet": {"title": t, "channelId": "c", "channelTitle": "頻道", "publishedAt": "2026-06-01T00:00:00Z"},
                               "statistics": {"viewCount": "10"}} for i, t in reversed(list(enumerate(self.t)))]}
        return {"items": [{"id": "c", "statistics": {"hiddenSubscriberCount": True}}]}


def test_search_keeps_rank_filters_language_and_limits_to_one_year():
    yt = FakeYT(["English only", "中文一", "日本語の動画", "中文二", "中文三", "中文四"])
    hits = demand.search(yt, "RAG", now=datetime(2026, 12, 28, tzinfo=timezone.utc))
    assert [h["title"] for h in hits] == ["中文一", "中文二", "中文三"]
    assert yt.args["publishedAfter"] == "2025-12-28T00:00:00Z" and yt.args["order"] == "relevance"
    assert "訂閱 未公開" in demand.report("RAG", [], hits)


def test_search_without_chinese_results():
    assert demand.search(FakeYT(["English"]), "x") == [] and demand.search(FakeYT([]), "x") == []
    assert "沒有結果" in demand.report("x", [], [])
