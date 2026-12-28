"""v013 道具庫：Agent 修理廠裡的實體道具（全部程式建模；語意色照 design.md）。每個函式回傳 Prop，可動的零件掛成屬性。"""
import math

import bpy

from common import COST, GOLD, HARNESS, MUTED, PATTERN, PRIORITY, TXT, srgb
from rig import ONE, Z0, Prop, cached, empty, hidden, hide, key, label, put, rad, show
from studio import (ball, box, brushed, coin_mat, cyl, frosted_glass, glow, link, matte, metal, smooth, torus as _torus)

OK, BAD, INK = "#8BD17C", "#FF7A6B", "#06222A"
TH, R = 0.062, 0.48


def steel(c="#2B3F46"):
    return cached(brushed, c, 0.32)


def mt(c, r=0.28, e=0.0):
    return cached(metal, c, r, 0.0, e)


def gl(c, s=2.0):
    return cached(glow, c, s)


def ma(c, r=0.55):
    return cached(matte, c, r)


def torus(R_, r_, loc, m, rot=(0, 0, 0), seg=64):
    return _torus("Torus", R_, r_, loc, m, rot=rot, seg=seg)


def bar2(p, q, w, d, m, name="Bar"):
    """x–z 平面上從 p 到 q 的長條（勾、叉、指針、支架用）。"""
    (x0, y, z0), (x1, _, z1) = p, q
    o = box(name, (math.hypot(x1 - x0, z1 - z0) + w * 0.6, d, w), ((x0 + x1) / 2, y, (z0 + z1) / 2), m, bev=w * 0.2, segs=2)
    o.rotation_euler = (0, -math.atan2(z1 - z0, x1 - x0), 0)
    return o


# ---------------- 硬幣 ----------------
_coin = {}


def coin_mesh(r=R, th=TH):
    if (r, th) in _coin:
        return _coin[r, th]
    h = th * 0.46
    prof = [(0, h - .012), (r * .78, h - .012), (r * .82, h), (r * .96, h), (r, h - .012),
            (r, -h + .012), (r * .96, -h), (r * .82, -h), (r * .78, -h + .012), (0, -h + .012)]
    n, vs, fs = 96, [], []
    for i in range(n):
        a = math.tau * i / n
        vs += [(q * math.cos(a), q * math.sin(a), z) for q, z in prof]
    m = len(prof)
    for i in range(n):
        j = (i + 1) % n
        fs += [(i * m + k, i * m + k + 1, j * m + k + 1, j * m + k) for k in range(m - 1)]
    me = bpy.data.meshes.new("Coin")
    me.from_pydata(vs, [], fs)
    me.validate()
    me.materials.append(cached(coin_mat, COST))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=rad(50))
    _coin[r, th] = me
    return me


def coin(par, group, loc=(0, 0, 0), stand=False, r=R):
    c = link(bpy.data.objects.new("Coin", coin_mesh(r)))
    c.location = loc
    if stand:
        c.rotation_euler = (rad(90), 0, 0)
    return put(c, par, group)


def stack(p, n, loc=(0, 0, 0), par=None, r=R):
    out = []
    for i in range(n):
        c = coin(par or p.lift, p.name, (loc[0] + .012 * math.sin(i * 1.7), loc[1] + .01 * math.cos(i * 2.3), loc[2] + TH * (i + .5)), r=r)
        c.rotation_euler[2] = i * 0.61
        out.append(c)
    return out


# ---------------- 記號 ----------------
def tick(par, group, loc, s=0.3, m=None):
    m = m or gl(OK, 1.6)
    e = empty("Tick", loc, par)
    put(bar2((-.5 * s, 0, 0), (-.12 * s, 0, -.38 * s), .16 * s, .05, m), e, group)
    put(bar2((-.12 * s, 0, -.38 * s), (.55 * s, 0, .42 * s), .16 * s, .05, m), e, group)
    return e


def cross(par, group, loc, s=0.3, m=None):
    m = m or gl(BAD, 1.6)
    e = empty("Cross", loc, par)
    put(bar2((-.42 * s, 0, -.42 * s), (.42 * s, 0, .42 * s), .16 * s, .05, m), e, group)
    put(bar2((-.42 * s, 0, .42 * s), (.42 * s, 0, -.42 * s), .16 * s, .05, m), e, group)
    return e


def lamp(par, group, loc, r=0.09):
    """雙色燈：回傳 (紅, 綠) 兩顆同位置燈泡，用縮放切換；底下一圈金屬座。"""
    put(torus(r * 1.15, r * .22, loc, mt("#8FA3A8", .3), rot=(rad(90), 0, 0), seg=32), par, group)
    a = put(ball("LampR", r, loc, gl("#FF5240", 1.5)), par, group)
    b = put(ball("LampG", r, loc, gl("#6FD45E", 1.3)), par, group)
    return a, b


def envelope(par, group, loc, s=1.0, c="#E9DCC0"):
    e = empty("Env", loc, par)
    put(box("EnvB", (.62 * s, .05, .42 * s), (0, 0, 0), ma(c, .5), bev=.02), e, group)
    ln = ma("#6E5F45", .6)
    put(bar2((-.29 * s, -.035, .19 * s), (0, -.035, -.03 * s), .025 * s, .012, ln), e, group)
    put(bar2((.29 * s, -.035, .19 * s), (0, -.035, -.03 * s), .025 * s, .012, ln), e, group)
    return e


# ---------------- 題卡 ----------------
class Card:
    """題卡：root（位置）底下有卡體與 ？／✓／✗ 三種記號；face() 切換。"""

    def __init__(self, par, group, loc=(0, 0, 0), s=1.0, face="q", edge=PRIORITY, body="#1D4A54"):
        self.e = empty("Card", loc, par)
        self.e.scale = (s,) * 3
        self.g = group
        inner = self.inner = empty("CardI", (0, 0, 0), self.e)
        put(box("CardB", (.7, .06, .92), (0, 0, .46), cached(brushed, body, .42), bev=.04, segs=3), inner, group)
        for z in (.03, .89):
            put(box("CardL", (.6, .02, .018), (0, -.035, z), gl(edge, 1.3), bev=0), inner, group)
        self.m = {"ok": tick(inner, group, (0, -.05, .47), .5), "bad": cross(inner, group, (0, -.05, .47), .5),
                  "q": self._q(inner), "": None}
        self.now = face
        for k, o in self.m.items():
            if o:
                key(o, 1, scale=ONE if k == face else Z0)

    def _q(self, par):
        # 問號用幾何做（不是字，避免佔「畫面字詞」）
        e = empty("Q", (0, -.05, .5), par)
        m = gl(MUTED, 1.0)
        pts = [(.13 * math.cos(a), .1 + .13 * math.sin(a)) for a in [math.pi - i * math.pi * 1.35 / 8 for i in range(9)]] + [(0, -.03), (0, -.1)]
        cu = bpy.data.curves.new("Q", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth, cu.bevel_resolution = .028, 2
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p_, (x, z) in zip(sp.points, pts):
            p_.co = (x, 0, z, 1)
        o = link(bpy.data.objects.new("QC", cu))
        o.data.materials.append(m)
        o.parent = e                      # 不列入檢查（卡體已經涵蓋它的範圍）
        put(ball("QD", .035, (0, 0, -.2), m), e, self.g)
        return e

    def face(self, k, f, flip=True):
        a, b = self.m[self.now], self.m[k]
        if flip:
            key(self.inner, f - 5, rotation_euler=(0, 0, 0))
            key(self.inner, f, rotation_euler=(0, 0, rad(90)))
            key(self.inner, f + 1, rotation_euler=(0, 0, rad(-90)))
            key(self.inner, f + 8, rotation_euler=(0, 0, 0))
        if a:
            key(a, f, scale=ONE)
            key(a, f + 1, scale=Z0)
        if b:
            key(b, f, scale=Z0)
            key(b, f + 1, scale=ONE)
        self.now = k
        return self


def patch(par, group, loc, s=1.0):
    """藍色補丁：方片＋四邊縫線。"""
    e = empty("Patch", loc, par)
    e.scale = (s,) * 3
    i_ = empty("PatchI", (0, 0, 0), e)
    put(box("Tile", (.5, .07, .5), (0, 0, 0), mt("#4F9CCB", .4, .35), bev=.05, segs=3), i_, group)
    ed = gl("#CFEBFF", 1.4)
    for k in range(4):
        a = k * math.pi / 2
        for d in (-.12, .0, .12):
            x, z = d * math.cos(a) - .19 * math.sin(a), d * math.sin(a) + .19 * math.cos(a)
            put(box("St", (.07 if k % 2 == 0 else .018, .02, .018 if k % 2 == 0 else .07), (x, -.045, z), ed, bev=0), i_, group)
    return i_


# ---------------- 底座、招牌 ----------------
def plinth(p, w=1.9, d=1.6, h=0.52, c=PRIORITY, name=None, loc=(0, 0), size=0.98):
    x, y = loc
    p.add(box("Plinth", (w, d, h), (x, y, h / 2), steel(), bev=.05, segs=4))
    p.add(box("Strip", (w - .2, .02, .03), (x, y - d / 2 - .01, .035), gl(c, 2.5), bev=0))
    for dx in (-w / 2 + .1, w / 2 - .1):
        p.add(cyl("Bolt", .03, .02, (x + dx, y - d / 2 - .01, h - .08), mt("#8FA3A8", .3), rot=(rad(90), 0, 0), verts=16))
    if name:
        return label(name, size * .97, c, (x, y - d / 2 - .03, h * .6), p.lift, p.name)


def tower(name, x, color, g, n, side, cost, on=False, y=0.0, flag="58.5%"):
    """開場的硬幣塔（和 hook3d 同一款）：底座名牌＋n 枚硬幣＋旗。"""
    z = .52 + TH * n
    p = Prop(g, x, y, z + 1.6, on=on)
    p.nm = plinth(p, c=color, name=name, size=.96)
    p.col = empty("Col", (0, 0, .52), p.lift)
    p.coins = stack(p, n, par=p.col)
    p.top = empty("Top", (0, 0, TH * n), p.col)
    p.add(cyl("Pole", .026, 1.0, (0, 0, .5), mt("#E2D3B0", .22), verts=20), p.top)
    p.plate = p.add(box("FlagPlate", (1.8, .04, .62), (side * .93, 0, .7), mt(GOLD, .35, .55), bev=.015), p.top)
    p.ft = label(flag, 1.38, "#032027", (side * .93, -.03, .69), p.top, g)
    if cost:
        p.cost = label(cost, 1.6, GOLD if side < 0 else COST, (side * .93, 0, 1.52) if side < 0 else (1.55, 0, -.4), p.top, g + "c", plate=True)
    return p


# ---------------- 角色 ----------------
def bot(name="bot", x=0.0, y=0.0, on=False, tool="clamp", side=1):
    """調度員「小調」：青色圓身小機器人；arm 可轉、手上夾子或放大鏡。side=-1：用左手（朝左指時不會被頭擋住）；side=0：手在身體正前方。"""
    p = Prop(name, x, y, 2.3, on=on)
    body = mt(PRIORITY, .35, .12)
    dk = steel("#16343B")
    p.add(cyl("Foot", .42, .14, (0, 0, .07), dk, bev=.04))
    p.add(torus(.4, .025, (0, 0, .15), gl(PRIORITY, 3.0)))
    p.b = empty("Body", (0, 0, .82), p.lift)
    p.add(ball("Belly", .56, (0, 0, 0), body), p.b)
    p.add(torus(.565, .02, (0, 0, -.08), dk), p.b)
    p.head = empty("Head", (0, 0, .52), p.b)
    p.add(ball("HeadB", .36, (0, 0, .16), body), p.head)
    p.add(box("Visor", (.5, .16, .22), (0, -.27, .18), ma("#04161B", .15), bev=.08, segs=4), p.head)
    for dx in (-.11, .11):
        p.add(ball("Eye", .05, (dx, -.36, .19), gl("#EFFFFB", 3.0)), p.head)
    p.add(cyl("Ant", .015, .24, (0, 0, .6), mt("#C4D3D6", .2), verts=12), p.head)
    p.add(ball("AntB", .05, (0, 0, .74), gl(GOLD, 3.0)), p.head)
    p.arm = empty("BotArm", (.5 * side, -.05 if side else -.6, .08), p.b)
    arm_m = mt("#C4D3D6", .22)
    p.add(cyl("Up", .06, .62, (.0, 0, .31), arm_m, verts=20), p.arm)
    p.add(ball("Sh", .1, (0, 0, 0), dk), p.arm)
    p.hand = empty("Hand", (0, 0, .66), p.arm)
    if tool == "clamp":
        g_ = mt(GOLD, .2, .1)
        p.add(box("Br", (.34, .12, .08), (0, 0, 0), g_, bev=.02), p.hand)
        p.jaws = [p.add(box("Jaw", (.07, .12, .28), (sx, 0, .16), g_, bev=.02), p.hand) for sx in (-.13, .13)]
    else:
        p.add(torus(.3, .04, (0, 0, .36), mt(GOLD, .2, .1), rot=(rad(90), 0, 0)), p.hand)
        p.add(cyl("Glass", .28, .02, (0, 0, .36), cached(frosted_glass, "#CFF7F0", .08, .12), rot=(rad(90), 0, 0)), p.hand)
    p.add(cyl("Up2", .06, .5, (-.52 * (side or 1), 0, -.12), arm_m, rot=(0, rad(18 * (side or 1)), 0), verts=20), p.b)
    key(p.arm, 1, rotation_euler=(0, rad(35), 0))
    return p


def wave(p, pts):
    """小調的手臂：[(格, 角度)]，0＝舉直、90＝向右平伸、正值往右。"""
    for f, a in pts:
        key(p.arm, f, rotation_euler=(0, rad(a), 0))


def look(p, pts):
    for f, a in pts:
        key(p.head, f, rotation_euler=(0, 0, rad(a)))


def harness(name="har", x=0.0, y=0.0, on=False, tag=None):
    """Agent＋藍色 Harness 殼：玻璃座艙外面一圈藍框，補丁貼在框上；p.slots 是補丁位置（局部座標）。"""
    p = Prop(name, x, y, 3.4, on=on)
    blue, dk = mt(HARNESS, .3, .25), steel("#16343B")
    p.add(box("Base", (2.3, 1.3, .26), (0, 0, .13), dk, bev=.06, segs=4))
    p.add(box("BaseG", (2.1, .02, .03), (0, -.66, .06), gl(HARNESS, 2.5), bev=0))
    a = p.agent = empty("Agent", (0, 0, .3), p.lift)           # 裡面的 Agent：奶白色小機器人
    w = mt("#D9D2C2", .35, .08)
    p.add(box("ABody", (.72, .5, .74), (0, 0, .55), w, bev=.16, segs=5), a)
    p.add(box("AHead", (.62, .46, .46), (0, 0, 1.22), w, bev=.14, segs=5), a)
    p.add(box("AVis", (.46, .06, .2), (0, -.23, 1.24), ma("#04161B", .15), bev=.05), a)
    for dx in (-.11, .11):
        p.add(ball("AEye", .045, (dx, -.27, 1.24), gl(HARNESS, 3.0)), a)
    p.add(cyl("ANeck", .1, .3, (0, 0, .98), dk, verts=20), a)
    for dx in (-.19, .19):
        p.add(cyl("ALeg", .085, .3, (dx, 0, .1), dk, verts=20), a)
        p.add(box("AFoot", (.22, .34, .1), (dx, -.05, .0), w, bev=.03), a)
        p.add(cyl("AArm", .06, .5, (dx * 2.25, 0, .55), dk, verts=16), a)
    s = p.shell = empty("Shell", (0, 0, 0), p.lift)
    for sx in (-1.0, 1.0):
        for sy in (-.5, .5):
            p.add(box("Post", (.13, .13, 2.15), (sx, sy, 1.32), blue, bev=.04), s)
    for sz in (.32, 2.36):
        for sy in (-.5, .5):
            p.add(box("Beam", (2.13, .13, .13), (0, sy, sz), blue, bev=.04), s)
        for sx in (-1.0, 1.0):
            p.add(box("Side", (.13, 1.0, .13), (sx, 0, sz), blue, bev=.04), s)
    p.slots = [(-1.0, -.62, 1.75), (1.0, -.62, .95), (-1.0, -.62, .9), (1.0, -.62, 1.8), (0, -.62, 2.42)]
    p.ports = [p.add(cyl("Port", .11, .12, (x_, -.56, 2.36), mt("#C4D3D6", .2), rot=(rad(90), 0, 0), verts=24), s) for x_ in (-.5, 0, .5)]
    if tag:
        p.tag = label(tag, 1.15, HARNESS, (0, -.1, 2.82), p.lift, name, plate=True)
    return p


def arm(name="arm", x=0.0, y=0.0, on=False):
    """修理臂 AutoSaddler（和開場同一支）：tur 轉向、elb 彎肘。"""
    p = Prop(name, x, y, 3.6, on=on)
    dark, jm, ac = steel("#4A6670"), mt("#C4D3D6", .2), gl(HARNESS, 3.5)
    p.add(cyl("Base", .5, .3, (0, 0, .15), dark, bev=.04))
    p.add(torus(.45, .025, (0, 0, .31), ac, seg=96))
    t = p.tur = empty("Tur", (0, 0, .3), p.lift)
    p.add(box("Seg1", (.3, .34, 1.5), (0, 0, .75), dark, bev=.07, segs=4), t)
    for sx in (-.17, .17):
        p.add(cyl("Piston", .035, 1.1, (sx, -.2, .75), jm, verts=20), t)
    p.add(cyl("J1", .24, .42, (0, 0, 1.55), jm, rot=(0, rad(90), 0), bev=.03), t)
    e = p.elb = empty("Elb", (0, 0, 1.55), t)
    p.add(box("Seg2", (.24, .26, 1.0), (0, 0, .55), dark, bev=.06, segs=4), e)
    p.add(cyl("J2", .17, .34, (0, 0, 1.1), jm, rot=(0, rad(90), 0), bev=.02), e)
    p.add(cyl("Tool", .13, .3, (0, 0, 1.32), dark, bev=.02), e)
    p.add(cyl("Tip", .1, .06, (0, 0, 1.49), ac, bev=.01), e)
    return p


def reach(p, pts):
    """修理臂姿勢：[(格, 轉向, 彎肘)]；轉向 −90＝朝左、90＝朝右（0＝朝鏡頭）。"""
    for f, a, b in pts:
        key(p.tur, f, rotation_euler=(0, 0, rad(a)))
        key(p.elb, f, rotation_euler=(rad(b), 0, 0))


def plumb(f_in, f_out, x=0.0, y=-0.4, z=2.55, shape="q", name="plumb", nod=()):
    """錘錘：從上緣垂下，繩子捲成「？」或拉直。進退場約 1 秒是唯一的安全框例外。"""
    r = empty("Plumb", (x, y, 11))
    br = mt(GOLD, .2, .12)
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.34, radius2=.02, depth=.72, location=(0, 0, -.36), rotation=(rad(180), 0, 0))
    o = bpy.context.object
    o.data.materials.append(br)
    parts = [smooth(o), cyl("Collar", .36, .12, (0, 0, .05), br, bev=.03), cyl("Neck", .13, .2, (0, 0, .2), br, bev=.03)]
    for dx in (-.12, .12):
        parts += [ball("Eye", .075, (dx, -.24, -.17), gl("#FFF6E0", 1.0)), ball("Pupil", .036, (dx, -.31, -.17), ma("#08161A", .2))]
    for q in parts:
        put(q, r, name)
        q["safe_win"] = f"{f_in + 24}-{f_out}"
    cu = bpy.data.curves.new("Rope", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = .034, 4
    RQ, CZ = .36, 1.18
    if shape == "q":
        pts = [(-RQ, 9.0), (-RQ, CZ + .05)]
        pts += [(RQ * math.cos(a), CZ + RQ * math.sin(a)) for a in [math.pi - i * math.pi * 1.35 / 28 for i in range(29)]]
        pts += [(.05, .72), (0, .58), (0, .28)]
    else:
        pts = [(0, 9.0), (0, .28)]
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p_, (a, b) in zip(sp.points, pts):
        p_.co = (a, 0, b, 1)
    rope = link(bpy.data.objects.new("Rope", cu))
    rope.data.materials.append(mt("#F2DDAE", .4, .5))
    rope.parent = r
    for f, zz in ((1, 11), (f_in, 11), (f_in + 24, z - .12), (f_in + 32, z), (f_out, z), (f_out + 20, 11)):
        key(r, f, location=(x, y, zz))
    for f, a in nod:
        key(r, f, rotation_euler=(0, 0, rad(a)))
    return r


# ---------------- 生產線 ----------------
def conveyor(name="belt", x=0.0, y=0.0, w=6.0, h=0.62, on=False, n=None):
    """輸送帶：滾輪＋皮帶；p.top＝檯面高度。皮帶上的亮條由 run() 帶動。"""
    p = Prop(name, x, y, 2.0, on=on)
    dk = steel("#2B3F46")
    p.top, p.w = h + .06, w
    p.add(box("Belt", (w, .95, .1), (0, 0, h), ma("#0E2A31", .6), bev=.04))
    for sy in (-.52, .52):
        p.add(box("Rail", (w + .1, .07, .2), (0, sy, h - .02), dk, bev=.03))
    p.add(box("RailG", (w - .1, .02, .025), (0, -.565, h - .02), gl(PRIORITY, 1.8), bev=0))
    k = max(2, int(w / 1.6))
    for i in range(k + 1):
        xx = -w / 2 + .25 + i * (w - .5) / k
        for sy in (-.4, .4):
            p.add(box("Leg", (.09, .09, h), (xx, sy, h / 2), dk, bev=.02))
    p.stripes = [p.add(box("Cleat", (.05, .86, .02), (-w / 2 + .3 + i * (w - .6) / 10, 0, h + .058), ma("#2C6670", .5), bev=0)) for i in range(11)]
    return p


def run(p, f0, f1, steps=1):
    """皮帶轉動：亮條往右移一格距再跳回（重複 steps 次）。"""
    d = (p.w - .6) / 10
    for s in p.stripes[:-1]:
        x0 = s.location.x
        for i in range(steps):
            a, b = f0 + (f1 - f0) * i / steps, f0 + (f1 - f0) * (i + 1) / steps
            key(s, a, location=(x0, 0, s.location.z))
            key(s, b - 1, location=(x0 + d * .98, 0, s.location.z))
        key(s, f1, location=(x0, 0, s.location.z))


def jar(name="jar", x=0.0, y=0.0, n=20, on=False, cap=None):
    """rollout 硬幣罐：細框玻璃罐，裡面一疊硬幣；p.coins 由下到上。cap＝上限刻度的字。"""
    H = TH * n + .5
    p = Prop(name, x, y, H + 1.2, on=on)
    fr = mt("#BFD8DC", .2)
    p.add(cyl("JB", .72, .14, (0, 0, .07), steel(), bev=.03))
    for z in (.2, .2 + H * .5, .2 + H):
        p.add(torus(.66, .022, (0, 0, z), fr))
    for i in range(8):
        a = math.tau * (i + .5) / 8
        p.add(cyl("Rib", .014, H, (.66 * math.cos(a), .66 * math.sin(a), .2 + H / 2), fr, verts=10))
    p.coins = stack(p, n, loc=(0, 0, .15))
    p.H = H
    return p


def drop_coin(p, i, f, to=None, dur=16, hop=.5):
    """罐子最上面第 i 枚跳出來（從上往下數），飛到 to（罐子局部座標）再消失。"""
    c = p.coins[-1 - i]
    a = tuple(c.location)
    b = to or (1.3, -.6, .1)
    key(c, f, location=a, scale=ONE)
    key(c, f + dur * .5, location=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + hop))
    key(c, f + dur, location=b, scale=ONE)
    key(c, f + dur + 5, scale=Z0)


# ---------------- 紙卷、刻度 ----------------
def scroll(name="scroll", x=0.0, y=0.0, on=False, rows=6, title=None, w=2.0, colors=None):
    """印好的課表：上方紙卷筒、垂下一張紙，列上是彩色刻度；p.rows[i]=(彩, 灰) 兩份，用來演「過時」。"""
    p = Prop(name, x, y, 4.3, on=on)
    paper, dk = ma("#E4D6B8", .7), steel()
    for sx in (-w / 2 - .22, w / 2 + .22):
        p.add(box("Std", (.12, .3, 3.5), (sx, .15, 1.75), dk, bev=.03))
    p.add(box("Ft", (w + .9, .8, .14), (0, .1, .07), dk, bev=.04))
    p.add(cyl("Roll", .27, w + .1, (0, .1, 3.4), paper, rot=(0, rad(90), 0)))
    for sx in (-1, 1):
        p.add(cyl("Knob", .1, .24, (sx * (w / 2 + .15), .1, 3.4), mt(GOLD, .25), rot=(0, rad(90), 0), verts=24))
    p.sheet = empty("Sheet", (0, 0, 3.36), p.lift)
    p.add(box("Paper", (w, .03, 2.75), (0, -.15, -1.38), paper, bev=0), p.sheet)
    p.rows = []
    colors = colors or [HARNESS, HARNESS, PATTERN, PATTERN, COST, COST]
    for i in range(rows):
        z = -.42 - i * (2.1 / max(1, rows - 1))
        ln = w * (.2 + .4 * (i + 1) / rows)
        a = p.add(box("Row", (ln, .03, .16), (-w / 2 + .5 + ln / 2, -.18, z), mt(colors[i % len(colors)], .45, .25), bev=.02), p.sheet)
        b = p.add(box("RowG", (ln, .03, .16), (-w / 2 + .5 + ln / 2, -.18, z), ma("#A79C86", .8), bev=.02), p.sheet)
        p.add(cyl("Dot", .07, .03, (-w / 2 + .26, -.18, z), ma("#5D5138", .7), rot=(rad(90), 0, 0), verts=20), p.sheet)
        hidden(b)
        key(a, 1, scale=ONE)
        p.rows.append((a, b))
    if title:
        p.title = label(title, 1.15, TXT, (0, -.25, 4.0), p.lift, name, plate=True)
    return p


def fade_rows(p, f, gap=6):
    for i, (a, b) in enumerate(p.rows):
        key(a, f + i * gap, scale=ONE)
        key(a, f + i * gap + 8, scale=Z0)
        key(b, f + i * gap, scale=Z0)
        key(b, f + i * gap + 8, scale=ONE)


def axis(name, x, y, z, w, lo, hi, on=False, deep=0.0):
    """數線：立在兩根柱子上的金屬尺；p.at(v)＝數值的局部座標。"""
    p = Prop(name, x, y, z + 1.6, on=on)
    dk = steel()
    p.add(box("Ax", (w, .16, .12), (0, 0, z), mt("#C4D3D6", .25), bev=.03))
    for sx in (-w / 2, w / 2):
        p.add(box("AxP", (.12, .16, z + deep), (sx, 0, (z - deep) / 2), dk, bev=.03))
        if deep:                                  # 之後還會再升高：柱腳留在地板下
            continue
        p.add(box("AxF", (.5, .6, .1), (sx, 0, .05), dk, bev=.03))
    for i in range(11):
        p.add(box("Tk", (.03, .05, .12 if i % 5 else .22), (-w / 2 + .2 + i * (w - .4) / 10, -.09, z - .12), mt("#8FA3A8", .3), bev=0))
    p.at = lambda v, dz=0.0: (-w / 2 + .2 + (v - lo) / (hi - lo) * (w - .4), -.02, z + .06 + dz)
    return p


def pin(p, v, color, body=None, dz=0.62, size=1.15, r=.13, dx=0.0):
    """數線上的圓珠＋細桿＋數值招牌。回傳 empty（show() 用）。"""
    e = empty("Pin", p.at(v), p.lift)
    p.add(ball("PB", r, (0, 0, r), mt(color, .3, .35)), e)
    if body:
        p.add(bar2((0, 0, r * 1.6), (dx, 0, dz - .1), .02, .02, mt("#C4D3D6", .3)), e)
        label(body, size, color, (dx, -.04, dz + .12), e, p.name, plate=True)
    return e


# ---------------- 抽屜櫃 ----------------
class Drawer:
    def __init__(self, p, loc, w, h, c, d=.7, light=True, par=None):
        self.home = loc
        self.e = empty("Drw", loc, par or p.lift)
        self.w, self.h, self.p = w, h, p
        m = cached(brushed, c, .4)
        p.add(box("Front", (w, .06, h), (0, 0, 0), m, bev=min(.03, w * .08), segs=2), self.e)
        p.add(box("Pull", (min(.34, w * .4), .06, .035 if h > .3 else .025), (0, -.06, -h * .22 if h > .3 else 0), mt("#E2D3B0", .25), bev=.01), self.e)
        if d:
            tr = steel("#16343B")
            for sx in (-w / 2 + .03, w / 2 - .03):
                p.add(box("Tray", (.03, d, h * .55), (sx, d / 2, -h * .18), tr, bev=0), self.e)
            p.add(box("TrayB", (w - .04, d, .03), (0, d / 2, -h * .44), tr, bev=0), self.e)
        self.lamp = lamp(self.e, p.name, (w / 2 - .13, -.05, h / 2 - .13), .06) if light else None
        if light:
            self.light('off')

    def pull(self, f, out=.6, dur=12):
        x, y, z = self.home
        key(self.e, f, location=(x, y, z))
        key(self.e, f + dur, location=(x, y - out, z))
        return self

    def push(self, f, out=.6, dur=12):
        x, y, z = self.home
        key(self.e, f, location=(x, y - out, z))
        key(self.e, f + dur, location=(x, y, z))
        return self

    def tug(self, f, out=.45, dur=26):
        self.pull(f, out, dur // 2 - 2)
        self.push(f + dur // 2 + 2, out, dur // 2 - 2)
        return self

    def light(self, state, f=1):
        """state：'red'／'green'／'off'，從第 f 格起。"""
        for o, s in zip(self.lamp, ("red", "green")):
            if f > 1:
                key(o, f - 1, scale=tuple(o.scale))
            key(o, f, scale=ONE if s == state else Z0)
        return self


def cabinet(name, x, y, cols, rows, dw, dh, c, on=False, title=None, tc=None, light=True, rot=0.0, d=.7, tsize=1.15, z0=.28):
    W, H = cols * dw + .2, rows * dh + .2
    p = Prop(name, x, y, z0 + H + 1.0, rot=rot, on=on)
    dk = steel()
    p.W, p.H, p.zt = W, H, z0 + H
    p.add(box("CabB", (W, .9, H), (0, .5, z0 + H / 2), dk, bev=.05, segs=3))
    p.add(box("CabF", (W + .1, 1.0, .16), (0, .5, z0 - .1), steel("#16343B"), bev=.04))
    p.add(box("CabG", (W - .1, .02, .03), (0, -.01, z0 - .1), gl(tc or c, 2.2), bev=0))
    p.d = [[Drawer(p, (-W / 2 + .1 + dw * (i + .5), .02, z0 + H - .1 - dh * (j + .5)), dw * .92, dh * .9, c, d=d, light=light)
            for i in range(cols)] for j in range(rows)]
    if title:
        p.title = label(title, tsize, tc or c, (0, .1, z0 + H + .36), p.lift, name, plate=True)
    return p


# ---------------- 儀表、秤 ----------------
def gauge(name, x, y, title, on=False, minus=False, z=1.55, r=.72, size=1.05):
    """圓形儀表：面板、弧形刻度燈、指針；p.needle(v, f) 0→1。"""
    p = Prop(name, x, y, z + r + 1.0, on=on)
    dk = steel()
    p.add(cyl("GP", .07, z - r * .6, (0, .1, (z - r * .6) / 2), mt("#8FA3A8", .3), verts=20))
    p.add(cyl("GF", .4, .1, (0, .1, .05), dk, bev=.03))
    p.add(cyl("GBody", r, .22, (0, 0, z), dk, rot=(rad(90), 0, 0), verts=96, bev=.04))
    p.add(torus(r * .98, .045, (0, -.1, z), mt("#C4D3D6", .2), rot=(rad(90), 0, 0), seg=96))
    p.add(cyl("GFace", r * .9, .02, (0, -.115, z), ma("#06222A", .35), rot=(rad(90), 0, 0), verts=96))
    c0, c1 = (OK, BAD) if minus else (MUTED, PRIORITY)
    for i in range(13):
        a = rad(210 - i * 20)
        o = box("GTk", (.05, .02, .15), (r * .74 * math.cos(a), -.13, z + r * .74 * math.sin(a)), gl(c1 if i >= 8 else c0, 1.6), bev=0)
        o.rotation_euler = (0, math.pi / 2 - a, 0)
        p.add(o)
    p.nd = empty("Needle", (0, -.15, z), p.lift)
    p.add(box("Nd", (.045, .03, r * .7), (0, 0, r * .28), mt(TXT, .3, .5), bev=.01), p.nd)
    p.add(cyl("NdC", .08, .05, (0, 0, 0), mt("#E2D3B0", .25), rot=(rad(90), 0, 0), verts=32), p.nd)
    key(p.nd, 1, rotation_euler=(0, rad(-120), 0))
    if title:
        p.title = label(title, size, BAD if minus else PRIORITY, (0, -.1, z + r + .36), p.lift, name, plate=True)
    return p


def needle(p, pts):
    for f, v in pts:
        key(p.nd, f, rotation_euler=(0, rad(-120 + 240 * v), 0))


def balance(name, x, y, on=False, h=2.5, w=1.5):
    """天平：p.tilt([(格, 角度)])，正值＝左盤往下；p.L、p.R 是保持水平的盤子（empty）。"""
    p = Prop(name, x, y, h + .6, on=on)
    m, dk = mt("#C9B48A", .25), steel()
    p.add(box("BB", (1.5, .9, .16), (0, 0, .08), dk, bev=.05))
    p.add(cyl("BP", .07, h, (0, 0, h / 2), m, verts=24))
    p.add(ball("BK", .13, (0, 0, h), m))
    p.beam = empty("Beam", (0, 0, h), p.lift)
    p.add(box("BBm", (2 * w, .1, .1), (0, 0, 0), m, bev=.03), p.beam)
    p.pans = []
    for s in (-1, 1):
        e = empty("Pan", (s * w, 0, h), p.lift)
        for a in (-.35, .35):
            p.add(bar2((0, 0, 0), (a, 0, -1.05), .02, .02, mt("#8FA3A8", .3)), e)
        p.add(cyl("PanD", .55, .07, (0, 0, -1.1), m, bev=.02), e)
        p.pans.append(e)
    p.L, p.R = p.pans

    def tilt(pts):
        for f, a in pts:
            key(p.beam, f, rotation_euler=(0, rad(-a), 0))
            for s, e in zip((-1, 1), p.pans):
                key(e, f, location=(s * w * math.cos(rad(a)), 0, h + s * w * math.sin(rad(a))))
    p.tilt = tilt
    return p


def dice(par, group, loc, s=.5):
    e = empty("Dice", loc, par)
    put(box("DB", (s, s, s), (0, 0, 0), ma("#E9DCC0", .35), bev=s * .14, segs=4), e, group)
    k = ma("#1A2A2E", .4)
    q = s * .26
    h = s / 2 + .004
    for face, dots in (((0, -1, 0), [(-q, -q), (q, q), (0, 0), (-q, q), (q, -q)]), ((1, 0, 0), [(-q, -q), (q, q), (0, 0)]),
                       ((0, 0, 1), [(0, 0)]), ((-1, 0, 0), [(-q, q), (q, -q)]), ((0, 1, 0), [(-q, -q), (q, q), (-q, q), (q, -q)])):
        for a, b in dots:
            loc_ = (a, face[1] * h, b) if face[1] else ((face[0] * h, a, b) if face[0] else (a, b, h))
            put(ball("Pip", s * .085, loc_, k), e, group)
    return e


# ---------------- 鐵道 ----------------
def rail(p, pts, m=None, gauge_=.34):
    """沿 pts [(x,y)] 鋪鐵軌：兩條鋼軌＋枕木。"""
    m = m or mt("#A9BCC0", .25)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        a = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(a), math.cos(a)
        for s in (-1, 1):
            o = box("Rail", (L + .04, .06, .09), ((x0 + x1) / 2 + nx * gauge_ * s, (y0 + y1) / 2 + ny * gauge_ * s, .13), m, bev=.015, segs=1)
            o.rotation_euler = (0, 0, a)
            p.add(o)
        k = max(1, int(L / .42))
        for i in range(k):
            u = (i + .5) / k
            o = box("Slp", (.14, .98, .07), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, .05), ma("#2A4148", .7), bev=.01, segs=1)
            o.rotation_euler = (0, 0, a)
            p.add(o)


def train(name="train", c=PRIORITY):
    """小火車頭（rollout 專車）：車頭朝局部 +X；用 root 移動與轉向。"""
    p = Prop(name, 0, 0, 1.4, on=False)
    b, dk = mt(c, .32, .12), steel("#16343B")
    p.add(box("Chas", (1.35, .62, .16), (0, 0, .32), dk, bev=.04))
    p.add(cyl("Boil", .27, .78, (.22, 0, .66), b, rot=(0, rad(90), 0), bev=.03))
    p.add(box("Cab", (.5, .6, .72), (-.4, 0, .74), b, bev=.07, segs=4))
    p.add(box("Win", (.26, .62, .22), (-.4, 0, .9), gl("#FFE3B0", 1.6), bev=.02))
    p.add(cyl("Chim", .08, .28, (.42, 0, 1.02), dk, verts=24, bev=.02))
    p.add(ball("Lamp", .09, (.64, 0, .66), gl("#FFF0CC", 4.0)))
    for sx in (-.42, 0, .42):
        for sy in (-.33, .33):
            p.add(cyl("Wh", .17, .07, (sx, sy, .3), mt("#C4D3D6", .25), rot=(rad(90), 0, 0), verts=32))
    c_ = coin(p.lift, name, (-.4, 0, 1.16))
    c_.scale = (.55,) * 3
    return p


def ride(p, pts):
    """火車沿 [(格, x, y)] 前進，車頭自動朝行進方向。"""
    n = len(pts)
    for i, (f, x, y) in enumerate(pts):
        key(p.root, f, location=(x, y, 0))
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        if (a[1], a[2]) != (b[1], b[2]):
            key(p.root, f, rotation_euler=(0, 0, math.atan2(b[2] - a[2], b[1] - a[1])))


def counter(name, x, y, n=5, on=False, z=1.7, c=COST):
    """翻牌計數器（1..n），p.num[i]；用 hide/show 切。"""
    p = Prop(name, x, y, z + .7, on=on)
    p.add(cyl("CP", .06, z - .4, (0, .05, (z - .4) / 2), mt("#8FA3A8", .3), verts=20))
    p.add(cyl("CF", .34, .1, (0, .05, .05), steel(), bev=.03))
    p.add(box("CB", (.95, .24, .95), (0, .05, z), steel(), bev=.07, segs=4))
    p.add(box("CS", (.8, .02, .8), (0, -.075, z), ma("#04161B", .3), bev=.02))
    p.z = z
    return p


def board(name, x, y, w, h, c="#0E2A31", edge=MUTED, on=False, z0=.5, legs=True):
    """立牌（考場牌、公告、表單的底）：p.c＝面板中心（掛內容用的 empty）。"""
    p = Prop(name, x, y, z0 + h + .3, on=on)
    if legs:
        for sx in (-w * .32, w * .32):
            p.add(box("BL", (.09, .09, z0 + .2), (sx, .08, (z0 + .2) / 2), steel(), bev=.02))
        p.add(box("BF", (w * .9, .55, .1), (0, .08, .05), steel(), bev=.03))
    p.c = empty("BC", (0, 0, z0 + h / 2), p.lift)
    p.add(box("BP", (w, .12, h), (0, .06, 0), ma(c, .5), bev=.05, segs=4), p.c)
    for sz in (-1, 1):
        p.add(box("BE", (w - .14, .02, .025), (0, -.01, sz * (h / 2 - .06)), gl(edge, 1.6), bev=0), p.c)
    return p


# ---------------- 圖表柱、紙張、其他 ----------------
BRK = {}


def pillar(p, x, h, c, w=.8, y=0.0, base=0.0, brk=False):
    """會長高的柱子：回傳 (柱 empty)，grow() 改高度。brk＝底部加「軸截斷」白斜線。"""
    e = empty("Pil", (x, y, base), p.lift)
    BRK[e.name] = []
    p.add(box("PilB", (w, w * .7, 1.0), (0, 0, .5), mt(c, .35, .15), bev=0), e)
    if brk:
        for dz in (.12, .2):
            o = p.add(box("Brk", (w + .12, .03, .035), (x, y - w * .35 - .02, base + dz), gl(TXT, 1.0), bev=0))
            o.rotation_euler = (0, rad(-12), 0)
            if h < .1:                            # 柱子還沒長出來，截斷線先藏著
                hidden(o)
                BRK[e.name].append(o)
    key(e, 1, scale=(1, 1, max(h, .01)))
    return e


def grow(e, f0, f1, h):
    for o in BRK.pop(e.name, []):
        show(o, f0 + 3, 1.0)
    key(e, f0, scale=tuple(e.scale))
    key(e, f1, scale=(1, 1, max(h, .01)))


def log_sheet(par, group, loc, w=1.1, h=1.7, rows=7, c="#E4D6B8"):
    e = empty("Log", loc, par)
    put(box("LogP", (w, .03, h), (0, 0, h / 2), ma(c, .7), bev=.01), e, group)
    return e


def lines(par, group, w, z0, z1, n, y=-.03, c="#5D5138", short_last=True):
    out = []
    for i in range(n):
        ln = w * (.92 if (i % 3) else .72) * (.5 if short_last and i == n - 1 else 1)
        o = put(box("Ln", (ln, .015, .05), (-w / 2 + ln / 2, y, z0 + (z1 - z0) * i / max(1, n - 1)), ma(c, .7), bev=0), par, group)
        out.append(o)
    return out


def screw(par, group, loc, s=1.0, c=GOLD):
    e = empty("Screw", loc, par)
    e.scale = (s,) * 3
    m = mt(c, .22, .2)
    put(cyl("SH", .13, .07, (0, 0, .3), m, verts=6), e, group)
    put(cyl("SB", .055, .5, (0, 0, .04), m, verts=20), e, group)
    for i in range(5):
        put(torus(.058, .012, (0, 0, -.16 + i * .08), m, seg=20), e, group)
    return e


def sector_mat(c, flat=False):
    """輪盤格：低反光烤漆，顏色主要靠微自發光，燈打到也不會過曝。"""
    k = ("sector", c, flat)
    from rig import _mats
    if k not in _mats:
        m = _mats[k] = matte(f"Sector{c}", c, .75)
        p = m.node_tree.nodes["Principled BSDF"]
        d = [v * (.1 if flat else .42) for v in srgb(c)[:3]]
        p.inputs["Base Color"].default_value = (*d, 1)
        p.inputs["Specular IOR Level"].default_value = .05 if flat else .15
        p.inputs["Emission Color"].default_value = srgb(c)
        p.inputs["Emission Strength"].default_value = .5 if flat else .22
    return _mats[k]


class Wheel:
    """輪盤：shares(f) → [各格機率]；tilt=90 立起來面向鏡頭，0＝平躺。每格的扇形逐格重建。"""

    def __init__(self, name, x, y, z, R1, colors, shares, tilt=80, on=False, start=90):
        import bmesh
        p = self.p = Prop(name, x, y, z + R1 + .6, on=on)
        self.c = empty("WC", (0, 0, z), p.lift)
        self.c.rotation_euler = (rad(tilt), 0, 0)
        self.R1 = R1
        g = mt("#E2D3B0", .22)
        p.add(cyl("WB", R1 + .22, .2, (0, 0, -.02), steel(), verts=128, bev=.04), self.c)
        p.add(torus(R1 + .16, .07, (0, 0, .13), g, seg=128), self.c)
        for i in range(24):
            a = math.tau * i / 24
            p.add(ball("Peg", .045, ((R1 + .16) * math.cos(a), (R1 + .16) * math.sin(a), .22), g), self.c)
        p.add(cyl("WH", .3, .34, (0, 0, .2), g, verts=64, bev=.04), self.c)
        if tilt > 45:
            for sx in (-.7, .7):
                p.add(bar2((sx * R1 * .9, .25, .05), (0, .25, z), .12, .12, steel()))
            p.add(box("WF", (R1 * 1.7, .7, .1), (0, .2, .05), steel(), bev=.03))
        else:
            p.add(cyl("WFt", R1 * .6, z, (0, 0, z / 2), steel(), verts=96, bev=.04))
        obs = []
        for i, c in enumerate(colors):
            me = bpy.data.meshes.new("W")
            me.materials.append(sector_mat(c, tilt < 45))
            o = link(bpy.data.objects.new(f"WS{i}", me))
            o.parent = self.c                     # 扇形在外圈之內，外圈已受檢
            obs.append(o)
        gap, r0 = rad(.9), .3

        def rebuild(scene, *_):
            sh = shares(scene.frame_current)
            tot = sum(sh)
            a = rad(start) - math.pi * sh[0] / tot
            for o, q in zip(obs, sh):
                b = a + math.tau * q / tot
                bm = bmesh.new()
                if b - a > 2.2 * gap:
                    n = max(3, int((b - a) / rad(3)))
                    ring = []
                    for i in range(n + 1):
                        t = a + gap + (b - a - 2 * gap) * i / n
                        ct, st_ = math.cos(t), math.sin(t)
                        ring.append([bm.verts.new((r * ct, r * st_, h)) for r, h in ((r0, .1), (r0, .2), (R1, .2), (R1, .1))])
                    for u, v in zip(ring, ring[1:]):
                        bm.faces.new((u[1], u[2], v[2], v[1]))
                        bm.faces.new((u[2], u[3], v[3], v[2]))
                    for e_ in (ring[0], ring[-1]):
                        bm.faces.new(e_)
                bm.to_mesh(o.data)
                bm.free()
                a = b
        rebuild.__name__ = f"wheel_{name}"
        bpy.app.handlers.frame_change_pre.append(rebuild)
        rebuild(bpy.context.scene)


def lerp_at(pts):
    """[(格, 值)] → f(格)，中間用 smoothstep。"""
    def g(f):
        if f <= pts[0][0]:
            return pts[0][1]
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if f <= b:
                t = (f - a) / max(1, b - a)
                return u + (v - u) * t * t * (3 - 2 * t)
        return pts[-1][1]
    return g


def thermo(name, x, y, H=2.2, on=False, title=None):
    """溫度計：p.fill 的 z 縮放＝水銀高度。"""
    p = Prop(name, x, y, H + 1.4, on=on)
    p.add(cyl("TF", .42, .12, (0, 0, .06), steel(), bev=.04))
    p.add(ball("TB", .27, (0, 0, .4), mt(BAD, .25, .5)))
    for a in range(4):
        t = math.tau * (a + .5) / 4
        p.add(cyl("TR", .016, H, (.17 * math.cos(t), .17 * math.sin(t), .5 + H / 2), mt("#BFD8DC", .2), verts=10))
    p.add(torus(.17, .025, (0, 0, .5 + H), mt("#BFD8DC", .2), seg=32))
    p.fill = empty("TFill", (0, 0, .5), p.lift)
    p.add(cyl("TM", .1, 1.0, (0, 0, .5), mt(BAD, .25, .5), verts=24), p.fill)
    for i in range(6):
        p.add(box("TT", (.12, .02, .02), (.26, -.05, .7 + i * (H - .3) / 5), mt("#C4D3D6", .3), bev=0))
    p.Ht = H
    if title:
        p.title = label(title, 1.15, TXT, (0, -.1, H + .95), p.lift, name, plate=True)
    return p


def bin_(name, x, y, on=False, c=MUTED):
    p = Prop(name, x, y, 1.4, on=on)
    m = mt("#7E9498", .35)
    for i in range(4):
        a = i * math.pi / 2
        o = box("BinW", (1.15, .06, 1.05), (.55 * math.sin(a), -.55 * math.cos(a), .55), m, bev=.02)
        o.rotation_euler = (0, 0, a)
        p.add(o)
    for z in (.12, 1.05):
        for i in range(4):
            a = i * math.pi / 2
            o = box("BinR", (1.2, .09, .07), (.57 * math.sin(a), -.57 * math.cos(a), z), gl(c, .9) if z > 1 else steel(), bev=.01)
            o.rotation_euler = (0, 0, a)
            p.add(o)
    return p


def p8box(name="p8", x=0.0, y=0.0):
    """P8 抽屜特寫：金邊、沒列完整的清單。"""
    p = Prop(name, x, y, 3.6)
    plinth(p, 3.0, 1.6, .35, PATTERN)
    p.add(box("P8B", (2.7, 1.1, 1.5), (0, .3, 1.12), steel(), bev=.05))
    fr = p.fr = empty("P8F", (0, -.3, 1.12), p.lift)
    p.add(box("P8Fr", (2.5, .1, 1.3), (0, 0, 0), cached(brushed, "#6B58A8", .4), bev=.05), fr)
    for a, b in (((-1.25, 0), (.07, 1.3)), ((1.25, 0), (.07, 1.3)), ((0, .65), (2.5, .07)), ((0, -.65), (2.5, .07))):
        p.add(box("Au", (b[0], .14, b[1]), (a[0], -.01, a[1]), mt(GOLD, .2, .25), bev=.02), fr)
    label("P8", 2.0, GOLD, (-.72, -.08, .1), fr, name)
    for i in range(4):
        z = .4 - i * .25
        p.add(cyl("Bl", .05, .03, (.1, -.07, z), gl(PATTERN if i < 2 else BAD, 1.6), rot=(rad(90), 0, 0), verts=20), fr)
        if i < 2:
            p.add(box("Li", (.75, .02, .07), (.62, -.07, z), gl(TXT, .8), bev=0), fr)
        else:
            for k in range(4):
                p.add(box("Ld", (.1, .02, .03), (.3 + k * .2, -.07, z), gl(BAD, 1.4), bev=0), fr)

    def tug(f, out=.6):
        for a, b in ((0, 0), (10, out), (20, out), (30, 0)):
            key(fr, f + a, location=(0, -.3 - b, 1.12))
    p.tug = tug
    return p


def dashed(par, group, loc, s=.55, c=BAD):
    """虛線方框：這裡本來該有一塊補丁。"""
    e = empty("Dash", loc, par)
    for k in range(4):
        a = k * math.pi / 2
        for d in (-.33, 0, .33):
            x, z = (d * math.cos(a) - .5 * math.sin(a)) * s, (d * math.sin(a) + .5 * math.cos(a)) * s
            put(box("Da", (.2 * s if k % 2 == 0 else .05, .04, .05 if k % 2 == 0 else .2 * s), (x, 0, z), gl(c, 1.8), bev=0), e, group)
    return e


def lever(name, x, y, on=False):
    """轉轍桿：p.throw([(格, 角度)])，負＝扳左、正＝扳右。"""
    p = Prop(name, x, y, 2.3, on=on)
    p.add(box("LvB", (.9, .6, .3), (0, 0, .15), steel(), bev=.05, segs=4))
    p.add(box("LvG", (.7, .02, .03), (0, -.31, .1), gl(GOLD, 2.2), bev=0))
    p.rod = empty("Rod", (0, 0, .28), p.lift)
    p.add(cyl("LvR", .05, 1.3, (0, 0, .65), mt("#E2D3B0", .2), verts=24), p.rod)
    p.add(ball("LvK", .16, (0, 0, 1.36), mt(GOLD, .2, .25)), p.rod)

    def throw(pts):
        for f, a in pts:
            key(p.rod, f, rotation_euler=(0, rad(a), 0))
    p.throw = throw
    return p


def cloud(par, group, loc, s=1.0, seed=1):
    """霧：一團柔和的灰藍球。"""
    import random
    r_ = random.Random(seed)
    e = empty("Cloud", loc, par)
    m = ma("#5E7F88", .95)
    for i in range(9):
        a = math.tau * i / 9
        put(ball("Cl", round(s * r_.uniform(.3, .5), 2), (s * .75 * math.cos(a), s * .35 * math.sin(a), s * r_.uniform(.25, .6)), m), e, group)
    return e


def qmark(par, group, loc, s=1.0, c=GOLD):
    """幾何問號（不是字）。"""
    e = empty("QM", loc, par)
    pts = [(.36 * math.cos(a), .3 + .36 * math.sin(a)) for a in [math.pi - i * math.pi * 1.35 / 14 for i in range(15)]] + [(0, -.08), (0, -.28)]
    m = mt(c, .25, .4)
    for a, b in zip(pts, pts[1:]):
        put(bar2((a[0] * s, 0, a[1] * s), (b[0] * s, 0, b[1] * s), .13 * s, .13 * s, m), e, group)
    put(ball("QMd", round(.1 * s, 3), (0, 0, -.55 * s), m), e, group)
    return e
