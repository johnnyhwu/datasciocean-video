"""v012 縮圖：極簡高對比三張候選，各押不同槓桿（只用影片裡出現的元素）。
- ThumbA（包裝 A，推薦）：中線一刀剖開，左大機器人 550B 開心＋綠「69.4%」，右小機器人 30B 倒地＋紅「10.2%」；頂上大字「只留 Bash」。
- ThumbB（包裝 B）：小機器人踩鷹架＋綠「快翻倍」 vs 大機器人踩煞車＋金「省 30%」；大字「開規劃」。
- ThumbC（包裝 C）：Harness 控制台三個開關全翻面；大字「沒有最佳解」。

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/v012-harness-design \
    uv run python -m manim -qh -s --media_dir out/v012-harness-design/thumb \
    videos/v012-harness-design/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403


def tbig(s, size, col, mono=False):
    return Text(s, font=MONO if mono else FONT, font_size=size, weight=BOLD, color=col)


class ThumbA(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_BASH, UP * 2.2))
        top = tbig("只留 Bash", 132, C_BASH).move_to(UP * 2.55)
        cut = DashedLine(UP * 1.3, DOWN * 3.8, dash_length=0.22).set_stroke(C_AMBER, 6)
        n1 = VGroup(tbig("69.4%", 104, C_GREEN), tbig("↑", 96, C_GREEN)).arrange(RIGHT, buff=0.12).move_to(LEFT * 3.55 + UP * 0.25)
        n2 = VGroup(tbig("10.2%", 104, C_RED), tbig("↓", 96, C_RED)).arrange(RIGHT, buff=0.12).move_to(RIGHT * 3.55 + UP * 0.25)
        b1 = bot(LEFT * 3.55 + DOWN * 2.35, 1.25, "happy", "550B")
        b2 = bot(RIGHT * 3.55 + DOWN * 2.6, 0.8, "down", "30B")
        a1 = a2 = VGroup()
        self.add(top, cut, b1, b2, n1, a1, n2, a2)


class ThumbB(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_PLAN, UP * 2.0))
        top = tbig("開規劃", 140, C_PLAN).move_to(UP * 2.5)
        sc = scaffold(LEFT * 5.0 + DOWN * 1.3, 1.9, 3.2)
        b1 = bot(LEFT * 5.0 + DOWN * 0.1, 1.05, "happy", "30B")
        t1 = tbig("快翻倍", 84, C_GREEN).move_to(LEFT * 2.05 + DOWN * 0.6)
        cut = Line(UP * 1.3, DOWN * 3.6).set_stroke(C_SUB, 3)
        b2 = bot(RIGHT * 1.55 + DOWN * 0.9, 1.7, "happy", "550B")
        br = brake(RIGHT * 1.85 + DOWN * 2.9, 1.4)
        t2 = tbig("省 30%", 84, C_AMBER).move_to(RIGHT * 4.75 + DOWN * 0.6)
        self.add(top, sc, b1, t1, cut, b2, br, t2)


class ThumbC(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_AMBER, DOWN * 1.0))
        pn = panel(DOWN * 1.35, (0, 1, 2), (0, 2), 6.9, 2.1, flipped=(0, 1, 2)).scale(1.75).move_to(DOWN * 1.45)
        t1 = tbig("沒有最佳解", 150, C_WHITE).move_to(UP * 2.3)
        self.add(pn, t1)
