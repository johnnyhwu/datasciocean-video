"""cleanup.py：格數不符不刪 PNG、只刪該刪的。uv run pytest lib/test_cleanup.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cleanup as C  # noqa: E402

VID = "v999-demo"


class CleanupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.od = Path(tmp.name) / VID
        self.od.mkdir()
        self.work = self.od / "blender" / "_sc03_frames"
        self.work.mkdir(parents=True)
        self.clip = self.od / "blender" / "sc03.mp4"
        subprocess.run([C.ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x36:r=30", "-frames:v", "12",
                        "-pix_fmt", "yuv420p", str(self.clip)], check=True)
        (self.work / "f_0001.png").write_bytes(b"x")

    def test_drop_when_count_matches(self):
        C.drop_frames(self.work, {self.clip: 12})
        self.assertFalse(self.work.exists())

    def test_keep_when_count_wrong_missing_or_corrupt(self):
        bad = self.od / "bad.mp4"
        bad.write_bytes(b"not a video")
        for clips in ({self.clip: 13}, {self.clip: 12, self.od / "none.mp4": 5}, {bad: 1}):
            with self.assertRaises(SystemExit):
                C.drop_frames(self.work, clips)
            self.assertTrue((self.work / "f_0001.png").exists())

    def test_refuse_other_dirs_or_no_clip(self):
        for d, clips in ((self.od, {self.clip: 12}), (self.clip.parent, {self.clip: 12}), (self.work, {})):
            with self.assertRaises(ValueError):
                C.drop_frames(d, clips)

    def test_restore_numbers_frames(self):
        C.restore_frames(self.clip, self.work, 12, first=101, n=10)
        self.assertEqual(sorted(p.name for p in self.work.glob("f_01*.png")), [f"f_{i:04d}.png" for i in range(101, 111)])
        with self.assertRaises(SystemExit):
            C.restore_frames(self.clip, self.work, 20)

    def test_clean_keeps_only_finals_and_metadata(self):
        keep = [f"deliver/{VID}.mp4", f"deliver/{VID}-nomusic.mp4", "deliver/checks.json", "deliver/subs.zh-TW.srt", "subs.ass",
                "short/short-yt.mp4", "short/short-social.mp4", "short-2/short-yt.mp4"]
        drop = [f"deliver/{VID}-preview.mp4", "media/sc01/a.mp4", "board/sheet-1.png", "mix.wav", "video.mp4", "short/media/Main.mp4",
                "audio/a1.wav", "layout-sc01.txt"]
        for f in keep + drop:
            (self.od / f).parent.mkdir(parents=True, exist_ok=True)
            (self.od / f).write_bytes(b"x")
        C.clean(self.od, VID)                                  # 預演不刪
        self.assertTrue((self.od / "mix.wav").exists())
        C.clean(self.od, VID, go=True)
        self.assertEqual(sorted(str(p.relative_to(self.od)) for p in self.od.rglob("*") if p.is_file()), sorted(keep))
        self.assertFalse((self.od / "media").exists())

    def test_refuse_without_final(self):
        with self.assertRaises(SystemExit):
            C.clean(self.od, VID, go=True)
        self.assertTrue(self.clip.exists())


if __name__ == "__main__":
    unittest.main()
