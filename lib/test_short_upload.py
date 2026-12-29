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

    LEAD = "為什麼把 Verify 寫進 SKILL.md，AI 還是會寫錯演算法？"

    def comment(self, privacy="public", vid="v", **spec):
        self.write("v/upload.json", {"title": "長片標題"})
        self.write("v/upload-result.json", {"video_id": "LONGLONG_01", "privacy": privacy})
        (self.root / "videos/v/chapters.txt").write_text("0:00 開場\n5:51 治不好判斷\n1:02:03 尾聲\n")
        self.write(f"{vid}/short/upload.json", spec)
        return short_upload.pinned_comment(vid)

    def test_comment_links_to_chapter(self):
        text, problems = self.comment(pinned_comment={"lead": self.LEAD, "chapter": "治不好判斷"})
        self.assertEqual(problems, [])
        for x in (self.LEAD, "相關影片", "5:51", "《長片標題》", "https://youtu.be/LONGLONG_01?t=351"):
            self.assertIn(x, text)
        self.assertIn("?t=3723", self.comment(pinned_comment={"lead": self.LEAD, "chapter": "尾聲"})[0])

    def test_comment_rejects_generic_or_unready(self):
        ok = {"lead": self.LEAD, "chapter": "治不好判斷"}
        for kw, word in ((dict(), "lead"), (dict(pinned_comment={**ok, "lead": "想知道更多細節嗎？完整版看這裡喔，記得訂閱"}), "罐頭"),
                         (dict(pinned_comment={**ok, "chapter": "沒有這章"}), "章名"), (dict(privacy="private", pinned_comment=ok), "還沒公開")):
            with self.subTest(word):
                self.assertIn(word, "".join(self.comment(**kw)[1]))

    def test_probe_short_needs_long_video(self):
        """探測 Short 沒有長片：先擋；升級後用 long_video 指到新長片。"""
        ok = {"lead": self.LEAD, "chapter": "治不好判斷"}
        self.assertIn("沒有已上傳的長片", self.comment(vid="p001-x", pinned_comment=ok)[1][0])
        text, problems = self.comment(vid="p001-x", pinned_comment=ok, long_video="v")
        self.assertEqual((problems, "LONGLONG_01" in text), ([], True))

    def test_comment_never_goes_online(self):
        self.comment(pinned_comment={"lead": self.LEAD, "chapter": "治不好判斷"})
        with mock.patch.object(short_upload.base_upload, "service") as svc:
            with mock.patch.object(sys, "argv", ["x", "v", "--comment"]):
                short_upload.main()
            with mock.patch.object(sys, "argv", ["x", "v", "--comment", "--go"]), self.assertRaises(SystemExit):
                short_upload.main()
            svc.assert_not_called()


if __name__ == "__main__":
    unittest.main()
