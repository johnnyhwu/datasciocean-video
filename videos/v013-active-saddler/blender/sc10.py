"""sc10 同分的帳怎麼算（g1–g10b）：回到硬幣塔，把 +45% 的謎題解開；成績單與限制。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc10", "std")
F, cam = st.F, st.cam


def tag(name, x, y=0.0):
    """補丁＋價籤 +45%（開場的謎題）。"""
    p = Prop(name, x, y, 3.4)
    plinth(p, 1.9, 1.4, .4, HARNESS)
    p.pt = empty("PT", (0, 0, 2.2), p.lift)
    patch(p.pt, name, (0, 0, 0), 2.3)
    p.tg = empty("TG", (0, -.1, 1.02), p.lift)
    p.add(cyl("Cd", .012, .55, (0, .05, .4), mt("#E2D3B0", .22), verts=10), p.tg)
    p.add(box("Tg", (1.6, .06, .6), (0, 0, 0), mt(COST, .4, .5), bev=.03), p.tg)
    label("+45%", 1.35, "#1A0E05", (0, -.045, 0), p.tg, name)
    return p


# g1 謎題重現
L1 = tower("動態選題", -2.9, PRIORITY, "L", 8, -1, "$298")
R1 = tower("隨機順序", 2.5, MUTED, "R", 36, 1, "$1,360")
P1 = tag("tag", 0, .2)
P1.enter(F("g1", .0))
L1.enter(F("g1", .3))
R1.enter(F("g1", .38))
for fr in (.2, .8):
    pulse(P1.tg, F("g1", fr), 1.15)
spin(P1.pt, [(F("g1", .05), -25), (F("g1", .3), 12), (F("g1", .7), -10), (F("g1", 1), 0)])
# g2–g2b 抽症狀、評分、決定修或探：每一輪都多花幾個 LLM Session
L1.exit(F("g2", 0))
R1.exit(F("g2", 0))
P1.move(F("g2", 0), F("g2", .4), x=2.9)
c1 = cabinet("c1", -3.6, .3, 3, 3, .55, .55, "#6B58A8", tc=PATTERN)
g1 = gauge("g1", -1.35, 0, "")
l1 = lever("l1", .75, 0)
for i in range(9):
    c1.d[i // 3][i % 3].light("red" if i % 2 else "green")
for i, p in enumerate((c1, g1, l1)):
    p.enter(F("g2", .06) + i * 8)
needle(g1, [(1, .1), (F("g2", .5), .1), (F("g2", .8), .8), (F("g2b", 1), .7)])
l1.throw([(1, -25), (F("g2", .7), -25), (F("g2", .9), 25)])
c1.d[1][1].tug(F("g2", .4), .4)
tot = []
for i in range(9):
    src = ((-3.6, -.6, 2.1), (-1.35, -.4, 2.5), (.75, -.4, 1.9))[i % 3]
    c = coin(None, "fly", src, r=.34)
    f = F("g2b", .06) + i * 9
    key(c, 1, scale=Z0)
    key(c, f, scale=Z0, location=src, rotation_euler=(rad(90), 0, 0))
    key(c, f + 5, scale=ONE)
    key(c, f + 14, location=((src[0] + 2.9) / 2, -.6, 3.0), rotation_euler=(rad(90), 0, rad(180)))
    key(c, f + 26, location=(2.9, -.35, 1.05), rotation_euler=(rad(90), 0, rad(360)))
    key(c, f + 29, scale=Z0)
for t in (.45, .7, .92):
    pulse(P1.tg, F("g2b", t), 1.18)
# g3–g3b 每跑一次 rollout 的成本其實差不多
for p in (c1, g1, l1, P1):
    p.exit(F("g3", 0))
B = balance("bal", 0, 0, h=2.9, w=1.7)
B.enter(F("g3", .04))
for i, (pan, c_) in enumerate(((B.L, PRIORITY), (B.R, MUTED))):
    c = coin(pan, "bal", (0, 0, -.67), stand=True, r=.38)
    f = F("g3", .35) + i * 14
    key(c, 1, scale=Z0)
    key(c, f, scale=Z0, location=(0, -.1, .8), rotation_euler=(rad(90), 0, rad(-120)))
    key(c, f + 7, scale=ONE)
    key(c, F("g3b", .1), location=(0, -.1, .55), rotation_euler=(rad(90), 0, rad(120)))
    key(c, F("g3b", .22), location=(0, -.1, -.68), rotation_euler=(rad(90), 0, 0))
B.tilt([(1, 0), (F("g3b", .2), 0), (F("g3b", .3), 2.5), (F("g3b", .42), -2), (F("g3b", .54), 1), (F("g3b", .66), 0), (F("g3b", .85), 0)])
# g4–g4b 差別在硬幣流去哪裡
B.exit(F("g4", 0))
bt = bot("bot", -3.0, -.1)
bt.enter(F("g4", .04))
wave(bt, [(1, 20), (F("g4", .3), 20), (F("g4", .5), 60), (F("g4b", 1), 60)])
look(bt, [(1, 0), (F("g4", .4), 50)])
c4 = cabinet("c4", 1.7, .3, 4, 3, .8, .8, "#6B58A8", tc=PATTERN)
c4.enter(F("g4", .1))
red = [(0, 1), (1, 3), (2, 0), (2, 2)]
for r in range(3):
    for c in range(4):
        c4.d[r][c].light("red" if (r, c) in red else "green")
for i in range(34):
    r, c = red[i % 4]
    h = c4.d[r][c].home
    dst = (1.7 + h[0], -.05, h[2])
    o = coin(None, "fly", (-2.2, -.4, 1.4), r=.32)
    f = F("g4", .4) + i * 5
    key(o, 1, scale=Z0)
    key(o, f, scale=Z0, location=(-2.2, -.4, 1.5), rotation_euler=(rad(90), 0, 0))
    key(o, f + 5, scale=ONE)
    key(o, f + 15, location=((-2.2 + dst[0]) / 2, -.7, max(1.8, dst[2]) + .5), rotation_euler=(rad(90), 0, rad(180)))
    key(o, f + 28, location=dst, rotation_euler=(rad(90), 0, rad(360)))
    key(o, f + 31, scale=Z0)
for k, (r, c) in enumerate(red):
    c4.d[r][c].tug(F("g4b", .1 + .18 * k), .35, 28)
# g5–g6b 同樣 58.5%，一邊 298、一邊 1,360，再花到 1,838 還停在那裡
bt.exit(F("g5", 0))
c4.exit(F("g5", 0))
L2 = tower("動態選題", -2.0, PRIORITY, "L2", 8, -1, "$298")
L2.enter(F("g5", .04))
pulse(L2.cost, F("g5", .35))
pulse(L2.top, F("g5", .75), 1.12)
R2 = tower("隨機順序", 1.9, MUTED, "R2", 49, 1, "$1,360")
lo, up, mx = .52 - TH * 41, .52 - TH * 13, .52                  # 只露出 8 枚／36 枚（$1,360）／49 枚（$1,838）
R2.enter(F("g5b", .02))
show(R2.cost, F("g5b", .26))
key(R2.col, 1, location=(0, 0, lo))
key(R2.col, F("g5b", .1), location=(0, 0, lo))
key(R2.col, F("g5b", .32), location=(0, 0, up))
key(R2.col, F("g5b", .56), location=(0, 0, up))
key(R2.col, F("g5b", .82), location=(0, 0, mx))
c38 = label("$1,838", 1.6, BAD, (1.55, 0, -.4), R2.top, "R2c", plate=True)
hidden(c38)
swap(R2.cost, c38, F("g5b", .8))
pulse(R2.plate, F("g5b", .88), 1.1)
eq = Prop("eq", 0, -.3, 3.2)
for z in (1.75, 2.05):
    eq.add(box("Eq", (.8, .14, .13), (0, 0, z), mt(GOLD, .2, .5), bev=.03))
eq.enter(F("g6", .12))
same = sign("同樣準確率", 1.4, GOLD, (-1.2, -.3, 3.95), "same")
show(same, F("g6", .4))
for t in (.3, .6):
    pulse(L2.top, F("g6", t), 1.1)
qq = qmark(eq.lift, "eq", (0, -.1, 1.2), 1.3, BAD)
key(eq.lift, F("g6b", 0), location=(0, 0, 0))
for o in list(eq.lift.children):
    if o.name.startswith("Eq"):
        hide(o, F("g6b", .08))
show(qq, F("g6b", .2), 1.3)
hide(same, F("g6b", .05))
# g7–g7b 成績單：兩面考場旗
for p in (L2, R2, eq):
    p.exit(F("g7", 0))
    if getattr(p, "nm", None):
        p.nm["safe_win"] = "1-1690,1722-9999"                  # 退場前拉遠的 1 秒，字高差門檻 1%；名牌此前已在畫面上 20 秒
fl = []
for i, (x, t, c, v) in enumerate(((-2.1, "GAIA2", PRIORITY, "+4.4"), (2.1, "Terminal-Bench", OK, "+7.5"))):
    p = Prop(f"fl{i}", x, 0, 5.0)
    plinth(p, 3.8, 1.4, .5, c, t, size=1.2)
    e = pillar(p, 0, 1.2, "#6F8F93", 1.0, base=.5)
    d = pillar(p, 0, .01, c, 1.02, base=1.7)
    grow(d, F("g7b", .1 + .35 * i), F("g7b", .3 + .35 * i), (4.4, 7.5)[i] * .2)
    q = label(v, 1.8, c, (0, -.1, 1.7 + (4.4, 7.5)[i] * .2 + .45), p.lift, p.name, plate=True)
    show(q, F("g7b", .28 + .35 * i), 1.3)
    p.enter(F("g7", .12 + .2 * i))
    fl.append(p)
# g8 贏過人工打造的 Harness
fl[0].exit(F("g8", 0))
fl[1].exit(F("g8", 0))
hm = Prop("hm", 0, 0, 5.0)
hm.add(box("HB", (6.8, 1.5, .5), (0, 0, .25), steel(), bev=.05, segs=4))
hm.add(box("HG", (6.6, .02, .03), (0, -.76, .035), gl(OK, 2.5), bev=0))
hm.enter(F("g8", .04))
for x, h, c, t, n, fr in ((-1.5, 80.0 * .036, PRIORITY, "80.0", "ActiveSaddler", .3), (1.5, 69.2 * .036, MUTED, "69.2", "人工打造", .55)):
    e = pillar(hm, x, .01, c, 1.1, base=.5)
    grow(e, F("g8", fr - .15), F("g8", fr + .05), h)
    show(label(t, 1.6, c, (x, -.1, .5 + h + .42), hm.lift, "hm", plate=True), F("g8", fr))
    label(n, 1.13, c, (x, -.78, .31), hm.lift, "hm")
# g9 40 題：一題就 2.5 個百分點；g9b 300 題
hm.exit(F("g9", 0))
w4 = Prop("w4", -1.9, 0, 4.2)
plinth(w4, 3.0, 1.3, .4, OK)
for i in range(40):
    o = w4.add(box("Q4", (.27, .27, .27), (-1.17 + (i % 8) * .335, 0, .58 + (i // 8) * .335), mt(OK if i != 19 else GOLD, .35, .2 if i != 19 else .9), bev=.03))
    show(o, F("g9", .15) + i, 1.0)
    if i == 19:
        for t in (.6, .75, .9):
            pulse(o, F("g9", t), 1.7)
w4.enter(F("g9", .02))
s4 = label("40 題", 1.5, OK, (0, -.1, 2.85), w4.lift, "w4", plate=True)
show(s4, F("g9", .4))
w3 = Prop("w3", 1.9, 0, 4.2)
plinth(w3, 3.3, 1.3, .4, PRIORITY)
qm3 = mt(PRIORITY, .35, .2)
for c in range(20):
    e = empty("Colm", (-1.33 + c * .14, 0, .5), w3.lift)
    for r in range(15):
        w3.add(box("Q3", (.11, .11, .11), (0, 0, .06 + r * .14), qm3, bev=0), e)
    show(e, F("g9b", .15) + c * 2, 1.0)
w3.enter(F("g9b", .02))
s3 = label("300 題", 1.5, PRIORITY, (0, -.1, 2.95), w3.lift, "w3", plate=True)
show(s3, F("g9b", .5))
# g10–g10b 自動接受 ≠ 可以上線
w4.exit(F("g10", 0))
w3.exit(F("g10", 0))
fm = board("form", -1.6, 0, 2.0, 2.6, "#E4D6B8", MUTED, z0=.4)
fm.enter(F("g10", .04))
lines(fm.c, "form", 1.5, .95, -.35, 6)
seal = empty("Seal", (.35, -.07, -.75), fm.c)
fm.add(torus(.36, .035, (0, 0, 0), gl(OK, 1.6), rot=(rad(90), 0, 0)), seal)
tick(seal, "form", (0, 0, .02), .38)
show(seal, F("g10", .5), 1.0)
sm = empty("Stamp", (0, 0, 0), fm.c)
fm.add(cyl("SmB", .36, .16, (0, 0, 0), mt(GOLD, .25, .1), rot=(rad(90), 0, 0), bev=.03), sm)
fm.add(cyl("SmH", .11, .5, (0, -.3, 0), ma("#7A4A2A", .4), rot=(rad(90), 0, 0), bev=.03), sm)
key(sm, 1, scale=Z0)
for f, y, s_ in ((F("g10", .3), -1.4, Z0), (F("g10", .36), -1.3, ONE), (F("g10", .48), -.17, ONE), (F("g10", .54), -.17, ONE), (F("g10", .66), -1.4, ONE), (F("g10", .7), -1.4, Z0)):
    key(sm, f, location=(.35, y, -.75), scale=s_)
dr = Prop("door", 1.7, .1, 4.2)
dr.add(box("DrF", (2.4, .5, 3.3), (0, .15, 1.65), steel(), bev=.06))
for sx in (-.52, .52):
    dr.add(box("DrL", (1.0, .12, 2.9), (sx, -.14, 1.5), cached(brushed, "#4A6670", .4), bev=.04))
    dr.add(box("DrH", (.07, .12, .6), (sx * .25, -.26, 1.45), mt(GOLD, .2, .1), bev=.02))
bar_ = dr.add(box("DrB", (2.3, .1, .2), (0, -.36, 2.1), mt(BAD, .35, .35), bev=.03))
hidden(bar_)
dr.enter(F("g10", .7))
show(bar_, F("g10b", .35), 1.05)
ne = label("≠ 上線", 1.7, BAD, (0, -.2, 3.75), dr.lift, "door", plate=True)
show(ne, F("g10b", .5), 1.3)

for s_, az, el in (("g1", -16, 8), ("g2", 12, 9), ("g2b", -8, 7), ("g3", 16, 6), ("g3b", -10, 5), ("g4", -20, 9), ("g4b", 10, 7), ("g5", -18, 4), ("g5b", 12, 7), ("g6", -10, 5), ("g6b", 8, 7),
                   ("g7", -18, 8), ("g7b", 10, 6), ("g8", 18, 7), ("g9", -16, 8), ("g9b", 10, 7), ("g10", -14, 7), ("g10b", 12, 5)):
    cam(s_, .15, az, el)
    cam(s_, .95, az * .3, el + 1)
st.finish()
