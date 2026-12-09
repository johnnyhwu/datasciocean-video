"""v009 Coding Agent 帳單：Dark Terminal Editorial × Bento 視覺系統（沿用 v006 v2／v007／v008 元件，加上本片道具）。

v006～v008 元件（照抄，保持全頻道一致）：dark_canvas、chapter_badge、hero_header、bento_card、pill_badge、
terminal_window、num_badge、prog_bar、big_stamp、P、box。
本片道具：receipt（收據＋貼紙）、printer、price_tag、meter（機制角色計費錶「小計」）、balance（天平）、coin_pile、
history_bar、snowball／slope、mini_icon、ekg（尖峰紙帶）、phase_ribbon、gacha、capsule、bill_strip、col_bars、
file_tree、footprints、action_scroll、sticker_rows、gauge01、sticky_note、call_chain、head_icon、estimator、
json_slip、scatter_under、route_map、est_bars、snow_chunks、fridge、breaker_box、print_page、traffic_light、
fuel_gauge、beam、takeaway。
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




# ---------------- v009 概念色（script.json concepts，取自 config/style.json concept_pool） ----------------
C_OUT = "#FF9F5A"     # output（寫出來的 code）
C_CACHE = "#7EC8F2"   # cache read（重讀歷史）
C_EST = "#C9A7FF"     # 估價／預測
C_LOOP = "#FF8FB1"    # 重複／鬼打牆
C_CTRL = "#5FE0C8"    # 管控設計
PAPER = "#E9EEF6"
INK = "#1F2937"
ROWS = [("output", C_OUT), ("沒快取的 input", C_SUB), ("cache creation", C_SUB), ("cache read", C_CACHE)]
ROW_RATIO = {"output": 0.12, "沒快取的 input": 0.07, "cache creation": 0.16, "cache read": 0.94}   # 形狀示意（不是卡上數字）


def _zig(p, w, h, n=10, amp=0.09):
    """下緣鋸齒的紙。"""
    x0, x1, y0, y1 = p[0] - w / 2, p[0] + w / 2, p[1] - h / 2, p[1] + h / 2
    pts = [P(x0, y1), P(x1, y1), P(x1, y0)]
    for i in range(n):
        pts.append(P(x1 - (i + 0.5) * w / n, y0 + (amp if i % 2 == 0 else 0)))
    pts.append(P(x0, y0))
    return Polygon(*pts).set_fill(PAPER, 0.97).set_stroke(width=0)


def receipt(pos, shown=4, covered=(), reveal=None, hot=None, w=4.6, title="TOKEN 帳單", bars=True):
    """收據：四行 token 費用。covered＝被貼紙蓋住的行名；reveal＝金框那一行；hot＝外框高亮的行。"""
    p = np.array(pos, dtype=float)
    h = 0.62 * 4 + 0.95
    paper = _zig(p, w, h)
    g = VGroup(paper, T(title, 0.038, INK).move_to(p + UP * (h / 2 - 0.34)))
    for i, (name, col) in enumerate(ROWS[:shown]):
        y = h / 2 - 0.9 - i * 0.62
        lab = T(name, 0.038, INK).move_to(p + P(-w / 2 + 0.22, y), aligned_edge=LEFT)
        row = VGroup(lab)
        if bars:
            bar = prog_bar(1.55, 0.2, ROW_RATIO[name], col, bg_col="#CBD5E1", pos=p + P(w / 2 - 1.0, y))
            row.add(bar)
            if name in covered:
                st = RoundedRectangle(corner_radius=0.05, width=1.7, height=0.36).set_fill(C_AMBER, 0.97)\
                    .set_stroke(width=0).move_to(bar).rotate((4 if i % 2 else -4) * DEGREES)
                row.add(st, B("?", 0.038, INK).move_to(st))
        g.add(row)
        if reveal == name:
            g.add(SurroundingRectangle(row, color=C_AMBER, buff=0.07, corner_radius=0.06, stroke_width=4))
        elif hot == name:
            g.add(SurroundingRectangle(row, color=col, buff=0.07, corner_radius=0.06, stroke_width=3))
    return g


def printer(pos, w=5.0):
    body = RoundedRectangle(corner_radius=0.16, width=w, height=0.5).set_fill("#1B2436", 1).set_stroke(C_SUB, 2).move_to(pos)
    slot = Line(body.get_left() + RIGHT * 0.3 + DOWN * 0.12, body.get_right() + LEFT * 0.3 + DOWN * 0.12).set_stroke(DARK_BG, 4)
    return VGroup(body, slot)


def meter(pos, s=1.0, mood="calm", val="$ 0.00", col=C_AMBER):
    """計費錶「小計」：計程車錶造型、數字窗、兩顆 LED 眼睛。mood：calm｜wide｜tired｜sweat｜dizzy｜panic。"""
    p = np.array(pos, dtype=float)
    body = RoundedRectangle(corner_radius=0.18 * s, width=1.8 * s, height=1.2 * s).set_fill("#1B2436", 1).set_stroke(col, 2.4).move_to(p)
    roof = RoundedRectangle(corner_radius=0.06 * s, width=0.7 * s, height=0.2 * s).set_fill(col, 0.9).set_stroke(width=0)\
        .next_to(body, UP, buff=0)
    win = RoundedRectangle(corner_radius=0.08 * s, width=1.4 * s, height=0.42 * s).set_fill("#05080F", 1).set_stroke(C_SUB, 1)\
        .move_to(p + DOWN * 0.24 * s)
    # 不顯示任何金額（避免畫面出現旁白沒交代的自編數字）：數字窗改成一條「跳錶」長條，長度表示花了多少
    try:
        v = float(str(val).replace("$", "").strip())
    except ValueError:
        v = 0.0
    frac = float(np.clip(0.12 + 0.88 * np.log10(1 + v) / 2, 0.08, 1.0))
    inner_w = 1.4 * s - 0.16 * s
    digits = Rectangle(width=inner_w * frac, height=0.2 * s).set_fill(C_RED if mood in ("panic", "sweat") else C_GREEN, 0.95)\
        .set_stroke(width=0).move_to(win.get_left() + RIGHT * (0.08 * s + inner_w * frac / 2))
    ey = p + UP * 0.24 * s
    eyes = VGroup()
    for dx in (-0.3, 0.3):
        c = ey + RIGHT * dx * s
        if mood == "tired":
            eyes.add(Line(c + LEFT * 0.09 * s, c + RIGHT * 0.09 * s).set_stroke(C_WHITE, 4))
        elif mood == "dizzy":
            eyes.add(Arc(radius=0.08 * s, start_angle=0, angle=1.6 * PI).set_stroke(C_WHITE, 3).move_to(c))
        else:
            r = 0.1 if mood in ("wide", "panic") else 0.075
            eyes.add(Dot(c, radius=r * s, color=C_WHITE))
    g = VGroup(body, roof, win, digits, eyes)
    if mood in ("sweat", "panic"):
        for i in range(2):
            g.add(Ellipse(width=0.11 * s, height=0.18 * s).set_fill(C_CACHE, 0.95).set_stroke(width=0)
                  .move_to(p + P((1.02 + 0.16 * i) * s, (0.42 - 0.2 * i) * s)))
    g.is_meter = True
    return g


def price_tag(text, pos, col=C_OUT):
    return pill_badge(text, col, 0.2, 0.040, C_WHITE, pos)


def coin_pile(center, rows, cols, r, col, gap=0.03):
    g = VGroup()
    for i in range(rows):
        for j in range(cols):
            g.add(Circle(radius=r).set_fill(col, 0.95).set_stroke(DARK_BG, 1)
                  .move_to(np.array(center) + P((j - (cols - 1) / 2) * (2 * r + gap), i * (2 * r + gap))))
    return g


def balance(pos, tilt=0.0, w=4.4, left=None, right=None):
    """天平：tilt>0 左邊沉。left／right 是盤上的東西（VGroup，底部會對齊盤面）。"""
    p = np.array(pos, dtype=float)
    base = Polygon(p + P(-0.45, -1.3), p + P(0.45, -1.3), p + P(0, -1.0)).set_fill(C_SUB, 1).set_stroke(width=0)
    post = Line(p + P(0, -1.0), p + P(0, 0.35)).set_stroke(C_SUB, 6)
    a = np.array([np.cos(tilt), np.sin(tilt), 0])
    L, R = p + P(0, 0.35) - a * w / 2, p + P(0, 0.35) + a * w / 2
    beam = Line(L, R).set_stroke(C_WHITE, 5)
    pans = VGroup()
    out = VGroup(base, post, beam)
    for end, stuff in ((L, left), (R, right)):
        plate = Line(end + LEFT * 0.75 + UP * 0.12, end + RIGHT * 0.75 + UP * 0.12).set_stroke(C_SUB, 5)
        pans.add(plate, Line(end, end + UP * 0.12).set_stroke(C_SUB, 4))
        if stuff is not None:
            stuff.next_to(plate, UP, buff=0.04)
            stuff.move_to(P(end[0], stuff.get_y()))
            out.add(stuff)
    out.add(pans)
    return out


def history_bar(pos, n, w_cell=0.42, h=0.42, col=C_CACHE, label="歷史", max_w=None):
    """只增不減的歷史長條：n 張紙條往右疊。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(n):
        g.add(Rectangle(width=w_cell - 0.06, height=h).set_fill(col, 0.35 + 0.5 * (i == n - 1)).set_stroke(col, 1.5)
              .move_to(p + RIGHT * (i * w_cell)))
    if label:
        g.add(T(label, 0.038, col).next_to(g[0], LEFT, buff=0.22))
    return g


def slope(pos, w=6.0, h=2.4, ticks=4):
    p = np.array(pos, dtype=float)
    a, b = p + P(-w / 2, h / 2), p + P(w / 2, -h / 2)
    ln = Line(a, b).set_stroke(C_SUB, 3)
    g = VGroup(ln)
    for i in range(1, ticks + 1):
        t = i / (ticks + 1)
        q = a + (b - a) * t
        g.add(Line(q + DOWN * 0.12, q + UP * 0.12).set_stroke(C_SUB, 2))
    g.a, g.b = a, b
    return g


def snowball(pos, r, col=C_CACHE, layers=1):
    g = VGroup(Circle(radius=r).set_fill(col, 0.28).set_stroke(C_WHITE, 1.6).move_to(pos))
    for k in range(1, min(layers, 6)):
        g.add(Circle(radius=r * (1 - k / (layers + 1))).set_fill(col, 0).set_stroke(C_WHITE, 1, 0.35).move_to(pos))
    return g


def mini_icon(kind, pos, col=C_SUB, s=1.0):
    """小圖示：tree（樹狀搜尋）、db（資料庫）、bots（多代理）、file、newfile、log、sum、person、bot。"""
    p = np.array(pos, dtype=float)
    if kind == "tree":
        root = Dot(p + UP * 0.25 * s, radius=0.07 * s, color=col)
        kids = VGroup(*[Dot(p + P(dx * s, -0.2 * s), radius=0.07 * s, color=col) for dx in (-0.28, 0, 0.28)])
        lines = VGroup(*[Line(root.get_center(), k.get_center()).set_stroke(col, 2) for k in kids])
        return VGroup(lines, root, kids)
    if kind == "db":
        return VGroup(*[Ellipse(width=0.55 * s, height=0.2 * s).set_stroke(col, 2).move_to(p + UP * dy * s) for dy in (0.22, 0, -0.22)])
    if kind == "bots":
        return VGroup(*[mini_icon("bot", p + RIGHT * dx * s + DOWN * 0.04 * s, col, 0.5 * s) for dx in (-0.34, 0, 0.34)])
    if kind in ("file", "newfile", "log", "sum"):
        body = Polygon(p + P(-0.22, 0.3) * s, p + P(0.12, 0.3) * s, p + P(0.24, 0.18) * s, p + P(0.24, -0.3) * s, p + P(-0.22, -0.3) * s)\
            .set_fill(col, 0.25).set_stroke(col, 2)
        g = VGroup(body)
        if kind == "newfile":
            g.add(Text("+", font=MONO, font_size=int(26 * s), color=col).move_to(p))
        elif kind == "log":
            g.add(*[Line(p + P(-0.14, y) * s, p + P(0.16, y) * s).set_stroke(col, 2) for y in (0.1, -0.02, -0.14)])
        elif kind == "sum":
            g.add(Text("Σ", font=MONO, font_size=int(22 * s), color=col).move_to(p))
        else:
            g.add(*[Line(p + P(-0.14, y) * s, p + P(0.12, y) * s).set_stroke(col, 1.5) for y in (0.08, -0.06)])
        return g
    if kind == "person":
        return VGroup(Circle(radius=0.2 * s).set_stroke(col, 2.5).move_to(p + UP * 0.22 * s),
                      Arc(radius=0.34 * s, start_angle=0, angle=PI).set_stroke(col, 2.5).move_to(p + DOWN * 0.2 * s))
    if kind == "bot":
        head = RoundedRectangle(corner_radius=0.08, width=0.56 * s, height=0.44 * s).set_stroke(col, 2.5).move_to(p)
        return VGroup(head, Dot(p + P(-0.12, 0.03) * s, radius=0.045 * s, color=col), Dot(p + P(0.12, 0.03) * s, radius=0.045 * s, color=col),
                      Line(p + UP * 0.22 * s, p + UP * 0.34 * s).set_stroke(col, 2))
    raise ValueError(kind)


def ekg(pos, w=11.0, h=2.6, spikes=4, base_h=1.0, labels=None, cols=None, grey=False, cut=None):
    """收據紙帶上的逐回合成本：穩定上升的藍色基線＋尖峰（形狀示意）。"""
    p = np.array(pos, dtype=float)
    x0, x1, yb = p[0] - w / 2, p[0] + w / 2, p[1] - h / 2
    paper = Rectangle(width=w + 0.3, height=h + 0.2).set_fill(PAPER, 0.07).set_stroke(C_SUB, 1, 0.5).move_to(p)
    base = Polygon(P(x0, yb), P(x1, yb + base_h), P(x1, yb)).set_fill(C_CACHE, 0.35).set_stroke(C_CACHE, 2)
    g = VGroup(paper, base)
    xs = [x0 + w * f for f in (0.2, 0.42, 0.66, 0.93)][:spikes]
    hs = [1.0, 0.95, 1.05, 0.9]
    g.spike_tops = []
    for i, x in enumerate(xs):
        y0 = yb + base_h * (x - x0) / w
        hh = hs[i] * (0.55 if cut == i else 1.0)
        col = C_SUB if grey or not cols else cols[i]
        g.add(Polygon(P(x - 0.2, y0), P(x, y0 + hh), P(x + 0.2, y0)).set_fill(col, 0.9).set_stroke(width=0))
        g.spike_tops.append(P(x, y0 + hh))
    return g


def phase_ribbon(pos, w=11.6, lit=(), labels_on=True):
    names = [("Setup", 9.98), ("Explore", 30.37), ("Fix", 33.53), ("Validate", 16.59), ("Closeout", 9.53)]
    cols = {"Explore": C_CACHE, "Fix": C_OUT}
    p = np.array(pos, dtype=float)
    x = p[0] - w / 2
    g = VGroup()
    g.segs = {}
    for n, pct in names:
        sw = w * pct / 100
        on = n in lit
        seg = Rectangle(width=sw - 0.05, height=0.44).set_fill(cols.get(n, C_SUB) if on else C_DIM, 0.85 if on else 0.35)\
            .set_stroke(width=0).move_to(P(x + sw / 2, p[1]))
        g.add(seg)
        g.segs[n] = seg
        if labels_on and on and sw > 2.5:
            g.add(B(f"{n} {pct}%", 0.038, DARK_BG).move_to(seg))
        x += sw
    return g


def capsule(pos, col, s=1.0, open_=False):
    top = Sector(radius=0.32 * s, start_angle=0, angle=PI).set_fill(col, 0.95).set_stroke(width=0)
    bot = Sector(radius=0.32 * s, start_angle=PI, angle=PI).set_fill(C_WHITE, 0.9).set_stroke(width=0)
    g = VGroup(top, bot).move_to(pos)
    if open_:
        top.shift(UP * 0.18 * s).rotate(0.4)
    return g


def gacha(pos, s=1.0, n_in=6):
    p = np.array(pos, dtype=float)
    dome = Circle(radius=0.8 * s).set_fill(C_WHITE, 0.06).set_stroke(C_SUB, 2).move_to(p + UP * 0.55 * s)
    caps = VGroup(*[capsule(p + P(dx, dy) * s + UP * 0.55 * s, c, 0.55 * s)
                    for (dx, dy), c in zip([(-0.35, -0.3), (0.05, -0.38), (0.4, -0.25), (-0.15, 0.05), (0.25, 0.15), (-0.4, 0.25)][:n_in],
                                           [C_GREEN, C_RED, C_CACHE, C_AMBER, C_EST, C_OUT])])
    body = RoundedRectangle(corner_radius=0.12, width=1.5 * s, height=1.0 * s).set_fill(C_RED, 0.55).set_stroke(C_RED, 2).move_to(p + DOWN * 0.72 * s)
    knob = Circle(radius=0.17 * s).set_fill(C_WHITE, 0.9).set_stroke(width=0).move_to(body.get_center() + UP * 0.1 * s)
    chute = RoundedRectangle(corner_radius=0.05, width=0.5 * s, height=0.22 * s).set_fill(DARK_BG, 1).set_stroke(width=0).move_to(body.get_center() + DOWN * 0.3 * s)
    return VGroup(dome, caps, body, knob, chute)


def bill_strip(pos, h, col, w=0.36, anchor_top=True):
    r = Rectangle(width=w, height=h).set_fill(PAPER, 0.95).set_stroke(col, 2.5)
    r.add(*[Line(P(-w / 2 + 0.07, 0), P(w / 2 - 0.07, 0)).set_stroke(C_DIM, 1).shift(UP * (h / 2 - 0.15 - 0.16 * i))
            for i in range(max(1, int(h / 0.16) - 1))])
    if anchor_top:
        r.move_to(pos, aligned_edge=UP)
    else:
        r.move_to(pos)
    return r


def col_bars(pos, heights, cols, w=0.62, gap=0.36, names=None, base_line=True):
    p = np.array(pos, dtype=float)
    n = len(heights)
    g = VGroup()
    xs = [p[0] + (i - (n - 1) / 2) * (w + gap) for i in range(n)]
    if base_line:
        g.add(Line(P(xs[0] - w, p[1]), P(xs[-1] + w, p[1])).set_stroke(C_SUB, 2))
    g.tops = []
    for x, h, c in zip(xs, heights, cols):
        if h > 0:
            g.add(Rectangle(width=w, height=h).set_fill(c, 0.85).set_stroke(width=0).move_to(P(x, p[1] + h / 2)))
        else:
            g.add(DashedVMobject(Rectangle(width=w, height=1.6), num_dashes=24).set_stroke(C_DIM, 1.5).move_to(P(x, p[1] + 0.8)))
        g.tops.append(P(x, p[1] + max(h, 0)))
    if names:
        for x, nm in zip(xs, names):
            g.add(T(nm, 0.038, C_SUB).move_to(P(x, p[1] - 0.3)))
    g.xs = xs
    return g


def file_tree(pos, hot=None, names=("src/", "  models.py", "  utils.py", "  io.py", "tests/")):
    rows = VGroup(*[Text(n, font=MONO, font_size=24, color=C_WHITE if n.strip() == hot else C_SUB) for n in names])\
        .arrange(DOWN, aligned_edge=LEFT, buff=0.36).move_to(pos)
    rows.hot = next((r for r, n in zip(rows, names) if n.strip() == hot), None)
    return rows


def footprints(target, k=3, col=C_LOOP):
    """同一個檔案外面越踩越深的腳印圈。"""
    return VGroup(*[Ellipse(width=target.width * 1.45 + 0.3 + 0.3 * i, height=target.height * 1.7 + 0.12)
                    .set_stroke(col, 3.5 - 0.6 * i, 0.95 - 0.22 * i).move_to(target) for i in range(k)])


def action_scroll(pos, rows, w=5.2, col=C_SUB, hl=(), hl_col=C_LOOP):
    p = np.array(pos, dtype=float)
    lines = VGroup(*[Text(r, font=MONO, font_size=20, color=C_WHITE) for r in rows]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
    if lines.width > w - 0.5:
        lines.scale_to_fit_width(w - 0.5)
    frame = RoundedRectangle(corner_radius=0.12, width=w, height=lines.height + 0.42).set_fill(CARD_BG2, 1).set_stroke(col, 2).move_to(p)
    lines.move_to(frame)
    g = VGroup(frame)
    for i in hl:
        g.add(Rectangle(width=lines[i].width + 0.16, height=lines[i].height + 0.06).set_fill(hl_col, 0.35).set_stroke(width=0).move_to(lines[i]))
    g.add(lines)
    return g


def gauge01(pos, v, w=3.6, col=C_EST, label=None):
    """0～1 的小量尺，指針停在 v。"""
    p = np.array(pos, dtype=float)
    bar = Line(p + LEFT * w / 2, p + RIGHT * w / 2).set_stroke(C_DIM, 8)
    fill = Line(p + LEFT * w / 2, p + LEFT * w / 2 + RIGHT * w * v).set_stroke(col, 8)
    ends = VGroup(T("0", 0.038, C_SUB).next_to(bar, LEFT, buff=0.15), T("1", 0.038, C_SUB).next_to(bar, RIGHT, buff=0.15))
    tri = Triangle().scale(0.12).rotate(PI).set_fill(col, 1).set_stroke(width=0).move_to(p + LEFT * w / 2 + RIGHT * w * v + UP * 0.22)
    g = VGroup(bar, fill, ends, tri)
    if label:
        g.add(B(label, 0.040, col).next_to(tri, UP, buff=0.1))
    return g


def sticky_note(text, pos, col=C_AMBER, w=None):
    t = T(text, 0.038, INK)
    n = RoundedRectangle(corner_radius=0.05, width=w or t.width + 0.4, height=t.height + 0.42).set_fill(col, 0.95).set_stroke(width=0)
    return VGroup(n, t.move_to(n)).move_to(pos)


def call_chain(start, n=12, cols=4, dx=0.82, dy=0.62, lit=0, origin=None):
    o = np.array(origin, dtype=float)
    g = VGroup()
    prev = np.array(start, dtype=float)
    for i in range(n):
        r, c = divmod(i, cols)
        c = c if r % 2 == 0 else cols - 1 - c
        b = RoundedRectangle(corner_radius=0.05, width=0.5, height=0.32).set_fill(C_RED if i < lit else CARD_BG2, 0.9 if i < lit else 1)\
            .set_stroke(C_RED if i < lit else C_SUB, 1.4).move_to(o + P(c * dx, -r * dy))
        g.add(Line(prev, b.get_center()).set_stroke(C_EST, 1.5, 0.6), b)
        prev = b.get_center()
    return g


def estimator(pos, s=1.0):
    """估價員：agent 圖示＋頭盔。"""
    p = np.array(pos, dtype=float)
    bot = mini_icon("bot", p, C_EST, 1.6 * s)
    hat = Arc(radius=0.5 * s, start_angle=0, angle=PI).set_fill(C_AMBER, 0.9).set_stroke(C_AMBER, 2).move_to(p + UP * 0.55 * s)
    brim = Line(p + P(-0.62, 0.34) * s, p + P(0.62, 0.34) * s).set_stroke(C_AMBER, 5)
    return VGroup(bot, hat, brim)


def scatter_under(pos, w=3.4, h=2.6, n=42, seed=5):
    p = np.array(pos, dtype=float)
    o = p + P(-w / 2, -h / 2)
    ax = VGroup(Line(o, o + RIGHT * w), Line(o, o + UP * h)).set_stroke(C_SUB, 2)
    diag = DashedLine(o, o + P(w, h)).set_stroke(C_WHITE, 2, 0.6)
    rng = np.random.default_rng(seed)
    xs = rng.uniform(0.08, 0.95, n)
    pts = VGroup(*[Dot(o + P(x * w, h * x * rng.uniform(0.08, 0.5) + 0.06), radius=0.045, color=C_EST) for x in xs])
    under = Polygon(o, o + RIGHT * w, o + P(w, h)).set_fill(C_RED, 0.10).set_stroke(width=0)
    labs = VGroup(T("實際 →", 0.038, C_SUB).next_to(ax[0], DOWN, buff=0.12).align_to(ax[0], RIGHT),
                  T("預估 ↑", 0.038, C_SUB).rotate(PI / 2).next_to(ax[1], LEFT, buff=0.12),
                  T("估太低", 0.038, C_RED).move_to(o + P(w * 0.8, h * 0.56)))
    return VGroup(under, ax, diag, pts, labs)


def route_map(pos, w=4.6, h=2.6, real=False, logs=False):
    """理想路徑（綠直線）vs 實際路徑（紅）：real＝0 不畫、1 只畫前半、2／True 畫完整；logs＝沿路掉下 error log 紙條。"""
    p = np.array(pos, dtype=float)
    a, b = p + P(-w / 2 + 0.3, -h / 2 + 0.35), p + P(w / 2 - 0.3, h / 2 - 0.35)
    g = VGroup(Dot(a, radius=0.1, color=C_WHITE), Star(n=5, outer_radius=0.16).set_fill(C_AMBER, 1).set_stroke(width=0).move_to(b))
    ideal = Line(a, b).set_stroke(C_GREEN, 4)
    g.add(ideal)
    g.ideal = ideal
    if real:
        rng = np.random.default_rng(2)
        pts = [a]
        for i in range(1, 12):
            t = i / 12
            q = a + (b - a) * t + P(rng.uniform(-1.4, 1.4), rng.uniform(-0.8, 0.8))
            q[0] = np.clip(q[0], p[0] - w / 2 + 0.2, p[0] + w / 2 - 0.2)
            q[1] = np.clip(q[1], p[1] - h / 2 + 0.2, p[1] + h / 2 - 0.2)
            pts.append(q)
        pts.append(b)
        if real == 1:
            pts = pts[:7]
        rp = VMobject().set_points_smoothly(pts).set_stroke(C_RED, 3.5)
        g.add(rp)
        if logs:
            for q in (pts[3], pts[5], pts[7]):
                g.add(Rectangle(width=0.22, height=0.28).set_fill(C_RED, 0.85).set_stroke(width=0).move_to(q + P(0.08, -0.05)))
    return g


def est_bars(base, items, unit=1.0, w=0.46, gap=0.42, job=True):
    """估價單 vs 施工單：items＝[(名稱, 比例, 顏色)]，施工單高度＝unit。"""
    b = np.array(base, dtype=float)
    g = VGroup()
    x = b[0]
    if job:
        jb = Rectangle(width=w + 0.1, height=unit).set_fill(C_SUB, 0.35).set_stroke(C_WHITE, 1.5).move_to(P(x, b[1] + unit / 2))
        g.add(jb, T("施工", 0.038, C_WHITE).next_to(jb, DOWN, buff=0.12), T("100%", 0.038, C_WHITE).next_to(jb, UP, buff=0.08))
        g.unit_y = b[1] + unit
        x += w + gap + 0.2
    for nm, r, col in items:
        hh = max(0.05, unit * r)
        bar = Rectangle(width=w, height=hh).set_fill(col, 0.85).set_stroke(width=0).move_to(P(x, b[1] + hh / 2))
        nmv = VGroup(*[T(part, 0.038, C_SUB) for part in nm.split(" ", 1)]).arrange(DOWN, buff=0.06)
        g.add(bar, T(f"{int(round(r * 100))}%", 0.038, col).next_to(bar, UP, buff=0.08), nmv.next_to(bar, DOWN, buff=0.12))
        x += w + gap
    return g


def fridge(pos, label="可讀回", col=C_CACHE):
    b = RoundedRectangle(corner_radius=0.1, width=1.6, height=0.95).set_fill(CARD_BG2, 1).set_stroke(col, 2).move_to(pos)
    return VGroup(b, Line(b.get_left() + RIGHT * 0.12 + UP * 0.05, b.get_right() + LEFT * 0.12 + UP * 0.05).set_stroke(col, 1, 0.5),
                  T(label, 0.038, col).move_to(b.get_center() + DOWN * 0.2))


def breaker_box(pos, labels, tripped=None, w=4.0):
    p = np.array(pos, dtype=float)
    rows = VGroup()
    for i, s in enumerate(labels):
        y = (len(labels) - 1) / 2 * 0.62 - i * 0.62
        off = tripped == i
        sw = RoundedRectangle(corner_radius=0.05, width=0.36, height=0.44).set_fill(C_RED if off else C_GREEN, 0.9).set_stroke(width=0)\
            .move_to(p + P(-w / 2 + 0.45, y))
        knob = Rectangle(width=0.2, height=0.1).set_fill(C_WHITE, 1).set_stroke(width=0).move_to(sw.get_center() + (DOWN if off else UP) * 0.12)
        rows.add(VGroup(sw, knob, T(s, 0.038, C_WHITE).next_to(sw, RIGHT, buff=0.2)))
    frame = RoundedRectangle(corner_radius=0.12, width=w, height=rows.height + 0.5).set_fill("#1B2436", 1).set_stroke(C_SUB, 2).move_to(p)
    return VGroup(frame, rows)


def print_page(text, pos, w=None):
    t = T(text, 0.038, INK)
    pg = RoundedRectangle(corner_radius=0.04, width=w or t.width + 0.4, height=t.height + 0.36).set_fill(PAPER, 0.97).set_stroke(width=0)
    return VGroup(pg, t.move_to(pg)).move_to(pos)


def traffic_light(pos, on=None, s=1.0):
    p = np.array(pos, dtype=float)
    frame = RoundedRectangle(corner_radius=0.12, width=0.62 * s, height=1.6 * s).set_fill("#1B2436", 1).set_stroke(C_SUB, 2).move_to(p)
    g = VGroup(frame)
    for i, c in enumerate([C_RED, C_AMBER, C_GREEN]):
        g.add(Circle(radius=0.19 * s).set_fill(c, 0.95 if on in (None, i) else 0.18).set_stroke(width=0).move_to(p + UP * (0.48 - 0.48 * i) * s))
    return g


def fuel_gauge(pos, v, r=0.85, col=C_CTRL):
    p = np.array(pos, dtype=float)
    arc = Arc(radius=r, start_angle=PI, angle=-PI, arc_center=p).set_stroke(C_SUB, 7)
    red = Arc(radius=r, start_angle=PI, angle=-PI * 0.2, arc_center=p).set_stroke(C_RED, 7)
    ang = PI - PI * v
    needle = Line(p, p + P(np.cos(ang), np.sin(ang)) * (r - 0.15)).set_stroke(col, 5)
    return VGroup(arc, red, needle, Dot(p, radius=0.07, color=col))


def beam(apex, to_x, half_h, col=C_AMBER, op=0.22):
    a = np.array(apex, dtype=float)
    return Polygon(a, P(to_x, a[1] + half_h), P(to_x, a[1] - half_h)).set_fill(col, op).set_stroke(width=0)


def mini_receipt(pos, w=2.3):
    """縮小版收據（字不縮）：只留揭曉後的 cache read 那一行。"""
    p = np.array(pos, dtype=float)
    paper = _zig(p, w, 1.35, n=6, amp=0.07)
    t = T("cache read", 0.038, INK).move_to(p + UP * 0.28)
    bar = prog_bar(w - 0.5, 0.2, 0.94, C_CACHE, bg_col="#CBD5E1", pos=p + DOWN * 0.22)
    return VGroup(paper, t, bar)


def fade(m, f=0.25):
    """淡化：等比例降低每個子物件原本的填色與描邊不透明度（不會把透明填色變成可見，避免 set_opacity 的紅色填色）。"""
    for sm in m.family_members_with_points():
        sm.set_fill(opacity=sm.get_fill_opacity() * f)
        sm.set_stroke(opacity=sm.get_stroke_opacity() * f)
    return m
