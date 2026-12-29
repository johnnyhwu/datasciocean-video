"""v014 縮圖三張候選，各押不同槓桿（只用影片裡出現的元素、同一組比較的數字）。
A（推薦）雙數字對撞：高塔 65.7% 對矮塔 4.5%，大字「不是教知識」。
B 反直覺：掛滿的工具牆，選準率 3.3% 對成功率 39.3%。
C 損失：全是叉叉的地圖，6 戰 6 敗。

  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/v014-agent-skills \
    .venv/bin/python -m manim -qh -s --media_dir out/v014-agent-skills/thumb videos/v014-agent-skills/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403


def tb(s, size, col, mono=False):
    return Text(s, font=MONO if mono else FONT, font_size=size, weight=BOLD, color=col)


def bg(col, pos):
    return VGroup(rock_bg(col, pos, 1), *[Circle(radius=.5 + .4 * k).set_fill(col, .016).set_stroke(width=0).move_to(pos) for k in range(12)])


class ThumbA(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        base = -3.6
        self.add(bg(C_SKILL, P(-4, 0)), Line(P(-7.2, base), P(7.2, base)).set_stroke(ROCK_E, 8))
        t = tower(P(-5.0, base), 65.7, C_SKILL, 5.2, 2.9, unit=4)
        self.add(t, climber(P(-5.0, 2.55), .74, "happy", "cheer"))
        self.add(tb("65.7%", 118, C_SKILL).move_to(P(-.75, -.35)), tb("靠什麼？", 80, C_WHITE).move_to(P(-.85, -1.8)))
        self.add(tower(P(4.75, base), 4.5, C_KNOW, 5.2, 2.7, unit=1.5), tb("4.5%", 108, C_KNOW).move_to(P(4.75, -2.1)))
        self.add(tb("SKILL.md", 84, C_WHITE, True).move_to(P(1.0, 3.05)), tb("不是教知識？", 104, C_AMBER).move_to(P(1.75, 1.45)))


class ThumbB(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(bg(C_RED, P(4, 0)))
        w = peg_wall(P(-4.1, -.75), 100, 10, 1.24, gold=47)
        self.add(w)
        self.add(tb("塞 100 個 Skill", 96, C_WHITE).move_to(P(-.3, 3.1)))
        self.add(tb("選準", 60, C_SUB).move_to(P(.35, 1.0)), tb("3.3%", 118, C_RED).move_to(P(3.8, 1.0)))
        self.add(tb("成功", 60, C_SUB).move_to(P(.35, -1.1)), tb("39.3%", 118, C_GREEN).move_to(P(3.8, -1.1)))
        self.add(tb("沒掉？！", 88, C_AMBER).move_to(P(3.8, -3.0)))


class ThumbC(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(bg(C_RED, P(-3, 0)))
        self.add(fail_map(P(-2.9, -.55), 5.6, 4.4, 18, 5, True).scale(1.28).move_to(P(-3.4, -.6)))
        self.add(climber(P(1.55, -2.3), 1.05, "down", "shrug"))
        self.add(tb("Skill 只寫踩雷？", 92, C_WHITE).move_to(P(1.2, 3.15)))
        self.add(tb("6 戰", 140, C_WHITE).move_to(P(4.95, .75)), tb("6 敗", 140, C_RED).move_to(P(4.95, -1.35)))
