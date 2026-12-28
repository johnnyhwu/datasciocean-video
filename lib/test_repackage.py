"""repackage.py 的單元測試（不連線）：uv run pytest lib/test_repackage.py"""
import copy
import json
import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repackage as rp  # noqa: E402

ITEM = {"slug": "v001-a", "title": "新標題", "localizations": {"en": "New"}, "thumbnail": "new.png", "thumbnail_before": "old.png",
        "evidence": {"title": ["h1"], "thumbnail": ["h2"]}}
PLAN = {"videos": {"A": ITEM}}
VIDEO = {"id": "A", "snippet": {"title": "舊標題", "description": "說明", "tags": ["t"], "categoryId": "28", "defaultLanguage": "zh-TW"},
         "status": {"privacyStatus": "public"}, "statistics": {},
         "localizations": {"zh-TW": {"title": "舊標題", "description": "說明"}, "en": {"title": "Old", "description": "desc"}}}


class FakeYT:
    """像 YouTube 一樣把送來的 snippet、localizations 套用到線上資料，並記下縮圖。break_tags：模擬更新時標籤被清掉。"""
    def __init__(self, break_tags=False):
        self.v, self.sent, self.thumbs, self.break_tags = copy.deepcopy(VIDEO), [], [], break_tags

    def videos(self):
        return self

    def thumbnails(self):
        return self

    def list(self, part, id):
        self.result = {"items": [copy.deepcopy(self.v)]}
        return self

    def update(self, part, body):
        self.sent.append((part, body))
        self.v.update(snippet=dict(body["snippet"]), localizations=copy.deepcopy(body["localizations"]))
        if self.break_tags:
            self.v["snippet"].pop("tags")
        return self

    def set(self, videoId, media_body):
        self.thumbs.append(Path(media_body._filename).name)
        self.result = {"items": [{}]}
        return self

    def execute(self):
        return self.result


@pytest.fixture
def folder(tmp_path, monkeypatch):
    (tmp_path / "videos/v001-a").mkdir(parents=True)
    (tmp_path / "videos/v001-a/script.json").write_text(json.dumps({"scenes": [{"sentences": [{"id": "h1", "display": "a"}, {"id": "h2", "display": "b"}]}]}))
    Image.new("RGB", (1280, 720)).save(tmp_path / "new.png")
    Image.new("RGB", (1920, 1080)).save(tmp_path / "old.png")
    (tmp_path / "before.json").write_text(json.dumps({"videos": {"A": {"title": "舊標題", "localizations": {"en": "Old"}, "thumbnail": "old.png",
                                                                        "raw": {"status": VIDEO["status"]}}}}))
    monkeypatch.setattr(rp, "ROOT", tmp_path)
    monkeypatch.setattr(rp, "check_item", lambda item, root=tmp_path, f=rp.check_item: f(item, root))
    monkeypatch.setattr(rp.time, "sleep", lambda s: None)
    return tmp_path


def test_dry_run_changes_nothing(folder):
    yt = FakeYT()
    rp.apply(folder, PLAN, yt, confirm=False, restore=False)
    assert not yt.sent and not yt.thumbs and not (folder / "changes.json").exists()


def test_confirm_only_changes_titles_then_restore(folder):
    yt = FakeYT()
    rp.apply(folder, PLAN, yt, confirm=True, restore=False)
    part, body = yt.sent[0]
    assert part == "snippet,localizations" and "status" not in body      # 不送 status，隱私不會被動到
    assert body["snippet"]["title"] == body["localizations"]["zh-TW"]["title"] == "新標題"
    assert body["snippet"]["description"] == "說明" and body["snippet"]["tags"] == ["t"]
    assert body["localizations"]["en"] == {"title": "New", "description": "desc"}
    rp.apply(folder, PLAN, yt, confirm=True, restore=False)              # 重跑會跳過
    assert len(yt.sent) == 1 and yt.thumbs == ["new.png"]
    rp.apply(folder, PLAN, yt, confirm=True, restore=True)
    assert yt.v == VIDEO and yt.thumbs == ["new.png", "old.png"]
    assert all(x["done"] for x in json.loads((folder / "changes.json").read_text()))


def test_refuses_without_backup_or_when_live_was_edited(folder):
    yt = FakeYT()
    yt.v["snippet"]["title"] = "使用者自己改的"
    with pytest.raises(SystemExit, match="有人改過"):
        rp.apply(folder, PLAN, yt, confirm=True, restore=False)
    (folder / "before.json").unlink()
    with pytest.raises(SystemExit, match="沒有基準"):
        rp.apply(folder, PLAN, yt, confirm=True, restore=False)
    assert not yt.sent


def test_stops_when_other_fields_change(folder):
    yt = FakeYT(break_tags=True)
    with pytest.raises(SystemExit, match="標題以外的欄位變了"):
        rp.apply(folder, PLAN, yt, confirm=True, restore=False)
    assert not yt.thumbs


@pytest.mark.parametrize("change,word", [({"title": "長" * 101}, "100 字元"), ({"thumbnail": "old.png"}, "1280×720"), ({"thumbnail": "none.png"}, "找不到"),
                                         ({"evidence": {"title": ["zz"], "thumbnail": ["h2"]}}, "evidence"), ({"evidence": {"title": ["h1"]}}, "evidence")])
def test_check_item_catches_bad_plan(folder, change, word):
    assert any(word in p for p in rp.check_item({**ITEM, **change}, folder))


def test_check_item_ok(folder):
    assert rp.check_item(ITEM, folder) == []
