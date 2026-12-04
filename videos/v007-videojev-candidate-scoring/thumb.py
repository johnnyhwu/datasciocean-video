"""v007 縮圖：極簡高對比三張候選，各押不同槓桿（只用影片裡出現的元素與數字）。
定案：ThumbC（羅盤，使用者 2026-12-04；兩輪成片審 4 位審查員有 3 位排第一，A 和 v006 雙卡版型撞）。

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/v007-videojev-candidate-scoring \
    uv run python -m manim -qh -s --media_dir out/v007-videojev-candidate-scoring/thumb \
    videos/v007-videojev-candidate-scoring/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403


def big(s, size, col, mono=False):
    return Text(s, font=MONO if mono else FONT, font_size=size, weight=BOLD, color=col)


class ThumbA(Scene):
    """雙卡對撞：144.9 秒 vs 1.12 秒，頂部互補大字「一個字都不寫」（sc01 開場）。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_GREEN, RIGHT * 3.6 + UP * 1.5))
        hdr = VGroup(big("一個字", 96, C_WHITE), big("都不寫", 96, C_GREEN)).arrange(RIGHT, buff=0.25).move_to(UP * 2.75)
        l = bento_card(5.9, 4.2, stroke=C_RED, fill=CARD_BG, fill_op=0.92, pos=LEFT * 3.3 + DOWN * 1.0, stroke_w=3.8)
        lt = big("先推理", 40, C_RED).move_to(l.get_corner(UL) + np.array([1.2, -0.6, 0]))
        lw = stopwatch(l.get_corner(UR) + np.array([-0.75, -0.75, 0]), 0.42, C_RED, 0.97)
        ln = big("144.9", 112, C_RED, mono=True).move_to(l.get_center() + DOWN * 0.1)
        lu = big("秒／題", 40, C_WHITE).move_to(l.get_bottom() + UP * 0.6)
        r = bento_card(5.9, 4.2, stroke=C_GREEN, fill=CARD_BG, fill_op=0.92, pos=RIGHT * 3.3 + DOWN * 1.0, stroke_w=4.4)
        rt = big("直接打分", 40, C_GREEN).move_to(r.get_corner(UL) + np.array([1.45, -0.6, 0]))
        rw = stopwatch(r.get_corner(UR) + np.array([-0.75, -0.75, 0]), 0.42, C_GREEN, 0.05)
        rn = big("1.12", 120, C_GREEN, mono=True).move_to(r.get_center() + DOWN * 0.1)
        ru = big("秒／題", 40, C_AMBER).move_to(r.get_bottom() + UP * 0.6)
        self.add(hdr, l, lt, lw, ln, lu, r, rt, rw, rn, ru)


class ThumbB(Scene):
    """誠實反轉：超大「129×」配「跟誰比？」，下方紅長條 vs 藍短條（sc06 賽道）。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_AMBER, UP * 1.2))
        n = big("快 129 倍", 120, C_AMBER)
        q = big("跟誰比？", 84, C_WHITE)
        VGroup(n, q).arrange(RIGHT, buff=0.35, aligned_edge=DOWN).move_to(UP * 2.3)
        card = bento_card(12.6, 3.7, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.92, pos=DOWN * 1.35, stroke_w=2.8)
        rows = VGroup()
        for y, lab, col, w, val in ((-0.25, "先推理", C_RED, 8.6, "144.9 秒"), (-1.35, "直接答", C_BLUE, 0.6, "1.355 秒"),
                                    (-2.45, "VideoJev", C_GREEN, 0.5, "1.12 秒")):
            t = big(lab, 36, col).move_to(np.array([-3.95, y, 0]), aligned_edge=RIGHT)
            bar = RoundedRectangle(corner_radius=0.12, width=w, height=0.46).set_fill(col, 0.92).set_stroke(width=0)
            bar.move_to(np.array([-3.65 + w / 2, y, 0]))
            v = big(val, 40, C_WHITE if col == C_RED else col, mono=True)
            v.next_to(bar, RIGHT, buff=0.35) if col != C_RED else v.move_to(np.array([3.4, y, 0])).set_color(DARK_BG)
            rows.add(t, bar, v)
        self.add(n, q, card, rows)


class ThumbC(Scene):
    """機制槓桿：打分頭羅盤＋三根候選指針，大字「不寫答案」「直接打分」（sc03）。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_GREEN, LEFT * 2.5))
        p = LEFT * 3.4 + DOWN * 0.5
        comp = compass_head(p, 2.5, "happy")
        g = VGroup()
        for L, a, col in (("A", PI * 0.40, C_GREEN), ("B", PI * 0.22, C_PURPLE), ("C", PI * 0.03, C_DIM)):
            g.add(needle(p, a, 2.0, col, 12))
            g.add(big(L, 56, col).move_to(p + 2.85 * np.array([np.cos(a), np.sin(a), 0])))
        g.add(Arc(radius=1.25, start_angle=PI * 0.40, angle=PI * 0.10, arc_center=p).set_stroke(C_AMBER, 9))
        t1 = big("不寫答案", 104, C_WHITE).move_to(RIGHT * 3.0 + UP * 1.2)
        t2 = big("直接打分", 112, C_GREEN).move_to(RIGHT * 3.0 + DOWN * 0.4)
        t3 = big("1.12 秒交卷", 56, C_AMBER).move_to(RIGHT * 3.0 + DOWN * 2.0)
        self.add(comp, g, t1, t2, t3)
