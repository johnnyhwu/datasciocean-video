"""v008 縮圖：極簡高對比三張候選，各押不同槓桿（只用影片裡出現的元素與數字）。

- ThumbA（對錯）：液壓機整盤壓下 100 格，97 格綠糊成灰、3 格紅還在；大字「別急著壓縮」（sc01 h10–h11）。
- ThumbB（數字）：一排骨牌從第二張開始全倒；大字「改錯位置」＋「計算量 ×7.7」（sc04 d4、d15；理論計算量，不寫「貴」）。
- ThumbC（角色）：分揀手臂小揀放大、冒汗，下方五個收納格；大字「留？存？壓？刪？」（sc01 h12、sc02）。

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v008-context-keep-offload-compress-delete \
    PYTHONPATH=lib:videos/v008-context-keep-offload-compress-delete \
    uv run python -m manim -qh -s --media_dir out/v008-context-keep-offload-compress-delete/thumb \
    videos/v008-context-keep-offload-compress-delete/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403
from world import _icon  # noqa: E402,F401


def big(s, size, col, mono=False):
    return Text(s, font=MONO if mono else FONT, font_size=size, weight=BOLD, color=col)


class ThumbA(Scene):
    """對錯：一壓 97 格原文全糊。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_RED, LEFT * 3.2 + DOWN * 0.3))
        g = grid100(LEFT * 3.4 + DOWN * 0.75, cell=0.34, gap=0.07, state="crushed")
        pr = press(LEFT * 3.4 + UP * 1.55, 4.6, rod=0.5)
        hdr = VGroup(big("別急著", 120, C_WHITE), big("壓縮", 140, C_RED)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        hdr.move_to(RIGHT * 3.3 + UP * 0.9)
        sub = big("97 條原文被改寫", 52, C_AMBER).move_to(RIGHT * 3.3 + DOWN * 1.75)
        self.add(g, pr, hdr, sub)


class ThumbB(Scene):
    """數字：改錯位置，後面全倒。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_ORANGE, DOWN * 0.5))
        hdr = big("改 context 開頭", 104, C_WHITE).move_to(UP * 2.55)
        row = domino_row(7, ORIGIN, fallen_from=1, w=0.55, h=2.1, gap=0.38)
        row.scale(0.78).move_to(LEFT * 2.6 + DOWN * 0.45)
        num = big("×7.7", 150, C_AMBER).move_to(RIGHT * 4.0 + DOWN * 0.2)
        lab = big("計算量", 56, C_ORANGE).next_to(num, DOWN, buff=0.2)
        self.add(hdr, row, num, lab)


class ThumbC(Scene):
    """角色：小揀不知道該往哪一格放。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_GREEN, UP * 0.8))
        cl = claw(LEFT * 4.2 + UP * 0.35, 2.2, mood="worry", open_=True, sweat=True, rod=0.1)
        blk = text_block(cl.grip + DOWN * 1.05, C_GREEN, 2.0, 1.3, 4)
        bins = VGroup(*[bin_box(k, RIGHT * (2.05 * (i % 3) + 1.0 * (i // 3)) + DOWN * (1.95 * (i // 3)), 1.85, 1.7, icon_s=1.6, frac=0.040, icon_dy=0.22)
                        for i, k in enumerate(BIN_ORDER)])
        bins.move_to(RIGHT * 2.85 + DOWN * 0.75)
        hdr = big("留？存？壓？刪？", 96, C_WHITE).move_to(UP * 2.75 + RIGHT * 0.4)
        self.add(cl, blk, bins, hdr)


class ThumbD(Scene):
    """重包裝（E6，2026-12-28）：context 滿了，三個大按鈕不知道按哪個（h4、h12、p6～p10）。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_RED, UP * 2.2))
        full = RoundedRectangle(corner_radius=0.2, width=12.6, height=1.95).set_fill(C_RED, 1).set_stroke(C_WHITE, 6).move_to(UP * 2.35)
        self.add(full, big("塞滿了！按哪個？", 100, C_WHITE).move_to(full))
        for x, s, col in ((-4.3, "留", C_GREEN), (0, "壓", C_AMBER), (4.3, "刪", C_RED)):
            b = RoundedRectangle(corner_radius=0.3, width=3.9, height=3.9).set_fill(col, 0.16).set_stroke(col, 9).move_to(RIGHT * x + DOWN * 1.3)
            self.add(b, big(s, 200, col).move_to(b))
