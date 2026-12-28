"""v013 世界：一座連續的「Agent 修理廠」（v3：連續空間運鏡 × 物理隱喻 × 極簡字數）。

座標：世界座標，站與站相距 20（鏡頭寬 14.2＝一站，鄰站完全在畫面外）。
每站的內容收在站心 x ±6、y −2.6～+2.8 內（主畫面安全區）。
語意色：Harness 藍、失敗模式 紫、優先度 青、成本 橘；紅 ✗＝沒解決、綠 ✓＝已解決、灰＝沒看過。
道具全部是程式畫的平面圖形；字只放短標籤與大數字（同畫面 ≤ 6 個詞）。
"""
from kit import *  # noqa: F401,F403
from kit import _SCRIPT  # noqa: F401

H_BLUE, F_PURP, P_AQUA, C_ORNG = C["Harness"], C["失敗模式"], C["優先度"], C["成本"]
RED, GREEN, GRAY = BAD, GOOD, NEUTRAL
STEEL, STEEL_D = "#3E6670", "#24474F"


def P(x, y, z=0.0):
    return np.array([float(x), float(y), float(z)])


S0, S1, S2, S3 = P(0, 0), P(20, 0), P(40, 0), P(60, 0)
S4, S5, S6 = P(60, -14), P(40, -14), P(20, -14)
WORLD_C, WORLD_W = P(30, -6.2), 90.0
W0 = 14.22                     # 一站的鏡頭寬


def txt(s, frac=0.045, col=TXT, bold=True):
    return (B if bold else T)(s, frac, col)


def mono(s, frac=0.05, col=TXT):
    return M(s, frac, col)


# ---------------- 小零件 ----------------
def coin2d(r=0.26, col=C_ORNG):
    c = VGroup(Circle(r).set_fill(col, 1).set_stroke("#B8622A", 2.5),
               Circle(r * .62).set_fill(col, 0).set_stroke("#B8622A", 2, .8))
    return c


def coin_stack(n, base, w=1.3, t=0.12, col=C_ORNG):
    """側面看的硬幣塔：n 枚扁圓角矩形往上疊，base＝底部中心。"""
    g = VGroup()
    for i in range(n):
        r = RoundedRectangle(corner_radius=t * .45, width=w, height=t * .92).set_fill(col if i % 2 == 0 else "#F08A45", 1) \
            .set_stroke("#B8622A", 1.2).move_to(base + UP * (t * i + t / 2))
        g.add(r)
    g.top_pt = base + UP * t * n
    return g


def flag(label, base, h=1.1, col=GOLD, frac=0.042, txt_col=SCREEN):
    pole = Line(base, base + UP * h).set_stroke("#D9C7A0", 4)
    t = B(label, frac, txt_col)
    cloth = Polygon(base + UP * h, base + UP * h + RIGHT * (t.width + .55) + DOWN * .02,
                    base + UP * (h - t.height - .3) + RIGHT * (t.width + .55), base + UP * (h - t.height - .3)) \
        .set_fill(col, 1).set_stroke(width=0)
    t.move_to(cloth).shift(RIGHT * .02)
    g = VGroup(pole, cloth, t)
    g.pole, g.cloth, g.txt = pole, cloth, t
    pole.cross_ok = True
    return g


def patch(s=0.34, col=H_BLUE):
    sq = RoundedRectangle(corner_radius=s * .18, width=s, height=s).set_fill(col, 1).set_stroke("#3D7FA6", 2)
    st = VGroup(*[Line(LEFT * s * .32, RIGHT * s * .32).shift(UP * s * k).set_stroke("#2E6585", 2) for k in (-.18, .18)])
    return VGroup(sq, st)


def price_tag(label, frac=0.045, col=C_ORNG):
    t = B(label, frac, SCREEN)
    w, h = t.width + .5, t.height + .3
    body = Polygon(P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2 + .25, 0), P(w / 2, h / 2), P(-w / 2, h / 2)) \
        .set_fill(col, 1).set_stroke(width=0)
    hole = Circle(.06).set_fill(SCREEN, 1).set_stroke(width=0).move_to(P(w / 2 + .02, 0))
    t.move_to(body).shift(LEFT * .08)
    return VGroup(body, hole, t)


def check2(col=GREEN, s=0.22):
    return VMobject().set_points_as_corners([P(-.5, 0), P(-.15, -.38), P(.55, .42)]).scale(s).set_stroke(col, 6)


def cross2(col=RED, s=0.18):
    return VGroup(Line(P(-.5, -.5), P(.5, .5)), Line(P(-.5, .5), P(.5, -.5))).scale(s).set_stroke(col, 6)


def qcard(state="gray", w=0.56, h=0.74, icon=None, mark=True):
    """題卡：gray 沒看過、red ✗、green ✓、back 卡背問號。icon：'mail' 信封、'cal' 行事曆。"""
    edge = {"gray": GRAY, "red": RED, "green": GREEN, "back": STEEL, "blue": H_BLUE}[state]
    r = RoundedRectangle(corner_radius=.07, width=w, height=h).set_fill("#123F48", 1).set_stroke(edge, 3)
    g = VGroup(r)
    if state == "back":
        if mark:
            g.add(B("?", 0.05, MUTED).move_to(r))
    else:
        lines = VGroup(*[Line(LEFT * w * .3, RIGHT * w * .3).set_stroke(MUTED, 2, .6).shift(UP * (h * .22 - k * h * .15)) for k in range(2)])
        lines.move_to(r.get_center() + UP * h * .16)
        g.add(lines)
        if icon == "mail":
            env = VGroup(Rectangle(width=w * .5, height=w * .34).set_stroke(TXT, 2),
                         VMobject().set_points_as_corners([P(-w * .25, w * .17), P(0, -w * .02), P(w * .25, w * .17)]).set_stroke(TXT, 2))
            lines.become(env.move_to(r.get_center() + UP * h * .16))
        elif icon == "cal":
            cal = VGroup(Rectangle(width=w * .46, height=w * .4).set_stroke(TXT, 2),
                         Line(LEFT * w * .23, RIGHT * w * .23).set_stroke(TXT, 2).shift(UP * w * .1))
            lines.become(cal.move_to(r.get_center() + UP * h * .16))
        mk = {"red": cross2(s=.15), "green": check2(s=.2)}.get(state)
        if mk is not None:
            g.add(mk.move_to(r.get_center() + DOWN * h * .2))
    g.state = state
    return g


# ---------------- 角色 ----------------
def agent_bot(c, s=1.0, shell=True, patches=0, shell_dash=False, warp=0.0):
    """Agent 小機器人＋外面一層藍色 Harness 殼（patches＝殼上補丁數；warp＝殼的變形量）。"""
    head = RoundedRectangle(corner_radius=.18, width=.9 * s, height=.68 * s).set_fill("#D9E7E3", 1).set_stroke(width=0).move_to(c + UP * .25 * s)
    eyes = VGroup(*[Dot(c + UP * .27 * s + RIGHT * dx * s, radius=.07 * s, color=SCREEN) for dx in (-.2, .2)])
    body = RoundedRectangle(corner_radius=.12, width=.66 * s, height=.42 * s).set_fill("#B9CFCA", 1).set_stroke(width=0).move_to(c + DOWN * .35 * s)
    ant = VGroup(Line(c + UP * .59 * s, c + UP * .78 * s).set_stroke("#B9CFCA", 3), Dot(c + UP * .8 * s, radius=.05 * s, color=GOLD))
    g = VGroup(ant, head, body, eyes)
    if shell:
        sh = RoundedRectangle(corner_radius=.5 * s, width=1.9 * s, height=1.95 * s).move_to(c + UP * .03 * s)
        if warp:
            sh.apply_function(lambda p: p + np.array([warp * .25 * np.sin(p[1] * 2.2), warp * .18 * np.cos(p[0] * 2.4), 0]))
        sh.set_fill(H_BLUE, .10).set_stroke(H_BLUE, 4, .9 if not shell_dash else .55)
        if shell_dash:
            sh = DashedVMobject(sh, num_dashes=28).set_stroke(H_BLUE, 3, .7)
        g.add_to_back(sh)
        g.shell = sh
        spots = [P(-.82, .55), P(.8, .35), P(-.7, -.6), P(.75, -.62), P(0, .98), P(-.9, -.05)]
        for i in range(min(patches, len(spots))):
            g.add(patch(.3 * s).move_to(c + spots[i] * s))
    g.is_bot = True
    return g


def dispatcher(c, s=1.0, tool="clip", mood="ok"):
    """選題調度員「小調」：青色圓身小機器人；tool＝clip 夾子／glass 放大鏡／none。"""
    body = Circle(.42 * s).set_fill(P_AQUA, 1).set_stroke("#2FA896", 3).move_to(c)
    visor = RoundedRectangle(corner_radius=.12 * s, width=.56 * s, height=.24 * s).set_fill(SCREEN, 1).set_stroke(width=0).move_to(c + UP * .08 * s)
    if mood == "puzzled":
        eyes = VGroup(Dot(c + UP * .08 * s + LEFT * .12 * s, radius=.045 * s, color=P_AQUA),
                      Line(c + UP * .08 * s + RIGHT * .06 * s, c + UP * .08 * s + RIGHT * .19 * s).set_stroke(P_AQUA, 3))
    else:
        eyes = VGroup(*[Dot(c + UP * .08 * s + RIGHT * dx * s, radius=.05 * s, color=P_AQUA) for dx in (-.12, .12)])
    feet = VGroup(*[RoundedRectangle(corner_radius=.05, width=.18 * s, height=.1 * s).set_fill("#2FA896", 1).set_stroke(width=0)
                    .move_to(c + DOWN * .44 * s + RIGHT * dx * s) for dx in (-.16, .16)])
    arm = Line(c + RIGHT * .38 * s, c + RIGHT * .7 * s + UP * .3 * s).set_stroke("#2FA896", 5)
    g = VGroup(feet, body, visor, eyes, arm)
    tip = c + RIGHT * .7 * s + UP * .3 * s
    if tool == "clip":
        g.add(VGroup(Line(tip, tip + P(.2, .22) * s), Line(tip, tip + P(.28, .08) * s)).set_stroke(GOLD, 4))
    elif tool == "glass":
        g.add(magnifier(tip + P(.32, .32) * s, .26 * s))
    g.tip = tip
    g.is_bot = True
    return g


def magnifier(c, r=0.5, col=P_AQUA):
    lens = Circle(r).set_fill(WHITE, .08).set_stroke(col, 5).move_to(c)
    h = Line(c + P(-.7, -.7) * r, c + P(-1.5, -1.5) * r).set_stroke("#D9C7A0", 7)
    return VGroup(h, lens)


def repair_arm(base, s=1.0, glass=False):
    """修理臂（AutoSaddler）：藍色機械手臂；glass＝罩上一層玻璃（不動）。"""
    foot = RoundedRectangle(corner_radius=.08, width=1.0 * s, height=.3 * s).set_fill(STEEL, 1).set_stroke(width=0).move_to(base)
    j1 = base + UP * .15 * s
    j2 = j1 + P(-.35, 1.0) * s
    j3 = j2 + P(-.75, -.05) * s
    seg = VGroup(Line(j1, j2), Line(j2, j3)).set_stroke(H_BLUE, 10)
    joints = VGroup(*[Dot(p, radius=.09 * s, color="#3D7FA6") for p in (j1, j2)])
    claw = VGroup(Line(j3, j3 + P(-.2, .15) * s), Line(j3, j3 + P(-.2, -.15) * s)).set_stroke(H_BLUE, 6)
    g = VGroup(foot, seg, joints, claw)
    if glass:
        dome = RoundedRectangle(corner_radius=.4 * s, width=2.0 * s, height=1.9 * s).set_fill(WHITE, .06).set_stroke("#BFE3F2", 2.5, .7) \
            .move_to(base + P(-.35, .75) * s)
        g.add(dome)
    g.tip = j3
    return g


def conveyor(a, b, h=0.22):
    belt = RoundedRectangle(corner_radius=h / 2, width=abs(b[0] - a[0]), height=h).set_fill(STEEL_D, 1).set_stroke(STEEL, 2) \
        .move_to((a + b) / 2)
    rollers = VGroup(*[Circle(h * .32).set_fill(STEEL, 1).set_stroke(width=0).move_to(P(x, a[1], 0))
                       for x in np.linspace(a[0] + .3, b[0] - .3, int(abs(b[0] - a[0]) / .7))])
    return VGroup(belt, rollers)


def coin_jar(c, level=0.8, limit=False, s=1.0):
    w, h = 1.0 * s, 1.4 * s
    glass = RoundedRectangle(corner_radius=.16, width=w, height=h).set_fill(WHITE, .04).set_stroke("#BFE3F2", 3, .8).move_to(c)
    lid = RoundedRectangle(corner_radius=.05, width=w * .8, height=.14 * s).set_fill(STEEL, 1).set_stroke(width=0).move_to(c + UP * (h / 2 + .07 * s))
    lv = max(.02, level) * (h - .16)
    fill = Rectangle(width=w - .16, height=lv).set_fill(C_ORNG, .85).set_stroke(width=0).move_to(c + DOWN * (h / 2 - .08 - lv / 2))
    g = VGroup(glass, fill, lid)
    if limit:
        y = c[1] + h / 2 - .22 * s
        g.add(DashedLine(P(c[0] - w / 2 - .15, y), P(c[0] + w / 2 + .15, y), dash_length=.08).set_stroke(RED, 3))
    return g


def sign(c, kind, label, w=2.4, h=1.25, frac=0.042, small=None):
    """考場牌：kind＝phone 手機／term 終端機。"""
    bd = RoundedRectangle(corner_radius=.14, width=w, height=h).set_fill(SCREEN, 1).set_stroke(MUTED, 2.5).move_to(c)
    ic_c = c + LEFT * (w / 2 - .45) if label else c
    if kind == "phone":
        ic = VGroup(RoundedRectangle(corner_radius=.07, width=.36, height=.62).set_stroke(TXT, 3), Dot(DOWN * .22, radius=.03, color=TXT))
    else:
        ic = VGroup(RoundedRectangle(corner_radius=.05, width=.56, height=.42).set_stroke(TXT, 3),
                    VMobject().set_points_as_corners([P(-.15, .07), P(-.04, -.02), P(-.15, -.11)]).set_stroke(GREEN, 3),
                    Line(P(.0, -.11), P(.13, -.11)).set_stroke(GREEN, 3))
    ic.move_to(ic_c)
    if not label:
        return VGroup(bd, ic)
    t = B(label, frac, TXT).next_to(ic, RIGHT, buff=.2)
    g = VGroup(bd, ic, t)
    if small:
        sm = T(small, 0.038, MUTED)
        col = VGroup(t, sm).arrange(DOWN, buff=.06, aligned_edge=LEFT).next_to(ic, RIGHT, buff=.2)
        g.add(sm)
    return g


def paper_roll(c, w=4.6, h=1.6, fade=0.0, ticks=None, label=True):
    """印好的複習表紙卷：上緣一根捲軸，紙面上一排難度刻度（fade＝褪色程度 0～1）。"""
    rod = RoundedRectangle(corner_radius=.12, width=w + .5, height=.26).set_fill("#D9C7A0", 1).set_stroke(width=0).move_to(c + UP * (h / 2 + .08))
    paper = Rectangle(width=w, height=h).set_fill("#EADBC0", 1 - .55 * fade).set_stroke(width=0).move_to(c)
    ticks = ticks or [.2, .45, .3, .7, .55, .9, .8]
    col = interpolate_color(ManimColor("#3B6E78"), ManimColor("#B8AE9C"), fade)
    bars = VGroup(*[Rectangle(width=.32, height=.2 + v * (h - .55)).set_fill(col, 1).set_stroke(width=0)
                    .move_to(c + P(-w / 2 + .45 + i * (w - .9) / (len(ticks) - 1), -h / 2 + .15 + (.2 + v * (h - .55)) / 2))
                    for i, v in enumerate(ticks)])
    g = VGroup(paper, bars, rod)
    g.bars = bars
    return g


def number_line(c, lo, hi, w=6.0, step=0.5, frac=0.04, labels=True):
    ln = Line(c + LEFT * w / 2, c + RIGHT * w / 2).set_stroke(LINE, 3)
    ln.dots_ok = True
    g = VGroup(ln)
    n = int(round((hi - lo) / step))
    for i in range(n + 1):
        x = c[0] - w / 2 + w * i / n
        g.add(Line(P(x, c[1] - .08), P(x, c[1] + .08)).set_stroke(LINE, 2))
        if labels:
            g.add(T(f"{lo + i * step:g}", frac, MUTED).move_to(P(x, c[1] - .32)))
    g.x_of = lambda v: c[0] - w / 2 + w * (v - lo) / (hi - lo)
    return g


def ndot(nl, v, y, col, hollow=False, r=0.13):
    d = Circle(r).move_to(P(nl.x_of(v), y)).set_stroke(col, 4)
    d.set_fill(col, 0 if hollow else 1)
    return d


def slot_machine(c, s=1.0, pulled=False, lit=False):
    box = RoundedRectangle(corner_radius=.16, width=1.3 * s, height=1.6 * s).set_fill(STEEL_D, 1).set_stroke(STEEL, 3).move_to(c)
    win = RoundedRectangle(corner_radius=.06, width=.95 * s, height=.42 * s).set_fill(SCREEN, 1).set_stroke(width=0).move_to(c + UP * .3 * s)
    reels = VGroup(*[Circle(.09 * s).set_fill(GOLD if lit else MUTED, 1).set_stroke(width=0).move_to(c + UP * .3 * s + RIGHT * dx * s) for dx in (-.28, 0, .28)])
    lever_top = c + P(.85, .55 if not pulled else -.35) * s
    lever = VGroup(Line(c + P(.65, 0) * s, lever_top).set_stroke("#D9C7A0", 4), Dot(lever_top, radius=.1 * s, color=RED))
    return VGroup(box, win, reels, lever)


def drawer_cab(c, rows, cols, w, h, col=F_PURP, fill=.12, lit=None, gold=None, dim_all=False):
    """抽屜櫃：rows×cols 格；lit＝{(r,c): 顏色}（抽屜燈）、gold＝鑲金邊的那格。回傳 VGroup，g.cells[r][c]。"""
    frame = RoundedRectangle(corner_radius=.1, width=w, height=h).set_fill(STEEL_D, 1).set_stroke(STEEL, 3).move_to(c)
    g = VGroup(frame)
    cw, ch = (w - .2) / cols, (h - .2) / rows
    cells = []
    for r in range(rows):
        row = []
        for k in range(cols):
            p = c + P(-w / 2 + .1 + cw * (k + .5), h / 2 - .1 - ch * (r + .5))
            d = RoundedRectangle(corner_radius=min(.06, ch * .2), width=cw * .9, height=ch * .86).set_fill(col, fill if not dim_all else .05) \
                .set_stroke(col, 2, .8 if not dim_all else .3).move_to(p)
            knob = RoundedRectangle(corner_radius=.02, width=min(.3, cw * .35), height=min(.06, ch * .12)).set_fill("#D9C7A0", .9).set_stroke(width=0).move_to(p + DOWN * ch * .18)
            cell = VGroup(d, knob)
            if gold == (r, k):
                d.set_stroke(GOLD, 4, 1)
            if lit and (r, k) in lit:
                cell.add(Dot(p + UP * ch * .22 + RIGHT * cw * .3, radius=min(.07, ch * .12), color=lit[(r, k)]))
            g.add(cell)
            row.append(cell)
        cells.append(row)
    g.cells = cells
    return g


def gauge(c, v=0.0, r=0.62, col=P_AQUA, red_zone=False):
    arc = Arc(radius=r, start_angle=PI, angle=-PI, arc_center=c).set_stroke(STEEL, 9)
    val = Arc(radius=r, start_angle=PI, angle=-PI * max(.001, v), arc_center=c).set_stroke(RED if red_zone else col, 9)
    ang = PI - PI * v
    needle = Line(c, c + P(np.cos(ang), np.sin(ang)) * r * .85).set_stroke(TXT, 4)
    hub = Dot(c, radius=.07, color=TXT)
    return VGroup(arc, val, needle, hub)


def dice(c, s=0.42, pips=3, op=1.0):
    sq = RoundedRectangle(corner_radius=s * .2, width=s, height=s).set_fill("#F4EBDD", op).set_stroke(width=0).move_to(c)
    pts = {1: [(0, 0)], 2: [(-.25, .25), (.25, -.25)], 3: [(-.25, .25), (0, 0), (.25, -.25)]}[pips]
    return VGroup(sq, *[Dot(c + P(x, y) * s, radius=s * .08, color=SCREEN).set_opacity(op) for x, y in pts])


def roulette2d(c, r=1.6, py=0.047, highlight=None):
    """俯視輪盤：青色 X 大格、紫色 Y 細格（py＝Y 的比例；py=None 時全部等分成 8 格）。"""
    g = VGroup()
    if py is None:
        cols = [P_AQUA, F_PURP] * 4
        for i in range(8):
            g.add(AnnularSector(inner_radius=r * .22, outer_radius=r, angle=TAU / 8 - .02, start_angle=PI / 2 + i * TAU / 8, arc_center=c)
                  .set_fill(cols[i], .85).set_stroke(width=0))
    else:
        a = TAU * py
        g.add(AnnularSector(inner_radius=r * .22, outer_radius=r, angle=TAU - a - .03, start_angle=PI / 2 + a / 2 + .015, arc_center=c)
              .set_fill(P_AQUA, .85).set_stroke(width=0))
        ysec = AnnularSector(inner_radius=r * .22, outer_radius=r, angle=a, start_angle=PI / 2 - a / 2, arc_center=c).set_fill(F_PURP, 1).set_stroke(width=0)
        if highlight == "y":
            ysec.set_stroke(GOLD, 3)
        g.add(ysec)
    g.add(Circle(r + .1).move_to(c).set_stroke("#D9C7A0", 5), Circle(r * .2).move_to(c).set_fill("#D9C7A0", 1).set_stroke(width=0))
    return g


def bar(base, v, vmax, col, w=0.7, hmax=3.0, label=None, frac=0.045):
    h = max(.02, v / vmax * hmax)
    r = Rectangle(width=w, height=h).set_fill(col, .95).set_stroke(width=0).move_to(base + UP * h / 2)
    g = VGroup(r)
    if label:
        g.add(B(label, frac, TXT).next_to(r, UP, buff=.12))
    g.top_pt = base + UP * h
    return g


def rails(c, s=1.0):
    """轉轍器：左側一條進站軌，在 c 分成往右上（修舊傷）與往右下（探新雷）兩條。"""
    def track(a, b):
        d = (b - a) / np.linalg.norm(b - a)
        n = P(-d[1], d[0]) * .13
        ties = VGroup(*[Line(a + d * t - n * 1.6, a + d * t + n * 1.6).set_stroke("#6B5A44", 4)
                        for t in np.arange(.2, np.linalg.norm(b - a), .32)])
        return VGroup(ties, Line(a + n, b + n).set_stroke("#B9CFCA", 3), Line(a - n, b - n).set_stroke("#B9CFCA", 3))
    inn = track(c + LEFT * 3.6 * s, c)
    up = track(c, c + P(3.4, 1.35) * s)
    dn = track(c, c + P(3.4, -1.35) * s)
    g = VGroup(inn, up, dn)
    for ln in g.family_members_with_points():
        ln.cross_ok = True
    g.up_end, g.dn_end = c + P(3.4, 1.35) * s, c + P(3.4, -1.35) * s
    return g


def lever(c, side="up", s=1.0, gold=True):
    base = RoundedRectangle(corner_radius=.06, width=.6 * s, height=.22 * s).set_fill(STEEL, 1).set_stroke(width=0).move_to(c)
    ang = 60 if side == "up" else 120
    a = np.radians(ang)
    top = c + P(np.cos(a), np.sin(a)) * .8 * s
    return VGroup(base, Line(c, top).set_stroke(GOLD if gold else "#D9C7A0", 6), Dot(top, radius=.1 * s, color=GOLD if gold else RED))


def train(c, s=1.0, col=C_ORNG, angle=0.0):
    car = RoundedRectangle(corner_radius=.1, width=.9 * s, height=.44 * s).set_fill(col, 1).set_stroke("#B8622A", 2).move_to(c)
    cab = RoundedRectangle(corner_radius=.06, width=.32 * s, height=.24 * s).set_fill(SCREEN, 1).set_stroke(width=0).move_to(c + P(.18, .04) * s)
    wh = VGroup(*[Circle(.09 * s).set_fill(STEEL_D, 1).set_stroke("#B9CFCA", 2).move_to(c + P(dx, -.24) * s) for dx in (-.26, .26)])
    g = VGroup(car, cab, wh)
    if angle:
        g.rotate(angle, about_point=c)
    return g


def lamp(c, col, r=0.12):
    return VGroup(Circle(r * 1.8).set_fill(col, .18).set_stroke(width=0).move_to(c), Circle(r).set_fill(col, 1).set_stroke(width=0).move_to(c))


def fog(c, w=3.0, h=1.6, op=0.35):
    g = VGroup(*[Ellipse(width=w * k, height=h * k).set_fill("#9FC3C6", op * (1.1 - k)).set_stroke(width=0).move_to(c + P((k - .7) * .6, (k - .7) * .2))
                 for k in (.55, .75, 1.0)])
    return g


def envelope(c, s=0.5, col=GRAY):
    r = Rectangle(width=s, height=s * .66).set_fill("#123F48", 1).set_stroke(col, 2.5).move_to(c)
    v = VMobject().set_points_as_corners([c + P(-s / 2, s * .33), c + P(0, -s * .05), c + P(s / 2, s * .33)]).set_stroke(col, 2.5)
    return VGroup(r, v)


def balance_scale(c, tilt=0.0, s=1.0):
    """天平：tilt＞0 左盤往下。"""
    post = Line(c + DOWN * .9 * s, c + UP * .3 * s).set_stroke("#D9C7A0", 5)
    foot = RoundedRectangle(corner_radius=.05, width=.9 * s, height=.12 * s).set_fill("#D9C7A0", 1).set_stroke(width=0).move_to(c + DOWN * .95 * s)
    a = np.radians(14) * tilt
    L_, R_ = c + UP * .3 * s + P(-np.cos(a), -np.sin(a)) * 1.1 * s, c + UP * .3 * s + P(np.cos(a), np.sin(a)) * 1.1 * s
    beam = Line(L_, R_).set_stroke("#D9C7A0", 5)
    pans = VGroup()
    for p in (L_, R_):
        pans.add(VGroup(Line(p, p + DOWN * .45 * s).set_stroke("#D9C7A0", 2),
                        Arc(radius=.38 * s, start_angle=PI, angle=PI, arc_center=p + DOWN * .45 * s).set_stroke("#D9C7A0", 4)))
    g = VGroup(post, foot, beam, pans)
    g.lpan, g.rpan = L_ + DOWN * .55 * s, R_ + DOWN * .55 * s
    for ln in g.family_members_with_points():
        ln.cross_ok = True
    return g


def door(c, label="上線", frac=0.045):
    fr = RoundedRectangle(corner_radius=.08, width=1.5, height=2.3).set_fill(STEEL_D, 1).set_stroke(STEEL, 3).move_to(c)
    panel = Rectangle(width=1.2, height=2.0).set_fill("#173F47", 1).set_stroke(width=0).move_to(c)
    knob = Dot(c + P(.4, -.1), radius=.07, color="#D9C7A0")
    t = B(label, frac, TXT).move_to(c + UP * .55)
    return VGroup(fr, panel, knob, t)


def ticket(c, stamp_txt="自動接受", frac=0.04):
    r = RoundedRectangle(corner_radius=.06, width=1.9, height=1.1).set_fill("#EADBC0", 1).set_stroke(width=0).move_to(c)
    st = B(stamp_txt, frac, GREEN).move_to(c).rotate(-8 * DEGREES)
    box = SurroundingRectangle(st, buff=.08, corner_radius=.05).set_stroke(GREEN, 3)
    return VGroup(r, box, st)


def plumb_at(p, scale=0.32, curled=False, lit=False, mood="neutral", top=None):
    pl = Plumb(scale, top_y=(p[1] + 6.5) if top is None else top).place(p)
    pl.set_mood(mood)
    if curled:
        pl.rope.become(pl._question_rope())
    if lit:
        pl.halo.set_opacity(1)
        pl.rays.set_opacity(1)
    return pl


def grid_squares(c, n, cols, size=0.11, gap=0.03, lit=0, col=MUTED, lit_col=GOLD):
    g = VGroup()
    rows = int(np.ceil(n / cols))
    for i in range(n):
        r, k = i // cols, i % cols
        g.add(Square(size).set_fill(lit_col if i < lit else col, 1 if i < lit else .55).set_stroke(width=0)
              .move_to(c + P((k - (cols - 1) / 2) * (size + gap), -(r - (rows - 1) / 2) * (size + gap))))
    return g
