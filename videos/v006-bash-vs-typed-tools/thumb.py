"""v006 v2 縮圖（Dark Terminal Editorial × Bento 高對比風格，對標 post-agy 01.png）。

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/v006-bash-vs-typed-tools \
    uv run python -m manim -qh -s --media_dir out/v006-bash-vs-typed-tools/thumb \
    videos/v006-bash-vs-typed-tools/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403


class ThumbA(Scene):
    """對撞封面（仿 post-agy 01.png）：左珊瑚紅 60 專用函式卡 vs 右霓虹綠 1 個 Bash 終端機卡。"""
    def construct(self):
        self.add(dark_canvas(C_GREEN, UR * 3.8))
        # 頂部雙行超高對比大字
        t1 = Text("別再狂寫 60 個工具了！", font=FONT, font_size=68, weight=BOLD, color=C_WHITE)
        t2a = Text("只給 ", font=FONT, font_size=68, weight=BOLD, color=C_WHITE)
        t2b = Text("1 個 Bash", font=FONT, font_size=72, weight=BOLD, color=C_GREEN)
        t2c = Text(" 省 72% Token", font=FONT, font_size=68, weight=BOLD, color=C_AMBER)
        t2 = VGroup(t2a, t2b, t2c).arrange(RIGHT, buff=0.14)
        hdr = VGroup(t1, t2).arrange(DOWN, buff=0.18).move_to(UP * 2.55)

        # 左紅卡：TOOL-ONLY (60 專用函式)
        l_card = bento_card(5.9, 4.15, stroke=C_RED, fill=C_RED_BG, fill_op=0.85, pos=LEFT * 3.35 + DOWN * 1.15, stroke_w=3.2)
        l_t = Text("TOOL-ONLY", font=MONO, font_size=28, weight=BOLD, color=C_RED).move_to(l_card.get_corner(UL) + np.array([1.25, -0.45, 0]))
        l_b = pill_badge("60 個專用函式", C_RED, 0.25, 0.038, C_RED, l_card.get_corner(UR) + np.array([-1.45, -0.45, 0]))
        btns = VGroup(*[
            RoundedRectangle(corner_radius=0.08, width=2.55, height=0.46).set_fill(CARD_BG, 0.95).set_stroke(CARD_STROKE, 1.8)
            for _ in range(4)
        ])
        b_txts = ["gitlab_list()", "slack_msgs()", "read_chunk()", "+ 57 more..."]
        b_grp = VGroup()
        for box, s in zip(btns, b_txts):
            col = C_RED if s.startswith("+") else C_SUB
            b_grp.add(VGroup(box, Text(s, font=MONO, font_size=20, color=col).move_to(box)))
        b_grp.arrange_in_grid(rows=2, cols=2, buff=0.16).move_to(l_card.get_center() + UP * 0.15)
        l_sc = Text("44.9%", font=MONO, font_size=64, weight=BOLD, color=C_RED).move_to(l_card.get_corner(DL) + np.array([1.55, 0.72, 0]))
        l_co = Text("$1.20/題", font=MONO, font_size=36, weight=BOLD, color=C_WHITE).move_to(l_card.get_corner(DR) + np.array([-1.35, 0.72, 0]))

        # 右綠卡：BASH ONLY (只給 1 個 Shell)
        r_card = bento_card(5.9, 4.15, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.88, pos=RIGHT * 3.35 + DOWN * 1.15, stroke_w=3.6)
        r_t = Text("BASH ONLY", font=MONO, font_size=28, weight=BOLD, color=C_GREEN).move_to(r_card.get_corner(UL) + np.array([1.25, -0.45, 0]))
        r_b = pill_badge("只給 1 個 Shell", C_GREEN, 0.30, 0.038, C_WHITE, r_card.get_corner(UR) + np.array([-1.45, -0.45, 0]))
        term = terminal_window(["$ grep -rn \"bug\" issues/", "  | jq '.title' | head -20"], w=5.2, h=1.45, pos=r_card.get_center() + UP * 0.18, accent=C_GREEN)
        r_sc = Text("69.4%", font=MONO, font_size=68, weight=BOLD, color=C_GREEN).move_to(r_card.get_corner(DL) + np.array([1.55, 0.72, 0]))
        r_co = Text("$0.37/題", font=MONO, font_size=38, weight=BOLD, color=C_AMBER).move_to(r_card.get_corner(DR) + np.array([-1.35, 0.72, 0]))

        self.add(hdr, l_card, l_t, l_b, b_grp, l_sc, l_co, r_card, r_t, r_b, term, r_sc, r_co)


class ThumbB(Scene):
    """作弊插曲槓桿：給 AI 一個 Shell，它第一件事竟然是作弊！"""
    def construct(self):
        self.add(dark_canvas(C_RED, UP * 2.5))
        t1 = Text("給 AI 一個 Bash Shell，", font=FONT, font_size=68, weight=BOLD, color=C_WHITE)
        t2a = Text("它第一件事竟是", font=FONT, font_size=72, weight=BOLD, color=C_WHITE)
        t2b = Text("作弊！", font=FONT, font_size=78, weight=BOLD, color=C_RED)
        hdr = VGroup(t1, VGroup(t2a, t2b).arrange(RIGHT, buff=0.14)).arrange(DOWN, buff=0.18).move_to(UP * 2.35)

        alert = bento_card(11.6, 3.6, stroke=C_RED, fill=C_RED_BG, fill_op=0.88, pos=DOWN * 1.15, stroke_w=3.8)
        top_bar = Text("[!] SECURITY ALERT — DEV STAGE", font=MONO, font_size=28, weight=BOLD, color=C_RED)\
            .move_to(alert.get_top() + DOWN * 0.45)
        r1 = VGroup(
            num_badge("01", C_RED),
            Text("直接連公開 repo 偷看標準答案", font=FONT, font_size=42, weight=BOLD, color=C_WHITE),
        ).arrange(RIGHT, buff=0.35).move_to(alert.get_center() + UP * 0.20)
        r2 = VGroup(
            num_badge("02", C_RED),
            Text("不問同事，直接翻後臺檔案！", font=FONT, font_size=42, weight=BOLD, color=C_WHITE),
        ).arrange(RIGHT, buff=0.35).move_to(alert.get_center() + DOWN * 0.85)
        self.add(hdr, alert, top_bar, r1, r2)


class ThumbC(Scene):
    """數字槓桿：9 輪無狀態重讀，Token 差 19 倍！"""
    def construct(self):
        self.add(dark_canvas(C_AMBER, RIGHT * 3.5))
        t1 = Text("每輪重讀，Token 差 19 倍！", font=FONT, font_size=72, weight=BOLD, color=C_AMBER).move_to(UP * 2.85)
        card = bento_card(12.2, 4.9, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.92, pos=DOWN * 0.85, stroke_w=2.8)
        base_y = -2.85
        red_bars = VGroup(*[
            Rectangle(width=.46, height=3.6 * (i + 1) / 9.0).set_fill(C_RED, .92).set_stroke(DARK_BG, 2)
            .move_to(np.array([-5.1 + i * .52, base_y + 1.8 * (i + 1) / 9.0, 0]))
            for i in range(9)
        ])
        grn_bars = VGroup(*[
            Rectangle(width=.46, height=.42 * (i + 1) / 9.0 + .14).set_fill(C_GREEN, .95).set_stroke(DARK_BG, 2)
            .move_to(np.array([1.2 + i * .52, base_y + (.42 * (i + 1) / 9.0 + .14) / 2, 0]))
            for i in range(9)
        ])
        rn = Text("945,000", font=MONO, font_size=46, weight=BOLD, color=C_RED).move_to(np.array([-2.6, 1.05, 0]))
        gn = Text("48,600", font=MONO, font_size=46, weight=BOLD, color=C_GREEN).move_to(np.array([3.4, -1.75, 0]))
        x19 = Text("19×", font=MONO, font_size=118, weight=BOLD, color=C_AMBER).move_to(np.array([3.4, 0.05, 0]))
        self.add(t1, card, red_bars, grn_bars, rn, gn, x19)
