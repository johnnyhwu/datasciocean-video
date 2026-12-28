"""v009 縮圖：極簡高對比三張候選，各押不同槓桿（只用影片裡出現的元素與數字）。
- ThumbA（包裝 A，關卡 2 已選）：一張收據，藍色 cache read 長條撐滿；output 只剩一點橘，掛「單價 ×80」。大字「便宜的最貴」。
- ThumbB（扭蛋槓桿）：扭蛋機吐出一短一長兩張收據，大字「同一題」「差 30 倍」（h10 極端 ×30）。
- ThumbC（反直覺槓桿）：四根柱子先升後降，最貴那根蓋紅色「故障訊號」章，大字「越貴越好？」。

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/v009-coding-agents-spend-your-money \
    uv run python -m manim -qh -s --media_dir out/v009-coding-agents-spend-your-money/thumb \
    videos/v009-coding-agents-spend-your-money/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403


def big(s, size, col, mono=False):
    return Text(s, font=MONO if mono else FONT, font_size=size, weight=BOLD, color=col)


def zig_paper(center, w, h):
    """收據紙：下緣鋸齒。"""
    c = np.array(center, dtype=float)
    x0, x1, y0, y1 = c[0] - w / 2, c[0] + w / 2, c[1] - h / 2, c[1] + h / 2
    n = 12
    pts = [np.array([x0, y1, 0]), np.array([x1, y1, 0])]
    for i in range(n + 1):
        x = x1 - (x1 - x0) * i / n
        pts.append(np.array([x, y0 + (0.12 if i % 2 else 0), 0]))
    return Polygon(*pts).set_fill(PAPER, 0.97).set_stroke(width=0)


class ThumbA(Scene):
    """收據揭曉：cache read 撐滿、output 一點點，右邊大字「便宜的／最貴」。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_CACHE, LEFT * 3.2 + DOWN * 0.3))
        c = LEFT * 3.15 + DOWN * 0.05
        w, h = 6.0, 4.9
        paper = zig_paper(c, w, h)
        head = big("TOKEN 帳單", 40, INK).move_to(c + UP * (h / 2 - 0.5))
        rows = VGroup()
        spec = [("output", C_OUT, 0.04), ("cache read", C_CACHE, 1.0)]
        for i, (name, col, frac) in enumerate(spec):
            y = c[1] + 0.7 - i * 1.8
            lab = big(name, 44, INK).move_to(np.array([c[0] - w / 2 + 0.35, y + 0.42, 0]), aligned_edge=LEFT)
            track = RoundedRectangle(corner_radius=0.16, width=w - 0.7, height=0.5).set_fill("#CBD5E1", 1).set_stroke(width=0)
            track.move_to(np.array([c[0], y - 0.3, 0]))
            bw = max(0.32, (w - 0.7) * frac)
            bar = RoundedRectangle(corner_radius=0.16, width=bw, height=0.5).set_fill(col, 1).set_stroke(width=0)
            bar.move_to(track.get_left() + RIGHT * bw / 2)
            rows.add(lab, track, bar)
        gold = SurroundingRectangle(rows[3:], color=C_AMBER, buff=0.14, corner_radius=0.1, stroke_width=7)
        tag = pill_badge("單價 ×80", C_OUT, 0.95, 0.056, DARK_BG, ORIGIN)
        tag.next_to(rows[0], RIGHT, buff=0.4)
        t1 = big("便宜的", 120, C_CACHE).move_to(RIGHT * 3.75 + UP * 1.05)
        t2 = big("最貴", 168, C_WHITE).move_to(RIGHT * 3.75 + DOWN * 1.05)
        self.add(paper, head, rows, gold, tag, t1, t2)


class ThumbB(Scene):
    """扭蛋：同一題跑 4 次，一短一長兩張收據。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_RED, LEFT * 3.5 + DOWN * 0.5))
        g = gacha(LEFT * 4.6 + DOWN * 0.1, 2.0)
        short = Rectangle(width=1.0, height=1.1).set_fill(PAPER, 0.97).set_stroke(C_GREEN, 5)
        short.move_to(LEFT * 2.0 + UP * 0.8)
        long_ = Rectangle(width=1.0, height=6.6).set_fill(PAPER, 0.97).set_stroke(C_RED, 5)
        long_.move_to(LEFT * 0.55 + DOWN * 0.15)
        for r, n in ((short, 4), (long_, 30)):
            for i in range(n):
                y = r.get_top()[1] - 0.2 - i * 0.21
                if y < r.get_bottom()[1] + 0.12:
                    break
                r.add(Line(np.array([r.get_left()[0] + 0.15, y, 0]), np.array([r.get_right()[0] - 0.15, y, 0])).set_stroke(C_DIM, 2))
        t1 = big("同一題", 104, C_WHITE).move_to(RIGHT * 3.75 + UP * 1.5)
        t2 = big("差 30 倍", 112, C_RED).move_to(RIGHT * 3.75 + DOWN * 0.35)
        t3 = big("跑 4 次的帳單", 52, C_SUB).move_to(RIGHT * 3.75 + DOWN * 2.05)
        self.add(g, short, long_, t1, t2, t3)


class ThumbC(Scene):
    """花越多，不代表做越好：柱子先升後降，最貴那根蓋「故障訊號」。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_LOOP, LEFT * 3.0))
        base = LEFT * 6.0 + DOWN * 2.4
        hs = [1.4, 3.6, 3.7, 2.9]
        cols = [C_GREEN, C_GREEN, C_GREEN, C_RED]
        bars = VGroup()
        for i, (hh, col) in enumerate(zip(hs, cols)):
            b = Rectangle(width=1.05, height=hh).set_fill(col, 0.95).set_stroke(width=0)
            b.move_to(base + RIGHT * (0.75 + 1.45 * i) + UP * hh / 2)
            bars.add(b)
        axis = Line(base, base + RIGHT * 6.1).set_stroke(C_SUB, 4)
        curve = VMobject().set_points_smoothly([b.get_top() + UP * 0.25 for b in bars]).set_stroke(C_WHITE, 6)
        money = big("花費 →", 44, C_SUB).next_to(axis, DOWN, buff=0.25)
        stamp = big_stamp("故障訊號", C_RED, bars[3].get_center() + UP * 0.2 + LEFT * 0.35, -12, 0.075)
        stamp[0].set_fill(DARK_BG, 0.85)
        t1 = big("越貴", 150, C_WHITE).move_to(RIGHT * 3.95 + UP * 1.2)
        t2 = big("越好？", 150, C_LOOP).move_to(RIGHT * 3.95 + DOWN * 0.95)
        self.add(axis, bars, curve, money, stamp, t1, t2)


class ThumbD(Scene):
    """重包裝（E6，2026-12-28）：同一題，最便宜與最貴的兩張帳單（h9～h10，極端 30 倍）。"""

    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_RED, LEFT * 3.5))

        def bill(x, top, h, col, label):
            r = zig_paper([x, top - h / 2, 0], 2.5, h)
            lines = VGroup(*[Line([x - .9, top - 1.35 - i * .42, 0], [x + .9, top - 1.35 - i * .42, 0]).set_stroke(C_DIM, 7)
                             for i in range(int((h - 1.6) / .42))])
            return VGroup(r, lines, big(label, 72, col).move_to([x, top - .65, 0]))
        self.add(bill(-5.2, 3.6, 1.6, "#0F8A5F", "×1"), bill(-2.2, 3.6, 7.3, "#D32F45", "×30"))
        self.add(big("同一題", 128, C_WHITE).move_to([3.35, 1.55, 0]), big("差 30 倍", 138, C_RED).move_to([3.35, -1.0, 0]))
