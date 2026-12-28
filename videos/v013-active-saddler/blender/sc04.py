"""sc04 照表操課為什麼漏財（c1–c14）：印好的課表紙卷 → 演化後過時 → 兩條同比例數線 → 紙卷進回收箱。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc04", "amber")
F, cam = st.F, st.cam

# c1 左：洗牌的題卡（隨機）；右：先易後難的紙卷
dk = Prop("deck", -1.9, 0, 2.0)
plinth(dk, 3.1, 1.3, .5, MUTED, "隨機", size=1.12)
cs = [Card(dk.lift, "deck", (-1.0 + i * .5, -.1 + .05 * i, .52), .8) for i in range(5)]
dk.enter(F("c1", 0, -4))
order = [[2, 0, 4, 1, 3], [1, 4, 0, 3, 2], [4, 2, 3, 0, 1]]
t0 = F("c1", .22)
for k, od in enumerate(order):
    for i, c in enumerate(cs):
        a = tuple(c.e.location)
        glide(c.e, [(t0 + k * 34, a), (t0 + k * 34 + 22, (-1.0 + od[i] * .5, a[1], .52))], hop=.25 + .12 * i)
s1 = scroll("s1", 1.9, 0, rows=6, w=2.0, colors=[OK, OK, GOLD, GOLD, BAD, BAD])
n1 = label("先易後難", 1.1, TXT, (0, -.25, 4.05), s1.lift, "s1", plate=True)
s1.enter(F("c1", .5))
for i, (a, b) in enumerate(s1.rows):
    show(a, F("c1", .62) + i * 6)
# c2 兩份課表並排
dk.exit(F("c2", 0))
s2 = scroll("s2", -1.4, 0, rows=9, w=2.0, colors=[HARNESS])
s2.enter(F("c2", .16))
for i, (a, b) in enumerate(s2.rows):
    show(a, F("c2", .34) + i * 7)
for i, (a, b) in enumerate(s1.rows):
    pulse(a, F("c2", .66) + i * 5, 1.12)
# c3 原本的 Harness 把題目全跑 5 次
s2.exit(F("c3", 0))
hide(n1, F("c3", 0))
h_ = harness("har", -1.9, 0)
h_.enter(F("c3", .04))
rc = Card(h_.lift, "run", (0, 0, 0), .75)
key(rc.e, 1, scale=Z0)
f0, f1 = F("c3", .22), F("c3", .92)
key(rc.e, f0 - 6, scale=Z0)
key(rc.e, f0, scale=(.75,) * 3)
for i in range(61):
    a = math.tau * 5 * i / 60 - math.pi / 2
    key(rc.e, f0 + (f1 - f0) * i / 60, location=(1.65 * math.cos(a), 1.25 * math.sin(a), .75))
key(rc.e, f1 + 6, scale=Z0)
jr = Prop("pile", .15, -.9, 1.0, on=False)
jr.enter(F("c3", .04))
jr.add(cyl("PB", .5, .08, (0, 0, .04), steel(), bev=.02))
for i, c in enumerate(stack(jr, 5, (0, 0, .08))):
    show(c, f0 + (f1 - f0) * (i + 1) / 5)
t5 = label("跑 5 次", 1.25, COST, (0, -.1, 2.95), h_.lift, "har", plate=True)
show(t5, F("c3", .3))
for i, (a, b) in enumerate(s1.rows):
    pulse(a, f0 + (f1 - f0) * (i + 1) / 6, 1.2)
# c4 一個月前印的：月曆往回翻
h_.exit(F("c4", 0))
jr.exit(F("c4", 0))
cal = board("cal", -1.7, 0, 2.0, 1.9, "#E4D6B8", BAD, z0=.7)
cal.enter(F("c4", .05))
cal.add(box("CalH", (2.0, .16, .36), (0, .02, .8), mt(BAD, .4, .1), bev=.03), cal.c)
for i in range(4):
    for j in range(7):
        cal.add(box("Day", (.17, .02, .17), (-.75 + j * .25, -.02, .42 - i * .33), ma("#B9AA88", .7), bev=.02), cal.c)
for k in range(3):
    pg = empty("Pg", (0, -.04 - .015 * k, .62), cal.c)
    cal.add(box("PgB", (1.86, .012, 1.48), (0, 0, -.75), ma("#D8C9A6", .7), bev=0), pg)
    f = F("c4", .3) + k * 16
    key(pg, f, rotation_euler=(rad(-105), 0, 0), scale=Z0)
    key(pg, f + 2, scale=ONE)
    key(pg, f + 15, rotation_euler=(0, 0, 0))
    key(pg, f + 18, scale=ONE)
    key(pg, F("c4", .3) + 3 * 16 + 6, scale=Z0)
ring = cal.add(torus(.17, .03, (-.5, -.05, .09), gl(BAD, 2.0), rot=(rad(90), 0, 0), seg=40), cal.c)
show(ring, F("c4", .3) + 58)
n2 = label("複習表", 1.25, TXT, (0, -.25, 4.05), s1.lift, "s1", plate=True)
show(n2, F("c4", .3))
# c5 刻度一列列褪灰
fade_rows(s1, F("c5", .45), 14)
spin(s1.sheet, [(F("c5", .1), 0), (F("c5", .3), -4), (F("c5", .6), 5), (F("c5", 1), 0)], axis=0)
# c6 殼又多一塊補丁、形狀變了
cal.exit(F("c6", 0))
h2 = harness("har2", -1.8, 0)
h2.enter(F("c6", .05))
for i, (sl, fr) in enumerate(((3, .3), (0, .5), (1, .7))):
    show(patch(h2.shell, "har2", h2.slots[sl], 1.15), F("c6", fr), 1.4)
    k = [(1.0, 1.0, 1.05), (1.06, 1.0, .98), (1.0, 1.0, 1.1)][i]
    key(h2.shell, F("c6", fr) + 4, scale=tuple(h2.shell.scale))
    key(h2.shell, F("c6", fr) + 18, scale=k)
mark = s1.add(cross(s1.sheet, "s1", (.95, -.2, -.42), .3))
key(mark, 1, scale=Z0)
for i, fr in enumerate((.36, .56, .76)):
    key(mark, F("c6", fr) - 1, scale=ONE if i else Z0, location=mark.location)
    key(mark, F("c6", fr) + 10, scale=ONE, location=(.8, -.2, (-.84, -1.68, -1.26)[i]))
# c7 沒修好的被帶走
s1.exit(F("c7", 0))
h2.exit(F("c7", 0))
b1 = conveyor("belt", -.9, 0, 5.0)
b1.enter(F("c7", .02))
bn = bin_("bin", 2.6, 0)
bn.enter(F("c7", .08))
cb = Card(b1.lift, "belt", (-1.2, -.05, b1.top), 1.0, "bad", edge=BAD)
nx = Card(b1.lift, "belt", (-2.2, -.05, b1.top), 1.0)
run(b1, F("c7", .3), F("c9", 0), 22)
pulse(cb.e, F("c7", .22), 1.12)
fa, fb = F("c7", .4), F("c7", .72)
key(cb.e, fa, location=(-1.2, -.05, b1.top))
key(cb.e, fb, location=(2.2, -.05, b1.top))
key(cb.e, fb + 9, location=(3.1, -.05, 1.45), rotation_euler=(0, 0, 0))
key(cb.e, fb + 20, location=(3.5, -.05, .15), rotation_euler=(0, rad(35), 0), scale=ONE)
key(cb.e, fb + 23, scale=Z0)      # 進桶就收掉，桶子退場後不留碎角
key(nx.e, fa, location=(-2.2, -.05, b1.top))
key(nx.e, fb, location=(-.4, -.05, b1.top))
# c8 修好的又排上來、繼續吃錢
bn.exit(F("c8", 0))
jj = jar("jar", 2.9, .2, 14)
jj.enter(F("c8", .06))
gd = Card(b1.lift, "belt", (-2.05, -.05, b1.top), 1.0, "ok", edge=OK)
key(nx.e, F("c8", .0), location=(-.4, -.05, b1.top), scale=ONE)
key(nx.e, F("c8", .12), location=(.3, -.05, b1.top), scale=Z0)
key(gd.e, 1, scale=Z0)
show(gd.e, F("c8", .1))
key(gd.e, F("c8", .25), location=(-2.05, -.05, b1.top))
key(gd.e, F("c8", .95), location=(1.4, -.05, b1.top))
for i in range(4):
    drop_coin(jj, i, F("c8", .3) + i * 20, (-1.35, -.6, .8))
# c9 一張蓋著的題卡（特寫）
b1.exit(F("c9", 0))
jj.exit(F("c9", 0))
pc = Prop("one", 0, 0, 2.8)
plinth(pc, 1.5, 1.2, .35, PRIORITY)
big = Card(pc.lift, "one", (0, 0, .36), 2.0)
pc.enter(F("c9", .05))
spin(big.e, [(F("c9", .1), -35), (F("c9", .5), 28), (F("c9", 1), -8)])
# c10 三張卡背後是同一個毛病
pc.exit(F("c10", 0))
tr = Prop("three", 0, 0, 3.4)
plinth(tr, 4.4, 1.3, .35, PATTERN)
tr.enter(F("c10", .05))
tc = [Card(tr.lift, "three", (x, -.1, .36), 1.15) for x in (-1.5, 0, 1.5)]
kn = empty("Knot", (0, .1, 2.7), tr.lift)
tr.add(ball("KB", .26, (0, 0, 0), mt(PATTERN, .25, .5)), kn)
tr.add(torus(.36, .03, (0, 0, 0), gl(PATTERN, 2.5), rot=(rad(75), 0, 0)), kn)
show(kn, F("c10", .5))
for i, (c, x) in enumerate(zip(tc, (-1.5, 0, 1.5))):
    c.face("bad", F("c10", .3) + i * 9)
    th = tr.add(bar2((x, .05, 1.42), (x * .1, .1, 2.6), .035, .035, gl(PATTERN, 2.2)))
    show(th, F("c10", .52) + i * 7, 1.0)
# b10 考場一：模擬手機
tr.exit(F("b10", 0))
ph = board("ph", -1.6, 0, 1.45, 2.5, "#0B2A33", PRIORITY, z0=.45)
ph.enter(F("b10", .05))
for i in range(12):
    ic = ph.add(box("App", (.27, .05, .27), (-.42 + (i % 3) * .42, -.03, .8 - (i // 3) * .42), mt([HARNESS, PATTERN, PRIORITY, GOLD, COST][i % 5], .4, .25), bev=.06, segs=3), ph.c)
    show(ic, F("b10", .3) + i * 4)
g_ = label("GAIA2", 1.3, PRIORITY, (0, -.05, 1.62), ph.c, "ph", plate=True)
# b10b 考場二：終端機
tm = board("tm", 1.75, 0, 2.9, 2.0, "#04161B", OK, z0=.7)
tm.enter(F("b10b", .02))
for i in range(4):
    ln = .7 + (i * 37 % 11) / 9
    o = tm.add(box("Cmd", (ln, .02, .07), (-1.15 + ln / 2, -.03, .6 - i * .24), gl(OK if i % 2 == 0 else MUTED, 1.0), bev=0), tm.c)
    show(o, F("b10b", .2) + i * 9, 1.0)
label("Terminal-Bench 2.0", .95, OK, (0, -.05, 1.38), tm.c, "tm", plate=True)
q89 = label("89 題", 1.1, TXT, (.82, -.06, -.5), tm.c, "tm")
show(q89, F("b10b", .55))
# c11–c13 同一把尺的兩條數線
ph.exit(F("c11", 0))
tm.exit(F("c11", 0))
A1 = axis("ax1", 0, .6, 1.35, 7.0, 50, 80, deep=2.4)
A2 = axis("ax2", 0, -.4, .95, 7.0, 50, 80)
A1.enter(F("c11", .09))
A2.enter(F("c13", 0, -8))
f = F("c13", 0, -16)                                             # 第二把尺進場前，上面這把升高讓位
key(A1.lift, f, location=(0, 0, 0))
key(A1.lift, f + 20, location=(0, 0, 1.75))
l1 = label("GAIA2", 1.3, PRIORITY, (2.6, -.1, 1.87), A1.lift, "ax1", plate=True)
l2 = label("Terminal-Bench", 1.1, OK, (-2.45, -.1, 1.5), A2.lift, "ax2", plate=True)
pv = []
for i, (v, c, body, dx) in enumerate(((55.4, MUTED, "隨機 55.4", -1.5), (55.7, PATTERN, "照題目 55.7", .62), (55.9, HARNESS, "照類別 55.9", 2.95))):
    e = pin(A1, v, c, r=.2)
    f = F("c11", .4) + i * 14
    x, y, z = e.location
    key(e, 1, scale=Z0)
    key(e, f - 1, scale=Z0, location=(x, y, z + 1.2))
    key(e, f, scale=ONE)
    key(e, f + 12, location=(x, y, z))
    s_ = label(body, 1.05, c, (x + dx - .25, -.15, z + .98), A1.lift, "ax1", plate=True)
    show(s_, F("c12", .18 + .24 * i))
for i, (v, c, body, dx) in enumerate(((72.5, MUTED, "隨機 72.5", 1.45), (70.8, HARNESS, "照類別 70.8", -.95))):
    e = pin(A2, v, c, body, .62, 1.05, dx=dx)
    show(e, F("c13", .3 + .28 * i))
# c14 紙卷過時、進回收箱
key(A1.lift, F("c14", 0) + 10, location=(0, 0, 1.75))
key(A1.lift, F("c14", 0) + 24, location=(0, 0, -4.8))
A2.exit(F("c14", 0))
s3 = scroll("s3", -1.0, 0, rows=6, w=2.0)
for i, (a, b) in enumerate(s3.rows):
    key(a, 1, scale=Z0)
    key(b, 1, scale=ONE)
s3.enter(F("c14", .14))
b3 = bin_("bin3", 1.7, -.2)
b3.enter(F("c14", .08))
ov = label("過時", 1.6, BAD, (0, -.3, 1.9), s3.lift, "s3", plate=True)
show(ov, F("c14", .36), 1.3)
hide(ov, F("c14", .62))
f = F("c14", .66)
key(s3.sheet, f, scale=ONE)
key(s3.sheet, f + 16, scale=(1, 1, .02))
key(s3.sheet, f + 17, scale=Z0)
rl = Prop("roll", 0, 0, 1, on=True)
rr = rl.add(cyl("Rl", .24, 1.9, (0, 0, 0), ma("#A79C86", .8), rot=(0, rad(90), 0)))
key(rr, 1, scale=Z0)
key(rr, f + 14, scale=Z0, location=(-1.0, -.3, 3.2), rotation_euler=(0, rad(90), 0))
key(rr, f + 17, scale=ONE)
key(rr, f + 30, location=(.6, -.3, 3.0), rotation_euler=(0, rad(40), 0))
key(rr, f + 44, location=(1.7, -.2, 1.0), rotation_euler=(0, rad(8), 0))

for i, (s_, az, el) in enumerate((("c1", -16, 8), ("c2", 10, 6), ("c3", 18, 16), ("c4", -12, 7), ("c5", 14, 4), ("c6", -16, 9), ("c7", -20, 16),
                                  ("c8", 14, 12), ("c9", -22, 4), ("c10", 16, 10), ("b10", -18, 6), ("b10b", 8, 7), ("c11", 12, 12), ("c12", -7, 8), ("c13", 6, 9), ("c14", -18, 10))):
    cam(s_, .15, az, el)
    cam(s_, .95, az * .3, el + 2)
st.finish()
