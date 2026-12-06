"""v008 Context 管理：Dark Terminal Editorial × Bento 視覺系統（沿用 v006 v2／v007 元件，加上本片道具）。

v006／v007 元件（照抄，保持全頻道一致）：dark_canvas、chapter_badge、hero_header、bento_card、pill_badge、
terminal_window、num_badge、prog_bar、big_stamp。
本片道具：token_gauge、ctx_tray、press、grid100、claw（機制角色小揀）、bin_box（五個收納格）、q_lamp、sudoku、
vending、file_icon、chip、counter_box、bench_tiles、domino_row、ruler_bar、col_bar、lane、crate、envelope、
backpack、clipboard、shredder、shelf、num_line、doc_card、skill_book、agent_bot、handoff_window、note_card。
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
    if g.get_left()[0] < -6.15:
        g.shift(RIGHT * (-6.15 - g.get_left()[0]))
    g.is_badge = True
    return g


def hero_header(text, color=C_WHITE, pos=np.array([0, 2.7, 0]), frac=0.050):
    return B(text, frac, color).move_to(pos)


def bento_card(w, h, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.95, pos=ORIGIN, stroke_w=2.4):
    box = RoundedRectangle(corner_radius=0.22, width=w, height=h)\
        .set_fill(fill, fill_op).set_stroke(stroke, stroke_w).move_to(pos)
    return box


def pill_badge(text, color, fill_op=0.22, frac=0.038, txt_col=None, pos=ORIGIN):
    t = B(text, max(0.038, frac), txt_col or color)
    box = RoundedRectangle(corner_radius=0.14, width=t.width + 0.42, height=t.height + 0.22)\
        .set_fill(color, fill_op).set_stroke(color, 2.0)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos)
    return g


def terminal_window(lines, w=5.1, h=2.0, pos=ORIGIN, accent=C_GREEN):
    box = RoundedRectangle(corner_radius=0.16, width=w, height=h)\
        .set_fill(CARD_BG2, 1).set_stroke(accent, 2.0).move_to(pos)
    dots = VGroup(Dot(radius=0.065, color="#FF5F56"), Dot(radius=0.065, color="#FFBD2E"),
                  Dot(radius=0.065, color="#27C93F")).arrange(RIGHT, buff=0.12)\
        .move_to(box.get_corner(UL) + np.array([0.56, -0.26, 0]))   # 圓點離框 ≥ 0.18
    g = VGroup(box, dots)
    if lines:
        code = VGroup(*[Text(ln, font=MONO, font_size=22, color=accent if i == 0 else C_WHITE)
                        for i, ln in enumerate(lines)]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        code.move_to(box.get_center() + DOWN * 0.14)
        if code.width > w - 0.55:
            code.scale((w - 0.55) / code.width)
        g.add(code)
    return g


def num_badge(num_str, color=C_AMBER, pos=ORIGIN):
    box = RoundedRectangle(corner_radius=0.10, width=0.62, height=0.46)\
        .set_fill(color, 0.22).set_stroke(color, 2.0).move_to(pos)
    t = B(num_str, 0.038, color).move_to(box)
    g = VGroup(box, t)
    return g


def prog_bar(w, h, ratio, fill_col, bg_col="#1E293B", pos=ORIGIN):
    bg = RoundedRectangle(corner_radius=h / 2, width=w, height=h).set_fill(bg_col, 1).set_stroke(width=0).move_to(pos)
    fw = max(h, w * ratio)
    fg = RoundedRectangle(corner_radius=h / 2, width=fw, height=h).set_fill(fill_col, 0.95).set_stroke(width=0)\
        .move_to(np.array([bg.get_left()[0] + fw / 2, bg.get_y(), 0]))
    g = VGroup(bg, fg)
    return g


def big_stamp(text, color=C_AMBER, pos=ORIGIN, angle=-10, frac=0.044):
    t = B(text, frac, color)
    box = RoundedRectangle(corner_radius=0.08, width=t.width + 0.4, height=t.height + 0.26)\
        .set_fill(DARK_BG, 0.7).set_stroke(color, 3)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos).rotate(angle * DEGREES)
    return g


# ---------------- v008 概念色（五個去處） ----------------
C_ORANGE = "#FF9F5A"
KEEP, OFFL, COMP, EDIT, DEL = C_GREEN, C_BLUE, C_PURPLE, C_ORANGE, C_RED
BIN_COL = {"留": KEEP, "存檔": OFFL, "壓摘要": COMP, "原地改": EDIT, "刪": DEL}
BIN_ORDER = ["留", "存檔", "壓摘要", "原地改", "刪"]


def P(x, y, z=0.0):
    return np.array([x, y, 0.0])


def box(w, h, col, fill=None, op=0.95, pos=ORIGIN, r=0.14, sw=2.2):
    return RoundedRectangle(corner_radius=min(r, w / 2, h / 2), width=w, height=h)\
        .set_fill(fill or CARD_BG, op).set_stroke(col, sw).move_to(pos)


# ---- 量表與 context 托盤 ----
def token_gauge(frac, pos, w=3.4, h=0.26, mark75=False, label="context 用量"):
    col = C_GREEN if frac < 0.6 else (C_ORANGE if frac < 0.9 else C_RED)
    g = VGroup(prog_bar(w, h, min(frac, 1.0), col, pos=pos))
    t = T(f"{label} {int(round(frac * 100))}%", 0.038, col if frac >= 0.9 else C_SUB)
    t.next_to(g[0], UP, buff=0.2).align_to(g[0], LEFT)
    g.add(t)
    if mark75:
        x = g[0][0].get_left()[0] + w * 0.75
        tick = Line(P(x, pos[1] - h * 0.8), P(x, pos[1] + h * 0.8)).set_stroke(C_AMBER, 4)
        g.add(tick)
    return g


def blocks_row(cols, x0, y, bw=0.36, bh=0.42, gap=0.08, op=0.9):
    g = VGroup()
    for i, c in enumerate(cols):
        g.add(RoundedRectangle(corner_radius=0.05, width=bw, height=bh).set_fill(c, op).set_stroke(c, 1.2)
              .move_to(P(x0 + i * (bw + gap) + bw / 2, y, 0)))
    return g


MIX = [C_BLUE, C_GREEN, C_PURPLE, C_ORANGE, C_SUB, C_BLUE, C_GREEN, C_SUB, C_PURPLE, C_BLUE, C_GREEN, C_ORANGE,
       C_SUB, C_BLUE, C_PURPLE, C_GREEN, C_SUB, C_BLUE, C_GREEN, C_PURPLE, C_ORANGE, C_BLUE]


def ctx_tray(n, pos, w=10.6, h=0.78, cap=False, label="context", squashed=False):
    tray = box(w, h, C_SUB, CARD_BG2, 1.0, pos, 0.16, 2.0)
    lab = T(label, 0.038, C_SUB).next_to(tray, UP, buff=0.10).align_to(tray, LEFT)
    g = VGroup(tray, lab)
    x0 = tray.get_left()[0] + 0.18
    if squashed:
        g.add(RoundedRectangle(corner_radius=0.04, width=2.2, height=0.14).set_fill(C_SUB, 0.9).set_stroke(width=0)
              .move_to(P(pos[0], pos[1], 0)))
    elif n:
        g.add(blocks_row(MIX[:n], x0, pos[1]))
    if cap:
        x = tray.get_right()[0] - 0.12
        g.add(Line(P(x, pos[1] - h / 2 - 0.12), P(x, pos[1] + h / 2 + 0.12)).set_stroke(C_RED, 5))
    return g


def press(pos, w=3.0, down=0.0, col=C_SUB, rod=0.7):
    """液壓機：上方橫樑＋活塞桿＋壓板。pos＝壓板中心（壓下後的位置）；down 不用，位置由 pos 決定。"""
    plate = RoundedRectangle(corner_radius=0.05, width=w, height=0.22).set_fill("#334155", 1).set_stroke(col, 2).move_to(pos)
    rd = Rectangle(width=0.22, height=rod).set_fill("#475569", 1).set_stroke(col, 1.5).next_to(plate, UP, buff=0)
    head = RoundedRectangle(corner_radius=0.06, width=0.9, height=0.34).set_fill("#1E293B", 1).set_stroke(col, 2).next_to(rd, UP, buff=0)
    return VGroup(head, rd, plate)


def grid100(pos, cell=0.21, gap=0.05, state="plain", bad=(29, 30, 56)):
    """10×10 方格板。state：plain 灰、marked（3 紅 97 綠）、crushed（97 糊灰 3 紅）、plucked（3 格拿掉）。"""
    g = VGroup()
    step = cell + gap
    for i in range(100):
        r, c = divmod(i, 10)
        p = np.array(pos) + P((c - 4.5) * step, (4.5 - r) * step)
        if state == "plucked" and i in bad:
            sq = Square(cell).set_fill(DARK_BG, 0).set_stroke(C_RED, 1.4, 0.6).move_to(p)
        elif i in bad and state != "plain":
            sq = Square(cell).set_fill(C_RED, 0.95).set_stroke(width=0).move_to(p)
        elif state in ("marked", "plucked"):
            sq = Square(cell).set_fill(C_GREEN, 0.75).set_stroke(width=0).move_to(p)
        elif state == "crushed":
            sq = Square(cell).set_fill("#64748B", 0.55).set_stroke(width=0).move_to(p).stretch(0.55, 1).shift(DOWN * cell * 0.2)
        else:
            sq = Square(cell).set_fill("#334155", 0.9).set_stroke(width=0).move_to(p)
        g.add(sq)
    return g


# ---- 機制角色：分揀手臂「小揀」 ----
_LED = "#7DF9FF"


def claw(pos, s=1.0, mood="neutral", open_=True, sweat=False, rod=0.9):
    """pos＝頭部中心。上方吊桿、圓角頭部（兩顆 LED 眼睛）、下方兩支夾爪。"""
    p = np.array(pos, dtype=float)
    head = RoundedRectangle(corner_radius=0.22 * s, width=1.15 * s, height=0.72 * s).set_fill("#1F2A3D", 1).set_stroke(C_SUB, 2.2).move_to(p)
    bar = Rectangle(width=0.12 * s, height=rod * s).set_fill("#475569", 1).set_stroke(width=0).next_to(head, UP, buff=0)
    eyes = VGroup()
    for dx in (-0.25, 0.25):
        c = p + P(dx * s, 0.04 * s)
        if mood == "happy":
            e = ArcBetweenPoints(c + P(-0.09 * s, -0.02 * s), c + P(0.09 * s, -0.02 * s), angle=-PI * 0.75).set_stroke(_LED, 6 * s)
        elif mood == "worry":
            e = ArcBetweenPoints(c + P(-0.09 * s, -0.05 * s), c + P(0.09 * s, -0.05 * s), angle=PI * 0.6).set_stroke(_LED, 6 * s)
        elif mood == "think":
            e = Dot(c + P(0.04 * s, 0.04 * s), radius=0.07 * s, color=_LED)
        else:
            e = Dot(c, radius=0.08 * s, color=_LED)
        eyes.add(VGroup(Circle(0.15 * s).set_fill(_LED, 0.18).set_stroke(width=0).move_to(c), e))
    a = 0.42 if open_ else 0.12
    base = p + P(0, -0.36 * s)
    fl = VGroup(Line(base, base + P(-a * s, -0.38 * s)), Line(base + P(-a * s, -0.38 * s), base + P(-a * s * 0.45, -0.62 * s)))
    fr = VGroup(Line(base, base + P(a * s, -0.38 * s)), Line(base + P(a * s, -0.38 * s), base + P(a * s * 0.45, -0.62 * s)))
    for f in (fl, fr):
        f.set_stroke(C_SUB, 5 * s)
    g = VGroup(bar, head, eyes, fl, fr)
    if sweat:
        drop = VGroup(Circle(0.07 * s).set_fill(C_BLUE, 0.9).set_stroke(width=0),
                      Triangle().scale(0.06 * s).set_fill(C_BLUE, 0.9).set_stroke(width=0)).arrange(UP, buff=-0.03)
        g.add(drop.move_to(p + P(0.72 * s, 0.22 * s)))
    g.grip = p + P(0, -0.88 * s)
    return g


# ---- 五個收納格 ----
def _icon(kind, c, col, s=1.0):
    if kind == "留":   # 圖釘
        return VGroup(Circle(0.13 * s).set_fill(col, 1).set_stroke(width=0).move_to(c + P(0, 0.12 * s)),
                      Line(c + P(0, 0.0), c + P(0, -0.22 * s)).set_stroke(col, 4 * s))
    if kind == "存檔":   # 抽屜
        d = Rectangle(width=0.62 * s, height=0.4 * s).set_fill(col, 0.25).set_stroke(col, 2.2).move_to(c)
        return VGroup(d, Line(c + P(-0.12 * s, 0), c + P(0.12 * s, 0)).set_stroke(col, 4 * s))
    if kind == "壓摘要":   # 薄片＋向下箭頭
        return VGroup(Arrow(c + P(0, 0.3 * s), c + P(0, 0.0), buff=0, stroke_width=4 * s, max_tip_length_to_length_ratio=0.45).set_color(col),
                      Rectangle(width=0.62 * s, height=0.09 * s).set_fill(col, 0.95).set_stroke(width=0).move_to(c + P(0, -0.12 * s)))
    if kind == "原地改":   # 鉛筆
        body = Rectangle(width=0.5 * s, height=0.12 * s).set_fill(col, 0.95).set_stroke(width=0)
        tip = Triangle().scale(0.08 * s).rotate(-PI / 2).set_fill(col, 0.95).set_stroke(width=0).next_to(body, RIGHT, buff=0)
        return VGroup(body, tip).rotate(PI / 6).move_to(c)
    # 刪：垃圾桶
    can = Polygon(c + P(-0.22 * s, 0.14 * s), c + P(0.22 * s, 0.14 * s), c + P(0.17 * s, -0.24 * s), c + P(-0.17 * s, -0.24 * s))\
        .set_fill(col, 0.25).set_stroke(col, 2.2)
    lid = Line(c + P(-0.28 * s, 0.22 * s), c + P(0.28 * s, 0.22 * s)).set_stroke(col, 4 * s)
    return VGroup(can, lid)


def bin_box(kind, pos, w=2.1, h=1.45, lit=True, missing=False, content=None, icon_s=1.0, frac=0.040, icon_dy=0.18):
    col = BIN_COL[kind]
    op = 1.0 if lit else 0.28
    b = box(w, h, col, CARD_BG, 0.95, pos, 0.18, 2.4 if lit else 1.6)
    b.set_stroke(opacity=op)
    lab = B(kind, frac, col).move_to(np.array(pos) + P(0, -h / 2 + 0.30 * frac / 0.040))
    lab.set_opacity(op)
    ic = _icon(kind, np.array(pos) + P(0, icon_dy), col, icon_s)
    ic.set_opacity(op)
    g = VGroup(b, ic, lab)
    if missing:
        g.add(big_stamp("缺", C_RED, np.array(pos) + P(0, 0.12), -12, 0.044))
    if content is not None:
        g.add(content)
    return g


def bins_row(y, lit=BIN_ORDER, xs=None, w=2.1, h=1.45, missing=(), dim_others=True):
    xs = xs or [-4.8, -2.4, 0.0, 2.4, 4.8]
    g = VGroup(*[bin_box(k, P(x, y), w, h, lit=(k in lit), missing=(k in missing)) for k, x in zip(BIN_ORDER, xs)])
    g.is_binsrow = True
    return g


def q_lamp(text, pos, lit=True, col=C_AMBER):
    return pill_badge(text, col if lit else C_DIM, 0.20 if lit else 0.06, 0.040, C_WHITE if lit else C_DIM, pos)


def text_block(pos, col, w=1.6, h=1.2, n=4, op=0.22):
    """一塊 context（看得到幾行字的方塊）。"""
    g = VGroup(box(w, h, col, col, op, pos, 0.1, 2.4))
    for i in range(n):
        y = h / 2 - (i + 1) * h / (n + 1)
        ln = w * (0.72 if i % 3 == 2 else 0.86) - 0.3
        g.add(Line(np.array(pos) + P(-w / 2 + 0.18, y), np.array(pos) + P(-w / 2 + 0.18 + ln, y)).set_stroke(col, 3.2, 0.9))
    return g


# ---- 數獨 ----
def sudoku_cell(pos, size, cell_, n=16, col=EDIT):
    """數獨上單獨一格高亮（和 sudoku() 同一套座標），讓上一拍的整盤不必變形。"""
    c = size / n
    p0 = np.array(pos) + P(-size / 2, size / 2)
    r, k = cell_
    sq = Square(c * 0.92).set_fill(col, 0.95).set_stroke(width=0).move_to(p0 + P((k + 0.5) * c, -(r + 0.5) * c))
    sq.overlap_ok = True
    return sq


def sudoku(pos, size=2.3, n=16, hi=None, err=None, col=EDIT):
    g = VGroup()
    c = size / n
    p0 = np.array(pos) + P(-size / 2, size / 2)
    frame = Square(size).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2).move_to(pos)
    g.add(frame)
    lines = VGroup()
    for i in range(1, n):
        w_ = 1.8 if i % 4 == 0 else 0.6
        lines.add(Line(p0 + P(i * c, 0), p0 + P(i * c, -size)).set_stroke(C_SUB, w_, 0.6))
        lines.add(Line(p0 + P(0, -i * c), p0 + P(size, -i * c)).set_stroke(C_SUB, w_, 0.6))
    g.add(lines)
    rng = np.random.default_rng(4)
    dots = VGroup()
    for i in range(n * n):
        if rng.random() < 0.45:
            r, k = divmod(i, n)
            dots.add(Square(c * 0.5).set_fill(C_SUB, 0.55).set_stroke(width=0).move_to(p0 + P((k + 0.5) * c, -(r + 0.5) * c)))
    g.add(dots)
    for cell_, cc in ((hi, col), (err, C_RED)):
        if cell_ is not None:
            r, k = cell_
            g.add(Square(c * 0.92).set_fill(cc, 0.95).set_stroke(width=0).move_to(p0 + P((k + 0.5) * c, -(r + 0.5) * c)))
    return g


def pencil(pos, s=1.0, col=EDIT, angle=PI / 5):
    body = Rectangle(width=0.9 * s, height=0.18 * s).set_fill(col, 0.95).set_stroke(width=0)
    tip = Triangle().scale(0.12 * s).rotate(-PI / 2).set_fill("#FCD9B6", 1).set_stroke(width=0).next_to(body, RIGHT, buff=0)
    return VGroup(body, tip).rotate(angle).move_to(pos)


# ---- 檔案、晶片、終端機 ----
def file_icon(name, pos, col=C_BLUE, w=1.3, h=1.6):
    p = np.array(pos)
    body = Polygon(p + P(-w / 2, h / 2), p + P(w / 2 - 0.3, h / 2), p + P(w / 2, h / 2 - 0.3), p + P(w / 2, -h / 2), p + P(-w / 2, -h / 2))\
        .set_fill(CARD_BG2, 1).set_stroke(col, 2.2)
    ls = VGroup(*[Line(p + P(-w / 2 + 0.2, h / 2 - 0.5 - 0.22 * i), p + P(w / 2 - 0.2, h / 2 - 0.5 - 0.22 * i)).set_stroke(col, 3, 0.5) for i in range(4)])
    lab = T(name, 0.038, col).next_to(body, DOWN, buff=0.12)
    return VGroup(body, ls, lab)


def chip(pos, label="模型", col=C_SUB, s=1.0):
    core = RoundedRectangle(corner_radius=0.1, width=1.1 * s, height=1.1 * s).set_fill("#1E293B", 1).set_stroke(col, 2.2).move_to(pos)
    pins = VGroup()
    for k in range(4):
        for side in (UP, DOWN, LEFT, RIGHT):
            off = (k - 1.5) * 0.24 * s
            q = np.array(pos) + side * 0.62 * s + (np.array([side[1], side[0], 0]) * off)
            pins.add(Rectangle(width=0.08 * s if side[0] == 0 else 0.16 * s, height=0.16 * s if side[0] == 0 else 0.08 * s)
                     .set_fill(col, 0.8).set_stroke(width=0).move_to(q))
    return VGroup(pins, core, T(label, 0.038, C_WHITE).move_to(pos))


def counter_box(val, pos, col=C_WHITE, frac=0.050, label=None):
    t = B(val, frac, col)
    b = box(t.width + 0.4, t.height + 0.26, col, CARD_BG2, 1.0, pos, 0.1, 2)
    t.move_to(b)
    g = VGroup(b, t)
    if label:
        g.add(T(label, 0.038, C_SUB).next_to(b, DOWN, buff=0.1))
    return g


def vending(pos, buttons=("壓縮", "卸載", "檢索"), w=2.6, h=2.9):
    p = np.array(pos)
    body = box(w, h, C_SUB, "#151E30", 1.0, p, 0.18, 2.2)
    title = T("選單", 0.038, C_SUB).move_to(p + P(0, h / 2 - 0.32))
    btns = VGroup(*[pill_badge(b, C_BLUE, 0.16, 0.038, C_WHITE) for b in buttons]).arrange(DOWN, buff=0.16).move_to(p + P(0, -0.12))
    return VGroup(body, title, btns)


def gear_lock(pos, s=1.0):
    p = np.array(pos)
    g = VGroup(*[Rectangle(width=0.18 * s, height=0.34 * s).set_fill(C_SUB, 0.9).set_stroke(width=0).move_to(p).shift(UP * 0.48 * s).rotate(k * PI / 4, about_point=p) for k in range(8)])
    disk = Circle(0.5 * s).set_fill("#334155", 1).set_stroke(C_SUB, 2).move_to(p)
    hole = Circle(0.16 * s).set_fill(DARK_BG, 1).set_stroke(width=0).move_to(p)
    lock = VGroup(RoundedRectangle(corner_radius=0.05, width=0.46 * s, height=0.36 * s).set_fill(C_AMBER, 0.95).set_stroke(width=0),
                  Arc(radius=0.15 * s, start_angle=0, angle=PI).set_stroke(C_AMBER, 4)).arrange(UP, buff=-0.02).move_to(p + P(0.48 * s, -0.42 * s))
    return VGroup(g, disk, hole, lock)


def bench_tiles(pos, lights, names=("留重點句", "數獨", "存取 1", "存取 2"), w=1.75, gap=0.25, label_left=None):
    """ContextBench 四個小關卡；lights＝每關的燈號顏色清單（每關 3 顆）。"""
    g = VGroup()
    x0 = np.array(pos)[0] - (4 * w + 3 * gap) / 2 + w / 2
    for i, nm in enumerate(names):
        c = P(x0 + i * (w + gap), np.array(pos)[1])
        t = box(w, 1.05, C_SUB, CARD_BG, 0.95, c, 0.12, 1.8)
        lab = T(nm, 0.038, C_WHITE).move_to(c + P(0, 0.22))
        ls = VGroup(*[Dot(radius=0.09, color=col).move_to(c + P((j - 1) * 0.32, -0.24)) for j, col in enumerate(lights[i])])
        g.add(VGroup(t, lab, ls))
    return g


# ---- 骨牌、長尺、柱子 ----
def domino_row(n, pos, fallen_from=None, w=0.34, h=1.1, gap=0.32, cols=None, labels=None, cache=False, keep_after=False):
    g = VGroup()
    x0 = np.array(pos)[0] - (n * w + (n - 1) * gap) / 2 + w / 2
    y = np.array(pos)[1]
    for i in range(n):
        fallen = fallen_from is not None and i >= fallen_from and not (keep_after and i > fallen_from)
        col = (cols[i] if cols else C_GREEN) if not fallen else C_RED
        d = RoundedRectangle(corner_radius=0.06, width=w, height=h).set_fill(col, 0.85).set_stroke(col, 1.5)
        d.move_to(P(x0 + i * (w + gap), y))
        if fallen:
            d.rotate(-PI / 2.6, about_point=P(x0 + i * (w + gap) + w / 2, y - h / 2))
        item = VGroup(d)
        if labels:
            item.add(B(labels[i], 0.040, C_WHITE).move_to(P(x0 + i * (w + gap), y - h / 2 - 0.32)))
        if cache:
            item.add(Rectangle(width=w, height=0.12).set_fill(C_GREEN if not fallen else C_RED, 0.55).set_stroke(width=0)
                     .move_to(P(x0 + i * (w + gap), y - h / 2 - 0.12)))
        g.add(item)
    return g


def seg_block(lbl, pos, w, col, h=0.9, fallen=False, txt=C_WHITE):
    b = RoundedRectangle(corner_radius=0.1, width=w, height=h).set_fill(col, 0.85 if not fallen else 0.75).set_stroke(col, 2).move_to(pos)
    t = B(lbl, 0.050, txt).move_to(pos)
    g = VGroup(b, t)
    if fallen:
        g.rotate(-PI / 14, about_point=b.get_corner(DR))
    return g


def ruler_bar(pos, w=9.0, mark=None, total=20000, h=0.36, label=None, red_from=None):
    p = np.array(pos)
    bg = RoundedRectangle(corner_radius=h / 2, width=w, height=h).set_fill("#1E293B", 1).set_stroke(C_SUB, 1.5).move_to(p)
    g = VGroup(bg)
    x0 = bg.get_left()[0]
    if red_from is not None:
        x = x0 + w * red_from / total
        g.add(RoundedRectangle(corner_radius=h / 2, width=max(h, bg.get_right()[0] - x), height=h).set_fill(C_RED, 0.85).set_stroke(width=0)
              .move_to(P((x + bg.get_right()[0]) / 2, p[1])))
        g.add(RoundedRectangle(corner_radius=h / 2, width=max(h, x - x0), height=h).set_fill(C_GREEN, 0.55).set_stroke(width=0)
              .move_to(P((x0 + x) / 2, p[1])))
    if mark is not None:
        x = x0 + w * mark / total
        flag = VGroup(Line(P(x, p[1] - h / 2 - 0.08), P(x, p[1] + h / 2 + 0.42)).set_stroke(C_WHITE, 3),
                      Polygon(P(x, p[1] + h / 2 + 0.42), P(x + 0.32, p[1] + h / 2 + 0.31), P(x, p[1] + h / 2 + 0.20)).set_fill(EDIT, 1).set_stroke(width=0))
        g.add(flag)
    if label:
        g.add(T(label, 0.038, C_SUB).next_to(bg, LEFT, buff=0.2))
    return g


def col_bar(val, vmax, pos_base, H=2.4, w=0.9, col=C_RED, top=None, bottom=None, op=0.85):
    """直立柱：pos_base＝底部中心。"""
    h = max(0.06, H * val / vmax)
    b = Rectangle(width=w, height=h).set_fill(col, op).set_stroke(col, 1.5).move_to(np.array(pos_base) + P(0, h / 2))
    g = VGroup(b)
    if top:
        g.add(B(top, 0.040, col).next_to(b, UP, buff=0.12))
    if bottom:
        g.add(T(bottom, 0.038, C_SUB).next_to(np.array(pos_base), DOWN, buff=0.16))
    return g


# ---- 跑道、閘門、行李 ----
def crate(pos, s=1.0, col="#8B6B4A"):
    b = Rectangle(width=1.0 * s, height=0.8 * s).set_fill(col, 0.95).set_stroke("#C4A27A", 2).move_to(pos)
    ls = VGroup(Line(b.get_corner(UL), b.get_corner(DR)), Line(b.get_corner(DL), b.get_corner(UR))).set_stroke("#C4A27A", 2)
    g = VGroup(b, ls)
    g.travel = True
    return g


def envelope(pos, s=1.0, col=C_GREEN):
    b = Rectangle(width=0.62 * s, height=0.42 * s).set_fill(CARD_BG2, 1).set_stroke(col, 2.2).move_to(pos)
    f = VMobject().set_points_as_corners([b.get_corner(UL), b.get_center() + P(0, -0.04 * s), b.get_corner(UR)]).set_stroke(col, 2.2)
    g = VGroup(b, f)
    g.travel = True
    return g


def lane(pos, w=11.0, n=9, done=0, lit_nums=False, col=C_SUB):
    p = np.array(pos)
    road = Line(p + P(-w / 2 + 2.4, -0.32), p + P(w / 2, -0.32)).set_stroke(C_DIM, 3)
    gates = VGroup()
    x0 = p[0] - w / 2 + 3.4
    step = (w - 4.2) / (n - 1)
    for i in range(n):
        x = x0 + i * step
        on = i < done
        gate = VGroup(Line(P(x, p[1] - 0.32), P(x, p[1] + 0.42)).set_stroke(C_AMBER if on else col, 3, 1 if on else 0.6))
        if lit_nums:
            gate.add(T(str(i + 1), 0.038, C_SUB).move_to(P(x, p[1] - 0.62)))
        gates.add(gate)
    return VGroup(road, gates)


def lane_gate_x(pos, i, w=11.0, n=9):
    return np.array(pos)[0] - w / 2 + 3.4 + i * (w - 4.2) / (n - 1)


# ---- 背包、寫字板、碎紙機、貨架 ----
def backpack(pos, s=1.0, col=C_RED):
    p = np.array(pos)
    body = RoundedRectangle(corner_radius=0.25 * s, width=0.9 * s, height=1.0 * s).set_fill(col, 0.3).set_stroke(col, 2.4).move_to(p)
    pocket = RoundedRectangle(corner_radius=0.1 * s, width=0.6 * s, height=0.32 * s).set_fill(col, 0.25).set_stroke(col, 1.8).move_to(p + P(0, -0.22 * s))
    strap = Arc(radius=0.22 * s, start_angle=0, angle=PI).set_stroke(col, 3).move_to(p + P(0, 0.58 * s))
    return VGroup(body, pocket, strap)


def slip(text, pos, col=C_SUB, frac=0.038):
    t = T(text, frac, C_WHITE)
    b = box(t.width + 0.3, t.height + 0.2, col, CARD_BG2, 1.0, pos, 0.06, 1.8)
    t.move_to(b)
    return VGroup(b, t)


def clipboard(pos, rows=("任務指令", "結構化狀態", "最新觀察"), w=2.6, col=C_PURPLE):
    p = np.array(pos)
    h = 0.5 + 0.46 * len(rows)
    board = box(w, h, col, "#191730", 1.0, p, 0.12, 2.2)
    clip = RoundedRectangle(corner_radius=0.05, width=0.8, height=0.18).set_fill(C_SUB, 1).set_stroke(width=0).move_to(p + P(0, h / 2))
    items = VGroup(*[T(r, 0.038, C_WHITE) for r in rows]).arrange(DOWN, buff=0.16, aligned_edge=LEFT).move_to(p + P(0, -0.06))
    return VGroup(board, clip, items)


def shredder(pos, s=1.0, shreds=False):
    p = np.array(pos)
    top = RoundedRectangle(corner_radius=0.08, width=1.3 * s, height=0.42 * s).set_fill("#334155", 1).set_stroke(C_SUB, 2).move_to(p)
    slot = Line(p + P(-0.42 * s, 0.1 * s), p + P(0.42 * s, 0.1 * s)).set_stroke(DARK_BG, 5)
    binb = Rectangle(width=1.1 * s, height=0.7 * s).set_fill("#1E293B", 1).set_stroke(C_SUB, 1.8).next_to(top, DOWN, buff=0)
    g = VGroup(top, slot, binb)
    if shreds:
        g.add(VGroup(*[Line(binb.get_bottom() + P(-0.36 * s + 0.12 * k * s, 0.08), binb.get_bottom() + P(-0.33 * s + 0.12 * k * s, 0.42 * s))
                       .set_stroke(C_WHITE, 2.4, 0.7) for k in range(7)]))
    return g


def shelf(pos, slots, w=4.4, col=C_SUB, gone=()):
    """slots：[(名字, 內容)]；gone：被刪掉的 index。"""
    p = np.array(pos)
    g = VGroup()
    n = len(slots)
    cw = w / n
    for i, (nm, item) in enumerate(slots):
        c = p + P(-w / 2 + cw * (i + 0.5), 0)
        frame = Rectangle(width=cw - 0.2, height=1.1).set_fill(CARD_BG2, 1).set_stroke(col, 1.8).move_to(c)
        cell_ = VGroup(frame, T(nm, 0.038, C_SUB).move_to(c + P(0, 0.33)))
        if i not in gone:
            cell_.add(VGroup(Rectangle(width=0.5, height=0.32).set_fill("#8B6B4A", 0.95).set_stroke("#C4A27A", 1.5).move_to(c + P(-0.62, -0.18)),
                             T(item, 0.038, C_WHITE).move_to(c + P(0.38, -0.18))))
        else:
            cell_.add(T("null", 0.038, C_RED).move_to(c + P(0, -0.18)))
            frame.set_stroke(C_RED, 1.8, 0.6)
        g.add(cell_)
    return g


def num_line(pos, lo, hi, w=8.0, ticks=None, col=C_SUB):
    p = np.array(pos)
    ln = Line(p + P(-w / 2, 0), p + P(w / 2, 0)).set_stroke(col, 2.4)
    ln.dots_ok = True
    g = VGroup(ln)
    for v in (ticks or [lo, hi]):
        x = p[0] - w / 2 + w * (v - lo) / (hi - lo)
        g.add(Line(P(x, p[1] - 0.1), P(x, p[1] + 0.1)).set_stroke(col, 2), T(f"{v:.2f}", 0.038, C_SUB).move_to(P(x, p[1] - 0.5)))
    g.x_of = lambda v: p[0] - w / 2 + w * (v - lo) / (hi - lo)
    return g


def nl_point(nl_pos, lo, hi, v, w=8.0, col=C_RED, filled=True, label=None, up=True, r=0.13, err=0.0, dx=0.0):
    x = np.array(nl_pos)[0] - w / 2 + w * (v - lo) / (hi - lo)
    y = np.array(nl_pos)[1]
    d = Dot(P(x, y), radius=r, color=col) if filled else Circle(r).set_stroke(col, 3).set_fill(DARK_BG, 1).move_to(P(x, y))
    g = VGroup()
    if err:
        eb = Line(P(x - err, y), P(x + err, y)).set_stroke(col, 8, 0.45)
        eb.dots_ok = True
        g.add(eb)
    g.add(d)
    if label:
        t = B(label, 0.040, col)
        t.next_to(d, UP if up else DOWN, buff=0.18).shift(RIGHT * dx)
        g.add(t)
    return g


# ---- 文件、說明書、agent ----
def doc_card(pos, rows, w=3.6, col=C_SUB, marks=None):
    """rows：段落名稱；marks：{index: 'hl'|'x'|'red'}。"""
    p = np.array(pos)
    h = 0.42 + 0.5 * len(rows)
    b = box(w, h, col, CARD_BG2, 1.0, p, 0.12, 2.0)
    g = VGroup(b)
    for i, r in enumerate(rows):
        y = p[1] + h / 2 - 0.46 - 0.5 * i
        m = (marks or {}).get(i)
        tc = C_WHITE if m in (None, "hl") else (C_RED if m == "red" else C_DIM)
        t = T(r, 0.038, tc).move_to(P(p[0] - w / 2 + 0.25, y), aligned_edge=LEFT)
        if m == "hl":
            g.add(Rectangle(width=t.width + 0.2, height=t.height + 0.12).set_fill(C_AMBER, 0.25).set_stroke(width=0).move_to(t))
        g.add(t)
        if m == "x":
            st = Line(t.get_left() + LEFT * 0.06, t.get_right() + RIGHT * 0.06).set_stroke(C_RED, 3)
            st.cross_ok = True
            g.add(st)
    return g


def q_bubble(text, pos, col=C_WHITE, frac=0.040):
    t = B(text, frac, DARK_BG) if text else T("？", 0.040, DARK_BG)
    b = RoundedRectangle(corner_radius=0.25, width=max(0.9, t.width + 0.45), height=t.height + 0.34).set_fill(col, 0.95).set_stroke(width=0).move_to(pos)
    tail = Triangle().scale(0.12).rotate(PI).set_fill(col, 0.95).set_stroke(width=0).next_to(b, DOWN, buff=-0.04).shift(LEFT * 0.2)
    t.move_to(b)
    return VGroup(b, tail, t)


def agent_bot(pos, label, col=C_GREEN, s=1.0, mood="neutral", check=False):
    p = np.array(pos)
    head = RoundedRectangle(corner_radius=0.2 * s, width=1.0 * s, height=0.78 * s).set_fill("#1F2A3D", 1).set_stroke(col, 2.4).move_to(p)
    eyes = VGroup(*[Dot(p + P(dx * s, 0.06 * s), radius=0.07 * s, color=col) for dx in (-0.2, 0.2)])
    ant = VGroup(Line(p + P(0, 0.39 * s), p + P(0, 0.6 * s)).set_stroke(col, 3), Dot(p + P(0, 0.62 * s), radius=0.06 * s, color=col))
    lab = T(label, 0.038, col).next_to(head, DOWN, buff=0.14)
    g = VGroup(head, eyes, ant, lab)
    if check:
        g.add(check_mark(C_GREEN, 0.3).move_to(p + P(0.7 * s, 0.5 * s)))
    return g


def handoff_window(pos, h=2.4, col=C_SUB):
    p = np.array(pos)
    wall_t = Rectangle(width=0.22, height=h * 0.38).set_fill("#334155", 1).set_stroke(col, 1.5).move_to(p + P(0, h * 0.31))
    wall_b = Rectangle(width=0.22, height=h * 0.38).set_fill("#334155", 1).set_stroke(col, 1.5).move_to(p + P(0, -h * 0.31))
    return VGroup(wall_t, wall_b)


def skill_book(pos, w=2.4, h=2.2, col=C_PURPLE, torn=False):
    p = np.array(pos)
    cover = box(w, h, col, "#191730", 1.0, p, 0.12, 2.2)
    spine = Rectangle(width=0.18, height=h).set_fill(col, 0.6).set_stroke(width=0).move_to(p + P(-w / 2 + 0.09, 0))
    t = B("skill", 0.044, col).move_to(p + P(0.05, h / 2 - 0.38))
    lines = VGroup(*[Line(p + P(-w / 2 + 0.42, h / 2 - 0.85 - 0.3 * i), p + P(w / 2 - 0.25, h / 2 - 0.85 - 0.3 * i)).set_stroke(C_SUB, 3, 0.5) for i in range(4)])
    g = VGroup(cover, spine, t, lines)
    if torn:
        g.add(VGroup(*[Line(p + P(-0.2 + 0.18 * k, -h / 2 + 0.2), p + P(-0.12 + 0.18 * k, -h / 2 + 0.5)).set_stroke(C_RED, 3) for k in range(4)]))
    return g


def note_card(text, pos, col=C_AMBER, frac=0.038, w=None):
    t = T(text, frac, C_WHITE)
    b = box(w or (t.width + 0.36), t.height + 0.26, col, "#1D1A10" if col == C_AMBER else CARD_BG2, 1.0, pos, 0.06, 2.0)
    t.move_to(b)
    return VGroup(b, t)


def drawer_tag(text, pos, col=OFFL):
    t = T(text, 0.038, col)
    b = RoundedRectangle(corner_radius=0.06, width=t.width + 0.3, height=t.height + 0.18).set_fill(CARD_BG2, 1).set_stroke(col, 1.8).move_to(pos)
    t.move_to(b)
    return VGroup(b, t)
