"""sc11 三件事帶走（r1–r5）：調度員、症狀抽屜＋儀表、轉轍器依序上臺；最後接頻道片尾動畫（Manim，build.py 接上）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc11", "std")
F, cam = st.F, st.cam


def mini(name):
    bt = bot(name + "b", -3.3, -.1)
    cb = cabinet(name + "c", -.9, .2, 3, 4, .6, .55, "#6B58A8", tc=PATTERN)
    for i in range(12):
        cb.d[i // 3][i % 3].light("green" if i % 4 == 1 else "red")
    ga = gauge(name + "g", 1.5, 0, "")
    lv = lever(name + "l", 3.6, -.1)
    return bt, cb, ga, lv


# r1 全員到齊
M = mini("m")
for i, p in enumerate(M):
    p.enter(F("r1", 0, -4) + i * 7)
needle(M[2], [(1, .1), (F("r1", .5), .1), (F("r1", .8), .8)])
M[3].throw([(1, -25), (F("r1", .6), -25), (F("r1", .8), 25)])
wave(M[0], [(1, 30), (F("r1", .4), 30), (F("r1", .6), -10), (F("r1", .9), 15)])
# r2 選題本身就是優化
for p in M[1:]:
    p.exit(F("r2", 0))
M[0].move(F("r2", 0), F("r2", .12), x=-2.6)
bl = conveyor("belt", .9, 0, 4.6)
bl.enter(F("r2", .05))
run(bl, F("r2", .3), F("r2", 1), 12)
s1 = sign("01 選題", 1.6, PRIORITY, (0, -.2, 3.05), "s01")
show(s1, F("r2", .16))
cs = [Card(bl.lift, "belt", (0, 0, 0), 1.0) for _ in range(3)]
for i, c in enumerate(cs):
    f = F("r2", .3) + i * 26
    key(c.e, 1, scale=Z0)
    key(c.e, f, scale=Z0, location=(-2.6, .1, bl.top + .9))
    key(c.e, f + 7, scale=ONE)
    key(c.e, f + 22, location=(1.5 - i * 1.15, -.05, bl.top))
    wave(M[0], [(f - 2, 20), (f + 6, 5), (f + 18, 60), (f + 24, 20)])
    c.face("ok", F("r2", .82) + i * 7)
look(M[0], [(1, 0), (F("r2", .25), 45)])
# r3 症狀＋評分
M[0].exit(F("r3", 0))
bl.exit(F("r3", 0))
hide(s1, F("r3", 0))
c3 = cabinet("c3", -2.2, .2, 4, 4, .7, .62, "#6B58A8", tc=PATTERN)
for i in range(16):
    c3.d[i // 4][i % 4].light("red" if i in (2, 5, 11, 12) else "green")
c3.enter(F("r3", .04))
g3 = gauge("g3", 1.4, 0, "", r=.95, z=1.75)
g3.enter(F("r3", .1))
b3 = bot("b3", 4.05, -.2, tool="mag", side=-1)
b3.enter(F("r3", .14))
wave(b3, [(1, -34), (F("r3", .4), -34), (F("r3", .55), -34), (F("r3", .8), -44), (F("r3", 1), -34)])
look(b3, [(1, 0), (F("r3", .45), -50)])
s2 = sign("02 症狀＋評分", 1.5, PATTERN, (0, -.2, 3.85), "s02")
show(s2, F("r3", .2))
for k, (r, c) in enumerate(((0, 2), (1, 1), (2, 3), (3, 0))):
    c3.d[r][c].tug(F("r3", .3) + k * 20, .4, 30)
needle(g3, [(1, 0), (F("r3", .5), 0), (F("r3", .6), .9), (F("r3", .72), .35), (F("r3", .85), .82), (F("r3", 1), .78)])
# r4 看狀態
for p in (c3, g3, b3):
    p.exit(F("r4", 0))
hide(s2, F("r4", 0))
tk = Prop("tk", 0, 0, .8)
rail(tk, [(0, -2.2), (0, -.8)])
rail(tk, [(0, -.8), (-.5, 0), (-1.5, .7), (-3.0, 1.0)])
rail(tk, [(0, -.8), (.5, 0), (1.5, .7), (3.0, 1.0)])
tk.enter(F("r4", .03))
l4 = lever("l4", 1.8, -2.5)
l4.root.scale = (.8,) * 3
l4.enter(F("r4", .06))
ps = Prop("ps", 0, 0, 1.4)
lamps = []
for i in range(6):
    x, y = -1.2 - 1.9 * i / 5, -1.0 + .5 * i / 5
    ps.add(cyl("Po", .03, .7, (x, y, .35), mt("#8FA3A8", .3), verts=12))
    lamps.append(lamp(ps.lift, "ps", (x, y, .84), .14))
    key(lamps[-1][1], 1, scale=Z0)
    f = F("r4", .56) + i * 5
    key(lamps[-1][0], f, scale=ONE)
    key(lamps[-1][0], f + 5, scale=Z0)
    key(lamps[-1][1], f, scale=Z0)
    key(lamps[-1][1], f + 6, scale=ONE)
ps.enter(F("r4", .08))
l4.throw([(1, 25), (F("r4", .26), 25), (F("r4", .32), -28), (F("r4", .74), -28), (F("r4", .8), 28)])
for k, (fr, side) in enumerate(((.3, -1), (.78, 1))):
    t = train(f"t{k}")
    t.root.scale = (.8,) * 3
    f = F("r4", fr)
    key(t.lift, 1, scale=Z0, location=(0, 0, 0))
    key(t.lift, f - 1, scale=Z0)
    key(t.lift, f + 6, scale=ONE)
    ride(t, [(f + 4, 0, -2.0), (f + 16, 0, -.8), (f + 26, side * .5, 0), (f + 40, side * 1.5, .7), (f + 56, side * 2.6, .92)])
    if k == 0:
        key(t.lift, f + 74, scale=ONE)
        key(t.lift, f + 82, scale=Z0)
    else:
        key(t.lift, F("r5", 0), scale=ONE)
        key(t.lift, F("r5", 0) + 8, scale=Z0)
s3 = sign("03 看狀態", 1.6, GOLD, (0, .6, 2.35), "s03")
show(s3, F("r4", .16))
# r5 完整文章在說明欄
for p in (tk, l4, ps):
    p.exit(F("r5", 0))
hide(s3, F("r5", 0))
bd = board("doc", -.9, 0, 3.6, 2.2, "#0B2A33", GOLD, z0=.6)
bd.enter(F("r5", .02))
label("完整文章", 1.9, TXT, (0, -.06, .42), bd.c, "doc")
label("在說明欄", 1.9, GOLD, (0, -.06, -.42), bd.c, "doc")
fe = min(st.FRAMES - 12, F("r5", 1, 30))
pr = plumb(F("r5", .08), fe, x=1.9, z=2.7, shape="i", nod=[(F("r5", .3), 0), (F("r5", .45), -30)])
f = F("r5", .55)
for i in range(2):
    key(pr, f + i * 20, location=(1.9, -.4, 2.7))
    key(pr, f + i * 20 + 8, location=(1.9, -.4, 2.35))
    key(pr, f + i * 20 + 16, location=(1.9, -.4, 2.7))
for s_, az, el in (("r1", -16, 9), ("r2", 14, 7), ("r3", -14, 8), ("r4", 12, 20), ("r5", -14, 5)):
    cam(s_, .15, az, el)
    cam(s_, .95, az * .2, el + 1)
st.finish(extra_ok=("完整文章／在說明欄",))
