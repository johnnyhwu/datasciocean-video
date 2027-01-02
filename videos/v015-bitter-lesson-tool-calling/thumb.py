"""v015 縮圖（只用影片裡出現的元素）。左上角 (32,28)-(372,100) 留給識別區、右下角留給時長。
A（使用者核准的方案 E，採用）：左卡 JSON 疊滿來回乒乓箭頭 vs 右卡 寫 Python 一支腳本貫穿，正中央「該換嗎？」。
B 異常數據：三台模型從零線摔下去，−26.9。
C 否定反差：沒拆刀套的刀，「不會切菜？」。
產生：zsh videos/v015-bitter-lesson-tool-calling/thumb_make.sh
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from board import *  # noqa: E402,F401,F403


def tb(s, size, col, mono_=False):
    return Text(s, font=MONO if mono_ else FONT, font_size=size, weight=BOLD, color=col)


def fat(m, k=1.8):
    for x in m.family_members_with_points():
        x.set_stroke(width=x.get_stroke_width() * k)
    return m


class ThumbA(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(kitchen_bg(C_JSON, P(-4, 0)))
        L = RoundedRectangle(corner_radius=.35, width=6.7, height=6.35).set_fill("#33190A", 1).set_stroke(C_JSON, 12).move_to(P(-3.5, -.55))
        R = RoundedRectangle(corner_radius=.35, width=6.7, height=6.35).set_fill("#08283F", 1).set_stroke(C_PTC, 12).move_to(P(3.5, -.55))
        self.add(L, R, tb("JSON", 104, C_JSON).move_to(P(-3.5, 1.86)), tb("寫 Python", 82, C_PTC).move_to(P(3.5, 1.86)))
        for i in range(3):
            y = -1.95 - .58 * i
            self.add(arrow(P(-6.2, y), P(-1.0, y), C_JSON, 14), arrow(P(-1.0, y - .29), P(-6.2, y - .29), "#FFE1C7", 14))
        self.add(arrow(P(.75, -2.72), P(5.9, -2.72), C_KEY, 26), sheet(P(3.0, -2.72), .72))
        t = tb("該換嗎？", 180, C_KEY).move_to(P(.3, -.22))
        self.add(t.copy().set_stroke("#05080F", 30), t)


class ThumbB(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(kitchen_bg(C_BUG, P(3, 0)))
        y = 1.55
        self.add(Line(P(-7.2, y), P(7.2, y)).set_stroke(C_JSON, 12), tb("改寫 Code 就摔？", 88, C_WHITE).move_to(P(1.9, 2.95)))
        for x, v in ((-4.9, 26.9), (-2.35, 24.3), (.2, 19.8)):
            h = v * .125
            self.add(Rectangle(width=1.7, height=h).set_fill(C_BUG, 1).set_stroke(width=0).move_to(P(x, y - .06 - h / 2)), chip(P(x, y - h - .75), 2.6, C_BOT))
        self.add(tb("−26.9", 128, C_BAD).move_to(P(4.1, -.3)), tb("百分點", 60, C_WHITE).move_to(P(4.1, -1.65)))


class ThumbC(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(kitchen_bg(C_BUG, P(-3, 0)), tb("AI 不會寫 Code？", 88, C_WHITE).move_to(P(1.9, 2.95)))
        self.add(knife(P(-2.6, .2), 2.0, True, angle=-12), carrot(P(-2.6, -2.7), 2.1, 0), agent(P(3.7, -1.15), 1.9, "sweat", "shrug", True))
