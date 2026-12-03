"""v007 VideoJev：Dark Terminal Editorial × Bento 視覺系統（沿用 v006 v2 標竿元件，加上本片道具）。

v006 元件（照抄，保持全頻道一致）：dark_canvas、chapter_badge、hero_header、bento_card、pill_badge、
terminal_window、num_badge、prog_bar。
本片新增道具：
- film_strip：影片膠卷（貫穿主角），可切成時間格、指定亮格
- reason_term：塞滿灰色推理條的終端機（Thinking 模式）
- stopwatch：碼表
- opt_chip：選項膠囊 A/B/C
- seq_token：序列軌道上的記號方塊（option_end、decide）
- needle：指針；compass_head：打分頭小羅盤（有眼睛＋金色 decide 指針）
- pie3：softmax 圓餅；gauge：sigmoid 直立量表（可畫門檻線）
- seesaw：天平；track_bar：賽道長條
"""
from kit import *  # noqa: F401,F403
from kit import _eyes  # noqa: F401

# ---------------- Dark Terminal Editorial 配色（同 v006） ----------------
DARK_BG = "#090D16"
CARD_BG = "#111827"
CARD_BG2 = "#0D1321"
CARD_STROKE = "#253147"
GRID_LINE = "#162033"

C_RED = "#FF6B7B"      # 逐字生成／Thinking／扣分
C_RED_BG = "#2A121B"
C_GREEN = "#34D399"    # VideoJev／打分
C_GREEN_BG = "#0C2923"
C_BLUE = "#38BDF8"     # sigmoid／時間格
C_BLUE_BG = "#0E2235"
C_PURPLE = "#C9A7FF"   # softmax／選擇題
C_PURPLE_BG = "#1E1733"
C_AMBER = "#FBBF24"    # 本片唯一強調（每章最多一個）
C_AMBER_BG = "#2B210E"
C_WHITE = "#F8FAFC"
C_SUB = "#94A3B8"
C_DIM = "#475569"

MONO = "Menlo"
C0 = ORIGIN
CAM = (UP * 0.95, 14.0)   # kit.view() 會把 p 放在主畫面中心；0.95 讓可用區落在 y ∈ [-2.2, 3.85]


def dark_canvas(accent=C_GREEN, accent_pos=UR * 3.5):
    bg = Rectangle(width=18, height=11).set_fill(DARK_BG, 1).set_stroke(width=0)
    grid = VGroup()
    for x in np.linspace(-7.5, 7.5, 16):
        grid.add(Line(np.array([x, -4.5, 0]), np.array([x, 4.5, 0])).set_stroke(GRID_LINE, 1.0, opacity=0.45))
    for y in np.linspace(-4.2, 4.2, 10):
        grid.add(Line(np.array([-7.8, y, 0]), np.array([7.8, y, 0])).set_stroke(GRID_LINE, 1.0, opacity=0.45))
    glow = Circle(radius=4.8).set_fill(accent, 0.08).set_stroke(width=0).move_to(accent_pos)
    glow2 = Circle(radius=2.6).set_fill(accent, 0.06).set_stroke(width=0).move_to(accent_pos)
    g = VGroup(bg, grid, glow, glow2)
    g.nocheck = True
    g.set_z_index(-10)
    return g


def chapter_badge(text, color=C_GREEN, pos=np.array([-4.7, 3.35, 0])):
    t = B(text, 0.038, color)
    box = RoundedRectangle(corner_radius=0.18, width=t.width + 0.48, height=0.46)\
        .set_fill(color, 0.14).set_stroke(color, 2.0)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos)
    g.overlap_ok = True
    return g


def hero_header(text, color=C_WHITE, pos=np.array([0, 2.7, 0]), frac=0.050):
    return B(text, frac, color).move_to(pos)


def bento_card(w, h, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.95, pos=ORIGIN, stroke_w=2.4):
    box = RoundedRectangle(corner_radius=0.22, width=w, height=h)\
        .set_fill(fill, fill_op).set_stroke(stroke, stroke_w).move_to(pos)
    box.overlap_ok = True
    return box


def pill_badge(text, color, fill_op=0.22, frac=0.038, txt_col=None, pos=ORIGIN):
    t = B(text, max(0.038, frac), txt_col or color)
    box = RoundedRectangle(corner_radius=0.14, width=t.width + 0.42, height=t.height + 0.22)\
        .set_fill(color, fill_op).set_stroke(color, 2.0)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos)
    g.overlap_ok = True
    return g


def terminal_window(lines, w=5.1, h=2.0, pos=ORIGIN, accent=C_GREEN):
    box = RoundedRectangle(corner_radius=0.16, width=w, height=h)\
        .set_fill(CARD_BG2, 1).set_stroke(accent, 2.0).move_to(pos)
    dots = VGroup(Dot(radius=0.065, color="#FF5F56"), Dot(radius=0.065, color="#FFBD2E"),
                  Dot(radius=0.065, color="#27C93F")).arrange(RIGHT, buff=0.12)\
        .move_to(box.get_corner(UL) + np.array([0.48, -0.24, 0]))
    g = VGroup(box, dots)
    if lines:
        code = VGroup(*[Text(ln, font=MONO, font_size=22, color=accent if i == 0 else C_WHITE)
                        for i, ln in enumerate(lines)]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        code.move_to(box.get_center() + DOWN * 0.14)
        if code.width > w - 0.55:
            code.scale((w - 0.55) / code.width)
        g.add(code)
    g.overlap_ok = True
    return g


def num_badge(num_str, color=C_AMBER, pos=ORIGIN):
    box = RoundedRectangle(corner_radius=0.10, width=0.62, height=0.46)\
        .set_fill(color, 0.22).set_stroke(color, 2.0).move_to(pos)
    t = B(num_str, 0.038, color).move_to(box)
    g = VGroup(box, t)
    g.overlap_ok = True
    return g


def prog_bar(w, h, ratio, fill_col, bg_col="#1E293B", pos=ORIGIN):
    bg = RoundedRectangle(corner_radius=h / 2, width=w, height=h).set_fill(bg_col, 1).set_stroke(width=0).move_to(pos)
    fw = max(h, w * ratio)
    fg = RoundedRectangle(corner_radius=h / 2, width=fw, height=h).set_fill(fill_col, 0.95).set_stroke(width=0)\
        .move_to(np.array([bg.get_left()[0] + fw / 2, bg.get_y(), 0]))
    g = VGroup(bg, fg)
    g.overlap_ok = True
    return g


# ---------------- 本片道具 ----------------
def film_strip(n=10, cw=0.55, ch=0.42, pos=ORIGIN, lit=(), lit_col=C_BLUE, base_col="#1E293B",
               frame_col=C_SUB, holes=True, lit_op=0.85):
    """影片膠卷：n 格，每格是一個時間格；lit 指定要亮的格（index）。"""
    p = np.array(pos, dtype=float)
    W = n * cw
    cells = VGroup()
    for i in range(n):
        c = Rectangle(width=cw * 0.9, height=ch).set_stroke(frame_col, 1.4, 0.7)
        c.set_fill(lit_col if i in lit else base_col, lit_op if i in lit else 0.9)
        c.move_to(p + np.array([-W / 2 + cw * (i + 0.5), 0, 0]))
        cells.add(c)
    rail = VGroup()
    if holes:
        for sgn in (1, -1):
            band = Rectangle(width=W + 0.12, height=0.14).set_fill("#0B1220", 1).set_stroke(frame_col, 1, 0.5)\
                .move_to(p + np.array([0, sgn * (ch / 2 + 0.1), 0]))
            hs = VGroup(*[Square(0.06).set_fill(frame_col, 0.55).set_stroke(width=0)
                          .move_to(p + np.array([-W / 2 + cw * (i + 0.5), sgn * (ch / 2 + 0.1), 0])) for i in range(n)])
            rail.add(band, hs)
    g = VGroup(rail, cells)
    g.cells = cells
    g.overlap_ok = True
    return g


def cell_x(strip, i):
    return strip.cells[i].get_center()[0]


def reason_term(n_lines=6, w=5.2, h=1.9, pos=ORIGIN, accent=C_RED, fill_frac=1.0, dim=False, seed=2):
    """Thinking 模式的終端機：一行一行灰色推理條（不放假文字）。"""
    rng = np.random.default_rng(seed)
    t = terminal_window([], w, h, pos, accent)
    box = t[0]
    x0 = box.get_left()[0] + 0.35
    y0 = box.get_top()[1] - 0.55
    rows = max(1, int(n_lines * fill_frac))
    gap = (h - 0.75) / max(1, n_lines - 1) if n_lines > 1 else 0
    bars = VGroup()
    for i in range(rows):
        lw = rng.uniform(0.45, 0.92) * (w - 0.7)
        bars.add(RoundedRectangle(corner_radius=0.05, width=lw, height=0.12)
                 .set_fill(C_DIM if dim else C_SUB, 0.75).set_stroke(width=0)
                 .move_to(np.array([x0 + lw / 2, y0 - i * gap, 0])))
    t.add(bars)
    t.bars = bars
    return t


def stopwatch(pos, r=0.36, color=C_RED, frac_angle=0.7):
    p = np.array(pos, dtype=float)
    face = Circle(r).set_fill(CARD_BG2, 1).set_stroke(color, 3).move_to(p)
    knob = RoundedRectangle(corner_radius=0.03, width=0.16, height=0.1).set_fill(color, 1).set_stroke(width=0)\
        .move_to(p + UP * (r + 0.07))
    a = PI / 2 - TAU * frac_angle
    hand = Line(p, p + r * 0.78 * np.array([np.cos(a), np.sin(a), 0])).set_stroke(color, 3)
    sweep = AnnularSector(inner_radius=0, outer_radius=r * 0.85, angle=-TAU * frac_angle, start_angle=PI / 2,
                          arc_center=p).set_fill(color, 0.22).set_stroke(width=0)
    g = VGroup(face, sweep, knob, hand)
    g.overlap_ok = True
    return g


def opt_chip(letter, color=C_PURPLE, pos=ORIGIN, fill_op=0.18, w=0.62, h=0.5):
    t = B(letter, 0.040, color)
    box = RoundedRectangle(corner_radius=0.12, width=w, height=h).set_fill(color, fill_op).set_stroke(color, 2)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos)
    g.overlap_ok = True
    return g


def seq_token(text, color, pos=ORIGIN, w=None, fill_op=0.25, mono=True, size=18):
    t = Text(text, font=MONO, font_size=size, color=color) if mono else B(text, 0.038, color)
    box = RoundedRectangle(corner_radius=0.08, width=w or (t.width + 0.28), height=0.46)\
        .set_fill(color, fill_op).set_stroke(color, 2)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos)
    g.overlap_ok = True
    return g


def gray_bar_card(w, pos, color=C_SUB, n=1):
    """以灰條代替文字的小卡（題目、事件描述）。"""
    p = np.array(pos, dtype=float)
    box = RoundedRectangle(corner_radius=0.1, width=w, height=0.5).set_fill(CARD_BG, 1).set_stroke(color, 1.8).move_to(p)
    bars = VGroup(*[RoundedRectangle(corner_radius=0.04, width=(w - 0.4) * (0.9 - 0.25 * i), height=0.09)
                    .set_fill(color, 0.6).set_stroke(width=0) for i in range(n)]).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
    bars.move_to(p)
    g = VGroup(box, bars)
    g.overlap_ok = True
    return g


def needle(origin, angle, length=1.0, color=C_GREEN, width=6):
    o = np.array(origin, dtype=float)
    tip = o + length * np.array([np.cos(angle), np.sin(angle), 0])
    a = Arrow(o, tip, buff=0, stroke_width=width, max_tip_length_to_length_ratio=0.18, color=color)
    a.dots_ok = True
    return a


def compass_head(pos, r=1.0, mood="neutral", decide_angle=PI / 2):
    """打分頭小羅盤：深色圓盤、刻度、兩顆發光眼睛、金色 decide 指針。"""
    p = np.array(pos, dtype=float)
    disc = Circle(r).set_fill(CARD_BG2, 1).set_stroke(C_GREEN, 3).move_to(p)
    ticks = VGroup(*[Line(p + r * 0.86 * np.array([np.cos(a), np.sin(a), 0]),
                          p + r * 0.97 * np.array([np.cos(a), np.sin(a), 0])).set_stroke(C_SUB, 1.5, 0.7)
                     for a in np.linspace(0, TAU, 24, endpoint=False)])
    eyes = _eyes(mood, [p + np.array([-0.24 * r, -0.42 * r, 0]), p + np.array([0.24 * r, -0.42 * r, 0])], k=0.75 * r)
    dn = needle(p, decide_angle, 0.8 * r, C_AMBER, 7)
    hub = Dot(p, radius=0.06 * r, color=C_WHITE)
    g = VGroup(disc, ticks, eyes, dn, hub)
    g.decide = dn
    g.overlap_ok = True
    return g


def pie3(fracs, colors, pos=ORIGIN, r=1.0, labels=None, frac_txt=0.040):
    p = np.array(pos, dtype=float)
    g = VGroup()
    a0 = PI / 2
    lbls = VGroup()
    for i, (f, c) in enumerate(zip(fracs, colors)):
        ang = -TAU * f
        sec = AnnularSector(inner_radius=0, outer_radius=r, angle=ang, start_angle=a0, arc_center=p)\
            .set_fill(c, 0.85 - 0.18 * i).set_stroke(DARK_BG, 3)
        g.add(sec)
        if labels:
            mid = a0 + ang / 2
            rr = r * (0.58 if f > 0.15 else 1.32)
            t = B(labels[i], frac_txt, C_WHITE if f > 0.15 else c).move_to(p + rr * np.array([np.cos(mid), np.sin(mid), 0]))
            lbls.add(t)
        a0 += ang
    rim = Circle(r).set_stroke(C_WHITE, 2, 0.6).set_fill(opacity=0).move_to(p)
    out = VGroup(g, rim, lbls)
    out.overlap_ok = True
    return out


def gauge(prob, color=C_BLUE, pos=ORIGIN, h=1.8, w=0.5, label=None, thresh=None, thr_col=C_AMBER, frac_txt=0.038):
    """sigmoid 直立量表：水位＝機率；thresh 畫門檻線。"""
    p = np.array(pos, dtype=float)
    tube = RoundedRectangle(corner_radius=0.08, width=w, height=h).set_fill("#1E293B", 1).set_stroke(C_SUB, 1.5).move_to(p)
    fh = max(0.04, h * prob)
    water = Rectangle(width=w - 0.08, height=fh).set_fill(color, 0.85).set_stroke(width=0)\
        .move_to(np.array([p[0], tube.get_bottom()[1] + 0.04 + fh / 2 - 0.04, 0]))
    g = VGroup(tube, water)
    if thresh is not None:
        y = tube.get_bottom()[1] + h * thresh
        g.add(DashedLine(np.array([p[0] - w / 2 - 0.12, y, 0]), np.array([p[0] + w / 2 + 0.12, y, 0]),
                         dash_length=0.06).set_stroke(thr_col, 2.5))
    if label:
        g.add(B(label, frac_txt, color).next_to(tube, UP, buff=0.12))
    g.overlap_ok = True
    return g


def seesaw(pos, w=3.4, lbl_l="", lbl_r="", col_l=C_BLUE, col_r=C_PURPLE, tilt=0.0):
    p = np.array(pos, dtype=float)
    tri = Triangle().scale(0.28).set_fill(C_SUB, 1).set_stroke(width=0).move_to(p + DOWN * 0.3)
    beam = Line(p + LEFT * w / 2, p + RIGHT * w / 2).set_stroke(C_WHITE, 5).rotate(tilt, about_point=p)
    pl = RoundedRectangle(corner_radius=0.08, width=1.15, height=0.48).set_fill(col_l, 0.25).set_stroke(col_l, 2)\
        .move_to(beam.get_start() + UP * 0.32)
    pr = RoundedRectangle(corner_radius=0.08, width=1.15, height=0.48).set_fill(col_r, 0.25).set_stroke(col_r, 2)\
        .move_to(beam.get_end() + UP * 0.32)
    g = VGroup(tri, beam, pl, pr)
    if lbl_l:
        g.add(B(lbl_l, 0.038, col_l).move_to(pl))
    if lbl_r:
        g.add(B(lbl_r, 0.038, col_r).move_to(pr))
    g.overlap_ok = True
    return g


def track_bar(label, ratio, color, pos, w=8.0, h=0.36, val=None, label_w=2.2):
    p = np.array(pos, dtype=float)
    lane = RoundedRectangle(corner_radius=h / 2, width=w, height=h).set_fill("#1E293B", 1).set_stroke(width=0).move_to(p)
    t = B(label, 0.038, color).next_to(lane, LEFT, buff=0.3)  # 靠右貼齊長條：v007 成片回看，標籤壓到長條起點
    fw = max(h, w * ratio)
    bar = RoundedRectangle(corner_radius=h / 2, width=fw, height=h).set_fill(color, 0.9).set_stroke(width=0)\
        .move_to(np.array([lane.get_left()[0] + fw / 2, p[1], 0]))
    g = VGroup(t, lane, bar)
    if val:
        vt = B(val, 0.038, color)
        if ratio > 0.8:
            vt.set_color(DARK_BG).move_to(np.array([bar.get_right()[0] - vt.width / 2 - 0.2, p[1], 0]))
        else:
            vt.next_to(bar, RIGHT, buff=0.18)
        g.add(vt)
    g.bar = bar
    g.overlap_ok = True
    return g


def big_stamp(text, color=C_AMBER, pos=ORIGIN, angle=-10, frac=0.044):
    t = B(text, frac, color)
    box = RoundedRectangle(corner_radius=0.08, width=t.width + 0.4, height=t.height + 0.26)\
        .set_fill(DARK_BG, 0.7).set_stroke(color, 3)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos).rotate(angle * DEGREES)
    g.overlap_ok = True
    return g
