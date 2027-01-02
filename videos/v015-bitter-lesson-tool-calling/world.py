"""v015 JSON vs 寫程式呼叫工具：終端機廚房（Dark Terminal × Bento，2D 連續空間）。

座標：鏡頭 CAM＝主畫面中心在原點、寬 14；可用區 x ±6.2、y ±2.75，條件小字放 FOOT_Y。
前半是通用元件（部分沿用 v014），後半是本片道具：
kitchen_bg、agent（機制角色「小端」：終端機頭的機器人）、slip（JSON 呼叫單）、sheet（Python 腳本）、stub（介面檔）、
machine（工具機）、knife（菜刀＋刀套）、order（點菜單）、chip（受測模型）、clipboard、cave（回音洞）、barrier（柵欄）、
belt（輸送帶）、bubble2（討論泡泡）、padlock、axis_n（並行數軸）。
"""
from kit import *  # noqa: F401,F403

DARK_BG, CARD_BG, CARD_BG2 = "#090D16", "#111827", "#0D1321"
C_WHITE, C_SUB, C_DIM, GREY = "#F8FAFC", "#A3B1C6", "#475569", "#64748B"
C_JSON, C_PTC, C_BUG, C_TRAP = "#FF9F5A", "#7EC8F2", "#C9A7FF", "#FF8FB1"      # 概念色（design.md 第 3 節）
C_GOOD, C_BAD, C_KEY = "#34D399", "#FF5D6C", "#FBBF24"
C_BOT, EDGE = "#D5DEEA", "#33435E"
MONO = "Menlo"
CAM = (ORIGIN, 14.0)
FOOT_Y = -2.72


def P(x, y, z=0.0):
    return np.array([x, y, 0.0])


def quiet(m):
    """細線、四肢這類裝飾：不參加版面檢查。"""
    for x in m.get_family():
        x.nocheck = True
    return m


def trav(g):
    g.travel = True
    return g


def box(w, h, col, fill=None, op=1.0, pos=ORIGIN, r=0.14, sw=2.6):
    return RoundedRectangle(corner_radius=min(r, w / 2, h / 2), width=w, height=h).set_fill(fill or CARD_BG, op).set_stroke(col, sw).move_to(pos)


def lbl(t, pos, col=C_WHITE, frac=.048):
    return B(t, frac, col).move_to(pos)


def big(t, pos, col=C_WHITE, frac=.075):
    return B(t, frac, col).move_to(pos)


def mono(t, size=26, col=C_WHITE, bold=False):
    m = Text(t, font=MONO, font_size=size, color=col, weight=BOLD if bold else NORMAL)
    return m


def pill(t, col, pos, frac=.045, op=.2):
    x = B(t, frac, C_WHITE)
    b = RoundedRectangle(corner_radius=.16, width=x.width + .5, height=x.height + .3).set_fill(col, op).set_stroke(col, 2.6)
    return VGroup(b, x.move_to(b)).move_to(pos)


def foot(t):
    m = T(t, .038, C_SUB).move_to(P(0, FOOT_Y))
    m.chrome = True
    return m


def fade(m, f=.25):
    for s in m.family_members_with_points():
        s.set_fill(opacity=s.get_fill_opacity() * f)
        s.set_stroke(opacity=s.get_stroke_opacity() * f)
    return m


def check(pos, col=C_GOOD, s=1.0):
    p = np.array(pos, dtype=float)
    m = VMobject().set_points_as_corners([p + P(-.18, 0) * s, p + P(-.04, -.15) * s, p + P(.22, .19) * s]).set_stroke(col, 6 * min(1.6, max(.7, s)))
    m.set_z_index(2)
    return quiet(m)


def cross(pos, col=C_BAD, s=1.0):
    p = np.array(pos, dtype=float)
    g = VGroup(Line(p + P(-.16, .16) * s, p + P(.16, -.16) * s), Line(p + P(-.16, -.16) * s, p + P(.16, .16) * s)).set_stroke(col, 6 * min(1.6, max(.7, s)))
    g.set_z_index(2)
    return quiet(g)


def arrow(a, b, col=C_SUB, sw=4.0):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0], 0])
    L_ = .24 + sw * .012
    return quiet(VGroup(Line(a, b - d * L_ * .8).set_stroke(col, sw), Polygon(b, b - d * L_ + n * L_ * .55, b - d * L_ - n * L_ * .55).set_fill(col, 1).set_stroke(width=0)))


def dashed(a, b, col=C_SUB, sw=3.0):
    return quiet(DashedLine(a, b, dash_length=.13).set_stroke(col, sw))


def kitchen_bg(accent=C_PTC, pos=UR * 2.5):
    """背景：低對比磚牆＋柔光。整塊 18×11，鏡頭平移時前後兩站剛好相接。"""
    g = VGroup(Rectangle(width=18, height=11).set_fill(DARK_BG, 1).set_stroke(width=0))
    for r in range(12):
        y = -5.5 + 11 * r / 11
        g.add(Line(P(-9, y), P(9, y)).set_stroke("#16213A", 1.6, .6))
        for c in range(7):
            x = -9 + 3 * c + (1.5 if r % 2 else 0)
            if x <= 9 and r < 11:
                g.add(Line(P(x, y), P(x, y + 1)).set_stroke("#16213A", 1.6, .6))
    for k in range(12):
        g.add(Circle(radius=.5 + .36 * k).set_fill(accent, .0085).set_stroke(width=0).move_to(pos))
    g.set_z_index(-10)
    return quiet(g)


def counter(y=-1.9, x0=-6.1, x1=6.1):
    """流理臺：道具站在上面。"""
    return quiet(VGroup(Line(P(x0, y), P(x1, y)).set_stroke("#4B5F82", 5), Line(P(x0 + .25, y - .16), P(x1 - .25, y - .16)).set_stroke(EDGE, 3)))


# ---------------- 機制角色「小端」：頭是終端機螢幕的機器人 ----------------
def agent(pos, s=1.0, mood="neutral", pose="stand", hat=False, flip=False, col=C_BOT):
    p = np.array(pos, dtype=float)
    sw = max(2.6, 5 * s)
    g = VGroup()
    arms = {"stand": ((-.66, -.78), (.66, -.78)), "hold": ((.45, -.62), (.82, -.52)), "shrug": ((-.92, -.28), (.92, -.28)),
            "cheer": ((-.82, .3), (.82, .3)), "point": ((-.66, -.78), (.98, -.25))}[pose]
    limbs = VGroup()
    for (x, y), sx in zip(arms, (-1, 1)):
        a = P(sx * .34, -.5)
        limbs.add(VMobject().set_points_as_corners([a, P((a[0] + x) / 2 + sx * .1, (a[1] + y) / 2 - .06), P(x, y)]).set_stroke(col, sw), Dot(P(x, y), radius=.09, color=col))
    for sx in (-1, 1):
        limbs.add(Line(P(sx * .17, -.98), P(sx * .2, -1.32)).set_stroke(col, sw), Line(P(sx * .2, -1.32), P(sx * .36, -1.32)).set_stroke(col, sw))
    g.add(quiet(limbs))
    g.add(RoundedRectangle(corner_radius=.14, width=.76, height=.66).set_fill("#8FA0B8", 1).set_stroke(col, sw * .6).move_to(P(0, -.7)))
    g.add(quiet(Text(">_", font=MONO, font_size=20, color=DARK_BG, weight=BOLD).move_to(P(0, -.7))))
    g.add(RoundedRectangle(corner_radius=.16, width=1.3, height=.94).set_fill(col, 1).set_stroke(width=0).move_to(P(0, .15)))
    g.add(quiet(RoundedRectangle(corner_radius=.1, width=1.08, height=.72).set_fill("#0B1220", 1).set_stroke(width=0).move_to(P(0, .15))))
    if hat:
        g.add(quiet(VGroup(*[Circle(radius=r).set_fill("#FFFFFF", 1).set_stroke(width=0).move_to(P(x, y)) for x, y, r in ((-.27, .98, .23), (.27, .98, .23), (0, 1.08, .27))],
                           Rectangle(width=.8, height=.34).set_fill("#FFFFFF", 1).set_stroke(width=0).move_to(P(0, .77)),
                           Line(P(-.4, .68), P(.4, .68)).set_stroke("#B8C4D6", 3))))
    eyes, ec = VGroup(), {"bad": C_BAD}.get(mood, "#B5F26A")
    for x in (-.25, .25):
        c = P(x, .17)
        if mood == "happy":
            e = ArcBetweenPoints(c + P(-.11, -.04), c + P(.11, -.04), angle=-PI * .75).set_stroke(ec, sw)
        elif mood == "bad":
            e = VGroup(Line(c + P(-.09, .09), c + P(.09, -.09)), Line(c + P(-.09, -.09), c + P(.09, .09))).set_stroke(ec, sw)
        elif mood == "wow":
            e = Circle(radius=.11).set_stroke(ec, sw * .8).move_to(c)
        elif mood == "think":
            e = Dot(c + P(.06, .1), radius=.09, color=ec)
        elif mood == "flat":
            e = Line(c + P(-.11, 0), c + P(.11, 0)).set_stroke(ec, sw)
        elif mood == "sweat":
            e = VMobject().set_points_as_corners([c + P(-.09, .08), c + P(.05, 0), c + P(-.09, -.08)] if x < 0 else [c + P(.09, .08), c + P(-.05, 0), c + P(.09, -.08)]).set_stroke(ec, sw)
        else:
            e = Dot(c, radius=.1, color=ec)
        eyes.add(e)
    g.add(quiet(eyes))
    if mood in ("sweat", "bad"):
        g.add(quiet(VGroup(*[Polygon(c + P(0, .14), c + P(.075, -.02), c + P(0, -.1), c + P(-.075, -.02)).set_fill("#7DD3FC", 1).set_stroke(width=0)
                             for c in (P(.82, .5), P(.96, .2))])))
    g.is_climber = True          # 引擎用：會走動、換表情的主角
    if flip:
        g.flip(UP, about_point=ORIGIN)
        g[2].flip(UP)
    g.scale(s, about_point=ORIGIN).shift(p)
    return trav(g)


# ---------------- 兩派的主道具 ----------------
def slip(pos, s=1.0, col=C_JSON, rows=2, text=None, angle=0):
    """JSON 呼叫單：大括號夾住幾行參數。"""
    p = np.array(pos, dtype=float)
    w, h = 1.9 * s, (.62 + .3 * rows) * s
    g = VGroup(box(w, h, col, "#2A1B10", 1, p, .12, 3))
    for t, sx in (("{", -1), ("}", 1)):
        g.add(quiet(mono(t, 54 * s, col, True).move_to(p + P(sx * .68 * s, 0))))
    if text:
        g.add(mono(text, 28 * s, C_WHITE, True).move_to(p))
    else:
        for i in range(rows):
            g.add(quiet(RoundedRectangle(corner_radius=.04 * s, width=(.82 - .2 * (i % 2)) * s, height=.1 * s).set_fill("#FFD2AE", .95).set_stroke(width=0)
                        .move_to(p + P(-.41 * s, ((rows - 1) / 2 - i) * .3 * s), aligned_edge=LEFT)))
    return g.rotate(angle * DEGREES) if angle else g


CODE = ((0, .55, C_BUG), (0, .8, C_PTC), (.24, 1.15, "#D7E3F4"), (.24, .85, "#D7E3F4"), (.24, 1.0, "#D7E3F4"), (0, .7, C_PTC))


def sheet(pos, s=1.0, col=C_PTC, n=6, name=None, angle=0):
    """一支 Python 腳本：縮排的程式行。"""
    p = np.array(pos, dtype=float)
    top = .52 if name else .22
    w, h = 2.3 * s, (top + .3 * n + .12) * s
    g = VGroup(box(w, h, col, "#0C1D2E", 1, p, .14, 3))
    y0 = p[1] + h / 2
    if name:
        g.add(mono(name, 24 * s, col, True).move_to(P(p[0], y0 - .29 * s)))
    for i in range(n):
        ind, ln, c = CODE[i % 6]
        g.add(quiet(RoundedRectangle(corner_radius=.05 * s, width=ln * s, height=.12 * s).set_fill(c, .95).set_stroke(width=0)
                    .move_to(P(p[0] - .92 * s + ind * s, y0 - (top + .14 + .3 * i) * s), aligned_edge=LEFT)))
    return g.rotate(angle * DEGREES) if angle else g


def terminal(pos, w, h, lines=(), col=EDGE, size=26):
    """終端機視窗；lines＝[(文字, 顏色)]。"""
    p = np.array(pos, dtype=float)
    g = VGroup(box(w, h, col, CARD_BG2, 1, p, .16, 3))
    y = p[1] + h / 2 - .28
    g.add(quiet(VGroup(*[Dot(P(p[0] - w / 2 + .32 + .22 * i, y), radius=.07, color=c) for i, c in enumerate(("#FF5F56", "#FFBD2E", "#27C93F"))],
                       Line(P(p[0] - w / 2, y - .24), P(p[0] + w / 2, y - .24)).set_stroke(col, 1.6, .6))))
    if lines:
        t = VGroup(*[mono(a, size, c, True) for a, c in lines]).arrange(DOWN, aligned_edge=LEFT, buff=.24)
        t.move_to(P(p[0] - w / 2 + .4, p[1] - .26), aligned_edge=LEFT)
        g.add(*t)
    return g


def gear(p, r, k=8, col="#6B7C99", hole="#121C2E"):
    t = VGroup(*[Rectangle(width=r * .32, height=r * .42).set_fill(col, 1).set_stroke(width=0).move_to(UP * r).rotate(TAU * i / k, about_point=ORIGIN) for i in range(k)],
               Circle(radius=r * .9).set_fill(col, 1).set_stroke(width=0), Circle(radius=r * .34).set_fill(hole, 1).set_stroke(width=0))
    t.is_gear = True
    return quiet(t.shift(np.array(p, dtype=float)))


def machine(pos, s=1.0, state="idle", label=None):
    """工具機：左邊有入口、上面一盞燈。state：idle／ok／bad／off。"""
    p = np.array(pos, dtype=float)
    c = {"idle": C_SUB, "ok": C_GOOD, "bad": C_BAD, "off": C_DIM}[state]
    g = VGroup(box(2.5 * s, 2.4 * s, c, "#121C2E", 1, p, .24, 3.6))
    g.add(quiet(Rectangle(width=.18 * s, height=1.2 * s).set_fill("#04070D", 1).set_stroke(c, 3).move_to(p + LEFT * 1.25 * s)))
    g.add(quiet(Circle(radius=.2 * s).set_fill(c, .35 if state in ("idle", "off") else 1).set_stroke(DARK_BG, 2).move_to(p + P(.82, .82) * s)))
    gc = "#33415C" if state == "off" else "#6B7C99"
    g.add(gear(p + P(-.28, .05) * s, .46 * s, 8, gc), gear(p + P(.52, -.18) * s, .32 * s, 7, gc))
    if label:
        g.add(B(label, .042, C_WHITE).move_to(p + P(0, -.86) * s))
    return g


def data_card(pos, s=1.0, col="#8FB4D9", done=False):
    """一筆資料。"""
    p = np.array(pos, dtype=float)
    g = VGroup(box(.78 * s, .92 * s, C_GOOD if done else col, "#12243A", 1, p, .1, 2.6))
    for i in range(2):
        g.add(quiet(Line(p + P(-.22, -.06 - .2 * i) * s, p + P(.22 - .12 * i, -.06 - .2 * i) * s).set_stroke(C_GOOD if done else col, 3, .8)))
    g.add(check(p + P(0, .22) * s, C_GOOD, .75 * s) if done else quiet(Circle(radius=.1 * s).set_stroke(col, 3).move_to(p + P(0, .22) * s)))
    return g


# ---------------- 比喻道具 ----------------
def knife(pos, s=1.0, sheath=False, angle=0):
    """菜刀；sheath＝還套著塑膠刀套（紫＝Bug 的顏色）。"""
    blade = Polygon(P(-1.5, .02), P(-1.3, -.42), P(.55, -.42), P(.55, .32), P(-1.1, .32)).set_fill("#DCE6F2", 1).set_stroke("#8FA0B8", 2)
    shine = quiet(Line(P(-1.05, .16), P(.35, .16)).set_stroke("#FFFFFF", 3, .9))
    handle = RoundedRectangle(corner_radius=.1, width=1.05, height=.32).set_fill("#7A5A3C", 1).set_stroke("#A67C52", 2).move_to(P(1.08, .12))
    g = VGroup(blade, shine, handle, quiet(VGroup(*[Dot(P(x, .12), radius=.04, color="#E9D8C2") for x in (.8, 1.08, 1.36)])))
    if sheath:
        g.add(RoundedRectangle(corner_radius=.12, width=2.35, height=1.02).set_fill(C_BUG, .62).set_stroke(C_BUG, 4).move_to(P(-.52, -.05)),
              quiet(VGroup(*[Line(P(x, -.4), P(x + .3, .3)).set_stroke("#FFFFFF", 3, .35) for x in (-1.4, -.9, -.4, .1)])))
    g.rotate(angle * DEGREES, about_point=ORIGIN).scale(s, about_point=ORIGIN).shift(np.array(pos, dtype=float))
    return g


def carrot(pos, s=1.0, cut=0):
    """紅蘿蔔；cut＝切下來的片數。"""
    g = VGroup()
    L_ = 1.9 - .34 * cut
    hh = lambda x: .05 + .27 * x / 1.9          # 尖端在左、葉子長在粗的那一端（成片審第 1 輪）
    g.add(Polygon(P(0, hh(.34 * cut)), P(0, -hh(.34 * cut)), P(L_, -hh(1.9)), P(L_, hh(1.9))).set_fill("#F08A3C", 1).set_stroke("#FFB57A", 2).shift(P(.34 * cut * 1.35, 0)))
    for i in range(cut):
        g.add(quiet(Ellipse(width=.2, height=2 * hh(.34 * i + .3)).set_fill("#FFA45C", 1).set_stroke("#FFD0A3", 2).move_to(P(.42 * i, 0))))
    g.add(quiet(VGroup(*[Line(P(.34 * cut * 1.35 + L_, 0), P(.34 * cut * 1.35 + L_ + .32, y)).set_stroke("#6FCF6A", 6) for y in (-.16, 0, .16)])))
    g.move_to(ORIGIN).scale(s).move_to(np.array(pos, dtype=float))
    return g


def order(pos, w=2.6, h=4.4, rows=10, over=0, s=1.0, void=False):
    """點菜單：米色紙，一列一道菜；over＝寫出紙外的列數。"""
    p = np.array(pos, dtype=float)
    paper = Rectangle(width=w, height=h).set_fill("#F4EAD5", 1).set_stroke("#CDBB95", 3).move_to(p)
    g = VGroup(paper)
    dy = (h - .5) / rows
    for i in range(rows + over):
        y = p[1] + h / 2 - .25 - dy * (i + .5)
        c = "#6B5B3E" if i < rows else C_JSON
        ww = w * (.5 + .16 * ((i * 5) % 3) / 2)
        g.add(quiet(RoundedRectangle(corner_radius=.02, width=ww, height=min(.1, dy * .42)).set_fill(c, 1).set_stroke(width=0).move_to(P(p[0] - w * .28, y), aligned_edge=LEFT)),
              quiet(Dot(P(p[0] - w * .38, y), radius=min(.05, dy * .3), color=c)))
    if s != 1.0:
        g.scale(s)
    return g


def chip(pos, s=1.0, col=C_SUB, on=True):
    """一個受測模型：小小的終端機頭。"""
    p = np.array(pos, dtype=float)
    c = col if on else C_DIM
    g = VGroup(RoundedRectangle(corner_radius=.1 * s, width=.72 * s, height=.54 * s).set_fill(c, 1 if on else .35).set_stroke(width=0).move_to(p),
               quiet(RoundedRectangle(corner_radius=.06 * s, width=.56 * s, height=.38 * s).set_fill("#0B1220", 1).set_stroke(width=0).move_to(p)))
    g.add(quiet(VGroup(*[Dot(p + P(x, .01) * s, radius=.05 * s, color=c) for x in (-.12, .12)])))
    return g


def clipboard(pos, w=3.0, h=3.6, rows=4, ticks=4, s=1.0):
    """表單夾板。"""
    p = np.array(pos, dtype=float)
    g = VGroup(box(w, h, "#8B6B45", "#F4EAD5", 1, p, .14, 7), quiet(RoundedRectangle(corner_radius=.08, width=w * .36, height=.3).set_fill("#9AA9BF", 1).set_stroke(width=0).move_to(p + P(0, h / 2))))
    dy = (h - .7) / rows
    for i in range(rows):
        y = p[1] + h / 2 - .45 - dy * (i + .5)
        q = P(p[0] - w / 2 + .5, y)
        g.add(quiet(Square(.36).set_stroke("#6B5B3E", 3).move_to(q)))
        g.add(quiet(RoundedRectangle(corner_radius=.04, width=w - 1.35 - .3 * (i % 2), height=.13).set_fill("#A08D68", 1).set_stroke(width=0).move_to(q + RIGHT * .42, aligned_edge=LEFT)))
        if i < ticks:
            g.add(check(q + P(.02, .04), "#1C9A6C", 1.0))
    return g if s == 1.0 else g.scale(s)


def plane(pos, s=1.0, col=C_WHITE, ghost=False):
    m = Polygon(P(1.0, 0), P(.55, .16), P(.2, .16), P(-.25, .72), P(-.5, .72), P(-.25, .16), P(-.7, .14), P(-.92, .4), P(-1.08, .4), P(-.95, 0),
                P(-1.08, -.4), P(-.92, -.4), P(-.7, -.14), P(-.25, -.16), P(-.5, -.72), P(-.25, -.72), P(.2, -.16), P(.55, -.16))
    m.scale(s).move_to(np.array(pos, dtype=float))
    if ghost:
        return quiet(DashedVMobject(m.set_stroke(C_SUB, 4), num_dashes=46))
    return m.set_fill(col, 1).set_stroke(width=0)


def cave(pos, s=1.0):
    """回音洞：丟什麼進去，就原樣彈什麼回來。"""
    p = np.array(pos, dtype=float)
    rock = Polygon(P(-1.9, -1.7), P(-1.75, -.1), P(-1.2, 1.15), P(-.2, 1.7), P(.95, 1.5), P(1.7, .6), P(1.95, -.6), P(1.95, -1.7)).set_fill("#28344B", 1).set_stroke("#5C6F92", 3.4)
    hole = VMobject().set_points_smoothly([P(-1.2, -1.68), P(-1.1, -.35), P(-.35, .55), P(.6, .1), P(.95, -.9), P(.95, -1.68)]).set_fill("#04070D", 1).set_stroke("#5C6F92", 2.4)
    waves = VGroup(*[Arc(radius=r, start_angle=PI * .72, angle=PI * .56, arc_center=P(.45, -.75)).set_stroke(C_TRAP, 4.5, 1 - .22 * i) for i, r in enumerate((.45, .75, 1.05))])
    return VGroup(rock, quiet(hole), quiet(waves)).scale(s, about_point=ORIGIN).shift(p)


def shutter(x, down=False, col=C_TRAP, y0=-1.95, y1=1.45):
    """鐵捲門：立在小端和工具機中間；down＝降到檯面擋住。"""
    g = VGroup(box(1.5, .62, col, "#2B1622", 1, P(x, y1), .1, 3.4))
    n = 9 if down else 2
    h = (y1 - .33 - y0) / 9
    g.add(*[quiet(Rectangle(width=.95, height=h * .86).set_fill("#F8FAFC" if i % 2 else col, 1).set_stroke(DARK_BG, 1.5).move_to(P(x, y1 - .33 - h * (i + .5)))) for i in range(n)])
    g.add(quiet(Circle(radius=.13).set_fill(C_BAD if down else C_GOOD, 1).set_stroke(width=0).move_to(P(x, y1))))
    return g


def belt(y, x0, x1, items=(), s=1.0):
    """輸送帶；items＝放在上面的物件。"""
    g = VGroup(RoundedRectangle(corner_radius=.2, width=x1 - x0, height=.42).set_fill("#2A364D", 1).set_stroke("#5C6F92", 3).move_to(P((x0 + x1) / 2, y)))
    n = int((x1 - x0) / .62)
    g.add(quiet(VGroup(*[Circle(radius=.12).set_fill("#7E90AF", 1).set_stroke(width=0).move_to(P(x0 + (i + .5) * (x1 - x0) / n, y)) for i in range(n)])))
    g.add(*items)
    return g


def bubble2(pos, w=2.0, h=1.1, col=C_JSON, tail=-1, text=None, dots=False):
    """討論泡泡。"""
    p = np.array(pos, dtype=float)
    g = VGroup(quiet(Polygon(p + P(tail * w * .18, -h / 2 + .06), p + P(tail * w * .42, -h / 2 + .06), p + P(tail * w * .46, -h / 2 - .36)).set_fill(col, 1).set_stroke(width=0)),
               box(w, h, col, "#1A2233", 1, p, .28, 3.2))
    if text:
        g.add(B(text, .046, C_WHITE).move_to(p))
    if dots:
        g.add(quiet(VGroup(*[Dot(p + P(x, 0), radius=.1, color=C_WHITE) for x in (-.36, 0, .36)])))
    return g


def padlock(pos, s=1.0, col=C_PTC):
    p = np.array(pos, dtype=float)
    sh = VMobject().append_points(ArcBetweenPoints(P(.27, .25), P(-.27, .25), angle=PI).points)
    g = VGroup(quiet(VGroup(sh, Line(P(.27, .27), P(.27, 0)), Line(P(-.27, .27), P(-.27, 0))).set_stroke("#D5DEEA", 8 * s)),
               RoundedRectangle(corner_radius=.1, width=.9, height=.72).set_fill(col, 1).set_stroke(width=0).move_to(P(0, -.32)),
               quiet(VGroup(Dot(P(0, -.24), radius=.1, color=DARK_BG), Line(P(0, -.26), P(0, -.5)).set_stroke(DARK_BG, 6 * s))))
    return g.scale(s, about_point=ORIGIN).shift(p)


def coins(pos, n, s=1.0, col=C_KEY):
    """一疊代幣（Token）。pos＝底部中心。"""
    p = np.array(pos, dtype=float)
    return VGroup(*[RoundedRectangle(corner_radius=.09 * s, width=1.0 * s, height=.2 * s).set_fill(col, 1 if i % 2 else .82).set_stroke(DARK_BG, 1.6).move_to(p + UP * (.1 + .2 * i) * s) for i in range(n)])


def stampit(t, pos, col=C_BAD, angle=-12, frac=.07, fill=DARK_BG, op=.88):
    x = B(t, frac, col)
    b = RoundedRectangle(corner_radius=.1, width=x.width + .55, height=x.height + .4).set_fill(fill, op).set_stroke(col, 6)
    return VGroup(b, x.move_to(b)).rotate(angle * DEGREES).move_to(pos)


# ---------------- 並行數軸（斷崖圖）：只畫主張裡有的點 ----------------
AX0, AX1, AY0, AY1 = -4.6, 5.0, -1.75, 1.75


def nx(n):
    return AX0 + (AX1 - AX0 - .5) * n / 100


def ny(v):
    return AY0 + (AY1 - AY0) * v / 100


def axes_n():
    g = quiet(VGroup(Line(P(AX0, AY0), P(AX1, AY0)).set_stroke("#5C6F92", 3.4), Line(P(AX0, AY0), P(AX0, AY1 + .35)).set_stroke("#5C6F92", 3.4)))
    return VGroup(g, *[T(t, .038, C_SUB).move_to(P(AX0 - .72, ny(v))) for t, v in (("100%", 100), ("0%", 0))])


def axis_ticks(ns=(70, 100)):
    return VGroup(*[T(str(n), .042, C_SUB).move_to(P(nx(n), AY0 - .38)) for n in ns])


def series(pts, col, sw=7, dash=False):
    g = VGroup()
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        g.add(quiet((DashedLine(P(nx(a), ny(va)), P(nx(b), ny(vb)), dash_length=.16) if dash and b - a > 5 else Line(P(nx(a), ny(va)), P(nx(b), ny(vb)))).set_stroke(col, sw)))
    g.add(*[quiet(Circle(radius=.14).set_fill(col, 1).set_stroke(DARK_BG, 3).move_to(P(nx(a), ny(v)))) for a, v in pts[1:]])
    return g
