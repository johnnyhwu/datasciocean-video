"""v009 關卡 2 草圖：每章一張低解析度靜態構圖（只看版面與道具，不是成品）。

渲染：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" uv run manim -ql -s \
      videos/v009-coding-agents-spend-your-money/sketches/sketch.py Sk01 ...
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
sys.path.insert(0, str(ROOT / "videos" / "v006-bash-vs-typed-tools"))
from world import *  # noqa: E402,F401,F403

C_CACHE = "#7EC8F2"   # cache read
C_OUT = "#FF9F5A"     # output
C_LOOP = "#FF8FB1"    # 重複／鬼打牆
C_EST = "#C9A7FF"     # 估價
C_CTRL = "#5FE0C8"    # 管控設計
SUB_Y = -1.98         # 字幕區頂緣


def sub_zone():
    """草圖用：標出字幕保留區（成品不畫）。"""
    r = Rectangle(width=14.2, height=1.9).set_fill("#FFFFFF", 0.03).set_stroke(C_SUB, 1, 0.35)
    r.move_to(np.array([0, SUB_Y - 0.95, 0]))
    t = T("字幕區", 0.038, C_SUB).move_to(r).set_opacity(0.5)
    return VGroup(r, t)


def meter(pos, s=1.0, mood="calm"):
    """計費錶「小計」：計程車錶造型＋數字窗＋LED 眼睛。"""
    p = np.array(pos, dtype=float)
    body = RoundedRectangle(corner_radius=0.18 * s, width=1.7 * s, height=1.15 * s)\
        .set_fill("#1B2436", 1).set_stroke(C_AMBER, 2.2).move_to(p)
    win = RoundedRectangle(corner_radius=0.08 * s, width=1.3 * s, height=0.4 * s)\
        .set_fill("#05080F", 1).set_stroke(C_SUB, 1).move_to(p + DOWN * 0.22 * s)
    digits = Text("$ 0.00", font=MONO, font_size=int(20 * s), color=C_GREEN).move_to(win)
    eyes = VGroup(*[Dot(radius=0.07 * s, color=C_WHITE).move_to(p + np.array([dx * s, 0.25 * s, 0]))
                    for dx in (-0.28, 0.28)])
    g = VGroup(body, win, digits, eyes)
    if mood == "sweat":
        g.add(*[Ellipse(width=0.1 * s, height=0.17 * s).set_fill(C_CACHE, 0.9).set_stroke(width=0)
                .move_to(p + np.array([0.95 * s + i * 0.16 * s, 0.38 * s - i * 0.18 * s, 0])) for i in range(2)])
    g.overlap_ok = True
    return g


def receipt(pos, rows, w=4.6, covered=False, reveal=None):
    """收據：每行（名稱、長條比例、顏色）。covered＝金額蓋貼紙。"""
    p = np.array(pos, dtype=float)
    h = 0.62 * len(rows) + 0.9
    paper = Polygon(*[p + np.array(v) for v in [
        (-w / 2, h / 2, 0), (w / 2, h / 2, 0), (w / 2, -h / 2, 0),
        *[(w / 2 - (i + 0.5) * w / 10, -h / 2 + (0.09 if i % 2 == 0 else 0), 0) for i in range(10)],
        (-w / 2, -h / 2, 0)]]).set_fill("#E9EEF6", 0.96).set_stroke(width=0)
    head = T("TOKEN 帳單", 0.038, "#1F2937").move_to(p + UP * (h / 2 - 0.3))
    g = VGroup(paper, head)
    for i, (name, ratio, col) in enumerate(rows):
        y = h / 2 - 0.82 - i * 0.62
        lab = T(name, 0.038, "#1F2937").move_to(p + np.array([-w / 2 + 0.2, y, 0]), aligned_edge=LEFT)
        bar = prog_bar(1.5, 0.2, ratio, col, bg_col="#CBD5E1", pos=p + np.array([w / 2 - 0.95, y, 0]))
        g.add(lab, bar)
        if covered:
            st = RoundedRectangle(corner_radius=0.05, width=1.5, height=0.34).set_fill(C_AMBER, 0.95)\
                .set_stroke(width=0).move_to(bar).rotate(0.06 * (1 if i % 2 else -1))
            q = B("?", 0.038, "#1F2937").move_to(st)
            g.add(st, q)
        if reveal == i:
            g.add(SurroundingRectangle(VGroup(lab, bar), color=C_AMBER, buff=0.08, corner_radius=0.06, stroke_width=4))
    g.overlap_ok = True
    return g


def coins(center, n_rows, n_cols, r, col, gap=0.03):
    g = VGroup()
    for i in range(n_rows):
        for j in range(n_cols):
            g.add(Circle(radius=r).set_fill(col, 0.95).set_stroke(DARK_BG, 1)
                  .move_to(np.array(center) + np.array([(j - (n_cols - 1) / 2) * (2 * r + gap), i * (2 * r + gap), 0])))
    g.overlap_ok = True
    return g


def capsule(pos, col, s=1.0):
    top = Sector(radius=0.32 * s, start_angle=0, angle=PI).set_fill(col, 0.95).set_stroke(width=0)
    bot = Sector(radius=0.32 * s, start_angle=PI, angle=PI).set_fill(C_WHITE, 0.9).set_stroke(width=0)
    return VGroup(top, bot).move_to(pos)


def strip(pos, w, h, col):
    """吐出的收據紙條（長度＝金額）。"""
    return Rectangle(width=w, height=h).set_fill("#E9EEF6", 0.95).set_stroke(col, 2).move_to(pos)


class Sk(Scene):
    accent = C_BLUE

    def setup(self):
        self.add(dark_canvas(self.accent))
        self.add(sub_zone())


# ---------------------------------------------------------------- sc01
class Sk01(Sk):
    accent = C_CACHE

    def construct(self):
        printer = RoundedRectangle(corner_radius=0.18, width=5.0, height=0.55).set_fill("#1B2436", 1)\
            .set_stroke(C_SUB, 2).move_to(np.array([-3.3, 2.55, 0]))
        rec = receipt([-3.3, 0.45, 0], [("output", 0.12, C_OUT), ("沒快取的 input", 0.08, C_SUB),
                                        ("cache creation", 0.18, C_SUB), ("cache read", 0.92, C_CACHE)],
                      covered=False, reveal=3)
        tag = pill_badge("output 單價 ≈ cache read × 80", C_OUT, pos=np.array([2.4, 2.45, 0]))
        ratio_card = bento_card(4.6, 1.25, pos=np.array([2.4, 1.15, 0]))
        ratio = B("input : output = 153.85 : 1", 0.04, C_CACHE).move_to(ratio_card)
        gacha_card = bento_card(4.6, 1.75, pos=np.array([2.4, -0.55, 0]))
        caps = VGroup(capsule(np.array([0.9, -0.3, 0]), C_GREEN, 0.9),
                      capsule(np.array([1.9, -0.3, 0]), C_RED, 0.9))
        s1 = strip(np.array([3.05, -0.3, 0]), 0.3, 0.3, C_GREEN)
        s2 = strip(np.array([3.75, -0.3, 0]), 0.3, 0.95, C_RED)
        x30 = B("同題 4 次：最多差 30 倍", 0.038, C_RED).move_to(np.array([2.4, -1.15, 0]))
        plumb = Plumb(scale=0.42)
        plumb.place(np.array([5.9, 0.6, 0]))
        self.add(printer, rec, tag, ratio_card, ratio, gacha_card, caps, s1, s2, x30, plumb)


# ---------------------------------------------------------------- sc02
class Sk02(Sk):
    accent = C_CACHE

    def construct(self):
        self.add(chapter_badge("01・最便宜的，變成最貴的", C_CACHE))
        pills = VGroup(*[pill_badge(s, C_SUB, frac=0.038) for s in
                         ["8 款模型", "SWE-bench Verified 500 題", "OpenHands", "每題 ×4", "16,000 條軌跡"]])\
            .arrange(RIGHT, buff=0.18).move_to(np.array([0, 2.55, 0]))
        left = bento_card(6.3, 3.6, pos=np.array([-3.35, 0.15, 0]))
        right = bento_card(6.3, 3.6, pos=np.array([3.35, 0.15, 0]))
        # 天平：左低（藍）右高（橘）
        pivot = Triangle().scale(0.25).set_fill(C_SUB, 1).set_stroke(width=0).move_to(np.array([-3.35, -0.95, 0]))
        post = Line(np.array([-3.35, -0.75, 0]), np.array([-3.35, 0.55, 0])).set_stroke(C_SUB, 5)
        beam = Line(np.array([-5.6, 0.25, 0]), np.array([-1.1, 0.85, 0])).set_stroke(C_WHITE, 5)
        lpan = coins([-5.6, -0.25, 0], 4, 7, 0.08, C_CACHE)
        rpan = coins([-1.1, 0.45, 0], 1, 3, 0.15, C_OUT)
        ll = T("回顧 15 萬字 × 1 元", 0.038, C_CACHE).move_to(np.array([-5.0, 1.45, 0]))
        rl = T("寫 500 字 × 80 元", 0.038, C_OUT).move_to(np.array([-1.65, 1.45, 0]))
        nums = B("15 萬  vs  4 萬", 0.04, C_AMBER).move_to(np.array([-3.35, -1.35, 0]))
        # 雪球坡道
        slope = Line(np.array([0.6, 1.4, 0]), np.array([5.4, -1.1, 0])).set_stroke(C_SUB, 3)
        balls = VGroup(*[Circle(radius=r).set_fill(C_CACHE, 0.25 + 0.15 * i).set_stroke(C_WHITE, 1.5)
                         .move_to(np.array([x, y + r, 0]))
                         for i, (x, y, r) in enumerate([(1.2, 1.09, 0.15), (2.4, 0.46, 0.28), (3.8, -0.27, 0.46)])])
        turn = VGroup(*[T(f"第 {k} 回合", 0.038, C_SUB).move_to(np.array([x, y - 0.25, 0]))
                        for k, (x, y) in zip([1, 5, 10], [(1.35, 0.85), (2.6, 0.2), (4.1, -0.55)])])
        m = meter([5.4, 1.35, 0], 0.7)
        self.add(pills, left, right, pivot, post, beam, lpan, rpan, ll, rl, nums, slope, balls, turn, m)


# ---------------------------------------------------------------- sc03
class Sk03(Sk):
    accent = C_AMBER

    def construct(self):
        self.add(chapter_badge("02・帳單上的尖峰，猜得到", C_AMBER))
        card = bento_card(13.0, 3.3, pos=np.array([0, 0.85, 0]))
        x0, x1, yb = -6.0, 6.0, -0.55
        axis = Line(np.array([x0, yb, 0]), np.array([x1, yb, 0])).set_stroke(C_SUB, 2)
        base = Polygon(np.array([x0, yb, 0]), np.array([x1, yb + 1.3, 0]), np.array([x1, yb, 0]))\
            .set_fill(C_CACHE, 0.35).set_stroke(C_CACHE, 2)
        spikes = VGroup()
        labels = ["讀大檔", "建新檔", "error log", "總結"]
        for x, hgt, lab, col in zip([-3.6, -0.8, 2.1, 5.2], [1.3, 1.0, 1.45, 0.9], labels,
                                    [C_CACHE, C_OUT, C_RED, C_OUT]):
            yb2 = yb + 1.3 * (x - x0) / (x1 - x0)
            sp = Polygon(np.array([x - 0.18, yb2, 0]), np.array([x, yb2 + hgt, 0]), np.array([x + 0.18, yb2, 0]))\
                .set_fill(col, 0.9).set_stroke(width=0)
            spikes.add(sp, pill_badge(lab, col, frac=0.038, pos=np.array([x, yb2 + hgt + 0.3, 0])))
        small = T("單一軌跡 astropy-7336｜形狀示意", 0.038, C_SUB).move_to(np.array([-2.3, 2.25, 0]))
        names = [("Setup", 9.98, C_SUB), ("Explore", 30.37, C_CACHE), ("Fix", 33.53, C_OUT),
                 ("Validate", 16.59, C_SUB), ("Closeout", 9.53, C_SUB)]
        rib = VGroup()
        x = -6.2
        for n, pct, col in names:
            w = 12.4 * pct / 100
            seg = Rectangle(width=w - 0.04, height=0.42).set_fill(col, 0.85 if col != C_SUB else 0.3)\
                .set_stroke(width=0).move_to(np.array([x + w / 2, -1.0, 0]))
            lab = T(f"{n} {pct}%", 0.038, C_WHITE)
            if w > 2.5:
                lab.move_to(seg)
            else:
                lab = T(f"{n}\n{pct}%", 0.038, C_SUB).next_to(seg, DOWN, buff=0.06)
            rib.add(seg, lab)
            x += w
        m = meter([-5.3, 1.75, 0], 0.6)
        self.add(card, axis, base, spikes, small, rib, m)


# ---------------------------------------------------------------- sc04
class Sk04(Sk):
    accent = C_RED

    def construct(self):
        self.add(chapter_badge("03・花越多，不代表做越好", C_RED))
        a = bento_card(4.1, 3.9, pos=np.array([-4.45, 0.55, 0]))
        b = bento_card(4.1, 3.9, pos=np.array([0, 0.55, 0]))
        c = bento_card(3.9, 3.9, pos=np.array([4.35, 0.55, 0]))
        # 扭蛋機
        dome = Circle(radius=0.75).set_fill(C_WHITE, 0.08).set_stroke(C_SUB, 2).move_to(np.array([-5.4, 1.45, 0]))
        base = RoundedRectangle(corner_radius=0.1, width=1.3, height=0.9).set_fill(C_RED, 0.6).set_stroke(width=0)\
            .move_to(np.array([-5.4, 0.25, 0]))
        strips = VGroup(*[strip(np.array([-4.55 + i * 0.42, 0.95 - 0.0, 0]), 0.3, hgt, col).align_to(np.array([0, 1.9, 0]), UP)
                          for i, (hgt, col) in enumerate([(0.3, C_GREEN), (0.45, C_SUB), (0.6, C_SUB), (2.4, C_RED)])])
        g_lab = VGroup(T("最貴 ÷ 最便宜", 0.038, C_SUB), B("平均 2 倍｜極端 30 倍", 0.038, C_RED))\
            .arrange(DOWN, buff=0.08).move_to(np.array([-4.45, -0.95, 0]))
        # 成功率柱（形狀示意）
        hs = [0.5, 1.9, 1.85, 1.45]
        bars = VGroup(*[Rectangle(width=0.6, height=h).set_fill(C_GREEN if i < 3 else C_RED, 0.8).set_stroke(width=0)
                        .move_to(np.array([-1.35 + i * 0.9, -0.85 + h / 2, 0])) for i, h in enumerate(hs)])
        bl = VGroup(*[T(s, 0.038, C_SUB).move_to(np.array([-1.35 + i * 0.9, -1.1, 0]))
                      for i, s in enumerate(["最省", "偏省", "偏貴", "最貴"])])
        sh = T("成功率（形狀示意）", 0.038, C_SUB).move_to(np.array([0, 2.15, 0]))
        stamp_ = pill_badge("故障訊號", C_AMBER, frac=0.04, pos=np.array([0.6, 1.55, 0])).rotate(-0.15)
        # 檔案樹＋腳印圈
        files = VGroup(*[T(s, 0.038, C_WHITE if s == "utils.py" else C_SUB) for s in
                         ["src/", "  models.py", "  utils.py", "  io.py", "tests/"]])\
            .arrange(DOWN, aligned_edge=LEFT, buff=0.16).move_to(np.array([3.4, 1.15, 0]))
        hot = files[2]
        rings = VGroup(*[Ellipse(width=hot.width + 0.3 + 0.28 * k, height=0.42 + 0.16 * k).set_stroke(C_LOOP, 3, 0.95 - 0.25 * k).move_to(hot)
                         for k in range(3)])
        m = meter([5.3, 1.3, 0], 0.55, mood="sweat")
        rep = T("重複 view／modify ↑", 0.038, C_LOOP).move_to(np.array([4.35, -0.95, 0]))
        plumb = Plumb(scale=0.36)
        plumb.place(np.array([2.2, 2.35, 0]))
        self.add(a, b, c, dome, base, strips, g_lab, bars, bl, sh, stamp_, files, rings, m, rep, plumb)


# ---------------------------------------------------------------- sc05（兩拍：a 貼紙＋便利貼，b 估價員＋路徑＋估價單）
class Sk05a(Sk):
    accent = C_EST

    def construct(self):
        self.add(chapter_badge("04・為什麼沒辦法先報價", C_EST))
        L = bento_card(6.5, 3.9, pos=np.array([-3.4, 0.55, 0]))
        R = bento_card(6.0, 3.9, pos=np.array([3.55, 0.55, 0]))
        stick = VGroup(*[pill_badge(s, col, frac=0.038) for s, col in
                         [("< 15 分", C_GREEN), ("15 分～1 小時", C_AMBER), ("> 1 小時", C_RED)]])\
            .arrange(DOWN, buff=0.45).move_to(np.array([-5.15, 0.75, 0]))
        lines = VGroup()
        rng = np.random.default_rng(3)
        for k, st in enumerate(stick):
            ln = Line(np.array([-3.75, st.get_y(), 0]), np.array([-0.5, st.get_y(), 0])).set_stroke(C_SUB, 1.5, 0.6)
            lines.add(ln)
            for xx in rng.uniform(-3.55, -1.1 - (2 - k) * 0.5, 7) + k * 0.3:
                lines.add(Dot(np.array([xx, st.get_y(), 0]), radius=0.06, color=C_WHITE))
        ex1 = Dot(np.array([-0.8, stick[0].get_y(), 0]), radius=0.11, color=C_RED)
        ex2 = Dot(np.array([-3.45, stick[2].get_y(), 0]), radius=0.11, color=C_GREEN)
        exl = VGroup(T("6.7%", 0.038, C_RED).next_to(ex1, UP, buff=0.08), T("11.1%", 0.038, C_GREEN).next_to(ex2, UP, buff=0.08))
        tau = B("等級相關 0.32（滿分 1）", 0.038, C_EST).move_to(np.array([-3.4, -0.95, 0]))
        axis_l = T("實際 token →", 0.038, C_SUB).move_to(np.array([-3.0, 2.15, 0]))
        note = RoundedRectangle(corner_radius=0.05, width=1.5, height=0.9).set_fill(C_AMBER, 0.9).set_stroke(width=0)\
            .move_to(np.array([1.6, 1.6, 0])).rotate(0.05)
        nt = T("改個名字", 0.038, "#1F2937").move_to(note)
        chain = VGroup()
        prev = note.get_right()
        for i in range(12):
            box = RoundedRectangle(corner_radius=0.05, width=0.55, height=0.32).set_fill(CARD_BG2, 1)\
                .set_stroke(C_SUB, 1.2).move_to(np.array([2.8 + (i % 4) * 0.95, 1.6 - (i // 4) * 0.75, 0]))
            chain.add(Line(prev, box.get_left()).set_stroke(C_EST, 1.5, 0.7), box)
            prev = box.get_right() if i % 4 != 3 else box.get_bottom()
        cl = T("藏在深呼叫鏈、散在十幾個檔案", 0.038, C_SUB).move_to(np.array([3.55, -0.95, 0]))
        self.add(L, R, stick, lines, ex1, ex2, exl, tau, axis_l, note, nt, chain, cl)


class Sk05b(Sk):
    accent = C_EST

    def construct(self):
        self.add(chapter_badge("04・為什麼沒辦法先報價", C_EST))
        A = bento_card(4.1, 3.9, pos=np.array([-4.45, 0.55, 0]))
        Bc = bento_card(4.1, 3.9, pos=np.array([0, 0.55, 0]))
        Cc = bento_card(3.9, 3.9, pos=np.array([4.35, 0.55, 0]))
        term = terminal_window(["$ estimate", "grep / find / cat ✓", "edit / commit ✗"], w=3.5, h=1.5,
                               pos=np.array([-4.45, 1.45, 0]), accent=C_EST)
        js = terminal_window(['{ "total": 1.2M,', '  "confidence": "high" }'], w=3.5, h=1.1,
                             pos=np.array([-4.45, -0.25, 0]), accent=C_SUB)
        r39 = B("最好也只有 0.39", 0.038, C_EST).move_to(np.array([-4.45, -1.1, 0]))
        ax = VGroup(Line(np.array([-1.6, -1.0, 0]), np.array([1.6, -1.0, 0])), Line(np.array([-1.6, -1.0, 0]), np.array([-1.6, 2.2, 0])))\
            .set_stroke(C_SUB, 2)
        diag = DashedLine(np.array([-1.6, -1.0, 0]), np.array([1.6, 2.2, 0])).set_stroke(C_WHITE, 2, 0.6)
        rng = np.random.default_rng(5)
        pts = VGroup(*[Dot(np.array([x, -1.0 + 0.25 * (x + 1.6) * rng.uniform(0.2, 0.9) + 0.05, 0]), radius=0.045, color=C_EST)
                       for x in rng.uniform(-1.4, 1.5, 40)])
        pl = VGroup(T("預測 ↑", 0.038, C_SUB).move_to(np.array([-1.05, 1.55, 0])),
                    T("實際 →", 0.038, C_SUB).move_to(np.array([1.2, -1.3, 0])),
                    T("幾乎全在線下（示意）", 0.038, C_EST).move_to(np.array([0, 2.15, 0])))
        heights = [("GPT-5.2", 0.05, C_GREEN), ("Sonnet 4.5", 0.32, C_SUB), ("Sonnet 4", 2.09, C_RED), ("Sonnet 3.7", 2.29, C_RED)]
        job = Rectangle(width=0.55, height=0.94).set_fill(C_SUB, 0.4).set_stroke(C_WHITE, 1.5).move_to(np.array([2.9, -0.53, 0]))
        jl = T("施工", 0.038, C_WHITE).next_to(job, DOWN, buff=0.08)
        bars = VGroup()
        for i, (n, r, col) in enumerate(heights):
            h = max(0.04, 1.3 * r) * 0.72
            rect = Rectangle(width=0.4, height=h).set_fill(col, 0.85).set_stroke(width=0)\
                .move_to(np.array([3.55 + i * 0.7, -1.0 + h / 2, 0]))
            bars.add(rect, T(f"{int(r * 100)}%", 0.038, col).next_to(rect, UP, buff=0.05))
        gold = pill_badge("估價比施工還貴", C_AMBER, frac=0.038, pos=np.array([4.45, 2.15, 0]))
        self.add(A, Bc, Cc, term, js, r39, ax, diag, pts, pl, job, jl, bars, gold)


# ---------------------------------------------------------------- sc06
class Sk06(Sk):
    accent = C_CTRL

    def construct(self):
        self.add(chapter_badge("05・算不準，就邊跑邊管", C_CTRL))
        corner = pill_badge("我們的設計｜非論文實測", C_SUB, frac=0.038, pos=np.array([4.6, 3.3, 0]))
        cards = VGroup(*[bento_card(4.1, 4.1, pos=np.array([x, 0.45, 0])) for x in (-4.45, 0, 4.45)])
        heads = VGroup(*[B(s, 0.038, C_CTRL).move_to(np.array([x, 2.15, 0])) for s, x in
                         [("① Context 垃圾回收", -4.45), ("② 動作感知熔斷器", 0), ("③ 風險分級＋油表", 4.45)]])
        big = Circle(radius=0.85).set_fill(C_CACHE, 0.35).set_stroke(C_WHITE, 1.5).move_to(np.array([-5.4, 0.6, 0]))
        small = Circle(radius=0.27).set_fill(C_CACHE, 0.8).set_stroke(C_WHITE, 1.5).move_to(np.array([-3.6, 0.6, 0]))
        arr = Arrow(np.array([-4.5, 0.6, 0]), np.array([-3.95, 0.6, 0]), buff=0, color=C_CTRL)
        kl = VGroup(T("150k", 0.038, C_WHITE).move_to(big), T("15k", 0.038, C_WHITE).next_to(small, DOWN, buff=0.1))
        fridge = VGroup(RoundedRectangle(corner_radius=0.08, width=1.5, height=0.6).set_fill(CARD_BG2, 1).set_stroke(C_CACHE, 1.5),
                        T("可讀回", 0.038, C_CACHE)).move_to(np.array([-4.45, -0.85, 0]))
        fridge[1].move_to(fridge[0])
        box = RoundedRectangle(corner_radius=0.1, width=3.3, height=2.0).set_fill("#1B2436", 1).set_stroke(C_SUB, 2)\
            .move_to(np.array([0, 0.45, 0]))
        fuses = VGroup()
        for i, s in enumerate(["同檔 >80%", "traceback >90%", "預算上限"]):
            y = 1.05 - i * 0.6
            sw = RoundedRectangle(corner_radius=0.05, width=0.35, height=0.4)\
                .set_fill(C_RED if i == 1 else C_GREEN, 0.9).set_stroke(width=0).move_to(np.array([-1.3, y, 0]))
            fuses.add(sw, T(s, 0.038, C_WHITE).next_to(sw, RIGHT, buff=0.2))
        page = VGroup(Rectangle(width=1.0, height=0.55).set_fill("#E9EEF6", 0.95).set_stroke(width=0),
                      T("一頁總結 → 人", 0.038, "#1F2937")).move_to(np.array([0, -1.0, 0]))
        page[1].move_to(page[0]).scale(0.9)
        page[0].stretch_to_fit_width(page[1].width + 0.25)
        lights = VGroup(*[Circle(radius=0.2).set_fill(col, 0.9).set_stroke(width=0).move_to(np.array([3.0, 1.2 - i * 0.5, 0]))
                          for i, col in enumerate([C_RED, C_AMBER, C_GREEN])])
        gauge = Arc(radius=0.75, start_angle=PI, angle=-PI).set_stroke(C_SUB, 6).move_to(np.array([4.9, 0.75, 0]))
        needle = Line(gauge.get_center() + DOWN * 0.3, gauge.get_center() + DOWN * 0.3 + np.array([0.45, 0.4, 0])).set_stroke(C_CTRL, 4)
        beam_big = Polygon(np.array([3.0, -0.15, 0]), np.array([6.2, 0.05, 0]), np.array([6.2, -0.45, 0]))\
            .set_fill(C_AMBER, 0.25).set_stroke(width=0)
        bl = VGroup(T(">50% 全 repo grep", 0.038, C_AMBER).move_to(np.array([4.55, -0.75, 0])),
                    T("<20% 只看局部", 0.038, C_SUB).move_to(np.array([4.6, -1.35, 0])))
        self.add(corner, cards, heads, big, small, arr, kl, fridge, box, fuses, page, lights, gauge, needle, beam_big, bl)


# ---------------------------------------------------------------- sc07
class Sk07(Sk):
    accent = C_GREEN

    def construct(self):
        self.add(chapter_badge("3 句帶走", C_GREEN))
        txt = ["帳單大頭是重讀歷史，\n不是寫 code", "異常高消耗\n是鬼打牆訊號", "人和模型都估不準，\n邊跑邊設上限"]
        cols = [C_CACHE, C_LOOP, C_EST]
        for i, (s, col) in enumerate(zip(txt, cols)):
            x = -4.45 + i * 4.45
            card = bento_card(4.1, 3.6, stroke=col, pos=np.array([x, 0.6, 0]))
            nb = num_badge(f"0{i + 1}", col, pos=np.array([x - 1.5, 2.0, 0]))
            t = T(s, 0.038, C_WHITE).move_to(np.array([x, -0.2, 0]))
            icon = Circle(radius=0.45).set_stroke(col, 3).move_to(np.array([x, 1.15, 0]))
            self.add(card, nb, t, icon)
        plumb = Plumb(scale=0.36)
        plumb.place(np.array([6.3, -0.9, 0]))
        self.add(plumb)
