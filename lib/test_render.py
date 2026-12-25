"""render.py 的 Blender 高光鏡頭剪入與降級：uv run pytest lib/test_render.py（不跑 ffmpeg／manim）"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render  # noqa: E402


class BlenderClipTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.od = Path(tmp.name)
        p = mock.patch.object(render, "out_dir", lambda vid: self.od)
        p.start()
        self.addCleanup(p.stop)

    def test_manim_scene_ignored(self):
        (self.od / "blender").mkdir()
        (self.od / "blender" / "sc03.mp4").write_bytes(b"x")
        self.assertIsNone(render.blender_clip("v", {"id": "sc03"}))

    def test_fallback_when_no_clip(self):
        self.assertIsNone(render.blender_clip("v", {"id": "sc03", "engine": "blender"}))

    def test_clip_found(self):
        (self.od / "blender").mkdir()
        (self.od / "blender" / "sc03.mov").write_bytes(b"x")
        self.assertEqual(render.blender_clip("v", {"id": "sc03", "engine": "blender"}).name, "sc03.mov")

    def test_conform_exact_frames(self):
        cmd = render.conform_cmd(Path("in.mov"), Path("out.mp4"), "h", 300)
        vf = cmd[cmd.index("-vf") + 1]
        self.assertIn("scale=1920:1080", vf)
        self.assertIn("tpad=stop_mode=clone:stop=300", vf)
        self.assertEqual(cmd[cmd.index("-frames:v") + 1], "300")
        self.assertIn("-an", cmd)

    def test_render_one_uses_clip(self):
        (self.od / "blender").mkdir()
        (self.od / "blender" / "sc03.mp4").write_bytes(b"x")
        with mock.patch.object(render, "conform_one", return_value=("sc03", "ok", None)) as c, \
             mock.patch.object(render, "find_file") as f:
            render.render_one("v", "sc03", "l", {"id": "sc03", "engine": "blender", "frames": 300})
        c.assert_called_once()
        f.assert_not_called()


if __name__ == "__main__":
    unittest.main()
