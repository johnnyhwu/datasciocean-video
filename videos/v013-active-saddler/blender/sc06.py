"""sc06 真修好還是運氣好（e1–s1b）：過關率會騙人 → 小調拿放大鏡讀證據 → 四個儀表 → 丟進溫度 0.15 的輪盤。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc06", "teal")
F, cam = st.F, st.cam

# e1–e2 一整面症狀抽屜，小調抓頭；只看過了沒
cb = cabinet("cab", -1.1, .3, 7, 3, .66, .74, "#6B58A8", tc=PATTERN)
bt = bot("bot", 2.6, -.2)
cb.enter(F("e1", 0, -4))
bt.enter(F("e1", .12))
for r in range(3):
    for c in range(7):
        cb.d[r][c].light("off")
wave(bt, [(F("e1", .3), 35), (F("e1", .42), -35), (F("e1", .5), -20), (F("e1", .58), -35), (F("e1", .66), -20), (F("e1", .85), -35), (F("e2", .1), 40)])
look(bt, [(1, 0), (F("e1", .45), -50), (F("e1", .7), -20), (F("e1", .95), -55), (F("e2", .5), -40)])
for i in range(7):
    cb.d[i % 3][(i * 3) % 7].tug(F("e1", .3) + i * 12, .25, 24)
tq = label("過了沒", 1.4, TXT, (0, .05, cb.zt + .42), cb.lift, "cab", plate=True)
show(tq, F("e2", .12))
for r in range(3):
    for c in range(7):
        cb.d[r][c].light("green" if (r + c) % 2 else "red", F("e2", .2) + c * 3 + r * 2)
for k, c in enumerate((1, 3, 5)):                                # 綠的往下排、紅的往上排
    a, b = cb.d[0][c], cb.d[2][c - 1]
    for d, o in ((a, b), (b, a)):
        f = F("e2", .5) + k * 14
        (x0, y0, z0), (x1, y1, z1) = d.home, o.home
        lift = -.35 if d is a else -.7
        key(d.e, f, location=d.home)
        key(d.e, f + 8, location=(x0, lift, z0))
        key(d.e, f + 24, location=(x1, lift, z1))
        key(d.e, f + 32, location=(x1, y1, z1))
# e3 猜對一題
cb.exit(F("e3", 0))
bt.exit(F("e3", 0))
ex = board("exam", -1.2, 0, 2.2, 2.7, "#E4D6B8", MUTED, z0=.45)
ex.enter(F("e3", .06))
lines(ex.c, "exam", 1.7, .85, -.9, 7)
big = tick(ex.c, "exam", (.35, -.1, .0), 1.5)
show(big, F("e3", .3), 1.3)
dp = Prop("dice", 1.6, -.3, 2.4)
plinth(dp, 1.6, 1.4, .4, GOLD)
dd = dice(dp.lift, "dice", (0, 0, .95), .85)
dp.enter(F("e3", .12))
for i, (z, a, b, c) in enumerate(((2.0, 0, 0, 0), (.85, 200, 120, 60), (1.5, 420, 260, 150), (.85, 540, 360, 200), (1.1, 620, 360, 230), (.84, 720, 360, 250))):
    key(dd, F("e3", .3) + i * 17, location=(0, 0, z), rotation_euler=(rad(a), rad(b), rad(c)))
# e4 過關了，但背面沒有補丁
ex.exit(F("e4", 0))
dp.exit(F("e4", 0))
cp = Prop("ok4", -.9, 0, 3.0)
plinth(cp, 1.9, 1.4, .4, OK)
bc = Card(cp.lift, "ok4", (0, 0, .42), 2.1, "ok", edge=OK)
cp.enter(F("e4", .03))
bm = bot("mag", 1.6, -.1, tool="mag", side=-1)
bm.enter(F("e4", .1))
wave(bm, [(1, -48), (F("e4", .3), -48), (F("e4", .45), -48), (F("e4", .95), -40)])
look(bm, [(1, 0), (F("e4", .4), -50), (F("e4", 1), -45)])
dsh = dashed(bc.inner, "ok4", (0, .05, .47), .5)
key(dsh, 1, scale=Z0)
f = F("e4", .56)
key(bc.inner, f, rotation_euler=(0, 0, 0))
key(bc.inner, f + 24, rotation_euler=(0, 0, rad(180)))
show(dsh, f + 12)
n1 = label("沒補丁", 1.35, BAD, (0, -.1, 2.75), cp.lift, "ok4", plate=True)
show(n1, F("e4", .74))
# e5–e5b 補丁被撤回
cp.exit(F("e5", 0))
bm.exit(F("e5", 0))
hr = harness("har", 0, 0)
hr.enter(F("e5", .04))
pt = patch(hr.shell, "har", hr.slots[3], 1.3)
show(pt, F("e5", .2), 1.4)
ar = arm("arm", 2.5, .3)
ar.enter(F("e5", .06))
reach(ar, [(1, -30, 20), (F("e5", .12), -30, 20), (F("e5", .24), -78, 70), (F("e5", .34), -60, 40), (F("e5", .55), -78, 70), (F("e5", .7), 10, 60), (F("e5b", 1), 0, 20)])
f = F("e5", .58)
key(pt, f, location=(0, 0, 0), rotation_euler=(0, 0, 0), scale=ONE)
key(pt, f + 14, location=(.75, -.35, .4), rotation_euler=(0, rad(50), 0))
key(pt, f + 30, location=(1.0, -.5, -1.25), rotation_euler=(0, rad(150), 0), scale=ONE)
key(pt, f + 40, scale=Z0)
n2 = label("被撤回", 1.35, BAD, (0, -.1, 2.95), hr.lift, "har", plate=True)
show(n2, F("e5", .74))
hide(n2, F("e6", 0, -8))
gap = dashed(hr.shell, "har", hr.slots[3], .6)
show(gap, F("e5b", .1))
pulse(gap, F("e5b", .5), 1.3)
okc = Prop("okc", -2.4, -.2, 2.0)
plinth(okc, 1.4, 1.2, .35, OK)
Card(okc.lift, "okc", (0, 0, .36), 1.3, "ok", edge=OK)
okc.enter(F("e5b", .05))
# e6–e6b 小調舉起放大鏡：先看懂 Harness 改了什麼
ar.exit(F("e6", 0))
okc.exit(F("e6", 0))
hr.exit(F("e6", 0))
b2 = bot("mag2", 0, -.2, tool="mag", side=0)
b2.enter(F("e6", .03))
wave(b2, [(1, 70), (F("e6", .3), 70), (F("e6", .5), 48), (F("e6", .7), 40), (F("e6", 1), 50), (F("e6b", .25), -62), (F("e6b", .5), -50), (F("e6b", .75), 62), (F("e6b", 1), 50)])
look(b2, [(F("e6", .3), 0), (F("e6", .5), 25), (F("e6", 1), 0), (F("e6b", .25), -50), (F("e6b", .55), -50), (F("e6b", .75), 50), (F("e6b", 1), 50)])
h2 = harness("har2", -2.6, .1)
patch(h2.shell, "har2", h2.slots[1], 1.4)
lg = scroll("log", 2.5, 0, rows=9, w=1.8, colors=[MUTED, HARNESS, MUTED, BAD, MUTED, OK])
h2.enter(F("e6", .8))
lg.enter(F("e6", .9))
for i, (a, b) in enumerate(lg.rows):
    pulse(a, F("e6b", .7) + i * 4, 1.2)
# e7–e9 四個儀表
for p in (b2, h2, lg):
    p.exit(F("e7", .0))
G = [gauge(f"g{i}", (-3.0, -1.0, 1.0, 3.0)[i], 0, t, minus=i == 3) for i, t in enumerate(("嚴重度", "可修", "廣度", "風險"))]
for i, g in enumerate(G):
    g.enter(F("e7", .06) + i * 9)
    v = (.88, .74, .8, .3)[i]
    f = F(("e8", "e8", "e9", "e9")[i], (.12, .6, .12, .62)[i])
    needle(g, [(F("e7", .6) + i * 6, 0), (F("e7", .7) + i * 6, .18), (F("e7", .82) + i * 6, 0), (f, 0), (f + 16, v + .08), (f + 26, v - .04), (f + 36, v), (F("e9", 1), v)])
    show(g.title, f - 4)
mn = G[3].add(box("Minus", (.5, .06, .12), (0, -.2, .82), gl(BAD, 2.2), bev=.02))
show(mn, F("e9", .8), 1.4)
# e10–e11b P8 連三次剛好過關
for g in G:
    g.exit(F("e10", 0))
p8 = p8box("p8", -1.3, 0)
p8.enter(F("e10", .05))
h3 = harness("har3", 2.3, .2)
h3.enter(F("e10", .1))
g3 = dashed(h3.shell, "har3", h3.slots[0], .6)
three = [Card(p8.lift, "p8", (0, 0, 0), .95, "ok", edge=OK) for _ in range(3)]
dcs = []
for i, c in enumerate(three):
    f = F("e10", .3 + .2 * i)
    p8.tug(f)
    key(c.e, 1, scale=Z0)
    key(c.e, f + 8, scale=Z0, location=(-.9 + i * .9, -.3, 1.1))
    key(c.e, f + 14, scale=(.95,) * 3)
    key(c.e, f + 24, location=(-.9 + i * .9, -.1, 1.98))
    d_ = dice(p8.lift, "p8", (-.9 + i * .9, -.1, 2.42), .62)
    key(d_, 1, scale=Z0)
    dcs.append(d_)
h3.exit(F("e11", 0))
b3 = bot("mag3", 1.75, -.3, tool="mag", side=-1)
b3.enter(F("e11", .06))
wave(b3, [(1, -36), (F("e11", .3), -36), (F("e11", .5), -36), (F("e11", .75), -52), (F("e11", 1), -36), (F("e11b", .5), -45), (F("e11b", 1), -20)])
look(b3, [(1, 0), (F("e11", .4), -45), (F("e11b", 1), -40)])
for i, (c, d_) in enumerate(zip(three, dcs)):
    f = F("e11b", .1) + i * 9
    key(c.e, f, scale=(.95,) * 3)
    key(c.e, f + 6, scale=Z0)
    key(d_, f + 3, scale=Z0, rotation_euler=(0, 0, 0))
    key(d_, f + 10, scale=ONE)
    key(d_, f + 60, rotation_euler=(rad(360), rad(180), rad(40)))
# e12 分數停在高位；P8 又在更多題目上冒出來
b3.exit(F("e12", 0))
mini = []
for i in range(4):
    g = gauge(f"m{i}", 1.35 + (i % 2) * 1.35, .5 + (i // 2) * .0, "", z=1.0 + (1 - i // 2) * 1.45, r=.6)
    g.enter(F("e12", .04) + i * 4)
    v = (.88, .74, .8, .3)[i]
    needle(g, [(1, v), (F("e12", .3), v), (F("e12", .4), v - .06), (F("e12", .5), v)])
    mini.append(g)
for i, d_ in enumerate(dcs):
    key(d_, F("e12", .28) + i * 4, scale=ONE)
    key(d_, F("e12", .33) + i * 4, scale=Z0)
bad = [Card(p8.lift, "p8", (0, 0, 0), .85, "bad", edge=PATTERN) for _ in range(4)]
p8.tug(F("e12", .36))
for i, c in enumerate(bad):
    f = F("e12", .42) + i * 9
    key(c.e, 1, scale=Z0)
    key(c.e, f, scale=Z0, location=(-1.0 + i * .68, -.3, 1.2))
    key(c.e, f + 6, scale=(.85,) * 3)
    key(c.e, f + 16, location=(-1.0 + i * .68, -.1, 1.98))
p8.tug(F("e12", .8))
# e13 補丁被接受，準確率往上
for p in [p8] + mini:
    p.exit(F("e13", 0))
h4 = harness("har4", -1.6, .1)
h4.enter(F("e13", .03))
a4 = arm("arm4", .7, .5)
a4.enter(F("e13", .06))
reach(a4, [(1, -30, 20), (F("e13", .14), -30, 20), (F("e13", .22), -78, 70), (F("e13", .34), -78, 58), (F("e13", .4), -78, 70), (F("e13", .5), -20, 15)])
show(patch(h4.shell, "har4", h4.slots[3], 1.4), F("e13", .24), 1.5)
ru = Prop("ruler", 2.8, -.1, 4.2)
plinth(ru, 1.7, 1.2, .4, OK)
ru.enter(F("e13", .42))
for sx in (-.42, .42):
    ru.add(box("RuP", (.07, .12, 2.9), (sx, 0, 1.85), mt("#C4D3D6", .25), bev=.02))
for i in range(9):
    ru.add(box("RuT", (.16, .03, .025), (.3, -.08, .6 + i * .31), mt("#8FA3A8", .3), bev=0))
pl = pillar(ru, 0, 1.5, OK, .5, base=.4)
grow(pl, F("e13", .66), F("e13", .86), 2.15)
v1 = label("61.5%", 1.3, MUTED, (0, -.2, 3.62), ru.lift, "ruler", plate=True)
v2 = label("61.5% → 63.1%", 1.15, OK, (-.2, -.2, 3.62), ru.lift, "ruler", plate=True)
show(v1, F("e13", .52))
swap(v1, v2, F("e13", .78))
# e14 那到底怎麼挑？
for p in (h4, a4, ru):
    p.exit(F("e14", 0))
base = (.80, .62, .55, .42, .35)
COL = [PRIORITY, HARNESS, GOLD, COST, PATTERN]
w0 = Wheel("wh0", -.9, .2, 2.0, 1.55, COL, lambda f: (1, 1, 1, 1, 1))
w0.p.enter(F("e14", .04))
plumb(F("e14", .3), F("e14", 1, -16), x=2.2, z=1.75, nod=[(F("e14", .6), 0), (F("e14", .72), -35), (F("e14", .9), -30)])
# s1 四個分數平均起來，丟進溫度 0.15
w0.p.exit(F("s1", 0))
m2 = []
for i in range(4):
    g = gauge(f"n{i}", -3.3 + (i % 2) * 1.35, .1, "", z=1.0 + (1 - i // 2) * 1.45, r=.6)
    g.enter(F("s1", .02) + i * 3)
    needle(g, [(1, (.88, .74, .8, .3)[i])])
    m2.append(g)
th = thermo("th", 1.9, 0, 2.3)
th.enter(F("s1", .06))
lf = lerp_at([(F("s1", .6), 1.9), (F("s1", .85), .55), (F("s1y", .1), .55), (F("s1y", .12), .55)])
key(th.fill, 1, scale=(1, 1, 1.9))
key(th.fill, F("s1", .62), scale=(1, 1, 1.9))
key(th.fill, F("s1", .9), scale=(1, 1, .5))
key(th.fill, F("s1x", .1), scale=(1, 1, .5))
key(th.fill, F("s1x", .4), scale=(1, 1, 1.9))
key(th.fill, F("s1y", .2), scale=(1, 1, 1.9))
key(th.fill, F("s1y", .8), scale=(1, 1, .3))
tt = label("溫度 0.15", 1.3, TXT, (0, -.1, 3.35), th.lift, "th", plate=True)
show(tt, F("s1", .84))
hide(tt, F("s1x", 0))
cup = Prop("cup", -.3, -.2, 2.0)
cup.add(cyl("Cu", .4, .12, (0, 0, .06), steel(), bev=.03))
cup.add(cyl("CuP", .06, 1.0, (0, 0, .55), mt("#C4D3D6", .25), verts=20))
cup.add(torus(.36, .05, (0, 0, 1.08), mt(GOLD, .2, .2)))
cup.enter(F("s1", .04))
for i in range(4):
    o = cup.add(ball("Sc", .13, (0, 0, 0), mt(BAD if i == 3 else PRIORITY, .25, .5)))
    src = (-3.0 + (i % 2) * 1.35, -.2, 1.0 + (1 - i // 2) * 1.45)
    f = F("s1", .2) + i * 6
    key(o, 1, scale=Z0)
    key(o, f, scale=Z0, location=src)
    key(o, f + 5, scale=ONE)
    key(o, f + 14, location=((src[0]) / 2, -.2, 2.9))
    key(o, f + 24, location=(0, 0, 1.12), scale=ONE)
    key(o, f + 28, scale=Z0)
av = cup.add(ball("Av", .24, (0, 0, 1.2), mt(PRIORITY, .2, .6)))
show(av, F("s1", .5), 1.3)
key(av, F("s1", .6), location=(0, 0, 1.2), scale=ONE)
key(av, F("s1", .6) + 10, location=(1.1, .1, 3.3))
key(av, F("s1", .6) + 20, location=(2.2, .2, 2.7), scale=ONE)
key(av, F("s1", .6) + 25, scale=Z0)
# s1x–s1y 輪盤：分數越高格子越大；溫度越低，大格被撐得越大
for p in m2 + [cup]:
    p.exit(F("s1x", 0))


def shares(T0):
    g = lerp_at(T0)
    return lambda f: [math.exp((b - .8) / g(f)) for b in base]


w1 = Wheel("wh1", -1.6, .1, 2.05, 1.65, COL, shares([(F("s1x", .1), 60.0), (F("s1x", .6), .8), (F("s1y", .2), .8), (F("s1y", .8), .15)]), start=90)
w1.p.enter(F("s1x", .04))
# s1b 臂 X 0.80、臂 Y 0.35
w1.p.exit(F("s1b", 0))
th.exit(F("s1b", 0))
xy = Prop("xy", 0, 0, 4.4)
plinth(xy, 4.2, 1.5, .4, PRIORITY)
xy.enter(F("s1b", .04))
for x, h, c, t, fr_ in ((-1.0, 2.4, PRIORITY, "X 0.80", .35), (1.0, 1.05, PATTERN, "Y 0.35", .62)):
    e = pillar(xy, x, .01, c, 1.0, base=.4)
    grow(e, F("s1b", fr_ - .12), F("s1b", fr_ + .05), h)
    show(label(t, 1.45, c, (x, -.1, .4 + h + .4), xy.lift, "xy", plate=True), F("s1b", fr_))

for s_, az, el in (("e1", -16, 8), ("e2", 12, 7), ("e3", -18, 9), ("e4", 14, 6), ("e5", -14, 9), ("e5b", 10, 7), ("e6", -24, 4), ("e6b", 8, 8), ("e7", -18, 10), ("e8", 8, 5),
                   ("e9", 18, 7), ("e10", -14, 9), ("e11", 12, 7), ("e11b", -8, 9), ("e12", 14, 10), ("e13", -12, 8), ("e14", 16, 5), ("s1", -10, 9), ("s1x", 16, 6), ("s1y", 4, 5), ("s1b", -16, 9)):
    cam(s_, .15, az, el)
    cam(s_, .95, az * .3, el + 1)
st.finish()
