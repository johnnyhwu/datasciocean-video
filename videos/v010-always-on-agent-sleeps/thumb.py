"""v010 縮圖：極簡高對比三張候選，各押不同槓桿（只用影片裡出現的元素）。
- ThumbA（包裝 A）：睡著的小鬧＋幾乎全紫的 24 小時時間軸，只有細細幾根 Run 亮條。大字「它在睡覺」、小字「睡著 = 0 token」、上方「AI Agent」。
- ThumbB（包裝 B）：審批卡裂開 paid・v3 對 refunded・v4，大字「三天後才按」「v3 ≠ v4」。
- ThumbC（反差）：城堡裡紅眼的小鬧往外炸，大字「防內鬼」。

渲染指令：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/v010-always-on-agent-sleeps \
    uv run python -m manim -qh -s --media_dir out/v010-always-on-agent-sleeps/thumb \
    videos/v010-always-on-agent-sleeps/thumb.py ThumbA ThumbB ThumbC
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403


def big(s, size, col, mono=False):
    return Text(s, font=MONO if mono else FONT, font_size=size, weight=BOLD, color=col)


class ThumbA(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_SLEEP, LEFT * 3.2 + DOWN * 0.3))
        al = alarm(LEFT * 3.4 + DOWN * 0.35, 3.4, "sleep", zzz=False)
        z = VGroup(*[big("Z", 60 + 18 * i, C_SLEEP) for i in range(3)])
        for i, zz in enumerate(z):
            zz.move_to(LEFT * 1.0 + RIGHT * 0.65 * i + UP * (1.6 + 0.6 * i))
        bar = RoundedRectangle(corner_radius=0.2, width=13.4, height=0.75).set_fill(C_SLEEP, 0.35).set_stroke(C_SLEEP, 3).move_to(DOWN * 3.15)
        runs = VGroup(*[Rectangle(width=0.12, height=1.0).set_fill(C_AMBER, 1).set_stroke(width=0).move_to(np.array([x, -3.15, 0]))
                        for x in (-4.6, -1.2, 2.3, 5.1)])
        t1 = big("它在睡覺", 120, C_WHITE).move_to(RIGHT * 3.4 + UP * 0.7)
        t2 = big("睡著 = 0 token", 64, C_AMBER).move_to(RIGHT * 3.4 + DOWN * 0.75)   # 成片審：副標別重複標題，改放片中的 0 token
        tag = big("AI Agent", 54, C_INBOX).move_to(RIGHT * 3.4 + UP * 2.2)        # 成片審：手機上一眼看出是 AI Agent
        self.add(bar, runs, al, z, t1, t2, tag)


class ThumbB(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_STALE, LEFT * 3.0))
        ac = approval_card(LEFT * 3.6 + UP * 0.3, ("退款", "paid・v3"), "cracked", w=2.6).scale(2.0)
        oc = order_card(RIGHT * 0.6 + DOWN * 2.3, "refunded", "v4", w=3.2).scale(1.35)
        t1 = big("三天後才按", 96, C_WHITE).move_to(RIGHT * 3.6 + UP * 1.8)
        t2 = big("v3 ≠ v4", 110, C_RED).move_to(RIGHT * 3.6 + UP * 0.2)
        self.add(ac, oc, t1, t2)


class ThumbC(Scene):
    def construct(self):
        self.camera.background_color = DARK_BG
        self.add(dark_canvas(C_RED, LEFT * 3.0))
        cs = castle(LEFT * 3.3 + DOWN * 0.4, 6.4, 4.4, C_SUB)
        al = alarm(LEFT * 3.3 + DOWN * 0.5, 1.6, "red", C_RED, zzz=False)
        c0 = LEFT * 3.3 + DOWN * 0.5
        arrows = VGroup(*[Arrow(c0 + 1.15 * np.array([np.cos(a), np.sin(a), 0]), c0 + 2.9 * np.array([np.cos(a), np.sin(a), 0]), buff=0, stroke_width=12, max_tip_length_to_length_ratio=0.3).set_color(C_RED)
                          for a in (0.35, 1.25, 2.1, 2.9, 4.0, 5.4)])
        t1 = big("防內鬼", 130, C_WHITE).move_to(RIGHT * 3.7 + UP * 0.8)
        t2 = big("不是防外賊", 64, C_GUARD).move_to(RIGHT * 3.7 + DOWN * 0.8)
        self.add(cs, arrows, al, t1, t2)
