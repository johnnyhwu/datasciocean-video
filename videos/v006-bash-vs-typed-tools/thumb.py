"""v006 三張專用構圖縮圖（1280×720），各押不同槓桿：
- ThumbA（對錯槓桿）：60 個工具打大紅叉 vs 1 個發光 Bash 終端機打綠勾，大字「60 工具 竟然輸了？」
- ThumbB（表情槓桿）：特寫冒汗小窗扛著爆倉 500 灰磚 vs 自信小管只拿 20 金卡，大字「省 72% Token！」
- ThumbC（數字槓桿）：巨型紅色 945K 帳單階梯 vs 細小青綠 48K，大字「帳單差 19 倍！」

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v006-bash-vs-typed-tools \
    PYTHONPATH=lib:videos/v006-bash-vs-typed-tools \
    uv run python -m manim -qh -s --media_dir out/v006-bash-vs-typed-tools/thumb \
    videos/v006-bash-vs-typed-tools/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403

GOLD_BRIGHT = "#FFD45A"


def _thumb_bg():
    """比片內更亮、中間泛青綠光往外變暗的縮圖底色。"""
    bg = Rectangle(width=16, height=9.5).set_fill("#091E28", 1).set_stroke(width=0)
    glow = Circle(radius=5.2).set_fill("#145968", 0.36).set_stroke(width=0).shift(UP * .2)
    glow2 = Circle(radius=3.1).set_fill("#1B7D8C", 0.28).set_stroke(width=0).shift(UP * .2)
    return VGroup(bg, glow, glow2)


def _hero_title(line1, line2="", pos=UP * 2.55, size=92):
    """亮金色大字＋深色描邊與陰影（手機小圖一眼看懂）。"""
    def _one(s):
        sh = Text(s, font=FONT, font_size=size, weight=BOLD, color="#041016").shift(DOWN * .09 + RIGHT * .09)
        ol = Text(s, font=FONT, font_size=size, weight=BOLD, color="#061620").set_stroke("#061620", width=14)
        fg = Text(s, font=FONT, font_size=size, weight=BOLD, color=GOLD_BRIGHT)
        return VGroup(sh, ol, fg)
    if line2:
        g = VGroup(_one(line1), _one(line2)).arrange(DOWN, buff=.18).move_to(pos)
    else:
        g = _one(line1).move_to(pos)
    return g


class ThumbA(Scene):
    """對錯槓桿：60 顆工具牆打紅叉 vs 單一發光 Bash 終端機打綠勾。"""
    def construct(self):
        self.add(_thumb_bg())
        # 左：60 工具牆（打大紅叉）
        wall_box = RoundedRectangle(corner_radius=.25, width=5.0, height=3.6)\
            .set_fill(PANEL, .85).set_stroke(C_TOOL, 6).move_to(LEFT * 3.5 + DOWN * 0.9)
        grid = VGroup()
        for r in range(6):
            for c in range(10):
                cell = RoundedRectangle(corner_radius=.05, width=.34, height=.36)\
                    .set_fill(C_TOOL, .45).set_stroke(C_TOOL, 2)\
                    .move_to(wall_box.get_center() + np.array([(-2.02 + c * .45), (1.20 - r * .48), 0]))
                grid.add(cell)
        x1 = Line(wall_box.get_corner(UL) + DR * .35, wall_box.get_corner(DR) + UL * .35).set_stroke(BAD, 16)
        x2 = Line(wall_box.get_corner(UR) + DL * .35, wall_box.get_corner(DL) + UR * .35).set_stroke(BAD, 16)
        n_l = Text("44.9%", font="STIX Two Text", font_size=64, weight=BOLD, color=C_TOOL).next_to(wall_box, DOWN, buff=.22)

        # 右：發光 Bash 終端機（打綠勾）
        halo = RoundedRectangle(corner_radius=.35, width=5.3, height=3.9)\
            .set_fill(C_BASH, .20).set_stroke(GOLD_BRIGHT, 8).move_to(RIGHT * 3.5 + DOWN * 0.9)
        term = RoundedRectangle(corner_radius=.25, width=4.9, height=3.5)\
            .set_fill(SCREEN, 1).set_stroke(C_BASH, 7).move_to(halo)
        ptxt = Text(">_ bash", font="STIX Two Text", font_size=78, weight=BOLD, color=C_BASH).move_to(term)
        chk = VMobject().set_points_as_corners([LEFT * .55 + UP * .05, LEFT * .12 + DOWN * .42, RIGHT * .68 + UP * .52])\
            .set_stroke(GOOD, 16).move_to(term.get_corner(UR) + DL * .55)
        n_r = Text("69.4%", font="STIX Two Text", font_size=72, weight=BOLD, color=GOLD_BRIGHT).next_to(halo, DOWN, buff=.14)

        vs = Text("VS", font="STIX Two Text", font_size=62, weight=BOLD, color=INK).move_to(DOWN * 0.9)
        title = _hero_title("拿掉 60 工具，反而更準？", pos=UP * 2.55, size=78)
        self.add(wall_box, grid, x1, x2, n_l, halo, term, ptxt, chk, n_r, vs, title)


class ThumbB(Scene):
    """表情槓桿：特寫冒汗小窗 vs 自信小管（省 72% Token）。"""
    def construct(self):
        self.add(_thumb_bg())
        cw = char_window(LEFT * 3.5 + DOWN * 0.75, s=2.2, mood="sweat")
        cp = char_pipe(RIGHT * 3.3 + DOWN * 0.75, s=2.2, mood="cool")
        arr = Arrow(LEFT * 1.1 + DOWN * 0.75, RIGHT * 0.9 + DOWN * 0.75, color=GOLD_BRIGHT, stroke_width=14)
        l_num = Text("945K", font="STIX Two Text", font_size=64, weight=BOLD, color=BAD).next_to(cw, DOWN, buff=.25)
        r_num = Text("264K", font="STIX Two Text", font_size=72, weight=BOLD, color=C_BASH).next_to(cp, DOWN, buff=.25)
        title = _hero_title("AI 狂燒 Token？只差這一步", pos=UP * 2.55, size=78)
        self.add(cw, cp, arr, l_num, r_num, title)


class ThumbC(Scene):
    """數字槓桿：巨型紅色 945K 帳單階梯 vs 貼地青綠 48K，大字「帳單差 19 倍！」"""
    def construct(self):
        self.add(_thumb_bg())
        base_y = -2.85
        red_bars = VGroup()
        for i in range(9):
            h = 4.2 * (i + 1) / 9.0
            b = Rectangle(width=.52, height=h).set_fill(BAD, .90).set_stroke("#061620", 3)\
                .move_to(np.array([-5.6 + i * .58, base_y + h / 2, 0]))
            red_bars.add(b)
        grn_bars = VGroup()
        for i in range(9):
            h = .50 * (i + 1) / 9.0 + .16
            b = Rectangle(width=.52, height=h).set_fill(C_BASH, .95).set_stroke("#061620", 3)\
                .move_to(np.array([1.2 + i * .58, base_y + h / 2, 0]))
            grn_bars.add(b)
        r_t = Text("945,000", font="STIX Two Text", font_size=62, weight=BOLD, color=BAD).move_to(np.array([-3.3, 1.85, 0]))
        g_t = Text("48,600", font="STIX Two Text", font_size=62, weight=BOLD, color=C_BASH).move_to(np.array([3.6, -1.55, 0]))
        big19 = Text("19×", font="STIX Two Text", font_size=132, weight=BOLD, color=GOLD_BRIGHT).move_to(np.array([3.6, 0.35, 0]))
        title = _hero_title("每輪重讀，Token 差 19 倍！", pos=UP * 2.85, size=76)
        self.add(red_bars, grn_bars, r_t, g_t, big19, title)
