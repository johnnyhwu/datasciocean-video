"""v013 分鏡＝動畫關鍵影格：每場一個 builder，scNN(k) 回傳第 k 句（0 起算）講完時的 (鏡頭, 物件)。

v3 連續空間：所有物件都放在世界座標（world.py 的站點），鏡頭 (點, 寬) 在站與站之間平移、推近、拉遠。
動畫（scenes.py）沿用同一套 builder：句子開頭把畫面從上一拍演進到這一拍，鏡頭同時移動。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v013-active-saddler \
    PYTHONPATH=lib:videos/v013-active-saddler uv run python -m manim -qm videos/v013-active-saddler/board.py Storyboard
  uv run python lib/checks/board.py v013-active-saddler
"""
import os

from world import *  # noqa: F401,F403
import kit as _k


class _Seq:
    def __init__(self, scid, k):
        sc = next(s for s in _k._SCRIPT["scenes"] if s["id"] == scid)
        self.ids = [s["id"] for s in sc["sentences"]]
        self.k = k
        self.sid = self.ids[k]

    def i(self, sid):
        if sid not in self.ids:
            raise KeyError(f"分鏡用到不存在的句子 ID：{sid}")
        return self.ids.index(sid)

    def on(self, sid):
        return self.k >= self.i(sid)

    def only(self, a, b=None):
        return self.on(a) and (b is None or not self.on(b))

    def at(self, *sids):
        return self.sid in sids


def R(st, x, y):
    return st + P(x, y)


def lab(s, pos, col=TXT, frac=0.045, bold=True):
    return txt(s, frac, col, bold).move_to(pos)


def frac_for(w, base=0.045):
    """鏡頭拉遠時字要跟著放大，畫面上的實際字級才不會低於下限。"""
    return max(base, base * w / W0)


def pinned(cam, m, fx=0.1, fy=0.14):
    """釘在畫面角落、跟著鏡頭走的東西（回信題卡）：依鏡頭換算世界座標與大小。"""
    p, w = cam
    h = w * 9 / 16
    m = m.copy().scale(w / W0)
    m.move_to(np.array(p) + P((fx - .5) * w, (.42 - fy) * h))
    return m


# ---------------- 共用場景件 ----------------
T_BASE_Y, COIN_T = -2.2, 0.12


def towers(st, right_n=30, left_n=7, flags=True, prices=True, names=False, right_price="$1,360", flag_at=None, dim=False):
    xl, xr = st[0] - 2.4, st[0] + 2.4
    by = st[1] + T_BASE_Y
    L_ = coin_stack(left_n, P(xl, by), t=COIN_T)
    R_ = coin_stack(right_n, P(xr, by), t=COIN_T)
    out = [L_, R_]
    if flags:
        out.append(flag("58.5%", L_.top_pt, h=.9))
        if flag_at and right_n > flag_at:
            # 塔繼續往上長、成績沒動：58.5% 改掛在塔左側那個高度（虛線刻度）
            y = by + COIN_T * flag_at
            tick = DashedLine(P(xr - .7, y), P(xr - 1.25, y), dash_length=.08).set_stroke(GOLD, 3)
            tg = VGroup(RoundedRectangle(corner_radius=.05, width=1.25, height=.48).set_fill(GOLD, 1).set_stroke(width=0),
                        B("58.5%", 0.045, SCREEN))
            tg[1].move_to(tg[0])
            tg.next_to(tick, LEFT, buff=0)
            out.append(VGroup(tick, tg))
        else:
            ftop = P(xr, by + COIN_T * (flag_at or right_n))
            out.append(flag("58.5%", ftop, h=.9))
    if prices:
        out.append(lab("$298", P(xl - 1.55, by + COIN_T * left_n - .35), GOLD, 0.06))
        out.append(lab(right_price, P(xr + 1.75, by + COIN_T * right_n - .2), C_ORNG, 0.06))
    if names:
        out.append(lab("動態選題", P(xl, by - .38), P_AQUA, 0.042))
        out.append(lab("隨機順序", P(xr, by - .38), MUTED, 0.042))
    if dim:
        for m in out:
            m.set_opacity(.35)
    return out


def wrench(c, s=0.7):
    g = VGroup(RoundedRectangle(corner_radius=.06, width=.18 * s * 2, height=1.0 * s).set_fill("#B9CFCA", 1).set_stroke(width=0),
               Annulus(inner_radius=.14 * s, outer_radius=.3 * s).set_fill("#B9CFCA", 1).set_stroke(width=0).shift(UP * .55 * s))
    return g.move_to(c).rotate(-.6)


# S1 生產線的配置（相對 S1）
def line_base(st, shell=True, shell_dash=False, patches=0, arm_glass=False, jar_level=.85, jar_limit=False, disp=False,
              disp_mood="ok", cards_belt=0, red_out=False, record=False, coin_out=False, coin_arm=False, pile=True):
    out = [conveyor(R(st, -5.2, -1.35), R(st, 2.0, -1.35))]
    if pile:
        out.append(VGroup(*[qcard("back", mark=(i == 3)).move_to(R(st, -5.55 + .05 * i, -.55 + .06 * i)) for i in range(4)]))
    out.append(agent_bot(R(st, -1.2, .05), 1.0, shell=shell, patches=patches, shell_dash=shell_dash))
    arm = repair_arm(R(st, 3.4, -1.5), 1.0, glass=arm_glass)
    if arm_glass:
        lock = VGroup(RoundedRectangle(corner_radius=.05, width=.36, height=.28).set_fill(GOLD, 1).set_stroke(width=0),
                      Arc(radius=.12, start_angle=0, angle=PI).set_stroke(GOLD, 4).shift(UP * .14)).move_to(R(st, 4.2, .25))
        arm.add(lock)
    out.append(arm)
    out.append(coin_jar(R(st, 5.0, -.9), jar_level, limit=jar_limit))
    if disp:
        out.append(dispatcher(R(st, -4.1, -.45), .9, "clip", disp_mood))
    if cards_belt:
        out.append(VGroup(*[qcard("gray").move_to(R(st, -3.3 + .7 * i, -.83)) for i in range(cards_belt)]))
    if red_out:
        out.append(qcard("red").move_to(R(st, 1.35, -.83)))
    if record:
        out.append(VGroup(Rectangle(width=.5, height=.62).set_fill("#EADBC0", 1).set_stroke(width=0),
                          *[Line(LEFT * .17, RIGHT * .17).set_stroke("#6B5A44", 2).shift(UP * (.18 - .12 * j)) for j in range(4)])
                   .move_to(R(st, 2.35, .3)))
    if coin_out:
        out.append(VGroup(coin2d(.2).move_to(R(st, 5.0, -2.05)),
                          *[Line(R(st, 5.0 + dx, -1.72), R(st, 5.0 + dx, -1.86)).set_stroke(C_ORNG, 2, .7) for dx in (-.12, .12)]))
    if coin_arm:
        out.append(coin2d(.2).move_to(R(st, 2.3, -2.0)))
    return out


def sc02(k):
    S = _Seq("sc02", k)
    st = S0
    cam = (st, W0)
    push = S.only("h4", "h5")
    out = towers(st, names=not push)
    if not S.on("h4"):
        out.append(wrench(R(st, 0, -1.4)))
    if S.on("h4"):
        out += [patch(.42).move_to(R(st, -3.45, -.45)), price_tag("+45%", 0.05).move_to(R(st, -4.95, -.45))]
        if push:
            out.append(lab("每個補丁", R(st, -3.9, .3), H_BLUE, 0.045))
            cam = (R(st, -2.9, -1.0), 7.6)
    if S.at("h5"):
        out.append(plumb_at(R(st, 0, 1.6), .3, curled=True))
    if S.on("h6"):
        out.append(VGroup(*[qcard("back", mark=(i == 3)).move_to(R(st, .03 * i, -1.55 + .05 * i)) for i in range(4)]))
        top = qcard("gray").move_to(R(st, .1, -.55)).rotate(.12)
        clip = VGroup(Line(R(st, .1, -.12), R(st, .3, .25)), Line(R(st, .1, -.12), R(st, .42, .1))).set_stroke(GOLD, 5)
        out += [VGroup(top, clip), lab("先修哪一題", R(st, 0, 1.0), GOLD, 0.06)]
    return cam, out


def sc03(k):
    S = _Seq("sc03", k)
    st = S1
    cam = (st, W0)
    kw = dict(shell=S.on("b2"), shell_dash=S.at("b2"), patches=1 if S.on("b5") else 0, arm_glass=S.on("b6"),
              disp=S.on("b6"), disp_mood="puzzled" if S.at("b9b") else "ok",
              cards_belt=3 if S.on("b7") else (2 if S.on("b4") else 0), red_out=S.only("b4", "b6"), record=S.only("b4", "b6"),
              coin_out=S.on("b8"), coin_arm=S.on("b9"), jar_limit=S.on("b9"), jar_level=.85 if not S.on("b8") else (.62 if S.on("b9") else .72))
    out = line_base(st, **kw)
    # 一次只亮一個主標籤（講完就收）
    if S.only("b3", "b5"):
        out.append(lab("Harness", R(st, -1.2, 1.5), H_BLUE))
    if S.at("b5", "b6"):
        out.append(lab("AutoSaddler", R(st, 2.9, 1.15), H_BLUE, 0.045))
    if S.only("b6", "b8"):
        out.append(lab("ActiveSaddler", R(st, -4.1, -2.2), P_AQUA, 0.045))
    if S.at("b7"):
        out.append(lab("每輪 ≤ 3 題", R(st, -3.5, 1.05), P_AQUA))
    if S.only("b8", "b9b"):
        out.append(lab("rollout", R(st, 5.0, .9), C_ORNG, 0.045))
    if S.at("b9"):
        out.append(lab("上限", R(st, 6.0, .35), RED, 0.045))
    if S.at("b2", "b3"):
        cam = (R(st, -1.2, .1), 10.5)
    if S.at("b8", "b9"):
        cam = (R(st, 4.2, -.5), 8.5)
    if S.at("b9b"):
        cam = (R(st, 0, .1), 17.0)
    return cam, out


def sc04(k):
    S = _Seq("sc04", k)
    st = S2
    cam = (st, W0)
    out = []
    roll_c = R(st, -2.8, 1.15)
    stage1 = not S.on("b10")
    if stage1 or S.on("c14"):
        fade = 1.0 if S.on("c14") else (.75 if S.on("c5") else 0.0)
        ticks = [.2, .45, .3, .7, .55, .9, .8]
        if S.on("c6"):
            ticks = [.2, .45, .85, .7, .15, .9, .8]
        roll = paper_roll(roll_c, fade=fade, ticks=ticks)
        if S.on("c2") and not S.on("c3"):
            roll = paper_roll(roll_c, ticks=[.3, .3, .6, .6, .6, .85, .85])
            for i, b in enumerate(roll.bars):
                b.set_fill([F_PURP, F_PURP, H_BLUE, H_BLUE, H_BLUE, P_AQUA, P_AQUA][i], 1)
        if S.on("c14"):
            roll.scale(.55).move_to(R(st, -2.8, -1.4))
            bin_ = VGroup(Polygon(R(st, -4.1, -1.0), R(st, -1.5, -1.0), R(st, -1.8, -2.6), R(st, -3.8, -2.6))
                          .set_fill(STEEL_D, 1).set_stroke(STEEL, 3))
            out += [VGroup(bin_, roll), lab("過時", R(st, 1.6, .2), RED, 0.07)]
            return cam, out
        out.append(roll)
        if S.only("c1", "c2"):
            out += [lab("隨機", R(st, -4.3, -.12), MUTED, 0.045), lab("先易後難", R(st, -1.5, -.12), TXT, 0.045)]
        if S.on("c4"):
            out.append(lab("複習表", R(st, -2.8, 2.58), TXT, 0.05))
            cal = VGroup(RoundedRectangle(corner_radius=.06, width=.8, height=.72).set_fill("#EADBC0", 1).set_stroke(width=0),
                         Rectangle(width=.8, height=.18).set_fill(RED, 1).set_stroke(width=0).shift(UP * .27),
                         M("-1月", 0.04, SCREEN).shift(DOWN * .08))
            out.append(cal.move_to(R(st, .2, 1.6)))
        out.append(conveyor(R(st, -5.6, -1.6), R(st, 1.2, -1.6)))
        # 輸送帶尾端的「已過」箱子（c7：沒修好的紅卡被推進去）
        crate = VGroup(Polygon(R(st, 1.35, -1.75), R(st, 2.55, -1.75), R(st, 2.4, -2.6), R(st, 1.5, -2.6)).set_fill(STEEL_D, 1).set_stroke(STEEL, 3))
        q = [qcard("gray").move_to(R(st, -4.8 + .75 * i, -1.08)) for i in range(5)]
        if S.on("c7"):
            q[4] = qcard("red").move_to(R(st, 1.95, -2.0)).rotate(-.25)
            crate.add(q[4])
            crate.add(*[Line(R(st, 1.85 + .2 * j, -1.35), R(st, 1.95 + .2 * j, -1.0)).set_stroke(MUTED, 2, .6) for j in range(3)])
        if S.on("c8"):
            q[1] = qcard("green").move_to(q[1].get_center())
        out.append(VGroup(*q[:4]))
        if not S.on("c7"):
            out.append(q[4])
        out.append(crate)
        out.append(agent_bot(R(st, 3.3, .2), 1.0, patches=1 if S.on("c6") else 0, warp=.7 if S.on("c6") else 0))
        if S.on("c3"):
            out.append(VGroup(*[coin2d(.15).move_to(R(st, 2.95 + .38 * i, -1.35)) for i in range(5)]))
            if S.only("c3", "c4"):
                out.append(lab("跑 5 次", R(st, 3.75, -1.95), C_ORNG, 0.042))
        if S.on("c8"):
            out.append(coin2d(.2).move_to(R(st, 5.4, -1.85)))
        out.append(coin_jar(R(st, 5.4, -.4), .7 if not S.on("c8") else .62, s=.8))
        if S.at("c7", "c8"):
            cam = (R(st, .2, -.9), 9.5)
            out = [m for m in out if not any(isinstance(x, Text) for x in m.get_family())]
        if S.on("c9"):
            cam = (R(st, -3.4, -.3), 8.0)
            cards = [qcard("back", 1.0, 1.32) for _ in range(3)]
            if S.on("c10"):
                cards = [qcard("gray", 1.0, 1.32) for _ in range(3)]
            g = VGroup(*cards).arrange(RIGHT, buff=.45).move_to(R(st, -3.9, .5))
            out = [m for m in out if m is not roll and not any(isinstance(x, Text) for x in m.get_family())]
            out = [m for m in out if m.get_center()[1] < st[1] - 1.3 or m.get_center()[0] > st[0] - .5]   # 推近時把卡下面的雜物收掉
            out.append(g)
            if S.on("c10"):
                for c in cards:
                    c.add(VMobject().set_points_as_corners([c.get_center() + P(-.25, .1), c.get_center() + P(-.05, -.12),
                                                            c.get_center() + P(.1, .05), c.get_center() + P(.28, -.18)]).set_stroke(F_PURP, 4))
                knot = Dot(R(st, -3.9, -1.25), radius=.16, color=F_PURP)
                lines = VGroup(*[Line(c.get_bottom(), knot.get_center()).set_stroke(F_PURP, 3) for c in cards])
                out += [lines, knot]
        return cam, out
    # 數線段（站外的空地：S2 右邊 10 單位）：兩條數線同一個比例尺（50～75），GAIA2 三點擠成一團，c12 用放大框拆開
    nc = R(st, 10, 0)
    cam = (nc, W0)
    y1, y2 = nc[1] - .1, nc[1] - 1.9
    LO, HI, NW = 50, 75, 6.4
    nl1 = number_line(P(nc[0] + .8, y1), LO, HI, w=NW, step=5, labels=False)
    nl2 = number_line(P(nc[0] + .8, y2), LO, HI, w=NW, step=5, labels=False)
    out.append(nl1)
    out.append(sign(R(nc, -4.1, y1 - nc[1]), "phone", "GAIA2", w=2.6))
    if S.on("b10b"):
        out.append(nl2)
        out.append(sign(R(nc, -4.1, y2 - nc[1]), "term", "TB2", w=2.6, small="89 題"))
    if S.on("c11"):
        out.append(VGroup(ndot(nl1, 55.4, y1, GRAY, r=.1), ndot(nl1, 55.7, y1, H_BLUE, True, r=.1), ndot(nl1, 55.9, y1, H_BLUE, True, r=.1)))
    if S.on("c12"):
        # 放大框：55～56 的細刻度
        bx = RoundedRectangle(corner_radius=.08, width=4.6, height=1.45).set_fill(SCREEN, 1).set_stroke(MUTED, 2).move_to(P(nc[0] + 1.6, y1 + 1.55))
        zl = number_line(P(bx.get_center()[0], bx.get_center()[1] - .15), 55, 56, w=3.6, step=.5, labels=False)
        yz = bx.get_center()[1] - .15
        cx = nl1.x_of(55.65)
        legs = VGroup(Line(P(cx - .08, y1 + .14), bx.get_corner(DL) + RIGHT * .5), Line(P(cx + .08, y1 + .14), bx.get_corner(DR) + LEFT * .5)).set_stroke(MUTED, 2, .7)
        for m in legs:
            m.cross_ok = True
        zd = VGroup(ndot(zl, 55.4, yz, GRAY), ndot(zl, 55.7, yz, H_BLUE, True), ndot(zl, 55.9, yz, H_BLUE, True))
        out += [legs, VGroup(bx, zl, zd)]
        if not S.on("c13"):
            out += [lab("55.4", P(zl.x_of(55.4), yz + .48), MUTED, 0.04), lab("55.7", P(zl.x_of(55.7) - .1, yz + .48), H_BLUE, 0.04),
                    lab("55.9", P(zl.x_of(55.9) + .25, yz + .48), H_BLUE, 0.04)]
    if S.on("c13"):
        out += [ndot(nl2, 70.8, y2, H_BLUE, True, r=.1), ndot(nl2, 72.5, y2, GRAY, r=.1),
                lab("70.8", P(nl2.x_of(70.8) - .4, y2 + .45), H_BLUE, 0.042), lab("72.5", P(nl2.x_of(72.5) + .4, y2 + .45), MUTED, 0.042),
                lab("類別", P(nl2.x_of(70.8) - .4, y2 - .45), H_BLUE, 0.04), lab("隨機", P(nl2.x_of(72.5) + .4, y2 - .45), MUTED, 0.04)]
    return cam, out


MAIL = lambda st="red": qcard(st, icon="mail")


def sc05(k):
    S = _Seq("sc05", k)
    st = S3
    cam = (st, W0)
    out = []
    pin_on = S.only("d10", "d17")
    if not S.on("d4"):
        for i, x in enumerate((-3.2, 0, 3.2)):
            mid = i == 1
            out.append(slot_machine(R(st, x, .4), 1.1, pulled=mid and S.on("d2"), lit=mid and S.on("d2")))
        if S.on("d2"):
            out.append(lab("臂", R(st, 1.35, 1.75), F_PURP, 0.055))
        if S.on("d3"):
            out.append(VGroup(*[qcard("gray").move_to(R(st, -.65 + .65 * j, -1.55)) for j in range(3)]))
            out.append(VGroup(patch(.42).move_to(R(st, 2.4, -1.55)), check2(s=.25).move_to(R(st, 3.1, -1.55))))
        return cam, out
    three = S.on("d15")
    meas = S.on("d19")
    blind = False
    # 三座櫃子
    lw = 2.6 if three else 3.2
    lx, rx = (-4.3, 4.3) if three else (-3.4, 3.4)
    sc_ = .6 if meas else 1.0
    cy = 1.55 if meas else 0.0
    if blind:
        out += sc05_blind(S, st)
        return cam, out
    # 左：類別大抽屜
    big = drawer_cab(R(st, lx, cy), 1, 1, lw, 2.7, lit={(0, 0): (GREEN if S.on("d8") else RED)})
    big_items = VGroup(big)
    if S.on("d5") and not S.on("d7"):
        junk = VGroup(*[Circle(.09).set_fill(MUTED, 1).set_stroke(width=0).move_to(R(st, lx - .8 + .3 * (j % 6), cy + .55 - .25 * (j // 6))) for j in range(18)])
        screw = VGroup(Line(UP * .2, DOWN * .2).set_stroke(GOLD, 5), Line(LEFT * .12, RIGHT * .12).set_stroke(GOLD, 5).shift(UP * .2)).move_to(R(st, lx, cy - .75))
        big_items.add(junk, screw)
    if S.on("d7") and not meas:
        stack = VGroup()
        n_top = 0 if not S.on("d7b") else 10
        if S.on("d9"):
            n_top = 4
        mail = MAIL("red").move_to(R(st, lx, cy - .75))
        if not pin_on and not S.on("d17"):
            big_items.add(mail)
        for j in range(n_top):
            stack.add(qcard("green" if (S.on("d8") and j >= n_top - 3) else "gray", .5, .66).move_to(R(st, lx - .62 + .14 * (j % 10), cy - .15 + .03 * j)))
        big_items.add(stack)
    if meas:
        big_items.scale(sc_, about_point=R(st, lx, cy))
    out.append(big_items)
    if S.on("d4") and not meas:
        if S.at("d4b"):
            out.append(lab("類別", R(st, lx, cy + 1.75), F_PURP, 0.05))
        if S.on("d7b") and S.only("d7b", "d10"):
            out.append(lab("時間類", R(st, lx, cy - 1.75), TXT, 0.045))
        if S.at("d7"):
            out.append(lab("回信題", R(st, lx + 2.4, cy - .75), RED, 0.045))
        if S.only("d8", "d9"):
            out.append(lab("0.62 → 0.12", R(st, lx, cy + 1.75), GREEN, 0.05))
        if S.only("d9", "d10"):
            out.append(lab("選中 3 次", R(st, lx, cy + 1.75), TXT, 0.05))
        if S.at("d9b"):
            out.append(repair_arm(R(st, lx + 2.9, cy - 1.0), .6).set_opacity(.55))
    # 右：單題小抽屜牆（5×15＝75 格，一題一格）
    lit = {}
    if S.at("d6"):
        lit = {(r, c): GOLD for r, c in [(0, 1), (1, 5), (2, 12), (3, 7), (4, 0), (0, 9), (2, 2), (4, 13), (1, 10), (3, 3), (4, 6), (0, 14)]}
    wx = 6.4 if (S.on("d17") and not meas) else rx
    wall = drawer_cab(R(st, wx, cy), 5, 15, lw if three else 3.6, 2.8, col=F_PURP, fill=.08, lit=lit)
    wall_items = VGroup(wall)
    cal_cell = wall.cells[2][9]
    if S.on("d12") and not meas:
        cc = cal_cell.get_center()
        wall_items.add(cross2(s=.11).move_to(cc))
        if S.on("d13"):
            wall_items.add(VGroup(*[Dot(cc + P(np.cos(a) * .12, np.sin(a) * .08), radius=.025, color=MUTED) for a in np.linspace(0, TAU, 7)]))
    if meas:
        wall_items.scale(sc_, about_point=R(st, wx, cy))
    out.append(wall_items)
    if S.on("d4") and not meas:
        if S.at("d4b"):
            out.append(lab("單題", R(st, rx, cy + 1.95), F_PURP, 0.05))
        if S.only("d11", "d15"):
            out.append(lab("75", R(st, rx + 2.4, cy + 1.2), TXT, 0.06))
        if S.only("d12", "d15"):
            out.append(lab("行事曆題", R(st, rx - .3, cy - 1.95), RED, 0.045))
        if S.only("d13", "d15"):
            note_ = VGroup(RoundedRectangle(corner_radius=.05, width=2.3, height=.55).set_fill("#EADBC0", 1).set_stroke(width=0),
                           T("最近修好了", 0.04, SCREEN))
            note_[1].move_to(note_[0])
            out.append(note_.move_to(R(st, rx - 1.0, cy + 1.95)))
        if S.only("d14", "d15"):
            out.append(lab("6 → 52", R(st, rx + 1.6, cy - 1.95), RED, 0.05))
    if S.at("d5"):
        cam = (R(st, lx, cy), 11.0)
    if S.at("d6"):
        cam = (R(st, rx, cy), 11.0)
    if S.on("d7") and not S.on("d11"):
        cam = (R(st, lx + .8, cy), 11.0)
    if S.on("d11") and not S.on("d15"):
        cam = (R(st, rx, cy), 11.0)
    # 中：症狀抽屜（5×7＝35 格，一個失敗症狀一格）
    if three:
        p3, p8 = (2, 6), (0, 2)
        lit2 = {}
        gold_cell = p3 if (S.on("d17") and not meas) else (p8 if S.on("d15b") else None)
        symp = drawer_cab(R(st, 0, cy), 5, 7, 3.0, 2.8, col=F_PURP, fill=.16, gold=gold_cell, lit=lit2)
        sym_items = VGroup(symp)
        p8c = symp.cells[p8[0]][p8[1]].get_center()
        p3c = symp.cells[p3[0]][p3[1]].get_center()
        if S.on("d15b") and not meas:
            if not S.on("d17"):
                sym_items.add(VGroup(*[Line(LEFT * .12, RIGHT * .12).set_stroke(TXT, 2).shift(UP * (.08 - .08 * j)) for j in range(2)],
                                     Line(LEFT * .12, RIGHT * .02).set_stroke(RED, 2).shift(DOWN * .08)).move_to(p8c + UP * .04))
        if meas:
            sym_items.scale(sc_, about_point=R(st, 0, cy))
        out.append(sym_items)
        if not meas:
            if S.at("d15"):
                out.append(lab("症狀", R(st, 0, cy + 1.8), GOLD if S.on("d15b") else F_PURP, 0.05))
            if S.on("d15b") and not S.on("d17"):
                out.append(lab("P8", P(p8c[0], st[1] + cy + 1.78), GOLD, 0.055))
            if S.on("d16") and not S.on("d17"):
                cards = VGroup(*[qcard("red", .48, .64).move_to(P(p8c[0] - .9 + .6 * j, st[1] + cy - 1.95)) for j in range(4)])
                out += [cards, lab("4 題", R(st, 2.05, cy - 1.95), TXT, 0.045), lab("35", R(st, 2.15, cy + 1.75), TXT, 0.06)]
            if S.on("d17"):
                mail = MAIL("green" if S.on("d18") else "red").scale(1.35).move_to(R(st, 3.15, cy - .15))
                hook_w = 1.0 if S.on("d18") else .42
                hook = VGroup(RoundedRectangle(corner_radius=.08, width=hook_w, height=.24).set_fill(H_BLUE, 1).set_stroke(width=0))
                hook.move_to(mail.get_top() + UP * .28)
                out.append(VGroup(mail, hook))
                out.append(Arrow(mail.get_left(), p3c + RIGHT * .3, buff=.12, stroke_width=4, color=GOLD, max_tip_length_to_length_ratio=.25))
                out.append(lab("Hook", mail.get_center() + DOWN * 1.0, H_BLUE, 0.045))
        if S.on("d15b") and not S.on("d19"):
            cam = (R(st, 0, cy + .05), 11.5)
        if S.on("d17") and not S.on("d19"):
            cam = (R(st, .8, cy + .05), 11.5)
    if meas:
        cam = (st, W0)
        base_y = st[1] - 2.15
        hs = [2.6 - 16.5 * .055 + .9, 2.6 + .9, 2.6 - 35.3 * .055 + .9]   # 只表達差距（中間最高、差 16.5／35.3 個百分點）
        xs = [lx, 0, rx]
        cols = [MUTED, GOLD, MUTED]
        for x, h_, c_ in zip(xs, hs, cols):
            out.append(Rectangle(width=.9, height=h_ - .9).set_fill(c_, .9).set_stroke(width=0).move_to(P(st[0] + x, base_y + (h_ - .9) / 2)))
        for x, nm in zip(xs, ("類別", "症狀", "單題")):
            out.append(lab(nm, P(st[0] + x, base_y - .4), GOLD if nm == "症狀" else MUTED, 0.042))
        if S.on("d20"):
            out += [lab("+16.5", P(st[0] + lx + 1.35, base_y + hs[0] - .9 + .1), GOLD, 0.05),
                    lab("+35.3", P(st[0] + rx - 1.35, base_y + hs[2] - .9 + .1), GOLD, 0.05)]
    if pin_on:
        out.append(pinned(cam, VGroup(MAIL("red"), Dot(radius=.07, color=RED).shift(UP * .42))))
    return cam, out


def sc05_blind(S, st):
    out = []
    sheet = VGroup(Rectangle(width=2.2, height=1.7).set_fill("#EADBC0", 1).set_stroke(width=0),
                   *[Line(LEFT * .9, RIGHT * .9).set_stroke("#6B5A44", 2).shift(UP * (.5 - .33 * j)) for j in range(4)],
                   Line(UP * .75, DOWN * .75).set_stroke("#6B5A44", 2)).move_to(R(st, -3.8, .3))
    out.append(sheet)
    if not S.on("d22"):
        cloth = Polygon(R(st, -5.1, 1.0), R(st, -2.5, 1.0), R(st, -2.3, -.75), R(st, -5.3, -.75)).set_fill(STEEL, 1).set_stroke(width=0)
        out.append(cloth)
        out.append(lab("先盲抽", R(st, -3.8, -1.35), P_AQUA, 0.05))
    out.append(dispatcher(R(st, -.6, -.8), 1.0, "none"))
    notes = VGroup()
    if S.on("d21b"):
        for j in range(6):
            col = F_PURP if j % 2 == 0 else C_ORNG
            notes.add(RoundedRectangle(corner_radius=.04, width=.62, height=.46).set_fill(col, .9).set_stroke(width=0)
                      .move_to(R(st, 1.1 + .78 * (j % 3), .7 - .62 * (j // 3))))
        out.append(notes)
    if S.on("d22"):
        out.append(lab("再對照", R(st, -3.8, -1.35), P_AQUA, 0.05))
        cab = drawer_cab(R(st, 4.4, .1), 3, 2, 2.0, 2.2, col=F_PURP, fill=.12)
        new = RoundedRectangle(corner_radius=.06, width=.85, height=.62).set_fill(GOLD, .25).set_stroke(GOLD, 3).move_to(R(st, 4.4, -1.6))
        out += [cab, new]
        out.append(Arrow(R(st, 3.2, .45), R(st, 3.75, .7), buff=.05, stroke_width=4, color=TXT, max_tip_length_to_length_ratio=.3))
    return out


def sc06(k):
    S = _Seq("sc06", k)
    st = S4
    cam = (st, W0)
    out = []
    early = not S.on("e7")
    if early:
        lit = {}
        if S.on("e2"):
            lit = {(0, j): (GREEN if j % 3 else RED) for j in range(8)}
        row = drawer_cab(R(st, 0, 2.1), 1, 8, 9.0, .85, col=F_PURP, fill=.14, lit=lit)
        out.append(row)
        if S.only("e2", "e4"):
            out.append(lab("過了沒", R(st, 0, 1.05), TXT, 0.05))
        out.append(dispatcher(R(st, -.3, -1.2), 1.0, "glass" if S.on("e6") else "none", "puzzled" if not S.on("e6") else "ok"))
        if S.only("e3", "e4"):
            exam = VGroup(Rectangle(width=1.5, height=1.9).set_fill("#EADBC0", 1).set_stroke(width=0),
                          *[Line(LEFT * .5, RIGHT * .5).set_stroke("#6B5A44", 2).shift(UP * (.6 - .25 * j)) for j in range(4)],
                          check2(s=.6).shift(DOWN * .35)).move_to(R(st, 3.3, -.6))
            out += [exam, dice(R(st, 4.9, -1.4), .5, 3).rotate(.3)]
        if S.on("e4") and not S.on("e6"):
            card = qcard("green", 1.1, 1.45).move_to(R(st, -3.9 if S.at("e4") else -2.0, -.45))
            out.append(card)
            if S.at("e4"):
                out.append(magnifier(R(st, -3.45, -.2), .95, P_AQUA))
            if S.at("e4"):
                out.append(lab("沒補丁", R(st, -3.9, -1.75), RED, 0.05))
                cam = (R(st, -2.6, -.2), 10.0)
        if S.on("e5"):
            spot = R(st, 3.4, -.4) + P(-.82, .55)
            bot = agent_bot(R(st, 3.4, -.4), 1.25, patches=0)
            out.append(bot)
            if S.at("e5"):
                out.append(VGroup(patch(.4).move_to(spot + P(-.75, .75)).rotate(.5),
                                  Arrow(spot, spot + P(-.6, .6), buff=0, stroke_width=5, color=RED, max_tip_length_to_length_ratio=.35)))
                out.append(lab("被撤回", R(st, 3.4, -2.05), RED, 0.05))
            else:
                out.append(DashedVMobject(RoundedRectangle(corner_radius=.05, width=.4, height=.4).move_to(spot + P(-.2, .14)), num_dashes=8).set_stroke(RED, 3))
            if S.at("e5", "e5b"):
                cam = (R(st, 1.6, -.2), 10.0)
        if S.on("e6b"):
            log = VGroup(Rectangle(width=.7, height=2.3).set_fill("#EADBC0", 1).set_stroke(width=0),
                         *[Line(LEFT * .24, RIGHT * .24).set_stroke("#6B5A44", 2).shift(UP * (.9 - .22 * j)) for j in range(9)]).move_to(R(st, 5.6, -.5))
            out.append(log)
        return cam, out
    late = S.on("e14")
    names = ["嚴重度", "可修", "廣度", "風險"]
    vals = [0, 0, 0, 0]
    if S.on("e8"):
        vals[:2] = [.8, .7]
    if S.on("e9"):
        vals[2:] = [.6, .3]
    if not late:
        gy = .65
        xs = [-4.5, -1.5, 1.5, 4.5]
        out.append(VGroup(*[gauge(R(st, x, gy), v, .62, red_zone=(i == 3)) for i, (x, v) in enumerate(zip(xs, vals))]))
        if S.on("e8"):
            n = 2 if not S.on("e9") else 4
            out += [lab(names[i], R(st, xs[i], gy - .45), [P_AQUA, P_AQUA, P_AQUA, RED][i], 0.042) for i in range(n)]
            if S.on("e9"):
                out.append(lab("−", R(st, xs[3] + .95, gy + .35), RED, 0.06))
        out.append(dispatcher(R(st, -5.4, -1.85), .8, "glass"))
        close = S.only("e10", "e13")          # P8 的故事：推近成抽屜特寫（儀表留在鏡頭上緣外）
        pc = R(st, -.2, -1.9)
        fx = 1.0 if close else 2.8 / 4.6
        p8 = drawer_cab(pc, 1, 1, 4.6 if close else 2.8, 1.5 if close else .9, col=F_PURP, fill=.16, gold=(0, 0))
        p8g = VGroup(p8)
        if S.on("e10"):
            for j in range(3):
                mk = check2(s=.36 * fx) if not S.on("e11b") else dice(R(st, 0, 0), .5 * fx, 2, op=.45)
                p8g.add(mk.move_to(pc + P((-1.55 + .78 * j) * fx, 0)))
            if S.on("e12"):
                for j in range(2):
                    p8g.add(cross2(s=.2 * fx).move_to(pc + P((.95 + .7 * j) * fx, 0)))
        out.append(p8g)
        if close:
            out.append(lab("P8", pc + P(-3.0, 0), GOLD, 0.06))
            cam = (R(st, -.4, -1.5), 8.0)
            out = [m for m in out if m.get_center()[1] < st[1] - .3]          # 儀表與名牌退到鏡頭外
        if S.on("e10"):
            out.append(agent_bot(R(st, 4.6, -1.7), .75, patches=1 if S.on("e13") else 0))
        if S.on("e11") and close:
            out.append(magnifier(pc + P(-.8, 1.05), .6, P_AQUA))
        if S.on("e13"):
            # 補丁從 P8 抽屜飛上殼；殼旁一根直立量尺，水位 61.5 → 63.1
            bx0 = R(st, 6.15, -2.55)
            frame_ = Rectangle(width=.38, height=1.7).set_fill(opacity=0).set_stroke(MUTED, 2).move_to(bx0 + UP * .85)
            lvl = lambda v: (v - 60) / 4 * 1.7
            fill_ = Rectangle(width=.3, height=lvl(63.1)).set_fill(GREEN, .9).set_stroke(width=0).move_to(bx0 + UP * lvl(63.1) / 2)
            old = DashedLine(bx0 + P(-.32, lvl(61.5)), bx0 + P(.32, lvl(61.5)), dash_length=.06).set_stroke(TXT, 2)
            old.cross_ok = True
            out += [VGroup(frame_, fill_, old), lab("61.5% → 63.1%", R(st, 4.3, -.35), GREEN, 0.05),
                    Arrow(pc + P(1.5, .3), R(st, 3.9, -1.55), buff=.1, stroke_width=4, color=H_BLUE, max_tip_length_to_length_ratio=.15)]
        return cam, out
    # e14 之後：一條由左往右的流水線——四個儀表 → 平均杯 → 溫度計 → 輪盤
    gx = [-5.3, -4.15]
    gys = [1.15, -.55]
    gl = VGroup()
    for i in range(4):
        gl.add(gauge(R(st, gx[i % 2], gys[i // 2]), [.8, .7, .6, .3][i], .42, red_zone=(i == 3)))
    out.append(gl)
    wheel_c = R(st, 3.3, .3)
    if S.at("e14"):
        out.append(DashedVMobject(Circle(1.5).move_to(wheel_c), num_dashes=34).set_stroke(P_AQUA, 3, .8))
        out.append(plumb_at(R(st, .3, 1.4), .28, curled=True))
    if S.on("s1"):
        cup = VGroup(Polygon(R(st, -2.95, .55), R(st, -1.95, .55), R(st, -2.12, -.05), R(st, -2.78, -.05)).set_fill(P_AQUA, .3).set_stroke(P_AQUA, 3))
        a1 = Arrow(R(st, -3.6, .3), R(st, -3.0, .3), buff=0, stroke_width=4, color=MUTED, max_tip_length_to_length_ratio=.35)
        hot = .45 if not S.on("s1y") else .2
        therm = VGroup(RoundedRectangle(corner_radius=.1, width=.24, height=1.4).set_fill(WHITE, .05).set_stroke(TXT, 3),
                       Circle(.2).set_fill(RED, 1).set_stroke(width=0).shift(DOWN * .75),
                       Rectangle(width=.1, height=hot).set_fill(RED, 1).set_stroke(width=0).shift(DOWN * (.55 - hot / 2))).move_to(R(st, -.6, .45))
        a2 = Arrow(R(st, -1.8, .3), R(st, -1.0, .3), buff=0, stroke_width=4, color=MUTED, max_tip_length_to_length_ratio=.35)
        a3 = Arrow(R(st, -.2, .3), R(st, 1.5, .3), buff=0, stroke_width=4, color=MUTED, max_tip_length_to_length_ratio=.2)
        out += [VGroup(cup, a1), VGroup(therm, a2), a3, lab("溫度 0.15", R(st, -.6, -.75), TXT, 0.045)]
        if not S.on("s1x"):
            out.append(DashedVMobject(Circle(1.5).move_to(wheel_c), num_dashes=34).set_stroke(P_AQUA, 3, .8))
    if S.on("s1x"):
        py = .3 if not S.on("s1y") else .047
        out.append(roulette2d(wheel_c, 1.5, py))
    if S.on("s1b"):
        out += [lab("X 0.80", wheel_c + P(0, -2.05), P_AQUA, 0.055), lab("Y 0.35", wheel_c + P(0, 2.15), F_PURP, 0.055)]
    return cam, out


def sc08(k):
    S = _Seq("sc08", k)
    st = S5
    cam = (st, W0)
    out = []
    uni = S.on("e18")
    rc = R(st, -3.4, .15)
    out.append(roulette2d(rc, 1.9, None if uni else .047, highlight=None if uni else "y"))
    if S.at("e15"):
        out += [lab("5%", rc + P(0, 2.5), F_PURP, 0.055), lab("95%", rc + P(0, -.95), SCREEN, 0.06)]
        out.append(plumb_at(R(st, 2.6, 1.0), .3, lit=True, mood="happy"))
    if S.only("e16", "e17"):
        out.append(Dot(rc + P(0, 1.55), radius=.13, color="#FFF6E6"))
        dr = VGroup(drawer_cab(R(st, 2.6, -.3), 1, 1, 2.4, 1.2, col=GREEN, fill=.12), qcard("green", .5, .66).move_to(R(st, 2.6, -.3)))
        out.append(dr)
    if S.on("e17"):
        base = st[1] - 2.0
        vals = [("完整", 59.8, P_AQUA), ("EMA", 56.7 if S.on("e17b") else 59.8, GRAY)]
        if S.on("e18"):
            vals.append(("同分", 59.8 - 4.5 if S.on("e18b") else 59.8, "#9C8FB8"))
        for i, (nm, v, c_) in enumerate(vals):
            x = st[0] + .2 + 1.45 * i
            out.append(bar(P(x, base), v, 60, c_, w=.95, hmax=3.4))
            out.append(lab(nm, P(x, base - .42), c_ if nm != "完整" else P_AQUA, 0.042))
        top_y = lambda v: base + v / 60 * 3.4
        if S.only("e17b", "e18"):
            out.append(lab("−3.1", P(st[0] + 1.65, top_y(56.7) + .35), RED, 0.05))
        if S.on("e18"):
            bl = DashedLine(P(st[0] - .45, top_y(55.4)), P(st[0] + 3.75, top_y(55.4)), dash_length=.12).set_stroke(MUTED, 3)
            bl.cross_ok = True
            out += [bl, lab("隨機", P(st[0] + 4.45, top_y(55.4)), MUTED, 0.04)]
        if S.on("e18b"):
            out.append(lab("−4.5", P(st[0] + 3.1, top_y(59.8) + .35), RED, 0.05))
            out.append(lab("TB2 −7.5", R(st, 5.2, -2.1), MUTED, 0.038, False))
    return cam, out


def big_scale(c, tilt, lamps_l, lamps_r, s=1.3, col_l=RED, col_r=RED, labels=True):
    bs = balance_scale(c, tilt, s)
    g = VGroup(bs)
    for pan, n, cl in ((bs.lpan, lamps_l, col_l), (bs.rpan, lamps_r, col_r)):
        for j in range(n):
            g.add(Circle(.1).set_fill(cl, 1).set_stroke(width=0).move_to(pan + P(-.32 + .21 * (j % 4), .1 + .2 * (j // 4))))
    if labels:
        g.add(B("修", 0.045, F_PURP).move_to(bs.lpan + DOWN * .55), B("探", 0.045, MUTED).move_to(bs.rpan + DOWN * .55))
    return g


def sc09(k):
    S = _Seq("sc09", k)
    st = S6
    cam = (st, W0)
    out = []
    j = R(st, -1.0, -.1)
    scales_stage = S.only("f10", "f13")
    if not scales_stage:
        rl = rails(j, 1.0)
        if not S.on("f1b"):
            rl = VGroup(rl[0], rl[1])
        out.append(rl)
        cab = drawer_cab(rl[1][1].get_end() + P(1.25, .25), 2, 2, 1.6, 1.3, col=F_PURP, fill=.14)
        out.append(cab)
        if S.only("f1", "f7"):
            out.append(lab("修舊傷", R(st, -.6, 1.15), F_PURP, 0.05))
        if S.on("f1b"):
            fg = fog(j + P(4.6, -1.6), 2.6, 1.4, .3 if not S.on("f6") else .18)
            envs = VGroup(*[envelope(j + P(4.2 + .45 * i, -1.55 + .12 * (i % 2)), .45, GRAY) for i in range(3)])
            if S.at("f13c"):
                envs = VGroup(*[envelope(j + P(4.0 + .28 * i, -1.85 + .1 * i), .45, GREEN) for i in range(4)])
            if S.on("f14b"):
                envs = VGroup(*[envelope(j + P(4.0 + .28 * i, -1.85 + .1 * i), .45, GREEN) for i in range(3)])
            out += [fg, envs]
            if S.only("f1b", "f7"):
                out.append(lab("探新雷", R(st, -.6, -1.4), MUTED, 0.05))
        side = "dn" if (S.on("f2") and not S.on("f3")) or S.at("f4", "f6", "f7", "f8", "f6b") else "up"
        if S.on("f9"):
            side = "up"
        if S.on("f2") and not S.on("f13"):
            out.append(lever(j + P(-.9, -1.0), side))
        if S.only("f2", "f5"):
            dots = VGroup(*[Circle(.13).set_fill(TXT, 1).set_stroke(width=0).move_to(R(st, -5.4 + .4 * i, 1.9)) for i in range(5)])
            out += [dots, lab("每 5 輪", R(st, -4.6, 1.35), TXT, 0.045)]
        if S.on("f3") and not S.on("f10"):
            if S.at("f3"):
                out.append(train(j + P(-2.2, 0)))
            elif S.at("f4", "f6", "f7", "f8", "f6b", "f5"):
                out.append(train(j + P(2.0, -.8), angle=-.38))
            elif S.at("f9", "f9b"):
                out.append(train(j + P(2.0, .8), angle=.38))
        if S.on("f4") and not S.on("f10"):
            cols = [RED] * 3
            if S.on("f6"):
                cols = [GREEN] * 3
            if S.at("f9", "f9b"):
                cols = [GREEN, GREEN, RED]
            out.append(VGroup(*[lamp(j + P(.9 + .75 * i, .35 + .3 * i + .38), c_) for i, c_ in enumerate(cols)]))
        if S.on("f5") and not S.on("f10"):
            out.append(dispatcher(j + P(-2.2, -1.5), .8, "none"))
        if S.on("f6b") and not S.on("f7"):
            sg = VGroup(RoundedRectangle(corner_radius=.06, width=1.5, height=.8).set_fill("#EADBC0", 1).set_stroke(width=0),
                        M("f(x)", 0.05, SCREEN).shift(LEFT * .2), cross2(s=.16).shift(RIGHT * .5)).move_to(R(st, -4.5, 1.6))
            out += [sg, lab("?", R(st, -3.3, 1.6), GOLD, 0.07)]
        if S.on("f7") and not S.on("f10"):
            tl = Line(R(st, -5.6, 2.2), R(st, 2.4, 2.2)).set_stroke(LINE, 3)
            tl.dots_ok = True
            marks = [("f7", "第 2 輪", 2), ("f8", "第 7 輪", 7), ("f8", "第 24 輪", 24), ("f9", "第 30 輪", 30)]
            dirs = {2: "dn", 7: "up", 24: "dn", 30: "up"}
            out.append(tl)
            for sid_, t_, r_ in marks:
                if S.on(sid_):
                    x_ = -5.6 + 8.0 * r_ / 30
                    c_ = F_PURP if dirs[r_] == "up" else MUTED
                    out.append(Dot(R(st, x_, 2.2), radius=.1, color=c_))
                    out.append(lab(t_, R(st, x_ + (.35 if r_ == 30 else (-.2 if r_ == 24 else 0)), 2.66), c_, 0.04))
        if S.at("f13"):
            for row in cab.cells:
                for c_ in row:
                    out.append(Dot(c_.get_center() + UP * .12 + RIGHT * .25, radius=.06, color=GOLD))
        if S.at("f13c", "f14b"):
            out.append(lab("再跑一輪", j + P(4.6, -.35), GREEN, 0.045))
        if S.on("f14b"):
            out.append(VGroup(qcard("red", .45, .6).move_to(cab.get_center() + DOWN * 1.15)))
        if S.on("f13"):
            cam = (R(st, .6, 0), W0)
        return cam, out
    # 秤（S6 左邊 10 單位的空地）：一座大秤特寫＋固定排程那座
    sc = R(st, -10, 0)
    cam = (sc, W0)
    counter = lambda p: VGroup(RoundedRectangle(corner_radius=.08, width=.9, height=.6).set_fill(SCREEN, 1).set_stroke(MUTED, 2), M("5", 0.045, TXT)).move_to(p)
    swapped = S.on("f12")
    lt = 0.0 if swapped else (1.0 if S.on("f10b") else 0.0)
    out.append(big_scale(R(sc, -2.4, .3), lt, 6 if S.on("f10b") else 3, 3, 1.5))
    out.append(counter(R(sc, -5.3, 1.3)) if swapped else dispatcher(R(sc, -5.3, 1.3), .7, "none"))
    if S.on("f10b") and not swapped:
        out += [lab("2.0×", R(sc, -2.4, 2.4), P_AQUA, 0.06), lab("TB2 6.9×", R(sc, -2.4, -1.95), MUTED, 0.038, False)]
    if S.on("f11") and not swapped:
        n_r = 5 if S.on("f11b") else 3
        out.append(big_scale(R(sc, 3.4, .3), .06, n_r, n_r - 1 if S.on("f11b") else 3, 1.1))
        out.append(counter(R(sc, 3.4, 2.1)))
        out += [lab("0.8×", R(sc, 5.1, 1.5), MUTED, 0.055), lab("TB2 1.3×", R(sc, 3.4, -1.3), MUTED, 0.038, False)]
    if S.on("f12b"):
        out += [Arrow(R(sc, 3.0, 1.6), R(sc, 3.0, -.4), buff=0, stroke_width=8, color=RED, max_tip_length_to_length_ratio=.18),
                lab("−4.5", R(sc, 4.2, .4), RED, 0.07), lab("準確率", R(sc, 3.0, 2.0), TXT, 0.045), lab("TB2 −8.3", R(sc, 3.4, -1.3), MUTED, 0.038, False)]
    return cam, out


MAP_K = 1.4                     # 全景時每站放大 1.4 倍（地圖視角），站與站之間仍留空隙
TILE_W, TILE_H = 17.0, 9.0


def _mapped(m, st):
    return m.scale(MAP_K, about_point=st)


def world_icons(hl=(), balance=True):
    """全景：七站的無字版本，用同一條輸送帶（蛇形動線）串成一座連續的修理廠（鏡頭寬 ~90，字一律另外放大）。"""
    out = []
    route = [P(-7, 0), P(67, 0), P(67, -14), P(-7, -14)]
    belt = VGroup(VMobject().set_points_as_corners(route).set_stroke(STEEL_D, 34),
                  DashedVMobject(VMobject().set_points_as_corners(route), num_dashes=120).set_stroke(STEEL, 4, .7))
    for m in belt.family_members_with_points():
        m.cross_ok = True
    belt.nocheck = True
    out.append(belt)
    s0 = towers(S0, flags=True, prices=False)
    s0[2], s0[3] = VGroup(*s0[2][:2]), VGroup(*s0[3][:2])
    out.append(_mapped(VGroup(*s0), S0))
    out.append(_mapped(VGroup(*line_base(S1, disp=True, jar_level=.6, pile=False)), S1))
    out.append(_mapped(VGroup(paper_roll(R(S2, -2.8, 1.15), fade=1.0), agent_bot(R(S2, 3.3, .2), 1.0, patches=1, warp=.7)), S2))
    out.append(_mapped(VGroup(drawer_cab(R(S3, -4.3, 0), 1, 1, 2.6, 2.7), drawer_cab(R(S3, 0, 0), 5, 7, 3.0, 2.8, fill=.16, gold=(0, 2)),
                              drawer_cab(R(S3, 4.3, 0), 5, 15, 2.6, 2.8, fill=.08)), S3))
    out.append(_mapped(VGroup(*[gauge(R(S4, x, .3), v) for x, v in zip([-4.5, -1.5, 1.5, 4.5], [.8, .7, .6, .3])]), S4))
    out.append(_mapped(roulette2d(S5, 2.2, .047), S5))
    jn = R(S6, -1.0, .2)
    rl = rails(jn)
    out.append(_mapped(VGroup(rl, drawer_cab(rl[1][1].get_end() + P(1.25, .25), 2, 2, 1.6, 1.3, fill=.14), fog(jn + P(4.6, -1.6), 2.6, 1.4, .25),
                              lever(jn + P(-.9, -1.0), "up")), S6))
    if balance:
        out.append(_mapped(VGroup(balance_scale(P(0, -13.6), 0, 1.6), coin2d(.45).move_to(P(-1.76, -14.6)), coin2d(.45).move_to(P(1.76, -14.6))), P(0, -14)))
    centers = {"S1": (S1, 1), "S3S4": ((S3 + S4) / 2, 2), "S6": (S6, 1), "S3": (S3, 1), "S4": (S4, 1), "S0": (S0, 1)}
    for h in hl:
        c, n = centers[h]
        glow = Ellipse(width=19, height=9.5 if n == 1 else 25).set_fill(GOLD, .13).set_stroke(GOLD, 6, .8).move_to(c)
        glow.nocheck = True
        out.insert(1, glow)
    return out


WIDE = (WORLD_C, WORLD_W)
FW_ = frac_for(WORLD_W, 0.05)


def sc10(k):
    S = _Seq("sc10", k)
    out = []
    if not S.on("g3"):
        cam = WIDE
        hl = ("S3", "S4", "S6") if S.on("g2") else ()
        out += world_icons(hl=hl, balance=False)
        out.append(lab("+45%", P(0, 7.4), C_ORNG, FW_))
        if S.on("g2b"):
            out.append(VGroup(*[coin2d(1.1).move_to(P(x, -7.0)) for x in (12, 30, 48)]))
        return cam, out
    if not S.on("g5"):
        st = P(0, -14)
        cam = (st, W0)
        if S.only("g3", "g4"):
            if not S.on("g3b"):
                out += [coin2d(.55).move_to(R(st, -1.0, .3)), coin2d(.55).move_to(R(st, 1.0, .3))]
            else:
                bs = balance_scale(R(st, 0, .2), 0, 1.6)
                out += [bs, coin2d(.45).move_to(bs.lpan + UP * .1), coin2d(.45).move_to(bs.rpan + UP * .1)]
            return cam, out
        out.append(dispatcher(R(st, -5.0, -.6), 1.0, "clip"))
        cab = drawer_cab(R(st, 3.5, .1), 2, 2, 3.0, 2.4, col=F_PURP, fill=.14,
                         lit={(0, 0): RED, (1, 1): RED, (0, 1): GREEN, (1, 0): GREEN})
        cabg = VGroup(cab)
        out.append(cabg)
        path = [R(st, -3.9 + .75 * i, -.3 + .12 * i) for i in range(5)]
        out.append(VGroup(*[coin2d(.22).move_to(p) for p in path]))
        if S.on("g4b"):
            cabg.add(*[coin2d(.18).move_to(cab.cells[r][c].get_center() + LEFT * .2) for r, c in ((0, 0), (1, 1))])
        return cam, out
    st = S0
    cam = (st, W0)
    big = S.on("g5b") and not S.on("g7")
    if not S.on("g7"):
        rn = 41 if S.on("g5b") else 30
        out += towers(st, right_n=rn, flag_at=30 if not S.on("g5b") else None, right_price="$1,838" if S.on("g5b") else "$1,360", names=True,
                      prices=not S.on("g6"))
        if S.at("g5b"):
            out.append(lab("$1,360", P(st[0] + 4.1, st[1] + T_BASE_Y + COIN_T * 30), MUTED, 0.055))
            out.append(lab("仍", P(st[0] + 2.0, st[1] + T_BASE_Y + COIN_T * rn + .62), MUTED, 0.045))
        if big:
            cam = (R(st, .3, .7), 15.5)
        if S.on("g6"):
            for fm in (out[2], out[3]):
                out.append(SurroundingRectangle(fm, buff=.2, corner_radius=.08).set_stroke(GOLD, 4).shift(UP * .1))
            out.append(lab("＝", P(st[0] + .1, st[1] + .4), GOLD, 0.09))
            out.append(lab("同樣準確率", P(st[0] + .1, st[1] + 1.35), GOLD, 0.05))
        if S.on("g6b"):
            out.append(lab("?", P(st[0] + 5.3, st[1] + 1.2), MUTED, 0.1))
        return cam, out
    if not S.on("g10"):
        base = st[1] - 1.3
        hG = 2.2 + (.55 if S.on("g7b") else 0)
        hT = 2.2 + (.95 if S.on("g7b") else 0)
        for x, h_, kind in ((-2.6, hG, "phone"), (1.8, hT, "term")):
            pole = Line(P(st[0] + x, base), P(st[0] + x, base + h_)).set_stroke("#D9C7A0", 5)
            ic = sign(P(0, 0), kind, "", w=.9, h=.9)[1].copy()
            cloth = RoundedRectangle(corner_radius=.06, width=1.2, height=.8).set_fill(P_AQUA, 1).set_stroke(width=0).move_to(P(st[0] + x + .62, base + h_ - .4))
            ic.set_stroke(SCREEN).move_to(cloth)
            out.append(VGroup(pole, cloth, ic))
        if S.only("g7b", "g8"):
            out += [lab("+4.4", P(st[0] - 2.0, base + hG + .4), GOLD, 0.055), lab("+7.5", P(st[0] + 2.4, base + hT + .4), GOLD, 0.055)]
        if S.only("g8", "g9"):
            hk = hT * 69.2 / 80.0
            pole = Line(P(st[0] + 4.6, base), P(st[0] + 4.6, base + hk)).set_stroke("#D9C7A0", 5)
            cloth = RoundedRectangle(corner_radius=.06, width=1.0, height=.6).set_fill(GRAY, 1).set_stroke(width=0).move_to(P(st[0] + 5.12, base + hk - .3))
            out += [VGroup(pole, cloth), lab("80.0", P(st[0] + 2.4, base + hT + .4), GOLD, 0.055), lab("69.2", P(st[0] + 5.1, base + hk + .35), MUTED, 0.05),
                    lab("人工打造", P(st[0] + 4.6, base - .45), MUTED, 0.042)]
        if S.on("g9"):
            out += [grid_squares(P(st[0] + 2.4, base - .9), 40, 20, .16, .04, lit=1), lab("40 題", P(st[0] + 5.25, base - .9), TXT, 0.045)]
        if S.on("g9b"):
            out += [grid_squares(P(st[0] - 2.0, base - 1.0), 300, 50, .055, .02, lit=0, col=P_AQUA), lab("300 題", P(st[0] - 5.3, base - 1.0), TXT, 0.045)]
        return cam, out
    out.append(ticket(R(st, -2.6, .4)))
    if S.on("g10b"):
        out += [door(R(st, 2.8, .3)), lab("≠", R(st, .2, .4), RED, 0.09)]
    return cam, out


def sc11(k):
    S = _Seq("sc11", k)
    cam = WIDE
    hl = []
    if S.on("r2"):
        hl.append("S1")
    if S.on("r3"):
        hl.append("S3S4")
    if S.on("r4"):
        hl.append("S6")
    out = world_icons(hl=hl)
    # 收尾三點：鏡頭不動（不推近，避免伸進字幕區）；編號標籤放在各站外側空地，細引線連到那一站
    f = FW_
    def tag(s, p, tip, ff=1.0):
        t = lab(s, p, GOLD, f * ff)
        ln = Line(t.get_bottom() + DOWN * .3 if tip[1] < p[1] else t.get_top() + UP * .3, tip).set_stroke(GOLD, 4)
        ln.cross_ok = True
        return VGroup(t, ln)
    if S.on("r2"):
        out.append(tag("01 選題", P(20, 9.6), P(20, 5.0)))
    if S.on("r3"):
        out.append(tag("02 症狀＋評分", P(45, 9.6), P(53, 4.8), .85))
    if S.on("r4"):
        out.append(tag("03 看狀態", P(4.0, -7.0), P(13.0, -10.3), .85))
    if S.on("r5"):
        out.append(plumb_at(P(68.5, 6.5), .3 * WORLD_W / W0 * .8, mood="happy", top=40))
    return cam, out


BUILDERS = {"sc02": sc02, "sc03": sc03, "sc04": sc04, "sc05": sc05, "sc06": sc06, "sc08": sc08, "sc09": sc09, "sc10": sc10, "sc11": sc11}


def safe_box(cam):
    """(x0, x1, y0, y1)：鏡頭 cam 下的安全區（世界座標；含字幕區上緣）。"""
    p, w = cam
    h = w * 9 / 16
    fc = np.array(p, dtype=float) - UP * (.5 - .42) * h   # 鏡頭中心（主畫面中心比畫面中心高）
    x0, x1 = fc[0] - w / 2 + .05 * w, fc[0] + w / 2 - .05 * w
    y1 = fc[1] + h / 2 - .05 * h
    y0 = fc[1] + h / 2 - .82 * h
    return x0, x1, y0, y1


def crop(objs, cam):
    """鏡頭裁切：沒有字的背景道具被畫面邊緣切到不算越界（連續空間的鄰站、推近時的輸送帶）；有字的照樣檢查。"""
    x0, x1, y0, y1 = safe_box(cam)
    for m in objs:
        if isinstance(m, Plumb):
            continue
        has_t = any(isinstance(x, Text) for x in m.get_family())
        l, r, b, t = m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]
        out_ = l < x0 or r > x1 or b < y0 or t > y1
        m.nocheck = bool(out_ and not has_t)
    return objs


def beat_of(scid, k):
    cam, objs = BUILDERS[scid](k)
    return cam, crop(objs, cam)


class Storyboard(Board):
    ONLY = os.environ.get("BOARD_ONLY", "")

    def construct(self):
        for sc in _k._SCRIPT["scenes"]:
            if sc["id"] not in BUILDERS or (self.ONLY and sc["id"] not in self.ONLY.split(",")):
                continue
            for k, s in enumerate(sc["sentences"]):
                self.clear()
                cam, objs = beat_of(sc["id"], k)
                for m in objs:
                    self.add(m)
                self.beat(f"{s['id']}-{sc['id']}", s.get("visual", ""), cam=cam)
