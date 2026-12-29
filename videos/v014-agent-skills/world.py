"""v014 Agent Skill：Dark Terminal × Bento，搬上岩壁。

前半是 v012 沿用的通用元件（卡片、標籤、終端機、長條…）；後半是本片道具：
rock_bg（岩面切片背景＋柔光）、wall（岩壁）、bolt／route（岩釘與繩子）、climber（機制角色「小岩」）、
skill_doc（SKILL.md 路線卡）、tape（錄影帶）、books、tower、fail_map、ticket、palette、peg_wall、basket、lanes（時間條）、
ci_row（信賴區間橫桿）、machine（執行機）、gate（驗證閘門）、mountain。
座標：鏡頭 CAM＝主畫面中心在原點、寬 14；可用區 x ±6.2、y ±2.8，條件小字放 FOOT_Y。
"""
from kit import *  # noqa: F401,F403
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




def fade(m, f=0.25):
    """淡化：等比例降低每個子物件原本的填色與描邊不透明度（不會把透明填色變成可見，避免 set_opacity 的紅色填色）。"""
    for sm in m.family_members_with_points():
        sm.set_fill(opacity=sm.get_fill_opacity() * f)
        sm.set_stroke(opacity=sm.get_stroke_opacity() * f)
    return m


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



CAM = (ORIGIN, 14.0)
FOOT_Y = -2.72

# ---------------- 語意色（design.md 第 3 節） ----------------
C_SKILL = "#7EC8F2"
C_TAPE = "#C9A7FF"
C_KNOW = "#FF9F5A"
C_BOT = "#B5E36A"
ROCK = "#1A2436"
ROCK_L = "#243149"
ROCK_E = "#3B4C6B"
GREY = "#64748B"
BODY = "#1B2436"


def arrow(a, b, col=C_SUB, sw=3.0, buff=0.0):
    return Arrow(a, b, buff=buff, stroke_width=sw, max_tip_length_to_length_ratio=0.18, tip_length=0.18).set_color(col)


def box(w, h, col, fill=None, op=0.95, pos=ORIGIN, r=0.14, sw=2.4):
    return RoundedRectangle(corner_radius=min(r, w / 2, h / 2), width=w, height=h)\
        .set_fill(fill or CARD_BG, op).set_stroke(col, sw).move_to(pos)


def card(w, h, pos, col=CARD_STROKE, op=0.95, sw=2.4):
    return box(w, h, col, CARD_BG, op, pos, 0.2, sw)


def pill(text, col, pos, frac=0.042, op=0.2, txt=None):
    return pill_badge(text, col, op, frac, txt or C_WHITE, pos)


def big(text, pos, col=C_WHITE, frac=0.065):
    return B(text, frac, col).move_to(pos)


def lbl(text, pos, col=C_SUB, frac=0.042):
    return B(text, frac, col).move_to(pos)


def foot(text):
    t = T(text, 0.038, C_SUB).move_to(P(0, FOOT_Y))
    t.chrome = True         # 條件小字不算進版面重心
    return t


def pair(a, b, col, pos, frac=0.055):
    g = VGroup(B(a, frac, C_SUB), B("→", frac, C_SUB), B(b, frac, col)).arrange(RIGHT, buff=0.18)
    return g.move_to(pos)


def quiet(m):
    """細線、四肢這類裝飾：不參加版面檢查。"""
    for x in m.get_family():
        x.nocheck = True
    return m


def rock_bg(accent=C_SKILL, pos=UR * 2.5, seed=1):
    """低對比的岩面切片＋柔光。整塊 18×11，鏡頭平移時前後兩站剛好相接。"""
    rng = np.random.default_rng(seed)
    g = VGroup(Rectangle(width=18, height=11).set_fill(DARK_BG, 1).set_stroke(width=0))
    nx, ny = 9, 6
    pts = [[np.array([-9 + 18 * i / nx + (rng.uniform(-.6, .6) if 0 < i < nx else 0),
                      -5.5 + 11 * j / ny + (rng.uniform(-.5, .5) if 0 < j < ny else 0), 0]) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]
            tris = ((a, b, c), (a, c, d)) if rng.random() < .5 else ((a, b, d), (b, c, d))
            for t in tris:
                g.add(Polygon(*t).set_fill("#8FA8D0", rng.uniform(0.0, 0.045)).set_stroke(width=0))
    for k in range(12):
        g.add(Circle(radius=0.5 + 0.36 * k).set_fill(accent, 0.0085).set_stroke(width=0).move_to(pos))
    g.set_z_index(-10)
    return quiet(g)


def wall(pos, w=6.0, h=5.0, seed=3, col=ROCK_E, op=1.0):
    """一面岩壁：不規則外形＋切面。"""
    rng = np.random.default_rng(seed)
    p = np.array(pos, dtype=float)
    k = 7
    left = [P(-w / 2 + rng.uniform(0, .10) * w * (0.3 + i / k), -h / 2 + h * i / k) for i in range(k + 1)]
    right = [P(w / 2 - rng.uniform(0, .10) * w * (0.3 + i / k), -h / 2 + h * i / k) for i in range(k + 1)]
    body = Polygon(*left, *right[::-1]).set_fill(ROCK, op).set_stroke(col, 2.6, op).shift(p)
    g = VGroup(body)
    for i in range(k):
        m = P(rng.uniform(-.2, .2) * w, (left[i][1] + left[i + 1][1]) / 2)
        for tri, o in (((left[i], m, left[i + 1]), .55), ((right[i], m, right[i + 1]), .22)):
            g.add(quiet(Polygon(*tri).set_fill(ROCK_L, o * op).set_stroke(width=0).shift(p)))
    return g


def bolt(pos, col=C_SKILL, s=1.0, lit=True, ghost=False):
    """岩釘：掛片＋圓環。ghost＝只是畫上去的（虛線）。"""
    p = np.array(pos, dtype=float)
    c = col if lit else GREY
    plate = RoundedRectangle(corner_radius=.05 * s, width=.24 * s, height=.34 * s).move_to(p + UP * .06 * s)
    ring = Circle(radius=.13 * s).move_to(p + DOWN * .2 * s).set_stroke(c, 4 * min(1.4, s ** .6))
    if ghost:
        g = VGroup(DashedVMobject(plate, num_dashes=10).set_stroke(c, 2), DashedVMobject(ring, num_dashes=8).set_stroke(c, 2))
        return quiet(g)
    plate.set_fill(c, 1).set_stroke(width=0)
    nut = Dot(p + UP * .1 * s, radius=.05 * s, color=DARK_BG)
    return VGroup(quiet(ring), plate, quiet(nut))


def rope(pts, col=C_WHITE, sw=3.0, op=.8):
    m = VMobject().set_points_smoothly([np.array(p) for p in pts]).set_stroke(col, sw, op)
    return quiet(m)


def route(pts, n=None, s=1.0, with_rope=True, ghost=False):
    """一排岩釘；前 n 顆已經釘上，繩子穿過釘好的那幾顆。"""
    n = len(pts) if n is None else n
    g = VGroup()
    if with_rope and n > 1:
        g.add(rope([np.array(p) + DOWN * .2 * s for p in pts[:n]]))
    g.add(*[bolt(p, s=s, ghost=ghost) for p in pts[:n]])
    return g


def flag(pos, s=1.0, col=C_AMBER):
    p = np.array(pos, dtype=float)
    return quiet(VGroup(Line(p, p + UP * .8 * s).set_stroke(C_WHITE, 3),
                        Polygon(p + UP * .8 * s, p + P(.5, .62) * s, p + UP * .44 * s).set_fill(col, 1).set_stroke(width=0)))


def climber(pos, s=1.0, mood="neutral", pose="stand", flip=False):
    """機制角色「小岩」：頭燈頭盔＋方臉＋安全吊帶。pose：stand／climb／shrug／hold／cheer。"""
    p = np.array(pos, dtype=float)
    sw = max(2.6, 4.6 * s)
    g = VGroup()
    arms = {"stand": ((-.62, -.55), (.62, -.55)), "climb": ((-.72, .55), (.70, .15)), "shrug": ((-.85, -.02), (.85, -.02)),
            "hold": ((.35, -.42), (.75, -.30)), "cheer": ((-.75, .62), (.75, .62))}[pose]
    legs = {"climb": ((-.52, -1.12), (.44, -1.28))}.get(pose, ((-.22, -1.32), (.22, -1.32)))
    limbs = VGroup()
    for (x, y), sx in zip(arms, (-1, 1)):
        a = P(sx * .33, -.32)
        e = P((a[0] + x) / 2 + sx * .1, (a[1] + y) / 2 - .06)
        limbs.add(VMobject().set_points_as_corners([a, e, P(x, y)]).set_stroke(C_BOT, sw))
        limbs.add(Dot(P(x, y), radius=.085, color=C_BOT))
    for (x, y), sx in zip(legs, (-1, 1)):
        a = P(sx * .17, -.8)
        limbs.add(VMobject().set_points_as_corners([a, P((a[0] + x) / 2 + sx * .05, (a[1] + y) / 2), P(x, y)]).set_stroke(C_BOT, sw))
    g.add(quiet(limbs))
    g.add(RoundedRectangle(corner_radius=.12, width=.72, height=.66).set_fill(BODY, 1).set_stroke(C_BOT, sw * .8).move_to(P(0, -.53)))
    g.add(quiet(VGroup(Line(P(-.34, -.66), P(.34, -.66)).set_stroke(C_SKILL, sw), Line(P(-.2, -.24), P(-.05, -.66)).set_stroke(C_SKILL, sw * .7),
                       Line(P(.2, -.24), P(.05, -.66)).set_stroke(C_SKILL, sw * .7))))
    g.add(RoundedRectangle(corner_radius=.16, width=1.0, height=.74).set_fill(BODY, 1).set_stroke(C_BOT, sw * .8).move_to(P(0, .2)))
    dome = VMobject().append_points(ArcBetweenPoints(P(.56, .42), P(-.56, .42), angle=PI * .95).points)
    dome.add_line_to(P(.56, .42))
    dome.set_fill(C_BOT, 1).set_stroke(width=0)
    g.add(dome)
    lamp = VGroup(Circle(radius=.24).set_fill(C_WHITE, .16).set_stroke(width=0), Circle(radius=.12).set_fill("#FFF7DA", 1).set_stroke(DARK_BG, 2)).move_to(P(0, .62))
    g.add(quiet(lamp))
    eyes = VGroup()
    for x in (-.22, .22):
        c = P(x, .17)
        if mood == "happy":
            e = ArcBetweenPoints(c + P(-.1, -.03), c + P(.1, -.03), angle=-PI * .75).set_stroke(C_BOT, sw)
        elif mood == "down":
            e = VGroup(Line(c + P(-.08, .08), c + P(.08, -.08)), Line(c + P(-.08, -.08), c + P(.08, .08))).set_stroke(C_RED, sw)
        elif mood == "wow":
            e = Circle(radius=.1).set_stroke(C_BOT, sw * .8).move_to(c)
        elif mood == "think":
            e = Dot(c + P(.05, .07), radius=.08, color=C_BOT)
        elif mood == "flat":
            e = Line(c + P(-.1, 0), c + P(.1, 0)).set_stroke(C_BOT, sw)
        else:
            e = Dot(c, radius=.085, color=C_BOT)
        eyes.add(e)
    g.add(quiet(eyes))
    if mood in ("sweat", "down"):
        drop = VGroup(*[Polygon(c + P(0, .13), c + P(.07, -.02), c + P(0, -.09), c + P(-.07, -.02)).set_fill("#7DD3FC", 1).set_stroke(width=0)
                        for c in (P(.68, .52), P(.80, .24))])
        g.add(quiet(drop))
    g.is_climber = True
    if flip:
        g.flip(UP, about_point=ORIGIN)
    g.scale(s, about_point=ORIGIN).shift(p)
    g.travel = True
    return g


def skill_doc(pos, s=1.0, n=4, title=True, extra=None, col=C_SKILL, lit=None, blank=False, bad=None, h=None):
    """SKILL.md 路線卡：檔名列＋一條條步驟（左邊是小岩釘）。extra＝(文字, 顏色) 最底下那一段。"""
    p = np.array(pos, dtype=float)
    w = 2.9 * s
    h = h or ((1.05 if title else .5) + .46 * n + (.75 if extra else 0)) * s
    g = VGroup(box(w, h, col, "#0E1A2B", 1, p, .16, 3.0))
    y = p[1] + h / 2
    if title:
        t = Text("SKILL.md", font=MONO, font_size=30 * s, color=col, weight=BOLD).move_to(P(p[0], y - .36 * s))
        g.add(t, quiet(Line(P(p[0] - w / 2 + .2 * s, y - .68 * s), P(p[0] + w / 2 - .2 * s, y - .68 * s)).set_stroke(col, 1.6, .6)))
        y -= .68 * s
    if not blank:
        for i in range(n):
            yy = y - (.34 + .46 * i) * s
            on = lit is None or i < lit
            c = C_RED if bad == i else (col if on else C_DIM)
            g.add(bolt(P(p[0] - w / 2 + .36 * s, yy + .02 * s), c, .62 * s))
            ln = RoundedRectangle(corner_radius=.05 * s, width=(1.9 - .28 * (i % 3)) * s, height=.12 * s).set_fill(c if bad == i else ("#A8BCD6" if on else C_DIM), .9).set_stroke(width=0)
            g.add(ln.move_to(P(p[0] - w / 2 + .68 * s, yy), aligned_edge=LEFT))
    if extra:
        txt, c = extra
        t = B(txt, 0.040, c).move_to(P(p[0], p[1] - h / 2 + .42 * s))
        g.add(t, quiet(Line(P(p[0] - w / 2 + .2 * s, p[1] - h / 2 + .78 * s), P(p[0] + w / 2 - .2 * s, p[1] - h / 2 + .78 * s)).set_stroke(c, 1.6, .7)))
    return g


def tape(pos, s=1.0, n=5, col=C_TAPE):
    """一捲錄影帶：捲盤＋拉出來的底片（n 格）。"""
    p = np.array(pos, dtype=float)
    r = VGroup(Circle(radius=.62).set_fill("#251C3A", 1).set_stroke(col, 3.4), Circle(radius=.4).set_stroke(col, 1.6, .6), Circle(radius=.16).set_fill(col, 1).set_stroke(width=0))
    quiet(r[1:])
    strip = VGroup()
    for i in range(n):
        f = RoundedRectangle(corner_radius=.04, width=.56, height=.52).set_fill("#251C3A", 1).set_stroke(col, 2.2).move_to(P(.55 + .56 * i + .28, -.36))
        strip.add(f, quiet(VGroup(*[Line(P(-.16, y), P(.16 - .1 * ((i + k) % 2), y)).set_stroke(col, 2, .8).shift(f.get_center()) for k, y in enumerate((.12, 0, -.12))])))
    g = VGroup(strip, r).scale(s, about_point=ORIGIN)
    g.move_to(p)
    return g


def books(pos, n=3, s=1.0, col=C_KNOW, op=1.0):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(n):
        w = (1.5 + .22 * ((i * 7) % 3 - 1)) * s
        b = RoundedRectangle(corner_radius=.05 * s, width=w, height=.3 * s).set_fill(col, (.95 if i % 2 == 0 else .7) * op).set_stroke(DARK_BG, 1.5)
        b.move_to(p + P(.07 * ((i * 5) % 3 - 1) * s, (.15 + .32 * i) * s))
        g.add(b, quiet(Line(b.get_left() + RIGHT * .18 * s + UP * .13 * s, b.get_left() + RIGHT * .18 * s + DOWN * .13 * s).set_stroke(DARK_BG, 2.5)))
    return g


def tower(pos, pct, col, full=4.0, w=1.7, unit=1.5, vmax=65.7, ghost=False, seams=None):
    """岩釘塔：每層代表 1.5 個百分點，總高和百分比成正比。pos＝底部中心。"""
    p = np.array(pos, dtype=float)
    h = full * pct / vmax
    if ghost:
        return quiet(DashedVMobject(RoundedRectangle(corner_radius=.08, width=w, height=h).move_to(p + UP * h / 2), num_dashes=40).set_stroke(GREY, 2.6))
    n = max(1, round(pct / unit))
    g = VGroup()
    for i in range(n):
        hh = h / n
        g.add(Rectangle(width=w, height=hh * .78).set_fill(col, .95 if i % 2 == 0 else .72).set_stroke(width=0).move_to(p + UP * hh * (i + .5)))
    if seams:
        for f in seams:
            g.add(quiet(Line(p + P(-w / 2 - .12, h * f), p + P(w / 2 + .12, h * f)).set_stroke(DARK_BG, 7)))
    return g


def ticket(pos, ok=None, s=1.0):
    """一筆執行紀錄：ok=True 綠勾、False 紅叉、None 看不出來。"""
    p = np.array(pos, dtype=float)
    c = {True: C_GREEN, False: C_RED, None: GREY}[ok]
    g = VGroup(box(1.0 * s, 1.35 * s, c, {True: C_GREEN_BG, False: C_RED_BG, None: "#1A2233"}[ok], 1, p, .1, 2.8))
    for k, y in enumerate((-.22, -.42)):
        g.add(quiet(Line(p + P(-.3, y) * s, p + P(.3 - .15 * k, y) * s).set_stroke(c, 3, .55)))
    if ok is None:
        g.add(quiet(Line(p + P(-.3, .28) * s, p + P(.3, .28) * s).set_stroke(c, 3, .55)))
    else:
        g.add(quiet((check if ok else cross)(p + UP * .22 * s, c, 1.35 * s)))
    return g


def palette(pos, cols=6, s=1.0, lit=None, gap=.62):
    """六欄配比：左邊五綠、一路換到右邊五紅。lit＝亮的欄位集合。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    for c in range(cols):
        for r in range(5):
            ok = r < 5 - c
            op = 1 if lit is None or c in lit else .22
            g.add(RoundedRectangle(corner_radius=.06 * s, width=.46 * s, height=.42 * s).set_fill(C_GREEN if ok else C_RED, .9 * op).set_stroke(width=0)
                  .move_to(p + P((c - (cols - 1) / 2) * gap, (r - 2) * .5) * s))
    return g


def cells(pos, n, cols, ok, s=1.0, size=.62, gap=.76, shown=None):
    """n 格成績板；ok(i) 決定綠勾或紅叉。"""
    p = np.array(pos, dtype=float)
    rows = int(np.ceil(n / cols))
    g = VGroup()
    for i in range(n):
        r, c = divmod(i, cols)
        q = p + P((c - (cols - 1) / 2) * gap, ((rows - 1) / 2 - r) * gap) * s
        o = ok(i)
        col = C_GREEN if o else C_RED
        if o is None:
            col = C_DIM
        g.add(RoundedRectangle(corner_radius=.08 * s, width=size * s, height=size * s).set_fill(col, .2).set_stroke(col, 2.4).move_to(q))
        if o is not None:
            g.add(quiet((check if o else cross)(q, col, .85 * s * size / .62)))
    return g


def mini_card(p, col=GREY, s=1.0, fill="#182236", op=1.0):
    c = RoundedRectangle(corner_radius=.04 * s, width=.36 * s, height=.32 * s).set_fill(fill, op).set_stroke(col, 1.8 * max(.8, s), op).move_to(p)
    l = quiet(Line(np.array(p) + P(-.1, .03) * s, np.array(p) + P(.1, .03) * s).set_stroke(col, 1.8, .8 * op))
    return VGroup(c, l)


def peg_wall(pos, n=100, cols=20, s=1.0, gold=None, touched=(), w=None, h=None):
    """工具牆：掛著 n 張路線卡。gold＝正解的索引；touched＝被碰過的。"""
    p = np.array(pos, dtype=float)
    rows = int(np.ceil(n / cols))
    dx, dy = .46 * s, .44 * s
    ww, hh = w or (cols * dx + .5), h or (rows * dy + .5)
    g = VGroup(box(ww, hh, ROCK_E, "#0D1524", 1, p, .16, 2.6))
    for i in range(n):
        r, c = divmod(i, cols)
        q = p + P((c - (cols - 1) / 2) * dx, ((rows - 1) / 2 - r) * dy)
        if i == gold:
            g.add(mini_card(q, C_AMBER, s, "#4A3A0C"))
        elif i in touched:
            g.add(mini_card(q, C_SKILL, s, "#1B3A52"))
        else:
            g.add(mini_card(q, C_SKILL if gold is None else GREY, s, op=1 if gold is None else .6))
    return g


def basket(pos, n=9, s=1.0, gold=True):
    """籃子：裡面有一張金卡和 n 張灰卡。"""
    p = np.array(pos, dtype=float)
    g = VGroup()
    cols = 6
    for i in range(n + (1 if gold else 0)):
        r, c = divmod(i, cols)
        q = p + P((c - (cols - 1) / 2) * .44, -.62 + r * .4) * s
        if gold and i == 2:
            g.add(mini_card(q, C_AMBER, 1.1 * s, "#4A3A0C"))
        else:
            g.add(mini_card(q, "#94A3B8", 1.1 * s, "#1E293B"))
    rim = VMobject().set_points_as_corners([p + P(-1.65, .35) * s, p + P(-1.4, -1.0) * s, p + P(1.4, -1.0) * s, p + P(1.65, .35) * s]).set_stroke(C_WHITE, 4.5)
    g.add(quiet(rim))
    return g


def fail_map(pos, w=6.6, h=4.6, n=18, seed=5, dead=False):
    """只有叉叉的岩壁地圖；dead＝加上幾段斷掉的虛線路。"""
    rng = np.random.default_rng(seed)
    p = np.array(pos, dtype=float)
    g = VGroup(box(w, h, ROCK_E, "#121B2C", 1, p, .12, 3))
    for k in range(5):      # 等高線
        y0 = -h / 2 + h * (k + 1) / 6
        pts = [p + P(-w / 2 + .15 + (w - .3) * t, y0 + .22 * np.sin(5 * t + k * 1.3)) for t in np.linspace(0, 1, 9)]
        g.add(rope(pts, ROCK_E, 1.8, .7))
    spots = []
    while len(spots) < 24:
        q = P(rng.uniform(-w / 2 + .45, w / 2 - .45), rng.uniform(-h / 2 + 1.0, h / 2 - .4))
        if all(np.linalg.norm(q - o) > .72 for o in spots):
            spots.append(q)
        elif rng.random() < .002:
            break
    spots = sorted(spots, key=lambda q: rng.random())
    if dead:
        clear = [q for q in spots[:n] if not any(o[1] < q[1] - .1 and -.45 < o[0] - q[0] < .95 for o in spots[:n])]
        low = [q for q in clear if q[1] > -h / 2 + 1.05]
        low = sorted(low, key=lambda q: q[0])
        for q in low:                              # 每條路都從底下出發，斷在一個叉叉前
            pts = [p + P(q[0] + .55, -h / 2 + .12), p + P(q[0] + .1, (q[1] - h / 2) / 2), p + P(q[0] + .06, q[1] - .3)]
            g.add(quiet(DashedVMobject(VMobject().set_points_smoothly(pts), num_dashes=11).set_stroke(C_WHITE, 4, .85)))
    for q in spots[:n]:
        g.add(quiet(cross(p + q, C_RED, 1.25)))
    return g


def mountain(pos, w=4.6, h=4.0, seed=1, col=ROCK_E):
    """一座山；g.peak 是山頂。pos＝底部中心。"""
    rng = np.random.default_rng(seed)
    p = np.array(pos, dtype=float)
    peak = P(rng.uniform(-.12, .12) * w, h)
    L = [P(-w / 2, 0), P(-w * .33, h * .38), P(-w * .2, h * .55), peak]
    R = [P(w / 2, 0), P(w * .34, h * .32), P(w * .17, h * .66), peak]
    body = Polygon(*L, *R[:-1][::-1]).set_fill(ROCK, 1).set_stroke(col, 2.8).shift(p)
    g = VGroup(body)
    m = P(0, h * .3)
    for a, b, o in ((L[0], L[1], .5), (L[1], L[2], .8), (L[2], peak, .55), (R[0], R[1], .15), (R[1], R[2], .3)):
        g.add(quiet(Polygon(a, b, m).set_fill(ROCK_L, o).set_stroke(width=0).shift(p)))
    g.peak = p + peak
    g.side = [p + x for x in (P(-w * .36, h * .14), P(-w * .25, h * .34), P(-w * .15, h * .52), P(-w * .06, h * .74))]
    return g


def node(text, pos, col, w=2.3, h=.95, frac=.044, on=True):
    return VGroup(box(w, h, col if on else C_DIM, "#152033", 1, pos, .16, 3), B(text, frac, C_WHITE if on else C_SUB).move_to(pos))


# ---------------- 結帳時間條：總長照比例（915／712／上限 800），分段是示意、不標數字 ----------------
LX0, LW = -3.35, 8.6      # 0 毫秒的 x、1000 毫秒的寬
MS = {"user": 337, "conf": 540, "prof": 375}


def lx(ms):
    return LX0 + LW * ms / 1000


def lane_bar(a, b, y, col, h=.4):
    w = lx(b) - lx(a)
    return RoundedRectangle(corner_radius=.09, width=w, height=h).set_fill(col, .92).set_stroke(width=0).move_to(P((lx(a) + lx(b)) / 2, y))


def limit_line(y0, y1):
    return quiet(DashedLine(P(lx(800), y0), P(lx(800), y1), dash_length=.14).set_stroke(C_WHITE, 3))


def ci_row(y, lo, hi, mean, col, unit=.42, x0=-1.2, h=.5, over=None):
    """信賴區間橫桿：x0 是零線；over＝越過零線那一段的顏色。"""
    X = lambda v: x0 + v * unit
    g = VGroup(RoundedRectangle(corner_radius=.12, width=X(hi) - X(lo), height=h).set_fill(col, .45).set_stroke(col, 2.6).move_to(P((X(lo) + X(hi)) / 2, y)))
    if over and lo < 0:
        g.add(quiet(Rectangle(width=X(0) - X(lo) - .05, height=h - .06).set_fill(over, .95).set_stroke(width=0).move_to(P((X(lo) + X(0)) / 2, y))))
    g.add(quiet(Line(P(X(mean), y - h * .75), P(X(mean), y + h * .75)).set_stroke(C_WHITE, 6)))
    return g


def machine(pos, state="idle", s=1.0):
    """執行機：左邊入口、上面一盞燈。state：idle／ok／jam。"""
    p = np.array(pos, dtype=float)
    c = {"idle": C_SUB, "ok": C_GREEN, "jam": C_AMBER}[state]
    g = VGroup(box(2.7 * s, 2.5 * s, c, "#121C2E", 1, p, .22, 3.4))
    g.add(quiet(Rectangle(width=.16 * s, height=1.3 * s).set_fill("#05080F", 1).set_stroke(c, 3).move_to(p + LEFT * 1.35 * s)))
    g.add(quiet(Circle(radius=.27 * s).set_fill(c, 1 if state != "idle" else .4).set_stroke(DARK_BG, 3).move_to(p + UP * .66 * s)))
    for q, r, k in ((P(-.36, -.34), .42, 8), (P(.42, -.48), .3, 7)):
        t = VGroup(*[Rectangle(width=.13 * s, height=.17 * s).set_fill("#5B6B86", 1).set_stroke(width=0).move_to(UP * r * s).rotate(TAU * i / k, about_point=ORIGIN) for i in range(k)],
                   Circle(radius=r * .9 * s).set_fill("#5B6B86", 1).set_stroke(width=0), Circle(radius=r * .34 * s).set_fill("#121C2E", 1).set_stroke(width=0))
        g.add(quiet(t.shift(p + q * s)))
    if state == "jam":
        g.add(B("？", .06, C_AMBER).move_to(p + P(.85, .66) * s))
    return g


def cmd(text, pos, col=C_GREEN, w=None, fs_=26):
    t = Text(text, font=MONO, font_size=fs_, color=C_WHITE)
    b = box(w or t.width + .75, .72, col, CARD_BG2, 1, pos, .12, 2.6)
    return VGroup(b, t.move_to(b))


def slip(text, pos, col=C_AMBER, frac=.044):
    t = B(text, frac, C_WHITE)
    b = box(t.width + .7, t.height + .5, col, C_AMBER_BG if col == C_AMBER else "#1A2233", 1, pos, .1, 2.6)
    return VGroup(b, t.move_to(b))


def gate(pos, s=1.0, ok=None, label=None):
    """驗證閘門：門框＋上方的燈（ok True 綠／False 紅／None 未亮）。"""
    p = np.array(pos, dtype=float)
    c = {True: C_GREEN, False: C_RED, None: C_SUB}[ok]
    g = VGroup(quiet(VGroup(Line(p + P(-.75, -1.1) * s, p + P(-.75, .9) * s), Line(p + P(.75, -1.1) * s, p + P(.75, .9) * s)).set_stroke(c, 8)),
               box(1.9 * s, .62 * s, c, "#121C2E", 1, p + UP * 1.1 * s, .14, 3.2))
    g.add(quiet(VGroup(*[Circle(radius=.17 * s).set_fill(cc, 1 if on else .18).set_stroke(width=0).move_to(p + P(x, 1.1) * s)
                         for x, cc, on in ((-.35, C_GREEN, ok is True), (.35, C_RED, ok is False))])))
    if label:
        g.add(B(label, .042, C_WHITE).move_to(p + UP * 1.72 * s))
    return g


def judge(pos, s=1.0):
    """LLM 裁判：放大鏡裡有一顆 AI 眼睛。"""
    p = np.array(pos, dtype=float)
    g = VGroup(quiet(Line(p + P(.55, -.55) * s, p + P(1.15, -1.15) * s).set_stroke(C_WHITE, 12)),
               Circle(radius=.8 * s).set_fill("#121C2E", 1).set_stroke(C_WHITE, 6).move_to(p))
    g.add(quiet(VGroup(*[Dot(p + P(x, .08) * s, radius=.11 * s, color=C_AMBER) for x in (-.27, .27)], Line(p + P(-.22, -.32) * s, p + P(.22, -.32) * s).set_stroke(C_AMBER, 4))))
    return g


def vb(x, base, val, unit, col, w=.85, op=.95):
    """直條：底在 base，高＝val × unit。"""
    h = max(.05, val * unit)
    return RoundedRectangle(corner_radius=min(.07, h / 2), width=w, height=h).set_fill(col, op).set_stroke(width=0).move_to(P(x, base + h / 2))


def hb(x0, y, val, unit, col, h=.5, op=.95):
    w = max(.08, val * unit)
    return RoundedRectangle(corner_radius=min(.1, w / 2), width=w, height=h).set_fill(col, op).set_stroke(width=0).move_to(P(x0 + w / 2, y))


def dice(pos, s=1.0, k=1):
    p = np.array(pos, dtype=float)
    g = VGroup(RoundedRectangle(corner_radius=.14 * s, width=1.0 * s, height=1.0 * s).set_fill("#E9EEF6", 1).set_stroke(width=0).move_to(p))
    dots = {1: [(0, 0)], 3: [(-.25, .25), (0, 0), (.25, -.25)], 5: [(-.25, .25), (.25, .25), (0, 0), (-.25, -.25), (.25, -.25)]}[k]
    g.add(quiet(VGroup(*[Dot(p + P(*d) * s, radius=.09 * s, color=DARK_BG) for d in dots])))
    return g


def window(pos, w, h, title, col=C_SUB):
    p = np.array(pos, dtype=float)
    g = VGroup(box(w, h, col, CARD_BG2, 1, p, .16, 2.8))
    g.add(quiet(VGroup(*[Dot(p + P(-w / 2 + .32 + .22 * i, h / 2 - .28), radius=.06, color=c) for i, c in enumerate(("#FF5F56", "#FFBD2E", "#27C93F"))])))
    if title:
        g.add(B(title, .044, C_WHITE).move_to(p))
    return g


def plumb_at(p, scale=0.38, curled=False, mood="neutral"):
    pl = Plumb(scale, top_y=4.9).place(p)
    pl.set_mood(mood)
    if curled:
        pl.rope.become(pl._question_rope())
    return pl


def quiet_group(*ms):
    return quiet(VGroup(*ms))


def film(x0, x1, y, col=C_TAPE, h=.62, seed=0):
    """一長條底片（從 x0 拉到 x1），每格裡有兩三行紀錄。"""
    g = VGroup()
    n = int((x1 - x0) / .72)
    rng = np.random.default_rng(seed)
    for i in range(n):
        p = P(x0 + .72 * (i + .5), y)
        g.add(RoundedRectangle(corner_radius=.05, width=.7, height=h).set_fill("#251C3A", 1).set_stroke(col, 2.4).move_to(p))
        for k in range(3):
            w_ = rng.uniform(.16, .46)
            g.add(Line(p + P(-.24, .15 - .15 * k), p + P(-.24 + w_, .15 - .15 * k)).set_stroke(col, 2.4, .75))
    return quiet(g)


def pillar(x, base, h, col, w=2.3):
    """岩柱：長條圖的柱子長成一根岩柱，上面可以站人。"""
    g = VGroup(Rectangle(width=w, height=h).set_fill(col, .92).set_stroke(width=0).move_to(P(x, base + h / 2)))
    g.add(quiet(Polygon(P(x - w / 2, base), P(x - w / 2, base + h), P(x - w / 5, base + h), P(x - w / 3, base + h * .45), P(x - w / 4, base)).set_fill("#FFFFFF", .10).set_stroke(width=0)))
    return g


def fog(x, y, s=1.0):
    return quiet(VGroup(*[Ellipse(width=ww * s, height=.6 * s).set_fill("#94A3B8", .2).set_stroke(width=0).move_to(P(x + dx * s, y + dy * s))
                          for dx, dy, ww in ((-.6, -.7, 4.6), (.7, 0, 3.8), (-.2, .7, 3.0))]))
