"""sc08 尾巴的用處（e15–e18b）：5% 會把修好的臂叫回來複檢；拿掉完整評分就掉分。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc08", "std")
F, cam = st.F, st.cam
YA = 40
w = Wheel("wheel", -1.2, .1, 2.15, 1.75, [PATTERN, PRIORITY], lambda f: (.047, .953), start=YA)
w.p.enter(F("e15", 0, -4))
s5 = label("5%", 1.7, PATTERN, (2.55, -.25, 3.75), w.p.lift, "wheel", plate=True)
show(s5, F("e15", .22))
pulse(s5, F("e15", .7), 1.2)
plumb(F("e15", .28), F("e15", 1, -14), x=2.7, z=2.2, shape="!", nod=[(F("e15", .6), 0), (F("e15", .75), -30), (F("e15", .95), -25)])
# e16 球滾進細格 → 綠的抽屜被拉出來複檢
bl = w.p.add(ball("Ball", .15, (0, 0, 0), mt("#FFF6E6", .12, .6)), w.c)
a0, a1 = rad(200), rad(YA + 360 * 2)
f0, f1 = F("e16", .03), F("e16", .42)
key(bl, 1, scale=Z0)
key(bl, f0 - 6, scale=Z0)
key(bl, f0, scale=ONE)
for i in range(41):
    u = i / 40
    a = a0 + (a1 - a0) * (1 - (1 - u) ** 2)
    key(bl, f0 + (f1 - f0) * u, location=(1.45 * math.cos(a), 1.45 * math.sin(a), .34))
cb = cabinet("cab", 2.5, .2, 3, 3, .72, .72, "#6B58A8", tc=PATTERN)
for i in range(9):
    cb.d[i // 3][i % 3].light("green" if i in (1, 5, 6) else "red")
cb.enter(F("e16", .1))
D = cb.d[0][1]
D.pull(F("e16", .48), .7)
ck = Card(D.e, "cab", (0, .15, -.1), .8, "ok", edge=OK)
key(ck.e, 1, scale=Z0)
key(ck.e, F("e16", .54), scale=Z0, location=(0, .15, -.3))
key(ck.e, F("e16", .6), scale=(.8,) * 3)
key(ck.e, F("e16", .72), location=(0, .15, .3))
pulse(ck.m["ok"], F("e16", .8), 1.3)
# e17–e18b 評分方式的消融：三根柱子（底部截斷，只比高低）
w.p.exit(F("e17", 0))
cb.exit(F("e17", 0))
ch = Prop("ch", .3, 0, 4.4)
ch.add(box("ChB", (6.0, 1.5, .5), (0, 0, .25), steel(), bev=.05, segs=4))
ch.add(box("ChG", (5.8, .02, .03), (0, -.76, .035), gl(PRIORITY, 2.5), bev=0))
ch.enter(F("e17", .04))
K = .32                                                         # 每 1 個百分點的高度；完整版 59.8、EMA −3.1、同分 −4.5、隨機 55.4
H0 = 2.7
xs = (-1.9, 0, 1.9)
hs = (H0, H0 - 3.1 * K, H0 - 4.5 * K)
cs = (PRIORITY, MUTED, "#6F8F93")
for i, (x, t, f) in enumerate(zip(xs, ("完整版", "EMA", "同分"), (F("e17", .12), F("e17", .5), F("e18", .5)))):
    e = pillar(ch, x, .01, cs[i], 1.0, base=.5, brk=True)
    grow(e, f, f + 22, H0)
    if i:
        g = F("e17b", .2) if i == 1 else F("e18b", .15)
        grow(e, g, g + 20, hs[i])
        q = label(("−3.1", "−4.5")[i - 1], 1.5, BAD, (x, -.4, .5 + hs[i] + .56), ch.lift, "ch", plate=True)
        show(q, g + 16)
    n = label(t, .99, cs[i] if i != 2 else TXT, (x, -.78, .3), ch.lift, "ch")
    show(n, f)
    if i == 1:
        n["safe_win"] = "1-774,814-9999"                       # 換句拉遠的 1 秒內字高 0.0375（門檻 0.038），名牌早已看過，不為它放大
rn = empty("Rand", (0, -.42, .5 + H0 - 4.4 * K), ch.lift)
for i in range(15):
    ch.add(box("RD", (.24, .03, .035), (-2.8 + i * .4, 0, 0), gl(COST, 1.8), bev=0), rn)
rl = label("隨機", 1.05, COST, (-3.75, 0, 0), rn, "ch", plate=True)
show(rn, F("e18b", .4), 1.0)
w2 = Wheel("wh2", -4.4, .3, 1.5, 1.1, [PRIORITY, HARNESS, GOLD, COST, PATTERN], lambda f: [1 + (3 * k if f < F("e18", .5) else 3 * k * max(0, 1 - (f - F("e18", .5)) / 25)) for k in (1, .5, .3, .1, 0)])
w2.p.enter(F("e18", .02))
w2.p.exit(F("e18b", .05))
for s_, az, el in (("e15", -18, 6), ("e16", 14, 8), ("e17", -16, 9), ("e17b", 10, 6), ("e18", 16, 8), ("e18b", -10, 7)):
    cam(s_, .15, az, el)
    cam(s_, .95, az * .3, el + 1)
st.finish()
