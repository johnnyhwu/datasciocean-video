"""v010 Always-on Agent：Dark Terminal Editorial × Bento 視覺系統（沿用 v006 v2～v009 元件，加上本片道具）。

v006～v009 元件（照抄，保持全頻道一致）：dark_canvas、chapter_badge、hero_header、bento_card、pill_badge、
terminal_window、num_badge、prog_bar、big_stamp、P、box、fade、mini_icon。
本片道具：alarm（機制角色「小鬧」：鬧鐘造型代理）、timeline24、envelope、incident_cells、handler_gate、inbox_table、
sieve、lock_icon、step_chain、flag、durable_cube、grid100、approval_card、order_card、day_axis、gate、
note_slip、chain_links、folder、cloud、chat_window、door、dial_gauge、castle、shield、id_badge、shredder、kpi_board。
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



def P(x, y, z=0.0):
    return np.array([x, y, 0.0])


def box(w, h, col, fill=None, op=0.95, pos=ORIGIN, r=0.14, sw=2.2):
    return RoundedRectangle(corner_radius=min(r, w / 2, h / 2), width=w, height=h)\
        .set_fill(fill or CARD_BG, op).set_stroke(col, sw).move_to(pos)




# ---------------- v010 概念色（script.json concepts，取自 config/style.json concept_pool） ----------------
C_INBOX = "#7EC8F2"   # 收件匣／事件
C_SLEEP = "#C9A7FF"   # 休眠／沉默
C_STALE = "#FF9F5A"   # 過期／時間差
C_MEM = "#B5E36A"     # 記憶
C_GUARD = "#5FE0C8"   # 防線／權限
PAPER = "#E9EEF6"
INK = "#1F2937"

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


def fade(m, f=0.25):
    """淡化：等比例降低每個子物件原本的填色與描邊不透明度（不會把透明填色變成可見，避免 set_opacity 的紅色填色）。"""
    for sm in m.family_members_with_points():
        sm.set_fill(opacity=sm.get_fill_opacity() * f)
        sm.set_stroke(opacity=sm.get_stroke_opacity() * f)
    return m


# =====================================================================
# 機制角色「小鬧」：鬧鐘造型的常駐代理。它的表情就是機制本身：
#   sleep 閉眼冒 Zzz（休眠＝常態）、awake 睜眼（被事件叫醒做一個 Run）、wide 驚訝、sweat 冒汗（迴圈空燒）、
#   dream 睡著頭上一朵夢雲（Dreaming）、red 紅眼（目標偏移／被攻破）、ghost 半透明分身（競態）。
# =====================================================================
def alarm(pos, s=1.0, mood="awake", col=C_SLEEP, zzz=None, ring=False, nocheck_z=False):
    p = np.array(pos, dtype=float)
    r = 0.55 * s
    body = Circle(radius=r).set_fill("#1B2436", 1).set_stroke(col, 3.2).move_to(p)
    bells = VGroup(*[Circle(radius=0.2 * s).set_fill(col, 0.9).set_stroke(width=0)
                     .move_to(p + P(dx * r, 0.86 * r)) for dx in (-0.62, 0.62)])
    legs = VGroup(*[Line(p + P(dx * r, -0.86 * r), p + P(dx * 1.25 * r, -1.12 * r)).set_stroke(col, 3.2) for dx in (-0.55, 0.55)])
    face = Circle(radius=r * 0.8).set_fill("#0B1020", 1).set_stroke(width=0).move_to(p)
    hand = Line(p, p + P(0.0, 0.42 * r)).set_stroke(C_SUB, 2.4)
    hand2 = Line(p, p + P(0.3 * r, -0.1 * r)).set_stroke(C_SUB, 2.4)
    ec = [p + P(-0.3 * r, 0.12 * r), p + P(0.3 * r, 0.12 * r)]
    eye_col = C_RED if mood == "red" else C_WHITE
    eyes = VGroup()
    for c in ec:
        if mood in ("sleep", "dream"):
            eyes.add(ArcBetweenPoints(c + P(-0.11 * s, 0.02 * s), c + P(0.11 * s, 0.02 * s), angle=PI * 0.6).set_stroke(eye_col, 4.5))
        else:
            rr = 0.1 if mood in ("wide", "red") else 0.075
            eyes.add(Dot(c, radius=rr * s, color=eye_col))
    g = VGroup(legs, bells, body, face, hand, hand2, eyes)
    if mood == "sweat":
        for i in range(2):
            g.add(Ellipse(width=0.12 * s, height=0.2 * s).set_fill(C_INBOX, 0.95).set_stroke(width=0)
                  .move_to(p + P((0.72 + 0.17 * i) * r * 1.4, (0.55 - 0.35 * i) * r)))
    if ring:
        for sgn in (-1, 1):
            for k_ in (0, 1):
                g.add(Arc(radius=(0.95 + 0.18 * k_) * r, start_angle=(PI / 2 - 0.55) if sgn > 0 else (PI / 2 + 0.2),
                          angle=0.35).set_stroke(C_AMBER, 3).move_to(p + P(sgn * (0.18 + 0.1 * k_) * r, 0.75 * r)))
    if zzz or (zzz is None and mood == "sleep"):
        z = VGroup(*[B("Z", 0.038 + 0.004 * i, C_SLEEP) for i in range(3)])
        for i, zz in enumerate(z):
            zz.move_to(p + P(0.95 * r + 0.28 * i, 0.75 * r + 0.3 * i))
        g.add(z)
    if mood == "ghost":
        fade(g, 0.4)
    g.is_alarm = True
    return g


def timeline24(pos, w=10.4, h=0.55, runs=(), lit_runs=True, sleep_on=True):
    """24 小時時間軸：底色紫（睡），runs＝[(t0,t1)] 以小時計的亮條（醒著做一個 Run）。"""
    p = np.array(pos, dtype=float)
    base = RoundedRectangle(corner_radius=0.12, width=w, height=h).set_fill(C_SLEEP if sleep_on else CARD_BG2, 0.32 if sleep_on else 1)\
        .set_stroke(C_SLEEP if sleep_on else C_DIM, 2).move_to(p)
    g = VGroup(base)
    x0 = p[0] - w / 2
    for t0, t1 in runs:
        bw = max(0.07, (t1 - t0) / 24 * w)
        g.add(Rectangle(width=bw, height=h * 1.35).set_fill(C_AMBER if lit_runs else C_SUB, 0.95).set_stroke(width=0)
              .move_to(P(x0 + (t0 + t1) / 2 / 24 * w, p[1])))
    for hr, lab in ((0, "0 時"), (12, "12 時"), (24, "24 時")):
        g.add(T(lab, 0.038, C_SUB).move_to(P(x0 + hr / 24 * w, p[1] - h / 2 - 0.3)))
    return g


def envelope(pos, col=C_INBOX, s=1.0, op=1.0):
    p = np.array(pos, dtype=float)
    w, h = 0.62 * s, 0.42 * s
    rect = Rectangle(width=w, height=h).set_fill(CARD_BG2, op).set_stroke(col, 2.4, op).move_to(p)
    flap = VMobject().set_points_as_corners([p + P(-w / 2, h / 2), p + P(0, -0.02 * s), p + P(w / 2, h / 2)]).set_stroke(col, 2.4, op)
    return VGroup(rect, flap)


def src_badge(kind, pos, col=C_WHITE, s=1.0):
    """來源圖示：slack（#）、github（八角＋GH）、user（人）、mail、timer、phone、web、cal。"""
    p = np.array(pos, dtype=float)
    if kind == "slack":
        bx = RoundedRectangle(corner_radius=0.1, width=0.62 * s, height=0.62 * s).set_stroke(col, 2.4).move_to(p)
        return VGroup(bx, B("#", 0.046, col).move_to(p))
    if kind == "github":
        oc = Circle(radius=0.42 * s).set_stroke(col, 2.4).move_to(p)
        return VGroup(oc, B("GH", 0.038, col).move_to(p))
    if kind == "user":
        return mini_icon("person", p, col, s)
    if kind == "mail":
        return envelope(p, col, s)
    if kind == "timer":
        c = Circle(radius=0.3 * s).set_stroke(col, 2.6).move_to(p)
        return VGroup(c, Line(p, p + UP * 0.2 * s).set_stroke(col, 2.6), Line(p, p + RIGHT * 0.14 * s).set_stroke(col, 2.6),
                      Line(p + P(-0.08, 0.36) * s, p + P(0.08, 0.36) * s).set_stroke(col, 3))
    if kind == "cal":
        bx = RoundedRectangle(corner_radius=0.06, width=0.6 * s, height=0.56 * s).set_stroke(col, 2.4).move_to(p)
        top = Rectangle(width=0.6 * s, height=0.14 * s).set_fill(col, 0.8).set_stroke(width=0).move_to(bx.get_top() + DOWN * 0.07 * s)
        return VGroup(bx, top)
    if kind == "phone":
        return VGroup(RoundedRectangle(corner_radius=0.08, width=0.34 * s, height=0.6 * s).set_stroke(col, 2.4).move_to(p),
                      Dot(p + DOWN * 0.2 * s, radius=0.035 * s, color=col))
    if kind == "web":
        c = Circle(radius=0.3 * s).set_stroke(col, 2.4).move_to(p)
        return VGroup(c, Ellipse(width=0.26 * s, height=0.6 * s).set_stroke(col, 1.8).move_to(p),
                      Line(p + LEFT * 0.3 * s, p + RIGHT * 0.3 * s).set_stroke(col, 1.8))
    raise ValueError(kind)


def check(pos, col=C_GREEN, s=1.0):
    p = np.array(pos, dtype=float)
    m = VMobject().set_points_as_corners([p + P(-0.16, 0) * s, p + P(-0.04, -0.13) * s, p + P(0.2, 0.17) * s]).set_stroke(col, 5)
    m.set_z_index(2)
    return m


def cross(pos, col=C_RED, s=1.0):
    p = np.array(pos, dtype=float)
    g = VGroup(Line(p + P(-0.15, 0.15) * s, p + P(0.15, -0.15) * s), Line(p + P(-0.15, -0.15) * s, p + P(0.15, 0.15) * s)).set_stroke(col, 5)
    g.set_z_index(2)
    g.cross_ok = True
    for x in g:
        x.cross_ok = True
    return g


INCIDENTS = [("重送", "一直重送"), ("掉單", "當機掉單"), ("競態", "競態條件"), ("雜訊", "雜訊燒 token")]


def incident_cells(pos, lit=0, checks=(), w=3.0, h=0.62, compact=False):
    """四格事故欄：lit＝點亮到第幾格；checks＝已被收件匣解掉的格。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i, (short, full) in enumerate(INCIDENTS):
        y = p[1] + (1.5 - i) * (h + 0.18)
        on = i < lit
        cell = RoundedRectangle(corner_radius=0.1, width=w, height=h).set_fill(C_RED_BG if on and i not in checks else CARD_BG2, 1)\
            .set_stroke(C_RED if on and i not in checks else (C_GREEN if i in checks else C_DIM), 2).move_to(P(p[0], y))
        nb = B(str(i + 1), 0.038, C_RED if on else C_DIM).move_to(cell.get_left() + RIGHT * 0.3)
        lab = B(short if compact else full, 0.038, C_WHITE if on else C_DIM).next_to(nb, RIGHT, buff=0.22)
        row = VGroup(cell, nb, lab)
        if i in checks:
            row.add(check(cell.get_right() + LEFT * 0.35))
        g.add(row)
    return g


def lock_icon(pos, col=C_GUARD, s=1.0):
    p = np.array(pos, dtype=float)
    body = RoundedRectangle(corner_radius=0.06, width=0.5 * s, height=0.4 * s).set_fill(col, 0.85).set_stroke(width=0).move_to(p + DOWN * 0.08 * s)
    shackle = Arc(radius=0.17 * s, start_angle=0, angle=PI).set_stroke(col, 4).move_to(p + UP * 0.2 * s)
    return VGroup(shackle, body)


def handler_gate(pos, ok=False, col=C_INBOX):
    """HTTP 處理器（收件匣門口）：一道門框，ok＝亮出綠色 200 OK。"""
    p = np.array(pos, dtype=float)
    frame = RoundedRectangle(corner_radius=0.12, width=1.85, height=1.9).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(p)
    g = VGroup(frame, B("處理器", 0.038, col).move_to(p + UP * 0.6))
    if not ok:
        g.add(Line(p + P(-0.45, 0.25), p + P(-0.45, -0.75)).set_stroke(col, 2), Line(p + P(0.45, 0.25), p + P(0.45, -0.75)).set_stroke(col, 2))
    if ok:
        ok_ = pill_badge("200 OK", C_GREEN, 0.25, 0.038, C_WHITE, p + DOWN * 0.25)
        ok_[0].stretch_to_fit_width(min(ok_[0].width, max(ok_[1].width + 0.24, 1.45)))
        g.add(ok_)
    return g


def inbox_table(pos, rows=(), w=3.2, title="資料表", col=C_INBOX, min_rows=4):
    """收件匣資料表：rows＝[(文字, 狀態色)]。"""
    p = np.array(pos, dtype=float)
    n = max(min_rows, len(rows))
    rh = 0.42
    h = 0.62 + n * rh
    frame = RoundedRectangle(corner_radius=0.14, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(p)
    g = VGroup(frame, B(title, 0.038, col).move_to(frame.get_top() + DOWN * 0.3))
    for i in range(n):
        y = frame.get_top()[1] - 0.62 - (i + 0.5) * rh
        g.add(Line(P(p[0] - w / 2 + 0.2, y - rh / 2), P(p[0] + w / 2 - 0.2, y - rh / 2)).set_stroke(C_DIM, 1.2))
        if i < len(rows):
            txt, c = rows[i]
            g.add(Text(txt, font=MONO, font_size=18, color=c).move_to(P(p[0], y)))
    return g


def sieve(pos, col=C_INBOX, s=1.0):
    """小模型分流：漏斗形篩子＋「小模型」。"""
    p = np.array(pos, dtype=float)
    fun = Polygon(p + P(-0.6, 0.35) * s, p + P(0.6, 0.35) * s, p + P(0.15, -0.3) * s, p + P(-0.15, -0.3) * s)\
        .set_fill(col, 0.18).set_stroke(col, 2.4)
    holes = VGroup(*[Dot(p + P(dx, 0.12) * s, radius=0.035 * s, color=col) for dx in (-0.3, -0.1, 0.1, 0.3)])
    return VGroup(fun, holes)


def basket(pos, label="之後批次掃", col=C_SUB):
    p = np.array(pos, dtype=float)
    b = Polygon(p + P(-0.55, 0.25), p + P(0.55, 0.25), p + P(0.42, -0.25), p + P(-0.42, -0.25)).set_fill(CARD_BG2, 1).set_stroke(col, 2)
    return VGroup(b, T(label, 0.038, col).next_to(b, DOWN, buff=0.14))


def funnel(pos, w=3.0, h=1.4, col=C_INBOX):
    p = np.array(pos, dtype=float)
    return Polygon(p + P(-w / 2, h / 2), p + P(w / 2, h / 2), p + P(0.25, -h / 2), p + P(-0.25, -h / 2))\
        .set_fill(col, 0.14).set_stroke(col, 2.6)


def flag(pos, col=C_GREEN, s=1.0):
    p = np.array(pos, dtype=float)
    pole = Line(p, p + UP * 0.5 * s).set_stroke(C_WHITE, 2)
    fl = Polygon(p + UP * 0.5 * s, p + P(0.3, 0.4) * s, p + UP * 0.3 * s).set_fill(col, 0.95).set_stroke(width=0)
    return VGroup(pole, fl)


def step_chain(pos, labels, done=0, flags_n=0, skip=0, cur=None, w=1.9, gap=0.35):
    """Step 方塊列：done＝已完成數；flags_n＝插了檢查點的數；skip＝重播時直接跳過（讀快取）的數；cur＝正在做的那格。"""
    p = np.array(pos, dtype=float)
    n = len(labels)
    total = n * w + (n - 1) * gap
    g = VGroup()
    for i, lab in enumerate(labels):
        x = p[0] - total / 2 + w / 2 + i * (w + gap)
        on = i < done or i == cur
        col = C_GREEN if i < skip else (C_INBOX if on else C_DIM)
        bx = RoundedRectangle(corner_radius=0.12, width=w, height=0.9).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(P(x, p[1]))
        cell = VGroup(bx, B(lab, 0.038, C_WHITE if on or i < skip else C_DIM).move_to(bx))
        if i < flags_n:
            cell.add(flag(P(x - 0.15, p[1] + 0.5), C_GREEN))
        if i < skip:
            cell.add(pill_badge("讀快取", C_GREEN, 0.2, 0.038, C_WHITE, P(x, p[1] - 0.8)))
        g.add(cell)
        if i < n - 1:
            g.add(Arrow(P(x + w / 2 + 0.02, p[1]), P(x + w / 2 + gap - 0.02, p[1]), buff=0, stroke_width=3,
                        max_tip_length_to_length_ratio=0.5).set_color(C_DIM))
    return g


def container_box(pos, w, h, label, col=C_SUB, crushed=False):
    p = np.array(pos, dtype=float)
    if crushed:
        bx = Polygon(p + P(-w / 2, -h / 2), p + P(w / 2, -h / 2), p + P(w / 2 - 0.3, -h / 2 + 0.5), p + P(-w / 2 + 0.4, -h / 2 + 0.35))\
            .set_fill("#1B2436", 1).set_stroke(C_DIM, 2)
        return VGroup(bx)
    bx = DashedVMobject(RoundedRectangle(corner_radius=0.16, width=w, height=h), num_dashes=40).set_stroke(col, 2).move_to(p)
    lab = T(label, 0.038, col)
    lab.next_to(bx, UP, buff=0.18, aligned_edge=LEFT).shift(RIGHT * 0.1)
    return VGroup(bx, lab)


def durable_cube(pos, s=1.0, lit=True, col=C_SLEEP, inner=None):
    p = np.array(pos, dtype=float)
    w = 1.6 * s
    front = Square(w).set_fill("#1B2436", 1).set_stroke(col if lit else C_DIM, 3).move_to(p)
    off = P(0.35, 0.3) * s
    top = Polygon(front.get_corner(UL), front.get_corner(UR), front.get_corner(UR) + off, front.get_corner(UL) + off)\
        .set_fill(col if lit else C_DIM, 0.35).set_stroke(col if lit else C_DIM, 2)
    side = Polygon(front.get_corner(UR), front.get_corner(DR), front.get_corner(DR) + off, front.get_corner(UR) + off)\
        .set_fill(col if lit else C_DIM, 0.2).set_stroke(col if lit else C_DIM, 2)
    g = VGroup(side, top, front)
    if inner is not None:
        g.add(inner)
    return g


def db_cyl(pos, col=C_INBOX, s=1.0, label=None):
    p = np.array(pos, dtype=float)
    w, h = 0.7 * s, 0.75 * s
    body = Rectangle(width=w, height=h).set_fill(col, 0.25).set_stroke(width=0).move_to(p)
    top = Ellipse(width=w, height=0.24 * s).set_fill(col, 0.6).set_stroke(col, 2).move_to(p + UP * h / 2)
    bot = Arc(radius=1, start_angle=PI, angle=PI).stretch_to_fit_width(w).stretch_to_fit_height(0.12 * s).set_stroke(col, 2)\
        .move_to(p + DOWN * h / 2 + DOWN * 0.06 * s)
    sides = VGroup(Line(p + P(-w / 2, h / 2), p + P(-w / 2, -h / 2)), Line(p + P(w / 2, h / 2), p + P(w / 2, -h / 2))).set_stroke(col, 2)
    g = VGroup(body, sides, bot, top)
    if label:
        g.add(T(label, 0.038, col).next_to(g, DOWN, buff=0.14))
    return g


def grid100(pos, lit=(), cell_=0.26, gap=0.07, col=C_AMBER):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(100):
        r, c = divmod(i, 10)
        on = i in lit
        g.add(Square(cell_).set_fill(col if on else C_SLEEP, 0.95 if on else 0.18).set_stroke(col if on else C_SLEEP, 1.2, 0.9 if on else 0.35)
              .move_to(p + P((c - 4.5) * (cell_ + gap), (4.5 - r) * (cell_ + gap))))
    return g


def approval_card(pos, lines=("退款", "paid・v3"), state="open", w=2.6):
    """審批卡：state＝open｜pressed｜cracked｜void｜dim。"""
    p = np.array(pos, dtype=float)
    h = 2.25
    edge = {"open": C_STALE, "pressed": C_GREEN, "cracked": C_RED, "void": C_DIM, "dim": C_DIM}[state]
    bx = RoundedRectangle(corner_radius=0.16, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(edge, 2.6).move_to(p)
    g = VGroup(bx, B("審批卡", 0.038, C_SUB).move_to(p + UP * 0.78))
    if state != "void":
        g.add(B(lines[0], 0.042, C_WHITE).move_to(p + UP * 0.3))
        if lines[1]:
            g.add(T(lines[1], 0.038, C_STALE).move_to(p + DOWN * 0.13))
    btn_c = C_GREEN if state in ("open", "pressed", "cracked") else C_DIM
    btn = RoundedRectangle(corner_radius=0.12, width=1.3, height=0.4).set_fill(btn_c, 0.5 if state == "pressed" else 0.2).set_stroke(btn_c, 2)\
        .move_to(p + DOWN * 0.7)
    g.add(btn, B("同意", 0.038, C_WHITE if state != "void" else C_DIM).move_to(btn))
    if state == "cracked":
        cr = VMobject().set_points_as_corners([p + P(-0.75, -0.08), p + P(-0.3, -0.2), p + P(0.1, -0.06), p + P(0.45, -0.2), p + P(0.8, -0.1)])\
            .set_stroke(C_RED, 4)
        cr.set_z_index(2)
        cr.cross_ok = True
        g.add(cr)
    if state == "void":
        g.add(big_stamp("VOID", C_SUB, p + UP * 0.05, -10, 0.044))
    return g


def order_card(pos, status="paid", ver="v3", w=2.9, col=None):
    p = np.array(pos, dtype=float)
    c = col or (C_GREEN if status == "paid" else C_STALE)
    bx = RoundedRectangle(corner_radius=0.16, width=w, height=1.5).set_fill(CARD_BG2, 1).set_stroke(c, 2.6).move_to(p)
    st = Text(status, font=MONO, font_size=24, color=c)
    vv = B(ver, 0.046, c)
    row = VGroup(st, vv).arrange(RIGHT, buff=0.25).move_to(p + DOWN * 0.15)
    if row.width > w - 0.6:
        row.scale_to_fit_width(w - 0.6)
    return VGroup(bx, B("訂單", 0.038, C_SUB).move_to(p + UP * 0.42), row)


def day_axis(pos, w=11.0, days=(1, 2, 3, 4), lit=(), marks=None):
    p = np.array(pos, dtype=float)
    ln = Line(P(p[0] - w / 2, p[1]), P(p[0] + w / 2, p[1])).set_stroke(C_SUB, 2.4)
    ln.dots_ok = True
    g = VGroup(ln)
    n = len(days)
    for i, d in enumerate(days):
        x = p[0] - w / 2 + (i + 0.5) * w / n
        on = d in lit
        g.add(Dot(P(x, p[1]), radius=0.08, color=C_STALE if on else C_DIM))
        g.add(B(f"Day {d}", 0.040, C_WHITE if on else C_DIM).move_to(P(x, p[1] - 0.36)))
    return g


def day_x(pos, w, i, n=4):
    return pos[0] - w / 2 + (i + 0.5) * w / n


def gate(pos, num, label, lit=False, h=1.5, col=C_GUARD):
    """關卡：一根柱子＋一支橫在路上的條紋欄杆（像停車場柵欄）。"""
    p = np.array(pos, dtype=float)
    c = col if lit else C_DIM
    post = RoundedRectangle(corner_radius=0.06, width=0.18, height=h).set_fill(c, 0.9).set_stroke(width=0).move_to(p + RIGHT * 0.3)
    arm = VGroup(*[Rectangle(width=0.25, height=0.2).set_fill(c if i % 2 == 0 else "#1B2436", 1).set_stroke(width=0)
                   .move_to(p + P(-0.45 + 0.25 * (i + 0.5), 0.15)) for i in range(3)])
    arm.add(Rectangle(width=0.75, height=0.2).set_fill(opacity=0).set_stroke(c, 2).move_to(p + P(-0.075, 0.15)))
    base = Line(p + P(-0.5, -h / 2), p + P(0.45, -h / 2)).set_stroke(c, 3)
    nb = num_badge(num, c, p + UP * (h / 2 + 0.36))
    lab = B(label, 0.038, C_WHITE if lit else C_DIM).move_to(p + DOWN * (h / 2 + 0.32))
    g = VGroup(post, arm, base, nb, lab)
    if not lit:
        fade(g, 0.55)
    return g


def note_slip(text, pos, col=C_MEM, grey=False, w=None, stamp=None):
    p = np.array(pos, dtype=float)
    t = B(text, 0.040, INK if not grey else "#6B7280")
    ww = w or t.width + 0.5
    paper = RoundedRectangle(corner_radius=0.06, width=ww, height=0.72).set_fill(PAPER if not grey else "#9CA3AF", 0.97).set_stroke(col if not grey else C_DIM, 3).move_to(p)
    g = VGroup(paper, t.move_to(p))
    if stamp:
        g.add(big_stamp(stamp, C_STALE, p + P(ww / 2 - 0.2, 0.42), -10, 0.038))
    return g


def chain_links(a, b, n=4, col=C_MEM):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    g = VGroup()
    for i in range(n):
        q = a + (b - a) * (i + 0.5) / n
        e = Ellipse(width=0.34, height=0.2).set_stroke(col, 3).move_to(q)
        e.rotate(np.arctan2(*(b - a)[[1, 0]]) + (PI / 2 if i % 2 else 0))
        g.add(e)
    return g


def folder(pos, w=3.4, h=2.6, label="記憶", col=C_MEM):
    p = np.array(pos, dtype=float)
    t = B(label, 0.038, C_WHITE)
    tw = min(w - 0.2, t.width + 0.45)
    tab = RoundedRectangle(corner_radius=0.08, width=tw, height=0.4).set_fill(col, 0.35).set_stroke(col, 2)\
        .move_to(p + P(-w / 2 + tw / 2 + 0.1, h / 2 + 0.12))
    body = RoundedRectangle(corner_radius=0.14, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(p)
    return VGroup(tab, body, t.move_to(tab))


def file_chip(text, pos, col=C_MEM, pinned=False, op=1.0):
    p = np.array(pos, dtype=float)
    t = Text(text, font=MONO, font_size=18, color=C_WHITE)
    bx = RoundedRectangle(corner_radius=0.08, width=t.width + 0.4, height=0.42).set_fill(col, 0.18).set_stroke(col, 2).move_to(p)
    g = VGroup(bx, t.move_to(p))
    if pinned:
        g.add(Dot(bx.get_corner(UL) + P(0.08, -0.06), radius=0.07, color=C_RED))
    if op < 1:
        fade(g, op)
    return g


def cloud(pos, w=4.2, h=2.2, col=C_SLEEP):
    p = np.array(pos, dtype=float)
    blobs = VGroup(*[Ellipse(width=w * fx, height=h * fy).move_to(p + P(dx * w, dy * h))
                     for fx, fy, dx, dy in [(0.55, 0.7, -0.2, 0), (0.55, 0.75, 0.2, 0.02), (0.45, 0.6, 0, 0.18), (0.7, 0.55, 0, -0.12)]])
    u = blobs[0]
    for b_ in blobs[1:]:
        u = Union(u, b_)
    return u.set_fill(C_SLEEP_BG, 0.95).set_stroke(col, 2.4)


C_SLEEP_BG = "#1E1733"


def chat_window(pos, w=6.4, h=3.6, title="#engineering", col=C_SLEEP):
    p = np.array(pos, dtype=float)
    bx = RoundedRectangle(corner_radius=0.16, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(col, 2.4).move_to(p)
    bar = Line(bx.get_corner(UL) + P(0.2, -0.55), bx.get_corner(UR) + P(-0.2, -0.55)).set_stroke(C_DIM, 1.5)
    return VGroup(bx, bar, Text(title, font=MONO, font_size=22, color=col).move_to(bx.get_corner(UL) + P(0.3, -0.28), aligned_edge=LEFT))


def chat_bubble(text, pos, col=C_SUB, frac=0.038, w=None):
    p = np.array(pos, dtype=float)
    t = T(text, frac, C_WHITE)
    bx = RoundedRectangle(corner_radius=0.16, width=(w or t.width + 0.4), height=t.height + 0.3).set_fill(col, 0.18).set_stroke(col, 2).move_to(p)
    return VGroup(bx, t.move_to(p))


def door(pos, label, icon=None, col=C_SLEEP, lit=False, gold=False):
    p = np.array(pos, dtype=float)
    c = C_AMBER if gold else (col if lit else C_DIM)
    fr = RoundedRectangle(corner_radius=0.14, width=2.35, height=2.3).set_fill(CARD_BG2, 1).set_stroke(c, 4 if gold else 2.6).move_to(p)
    g = VGroup(fr, B(label, 0.040, C_WHITE if lit or gold else C_DIM).move_to(p + DOWN * 0.75))
    if icon is not None:
        g.add(icon.move_to(p + UP * 0.25))
    if not (lit or gold):
        fade(g, 0.5)
    return g


def zipper_mouth(pos, col=C_SLEEP, s=1.0):
    """靜音：一個對話泡泡，被一條斜線劃掉（成片審：原本的拉鍊看不出來）。"""
    p = np.array(pos, dtype=float)
    bub = RoundedRectangle(corner_radius=0.18, width=0.9 * s, height=0.6 * s).set_fill(col, 0.15).set_stroke(col, 3).move_to(p + UP * 0.06 * s)
    tail = Polygon(p + P(-0.22, -0.24) * s, p + P(-0.02, -0.24) * s, p + P(-0.3, -0.42) * s).set_fill(col, 0.15).set_stroke(col, 3)
    dots = VGroup(*[Dot(p + P(x, 0.06) * s, radius=0.045 * s, color=col) for x in (-0.22, 0, 0.22)])
    slash = Line(p + P(-0.55, -0.4) * s, p + P(0.55, 0.45) * s).set_stroke(C_RED, 4)
    slash.cross_ok = True
    return VGroup(bub, tail, dots, slash)


def _old_zipper(pos, col=C_SLEEP, s=1.0):
    p = np.array(pos, dtype=float)
    ln = Line(p + LEFT * 0.4 * s, p + RIGHT * 0.4 * s).set_stroke(col, 4)
    teeth = VGroup(*[Line(p + P(x, -0.07) * s, p + P(x, 0.07) * s).set_stroke(col, 3) for x in np.linspace(-0.3, 0.3, 5)])
    return VGroup(ln, teeth)


def dial_gauge(pos, v, label, col=C_SLEEP, r=0.75):
    """半圓儀表：v∈[0,1]。"""
    p = np.array(pos, dtype=float)
    arc = Arc(radius=r, start_angle=0, angle=PI, arc_center=p).set_stroke(C_DIM, 6)
    val = Arc(radius=r, start_angle=PI, angle=-PI * v, arc_center=p).set_stroke(col, 7)
    ang = PI - PI * v
    needle = Line(p, p + r * 0.85 * np.array([np.cos(ang), np.sin(ang), 0])).set_stroke(C_WHITE, 3)
    return VGroup(arc, val, needle, Dot(p, radius=0.06, color=C_WHITE), B(label, 0.038, col).move_to(p + DOWN * 0.32))


def castle(pos, w=6.0, h=3.4, col=C_SUB):
    p = np.array(pos, dtype=float)
    wall = RoundedRectangle(corner_radius=0.1, width=w, height=h).set_stroke(col, 5).set_fill(CARD_BG2, 0.6).move_to(p)
    g = VGroup(wall)
    for x in np.linspace(-w / 2, w / 2, 9):
        g.add(Square(0.24).set_fill(col, 1).set_stroke(width=0).move_to(P(p[0] + x, p[1] + h / 2 + 0.12)))
    return g


def shield(pos, num, col=C_GUARD, s=1.0, lit=True):
    p = np.array(pos, dtype=float)
    c = col if lit else C_DIM
    sh = Polygon(p + P(-0.36, 0.4) * s, p + P(0.36, 0.4) * s, p + P(0.36, 0.0) * s, p + P(0, -0.42) * s, p + P(-0.36, 0.0) * s)\
        .set_fill(c, 0.3).set_stroke(c, 3)
    return VGroup(sh, B(num, 0.040, C_WHITE if lit else C_DIM).move_to(p + UP * 0.05 * s))


def key_icon(pos, col=C_AMBER, s=1.0):
    p = np.array(pos, dtype=float)
    ring = Circle(radius=0.15 * s).set_stroke(col, 3).move_to(p + LEFT * 0.25 * s)
    shaft = Line(p + LEFT * 0.1 * s, p + RIGHT * 0.35 * s).set_stroke(col, 3)
    teeth = VGroup(Line(p + RIGHT * 0.2 * s, p + P(0.2, -0.12) * s), Line(p + RIGHT * 0.32 * s, p + P(0.32, -0.12) * s)).set_stroke(col, 3)
    return VGroup(ring, shaft, teeth)


def id_badge(pos, col=C_GUARD, grey=False):
    p = np.array(pos, dtype=float)
    c = C_DIM if grey else col
    card = RoundedRectangle(corner_radius=0.08, width=0.9, height=0.6).set_fill(c, 0.2).set_stroke(c, 2.4).move_to(p)
    return VGroup(card, Circle(radius=0.11).set_stroke(c, 2).move_to(p + LEFT * 0.22),
                  Line(p + P(0.02, 0.08), p + P(0.32, 0.08)).set_stroke(c, 2), Line(p + P(0.02, -0.08), p + P(0.26, -0.08)).set_stroke(c, 2))


def shredder(pos, col=C_SUB):
    p = np.array(pos, dtype=float)
    top = RoundedRectangle(corner_radius=0.1, width=1.6, height=0.55).set_fill("#1B2436", 1).set_stroke(col, 2.4).move_to(p)
    strips = VGroup(*[Line(p + P(x, -0.3), p + P(x + 0.04, -0.85)).set_stroke(C_INBOX, 3) for x in np.linspace(-0.5, 0.5, 7)])
    return VGroup(strips, top, T("碎紙機", 0.038, col).move_to(p))


def kpi_board(pos, text="Bug：0 ✓", col=C_GREEN):
    p = np.array(pos, dtype=float)
    t = B(text, 0.050, col)
    bx = RoundedRectangle(corner_radius=0.14, width=t.width + 0.7, height=1.25).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(p)
    return VGroup(bx, T("KPI 看板", 0.038, C_SUB).move_to(p + UP * 0.33), t.move_to(p + DOWN * 0.15))


def roller(pos, col=C_SUB, s=1.0):
    p = np.array(pos, dtype=float)
    cab = RoundedRectangle(corner_radius=0.08, width=0.9 * s, height=0.6 * s).set_fill("#1B2436", 1).set_stroke(col, 2.4).move_to(p + P(0.35, 0.25) * s)
    drum = Circle(radius=0.35 * s).set_fill("#1B2436", 1).set_stroke(col, 3).move_to(p + P(-0.45, -0.1) * s)
    wheel = Circle(radius=0.2 * s).set_stroke(col, 3).move_to(p + P(0.55, -0.25) * s)
    return VGroup(cab, drum, wheel)


def knob(pos, v, col=C_SLEEP, r=0.55, label="主動程度"):
    p = np.array(pos, dtype=float)
    base = Circle(radius=r).set_fill("#1B2436", 1).set_stroke(col, 3).move_to(p)
    ang = PI * 1.25 - 1.5 * PI * v
    ptr = Line(p, p + r * 0.8 * np.array([np.cos(ang), np.sin(ang), 0])).set_stroke(C_WHITE, 4)
    ticks = VGroup(*[Line(p + (r + 0.08) * np.array([np.cos(a), np.sin(a), 0]), p + (r + 0.2) * np.array([np.cos(a), np.sin(a), 0]))
                     .set_stroke(col if (PI * 1.25 - a) / (1.5 * PI) <= v + 1e-6 else C_DIM, 3)
                     for a in np.linspace(PI * 1.25, -PI * 0.25, 7)])
    return VGroup(base, ticks, ptr, T(label, 0.038, C_SUB).move_to(p + DOWN * (r + 0.45)))


def thumb_up(pos, col=C_GREEN):
    p = np.array(pos, dtype=float)
    return VGroup(Circle(radius=0.26).set_fill(col, 0.2).set_stroke(col, 2).move_to(p), B("讚", 0.038, col).move_to(p))


def caption(text, pos, col=C_WHITE, frac=0.040):
    return B(text, frac, col).move_to(pos)


def lbl(text, pos, col=C_SUB, bold=False):
    return (B if bold else T)(text, 0.040, col).move_to(pos)


def mini_approval(pos, void=False, text="已同意"):
    p = np.array(pos, dtype=float)
    c = C_DIM if void else C_STALE
    t = B("VOID" if void else text, 0.040, C_SUB if void else C_WHITE).move_to(p)
    bx = RoundedRectangle(corner_radius=0.1, width=max(1.15, t.width + 0.42), height=0.75).set_fill(CARD_BG2, 1).set_stroke(c, 2.4).move_to(p)
    return VGroup(bx, t)
