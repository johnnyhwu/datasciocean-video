"""sc07 Softmax 輪盤（s1c、s2）：臂 X 0.80 vs 臂 Y 0.35，溫度 0.15 → 95.3%／4.7%。平躺的大輪盤，鏡頭繞行後升高。
Y 格從「照分數比例」縮成 4.7% 只演形狀，不標比例數字。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

st = Stage("sc07", "teal", center=1.2)
F, cam = st.F, st.cam
py = lerp_at([(F("s1c", .4), .35 / 1.15), (F("s1c", .9), .047)])
YA = 62                                                          # Y 格中心角（右後方，鏡頭看得到）
w = Wheel("wheel", 0, 0, .55, 2.5, [PATTERN, PRIORITY], lambda f: (py(f), 1 - py(f)), tilt=0, on=True, start=YA)
p = w.p
sg = [("約 20 倍", 1.6, GOLD, (-1.3, 2.75, 1.35), F("s1c", .72)), ("5%", 1.7, PATTERN, (3.0 * math.cos(rad(YA)) + .3, 3.0 * math.sin(rad(YA)) + .0, 1.15), F("s2", .72)),
      ("95%", 2.0, PRIORITY, (-2.75, -3.05, .42), F("s2", .3))]
for t, s_, c, loc, f in sg:
    show(sign(t, s_, c, loc, "wheel"), f)      # 同一群：字在輪緣外，遮擋用眼睛確認
bl = p.add(ball("Ball", .16, (0, 0, 0), mt("#FFF6E6", .12, .5)))
f0, f1 = F("s1c", .0, -4), F("s2", .55)
a0, a1 = rad(YA + 40), rad(YA + 180 + 360 * 5)
RB, Z = 2.22, .55 + .2 + .16
for f in range(1, st.FRAMES + 1, 2):
    u = min(1, max(0, (f - f0) / (f1 - f0)))
    a = a0 + (a1 - a0) * (1 - (1 - u) ** 2.2)
    r = RB - .7 * max(0, (u - .85) / .15) ** 2
    key(bl, f, location=(r * math.cos(a), r * math.sin(a), Z + .07 * abs(math.sin(u * 40)) * (1 - u)))
cam("s1c", 0, -28, 12)
cam("s1c", .9, 14, 19)
cam("s2", .5, 24, 26)
cam("s2", 1, 6, 30)
st.finish()
