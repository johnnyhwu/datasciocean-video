"""v014 分鏡：每句一拍。每場一個 builder：scNN(k) 回傳第 k 句時畫面上的所有物件（第一個是背景）。
動畫（scenes.py）用同一套 builder 當關鍵影格。CAMS：某幾句的鏡頭（中心, 寬度），其他句用 CAM。

  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v014-agent-skills PYTHONPATH=lib:videos/v014-agent-skills \
    uv run python -m manim -qm videos/v014-agent-skills/board.py Storyboard     # BOARD_ONLY=sc03 只畫一場
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403
import kit as _k  # noqa: E402


class Seq:
    def __init__(self, scid, k):
        sc = next(s for s in _k._SCRIPT["scenes"] if s["id"] == scid)
        self.ids = [s["id"] for s in sc["sentences"]]
        self.k, self.sid = k, self.ids[k]

    def on(self, a):
        return self.k >= self.ids.index(a)

    def span(self, a, b):
        """a 到 b（含）之間。"""
        return self.ids.index(a) <= self.k <= self.ids.index(b)

    def at(self, *s):
        return self.sid in s


def badge(n, text, col):
    b = chapter_badge(f"{n:02d}・{text}", col, P(-4.7, 2.62))
    b.chrome = True
    return b


def filling(g):
    """進場時先掛 5 張，再長滿。"""
    g.fill_in = True
    return g


def trav(g):
    """整組一起走到新位置（不拆開變形）。"""
    g.travel = True
    return g


CAMS = {"c6": (P(0, 0), 8.6), "f10": (P(0, 0), 10.5)}


# ============================ sc01 登山口 ============================
def sc01(k):
    S = Seq("sc01", k)
    out = [rock_bg(C_SKILL, P(-3, 1), 1)]
    if S.at("h1"):
        out += [skill_doc(P(-2.7, .1), 1.45, 4), climber(P(3.9, -.6), 1.35, "happy", "hold", flip=True), books(P(1.35, -1.6), 5, 1.05)]
    elif S.at("h2"):
        out += [skill_doc(P(-3.1, .1), 1.35, 4), books(P(0.4, -1.55), 6, 1.15), lbl("新知識", P(0.4, 1.75), C_KNOW, .052), climber(P(4.1, -.6), 1.3, "think", "hold", flip=True)]
    elif S.span("h3", "h5"):
        base = -1.52
        out.append(quiet(Line(P(-4.6, base), P(4.6, base)).set_stroke(ROCK_E, 4)))
        out.append(tower(P(-2.4, base), 65.7, C_SKILL, 3.65, 2.3) if S.at("h5") else tower(P(-2.4, base), 65.7, C_SKILL, 3.65, 2.3, ghost=True))
        if S.at("h5"):
            out += [big("65.7%", P(-2.4, 2.63), C_SKILL, .085), lbl("固定步驟", P(-2.4, base - .42), C_WHITE, .048)]
        else:
            out.append(big("？", P(-2.4, .45), GREY, .11))
        if S.on("h4"):
            out += [tower(P(2.4, base), 4.5, C_KNOW, 3.65, 2.3), big("4.5%", P(2.4, base + 1.0), C_KNOW, .10), lbl("補知識", P(2.4, base - .42), C_WHITE, .048)]
        else:
            out += [tower(P(2.4, base), 4.5, C_KNOW, 3.65, 2.3, ghost=True), big("？", P(2.4, .45), GREY, .11)]
        out.append(foot("528 組配對・LLM 裁判標註"))
    elif S.at("h6"):
        out += [filling(peg_wall(P(0, -.25), 100, 20, 1.22, h=4.0)), pill("5 個 → 100 個", C_SKILL, P(0, 2.45), .052)]
    elif S.at("h7"):
        base = -1.8
        out.append(quiet(Line(P(-4.8, base), P(4.8, base)).set_stroke(ROCK_E, 4)))
        for x, t, a, bb, c in ((-2.5, "選準率", 29.6, 3.3, C_RED), (2.5, "成功率", 36.4, 39.3, "#A8BCD6")):
            col = VGroup(vb(x - .7, base, a, .085, GREY, 1.15), vb(x + .7, base, bb, .085, c, 1.15), T("5 個", .040, C_SUB).move_to(P(x - .7, base - .32)), T("100 個", .040, C_SUB).move_to(P(x + .7, base - .32)), B(t, .052, C_WHITE).move_to(P(x, base - .95)))
            out.append(trav(col))
        out.append(big("為什麼？", P(-.2, 1.9), C_AMBER, .068))
    else:
        out += [quiet(Line(P(-5.6, -1.9), P(5.6, -1.9)).set_stroke(ROCK_E, 4)),
                climber(P(-4.3, -.55), 1.0, "happy", "hold"), skill_doc(P(-2.45, -.45), .72, 3, title=False),
                climber(P(3.2, -.55), 1.0, "think", "shrug"),
                lbl("有 Skill", P(-3.0, 1.35), C_SKILL, .052), lbl("什麼都不給", P(3.2, 1.35), C_SUB, .052)]
        if S.at("h9"):
            out.append(plumb_at(P(0, -.5), .42, True, "think"))
        else:
            out.append(big("？", P(0, -.4), C_AMBER, .14))
    return out


# ============================ sc02 三面岩壁 ============================
def sc02(k):
    S = Seq("sc02", k)
    out = [rock_bg(C_SKILL, P(3, 1.5), 2), badge(1, "Skill 到底是什麼", C_SKILL)]
    if S.at("b1"):
        out += [skill_doc(P(-1.4, -.25), 1.3, 4), climber(P(2.9, -.75), 1.2, "wow", "stand")]
    elif S.span("b2", "b3"):
        out += [VGroup(wall(P(1.9, -.25), 7.2, 4.8, 3), flag(P(2.4, 1.2), 1.1)), climber(P(-4.3, -1.05), 1.15, "think" if S.at("b2") else "happy", "stand")]
        if S.at("b3"):
            out.append(pill("Agent", C_BOT, P(-4.3, .7), .052))
    elif S.span("b4", "b5"):
        g = VGroup(wall(P(.4, -.35), 9.6, 4.6, 11))
        g.add(rope([P(-3.6, -2.2), P(1.4, -1.7), P(2.6, -.6), P(-1.6, -.9), P(-2.4, .4), P(1.2, .9), P(.6, -.2), P(3.0, .9)], GREY, 5, .9))
        g.add(climber(P(3.35, -.95), 1.05, "sweat", "climb"))
        out.append(g)
        if S.at("b5"):
            out.append(pill("Raw", C_SUB, P(-2.9, 1.2), .060))
    elif S.at("b6"):
        out += [VGroup(film(-.9, 6.3, -1.42, h=.62), tape(P(-1.7, -.35), 2.3, 0)), climber(P(-5.0, -.95), 1.05, "wow", "stand")]
    elif S.at("b7"):
        out += [VGroup(box(5.4, 3.7, C_TAPE, "#1A1430", 1, P(2.3, -.45), .2, 3.2), B("指令", .052, C_WHITE).move_to(P(2.3, 1.0)),
                       film(-.2, 4.8, .1, seed=1), film(-.2, 4.8, -.65, seed=2), film(-.2, 4.8, -1.4, seed=3)), climber(P(-3.2, -.85), 1.2, "sweat", "shrug")]
    elif S.at("b8"):
        out += [climber(P(0, .35), 1.25, "sweat", "cheer"), VGroup(*[film(-6.1, 6.1, y, seed=i) for i, y in enumerate((-.62, -1.32, -2.02))]), pill("Workflow memory", C_TAPE, P(3.9, 1.2), .052)]
    elif S.at("b9"):
        out += [VGroup(*[film(-6.0, -1.7, y, seed=i) for i, y in enumerate((.35, -.35, -1.05))]), quiet(arrow(P(-1.2, -.35), P(.5, -.35), C_SKILL, 6)), skill_doc(P(3.1, -.3), 1.25, 4, lit=0)]
    elif S.at("b10"):
        out += [climber(P(-3.2, -.85), 1.25, "happy", "stand"), skill_doc(P(3.1, -.3), 1.25, 4)]
    elif S.at("b11"):
        for i, (x, t, c) in enumerate(zip((-4.1, 0, 4.1), ("Raw", "Workflow memory", "Skill"), (C_SUB, C_TAPE, C_SKILL))):
            g = VGroup(wall(P(x, -.6), 3.6, 3.7, 11 + i))
            if i == 0:
                g.add(rope([P(x - 1.1, -2.1), P(x + .3, -1.7), P(x - .7, -.8), P(x + .1, -.1), P(x - .6, .6)], GREY, 4, .9), climber(P(x + .75, -.55), .72, "sweat", "climb"))
            elif i == 1:
                g.add(climber(P(x, -.35), .78, "sweat", "cheer"), film(x - 1.45, x + 1.5, -1.0, seed=4), film(x - 1.45, x + 1.5, -1.7, seed=5))
            else:
                g.add(route([P(x - 1.0, -1.7), P(x - .55, -.9), P(x - .05, -.1), P(x + .5, .65)], s=1.15), climber(P(x + .75, -.75), .72, "happy", "climb"))
            pl = pill(t, c, P(x, 1.72), .044)
            out += [g, pl] if i == 2 else [fade(g, .35), fade(pl, .45)]
    elif S.at("b12"):
        out += [VGroup(box(11.8, 4.2, C_SUB, "#0D1524", 1, P(0, -.4), .2, 3), B("執行環境", .048, C_SUB).move_to(P(-3.6, 1.15)),
                       quiet(DashedVMobject(RoundedRectangle(corner_radius=.12, width=2.2, height=2.2).move_to(P(-3.6, -.65)), num_dashes=30).set_stroke(GREY, 3))),
                quiet(arrow(P(-2.2, -.65), P(-.3, -.65), C_SKILL, 6)), skill_doc(P(1.2, -.55), .85, 4), climber(P(3.85, -.85), 1.1, "happy", "hold", flip=True)]
    elif S.span("b13", "b14"):
        src = VGroup(*[ticket(P(-.5 + .25 * i, 1.35 - .05 * i), None, .8) for i in range(5)])
        out += [src, lbl("同一批紀錄", P(2.7, 1.3), C_WHITE, .048)]
        out += [quiet(arrow(P(-1.1, .5), P(-2.5, -.35), C_TAPE, 4.5)), quiet(arrow(P(1.1, .5), P(2.5, -.35), C_SKILL, 4.5))]
        out += [tape(P(-3.4, -1.3), .95, 3), skill_doc(P(3.4, -1.4), .85, 4, title=False)]
        if S.at("b14"):
            out.append(pill("只差包裝", C_AMBER, P(0, -1.35), .050))
    elif S.at("b15"):
        out += [tape(P(-4.5, .85), .95, 2), VGroup(*[ticket(P(-1.6 + 1.05 * i, .85), None, .95) for i in range(5)]),
                skill_doc(P(-4.4, -1.5), .72, 4, title=False), VGroup(*[ticket(P(-1.6 + 1.05 * i, -1.5), None, .95) for i in range(5)]),
                VGroup(B("＝", .075, C_AMBER)).move_to(P(.5, -.33)), lbl("同一批紀錄", P(4.75, -.33), C_WHITE, .046)]
    elif S.at("b16"):
        for x, t, ln in ((-4.1, "操作", "$ ls"), (0, "除錯", "Error"), (4.1, "跑服務", ":8080")):
            w = window(P(x, -.25), 3.6, 3.2, None, C_SUB)
            w.add(Text(ln, font=MONO, font_size=40, color=C_RED if ln == "Error" else C_GREEN).move_to(P(x, .2)), B(t, .052, C_WHITE).move_to(P(x, -1.1)))
            out.append(w)
    else:
        no = S.at("b18")
        out += [gate(P(2.6, -.75), 1.35, False if no else None, "驗證程式"), climber(P(-2.9, -.9), 1.15, "sweat" if no else "happy", "cheer" if no else "stand")]
        if no:
            out.append(VGroup(slip("我做完了", P(-2.9, 1.15), C_SUB, .050), cross(P(-1.2, 1.15), C_RED, 1.9)))
        else:
            out.append(quiet(Line(P(1.7, -.4), P(3.5, -.4)).set_stroke(C_SKILL, 6)))
    return out


# ============================ sc03 釘步驟 ============================
RPTS = [P(-1.2, -1.95), P(.4, -1.2), P(2.0, -.6), P(2.9, .35), P(1.9, 1.3)]


def api_lanes(y, skill, hk=1.0, prof=True, wait=False, num=True, marks=False, both=False, pa=None):
    """一組時間條（使用者、設定、個人檔案）；y 是中間那條的高度，hk 是列高倍率，pa 是右邊掛的膠囊（文字, 顏色）。"""
    u, c, p = MS["user"], MS["conf"], MS["prof"]
    start, d = (u if skill else c), .62 * hk
    g = VGroup(box(12.1, 2.12 * hk, C_SKILL if skill else C_TAPE, "#0E1727", .9, P(0, y), .18, 2.4))
    icon = skill_doc(P(-5.4, y), .30 * hk ** .5, 4, title=False) if skill else tape(P(-5.4, y), .62 * hk ** .5, 0)
    g.add(quiet(icon))
    for i, t in enumerate(("使用者", "設定", "個人檔案")):
        g.add(T(t, .038, C_SUB).move_to(P(-4.15, y + d - d * i)))
    g.add(lane_bar(0, u, y + d, "#A8BCD6", .4 * hk), lane_bar(0, c, y, "#6E83A3", .4 * hk))
    if prof:
        g.add(lane_bar(start, start + p, y - d, C_GREEN if skill else C_RED, .4 * hk))
    if wait or marks:
        ln = DashedLine if wait else Line
        g.add(quiet(ln(P(lx(start), y + 1.48 * d), P(lx(start), y - 1.48 * d)).set_stroke(C_AMBER, 6)))
    if both:
        for e, yy in ((u, y + d), (c, y)):
            g.add(quiet(RoundedRectangle(corner_radius=.09, width=lx(e) - lx(0), height=.4 * hk).set_stroke(C_WHITE, 5).move_to(P((lx(0) + lx(e)) / 2, yy))))
    if prof and num:
        g.add(B("712" if skill else "915", .052, C_GREEN if skill else C_RED).move_to(P(5.2, y + .12)), T("毫秒", .038, C_SUB).move_to(P(5.2, y - .42)))
    if pa:
        g.add(pill(pa[0], pa[1], P(.95 if len(pa[0]) > 5 else lx(start) + .95, y + d), .038))
    return g


def sc03(k):
    S = Seq("sc03", k)
    out = [rock_bg(C_SKILL, P(-3.5, 1), 3), badge(2, "釘的是步驟，不是知識", C_SKILL)]
    if S.span("c1", "c3"):
        out += [skill_doc(P(-2.9, -.35), 1.25, 4), climber(P(3.0, -1.35), 1.0, "think" if S.k < 2 else "sweat", "stand")]
        if S.on("c2"):
            out.append(books(P(3.0, -.42), 3 if S.at("c2") else 6, .92))
            out.append(lbl("新知識", P(4.95, .5), C_KNOW, .048))
    elif S.span("c4", "c5"):
        g = VGroup(wall(P(1.5, -.3), 7.8, 4.6, 6))
        if S.at("c5"):
            g.add(route(RPTS, 4, 1.35))
            g.add(bolt(RPTS[4], s=1.35, ghost=True))
        if S.at("c5"):
            h = RPTS[1]                     # 小岩掛在第二顆岩釘的繩子上，下一步就是上面那顆
            g.add(rope([P(-.62, -1.35), P(-.2, -1.62), h + DOWN * .3], C_WHITE, 4, .9))
        g.add(climber(P(.1, -.45) if S.at("c4") else P(-.75, -.45), .95, "happy", "climb"))
        out.append(g)
    elif S.at("c6"):
        out = [out[0]]
        out += [VGroup(rope([P(-3.2, -1.2), P(-1.4, -.85), P(0, -.38), P(1.5, .35), P(3.2, .75)], C_WHITE, 8, .9), bolt(P(0, .35), s=3.6)),
                lbl("程序錨點", P(0, -1.35), C_SKILL, .062)]
    elif S.at("c7"):
        xs = (-3.7, 0, 3.7)
        ys = (-.9, 0, .9)
        out.append(rope([P(-5.9, -1.9), *[P(x, y - .5) for x, y in zip(xs, ys)], P(5.8, 1.3)], C_WHITE, 5, .85))
        for i, (x, y, t) in enumerate(zip(xs, ys, ("先做什麼", "什麼順序", "檢查什麼"))):
            out.append(VGroup(bolt(P(x, y), s=2.4), B(t, .052, C_WHITE).move_to(P(x, y - 1.18))))
    elif S.span("c8", "c11"):
        out.append(VGroup(window(P(-3.6, -.35), 4.0, 3.5, None, C_SUB), quiet(Rectangle(width=3.0, height=.9).set_fill("#1E293B", 1).set_stroke(width=0).move_to(P(-3.6, .25))),
                          box(2.0, .72, C_GREEN, "#0C2923", 1, P(-3.6, -1.15), .14, 3), B("結帳", .050, C_WHITE).move_to(P(-3.6, -1.15))))
        ys = (1.45, -.35, -2.15)
        if S.on("c9"):
            out += [quiet(arrow(P(-1.4, -.35), P(1.75, y * .92 - .03), C_SUB, 3.4)) for y in ys]
        for y, t, c in zip(ys, ("使用者", "設定", "個人檔案"), ("#A8BCD6", "#6E83A3", C_AMBER)):
            if S.on("c10"):
                out.append(node(t, P(3.3, y), c, 2.7, 1.0, .048))
            elif S.at("c9"):
                out.append(VGroup(box(2.7, 1.0, C_DIM, "#152033", 1, P(3.3, y), .16, 3)))
        if S.at("c11"):
            out.append(quiet(VMobject().set_points_smoothly([P(4.75, 1.45), P(5.6, .6), P(5.6, -1.3), P(4.8, -2.1)]).set_stroke(C_AMBER, 4)))
            out.append(pill("id", C_AMBER, P(5.55, -.35), .046, .9, DARK_BG))
    elif S.span("c12", "c19"):
        two = S.on("c15")
        pa = ("Promise.all", C_SUB) if S.span("c17", "c18") else None
        kw = dict(marks=S.at("c19"), both=S.at("c18"))
        out.append(api_lanes(.95 if two else -.3, False, 1.0 if two else 1.75, prof=S.on("c14"), wait=S.at("c13"), pa=("等全部", C_AMBER) if S.at("c19") else pa, **kw))
        if two:
            out.append(api_lanes(-1.45, True, num=S.on("c16"), pa=("先發動", C_AMBER) if S.at("c19") else (pa if S.at("c18") else None), **kw))
            if S.at("c17"):
                fade(out[-1], .45)
        if S.on("c14"):
            out += [limit_line(2.35 if two else 1.95, -2.6 if two else -2.2), lbl("上限 800 毫秒", P(lx(800) + .5, 2.62 if two else 2.3), C_WHITE, .040)]
    elif S.span("c20", "c22"):
        if S.at("c20"):
            for x, t, c in ((-4.0, "Raw", C_SUB), (0, "Workflow memory", C_TAPE), (4.0, "Skill", C_SKILL)):
                out.append(VGroup(box(3.4, 3.2, c, "#121C2E", 1, P(x, -.35), .16, 3), (B(t, .048, c) if " " not in t else VGroup(*[B(q, .042, c) for q in t.split()]).arrange(DOWN, buff=.1)).move_to(P(x, .75)),
                                  quiet(VGroup(*[Line(P(x - .85, -.1 - .4 * i), P(x + .85 - .35 * (i % 2), -.1 - .4 * i)).set_stroke(c, 5, .5) for i in range(4)]))))
        else:
            st = VGroup()
            for i in range(6, -1, -1):
                st.add(box(2.6, 2.7, C_SUB if i else C_SKILL, "#121C2E", 1, P(-3.9 + .24 * i, -.75 + .2 * i), .14, 2.6))
            st.add(quiet(VGroup(*[Line(P(-4.7, -.1 - .45 * i), P(-3.1, -.1 - .45 * i)).set_stroke(c, 10, .85) for i, c in enumerate((C_SUB, C_TAPE, C_SKILL))])))
            out += [st, big("528 組", P(-3.2, -2.55), C_WHITE, .055)]
            out += [judge(P(1.0, .15) if S.at("c21") else P(.2, .15), 1.15)]
            if S.at("c22"):
                out += [quiet(arrow(P(1.9, .55), P(3.0, 1.0), C_SKILL, 5)), quiet(arrow(P(1.9, -.25), P(3.0, -.9), C_KNOW, 5)),
                        VGroup(box(2.6, 1.5, C_SKILL, "#0E1A2B", 1, P(4.6, 1.05), .14, 3), bolt(P(4.6, 1.1), s=1.8)),
                        VGroup(box(2.6, 1.5, C_KNOW, "#2A1B10", 1, P(4.6, -1.15), .14, 3), books(P(4.6, -1.6), 2, .8))]
            else:
                out.append(lbl("LLM 裁判", P(3.7, .15), C_AMBER, .052))
    elif S.span("c23", "c24"):
        base = -2.12
        out += [quiet(Line(P(-5.6, base), P(5.8, base)).set_stroke(ROCK_E, 4)),
                tower(P(-2.9, base), 65.7, C_SKILL, 3.65, 2.0), big("65.7%", P(-.55, 1.2), C_SKILL, .074), lbl("程序錨點", P(-.55, .5), C_WHITE, .046),
                tower(P(1.6, base), 4.5, C_KNOW, 3.65, 1.7), big("4.5%", P(1.6, -1.05), C_KNOW, .070)]
        out.append(lbl("補知識", P(1.6, -.38), C_WHITE, .046))
        if S.at("c24"):
            out += [tower(P(4.6, base), 29.8, "#7C8CA8", 3.65, 1.9, seams=(.34, .67)), lbl("約三成", P(4.6, .15), C_WHITE, .050)]
            out.append(foot("提醒了一個坑／沒被用到／幫倒忙：論文未列各自比例"))
    elif S.at("c25"):
        out += [climber(P(-3.4, -.85), 1.2, "think", "hold"),
                VGroup(box(3.4, 3.7, "#A89A84", "#1F1C18", 1, P(1.6, -.3), .14, 3), B("短計畫", .052, C_WHITE).move_to(P(1.6, 1.0)),
                       quiet(VGroup(*[VGroup(Circle(radius=.13).set_stroke("#A89A84", 3).move_to(P(.55, .1 - .7 * i)), Line(P(.95, .1 - .7 * i), P(2.7 - .4 * i, .1 - .7 * i)).set_stroke("#A89A84", 6, .7)) for i in range(3)])))]
    elif S.span("c26", "c29"):
        base, u = -1.62, .030
        out.append(quiet(Line(P(-5.6, base), P(5.6, base)).set_stroke(ROCK_E, 4)))
        for x, t, v, c, md in ((-3.7, "什麼都不給", 50.0, GREY, "flat"), (0, "短計畫", 47.7, "#85796A", "sweat"), (3.7, "Skill", 79.2, "#4F9CC8", "happy")):
            if t == "Skill" and S.at("c26"):
                continue
            top = base + v * u
            g = pillar(x, base, v * u, c)
            g.add(B(f"{v}%", .056, C_WHITE).move_to(P(x, top - .42)))
            if S.at("c28") and x >= 0:
                g.add(*[bolt(P(x - .7 + .7 * i, base + .42), C_WHITE, 1.1, ghost=(x == 0)) for i in range(3)])
            g.add(climber(P(x, top + .84), .62, md, "cheer" if t == "Skill" and S.on("c28") else "stand"))
            out += [g, lbl(t, P(x, base - .4), C_WHITE, .046)]
        if S.at("c29"):
            out.append(slip("只是一組考題", P(.2, 2.05), C_AMBER, .052))
        out.append(foot("26 個 Terminal-Bench 2.0 任務・Gemini CLI"))
    elif S.span("c30", "c31"):
        out += [climber(P(-3.3, -.9), 1.35, "happy", "stand"),
                VGroup(box(5.2, 3.6, C_KNOW, "#1B1713", 1, P(1.9, -.35), .2, 3), B("公開知識", .050, C_WHITE).move_to(P(1.9, .95)),
                       *[quiet(RoundedRectangle(corner_radius=.05, width=.38, height=1.3 + .22 * ((i * 5) % 3)).set_fill(C_KNOW, .95 if i % 2 else .7).set_stroke(DARK_BG, 1.5)
                               .move_to(P(-.05 + .43 * i, -1.75), aligned_edge=DOWN)) for i in range(10)],
                       quiet(Line(P(-.4, -1.78), P(4.2, -1.78)).set_stroke(C_WHITE, 5)))]
        if S.at("c31"):
            out[-2] = climber(P(-4.2, -.9), 1.35, "wow", "hold")
            out.append(quiet(RoundedRectangle(corner_radius=.05, width=.42, height=1.5).set_fill(C_KNOW, 1).set_stroke(C_WHITE, 3).rotate(.22).move_to(P(-1.85, -1.0))))
            out.append(VGroup(slip("可能看過", P(-3.6, 1.35), C_KNOW, .050)))
    else:
        g = VGroup(wall(P(.3, -.15), 9.4, 4.2, 8))
        pts = [P(-3.3, -.9), P(-1.8, -.2), P(-.3, .55)]
        g.add(route(pts, s=1.4))
        g.add(VGroup(box(2.7, 1.45, C_KNOW, "#1B1713", 1, P(2.2, .85), .14, 3.4), (B("內部規則", .048, C_WHITE) if S.at("c32") else B("？", .085, C_KNOW)).move_to(P(2.2, .85))))
        cx = -1.0 if S.at("c32") else .75
        hook = pts[1] if S.at("c32") else pts[2]
        g.add(rope([P(cx, -1.75), P((cx + hook[0]) / 2 + .1, (hook[1] - 1.5) / 2 - .35), hook + DOWN * .3], C_WHITE, 4, .9))
        g.add(climber(P(cx + .25, -1.35), .85, "neutral" if S.at("c32") else "sweat", "climb"))
        out.append(g)
        out.append(foot("論文沒有測，這是我們的判斷"))
    return out


# ============================ sc04 粗心與判斷 ============================
GX = (-4.65, -1.55, 1.55, 4.65)


def ba_group(x, name, a, b, good, base=-1.75, u=.27, w=.95):
    c = C_SKILL
    g = VGroup(vb(x - .68, base, a, u, GREY, w), vb(x + .68, base, b, u, c, w),
               B(f"{a}%", .040, C_SUB).move_to(P(x - .68, base + a * u + .28)), B(f"{b}%", .042, C_GREEN if good else C_WHITE).move_to(P(x + .68, base + b * u + .28)),
               B(name, .042, C_WHITE).move_to(P(x, base - .4)))
    return g


def sc04(k):
    S = Seq("sc04", k)
    out = [rock_bg(C_SKILL, P(3.5, .5), 4), badge(3, "治得好粗心，治不好判斷", C_SKILL)]
    if S.at("d1"):
        out += [skill_doc(P(2.6, 0), .98, 9), climber(P(-2.6, -.8), 1.25, "happy", "cheer")]
    elif S.span("d2", "d4"):
        A_, B_ = mountain(P(-2.6, -2.5), 5.4, 3.1, 2), mountain(P(3.4, -2.5), 5.2, 4.3, 5)
        A_.add(route(A_.side, s=1.05))
        B_.add(flag(B_.peak + DOWN * .05, .95))
        out += [A_, B_]
        if S.at("d2"):
            pt = P(-5.35, -1.55)
        elif S.at("d3"):
            pt = A_.side[1] + P(-.6, .35)
        else:
            pt = A_.peak + P(.12, .9)
        A_.add(climber(pt, .7, "sweat" if S.at("d4") else "happy", "shrug" if S.at("d4") else "climb"))
    elif S.span("d5", "d9"):
        out += [VGroup(box(5.7, 4.1, C_SKILL if S.on("d6") else CARD_STROKE, CARD_BG, .95, P(-3.1, -.45), .2, 3)),
                VGroup(box(5.7, 4.1, C_AMBER if S.on("d9") else CARD_STROKE, CARD_BG, .95, P(3.1, -.45), .2, 3))]
        if S.at("d5"):
            out[-2].add(rope([P(-5.2, -2.0), P(-4.4, -1.2), P(-3.9, -.6)], C_WHITE, 5, .9), bolt(P(-3.9, -.4), s=1.5), bolt(P(-1.7, .5), s=1.5, ghost=True), climber(P(-2.8, -1.0), 1.0, "neutral", "climb"))
            out[-1].add(climber(P(3.1, -1.0), 1.0, "think", "shrug"))
        if S.on("d6"):
            out.append(lbl("粗心", P(-3.1, 1.1), C_WHITE, .055))
            for i, t in enumerate(("安裝順序", "路徑", "欄位")):
                y = .2 - .85 * i
                nailed = S.on("d8")
                g = VGroup(bolt(P(-4.9, y + .05), s=1.35) if nailed else bolt(P(-4.9, y + .05), s=1.35, ghost=True))
                if S.on("d7"):
                    g.add(B(t, .048, C_WHITE if nailed else C_SUB).move_to(P(-4.35, y), aligned_edge=LEFT))
                else:
                    g.add(quiet(DashedLine(P(-4.35, y), P(-1.4, y), dash_length=.15).set_stroke(GREY, 5)))
                out.append(fade(g, .4) if S.on("d9") else g)
        if S.on("d9"):
            out.append(lbl("判斷", P(3.1, 1.1), C_WHITE, .055))
            o = P(3.1, -2.1)
            out.append(VGroup(*[quiet(Line(o, o + d).set_stroke(ROCK_E, 14)) for d in (P(-1.7, 1.75), P(0, 2.1), P(1.7, 1.75))],
                              *[B("？", .060, C_AMBER).move_to(o + d) for d in (P(-1.95, 2.15), P(0, 2.5), P(1.95, 2.15))]))
            out.append(climber(P(3.1, -1.55), .62, "think", "stand"))
    elif S.span("d10", "d13") or S.at("d16"):
        out.append(quiet(Line(P(-6.1, -1.75), P(6.1, -1.75)).set_stroke(ROCK_E, 4)))
        gs = [("環境沒弄好", 5.3, .2, True, "d11"), ("輸出格式", 7.4, 3.2, True, "d12"), ("演算法寫錯", 8.3, 7.4, False, "d13"), ("沒實際跑過", 12.5, 11.7, False, "d16")]
        for x, (n, a, b, good, sid) in zip(GX, gs):
            if S.on(sid):
                out.append(fade(ba_group(x, n, a, b, good), .35) if S.at("d16") and sid != "d16" else ba_group(x, n, a, b, good))
            elif S.at("d10") and n == "環境沒弄好":
                out.append(VGroup(vb(x - .68, -1.75, a, .27, GREY, .95), B(n, .042, C_WHITE).move_to(P(x, -2.15))))
        if S.at("d13"):
            for a_, b_, n, c in ((-6.0, -.2, "粗心", C_SKILL), (.2, 2.9, "判斷", C_AMBER)):
                out.append(VGroup(quiet(Line(P(a_, 1.35), P(b_, 1.35)).set_stroke(c, 4)), B(n, .048, c).move_to(P((a_ + b_) / 2, 1.75))))
        out.append(foot("灰＝什麼都不給・藍＝有 Skill・528 組配對"))
    elif S.span("d14", "d15"):
        e = ("記得驗證", C_AMBER) if S.at("d14") else ("## Verify", C_AMBER)
        out += [skill_doc(P(-1.6, -.2), 1.25, 4, extra=e), climber(P(3.2, -.85), 1.2, "happy" if S.at("d14") else "wow", "cheer" if S.at("d14") else "shrug", flip=True)]
    elif S.span("d17", "d21"):
        st = "ok" if S.at("d18", "d21") else ("jam" if S.at("d19") else "idle")
        out.append(machine(P(1.4, -.45), st, 1.45))
        if S.at("d17"):
            out.append(lbl("能照著執行嗎？", P(-3.6, -.45), C_WHITE, .055))
        if S.at("d18"):
            out += [cmd("npm install", P(-3.7, .15)), cmd("npm run build", P(-3.7, -1.1))]
        if S.at("d19"):
            out.append(slip("確認結果正確", P(-3.3, -.45), C_AMBER, .052).rotate(-.09))
        if S.at("d20"):
            out.append(slip("確認結果正確", P(-3.7, -1.3), C_AMBER, .046))
        if S.at("d21"):
            out.append(cmd("run-tests", P(-3.7, -.45)))
            out.append(quiet(VGroup(Line(P(3.25, -.45), P(3.85, .3)), Line(P(3.25, -.45), P(3.85, -1.2))).set_stroke(C_SUB, 5)))
            out += [VGroup(quiet(Circle(radius=.36).set_fill(C_GREEN, 1).set_stroke(width=0).move_to(P(4.3, .35))), B("成功", .048, C_WHITE).move_to(P(5.45, .35))),
                    VGroup(quiet(Circle(radius=.36).set_fill(C_RED, .35).set_stroke(C_RED, 3).move_to(P(4.3, -1.25))), B("失敗", .048, C_SUB).move_to(P(5.45, -1.25)))]
    elif S.at("d22"):
        out += [climber(P(-4.2, -.95), 1.1, "think", "stand"), quiet(DashedLine(P(-3.0, -1.0), P(-.4, -1.0), dash_length=.18).set_stroke(C_AMBER, 5)),
                VGroup(gate(P(1.0, -.8), 1.35, None, "測試")), quiet(DashedLine(P(2.4, -1.0), P(3.8, -1.0), dash_length=.18).set_stroke(C_AMBER, 5)), VGroup(flag(P(4.4, -1.9), 1.9))]
    elif S.at("d23"):
        wf = VGroup(box(4.5, 4.5, CARD_STROKE, CARD_BG, .3, P(-2.6, -.4), .12, 2))
        for i in range(100):
            rr, c = divmod(i, 10)
            wf.add(quiet(RoundedRectangle(corner_radius=.04, width=.35, height=.35).set_fill(C_RED if i >= 90 else "#2A3850", 1).set_stroke(width=0).move_to(P(-4.49 + .42 * c, -2.29 + .42 * rr))))
        out += [wf, big("10%", P(2.6, .2), C_RED, .16), lbl("沒把指引用好", P(2.6, -1.3), C_WHITE, .052)]
    elif S.at("d24"):
        g = VGroup(wall(P(.3, -.3), 9.4, 4.6, 9))
        g.add(bolt(P(2.6, .55), C_RED, 2.6).rotate(-.35), route([P(-3.4, .2), P(-2.2, 1.0)], s=1.5, with_rope=False))
        g.add(rope([P(-.2, -1.35), P(.9, -.4), P(1.8, -.35), P(2.45, .1)], C_RED, 7, 1), climber(P(-.6, -.85), 1.25, "down", "climb"))
        out.append(g)
    elif S.at("d25"):
        out += [VGroup(wall(P(-3.1, -.75), 5.2, 3.6, 9), bolt(P(-1.7, .2), C_RED, 1.6).rotate(-.35), rope([P(-3.4, -1.5), P(-2.5, -.6), P(-1.85, -.1)], C_RED, 5, 1), climber(P(-3.7, -1.0), .95, "down", "climb")),
                climber(P(3.3, -.95), 1.25, "flat", "shrug"), lbl("有 Skill", P(-3.1, 1.45), C_SKILL, .050), lbl("沒有 Skill", P(3.3, 1.1), C_SUB, .050)]
    else:
        out += [skill_doc(P(-1.6, -.2), 1.25, 4, extra=("何時不該用", C_AMBER)), climber(P(3.2, -.85), 1.2, "happy", "cheer", flip=True)]
    return out


# ============================ sc05 原料 ============================
def sc05(k):
    S = Seq("sc05", k)
    out = [rock_bg(C_GREEN, P(-3.5, 1), 5), badge(4, "拿什麼來寫 Skill", C_GREEN)]
    if S.span("e1", "e3"):
        g = VGroup(skill_doc(P(0, -.25), 1.35, 3, blank=True))
        n = {"e1": 0, "e2": 4, "e3": 8}[S.sid]
        for i in range(n):
            x, y = -1.32 + .88 * (i % 4), -.17 - .92 * (i // 4)
            nt = VGroup(box(.72, .72, C_RED, C_RED_BG, 1, P(x, y), .06, 2.4), quiet(cross(P(x, y), C_RED, 1.1)))
            g.add(nt)
        out.append(g)
        out.append(climber(P(-4.2, -.95), 1.1, "think" if S.k < 2 else "happy", "stand"))
        if n:
            out.append(lbl("踩雷筆記", P(3.7, .1), C_RED, .052))
        else:
            out.append(big("？", P(3.7, -.2), C_AMBER, .13))
    elif S.span("e4", "e6"):
        out.append(fail_map(P(1.0, -.2), 8.0, 4.7, {"e4": 4, "e5": 22, "e6": 22}[S.sid], 5, S.at("e6")))
        out.append(climber(P(-4.75, -1.0), 1.05, {"e4": "neutral", "e5": "sweat", "e6": "down"}[S.sid], "shrug" if S.at("e6") else "stand"))
    elif S.at("e7"):
        out += [VGroup(*[ticket(P(-4.8 + 1.35 * i, -.35), True, 1.15) for i in range(5)]), quiet(arrow(P(1.45, -.35), P(2.5, -.35), C_WHITE, 5)),
                skill_doc(P(4.3, -.35), .95, 4), lbl("五筆紀錄", P(-2.1, 1.15), C_WHITE, .050)]
    elif S.at("e8"):
        out += [palette(P(0, .1), s=1.45), lbl("全成功", P(-2.25, -2.3), C_GREEN, .048), lbl("全失敗", P(2.25, -2.3), C_RED, .048)]
    elif S.at("e9"):
        out += [palette(P(-3.6, .15), s=1.1, lit={0, 1}), lbl("成功為主", P(-3.6, -2.0), C_GREEN, .048), cells(P(3.0, .15), 12, 4, lambda i: None, 1.45), lbl("12 場比較", P(3.0, -2.0), C_WHITE, .050)]
        out.append(foot("2 種成功為主的配比 × 2 種 Agent × 3 組考題"))
    elif S.span("e10", "e12"):
        x = 0 if S.at("e10") else -2.7
        out += [trav(cells(P(x, .05), 12, 4, lambda i: True, 1.5)), lbl("12 場全贏", P(x, -2.15), C_GREEN, .054)]
        if S.at("e12"):
            fade(out[-2], .35)
            fade(out[-1], .5)
        if S.on("e11"):
            out += [cells(P(3.4, .05), 6, 2, lambda i: False, 1.5), lbl("還不如不寫" if S.at("e12") else "6 場全輸", P(3.4, -2.15), C_RED, .050)]
        out.append(foot("和「什麼都不給」比" + ("・平均低約 7 個百分點，我們自己算的" if S.at("e12") else "")))
    elif S.span("e13", "e14"):
        on = S.at("e14")
        x = 3.6 if on else (-3.6)
        out += [VGroup(window(P(-3.6, -.4), 4.2, 3.8, None, C_SUB), B("Codex", .052, C_WHITE).move_to(P(-3.6, -1.85)))]
        if on:
            out += [VGroup(window(P(3.6, -.4), 4.2, 3.8, None, C_SKILL), B("Gemini CLI", .052, C_WHITE).move_to(P(3.6, -1.85))), quiet(arrow(P(-1.2, -.3), P(1.2, -.3), C_WHITE, 6))]
        out.append(trav(skill_doc(P(x, -.2), .8, 4, title=False, col=C_RED)).set_z_index(10))
        out[-1].overlap_ok = True
    elif S.at("e15"):
        out += [VGroup(hb(-4.6, -.2, 62, .135, C_SKILL, 1.1), B("62%", .070, DARK_BG).move_to(P(-3.4, -.2))),
                quiet(DashedLine(P(-4.6 + 56 * .135, 1.2), P(-4.6 + 56 * .135, -1.6), dash_length=.15).set_stroke(C_WHITE, 4)), lbl("基準線 56%", P(-4.6 + 56 * .135, -2.0), C_WHITE, .050),
                lbl("全失敗做的 Skill", P(-3.0, .95), C_RED, .046), foot("Codex 產生的經驗搬到 Gemini CLI")]
    elif S.span("e16", "e17"):
        lab = S.at("e17")
        oks = (True, False, True, True, False)
        out.append(VGroup(*[ticket(P(-3.7 + 1.85 * i, -.15), oks[i] if lab else None, 1.6) for i in range(5)]))
        if lab:
            out.append(lbl("標清楚成敗", P(0, -2.1), C_WHITE, .052))
        else:
            out.append(big("？", P(0, -2.05), C_AMBER, .085))
    elif S.at("e18", "e19"):
        big_ = True
        if S.at("e19"):
            out.append(pill("最極端的一格", C_AMBER, P(3.0, 1.5), .050))
        base, u = -1.60, .038
        out.append(quiet(Line(P(-3.4, base), P(5.0, base)).set_stroke(ROCK_E, 4)))
        for x, t, v, c in ((-1.4, "有標籤", 74.6, C_GREEN), (3.0, "沒標籤", 40.0, GREY)):
            out.append(VGroup(vb(x, base, v, u, c, 1.9, .95 if big_ else .45), B(f"{v}%", .062, C_WHITE if big_ else C_SUB).move_to(P(x, base + v * u + .38)),
                              B(t, .046, C_WHITE if big_ else C_SUB).move_to(P(x, base - .42))))
        out.append(foot("Gemini CLI・Terminal-Bench 2.0・3 成功 2 失敗"))
    elif S.at("e20"):
        out += [cells(P(-1.5, -.2), 30, 6, lambda i: True if i < 24 else None, 1.08), big("24／30", P(3.9, .15), C_GREEN, .080), lbl("有標籤較好", P(3.9, -.75), C_WHITE, .048)]
    else:
        out += [ticket(P(-3.3, -.35), None, 1.9), quiet(arrow(P(-1.9, -.35), P(-.4, -.35), C_RED, 6)), skill_doc(P(2.0, -.3), 1.35, 4, bad=2)]
    return out


def dimb(b):
    """籃子裡只留金色正解亮著。"""
    for i, m in enumerate(b[:-1]):
        if i != 2:
            fade(m, .35)
    return b


# ============================ sc06 工具牆 ============================
TOUCH = {3, 7, 12, 18, 24, 25, 31, 36, 42, 48, 53, 55, 61, 66, 72, 77, 80, 88, 93, 97, 45}
GOLDI = 47


def sc06(k):
    S = Seq("sc06", k)
    out = [rock_bg(C_AMBER, P(3.5, 1), 6), badge(5, "塞到 100 個會怎樣", C_AMBER)]
    if S.span("f1", "f2"):
        out += [(filling if S.at("f1") else (lambda x: x))(peg_wall(P(1.75, -.3), 100, 20, .92, h=3.6)), climber(P(-4.6, -.95), 1.1, "neutral" if S.at("f1") else "sweat", "stand" if S.at("f1") else "shrug")]
        out.append(pill("5 個 → 100 個", C_SKILL, P(3.6, 2.55), .044))
    elif S.at("f3"):
        out += [VGroup(peg_wall(P(1.35, -.3), 5, 5, 2.2, w=7.8, h=3.6)), climber(P(-4.5, -.95), 1.1, "happy", "hold")]
    elif S.at("f4"):
        out += [peg_wall(P(3.2, -.3), 100, 10, .92), basket(P(-4.35, -.35), 15, 1.05, gold=False), climber(P(-1.35, -.95), 1.05, "wow", "hold", flip=True)]
    elif S.span("f5", "f6"):
        out += [peg_wall(P(0, -.35), 100, 20, 1.15, gold=GOLDI, touched=TOUCH if S.at("f6") else ()), pill("1 個正解", C_AMBER, P(4.6, 2.55), .046), foot("只在 SkillsBench 上測")]
    elif S.span("f7", "f9"):
        out.append(basket(P(-3.5, -.3), 2 if S.at("f7") else 29, 1.45))
        if S.at("f9"):
            fade(out[-1], .45)
        if S.at("f7"):
            out += [big("？", P(3.2, .3), C_AMBER, .17), lbl("正解的比例", P(3.2, -1.5), C_WHITE, .052)]
        else:
            y = .85 if S.at("f8") else .95
            out += [VGroup(pair("29.6%", "3.3%", C_RED, P(3.0, y), .080)), lbl("正解的比例", P(3.0, y - .85), C_WHITE, .048)]
        if S.at("f8"):
            out.append(VGroup(hb(1.15, -.95, 29.6, .125, GREY, .42), hb(1.15, -1.6, 3.3, .125, C_RED, .42)))
        if S.at("f9"):
            out += [VGroup(pair("36.4%", "39.3%", C_WHITE, P(3.0, -1.0), .080)), lbl("任務成功率", P(3.0, -1.85), C_WHITE, .048)]
        if not S.at("f7"):
            out.append(foot("Skill 庫 5 個 → 100 個・SkillsBench・真實執行"))
    elif S.at("f10"):
        out = [out[0], dimb(basket(P(0, -.35), 29, 1.45)), lbl("正解常常還在", P(0, 1.95), C_AMBER, .052)]
    elif S.span("f11", "f12"):
        out.append(dimb(basket(P(-3.3, -.35), 29, 1.35)) if S.at("f11") else basket(P(-3.3, -.35), 29, 1.35))
        X = lambda v: .3 + v * .052
        out += [quiet(Line(P(X(0), -.5), P(X(100), -.5)).set_stroke(GREY, 6)),
                VGroup(RoundedRectangle(corner_radius=.1, width=X(73.6) - X(54.3), height=.62).set_fill(C_AMBER, .95).set_stroke(width=0).move_to(P((X(54.3) + X(73.6)) / 2, -.5))),
                lbl("54.3%～73.6%", P(X(62), .45), C_AMBER, .060), lbl("0%", P(X(0), -1.1), C_SUB, .038), lbl("100%", P(X(100), -1.1), C_SUB, .038), lbl("碰得到正解", P(X(50), -1.6), C_WHITE, .048)]
        out.append(foot("庫有 100 個 Skill 時，正解有被碰到的比例"))
    elif S.span("f13", "f14"):
        out.append(mini_card(P(0, 1.65), C_AMBER, 2.4, "#4A3A0C"))
        out.append(quiet(Line(P(-4.6, .95), P(4.6, .95)).set_stroke(C_WHITE, 5)))
        g = VGroup()
        for i in range(12 if S.at("f13") else 36):
            r, c = divmod(i, 12)
            g.add(mini_card(P(-4.0 + .727 * c, .25 - .68 * r), C_AMBER if i == 5 else "#94A3B8", 1.65, "#4A3A0C" if i == 5 else "#1E293B"))
        out += [g, lbl("分母變大", P(0, -.65 if S.at("f13") else -1.98), C_WHITE, .048), foot("我們從數字做的推論，論文沒有分析 Agent 實際怎麼翻")]
    elif S.at("f15"):
        for x, c, mood, pose, ok, m in ((-3.2, C_AMBER, "down", "shrug", False, "#4A3A0C"), (3.2, "#94A3B8", "happy", "cheer", True, "#1E293B")):
            g = VGroup(box(5.6, 4.1, CARD_STROKE, CARD_BG, .95, P(x, -.45), .2, 2.6), mini_card(P(x - 1.6, -.2), c, 3.2, m),
                       climber(P(x + .75, -.65), 1.0, mood, pose), quiet((check if ok else cross)(P(x + 2.05, .85), C_GREEN if ok else C_RED, 2.0)))
            out.append(g)
    elif S.span("f16", "f17"):
        out += [skill_doc(P(-2.6, -.3), 1.25, 4), skill_doc(P(2.6, -.3), 1.25, 4), big("≈", P(0, -.3), C_AMBER, .12)]
        if S.at("f17"):
            out.append(foot("離線的語意檢索（embedding）"))
    elif S.span("f18", "f19"):
        rows = [(.95, "長得很像", 70.5, 53.4, C_RED, "f18"), (-1.35, "差很多", 96.6, 93.2, C_SKILL, "f19")]
        for y, t, a, b, c, sid in rows:
            y = y if S.at("f19") else -.2
            if S.on(sid):
                out.append(VGroup(lbl(t, P(-5.05, y), C_WHITE, .048), hb(-3.7, y + .32, a, .054, GREY, .42), hb(-3.7, y - .32, b, .054, c, .56)))
                out.append(pair(f"{a}%", f"{b}%", c, P(4.35, y), .056))
        out.append(foot("語意檢索第一名就是正解的比例・灰＝庫最小、彩色＝100 個"))
    elif S.at("f20"):
        out += [skill_doc(P(-3.4, -.3), 1.05, 4, title=False, col=GREY, h=3.03), skill_doc(P(-2.7, -.45), 1.05, 4, col=GREY), quiet(arrow(P(-.8, -.35), P(.8, -.35), C_GREEN, 6)),
                skill_doc(P(3.1, -.35), 1.25, 4), check(P(5.35, 1.2), C_GREEN, 2.0).shift(RIGHT * .25)]
        out[2].overlap_ok = out[3].overlap_ok = True
    else:
        g = VGroup(quiet(Arc(radius=2.0, start_angle=0, angle=PI).set_stroke(GREY, 14).move_arc_center_to(P(0, -1.3))),
                   B("token", .055, C_WHITE).move_to(P(-3.2, -1.1)), B("？", .15, C_AMBER).move_to(P(0, -.65)))
        out.append(g)
        out.append(quiet(Line(P(-2.6, -1.9), P(2.6, -1.9)).set_stroke(ROCK_E, 4)))
    return out


# ============================ sc07 零線 ============================
def sc07(k):
    S = Seq("sc07", k)
    out = [rock_bg(C_GREEN, P(-3.5, .5), 7), badge(6, "真的贏過「不給」嗎", C_GREEN)]
    if S.at("g1"):
        out += [quiet(Line(P(-5.6, -2.0), P(5.6, -2.0)).set_stroke(ROCK_E, 4)), climber(P(-4.3, -.65), 1.0, "happy", "hold"), skill_doc(P(-2.45, -.55), .72, 3, title=False),
                climber(P(3.2, -.65), 1.0, "think", "shrug"), big("？", P(0, -.4), C_AMBER, .16),
                lbl("有 Skill", P(-3.0, 1.2), C_SKILL, .052), lbl("什麼都不給", P(3.2, 1.2), C_SUB, .052)]
    elif S.span("g2", "g3"):
        on = S.at("g3")
        for q, (xx, v, c) in enumerate(((-5.0, 79.2, C_SKILL), (-3.1, 74.6, C_SKILL), (-1.2, 62, C_SKILL)) if not on else ()):
            out.append(VGroup(box(3.2, 3.2, GREY, "#121C2E", 1, P(-4.0 + 4.0 * q, -.3), .14, 2.6), vb(-4.0 + 4.0 * q - .5, -1.5, (50, 40, 56)[q], .024, GREY, .7), vb(-4.0 + 4.0 * q + .5, -1.5, v, .024, c, .7)))
        if on:
            st = VGroup()
            for i in range(7, -1, -1):
                st.add(box(3.6, 2.9, C_SUB if i else C_SKILL, "#121C2E", 1, P(-2.2 + .26 * i, -.75 + .2 * i), .14, 2.6))
            st.add(quiet(VGroup(*[Line(P(-3.4, .1 - .75 * i), P(-1.0, .1 - .75 * i)).set_stroke(c, 14, .9) for i, c in enumerate((C_SUB, C_TAPE, C_SKILL))])))
            out += [st, big("528 組", P(4.0, .1), C_WHITE, .085), lbl("三種跑法一起比", P(4.0, -.95), C_SUB, .046)]
    elif S.span("g4", "g7"):
        out.append(quiet(Line(P(-1.2, 2.1), P(-1.2, -2.45)).set_stroke(C_WHITE, 4)))
        out.append(lbl("0", P(-1.2, 2.45), C_WHITE, .044))
        two = S.on("g6")
        y1 = 1.0 if two else -.2
        out += [ci_row(y1, .76, 11.36, 6.06, C_GREEN, h=.7), lbl("比錄影帶", P(-4.2, y1), C_WHITE, .050), VGroup(B("+6.06", .064, C_GREEN).move_to(P(5.15, y1 + .12)), T("百分點", .038, C_SUB).move_to(P(5.15, y1 - .45)))]
        if two:
            out += [ci_row(-1.35, -2.27, 7.95, 2.84, "#8FA3C2", h=.7, over=C_AMBER if S.at("g7") else None), lbl("比不給", P(-4.2, -1.35), C_WHITE, .050), VGroup(B("+2.84", .064, C_AMBER if S.at("g7") else C_WHITE).move_to(P(5.15, -1.23)), T("百分點", .038, C_SUB).move_to(P(5.15, -1.8)))]
        out.append(foot("Skill 的平均差距（百分點）與 95% 信賴區間・528 組"))
    elif S.at("g8"):
        y = -1.35
        out += [quiet(Line(P(-6.0, y), P(6.0, y)).set_stroke(ROCK_E, 5)), quiet(Line(P(-1.2, 1.15), P(-1.2, -2.3)).set_stroke(C_WHITE, 4)),
                VGroup(RoundedRectangle(corner_radius=.12, width=4.3, height=.34).set_fill("#8FA3C2", .5).set_stroke("#8FA3C2", 2).move_to(P(0, y - .35)),
                       quiet(Rectangle(width=.95, height=.3).set_fill(C_AMBER, .95).set_stroke(width=0).move_to(P(-1.68, y - .35)))),
                climber(P(.3, y + 1.5), 1.1, "think", "stand"), big("很可能有", P(3.7, .75), C_GREEN, .075), lbl("還不能打包票", P(3.7, -.25), C_WHITE, .052), lbl("和不給一樣好", P(-1.75, 1.55), C_SUB, .044)]
    elif S.span("g9", "g10"):
        x = 0 if S.at("g9") else -3.9
        out.append(trav(VGroup(dice(P(x, .0), 2.0, 1), B("只跑一次", .050, C_WHITE).move_to(P(x, -1.75)))))
        if S.at("g10"):
            out += [palette(P(2.3, .25), s=1.25), lbl("全失敗也算進去", P(2.3, -1.9), C_RED, .050),
                    quiet(RoundedRectangle(corner_radius=.1, width=.78, height=3.3).set_stroke(C_RED, 4).move_to(P(2.3 + 2.5 * .62 * 1.25, .25)))]
    elif S.span("g11", "g13"):
        x = 4.42 if S.at("g11") else 0
        out.append(trav(VGroup(*[dice(P(x - 4.9 + .95 * (i % 2) + (.475 if i == 4 else 0), .75 - .95 * (i // 2)), .82, (3, 5, 1, 5, 3)[i]) for i in range(5)],
                               B("每題 5 次", .046, C_WHITE).move_to(P(x - 4.42, -2.1)))))
        if S.on("g12"):
            base, u = -1.75, .046
            out.append(quiet(Line(P(-1.6, base), P(5.6, base)).set_stroke(ROCK_E, 4)))
            for x, t, v, c in ((.4, "有 Skill", 66, C_SKILL), (3.7, "什麼都不給", 55, GREY)):
                out.append(VGroup(vb(x, base, v, u, c, 1.8), B(f"約 {v}%", .056, C_WHITE).move_to(P(x, base + v * u + .36)), B(t, .046, C_WHITE).move_to(P(x, base - .42))))
        if S.at("g13"):
            out.append(foot("加權平均是我們自己算的，沒有信賴區間"))
        else:
            out.append(foot("同一套 Codex 設定・按題數加權"))
    elif S.at("g14"):
        out += [palette(P(-3.4, .1), s=1.25, lit={0, 1, 5}), quiet(arrow(P(-.75, .1), P(.25, .1), C_WHITE, 6))]
        out.append(quiet(Line(P(.6, -.45), P(6.1, -.45)).set_stroke(C_WHITE, 4)))      # 零線：和「什麼都不給」一樣好
        for x, h, c, n in ((3.7, 2.2, C_GREEN, "成功為主"), (5.35, -1.0, C_RED, "全失敗")):
            out.append(VGroup(RoundedRectangle(corner_radius=.07, width=1.1, height=abs(h)).set_fill(c, .95).set_stroke(width=0).move_to(P(x, -.45 + h / 2 + (.04 if h > 0 else -.04))),
                              B(n, .044, c).move_to(P(x, -.85 if h > 0 else -.05))))
        out += [lbl("原料", P(-3.4, -2.15), C_WHITE, .050), lbl("和不給一樣好", P(1.5, -.85), C_SUB, .038)]
    elif S.span("g16", "g18"):
        m1, m2 = mountain(P(-2.6, -1.68), 5.0, 2.35, 4, C_SKILL), mountain(P(3.7, -1.68), 4.8, 3.5, 7)
        m1.add(climber(m1.peak + P(.05, .78), .6, "happy", "stand"))
        out += [quiet(VGroup(Polygon(m1.peak + P(.05, 1.15), P(-5.2, -1.68), P(0, -1.68)).set_fill("#FFF7DA", .07).set_stroke(width=0))), m1,
                *([VGroup(fade(m2, .4), fog(3.7, -.65))] if S.on("g17") else [])]
        t = "非盲測裁判" if S.at("g16") else "同一批題目"
        out.append(lbl(t, P(-2.6, -2.08), C_WHITE, .050))
        if S.at("g16"):
            out += [judge(P(3.3, .05), 1.3), lbl("LLM 標註", P(3.3, -1.95), C_WHITE, .050), foot("528 組（Codex 設定）・未全數人工複核")]
        if S.on("g17"):
            out.append(quiet(VGroup(CurvedArrow(P(-4.7, .1), P(-3.3, 1.5), angle=-1.3, tip_length=.22), CurvedArrow(P(-1.6, 1.35), P(-.5, -.3), angle=-1.1, tip_length=.22)).set_color(C_SKILL).set_stroke(width=6)))
        if S.at("g18"):
            out += [big("？", P(3.7, .05), C_AMBER, .13), lbl("新任務", P(3.7, -2.08), C_WHITE, .050)]
    else:
        for i, (y, t, c) in enumerate(((.95, "有 Skill", C_SKILL), (-1.35, "沒有 Skill", GREY))):
            g = VGroup(quiet(Line(P(-3.4, y - .55), P(3.0, y - .55)).set_stroke(c, 6)),
                       *[quiet(Dot(P(-2.6 + 1.3 * j, y - .55), radius=.13, color=c)) for j in range(5)], B(t, .044, C_WHITE).move_to(P(-5.4, y)))
            x = -3.9 if S.at("g19") else (-1.2 if S.at("g20") else 2.75)
            out.append(g)
            out.append(climber(P(x, y + .25), .6, "neutral" if S.k < 20 else "happy", "stand"))
            if S.on("g21"):
                out.append(gate(P(4.9, y - .1), .82, None))
                out.append(bolt(P(0, y - .3), s=1.15, ghost=i == 1))
        if S.at("g21"):
            out.append(quiet(RoundedRectangle(corner_radius=.2, width=.75, height=3.4).set_stroke(C_AMBER, 5).move_to(P(0, -.7))))
            out.append(lbl("行為差在哪", P(.3, 2.4), C_AMBER, .050))
    return out


# ============================ sc08 山頂 ============================
def sc08(k):
    S = Seq("sc08", k)
    out = [rock_bg(C_AMBER, P(0, 1.5), 8)]
    if S.at("z1"):
        return [out[0], plumb_at(P(0, .75), .62, False, "happy"), lbl("完整文章在說明欄", P(0, -1.9), C_WHITE, .062)]
    X = (-3.7, .35, 4.3)
    Y = lambda x: -1.75 + (x + 6.6) * .13          # 山稜
    ridge = VGroup(Polygon(P(-9, -5.5), P(-9, Y(-9)), P(9, Y(9)), P(9, -5.5)).set_fill(ROCK, 1).set_stroke(width=0), Line(P(-9, Y(-9)), P(9, Y(9))).set_stroke(ROCK_E, 3))
    out.append(quiet(VGroup(ridge, *[Polygon(P(x, Y(x)), P(x + 1.9, Y(x + 1.9)), P(x + .8, Y(x) - 1.5)).set_fill(ROCK_L, .5).set_stroke(width=0) for x in np.arange(-7, 6, 2.1)])))
    if S.at("r1"):
        out += [climber(P(-4.7, Y(-4.7) + 1.42), 1.05, "happy", "cheer"), big("很可能有", P(1.3, 1.2), C_GREEN, .090), lbl("看你拿什麼做", P(1.3, .15), C_WHITE, .056)]
        return out
    st = 0 if S.on("r3") else -1
    st = 1 if S.on("r5") else st
    st = 2 if S.on("r7") else st
    for i, x in enumerate(X):
        y, on = Y(x) + .25, i <= st
        g = VGroup()
        if i == 0:
            pts = [P(x - .9, y + .55), P(x, y + 1.25), P(x + .9, y + 1.95)]
            g.add(*[bolt(q, s=1.45) for q in pts])
            if S.on("r4"):
                g.add(rope([q + DOWN * .29 for q in pts], C_WHITE, 5, .9))
        elif i == 1:
            for dx, bb in ((-.75, .1), (.75, 1.55)):
                g.add(vb(x + dx - .3, y + .2, 1.75, 1, GREY, .52), vb(x + dx + .3, y + .2, bb, 1, C_SKILL, .52))
        else:
            if not S.on("r8"):              # r8：票券退場，換成兩張長得像的 Skill
                g.add(ticket(P(x - .65, y + 1.15), True, 1.15), ticket(P(x + .65, y + 1.15), False, 1.15))
        if i == 1 and on:
            g.add(B("粗心", .038, C_SUB).move_to(P(x - .75, y + 2.16)), B("判斷", .038, C_SUB).move_to(P(x + .75, y + 2.16)))
        if not on or i < st:
            fade(g, .3 if not on else (.22 if S.on("r7") else .4))
        out.append(g)
        if on:
            t = ("釘住步驟", "治粗心，不治判斷", "從成功寫起")[i]
            out.append(lbl(t, P(x, Y(x) - .5), C_WHITE if i == st and not S.on("r8") else C_SUB, .046))
    if S.on("r8"):
        yy = Y(X[2]) + 1.45
        d1, d2 = skill_doc(P(X[2] - .28, yy + .12), .62, 4, title=False), skill_doc(P(X[2] + .28, yy - .12), .62, 4, title=False)
        d1.overlap_ok = d2.overlap_ok = True
        out += [d1, d2, lbl("先合併太像的", P(X[2], Y(X[2]) - 1.2), C_WHITE, .046)]
    if S.at("r6"):
        out.append(VGroup(cmd("run-tests", P(X[1] - .3, 2.42), C_GREEN, 2.6), quiet(Circle(radius=.24).set_fill(C_GREEN, 1).set_stroke(width=0).move_to(P(X[1] + 1.45, 2.42)))))
    cx = {-1: -6.0, 0: -5.75, 1: -1.75, 2: 2.3}[st]
    out.append(climber(P(cx, Y(cx) + .84), .6, "happy", "stand").set_z_index(20))      # 走過長條「前面」
    return out


BUILDERS = {f"sc{i:02d}": f for i, f in enumerate((sc01, sc02, sc03, sc04, sc05, sc06, sc07, sc08), 1)}


class Storyboard(Board):
    ONLY = os.environ.get("BOARD_ONLY", "")

    def construct(self):
        self.camera.background_color = DARK_BG
        if os.environ.get("BOARD_PART"):          # board_par.py：各場平行畫，各寫各的資料夾
            _k.ODIR = _k.ODIR / "board-parts" / self.ONLY
        for sc in _k._SCRIPT["scenes"]:
            if self.ONLY and sc["id"] not in self.ONLY.split(","):
                continue
            for k, s in enumerate(sc["sentences"]):
                self.clear()
                self.add(*BUILDERS[sc["id"]](k))
                self.beat(f"{s['id']}-{sc['id']}", s.get("visual", ""), cam=CAMS.get(s["id"], CAM))
