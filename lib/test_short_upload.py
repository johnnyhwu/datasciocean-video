"""short_upload.py 第 1／2 支 Short 的路徑、排程與 UTM 測試（不連線）：uv run python lib/test_short_upload.py"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import short_upload  # noqa: E402


class ShortUploadTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name, value in (("ROOT", self.root), ("video_dir", lambda v: self.root / "videos" / v),
                            ("out_dir", lambda v: self.root / "out" / v)):
            p = mock.patch.object(short_upload, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.now = datetime.now(ZoneInfo("Asia/Taipei"))

    def write(self, rel, data):
        p = self.root / "videos" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data))

    def test_default_is_first_short(self):
        self.assertEqual(short_upload.short_dir("v").name, "short")
        self.assertEqual(short_upload.short_out_dir("v").name, "short")
        self.assertEqual(short_upload.short_dir("v", 2).name, "short-2")

    def test_slots_after_main(self):
        main = (self.now + timedelta(days=10)).replace(hour=9, minute=0, second=0, microsecond=0)
        self.write("v/upload-result.json", {"scheduled_at": main.isoformat()})
        self.assertEqual(short_upload.next_short_slot("v"), main + timedelta(days=1))
        self.assertEqual(short_upload.next_short_slot("v", 2), main + timedelta(days=3))

    def test_second_never_collides_with_first(self):
        """主片早就公開、兩支都補排時，第 2 支仍要晚第 1 支 2 天。"""
        self.write("v/upload-result.json", {"scheduled_at": (self.now - timedelta(days=30)).isoformat()})
        first = short_upload.next_short_slot("v")
        self.write("v/short/upload-result.json", {"scheduled_at": first.isoformat()})
        self.assertEqual(short_upload.next_short_slot("v", 2), first + timedelta(days=2))

    def test_plan_reads_own_folder_and_utm(self):
        for d in ("short", "short-2"):
            self.write(f"v/{d}/upload.json", {"title": f"{d} #Shorts", "description": "https://datasciocean.com/a/"})
        video, _, body, _ = short_upload.plan("v")
        self.assertEqual((video.parent.name, body["snippet"]["title"]), ("short", "short #Shorts"))
        self.assertNotIn("utm_content", body["snippet"]["description"])
        video, _, body, _ = short_upload.plan("v", 2)
        self.assertEqual((video.parent.name, body["snippet"]["title"]), ("short-2", "short-2 #Shorts"))
        self.assertIn("utm_content=short-2", body["snippet"]["description"])


if __name__ == "__main__":
    unittest.main()
