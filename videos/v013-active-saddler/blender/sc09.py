"""sc09 修舊傷還是探新雷（f1–f14b）：鐵道轉轍器 → 讀狀態的控制器 → 兩座秤 → 再跑一輪抓退步。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc09", "blue", center=1.3)
F, cam = st.F, st.cam

# ---- 岔路：主線從鏡頭前進來，左軌往抽屜、右軌往霧 ----
STEM = [(0, -3.0), (0, -1.0)]
LB = [(0, -1.0), (-.55, -.1), (-2.0, .8), (-3.9, 1.2)]
RB = [(0, -1.0), (.55, -.1), (2.0, .8), (3.9, 1.2)]
tk = Prop("track", 0, 0, .8)
rail(tk, STEM)
rail(tk, LB)
rail(tk, RB)
cab = cabinet("cab", -4.3, 1.8, 4, 3, .6, .6, "#6B58A8", tc=PATTERN)
tl = label("修舊傷", 1.3, PATTERN, (0, 0, cab.zt + .4), cab.lift, "cab", plate=True)
fog = Prop("fog", 4.3, 1.9, 3.4)
plinth(fog, 2.6, 1.3, .35, MUTED)
envs = [envelope(fog.lift, "fog", (x, .1 - .1 * i, z), 1.15, "#AFC4C6") for i, (x, z) in enumerate(((-.6, .8), (.35, .95), (-.1, 1.55)))]
cl = [cloud(fog.lift, "fog", (dx, -.35, z), 1.0, s) for dx, z, s in ((-.65, .3, 2), (.65, .4, 3), (0, 1.05, 4))]
tr_ = label("探新雷", 1.3, TXT, (0, 0, 2.55), fog.lift, "fog", plate=True)
for i in range(12):
    cab.d[i // 4][i % 4].light("red" if i % 3 else "off")
tk.enter(F("f1", 0, -4))
cab.enter(F("f1", .12))
hidden(tl), hidden(tr_)
show(tl, F("f1", .6))
fog.enter(F("f1b", .02))
show(tr_, F("f1b", .45))
for e in cl:
    x, y, z = e.location
    for k in range(12):
        key(e, F("f1b", 0) + k * 110, location=(x + (.12 if k % 2 else -.12), y, z))
# 左軌旁的燈：已知還沒修好的毛病
poles = Prop("lamps", 0, 0, 1.2)
L = []
for i in range(8):
    u = i / 7
    x, y = -.95 - 2.0 * u, .95 + .35 * u - (0 if i % 2 else 0)
    x, y = -1.0 - 1.75 * u, -.5 + .5 * u
    poles.add(cyl("Po", .03, .62, (x, y, .31), mt("#8FA3A8", .3), verts=12))
    L.append(lamp(poles.lift, "lamps", (x, y, .74), .12))
    key(L[-1][0], 1, scale=Z0)
    key(L[-1][1], 1, scale=Z0)
state = [None] * 8


def lights(f, reds, greens=0, gap=2):
    """前 reds 盞紅、接著 greens 盞綠、其餘熄滅。"""
    for i, (r, g) in enumerate(L):
        want = "r" if i < reds else ("g" if i < reds + greens else None)
        if want == state[i]:
            continue
        ff = f + i * gap
        for o, k in ((r, "r"), (g, "g")):
            if state[i] == k:
                key(o, ff, scale=ONE)
                key(o, ff + 5, scale=Z0)
            if want == k:
                key(o, ff, scale=Z0)
                key(o, ff + 6, scale=ONE)
        state[i] = want


lv = lever("lever", 1.05, -2.5)
lv.root.scale = (.72,) * 3
lv.enter(F("f2", .02))
TN = []


def go(f, side, dur=62):
    """一班車：從主線開到左或右軌底，再沉下去。"""
    t = train(f"train{len(TN)}")
    t.root.scale = (.8,) * 3
    TN.append(t)
    key(t.lift, 1, scale=Z0, location=(0, 0, 0))
    key(t.lift, f - 1, scale=Z0)
    key(t.lift, f + 6, scale=ONE)
    pts = [(0, -2.6), (0, -1.0)] + (LB if side < 0 else RB)[1:]
    pts[-1] = (pts[-1][0] * .84, pts[-1][1] * .93)
    d = [0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    ride(t, [(f + 4 + dur * q / d[-1], x, y) for q, (x, y) in zip(d, pts)])
    key(t.lift, f + dur + 16, scale=ONE)
    key(t.lift, f + dur + 24, scale=Z0)
    return f + dur


TH_ = []


def throw(f, a):
    prev = TH_[-1] if TH_ else 0
    lv.throw([(f - 6, prev), (f + 4, a * 1.12), (f + 9, a)])
    TH_.append(a)


# f2 寫死：每 5 輪
ct = counter("ctr", 2.15, -2.8, z=.9)
ct.enter(F("f2", .04))
nums = [label(str(i), 2.0, COST, (0, -.1, ct.z), ct.lift, "ctr") for i in range(1, 6)]


def count(f0, step, upto=5, first=1):
    for i in range(first, upto + 1):
        show(nums[i - 1], f0 + (i - first) * step)
        if i < upto:
            hide(nums[i - 1], f0 + (i - first + 1) * step - 4, 4)


lv.throw([(1, -28)])
TH_.append(-28)
count(F("f2", .2), 14)
throw(F("f2", .2) + 60, 28)
t5 = label("每 5 輪", 1.05, COST, (1.3, -.1, ct.z), ct.lift, "ctr", plate=True)
show(t5, F("f2", .72))
# f3 同一列車，扳左、扳右
ct.exit(F("f3", 0))
hide(nums[4], F("f3", .3))
throw(F("f3", .12), -28)
go(F("f3", .16), -1, 74)
throw(F("f3", .56), 28)
go(F("f3", .6), 1, 74)
# f4 左邊還堵著，第 5 班照樣被扳走
poles.enter(F("f4", 0))
ct.enter(F("f4", .02))
lights(F("f4", .08), 6)
throw(F("f4", .1), -28)
count(F("f4", .18), 14)
throw(F("f4", .18) + 60, 28)
go(F("f4", .52), 1)
for i in range(6):
    pulse(L[i][0], F("f4", .66) + i * 3, 1.5)
# f5 換成看狀態的小調
ct.exit(F("f5", 0))
bt = bot("bot", 2.45, -2.5, side=-1)
bt.root.scale = (.72,) * 3
bt.enter(F("f5", .08))
wave(bt, [(1, 30), (F("f5", .3), 30), (F("f5", .42), -62), (F("f5", .95), -62)])
look(bt, [(1, 0), (F("f5", .3), -65), (F("f5", .6), -65), (F("f5", .8), -30), (F("f6", .3), -60), (F("f6", .7), 50), (F("f6b", .5), 0)])
for i in range(6):
    pulse(L[i][0], F("f5", .32) + i * 6, 1.5)
throw(F("f5", .55), -28)
go(F("f5", .6), -1)
# f6 修得差不多了 → 出去探
lights(F("f6", .08), 0, 6, 6)
wave(bt, [(F("f6", .4), -62), (F("f6", .5), -30), (F("f6", .7), -62)])
throw(F("f6", .5), 28)
go(F("f6", .54), 1)
x, y, z = cl[1].location
key(cl[1], F("f6", .75), scale=ONE)
key(cl[1], F("f6", 1), scale=(.45,) * 3)
# f6b 不給公式
bd = board("fx", 0, 2.6, 1.9, 1.3, "#E4D6B8", GOLD, z0=.7)
bd.enter(F("f6b", .04))
fm = lines(bd.c, "fx", 1.2, .22, -.22, 3, c="#3E5A60")
sx_ = bd.add(bar2((-.7, -.06, -.3), (.7, -.06, .32), .07, .03, gl(BAD, 1.8)), bd.c)
show(sx_, F("f6b", .35), 1.0)
for o in fm + [sx_]:
    hide(o, F("f6b", .6))
qm = qmark(bd.c, "fx", (0, -.08, .04), .85, GOLD)
show(qm, F("f6b", .66), 1.3)
bd.exit(F("f7", 0))


def rnd_(sid, frac, t, off=None):
    s_ = sign(t, 1.9, TXT, (0, 2.4, 2.0), "rnd")
    show(s_, F(sid, frac))
    if off:
        hide(s_, off)
    return s_


rnd_("f7", .1, "第 2 輪", F("f8", 0, -4))
lights(F("f7", .22), 2, 0, 3)
throw(F("f7", .66), 28)
go(F("f7", .7), 1)
rnd_("f8", .05, "第 7 輪", F("f8", .5))
lights(F("f8", .1), 8, 0, 3)
throw(F("f8", .22), -28)
go(F("f8", .25), -1, 50)
rnd_("f8", .56, "第 24 輪", F("f9", 0, -4))
lights(F("f8", .6), 1, 0, 3)
throw(F("f8", .74), 28)
go(F("f8", .78), 1, 50)
rnd_("f9", .06, "第 30 輪", F("f9b", 0, -4))
lights(F("f9", .3), 2, 0, 3)
pulse(L[1][0], F("f9", .3) + 14, 2.0)
pulse(L[1][0], F("f9", .3) + 30, 2.0)
throw(F("f9", .58), -28)
go(F("f9", .62), -1, 50)
for i in range(6):
    lights(F("f9b", .08 + .1 * i), min(8, 3 + i), 0, 0)
throw(F("f9b", .5), -40)
go(F("f9b", .5), -1, 56)
wave(bt, [(F("f7", .5), -62), (F("f9b", .4), -62), (F("f9b", .55), -45), (F("f9b", .8), -62)])
# ---- f10–f11b 兩座秤 ----
for p in (tk, cab, fog, poles, lv, bt):
    p.exit(F("f10", 0))
S1 = balance("s1", -2.35, 0, h=2.4, w=1.15)
S1.enter(F("f10", .05))
b2 = bot("bot2", -4.95, .1)
b2.root.scale = (.75,) * 3
b2.enter(F("f10", .1))
wave(b2, [(1, 40), (F("f10", .4), 40), (F("f10", .55), 65), (F("f10b", .4), 65), (F("f10b", .6), 10)])
look(b2, [(1, 0), (F("f10", .3), 60)])


def load(S_, pan, n, f, name, gap=6):
    for i in range(n):
        o = S_.add(ball("Rb", .15, (0, 0, 0), mt(BAD, .3, .5)), pan)
        a = math.tau * i / max(3, n)
        r = .3 if n > 1 else 0
        z = -.93 + (.24 if i >= 5 else 0)
        rr = r if i < 5 else .1
        key(o, 1, scale=Z0)
        key(o, f + i * gap, scale=Z0, location=(rr * math.cos(a), rr * math.sin(a), z + .9))
        key(o, f + i * gap + 5, scale=ONE)
        key(o, f + i * gap + 13, location=(rr * math.cos(a), rr * math.sin(a), z))


load(S1, S1.L, 6, F("f10", .35), "s1")
load(S1, S1.R, 3, F("f10", .6), "s1")
S1.tilt([(1, 0), (F("f10", .4), 0), (F("f10", .62), 12), (F("f10", .95), 8), (F("f10b", .3), 8), (F("f10b", .5), 17), (F("f10b", .7), 14)])
label("修", 1.3, PATTERN, (-1.25, -.4, .3), S1.lift, "s1", plate=True)
label("探", 1.3, TXT, (1.25, -.4, .3), S1.lift, "s1", plate=True)
x2 = label("2.0×", 1.8, GOLD, (0, -.1, 3.25), S1.lift, "s1", plate=True)
show(x2, F("f10b", .45), 1.3)
b2.exit(F("f11", 0))
S2 = balance("s2", 2.35, 0, h=2.4, w=1.15)
S2.enter(F("f11", .02))
c2 = counter("ctr2", 5.0, .1, z=1.5)
label("5", 2.0, COST, (0, -.1, c2.z), c2.lift, "ctr2")
c2.enter(F("f11", .06))
load(S2, S2.L, 4, F("f11", .25), "s2", 4)
load(S2, S2.R, 5, F("f11", .35), "s2", 4)
S2.tilt([(1, 0), (F("f11", .3), 0), (F("f11", .5), 4), (F("f11", .7), -4), (F("f11", .9), -2), (F("f11b", .3), -2), (F("f11b", .5), 1), (F("f11b", .75), -3), (F("f11b", 1), -2)])
label("修", 1.3, PATTERN, (-1.25, -.4, .3), S2.lift, "s2", plate=True)
label("探", 1.3, TXT, (1.25, -.4, .3), S2.lift, "s2", plate=True)
x3 = label("0.8×", 1.8, MUTED, (0, -.1, 3.25), S2.lift, "s2", plate=True)
show(x3, F("f11", .6))
for k in range(4):
    o = S2.add(ball("Rx", .15, (0, 0, 0), mt(BAD, .3, .5)), S2.L if k % 2 == 0 else S2.R)
    key(o, 1, scale=Z0)
    f = F("f11b", .08 + .2 * k)
    key(o, f, scale=Z0, location=(0, 0, .2))
    key(o, f + 5, scale=ONE)
    key(o, f + 14, location=(0, 0, -.7))
    key(o, f + 34, scale=ONE)
    key(o, f + 40, scale=Z0)
# ---- f12 把控制器拿掉 ----
for p in (S1, S2, c2):
    p.exit(F("f12", 0))
l2 = lever("lever2", -.4, 0)
l2.enter(F("f12", .1))
b3 = bot("bot3", -2.2, 0)
b3.enter(F("f12", .14))
wave(b3, [(1, 55)])
look(b3, [(1, 40)])
b3.exit(F("f12", .58))
c3 = counter("ctr3", -2.2, 0, z=1.6)
label("5", 2.0, COST, (0, -.1, c3.z), c3.lift, "ctr3")
c3.enter(F("f12", .8))
l2.throw([(1, -25), (F("f12b", .2), -25), (F("f12b", .3), 25), (F("f12b", .6), 25), (F("f12b", .7), -25)])
dr = Prop("drop", 2.1, 0, 4.4)
plinth(dr, 2.6, 1.4, .5, PRIORITY)
dr.enter(F("f12", .4))
pl = pillar(dr, 0, 2.7, PRIORITY, 1.1, base=.5, brk=True)
grow(pl, F("f12b", .3), F("f12b", .55), 1.35)
gh = empty("Gh", (0, -.42, 3.2), dr.lift)
for i in range(5):
    dr.add(box("GD", (.2, .03, .035), (-.64 + i * .32, 0, 0), gl(PRIORITY, 2.0), bev=0), gh)
m45 = label("−4.5", 1.8, BAD, (0, -.45, 2.45), dr.lift, "drop", plate=True)
show(m45, F("f12b", .55), 1.3)
# ---- f13–f14b 全部重訪過一輪 → 已過關的題抽回來重跑 ----
for p in (l2, c3, dr):
    p.exit(F("f13", 0))
c7 = cabinet("cab7", 0, .8, 7, 4, .66, .56, "#6B58A8", tc=PATTERN)
c7.enter(F("f13", .03))
for i in range(28):
    d = c7.d[i // 7][i % 7]
    d.light("off")
    f = F("f13", .2) + int(i * 3.6)
    d.tug(f, .35, 26)
    d.light("green", f + 12)
c7.move(F("f13c", 0), F("f13c", .2), x=2.6)
bl_ = conveyor("belt", -2.2, -.2, 5.2)
bl_.enter(F("f13c", .05))
run(bl_, F("f13c", .3), F("f14b", 1), 18)
gc = [Card(bl_.lift, "belt", (0, 0, 0), .95, "ok", edge=OK) for _ in range(4)]
for i, c in enumerate(gc):
    f = F("f13c", .3) + i * 11
    key(c.e, 1, scale=Z0)
    key(c.e, f, scale=Z0, location=(-1.6, -.05, bl_.top + .9))
    key(c.e, f + 6, scale=(.95,) * 3)
    key(c.e, f + 18, location=(1.7 - i * 1.0, -.05, bl_.top))
ag = label("再跑一輪", 1.2, OK, (0, -.1, 2.35), bl_.lift, "belt", plate=True)
show(ag, F("f13c", .6))
gc[0].face("bad", F("f14b", .3))
pulse(gc[0].m["bad"], F("f14b", .42), 1.4)
e0 = gc[0].e
dd = c7.d[1][2]
dd.pull(F("f14b", .45), .5)
key(e0, F("f14b", .56), location=(1.7, -.05, bl_.top), scale=(.95,) * 3)
key(e0, F("f14b", .68), location=(3.0, -.2, 2.35), scale=(.7,) * 3)
key(e0, F("f14b", .76), location=(4.1, .35, 1.75), scale=(.5,) * 3)
key(e0, F("f14b", .8), scale=Z0)
dd.push(F("f14b", .82), .5)
dd.light("red", F("f14b", .86))
pulse(dd.lamp[0], F("f14b", .9), 2.0)

for s_, az, el in (("f1", -8, 20), ("f1b", 6, 20), ("f2", -6, 22), ("f3", 8, 24), ("f4", -8, 22), ("f5", 6, 22), ("f6", -6, 24), ("f6b", 8, 22), ("f7", -8, 22),
                   ("f8", 6, 25), ("f9", -8, 22), ("f9b", 5, 24), ("f10", -16, 9), ("f10b", 8, 6), ("f11", 14, 9), ("f11b", -8, 8), ("f12", -16, 8), ("f12b", 12, 6),
                   ("f13", -20, 9), ("f13c", 12, 10), ("f14b", -10, 9)):
    cam(s_, .15, az, el)
    cam(s_, .95, az * .3, el - 1)
st.finish()
