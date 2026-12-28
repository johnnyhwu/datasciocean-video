"""v011 縮圖：極簡高對比三張候選，各押不同槓桿（只用影片裡出現的元素）。
- ThumbA（包裝 A）：同一隻蟹，背大殼冒汗 vs 背小殼開心；大字「換個殼」「貴 5.1 倍」，綠字「成功率幾乎一樣」。
- ThumbB（包裝 B）：主蟹身後冒出一大群粉色子代理；大字「開子代理」「24×」。
- ThumbC（包裝 C）：23 格工具牆只亮 5 格；大字「23 個工具」「只用 5 個」。

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/v011-harness-tax \
    uv run python -m manim -qh -s --media_dir out/v011-harness-tax/thumb \
    videos/v011-harness-tax/thumb.py ThumbA ThumbB ThumbC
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
        self.add(dark_canvas(C_HARN, LEFT * 3.2 + DOWN * 0.3))
        c1 = crab(LEFT * 4.3 + DOWN * 0.3, 2.0, "sweat", "cc")
        c2 = crab(LEFT * 1.3 + DOWN * 1.4, 1.5, "happy", "pi")
        t0 = tbig("成功率幾乎一樣", 56, C_GREEN).move_to(RIGHT * 3.6 + UP * 2.3)
        t1 = tbig("換個殼", 130, C_WHITE).move_to(RIGHT * 3.6 + UP * 0.75)
        t2 = tbig("貴 5.1 倍", 120, C_AMBER).move_to(RIGHT * 3.6 + DOWN * 1.1)
        self.add(c1, c2, t0, t1, t2)


class ThumbB(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_SUB_A, LEFT * 3.0))
        boss = crab(LEFT * 4.9 + DOWN * 0.3, 2.0, "neutral", "codex")
        kids = VGroup()
        for i, (x, y) in enumerate(((-2.4, 1.9), (-1.3, 1.1), (-2.5, 0.1), (-1.2, -0.7), (-2.3, -1.6), (-1.0, -2.5), (-3.6, -2.6), (-0.3, 0.4), (-0.2, 2.2))):
            kids.add(crab(np.array([x, y, 0]), 0.62, "wow", "pi", col=C_SUB_A))
        t1 = tbig("開子代理", 104, C_WHITE).move_to(RIGHT * 3.7 + UP * 1.3)
        t2 = tbig("成本 24×", 112, C_SUB_A).move_to(RIGHT * 3.7 + DOWN * 0.55)
        self.add(boss, kids, t1, t2)


class ThumbC(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_PREFIX, LEFT * 3.0))
        wall = tool_wall(LEFT * 3.4, 23, (0, 3, 8, 13, 19), 6, 0.78, 0.18, grey=True).scale(1.05)
        t1 = tbig("23 個工具", 96, C_WHITE).move_to(RIGHT * 3.7 + UP * 1.0)
        t2 = tbig("只用 5 個", 104, C_GREEN).move_to(RIGHT * 3.7 + DOWN * 0.8)
        self.add(wall, t1, t2)


class ThumbD(Scene):
    """重包裝（E6，2026-12-28）：同一個模型、同一批題目的每題花費對撞（h1～h4）。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_RED, LEFT * 3.4))
        self.add(tbig("成功率幾乎一樣", 104, C_WHITE).move_to(UP * 2.75))
        for x, name, val, col, fill in ((-3.35, "Claude Code", "$0.152", C_RED, C_RED_BG), (3.35, "Pi", "$0.030", C_GREEN, C_GREEN_BG)):
            self.add(bento_card(6.2, 4.6, stroke=col, fill=fill, fill_op=1, pos=RIGHT * x + DOWN * 1.05, stroke_w=8))
            self.add(tbig(name, 66, C_WHITE).move_to([x, .45, 0]), tbig(val, 118, col, mono=True).move_to([x, -1.15, 0]),
                     tbig("每題", 50, C_SUB).move_to([x, -2.6, 0]))
