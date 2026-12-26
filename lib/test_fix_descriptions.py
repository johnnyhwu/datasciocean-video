"""fix_descriptions.py 的單元測試（不連線）：uv run pytest lib/test_fix_descriptions.py"""
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fix_descriptions as fd  # noqa: E402

PLAN = {"id": "T", "dead_domain": "dead.tech", "entry": {"video_id": "NEW", "line": "新片 https://youtu.be/NEW"},
        "videos": {"OLD": {"campaign": "legacy-1", "old": "網站\nhttps://dead.tech/", "new": "網站\nhttps://datasciocean.com/a/"}}}
DESC = "第一行\n\n網站\nhttps://dead.tech/\n結尾"


class FakeYT:
    """記住 update 送了什麼，並像 YouTube 一樣把 snippet 套用到線上資料。"""
    def __init__(self, desc=DESC):
        v = {"snippet": {"title": "舊片", "tags": ["t"], "categoryId": "28", "defaultLanguage": "zh-Hant"},
             "status": {"privacyStatus": "public"}, "statistics": {}}
        self.db = {i: {"id": i, **copy.deepcopy(v)} for i in ("OLD", "NEW")}
        self.db["OLD"]["snippet"]["description"] = desc
        self.db["NEW"]["snippet"]["description"] = ""
        self.sent = []

    def videos(self):
        return self

    def list(self, part, id):
        self.result = {"items": [copy.deepcopy(self.db[i]) for i in id.split(",")]}
        return self

    def update(self, part, body):
        self.sent.append((part, body))
        self.db[body["id"]]["snippet"] = dict(body["snippet"])
        return self

    def execute(self):
        return self.result


@pytest.fixture
def folder(tmp_path, monkeypatch):
    (tmp_path / "before.json").write_text(json.dumps({"videos": {"OLD": {"description": DESC}}}))
    monkeypatch.setattr(fd, "check_link", lambda u: None)
    monkeypatch.setattr(fd, "scan_dead", lambda yt, d: [])
    return tmp_path


def test_build_replaces_link_adds_entry_and_utm():
    out = fd.build(DESC, PLAN["videos"]["OLD"], PLAN)
    assert out.startswith("新片 https://youtu.be/NEW\n\n第一行")
    assert "https://datasciocean.com/a/?utm_source=youtube&utm_medium=description&utm_campaign=legacy-1\n結尾" in out
    assert "dead.tech" not in out


@pytest.mark.parametrize("desc", ["沒有連結", DESC + DESC, DESC + "\nhttps://dead.tech/other"])
def test_build_refuses_unexpected_text(desc):
    with pytest.raises(ValueError):
        fd.build(desc, PLAN["videos"]["OLD"], PLAN)


def test_dry_run_sends_nothing(folder):
    yt = FakeYT()
    fd.apply(folder, PLAN, yt, confirm=False, restore=False)
    assert yt.sent == [] and not (folder / "changes.json").exists()


def test_confirm_only_changes_description_then_restore(folder):
    yt = FakeYT()
    fd.apply(folder, PLAN, yt, confirm=True, restore=False)
    part, body = yt.sent[0]
    assert part == "snippet" and set(body) == {"id", "snippet"}
    assert (body["snippet"]["title"], body["snippet"]["tags"], body["snippet"]["categoryId"]) == ("舊片", ["t"], "28")
    fd.apply(folder, PLAN, yt, confirm=True, restore=False)      # 重跑不重送
    assert len(yt.sent) == 1
    fd.apply(folder, PLAN, yt, confirm=True, restore=True)
    assert yt.db["OLD"]["snippet"]["description"] == DESC
    assert [(x["action"], x["verified"]) for x in json.loads((folder / "changes.json").read_text())] == [("fix", True), ("restore", True)]


def test_broken_link_blocks_everything(folder, monkeypatch):
    monkeypatch.setattr(fd, "check_link", lambda u: "HTTP 404")
    yt = FakeYT()
    with pytest.raises(SystemExit):
        fd.apply(folder, PLAN, yt, confirm=True, restore=False)
    assert yt.sent == []


def test_live_edited_since_backup_is_not_overwritten(folder):
    yt = FakeYT(DESC + "\n使用者後來補的字")
    with pytest.raises(SystemExit):
        fd.apply(folder, PLAN, yt, confirm=True, restore=False)
    assert yt.sent == []


def test_needs_backup_first(tmp_path):
    with pytest.raises(SystemExit):
        fd.apply(tmp_path, PLAN, FakeYT(), confirm=True, restore=False)
