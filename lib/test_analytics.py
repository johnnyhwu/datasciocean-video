"""analytics.py 影片對照表的單元測試（不連線）：uv run python lib/test_analytics.py"""
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analytics  # noqa: E402

LONG, SHORT, OLD = "LONGLONG_01", "SHORT-SHO_1", "OLDOLDOLD_1"


class OursTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "state").mkdir()
        self.write("v001-a/state.json", {"status": "已發布", "published_at": "2026-01-01T09:00+08:00"})
        self.write("v001-a/upload-result.json", {"video_id": LONG})
        for p in (mock.patch.object(analytics, "ROOT", self.root),
                  mock.patch.object(analytics, "video_dir", lambda vid: self.root / "videos" / vid)):
            p.start()
            self.addCleanup(p.stop)

    def write(self, rel, data):
        p = self.root / "videos" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data))

    def test_no_short(self):
        self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a"})

    def test_short_from_upload_result(self):
        self.write("v001-a/short/upload-result.json", {"video_id": SHORT})
        self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a", SHORT: "v001-a (short)"})

    def test_short_from_handoff_url(self):
        for url in (f"https://youtube.com/shorts/{SHORT}", f"https://www.youtube.com/shorts/{SHORT}?feature=share",
                    f"https://youtu.be/{SHORT}", f"https://www.youtube.com/watch?v={SHORT}"):
            with self.subTest(url):
                self.write("v001-a/short/handoff.json", {"video_id": "v001-a", "yt_short_url": url})
                self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a", SHORT: "v001-a (short)"})

    def test_short_not_uploaded_yet(self):
        for hand in ({"video_id": "v001-a"}, {"video_id": "v001-a", "yt_short_url": None}, {"video_id": "v001-a", "yt_short_url": ""}):
            with self.subTest(hand):
                self.write("v001-a/short/handoff.json", hand)
                self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a"})

    def test_overview_labels(self):
        """overview() 整條路：長片、Short、舊影片各自標對；Short 不混進長片累計。"""
        self.write("v001-a/short/upload-result.json", {"video_id": SHORT})

        def query(**kw):
            rows = [[i, 10, 5, 50.0, 0] for i in (OLD, SHORT, LONG)] if kw.get("dimensions") == "video" else []
            return mock.Mock(execute=lambda: {"columnHeaders": [], "rows": rows})

        ya = mock.Mock()
        ya.reports.return_value.query.side_effect = query
        with mock.patch.object(analytics, "service", return_value=ya), \
                mock.patch.object(analytics, "reach", return_value={"reports": 0, "videos": {}}):
            o = analytics.overview()
        self.assertEqual({v["video_id"]: v["ours"] for v in o["top_videos"]},
                         {OLD: None, SHORT: "v001-a (short)", LONG: "v001-a"})
        self.assertEqual([m["video"] for m in o["ours_lifetime"]], ["v001-a"])

    def test_due_ignores_short(self):
        self.write("v001-a/short/upload-result.json", {"video_id": SHORT})
        self.assertEqual({r[0] for r in analytics.due(date(2026, 3, 1))}, {"v001-a"})


if __name__ == "__main__":
    unittest.main()
