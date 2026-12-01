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
    """極簡對撞封面：60 工具 vs 1 個黑框（手機 2 秒可讀，不重複標題字）。"""
    def construct(self):
        self.add(dark_canvas(C_GREEN, UR * 3.8))
        # 頂部極簡大字（與標題互補，不重複）
        ta = Text("60 工具", font=FONT, font_size=84, weight=BOLD, color=C_RED)
        tv = Text("VS", font=MONO, font_size=62, weight=BOLD, color=C_SUB)
        tb = Text("1 個黑框", font=FONT, font_size=88, weight=BOLD, color=C_GREEN)
        hdr = VGroup(ta, tv, tb).arrange(RIGHT, buff=0.38).move_to(UP * 2.65)

        # 左紅卡：60 專用工具
        l_card = bento_card(5.85, 4.35, stroke=C_RED, fill=C_RED_BG, fill_op=0.88, pos=LEFT * 3.35 + DOWN * 0.95, stroke_w=3.6)
        l_t = Text("TOOL-ONLY", font=MONO, font_size=36, weight=BOLD, color=C_RED).move_to(l_card.get_top() + DOWN * 0.65)
        l_sc = Text("44.9%", font=MONO, font_size=108, weight=BOLD, color=C_RED).move_to(l_card.get_center() + UP * 0.05)
        l_co = Text("$1.20 / 題", font=MONO, font_size=46, weight=BOLD, color=C_WHITE).move_to(l_card.get_bottom() + UP * 0.72)

        # 右綠卡：只給 1 個 Bash
        r_card = bento_card(5.85, 4.35, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.90, pos=RIGHT * 3.35 + DOWN * 0.95, stroke_w=4.2)
        r_t = Text(">_ BASH ONLY", font=MONO, font_size=36, weight=BOLD, color=C_GREEN).move_to(r_card.get_top() + DOWN * 0.65)
        r_sc = Text("69.4%", font=MONO, font_size=114, weight=BOLD, color=C_GREEN).move_to(r_card.get_center() + UP * 0.05)
        r_co = Text("$0.37 / 題", font=MONO, font_size=48, weight=BOLD, color=C_AMBER).move_to(r_card.get_bottom() + UP * 0.72)

        self.add(hdr, l_card, l_t, l_sc, l_co, r_card, r_t, r_sc, r_co)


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
    """實測數據槓桿：945k → 264k（−72% Token），與標題 100% 一致且標清紅綠雙方。"""
    def construct(self):
        self.add(dark_canvas(C_AMBER, RIGHT * 3.5))
        t1a = Text("只換介面，省 ", font=FONT, font_size=76, weight=BOLD, color=C_WHITE)
        t1b = Text("72% Token", font=FONT, font_size=82, weight=BOLD, color=C_AMBER)
        hdr = VGroup(t1a, t1b).arrange(RIGHT, buff=0.14).move_to(UP * 2.80)

        card = bento_card(12.2, 4.95, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.92, pos=DOWN * 0.85, stroke_w=2.8)
        base_y = -2.35
        red_bar = RoundedRectangle(corner_radius=0.14, width=3.2, height=3.15).set_fill(C_RED, .92).set_stroke(C_RED, 2)\
            .move_to(np.array([-3.0, base_y + 1.575, 0]))
        grn_bar = RoundedRectangle(corner_radius=0.14, width=3.2, height=0.88).set_fill(C_GREEN, .95).set_stroke(C_GREEN, 2)\
            .move_to(np.array([3.0, base_y + 0.44, 0]))

        rn = Text("945k", font=MONO, font_size=62, weight=BOLD, color=C_RED).next_to(red_bar, UP, buff=0.20)
        gn = Text("264k", font=MONO, font_size=62, weight=BOLD, color=C_GREEN).next_to(grn_bar, UP, buff=0.20)
        rl = Text("60 個專用工具", font=FONT, font_size=36, weight=BOLD, color=C_WHITE).move_to(np.array([-3.0, -2.85, 0]))
        gl = Text("1 個 Bash Shell", font=FONT, font_size=36, weight=BOLD, color=C_GREEN).move_to(np.array([3.0, -2.85, 0]))
        d72 = Text("−72%", font=MONO, font_size=118, weight=BOLD, color=C_AMBER).move_to(np.array([3.0, 0.55, 0]))
        self.add(hdr, card, red_bar, grn_bar, rn, gn, rl, gl, d72)
