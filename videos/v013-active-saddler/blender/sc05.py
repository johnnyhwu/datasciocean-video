"""sc05 臂要切多細（d1–d20）：老虎機 → 大抽屜 vs 小抽屜 → 症狀抽屜；回信題貫穿。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc05", "violet")
F, cam = st.F, st.cam


def slot(name, x):
    p = Prop(name, x, 0, 3.4)
    b, g = mt("#6B58A8", .35, .1), mt("#E2D3B0", .22)
    p.add(box("Bd", (1.5, 1.1, 2.3), (0, 0, 1.25), b, bev=.14, segs=4))
    p.add(box("Ft", (1.7, 1.25, .2), (0, 0, .1), steel(), bev=.04))
    p.add(box("Wn", (1.2, .06, .62), (0, -.56, 1.7), ma("#04161B", .2), bev=.03))
    p.reels = []
    for i in (-1, 0, 1):
        e = empty("Reel", (i * .37, -.6, 1.7), p.lift)
        p.add(box("RB", (.32, .03, .5), (0, 0, 0), ma("#E9DCC0", .5), bev=.02), e)
        p.add(ball("RS", .1, (0, -.03, 0), mt([PRIORITY, GOLD, COST][i], .3, .4)), e)
        p.reels.append(e)
    p.add(box("Tr", (1.1, .3, .12), (0, -.62, .55), g, bev=.03))
    p.top = p.add(ball("Lp", .16, (0, 0, 2.52), gl(GOLD, 2.2)))
    p.lev = empty("Lev", (.86, 0, 1.4), p.lift)
    p.add(cyl("LS", .045, .95, (0, 0, .48), g, verts=20), p.lev)
    p.add(ball("LB", .15, (0, 0, .98), mt(BAD, .25, .3)), p.lev)
    return p


def pull_lever(p, f):
    key(p.lev, f, rotation_euler=(0, 0, 0))
    key(p.lev, f + 12, rotation_euler=(rad(75), 0, 0))
    key(p.lev, f + 30, rotation_euler=(0, 0, 0))
    for i, r in enumerate(p.reels):
        for k in range(4):
            key(r, f + 10 + k * 6 + i * 5, scale=(1, 1, 1 if k % 2 == 0 else .15))
        key(r, f + 34 + i * 5, scale=ONE)
    pulse(p.top, f + 48, 1.6)


# d1–d3 吃角子老虎機
sl = [slot(f"sl{i}", x) for i, x in enumerate((-2.3, 0, 2.3))]
for i, p in enumerate(sl):
    p.enter(F("d1", .02 + .1 * i, -6))
    pull_lever(p, F("d1", .55 + .1 * i))
pull_lever(sl[1], F("d2", .18))
lb = label("臂", 1.7, PATTERN, (.95, -.3, 3.1), sl[1].lift, "sl1", plate=True)
show(lb, F("d2", .3))
sl[0].exit(F("d3", 0))
sl[2].exit(F("d3", 0))
pull_lever(sl[1], F("d3", .1))
sl[1].move(F("d3", 0), F("d3", .1), x=-1.6)
hide(lb, F("d3", .0))
tk = [Card(sl[1].lift, "sl1", (0, 0, 0), .7) for _ in range(3)]
for i, c in enumerate(tk):
    f = F("d3", .3) + i * 9
    key(c.e, 1, scale=Z0)
    key(c.e, f, scale=Z0, location=(0, -.7, .6))
    key(c.e, f + 6, scale=(.7,) * 3)
    key(c.e, f + 18, location=(-.7 + i * .7, -1.35, .02))
hx = harness("har", 1.6, .2)
hx.enter(F("d3", .12))
crack = hx.add(bar2((-1.0, -.62, 1.5), (-1.0, -.62, 2.1), .08, .05, gl(BAD, 2.5)), hx.shell)
key(crack, F("d3", .72), scale=ONE)
key(crack, F("d3", .76), scale=Z0)
show(patch(hx.shell, "har", hx.slots[0], 1.2), F("d3", .74), 1.4)
# d4–d6 兩座櫃子
sl[1].exit(F("d4", 0))
hx.exit(F("d4", 0))
big = cabinet("big", -2.5, 0, 1, 3, 2.1, .85, "#5B7F8C", title="類別", tc=HARNESS)
sm = cabinet("sm", 1.75, 0, 15, 5, .29, .5, "#4E6F7A", title="單題", tc=MUTED, light=False, d=0)
big.title.location.z += .5
hidden(big.title), hidden(sm.title)
big.enter(F("d4", .08))
sm.enter(F("d4", .2))
show(big.title, F("d4b", .35))
show(sm.title, F("d4b", .75))
D0 = big.d[0][0]
for row in big.d:
    row[0].light("off")
D0.pull(F("d5", .1), .75)
junk = empty("Junk", (0, .12, .0), D0.e)
import random
rnd = random.Random(4)
for i in range(16):
    o = big.add(box("Pt", (rnd.uniform(.12, .3),) * 2 + (rnd.uniform(.1, .22),), (rnd.uniform(-.8, .8), rnd.uniform(.08, .5), rnd.uniform(-.1, .25)),
                    mt(["#8FA3A8", "#5B7F8C", "#A9BCC0"][i % 3], .35), bev=.02), junk)
    o.rotation_euler = (rnd.random(), rnd.random(), rnd.random() * 3)
    f = F("d5", .42) + i * 2
    a = tuple(o.location)
    key(o, f, location=a)
    key(o, f + 12, location=(a[0], a[1], a[2] + .3 + .25 * rnd.random()))
    key(o, F("d5", .9), location=(a[0], a[1], a[2] + .3))
    key(o, F("d6", 0), location=a)
sc_ = screw(D0.e, "big", (.35, .1, .05), 1.1)
show(sc_, F("d5", .62), 1.0)
key(sc_, F("d5", .7), location=(.35, .1, .05), scale=(1.1,) * 3)
key(sc_, F("d5", .8), location=(.35, -.12, .62))
key(sc_, F("d5", .95), location=(.35, -.12, .62))
key(sc_, F("d6", .05), scale=Z0)
hits = [(1, 0), (4, 1), (8, 0), (12, 1), (2, 2), (6, 3), (10, 2), (13, 4), (0, 4), (5, 4), (9, 3), (14, 2)]
for i, (c, r) in enumerate(hits):
    s_ = screw(sm.d[r][c].e, "sm", (0, -.1, -.03), .55)
    key(s_, 1, scale=Z0)
    f = F("d6", .2) + i * 7
    key(s_, f, scale=Z0)
    key(s_, f + 7, scale=(.7,) * 3)
    key(s_, f + 11, scale=(.55,) * 3)
# d7–d10 類別臂：回信題壓在最底
sm.exit(F("d7", 0))
D0.push(F("d6", .05), .75)
big.exit(F("d7", 0))
key(junk, F("d7", 0) + 12, scale=ONE)
one = Prop("drw", 0, 0, 3.4)                                     # 大抽屜特寫：一整格打開
plinth(one, 3.4, 1.7, .4, HARNESS)
one.add(box("DBk", (3.2, .08, 1.5), (0, .72, 1.12), steel(), bev=.03))
for sx in (-1.6, 1.6):
    one.add(box("DSd", (.08, 1.4, 1.1), (sx, .02, .95), steel("#4A6670"), bev=.02))
one.add(box("DFr", (3.3, .1, .62), (0, -.7, .72), cached(brushed, "#5B7F8C", .4), bev=.04))
one.lamp = lamp(one.lift, "drw", (1.42, -.76, .86), .1)
key(one.lamp[1], 1, scale=Z0)
one.enter(F("d7", .06))
rep = Card(one.lift, "drw", (0, -.35, .48), 1.15, "")
envelope(rep.inner, "drw", (0, -.06, .64), .8)
rep_x = cross(rep.inner, "drw", (0, -.12, .27), .3)
key(rep_x, 1, scale=Z0)
nm = label("回信題", 1.25, TXT, (0, -.1, 2.35), one.lift, "drw", plate=True)
show(nm, F("d7", .5))
key(rep.e, F("d7", .35), location=(0, -.35, .48))
key(rep.e, F("d7", .55), location=(0, -.35, 1.0))
key(rep.e, F("d7", .95), location=(0, -.35, 1.0))
key(rep.e, F("d7b", .08), location=(0, .5, .48))
hide(nm, F("d7b", 0))
ten = [Card(one.lift, "drw", (-1.25 + .278 * i, .32 - .085 * i, .5), .95) for i in range(10)]
for i, c in enumerate(ten):
    a = tuple(c.e.location)
    key(c.e, 1, scale=Z0)
    f = F("d7b", .1) + i * 5
    key(c.e, f, scale=Z0, location=(a[0], a[1], 2.0))
    key(c.e, f + 6, scale=(.95,) * 3)
    key(c.e, f + 14, location=a)
tt = label("時間類", .95, HARNESS, (-.7, -.8, .72), one.lift, "drw", plate=True)
show(tt, F("d7b", .6))
for i, c in enumerate(ten):
    c.face("ok", F("d8", .12) + i * 4)
key(one.lamp[0], F("d8", .5), scale=ONE)
key(one.lamp[0], F("d8", .5) + 6, scale=Z0)
key(one.lamp[1], F("d8", .5), scale=Z0)
key(one.lamp[1], F("d8", .5) + 6, scale=ONE)
sv = [label(t, 1.4, c, (0, -.1, 2.35), one.lift, "drw", plate=True) for t, c in (("0.62", BAD), ("0.62 → 0.12", OK))]
show(sv[0], F("d8", .3))
swap(sv[0], sv[1], F("d8", .66))
hide(sv[1], F("d9", .0))
for k in range(3):
    f = F("d9", .08 + .22 * k)
    for j in range(3):
        c = ten[k * 3 + j]
        a = (-1.25 + .278 * (k * 3 + j), .32 - .085 * (k * 3 + j), .5)
        key(c.e, f, location=a, scale=(.95,) * 3)
        key(c.e, f + 14, location=(a[0], a[1], 1.35))
        key(c.e, f + 26, scale=Z0)
t3 = label("選中 3 次", 1.25, TXT, (0, -.1, 2.35), one.lift, "drw", plate=True)
show(t3, F("d9", .1))
hide(t3, F("d9b", 0))
key(ten[9].e, F("d9", .8), scale=(.95,) * 3)
key(ten[9].e, F("d9", .86), scale=Z0)
key(rep.e, F("d9", .82), location=(0, .5, .48))
key(rep.e, F("d9b", .0), location=(0, -.35, 1.12))
show(rep_x, F("d9", .9))
ar = arm("arm", 3.1, .4)
ar.enter(F("d9", .72))
reach(ar, [(1, 0, 20), (F("d9b", 0), 40, 30), (F("d9b", .5), 100, 45), (F("d9b", 1), 60, 15)])
ar.exit(F("d10", 0))
key(rep.e, F("d10", .05), location=(0, -.35, 1.12))
key(rep.e, F("d10", .3), location=(0, -.75, 1.35))
pn = empty("Pin", (0, -.2, .95), rep.inner)
one.add(ball("PnB", .11, (0, 0, 0), mt(GOLD, .2, .3)), pn)
one.add(cyl("PnS", .02, .2, (0, .08, 0), mt("#C4D3D6", .2), rot=(rad(90), 0, 0), verts=12), pn)
key(pn, 1, scale=Z0)
key(pn, F("d10", .4), scale=Z0, location=(0, -1.0, 1.2))
key(pn, F("d10", .4) + 5, scale=ONE)
key(pn, F("d10", .4) + 14, location=(0, -.2, .95))
spin(rep.e, [(F("d10", .5), 0), (F("d10", .75), 14), (F("d10", 1), -10)])
# d11–d14 單題臂：75 格小抽屜
one.exit(F("d11", 0))
s2 = cabinet("s75", 0, 0, 15, 5, .36, .5, "#4E6F7A", light=False, d=.35)
s2.enter(F("d11", .05))
n75 = label("75", 1.8, TXT, (0, -.05, s2.zt + .45), s2.lift, "s75", plate=True)
show(n75, F("d11", .72))
wv = [(c, r) for c in range(15) for r in range(5)]
for i, (c, r) in enumerate(wv):
    if i % 2 == 0:
        s2.d[r][c].tug(F("d11", .25) + c * 5 + r * 3, .16, 22)
hide(n75, F("d12", 0))
D = s2.d[1][9]
key(D.e, F("d12", .1), location=D.home, scale=ONE)
key(D.e, F("d12", .22), location=(D.home[0], -1.0, D.home[2] - .25), scale=(2.7,) * 3)
cl = label("行事曆題", 1.2, TXT, (.5, -.3, s2.zt + .42), s2.lift, "s75", plate=True)
show(cl, F("d12", .24))
gk, rk = tick(D.e, "s75", (0, -.06, .1), .2), cross(D.e, "s75", (0, -.06, .1), .2)
key(rk, 1, scale=Z0)
show(gk, F("d12", .38), 1.5)
swap(gk, rk, F("d12", .78))
# d13 積灰：小便條＋灰塵；抽屜慢慢縮回去
hide(rk, F("d13", .44))                                          # 同一時間只留一個記號：✗ → 便利貼 ✓ → 掀開還是 ✗
note = empty("Note", (.0, -.1, .02), D.e)
s2.add(box("Nt", (.26, .015, .2), (0, 0, 0), ma("#E9C46A", .7), bev=0), note)
tick(note, "s75", (0, -.02, .0), .13, ma("#3E6B34", .7))
show(note, F("d13", .55), 1.3)
hide(note, F("d14", .4))
show(rk, F("d14", .48), 1.3)
key(D.e, F("d13", .1), scale=(2.7,) * 3)
for i in range(26):
    o = s2.add(ball("Dst", .022 + .012 * rnd.random(), (0, 0, 0), ma("#9A958A", .95)), D.e)
    x = rnd.uniform(-.15, .15)
    key(o, 1, scale=Z0)
    f = F("d13", .12) + i * 3
    key(o, f, scale=Z0, location=(x, rnd.uniform(-.1, .1), .34))
    key(o, f + 3, scale=ONE)
    key(o, f + 24, location=(x, rnd.uniform(-.12, .1), .235 + .012 * rnd.random()))
hide(cl, F("d14", 0))
r6, r52 = (label(t, 1.7, c, (.5, -.3, s2.zt + .45), s2.lift, "s75", plate=True) for t, c in (("6", OK), ("6 → 52", BAD)))
show(r6, F("d14", .06))
swap(r6, r52, F("d14", .5))
key(D.e, F("d14", .4), location=(D.home[0], -1.0, D.home[2] - .25), scale=(2.7,) * 3)
key(D.e, F("d14", .75), location=(s2.d[4][14].home[0] - .5, -1.0, s2.d[4][14].home[2] + .45), scale=(1.9,) * 3)
# d15–d16 症狀臂
s2.exit(F("d15", 0))
sy = cabinet("sy", 0, 0, 7, 5, .62, .52, "#6B58A8", title="症狀", tc=PATTERN, d=.45, tsize=1.4)
sy.enter(F("d15", .1))
for i in range(35):
    sy.d[i // 7][i % 7].light("red" if i % 3 else "green")
    if i % 2:
        sy.d[i // 7][i % 7].tug(F("d15", .45) + (i % 7) * 5, .2, 24)
sy.exit(F("d15b", 0))
p8 = Prop("p8", 0, 0, 3.6)
plinth(p8, 3.0, 1.6, .35, PATTERN)
p8.add(box("P8B", (2.7, 1.1, 1.5), (0, .3, 1.12), steel(), bev=.05))
fr = empty("P8F", (0, -.3, 1.12), p8.lift)
p8.add(box("P8Fr", (2.5, .1, 1.3), (0, 0, 0), cached(brushed, "#6B58A8", .4), bev=.05), fr)
for a, b in (((-1.25, 0), (.07, 1.3)), ((1.25, 0), (.07, 1.3)), ((0, .65), (2.5, .07)), ((0, -.65), (2.5, .07))):
    p8.add(box("Au", (b[0], .14, b[1]), (a[0], -.01, a[1]), mt(GOLD, .2, .25), bev=.02), fr)
label("P8", 2.0, GOLD, (-.72, -.08, .1), fr, "p8")
for i in range(4):                                               # 沒列完整的清單：第 3、4 項是空的
    z = .4 - i * .25
    p8.add(cyl("Bl", .05, .03, (.1, -.07, z), gl(PATTERN if i < 2 else BAD, 1.6), rot=(rad(90), 0, 0), verts=20), fr)
    if i < 2:
        p8.add(box("Li", (.75, .02, .07), (.62, -.07, z), gl(TXT, .8), bev=0), fr)
    else:
        for k in range(4):
            q = p8.add(box("Ld", (.1, .02, .03), (.3 + k * .2, -.07, z), gl(BAD, 1.4), bev=0), fr)
            for t in (.5, .7, .9):
                pulse(q, F("d15b", t), 1.5)
p8.enter(F("d15b", .05))
key(fr, F("d16", .04), location=(0, -.3, 1.12))
key(fr, F("d16", .14), location=(0, -1.0, 1.12))
four = [Card(p8.lift, "p8", (0, 0, 0), .95, "bad", edge=PATTERN) for _ in range(4)]
for i, c in enumerate(four):
    f = F("d16", .14) + i * 7
    key(c.e, 1, scale=Z0)
    key(c.e, f, scale=Z0, location=(-1.2 + i * .8, -.2, 1.95))
    key(c.e, f + 6, scale=(.95,) * 3)
    key(c.e, f + 16, location=(-1.2 + i * .8, -.2, 1.95), rotation_euler=(0, rad(-9 + 6 * i), 0))
q4 = label("4 題", 1.3, PATTERN, (0, -.2, 3.25), p8.lift, "p8", plate=True)
show(q4, F("d16", .36))
p8.exit(F("d16", .56))
sy.enter(F("d16", .62))
n35 = label("35", 1.7, PATTERN, (1.3, .05, sy.zt + .42), sy.lift, "sy", plate=True)
show(n35, F("d16", .8))
sy.exit(F("d17", 0))
# d17–d18 回信題回來了：Hook 只認單行
hk = Prop("hk", 0, 0, 3.6)
plinth(hk, 4.6, 1.5, .35, HARNESS)
hk.enter(F("d17", .05))
let = empty("Let", (-.9, -.1, .4), hk.lift)
hk.add(box("LP", (1.7, .05, 2.0), (0, 0, 1.0), ma("#E9DCC0", .6), bev=.02), let)
hk.add(box("LH", (1.7, .06, .22), (0, -.005, 1.89), ma("#C98B5A", .6), bev=.02), let)
one_l = lines(let, "hk", 1.3, 1.45, 1.45, 1, short_last=False)
more = lines(let, "hk", 1.3, 1.45, .55, 6)
for o in more:
    key(o, 1, scale=Z0)
gate = empty("Gate", (.95, -.1, .4), hk.lift)                    # Hook：藍色夾鉗＋燈
bl = mt(HARNESS, .3, .25)
up = empty("Up", (0, 0, 1.62), gate)
dn = empty("Dn", (0, 0, 1.28), gate)
for e_ in (up, dn):
    hk.add(box("Jw", (1.0, .3, .12), (-.35, 0, 0), bl, bev=.03), e_)
hk.add(box("Spn", (.16, .3, 2.0), (.2, .02, 1.0), bl, bev=.04), gate)
gl_ = lamp(gate, "hk", (.2, -.2, 2.12), .13)
for o in gl_:
    key(o, 1, scale=Z0)
hkt = label("Hook", 1.35, HARNESS, (.55, -.1, 2.75), gate, "hk", plate=True)
show(hkt, F("d17", .6))
show(gl_[1], F("d17", .82))
rx, ro = cross(let, "hk", (-.55, -.08, 2.28), .4), tick(let, "hk", (-.55, -.08, 2.28), .4)
key(ro, 1, scale=Z0)
key(rx, 1, scale=ONE)
hide(gl_[1], F("d18", .0))
hide(one_l[0], F("d18", .02), 4)
for i, o in enumerate(more):
    show(o, F("d18", .04) + i * 5, 1.0)
pulse(rx, F("d18", .32), 1.4)
f = F("d18", .66)
key(up, f, location=(0, 0, 1.62))
key(up, f + 14, location=(0, 0, 1.68))
key(dn, f, location=(0, 0, 1.28))
key(dn, f + 14, location=(0, 0, .35))
show(gl_[1], f + 16)
swap(rx, ro, F("d18", .84))
# d19–d20 三根柱子：每輪抽到的那批裡，還有題沒修好的比例（只標差距）
hk.exit(F("d19", 0))
ch = Prop("ch", 0, 0, 4.6)
ch.add(box("ChB", (6.4, 1.5, .5), (0, 0, .25), steel(), bev=.05, segs=4))
ch.add(box("ChG", (6.2, .02, .03), (0, -.76, .035), gl(PATTERN, 2.5), bev=0))
ch.enter(F("d19", .03))
K, H0 = .062, 3.0
hs = [H0 - 16.5 * K, H0, H0 - 35.3 * K]
cc = [HARNESS, PATTERN, MUTED]
for i, (x, nme) in enumerate(((-2.1, "類別"), (0, "症狀"), (2.1, "單題"))):
    label(nme, 1.0, cc[i], (x, -.78, .31), ch.lift, "ch")
    e_ = pillar(ch, x, .01, cc[i], .95, base=.5)
    grow(e_, F("d19", .3) + i * 8, F("d19", .8) + i * 8, hs[i])
for i, (x, t, fr_) in enumerate(((-2.1, "+16.5", .3), (2.1, "+35.3", .75))):
    h = hs[0 if i == 0 else 2]
    ln = ch.add(box("Gap", (.05, .05, H0 - h), (x, -.2, .5 + (H0 + h) / 2), gl(GOLD, 2.0), bev=0))
    top = ch.add(box("GapT", (1.55, .05, .05), (x * .62, -.2, .5 + H0), gl(GOLD, 2.0), bev=0))
    show(ln, F("d20", fr_), 1.0)
    show(top, F("d20", fr_), 1.0)
    g_ = label(t, 1.35, GOLD, (x + (-.1 if i == 0 else .1), -.36, .5 + H0 + .34 if i == 0 else .5 + (H0 + h) / 2), ch.lift, "ch", plate=True)
    show(g_, F("d20", fr_) + 5)

for s_, az, el in (("d1", -20, 7), ("d2", 12, 5), ("d3", -10, 9), ("d4", 14, 9), ("d4b", -10, 7), ("d5", -22, 18), ("d6", 14, 8), ("d7", -16, 17), ("d7b", 12, 20),
                   ("d8", -8, 12), ("d9", 14, 16), ("d9b", -12, 10), ("d10", 8, 8), ("d11", -24, 9), ("d12", 12, 6), ("d13", 20, 8), ("d14", -8, 7), ("d15", 18, 10),
                   ("d15b", -14, 6), ("d16", 10, 9), ("d17", -14, 7), ("d18", 10, 6), ("d19", -16, 10), ("d20", 6, 6)):
    cam(s_, .15, az, el)
    cam(s_, .95, az * .35, el + 1)
st.finish()
