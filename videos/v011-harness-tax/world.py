"""v011 Harness Tax：Dark Terminal Editorial × Bento 視覺系統（沿用 v006 v2～v010 元件，加上本片道具）。

v006～v010 元件（照抄，保持全頻道一致）：dark_canvas、chapter_badge、hero_header、bento_card、pill_badge、
terminal_window、num_badge、prog_bar、big_stamp、P、box、fade、mini_icon、check、cross。
本片道具：crab（機制角色「小寄」：寄居蟹，蟹身＝模型、殼＝Harness）、shell_icon、scroll、dot_board、hbar、vbar、
weigh_station、receipt、token_strip、tool_wall、coin_stack、scissors、stopwatch、toggle、lock_icon、compactor、
summary_card、terminal_spin、server_box、broom、rule_card、note_slip、person_icon、file_doc。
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



# ---------------- v011 概念色（script.json concepts，取自 config/style.json concept_pool） ----------------
C_MODEL = "#B5E36A"    # 模型（蟹身）
C_HARN = "#7EC8F2"     # Harness（殼）
C_PREFIX = "#C9A7FF"   # 前綴：指令＋工具定義
C_HIST = "#FF9F5A"     # 累積上下文（紙卷）
C_SUB_A = "#FF8FB1"    # Subagent（小蟹）
C_BASIC = "#5FE0C8"    # 系統基本功（功能色，非概念）
PAPER = "#E9EEF6"
SHELL_FILL = "#13243A"
BODY_FILL = "#1B2436"


def lbl(text, pos, col=C_SUB, bold=False, frac=0.040):
    return (B if bold else T)(text, frac, col).move_to(pos)


def big(text, pos, col=C_WHITE, frac=0.065):
    return B(text, frac, col).move_to(pos)


def card(w, h, pos, col=CARD_STROKE, op=0.95, sw=2.4):
    return bento_card(w, h, stroke=col, pos=pos, fill_op=op, stroke_w=sw)


def titled_card(w, h, pos, title, col=C_WHITE, stroke=CARD_STROKE, frac=0.040):
    """卡片＋左上角標題（標題離框 ≥ 0.3）。"""
    p = np.array(pos, dtype=float)
    c = card(w, h, p, stroke)
    t = B(title, frac, col)
    t.move_to(P(p[0] - w / 2 + 0.32 + t.width / 2, p[1] + h / 2 - 0.3 - t.height / 2))
    return VGroup(c, t)


# =====================================================================
# 機制角色「小寄」：寄居蟹。蟹身＝模型（萊姆綠），背上的殼＝Harness（藍）。殼越大越喘。
#   shell: None／"pi"（小殼，4 個小工具）／"codex"（中殼）／"cc"（大殼，塞滿零件）／"generic"
#   mood: neutral／happy／sweat（冒汗）／wow（驚訝）／tired（瞇眼）
# =====================================================================
SHELL_R = {"pi": 0.36, "codex": 0.6, "cc": 0.86, "generic": 0.62}
SHELL_TOOLS = {"pi": 4, "codex": 6, "cc": 10, "generic": 0}


def shell_icon(kind, pos, s=1.0, col=C_HARN, op=1.0):
    p = np.array(pos, dtype=float)
    R = SHELL_R[kind] * s
    disc = Circle(radius=R).set_fill(SHELL_FILL, op).set_stroke(col, 3.2 * min(1.0, 0.6 + s * 0.4), op).move_to(p)
    sp = ParametricFunction(lambda t: p + R * 0.78 * (1 - t / (3.4 * PI)) * np.array([np.cos(t), np.sin(t), 0]),
                            t_range=[0, 3.0 * PI]).set_stroke(col, 2.2, 0.55 * op)
    sp.nocheck = True
    g = VGroup(disc, sp)
    n = SHELL_TOOLS[kind]
    if n:
        tw = min(0.2, 0.12 + 0.06 * s) * (1.0 if kind != "pi" else 0.9)
        for i in range(n):
            a = PI * (0.92 - 0.84 * i / max(1, n - 1))
            c = p + (R + tw * 0.35) * np.array([np.cos(a), np.sin(a), 0])
            tile = Square(side_length=tw).set_fill([C_PREFIX, C_HARN, C_SUB, C_PREFIX][i % 4], 0.95 * op)\
                .set_stroke(DARK_BG, 1.5, op).move_to(c).rotate(a - PI / 2)
            g.add(tile)
    return g


def crab(pos, s=1.0, mood="neutral", shell=None, col=C_MODEL, label=None, op=1.0):
    p = np.array(pos, dtype=float)
    g = VGroup()
    if shell:
        R = SHELL_R[shell] * s
        g.add(shell_icon(shell, p + P(0.28 * s + R * 0.35, 0.18 * s + R * 0.8), s, op=op))
    legs = VGroup()
    for i, dx in enumerate((-0.3, 0.0, 0.3)):
        legs.add(Line(p + P(dx * s, -0.22 * s), p + P((dx - 0.12) * s, -0.48 * s)).set_stroke(col, 3.0 * min(1, s), op))
    body = Ellipse(width=1.05 * s, height=0.6 * s).set_fill(BODY_FILL, op).set_stroke(col, 3.2 * min(1.0, 0.55 + s * 0.45), op).move_to(p)
    claw_c = p + P(-0.7 * s, 0.02 * s)
    arm = Line(p + P(-0.45 * s, 0.0), claw_c + P(0.1 * s, 0)).set_stroke(col, 3.0 * min(1, s), op)
    claw = VGroup(Arc(radius=0.17 * s, start_angle=0.5, angle=PI * 1.25).move_to(claw_c + P(-0.02 * s, 0.05 * s)),
                  Arc(radius=0.12 * s, start_angle=-PI * 0.75, angle=PI * 0.9).move_to(claw_c + P(-0.06 * s, -0.08 * s)))
    claw.set_stroke(col, 3.0 * min(1, s), op)
    claw.nocheck = True
    arm.nocheck = True
    legs.nocheck = True
    stalks = VGroup(*[Line(p + P(dx * s, 0.2 * s), p + P(dx * s - 0.04 * s, 0.5 * s)).set_stroke(col, 2.6 * min(1, s), op)
                      for dx in (-0.3, -0.06)])
    stalks.nocheck = True
    eyes = VGroup()
    for dx in (-0.34, -0.1):
        c = p + P(dx * s, 0.58 * s)
        eb = Circle(radius=0.11 * s).set_fill(DARK_BG, op).set_stroke(col, 2.2 * min(1, s), op).move_to(c)
        if mood == "happy":
            e = ArcBetweenPoints(c + P(-0.06, -0.02) * s, c + P(0.06, -0.02) * s, angle=-PI * 0.7).set_stroke(C_WHITE, 3.5 * min(1, s), op)
        elif mood == "tired":
            e = Line(c + P(-0.06, 0) * s, c + P(0.06, 0) * s).set_stroke(C_WHITE, 3.5 * min(1, s), op)
        elif mood == "wow":
            e = Circle(radius=0.055 * s).set_stroke(C_WHITE, 2.6 * min(1, s), op).move_to(c)
        else:
            e = Dot(c + P(-0.015, 0.0) * s, radius=0.05 * s, color=C_WHITE).set_opacity(op)
        e.nocheck = True
        eyes.add(VGroup(eb, e))
    g.add(legs, arm, claw, body, stalks, eyes)
    if mood in ("sweat", "tired"):
        for i in range(2):
            g.add(Ellipse(width=0.1 * s, height=0.17 * s).set_fill(C_HARN, 0.95 * op).set_stroke(width=0)
                  .move_to(p + P(-0.62 * s - 0.13 * i * s, (0.62 - 0.2 * i) * s)))
    g.is_crab = True
    g.travel = True
    return g


def scroll(pos, n=3, col=C_HIST, w=0.95, h=0.16, op=1.0):
    """紙卷（累積上下文）：n 層紙疊起來。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(n):
        g.add(RoundedRectangle(corner_radius=0.05, width=w, height=h).set_fill(col, 0.28 * op + 0.5 * op * (i == n - 1))
              .set_stroke(col, 2, op).move_to(p + UP * i * (h + 0.04)))
    return g


def dot_board(pos, n, lit, cols=12, r=0.085, gap=0.24, col=C_BLUE, dim_col=C_DIM, lit_op=1.0):
    """n 格點陣，前 lit 格亮。"""
    p = np.array(pos, dtype=float)
    rows = int(np.ceil(n / cols))
    g = VGroup()
    for i in range(n):
        rr, cc = divmod(i, cols)
        c = p + P((cc - (cols - 1) / 2) * gap, ((rows - 1) / 2 - rr) * gap)
        on = i < lit
        g.add(Dot(c, radius=r, color=col if on else dim_col).set_opacity(lit_op if on else 0.45))
    return g


def hbar(pos, w_full, ratio, col, label=None, value=None, h=0.36, lab_w=None, frac=0.040, val_col=C_WHITE):
    """橫條：左邊標籤、中間長條（底槽＋填色）、右邊數值。pos 是長條左端。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    bg = RoundedRectangle(corner_radius=h / 2, width=w_full, height=h).set_fill("#1E293B", 1).set_stroke(width=0)\
        .move_to(p + RIGHT * w_full / 2)
    fw = max(h, w_full * ratio)
    fg = RoundedRectangle(corner_radius=h / 2, width=fw, height=h).set_fill(col, 0.95).set_stroke(width=0)\
        .move_to(p + RIGHT * fw / 2)
    g.add(bg, fg)
    if label:
        t = B(label, frac, C_WHITE)
        t.move_to(p + LEFT * (0.25 + t.width / 2))
        g.add(t)
    if value:
        v = B(value, frac, val_col)
        v.move_to(p + RIGHT * (w_full + 0.25 + v.width / 2))
        g.add(v)
    return g


def weigh_station(pos, w=4.2, h=2.6, reading=None, col=C_PREFIX, needle=0.0):
    """過磅站（模型 API）：上方表盤（指針 needle 0～1）＋立柱＋秤台。reading 寫在表盤上方。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    R = h * 0.17
    c = p + UP * h * 0.2 + RIGHT * w * 0.3
    plat = RoundedRectangle(corner_radius=0.08, width=w, height=0.22).set_fill(C_DIM, 1).set_stroke(C_SUB, 2)\
        .move_to(p + DOWN * h * 0.42)
    post = Rectangle(width=0.16, height=(c[1] - R) - (p[1] - h * 0.42)).set_fill(C_DIM, 1).set_stroke(width=0)
    post.move_to(P(c[0], ((c[1] - R) + (p[1] - h * 0.42)) / 2))
    dial = Circle(radius=R).set_fill(CARD_BG2, 1).set_stroke(col, 3).move_to(c)
    ticks = VGroup()
    for i in range(7):
        a = PI - PI * i / 6
        d = np.array([np.cos(a), np.sin(a), 0])
        ticks.add(Line(c + d * R * 0.72, c + d * R * 0.9).set_stroke(C_SUB, 2.4))
    a = PI - PI * max(0.0, min(1.0, needle))
    nd = Line(c, c + np.array([np.cos(a), np.sin(a), 0]) * R * 0.78).set_stroke(C_RED if needle > 0.6 else C_WHITE, 4)
    hub = Dot(c, radius=0.07, color=C_WHITE)
    g.add(post, plat, dial, ticks, nd, hub)
    g.dots_ok = True
    if reading:
        g.add(B(reading, 0.042, col).next_to(dial, UP, buff=0.22))
    return g


def receipt(pos, rows, w=3.3, title=None):
    """收據：rows = [(文字, 顏色, 高度比)]，三色色塊。"""
    p = np.array(pos, dtype=float)
    hs = [r[2] for r in rows]
    H = sum(hs) + 0.25 * (len(rows) - 1) + (1.2 if title else 0.6)
    paper = RoundedRectangle(corner_radius=0.1, width=w, height=H).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2).move_to(p)
    g = VGroup(paper)
    y = p[1] + H / 2 - 0.28
    if title:
        t = B(title, 0.040, C_WHITE).move_to(P(p[0], y - 0.12))
        g.add(t)
        y -= 0.62
    for txt, col, hh in rows:
        blk = RoundedRectangle(corner_radius=0.06, width=w - 0.6, height=hh).set_fill(col, 0.85).set_stroke(width=0)\
            .move_to(P(p[0], y - hh / 2))
        g.add(blk, B(txt, 0.040, DARK_BG).move_to(blk))
        y -= hh + 0.25
    return g


def token_strip(pos, total_w, segs, h=0.55):
    """色帶：segs=[(寬度比, 顏色, 標籤或 None)]，依序由左到右。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    x = p[0] - total_w / 2
    for ratio, col, lab in segs:
        ww = max(0.12, total_w * ratio)
        r = Rectangle(width=ww, height=h).set_fill(col, 0.9).set_stroke(DARK_BG, 1.5).move_to(P(x + ww / 2, p[1]))
        g.add(r)
        x += ww
    return g


def tool_wall(pos, n=23, used=(), cols=6, cell_=0.5, gap=0.14, grey=False, pulled=None):
    """工具牆：n 格；used 亮綠；grey 時其餘灰；pulled 的那格不畫（被拉出去）。"""
    p = np.array(pos, dtype=float)
    rows = int(np.ceil(n / cols))
    g = VGroup()
    for i in range(n):
        if pulled is not None and i == pulled:
            continue
        rr, cc = divmod(i, cols)
        c = p + P((cc - (cols - 1) / 2) * (cell_ + gap), ((rows - 1) / 2 - rr) * (cell_ + gap))
        if i in used:
            sq = RoundedRectangle(corner_radius=0.07, width=cell_, height=cell_).set_fill(C_GREEN, 0.9).set_stroke(C_GREEN, 2)
        elif grey:
            sq = RoundedRectangle(corner_radius=0.07, width=cell_, height=cell_).set_fill(C_DIM, 0.35).set_stroke(C_DIM, 2)
        else:
            sq = RoundedRectangle(corner_radius=0.07, width=cell_, height=cell_).set_fill(C_PREFIX, 0.45).set_stroke(C_PREFIX, 2)
        g.add(sq.move_to(c))
    return g


def coin_stack(pos, n, col=C_AMBER, w=0.7, h=0.13, op=1.0, top_col=None, top_n=0):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(n):
        c = top_col if (top_col and i >= n - top_n) else col
        g.add(Ellipse(width=w, height=h * 1.6).set_fill(c, 0.85 * op).set_stroke(DARK_BG, 1.2, op).move_to(p + UP * i * h))
    return g


def vbar(pos, h_full, ratio, col, w=0.9, label=None, value=None, frac=0.040, segs=None):
    """直條（底端在 pos）：segs＝[(比例, 顏色)] 由下往上分段。"""
    p = np.array(pos, dtype=float)
    hh = max(0.08, h_full * ratio)
    g = VGroup()
    if segs:
        y = p[1]
        for rr, c in segs:
            sh = max(0.04, hh * rr)
            g.add(Rectangle(width=w, height=sh).set_fill(c, 0.92).set_stroke(DARK_BG, 1.2).move_to(P(p[0], y + sh / 2)))
            y += sh
    else:
        g.add(RoundedRectangle(corner_radius=0.06, width=w, height=hh).set_fill(col, 0.92).set_stroke(width=0).move_to(P(p[0], p[1] + hh / 2)))
    if label:
        g.add(B(label, frac, C_SUB).move_to(P(p[0], p[1] - 0.3)))
    if value:
        g.add(B(value, frac, C_WHITE).move_to(P(p[0], p[1] + hh + 0.3)))
    return g


def scissors(pos, s=1.0, col=C_WHITE):
    p = np.array(pos, dtype=float)
    g = VGroup(Circle(radius=0.14 * s).set_stroke(col, 3).move_to(p + P(-0.22, -0.18) * s),
               Circle(radius=0.14 * s).set_stroke(col, 3).move_to(p + P(-0.22, 0.18) * s),
               Line(p + P(-0.1, -0.1) * s, p + P(0.42, 0.16) * s).set_stroke(col, 3.5),
               Line(p + P(-0.1, 0.1) * s, p + P(0.42, -0.16) * s).set_stroke(col, 3.5))
    for x in g:
        x.nocheck = True
    g.cross_ok = True
    return g


def stopwatch(pos, frac=0.3, s=1.0, col=C_WHITE):
    p = np.array(pos, dtype=float)
    r = 0.32 * s
    face = Circle(radius=r).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(p)
    knob = Rectangle(width=0.12 * s, height=0.1 * s).set_fill(col, 1).set_stroke(width=0).move_to(p + UP * (r + 0.06 * s))
    a = PI / 2 - TAU * frac
    hand = Line(p, p + 0.8 * r * np.array([np.cos(a), np.sin(a), 0])).set_stroke(C_AMBER, 3)
    sweep = AnnularSector(inner_radius=0, outer_radius=r * 0.86, angle=-TAU * frac, start_angle=PI / 2)\
        .set_fill(C_AMBER, 0.25).set_stroke(width=0).move_to(p, aligned_edge=ORIGIN)
    sweep.shift(p - sweep.get_arc_center() if hasattr(sweep, "get_arc_center") else ORIGIN)
    g = VGroup(face, sweep, hand, knob)
    hand.nocheck = True
    return g


def toggle(pos, on=True, label=None, col=C_GREEN, s=1.0):
    p = np.array(pos, dtype=float)
    track = RoundedRectangle(corner_radius=0.17 * s, width=0.8 * s, height=0.34 * s)\
        .set_fill(col if on else C_DIM, 0.85).set_stroke(width=0).move_to(p)
    knob = Circle(radius=0.13 * s).set_fill(C_WHITE, 1).set_stroke(width=0).move_to(p + RIGHT * (0.2 if on else -0.2) * s)
    g = VGroup(track, knob)
    if label:
        g.add(B(label, 0.040, C_WHITE if on else C_SUB).next_to(track, DOWN, buff=0.18))
    return g


def lock_icon(pos, col=C_BASIC, s=1.0):
    p = np.array(pos, dtype=float)
    body = RoundedRectangle(corner_radius=0.06, width=0.42 * s, height=0.34 * s).set_fill(col, 0.9).set_stroke(width=0).move_to(p + DOWN * 0.08 * s)
    loop = Arc(radius=0.14 * s, start_angle=0, angle=PI).set_stroke(col, 3).move_to(p + UP * 0.16 * s)
    loop.nocheck = True
    return VGroup(loop, body)


def compactor(pos, s=1.0, col=C_GREEN):
    """壓縮機：上方壓板、下方槽。"""
    p = np.array(pos, dtype=float)
    frame = RoundedRectangle(corner_radius=0.1, width=1.5 * s, height=1.7 * s).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(p)
    plate = Rectangle(width=1.2 * s, height=0.16 * s).set_fill(col, 0.9).set_stroke(width=0).move_to(p + UP * 0.35 * s)
    rod = Rectangle(width=0.12 * s, height=0.4 * s).set_fill(col, 0.9).set_stroke(width=0).move_to(p + UP * 0.63 * s)
    return VGroup(frame, rod, plate)


def summary_card(pos, w=1.3, h=0.9, erased=False, col=C_GREEN):
    p = np.array(pos, dtype=float)
    box = RoundedRectangle(corner_radius=0.08, width=w, height=h).set_fill(PAPER, 0.95).set_stroke(col, 2.4).move_to(p)
    g = VGroup(box)
    for i, y in enumerate((0.22, 0.0, -0.22)):
        ln = Rectangle(width=w * (0.7 if i != 1 else 0.5), height=0.06).set_fill("#64748B", 1).set_stroke(width=0)\
            .move_to(p + UP * y * h / 0.9)
        if erased and i > 0:
            ln.set_fill("#CBD5E1", 0.6)
        g.add(ln)
    return g


def terminal_spin(pos, w=3.2, h=1.5, title="bash", col=C_SUB, spin=True):
    p = np.array(pos, dtype=float)
    g = terminal_window(None, w, h, p, col)
    if title:
        g.add(Text(title, font=MONO, font_size=22, color=col).move_to(p + P(-w / 2 + 0.35, -0.0), aligned_edge=LEFT))
    if spin:
        g.add(Arc(radius=0.2, start_angle=0.2, angle=1.5 * PI).set_stroke(C_AMBER, 4).move_to(p + RIGHT * (w / 2 - 0.55) + DOWN * 0.05))
    return g


def server_box(pos, lit=True, col=C_BASIC, s=1.0):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(3):
        g.add(RoundedRectangle(corner_radius=0.06, width=1.1 * s, height=0.3 * s).set_fill(CARD_BG2 if lit else "#0B0F18", 1)
              .set_stroke(col if lit else C_DIM, 2.2).move_to(p + UP * (0.36 - 0.36 * i) * s))
        g.add(Dot(p + P(0.38, 0.36 - 0.36 * i) * s, radius=0.05 * s, color=C_GREEN if lit else C_DIM))
    return g


def broom(pos, s=1.0, col=C_SUB):
    p = np.array(pos, dtype=float)
    stick = Line(p + P(0.35, 0.55) * s, p + P(-0.05, -0.15) * s).set_stroke(col, 4)
    head = Polygon(p + P(-0.25, -0.12) * s, p + P(0.12, -0.2) * s, p + P(0.02, -0.55) * s, p + P(-0.45, -0.42) * s)\
        .set_fill(C_AMBER, 0.75).set_stroke(col, 2)
    stick.nocheck = True
    return VGroup(stick, head)


def rule_card(pos, text="禁止上網", s=1.0, col=C_BASIC):
    p = np.array(pos, dtype=float)
    t = B(text, 0.041, DARK_BG)
    box = RoundedRectangle(corner_radius=0.08, width=t.width + 0.34, height=t.height + 0.26).set_fill(col, 0.95).set_stroke(width=0).move_to(p)
    t.move_to(box)
    return VGroup(box, t)


def note_slip(text, pos, col=C_AMBER, w=None, frac=0.040):
    t = B(text, frac, C_WHITE)
    ww = w or t.width + 0.6
    box = RoundedRectangle(corner_radius=0.1, width=ww, height=t.height + 0.42).set_fill(C_AMBER_BG, 0.95).set_stroke(col, 2.2).move_to(pos)
    t.move_to(box)
    return VGroup(box, t)


def person_icon(pos, col=C_SUB, s=1.0):
    p = np.array(pos, dtype=float)
    return VGroup(Circle(radius=0.17 * s).set_fill(col, 0.9).set_stroke(width=0).move_to(p + UP * 0.22 * s),
                  RoundedRectangle(corner_radius=0.14 * s, width=0.52 * s, height=0.34 * s).set_fill(col, 0.9).set_stroke(width=0)
                  .move_to(p + DOWN * 0.15 * s))


def arrow(a, b, col=C_SUB, sw=3.0, buff=0.0):
    ar = Arrow(a, b, buff=buff, stroke_width=sw, max_tip_length_to_length_ratio=0.18, tip_length=0.18).set_color(col)
    return ar


def file_doc(pos, col=PAPER, s=1.0):
    p = np.array(pos, dtype=float)
    body = Polygon(p + P(-0.32, 0.42) * s, p + P(0.18, 0.42) * s, p + P(0.32, 0.28) * s, p + P(0.32, -0.42) * s, p + P(-0.32, -0.42) * s)\
        .set_fill(col, 0.92).set_stroke(C_SUB, 2)
    g = VGroup(body)
    for y in (0.18, 0.0, -0.18):
        g.add(Rectangle(width=0.4 * s, height=0.05 * s).set_fill("#64748B", 1).set_stroke(width=0).move_to(p + UP * y * s))
    return g
