"""縮圖識別區與九宮格盲測（不連線）：uv run pytest lib/test_thumb_grid.py"""
import json
import random
import sys
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
import thumb_grid as T  # noqa: E402

VID = "v999-demo"


def solid(i, size=(1280, 720)):
    return Image.new("RGB", size, (10 + i * 20, 200 - i * 15, 60 + i * 10))


def make_dir(d, n, start=0):
    d.mkdir(parents=True, exist_ok=True)
    for i in range(start, start + n):
        solid(i).save(d / f"c{i:02d}.png")
    return d


@pytest.fixture
def root(tmp_path):
    d = tmp_path / "videos" / VID / "thumbs"
    d.mkdir(parents=True)
    for i, n in enumerate("AB"):
        T.stamp(Image.new("RGB", (1280, 720), (0, 0, 40 + i * 60))).save(d / f"{n}.png")
    return tmp_path


def add_channel(root, n):
    for i in range(n):
        d = root / "videos" / f"v{i:03d}-old"
        d.mkdir(parents=True)
        solid(i, (640, 360)).save(d / "t.png")
        (d / "upload.json").write_text(json.dumps({"thumbnail": f"videos/v{i:03d}-old/t.png"}))


def answer(cell, said, rank):
    order = [c for c in range(1, 10) if c != cell]
    order.insert(rank - 1, cell)
    return {"cells": {str(c): said if c == cell else "別的主題" for c in range(1, 10)}, "rank": order}


def test_stamp_adds_badge_once_and_refuses_to_cover_content():
    im = Image.new("RGB", (1280, 720), (10, 14, 26))
    assert not T.has_badge(im)
    out = T.stamp(im)
    assert T.has_badge(out) and T.stamp(out) is out and not T.has_badge(im)
    ImageDraw.Draw(im).rectangle([60, 40, 200, 90], fill="white")
    with pytest.raises(ValueError, match="有內容"):
        T.stamp(im)


def test_grid_records_real_coordinates(root):
    key = T.build(VID, ["A", "B"], make_dir(root / "comp", 8), [["Skill"]], 3, root)
    assert key["provisional"] is False
    for n in "AB":
        grid = Image.open(root / "out" / VID / "thumbgrid/blind" / n / "grid.png")
        g = key["grids"][n]
        assert [c["cell"] for c in g["cells"]] == list(range(1, 10))
        assert sum(c["kind"] == "candidate" for c in g["cells"]) == 1
        for c in g["cells"]:                        # 照座標裁下來，就是那張圖的 240×135
            x, y, w, h = c["box"]
            assert (w, h) == (240, 135) and x + w <= grid.width and y + h <= grid.height
            assert grid.crop((x, y, x + w, y + h)).tobytes() == T.load16x9(c["file"], T.CELL).tobytes()
        # 給審查員的資料夾只有圖，沒有答案
        assert [p.name for p in (root / "out" / VID / "thumbgrid/blind" / n).iterdir()] == ["grid.png"]


def test_shuffle_depends_on_seed(root):
    comp = make_dir(root / "comp", 8)
    cells = {T.build(VID, ["A"], comp, [["x"]], s, root)["grids"]["A"]["answer_cell"] for s in range(12)}
    assert len(cells) > 3
    a, b = (T.build(VID, ["A"], comp, [["x"]], 5, root) for _ in range(2))
    assert a == b


def test_rebuild_drops_stale_answers(root):
    comp = make_dir(root / "comp", 8)
    T.build(VID, ["A"], comp, [["x"]], 1, root)
    f = root / "out" / VID / "thumbgrid/answers/A.json"
    f.write_text("{}")
    T.build(VID, ["A"], comp, [["x"]], 2, root)
    assert not f.exists()


def test_offline_fallback_is_provisional_and_too_few_is_error(root):
    folder = make_dir(root / "comp", 3)
    with pytest.raises(ValueError, match="只有 3 張"):
        T.build(VID, ["A"], folder, [["x"]], 1, root)
    add_channel(root, 9)                            # 前 3 張和競品內容相同，要去重
    key = T.build(VID, ["A"], folder, [["x"]], 1, root)
    kinds = [c["kind"] for c in key["grids"]["A"]["cells"]]
    assert key["provisional"] and kinds.count("competitor") == 3 and kinds.count("channel_fallback") == 5
    assert T.build(VID, ["A"], root / "nowhere", [["x"]], 1, root)["provisional"]


def test_build_requires_badge(root):
    solid(1).save(root / "videos" / VID / "thumbs/C.png")
    with pytest.raises(ValueError, match="固定識別區"):
        T.build(VID, ["C"], make_dir(root / "comp", 8), [["x"]], 1, root)


@pytest.mark.parametrize("said,rank,ok", [("AI 的 skill 說明書", 3, True), ("AI 的 Skill 說明書", 4, False),
                                          ("某種建築", 1, False), ("Skill 但沒講是誰的", 1, False)])
def test_score_needs_topic_and_top3(said, rank, ok):
    r = T.score_one({"answer_cell": 7}, answer(7, said, rank), [["Skill", "SKILL.md"], ["AI", "Agent"]])
    assert r["pass"] is ok and r["rank"] == rank


def test_score_verdicts(root):
    key = {"grids": {"A": {"answer_cell": 1}, "B": {"answer_cell": 9}}, "topic": [["AI"]], "seed": 1, "provisional": False}
    good, bad = answer(1, "AI", 1), answer(9, "AI", 9)
    assert T.score(key, {"A": good, "B": bad})["verdict"] == "pass"
    assert T.score({**key, "provisional": True}, {"A": good, "B": bad})["verdict"] == "provisional"
    assert T.score(key, {"A": answer(1, "AI", 5), "B": bad})["verdict"] == "fail"
    with pytest.raises(ValueError, match="B"):
        T.score(key, {"A": good})


@pytest.mark.parametrize("bad", [{}, {"cells": {"1": "x"}, "rank": list(range(1, 10))}, {**answer(1, "x", 1), "rank": [1, 1, 2, 3, 4, 5, 6, 7, 8]},
                                 {**answer(1, "x", 1), "rank": [1, 2, 3]}])
def test_malformed_answer_rejected(bad):
    with pytest.raises(ValueError):
        T.score_one({"answer_cell": 1}, bad, [["x"]])


class FakeYT:
    def search(self):
        return self

    def list(self, **kw):
        self.kw = kw
        return self

    def execute(self):
        mk = lambda v, ch: {"id": {"videoId": v}, "snippet": {"channelId": ch, "channelTitle": ch, "title": v, "thumbnails": {"medium": {"url": v}}}}
        return {"items": [mk("own", "me"), mk("ok", "x"), mk("broken", "y"), mk("down", "z")]}


def test_fetch_skips_own_channel_and_broken_images(tmp_path):
    def get(u):
        if u == "down":
            raise OSError("offline")
        b = BytesIO()
        solid(1, (320, 180)).save(b, "JPEG")
        return b.getvalue() if u == "ok" else b"html"
    assert T.fetch(FakeYT(), "AI", tmp_path / "d", "me", get) == 1
    assert [p.name for p in T.images(tmp_path / "d")] == ["ok.jpg"]


def test_slug():
    assert T.slug("Claude Code 教學!") == "claude-code-教學" and "/" not in T.slug("../a/b")
    with pytest.raises(ValueError):
        T.slug("../")


def test_pick_samples_from_large_pool(root):
    folder = make_dir(root / "comp", 9)
    solid(0).save(folder / "dup.png")
    got = T.pick(VID, folder, set(), random.Random(1), root)
    assert len({p for p, _ in got}) == 8 and {k for _, k in got} == {"competitor"}
