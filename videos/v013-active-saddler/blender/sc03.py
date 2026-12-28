"""sc03 Harness 與修理引擎（b1–b9b）：生產線一站一站從地板升起。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc03", "std")
F, cam = st.F, st.cam

belt = conveyor("belt", -2.6, 0, 4.6, on=False)
har = harness("har", 0.9, 0.1)
ar = arm("arm", 3.3, 0.5)
b_ = bot("bot", -5.65, .1)
jr = jar("jar", 4.9, 0.4, 18)

# b1 廠區亮起：輸送帶、Agent 先後升起
belt.enter(3)
har.enter(26)
key(har.shell, 1, scale=Z0)
run(belt, 40, F("b2", 1), 14)
# b2 殼一根根合上
f = F("b2", .42)
key(har.shell, f, scale=Z0, rotation_euler=(0, 0, rad(-90)))
key(har.shell, f + 16, scale=(1.06,) * 3)
key(har.shell, f + 26, scale=ONE, rotation_euler=(0, 0, 0))
# b3 標籤、插孔閃
tg = label("Harness", 1.25, HARNESS, (0, -.1, 2.95), har.lift, "har", plate=True)
show(tg, F("b3", .12))
for i, po in enumerate(har.ports):
    for k in (0, 1):
        pulse(po, F("b3", .55) + i * 9 + k * 30, 1.7)
# b4 題卡進 Agent → ✗ → 修理臂
cards = [Card(belt.lift, "belt", (-1.9 + i * .95, -.05, belt.top)) for i in range(4)]
for i, c in enumerate(cards):
    hidden(c.inner) if False else None
fA = F("b4", .05)
run(belt, F("b3", 0) + 2, F("b4", 0), 6)
run(belt, fA, F("b9b", 1), 40)
out = Card(har.lift, "out", (0, -.9, .28), face="q")
key(out.e, 1, scale=Z0)
c3 = cards[3]
key(c3.e, fA, location=c3.e.location)
key(c3.e, fA + 26, location=(2.0, -.05, belt.top))
key(c3.e, fA + 27, scale=ONE)
key(c3.e, fA + 33, scale=Z0)
for i in range(3):
    key(cards[i].e, fA, location=cards[i].e.location)
    key(cards[i].e, fA + 30, location=(-1.9 + (i + 1) * .95, -.05, belt.top))
fx = F("b4", .36)
key(out.e, fx, scale=Z0, location=(0, -.9, .28))
key(out.e, fx + 8, scale=ONE)
out.face("bad", fx + 16)
ar.enter(F("b4", .3))
reach(ar, [(1, -40, 20), (F("b4", .62), -40, 20), (F("b4", .78), -70, 62), (F("b5", .06), -70, 62), (F("b5", .22), -78, 74), (F("b5", .42), -78, 74), (F("b5", .6), -30, 25)])
key(out.e, F("b4", .62), location=(0, -.9, .28))
key(out.e, F("b4", .84), location=(1.15, -.95, .5))
key(out.e, F("b5", .06), location=(1.15, -.95, .5), scale=ONE)
key(out.e, F("b5", .16), scale=Z0)
# b5 焊補丁；標籤 AutoSaddler
P1 = patch(har.shell, "har", har.slots[3], 1.1)
show(P1, F("b5", .3), 1.4)
ta = label("AutoSaddler", 1.2, HARNESS, (0, -.7, 3.55), ar.lift, "arm", plate=True)
show(ta, F("b5", .72))
# b6 小調登場
b_.enter(F("b6", .05))
ts = label("ActiveSaddler", 1.05, PRIORITY, (0, -.3, 2.6), b_.lift, "bot", plate=True)
show(ts, F("b6", .22))
wave(b_, [(F("b6", .3), 35), (F("b6", .42), -8), (F("b6", .55), 14), (F("b6", .68), -8), (F("b7", .0), 30)])
look(b_, [(1, 0), (F("b6", .5), 0), (F("b6", .8), 25), (F("b7", .3), 25)])
hide(tg, F("b6", 0))
hide(ta, F("b6", .6))
# b7 夾三張卡
for i in range(3):
    key(cards[i].e, F("b6", .0), scale=ONE)
    key(cards[i].e, F("b6", .08) + i * 3, scale=Z0)
deck = [Card(None, "deck", (0, 0, 0)) for _ in range(3)]
for i, c in enumerate(deck):
    key(c.e, 1, location=(-4.85, -.1, 1.7), scale=Z0)
    f0 = F("b7", .1) + i * 24
    key(c.e, f0, scale=Z0, location=(-4.75, -.1, 1.6))
    key(c.e, f0 + 7, scale=ONE, location=(-4.55, -.1, 1.9))
    key(c.e, f0 + 20, location=(-.75 - i * .85, -.05, belt.top + .02))
    wave(b_, [(f0 - 3, 30), (f0 + 5, 8), (f0 + 16, 62), (f0 + 21, 30)])
t3 = sign("每輪 ≤ 3 題", 1.2, TXT, (-2.2, -.2, 2.5))
show(t3, F("b7", .55))
hide(ts, F("b7", 0))
hide(t3, F("b8", .1))
# b8 rollout：一張卡跑完＝一枚硬幣
jr.enter(F("b8", .12))
key(deck[0].e, F("b8", .3), location=deck[0].e.location)
key(deck[0].e, F("b8", .5), location=(-.35, -.05, belt.top + .02), scale=ONE)
key(deck[0].e, F("b8", .56), scale=Z0)
drop_coin(jr, 0, F("b8", .62), (-1.5, -1.5, .1))
tr = label("rollout", 1.3, COST, (0, -.2, jr.H + .75), jr.lift, "jar", plate=True)
show(tr, F("b8", .78))
# b9 修理臂也花 rollout；上限刻度
reach(ar, [(F("b9", .0), -30, 25), (F("b9", .12), -78, 72), (F("b9", .2), -78, 58), (F("b9", .28), -78, 72), (F("b9", .45), -30, 25)])
for i in range(3):
    drop_coin(jr, 1 + i, F("b9", .16) + i * 14, (-1.5, -1.5, .1))
hide(tr, F("b9", .56))
cp = label("上限", 1.4, BAD, (0, -.2, jr.H + .95), jr.lift, "jar", plate=True)
show(cp, F("b9", .62))
# b9b 小調看罐子
look(b_, [(F("b9b", 0), 0), (F("b9b", .25), 55), (F("b9b", 1), 55)])
wave(b_, [(F("b9b", 0), 30), (F("b9b", .3), -5), (F("b9b", 1), 5)])
for i in range(2):
    drop_coin(jr, 4 + i, F("b9b", .35) + i * 20, (-1.5, -1.5, .1))

cam("b1", 0, -14, 8)
cam("b2", .1, 16, 9)
cam("b3", .5, 6, 6)
cam("b4", .5, -12, 14)
cam("b5", .6, 16, 10)
cam("b6", .4, -18, 9)
cam("b7", .6, -10, 20)
cam("b8", .6, 12, 13)
cam("b9", .6, 20, 8)
cam("b9b", 1, -6, 17)
st.finish()
