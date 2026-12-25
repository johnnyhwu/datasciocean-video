"""v012 Harness 設計：Dark Terminal Editorial × Bento 視覺系統（沿用 v006 v2～v011 元件，加上本片道具）。

v006～v011 元件（照抄，保持全頻道一致）：dark_canvas、chapter_badge、hero_header、bento_card、pill_badge、
terminal_window、num_badge、prog_bar、big_stamp、P、box、fade、mini_icon、check、cross、lbl、big、card、titled_card、
dot_board、hbar、coin_stack、vbar、scissors、toggle、lock_icon、summary_card、note_slip、arrow、file_doc。
本片道具：bot（機制角色：同一家族三種尺寸的 LED 機器人＋另一家族 Mistral）、panel（三開關 Harness 控制台）、tool_tray、
bash_term、turn_band、checklist、input_band、window_frame、gauge、lifebuoy、magnifier、scaffold、brake、flow_line、
meter、dice、zz、white_flag、crown、drawer、patches、guard。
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



# ---------------- v012 概念色（script.json concepts，取自 config/style.json concept_pool） ----------------
C_MODEL = "#B5E36A"    # 模型（機器人）
C_TOOLS = "#C9A7FF"    # 工具集
C_BASH = "#5FE0C8"     # Bash
C_PLAN = "#FF9F5A"     # 規劃
C_CTX = "#7EC8F2"      # 上下文管理
C_MIS = "#FF8FB1"      # Mistral（另一家族；非概念色）
C_BASIC = C_BASH
PAPER = "#E9EEF6"
BODY_FILL = "#1B2436"

def lbl(text, pos, col=C_SUB, bold=False, frac=0.042):
    return (B if bold else T)(text, frac, col).move_to(pos)


def big(text, pos, col=C_WHITE, frac=0.065):
    return B(text, frac, col).move_to(pos)


def card(w, h, pos, col=CARD_STROKE, op=0.95, sw=2.4):
    return bento_card(w, h, stroke=col, pos=pos, fill_op=op, stroke_w=sw)


def titled_card(w, h, pos, title, col=C_WHITE, stroke=CARD_STROKE, frac=0.042):
    """卡片＋左上角標題（標題離框 ≥ 0.3）。"""
    p = np.array(pos, dtype=float)
    c = card(w, h, p, stroke)
    t = B(title, frac, col)
    t.move_to(P(p[0] - w / 2 + 0.32 + t.width / 2, p[1] + h / 2 - 0.3 - t.height / 2))
    return VGroup(c, t)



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


def hbar(pos, w_full, ratio, col, label=None, value=None, h=0.36, lab_w=None, frac=0.042, val_col=C_WHITE):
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



def coin_stack(pos, n, col=C_AMBER, w=0.7, h=0.13, op=1.0, top_col=None, top_n=0):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(n):
        c = top_col if (top_col and i >= n - top_n) else col
        g.add(Ellipse(width=w, height=h * 1.6).set_fill(c, 0.85 * op).set_stroke(DARK_BG, 1.2, op).move_to(p + UP * i * h))
    return g


def vbar(pos, h_full, ratio, col, w=0.9, label=None, value=None, frac=0.042, segs=None):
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



def toggle(pos, on=True, label=None, col=C_GREEN, s=1.0):
    p = np.array(pos, dtype=float)
    track = RoundedRectangle(corner_radius=0.17 * s, width=0.8 * s, height=0.34 * s)\
        .set_fill(col if on else C_DIM, 0.85).set_stroke(width=0).move_to(p)
    knob = Circle(radius=0.13 * s).set_fill(C_WHITE, 1).set_stroke(width=0).move_to(p + RIGHT * (0.2 if on else -0.2) * s)
    g = VGroup(track, knob)
    if label:
        g.add(B(label, 0.042, C_WHITE if on else C_SUB).next_to(track, DOWN, buff=0.18))
    return g


def lock_icon(pos, col=C_BASIC, s=1.0):
    p = np.array(pos, dtype=float)
    body = RoundedRectangle(corner_radius=0.06, width=0.42 * s, height=0.34 * s).set_fill(col, 0.9).set_stroke(width=0).move_to(p + DOWN * 0.08 * s)
    loop = Arc(radius=0.14 * s, start_angle=0, angle=PI).set_stroke(col, 3).move_to(p + UP * 0.16 * s)
    loop.nocheck = True
    return VGroup(loop, body)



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



def note_slip(text, pos, col=C_AMBER, w=None, frac=0.042):
    t = B(text, frac, C_WHITE)
    ww = w or t.width + 0.6
    box = RoundedRectangle(corner_radius=0.1, width=ww, height=t.height + 0.42).set_fill(C_AMBER_BG, 0.95).set_stroke(col, 2.2).move_to(pos)
    t.move_to(box)
    return VGroup(box, t)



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


# =====================================================================
# 機制角色：同一家族三種尺寸的 LED 機器人（方塊頭，胸口螢幕亮參數量）＋另一家族的 Mistral（圓頭、粉紫）。
#   mood: neutral／happy（笑眼）／sweat（冒汗）／sleep（閉眼 zZ）／wow（驚訝）／down（X 眼，倒下）／focus（瞇眼專注）
# =====================================================================
BOT_S = {"30B": 0.72, "120B": 0.92, "550B": 1.18, "Mistral": 1.05}


def bot(pos, s=None, mood="neutral", label="30B", col=None, op=1.0, chest=True):
    p = np.array(pos, dtype=float)
    mis = label == "Mistral"
    s = BOT_S.get(label, 1.0) if s is None else s
    col = col or (C_MIS if mis else C_MODEL)
    sw = 3.0 * min(1.0, 0.55 + 0.45 * s)
    g = VGroup()
    # 身體
    t = B(label, 0.046, col) if chest else None
    bw = max(1.0 * s, (t.width + 0.34) if t is not None else 0)
    body = RoundedRectangle(corner_radius=0.12 * s, width=bw, height=0.78 * s).set_fill(BODY_FILL, op)\
        .set_stroke(col, sw, op).move_to(p + DOWN * 0.36 * s)
    # 頭
    if mis:
        head = RoundedRectangle(corner_radius=0.34 * s, width=0.98 * s, height=0.74 * s)
    else:
        head = RoundedRectangle(corner_radius=0.1 * s, width=0.92 * s, height=0.7 * s)
    head.set_fill(BODY_FILL, op).set_stroke(col, sw, op).move_to(p + UP * 0.48 * s)
    ant = Line(head.get_top(), head.get_top() + UP * 0.2 * s).set_stroke(col, sw * 0.8, op)
    ant.nocheck = True
    knob = Dot(ant.get_end(), radius=0.06 * s, color=C_AMBER if mis else col).set_opacity(op)
    arms = VGroup(Line(body.get_left() + UP * 0.12 * s, body.get_left() + P(-0.2 * s, -0.18 * s)),
                  Line(body.get_right() + UP * 0.12 * s, body.get_right() + P(0.2 * s, -0.18 * s))).set_stroke(col, sw, op)
    arms.nocheck = True
    g.add(arms, body, head, ant, knob)
    eyes = VGroup()
    for dx in (-0.2, 0.2):
        c = head.get_center() + P(dx * s, 0.02 * s)
        if mood == "happy":
            e = ArcBetweenPoints(c + P(-0.09, -0.02) * s, c + P(0.09, -0.02) * s, angle=-PI * 0.7).set_stroke(col, 4 * min(1, s + .2), op)
        elif mood == "sleep":
            e = Line(c + P(-0.09, -0.02) * s, c + P(0.09, -0.02) * s).set_stroke(col, 4 * min(1, s + .2), op)
        elif mood == "focus":
            e = Line(c + P(-0.09, 0) * s, c + P(0.09, 0) * s).set_stroke(C_WHITE, 5 * min(1, s + .2), op)
        elif mood == "down":
            e = VGroup(Line(c + P(-0.07, 0.07) * s, c + P(0.07, -0.07) * s), Line(c + P(-0.07, -0.07) * s, c + P(0.07, 0.07) * s))\
                .set_stroke(C_RED, 4 * min(1, s + .2), op)
        elif mood == "wow":
            e = Circle(radius=0.09 * s).set_stroke(col, 3, op).move_to(c)
        else:
            e = Dot(c, radius=0.075 * s, color=col).set_opacity(op)
        e.nocheck = True
        eyes.add(e)
    g.add(eyes)
    if t is not None:
        t.move_to(body.get_center() + UP * 0.02 * s)
        if op < 1:
            t.set_opacity(op)
        g.add(t)
    if mood == "sweat":
        for i in range(2):
            g.add(Ellipse(width=0.1 * s, height=0.17 * s).set_fill(C_CTX, 0.95 * op).set_stroke(width=0)
                  .move_to(head.get_corner(UR) + P((0.12 + 0.12 * i) * s, (-0.05 - 0.18 * i) * s)))
    if mood == "sleep":
        z = B("zZ", 0.042, C_SUB).move_to(head.get_corner(UR) + P(0.32, 0.12))
        g.add(z)
    if mood == "down":
        g.rotate(-PI / 2 * 0.0)
    g.is_bot = True
    g.travel = True
    return g


# ---------------- Harness 控制台：固定底座＋三個開關 ----------------
SW_NAMES = ["動作空間", "規劃", "上下文管理"]
SW_COLS = [C_TOOLS, C_PLAN, C_CTX]


def panel(pos, lit=(0, 1, 2), on=(), w=6.4, h=2.3, lock=False, flipped=(), title=None):
    """Harness 控制台：三個撥桿開關＋名稱。lit＝點亮的開關（其餘淡化）；on＝撥到右邊的開關；flipped＝翻面（金色描邊）。"""
    p = np.array(pos, dtype=float)
    g = VGroup(RoundedRectangle(corner_radius=0.2, width=w, height=h).set_fill(CARD_BG2, 0.95).set_stroke(C_SUB, 2.4).move_to(p))
    xs = [p[0] - w / 3, p[0], p[0] + w / 3]
    for i, x in enumerate(xs):
        col = SW_COLS[i]
        bright = i in lit
        track = RoundedRectangle(corner_radius=0.2, width=1.0, height=0.4).set_fill(col if bright else C_DIM, 0.85 if bright else 0.4)\
            .set_stroke(C_AMBER if i in flipped else (col if bright else C_DIM), 3 if i in flipped else 2).move_to(P(x, p[1] + 0.3))
        knob = Circle(radius=0.15).set_fill(C_WHITE if bright else C_SUB, 1).set_stroke(width=0)\
            .move_to(track.get_center() + RIGHT * (0.27 if i in on else -0.27))
        name = B(SW_NAMES[i], 0.046, C_WHITE if bright else C_DIM).move_to(P(x, p[1] - 0.45))
        g.add(VGroup(track, knob), name)
    if lock:
        g.add(lock_icon(P(p[0] + w / 2 - 0.42, p[1] - h / 2 + 0.38), C_SUB, 0.9))
    return g


def tool_tray(pos, n=8, cols=4, cell_=0.46, gap=0.14, lit=None, col=C_TOOLS, op=1.0, hole=None):
    """8 格工具盤；lit＝亮的格（None＝全亮）；hole＝虛線空格（不存在的工具）。"""
    p = np.array(pos, dtype=float)
    rows = int(np.ceil(n / cols))
    g = VGroup()
    for i in range(n):
        rr, cc = divmod(i, cols)
        c = p + P((cc - (cols - 1) / 2) * (cell_ + gap), ((rows - 1) / 2 - rr) * (cell_ + gap))
        if hole is not None and i == hole:
            sq = DashedVMobject(RoundedRectangle(corner_radius=0.07, width=cell_, height=cell_), num_dashes=14).set_stroke(C_RED, 2.4).move_to(c)
            g.add(sq)
            continue
        on = lit is None or i in lit
        sq = RoundedRectangle(corner_radius=0.07, width=cell_, height=cell_).set_fill(col if on else C_DIM, (0.55 if on else 0.3) * op)\
            .set_stroke(col if on else C_DIM, 2, op).move_to(c)
        mark = Line(c + LEFT * cell_ * 0.22, c + RIGHT * cell_ * 0.22).set_stroke(DARK_BG if on else C_SUB, 3, op)
        mark.nocheck = True
        g.add(VGroup(sq, mark))
    return g


def guard(m, col=C_GREEN, buff=0.22):
    """一圈護欄（虛線圓角框）圍住 m。"""
    r = RoundedRectangle(corner_radius=0.16, width=m.width + 2 * buff, height=m.height + 2 * buff).move_to(m)
    d = DashedVMobject(r, num_dashes=36).set_stroke(col, 3)
    d.nocheck = True
    return d


def bash_term(pos, w=2.8, h=1.7, lines=("$ bash",), accent=C_BASH):
    return terminal_window(list(lines), w, h, pos, accent)


def turn_band(pos, n, unit=0.05, h=0.32, col=C_SUB, label=None, frac=0.042, ghost=None, segs=None):
    """回合帶：寬度∝回合數，從 pos（左端）往右；ghost＝原本的回合數（灰色虛影）；segs＝[(比例, 顏色)] 分段。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    if ghost:
        gw = ghost * unit
        gr = RoundedRectangle(corner_radius=0.06, width=gw, height=h).set_fill(C_DIM, 0.25).set_stroke(C_DIM, 1.5)\
            .move_to(P(p[0] + gw / 2, p[1]))
        g.add(gr)
    w = max(0.1, n * unit)
    if segs:
        x = p[0]
        for rr, c in segs:
            ww = w * rr
            g.add(Rectangle(width=ww, height=h).set_fill(c, 0.9).set_stroke(DARK_BG, 1.2).move_to(P(x + ww / 2, p[1])))
            x += ww
    else:
        g.add(RoundedRectangle(corner_radius=0.06, width=w, height=h).set_fill(col, 0.9).set_stroke(width=0).move_to(P(p[0] + w / 2, p[1])))
    if label:
        right = max(p[0] + w, p[0] + (ghost or 0) * unit)
        g.add(B(label, frac, C_WHITE).next_to(P(right, p[1]), RIGHT, buff=0.22))
    return g


def checklist(pos, states=("todo", "todo", "todo"), w=2.6, col=C_PLAN):
    """待辦清單：done（綠勾）／doing（橘色亮條）／todo（空格）。"""
    p = np.array(pos, dtype=float)
    n = len(states)
    h = 0.5 + 0.48 * n
    g = VGroup(RoundedRectangle(corner_radius=0.12, width=w, height=h).set_fill(PAPER, 0.95).set_stroke(col, 2.6).move_to(p))
    for i, st in enumerate(states):
        y = p[1] + h / 2 - 0.45 - 0.48 * i
        bx = Square(side_length=0.26).set_fill(PAPER, 1).set_stroke("#334155", 2.2).move_to(P(p[0] - w / 2 + 0.42, y))
        ln = RoundedRectangle(corner_radius=0.05, width=w - 1.05, height=0.13)\
            .set_fill(col if st == "doing" else "#64748B", 1 if st == "doing" else 0.8).set_stroke(width=0)\
            .move_to(P(p[0] + 0.2, y))
        row = VGroup(bx, ln)
        if st == "done":
            row.add(check(bx.get_center(), "#059669", 0.75))
        g.add(row)
    return g


INPUT_SEGS = [("系統提示", C_SUB, 1.5), ("工具", C_TOOLS, 1.3), ("歷史", C_CTX, 5.0), ("計畫", C_PLAN, 1.2)]


def input_band(pos, plan_at="tail", cache=None, w=10.4, h=0.62, plan_new=False):
    """每回合送進模型的輸入：系統提示｜工具｜歷史｜計畫（plan_at＝tail 放尾端／head 放歷史前面）。
    cache：None／'hit'（整段前綴命中，綠）／'miss'（計畫之後全部失效，紅）。快取條畫在輸入帶上方。"""
    p = np.array(pos, dtype=float)
    segs = list(INPUT_SEGS)
    if plan_at == "head":
        segs = [segs[0], segs[1], segs[3], segs[2]]
    tot = sum(s[2] for s in segs)
    g = VGroup()
    x = p[0] - w / 2
    xs = {}
    for name, col, ww in segs:
        sw_ = w * ww / tot
        r = Rectangle(width=sw_, height=h).set_fill(col, 0.9 if name != "計畫" or not plan_new else 1.0)\
            .set_stroke(C_AMBER if (name == "計畫" and plan_new) else DARK_BG, 3 if (name == "計畫" and plan_new) else 2).move_to(P(x + sw_ / 2, p[1]))
        g.add(VGroup(r, B(name, 0.042, DARK_BG).move_to(r)))
        xs[name] = (x, x + sw_)
        x += sw_
    if cache:
        cy = p[1] + h / 2 + 0.32
        if cache == "hit":
            x0, x1 = p[0] - w / 2, xs["計畫"][0] if plan_at == "tail" else xs["計畫"][0]
            bar = RoundedRectangle(corner_radius=0.08, width=x1 - x0, height=0.2).set_fill(C_GREEN, 0.95).set_stroke(width=0)\
                .move_to(P((x0 + x1) / 2, cy))
            g.add(bar)
        else:
            x0, x1 = p[0] - w / 2, xs["計畫"][0]
            ok = RoundedRectangle(corner_radius=0.08, width=x1 - x0, height=0.2).set_fill(C_GREEN, 0.95).set_stroke(width=0)\
                .move_to(P((x0 + x1) / 2, cy))
            x2 = p[0] + w / 2
            bad = RoundedRectangle(corner_radius=0.08, width=x2 - x1 - 0.06, height=0.2).set_fill(C_RED, 0.95).set_stroke(width=0)\
                .move_to(P((x1 + 0.06 + x2) / 2, cy))
            g.add(ok, bad)
    g.xs = xs
    return g


def window_frame(pos, w=2.6, h=2.6, fill=0.5, col=C_CTX, burst=False, n=None):
    """上下文視窗：框＋由下往上疊的紙條（fill＝疊到幾成）；burst＝爆窗（紅框＋ERROR）。"""
    p = np.array(pos, dtype=float)
    fr = RoundedRectangle(corner_radius=0.1, width=w, height=h).set_fill(CARD_BG2, 0.9)\
        .set_stroke(C_RED if burst else col, 3).move_to(p)
    g = VGroup(fr)
    n = n or max(1, int(round(fill * 9)))
    sh = (h - 0.5) / 9
    for i in range(min(n, 9)):
        g.add(RoundedRectangle(corner_radius=0.04, width=w - 0.6, height=sh * 0.72)
              .set_fill(C_RED if burst else col, 0.55).set_stroke(width=0)
              .move_to(P(p[0], p[1] - h / 2 + 0.25 + sh * (i + 0.5))))
    if burst:
        t = B("ERROR", 0.046, C_WHITE)
        bx = RoundedRectangle(corner_radius=0.08, width=t.width + 0.34, height=t.height + 0.22).set_fill(C_RED, 0.95).set_stroke(width=0)
        g.add(VGroup(bx, t.move_to(bx)).move_to(p).rotate(-8 * DEGREES))
    return g


def gauge(pos, h=2.6, level=0.5, w=0.55, marks=((0.60, C_GREEN, "0.60"), (0.85, C_RED, "0.85")), col=C_CTX):
    """直立水位量表：水位 level，兩條門檻線與標籤（在右側）。"""
    p = np.array(pos, dtype=float)
    tube = RoundedRectangle(corner_radius=w / 2.2, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2.4).move_to(p)
    lv = max(0.06, min(1.0, level)) * (h - 0.12)
    water = RoundedRectangle(corner_radius=0.08, width=w - 0.14, height=lv).set_fill(col, 0.85).set_stroke(width=0)\
        .move_to(P(p[0], p[1] - h / 2 + 0.06 + lv / 2))
    g = VGroup(tube, water)
    for v, c, txt in marks:
        y = p[1] - h / 2 + 0.06 + v * (h - 0.12)
        ln = Line(P(p[0] - w / 2 - 0.12, y), P(p[0] + w / 2 + 0.12, y)).set_stroke(c, 4)
        ln.dots_ok = True
        g.add(ln, B(txt, 0.042, c).move_to(P(p[0] + w / 2 + 0.55, y)))
    return g


def lifebuoy(pos, r=0.7):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(8):
        g.add(AnnularSector(inner_radius=r * 0.55, outer_radius=r, angle=TAU / 8, start_angle=i * TAU / 8)
              .set_fill(C_RED if i % 2 == 0 else C_WHITE, 0.95).set_stroke(DARK_BG, 1.5).move_to(p, aligned_edge=ORIGIN))
    for x in g:
        x.shift(p - x.get_arc_center() if hasattr(x, "get_arc_center") else ORIGIN)
    return g


def magnifier(pos, s=1.0, col=C_WHITE):
    p = np.array(pos, dtype=float)
    lens = Circle(radius=0.26 * s).set_fill(C_CTX, 0.15).set_stroke(col, 4).move_to(p)
    hd = Line(p + P(0.19, -0.19) * s, p + P(0.48, -0.48) * s).set_stroke(col, 7)
    hd.nocheck = True
    return VGroup(lens, hd)


def scaffold(pos, w=1.4, h=2.2, col=C_PLAN):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for dx in (-w / 2, w / 2):
        g.add(Line(p + P(dx, -h / 2), p + P(dx, h / 2)).set_stroke(col, 5))
    n = 3
    for i in range(n + 1):
        y = -h / 2 + h * i / n
        g.add(Line(p + P(-w / 2, y), p + P(w / 2, y)).set_stroke(col, 4))
        if i < n:
            g.add(Line(p + P(-w / 2, y), p + P(w / 2, y + h / n)).set_stroke(col, 2.5, 0.7))
    for x in g:
        x.nocheck = True
    g.cross_ok = True
    return g


def brake(pos, s=1.0, col=C_PLAN):
    p = np.array(pos, dtype=float)
    pad = RoundedRectangle(corner_radius=0.08, width=0.9 * s, height=0.34 * s).set_fill(col, 0.95).set_stroke(DARK_BG, 2)\
        .move_to(p + UP * 0.25 * s).rotate(-18 * DEGREES)
    arm = Line(p + P(0.3, 0.12) * s, p + P(0.42, -0.45) * s).set_stroke(C_SUB, 6)
    arm.nocheck = True
    base = RoundedRectangle(corner_radius=0.05, width=1.1 * s, height=0.14 * s).set_fill(C_DIM, 1).set_stroke(width=0).move_to(p + P(0.2, -0.52) * s)
    grip = VGroup(*[Line(pad.get_center() + P(-0.25 + 0.17 * i, -0.08) * s, pad.get_center() + P(-0.2 + 0.17 * i, 0.08) * s)
                    .set_stroke(DARK_BG, 2) for i in range(4)])
    grip.nocheck = True
    return VGroup(arm, base, pad, grip)


def flow_line(pos, stages=("找檔案", "找行", "修補", "驗證"), w=9.0, fails=None, col=C_SUB):
    """失敗流程線：四站圓點＋站名；fails＝{站序: 顏色} 在那一站亮紅燈。"""
    p = np.array(pos, dtype=float)
    n = len(stages)
    xs = [p[0] - w / 2 + w * i / (n - 1) for i in range(n)]
    ln = Line(P(xs[0], p[1]), P(xs[-1], p[1])).set_stroke(C_DIM, 4)
    ln.dots_ok = True
    g = VGroup(ln)
    for i, (x, nm) in enumerate(zip(xs, stages)):
        f = fails and i in fails
        g.add(Dot(P(x, p[1]), radius=0.17, color=fails[i] if f else col).set_stroke(DARK_BG, 2),
              B(nm, 0.042, C_WHITE if f else C_SUB).move_to(P(x, p[1] - 0.5)))
    g.xs = xs
    return g


def meter(pos, r=0.62, frac=0.5, col=C_AMBER, label=None):
    """半圓儀表＋指針。"""
    p = np.array(pos, dtype=float)
    arc = Arc(radius=r, start_angle=0, angle=PI).set_stroke(C_SUB, 4).move_to(p + UP * r / 2)
    arc.nocheck = True
    c = p
    a = PI - PI * max(0.0, min(1.0, frac))
    nd = Line(c, c + np.array([np.cos(a), np.sin(a), 0]) * r * 0.82).set_stroke(col, 5)
    nd.nocheck = True
    base = Rectangle(width=2 * r + 0.2, height=0.06).set_fill(C_SUB, 1).set_stroke(width=0).move_to(c + DOWN * 0.03)
    g = VGroup(arc, base, nd, Dot(c, radius=0.07, color=C_WHITE))
    if label:
        g.add(B(label, 0.042, C_WHITE).move_to(c + DOWN * 0.38))
    return g


def dice(pos, s=1.0):
    p = np.array(pos, dtype=float)
    sq = RoundedRectangle(corner_radius=0.1 * s, width=0.62 * s, height=0.62 * s).set_fill(PAPER, 1).set_stroke(C_SUB, 2).move_to(p)
    return VGroup(sq, Dot(p, radius=0.07 * s, color=DARK_BG))


def white_flag(pos, s=1.0):
    p = np.array(pos, dtype=float)
    pole = Line(p + DOWN * 0.45 * s, p + UP * 0.45 * s).set_stroke(C_SUB, 4)
    pole.nocheck = True
    flag = Polygon(p + P(0, 0.45) * s, p + P(0.55, 0.32) * s, p + P(0, 0.12) * s).set_fill(C_WHITE, 0.95).set_stroke(C_SUB, 2)
    return VGroup(pole, flag)


def crown(pos, s=1.0, col=C_AMBER):
    p = np.array(pos, dtype=float)
    return Polygon(p + P(-0.3, -0.18) * s, p + P(0.3, -0.18) * s, p + P(0.34, 0.18) * s, p + P(0.15, 0.0) * s, p + P(0, 0.22) * s,
                   p + P(-0.15, 0.0) * s, p + P(-0.34, 0.18) * s).set_fill(col, 0.95).set_stroke(DARK_BG, 1.5)


def drawer(pos, s=1.0, dusty=False, col=C_CTX):
    p = np.array(pos, dtype=float)
    bx = RoundedRectangle(corner_radius=0.08, width=1.3 * s, height=0.8 * s).set_fill(CARD_BG2, 1).set_stroke(col, 2.6).move_to(p)
    hd = RoundedRectangle(corner_radius=0.04, width=0.4 * s, height=0.1 * s).set_fill(col, 1).set_stroke(width=0).move_to(p)
    g = VGroup(bx, hd)
    if dusty:
        for dx, dy in ((-0.4, 0.45), (-0.1, 0.48), (0.2, 0.44), (0.45, 0.47)):
            d = Dot(p + P(dx, dy) * s, radius=0.04 * s, color=C_DIM)
            d.nocheck = True
            g.add(d)
    return g


def py_files(pos, n=4, s=1.0):
    """一疊 Python 檔案。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(n):
        f = file_doc(p + P(0.14 * i, -0.1 * i) * s, PAPER, 0.8 * s)
        g.add(f)
    g.add(B("py", 0.042, "#3776AB").move_to(g[-1].get_center() + DOWN * 0.02))
    return g


def label_pill(text, col, pos, frac=0.042, op=0.2):
    return pill_badge(text, col, op, frac, C_WHITE, pos)
