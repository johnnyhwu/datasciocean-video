"""sc01（3D 高光，Blender）：兩疊橘色硬幣塔，同一面 58.5% 金旗；$298（動態選題）vs $1,360（隨機順序）。

時間對齊 videos/<id>/timeline.json 的 sc01（h1、h2）。高度比 55／12＝4.58 ≈ 1,360／298＝4.56（cost c8「約 4.6 倍」）。
第一格就是完整構圖（兩塔、58.5% 旗、$298 都在），右塔在 h2 唸到「1,360」前長高。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from common import (COST, GOLD, MUTED, PRIORITY, TXT, area_light, args, billboard, camera, ease_all,  # noqa: E402
                    emission, floor, key, mat, render, reset, text, timeline_scene)

OUT, FRAMES, PREVIEW = args()
sc = reset(FRAMES, PREVIEW)
T = timeline_scene("sc01")
S = {s["id"]: s for s in T["sentences"]}


def F(sec):
    return max(1, round(sec * 30) + 1)


def A(sid, frac):
    s = S[sid]
    return s["start"] + frac * (s["end"] - s["start"])


floor()
# 遠處一圈弧形背板（程式建模），被燈打出由亮到暗的漸層，讓背景有深度（不是外部 HDRI）
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=26, depth=30, location=(0, 8, 0), end_fill_type="NOTHING")
cyc = bpy.context.object
cyc.data.materials.append(mat("Cyc", "#0B4450", rough=0.9, emit=1.0, emit_color="#032027"))

coin_m = mat("Coin", COST, metallic=0.75, rough=0.28, emit=0.18)
rim_m = mat("CoinRim", "#C9783F", metallic=0.8, rough=0.35)
TH, R = 0.085, 0.55
XL, XR = -1.35, 1.35
NL, NR0, NR = 12, 12, 55


def coin(x, z):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=TH * 0.92, location=(x, 0, z))
    c = bpy.context.object
    c.data.materials.append(coin_m)
    bev = c.modifiers.new("Bevel", "BEVEL")
    bev.width, bev.segments = 0.018, 2
    c.rotation_euler[2] = (x * 7 + z * 13) % 1.0
    return c


for i in range(NL):
    coin(XL + 0.02 * math.sin(i * 1.7), TH * (i + 0.5))
rc = [coin(XR + 0.02 * math.sin(i * 2.3), TH * (i + 0.5)) for i in range(NR)]

# 右塔：第 13 枚以後在 h2 前 40% 一枚枚掉下來
g0, g1 = A("h2", 0.02), A("h2", 0.40)
drops = {}
for k, c in enumerate(rc[NR0:]):
    t = g0 + (g1 - g0) * (k / (NR - NR0 - 1)) ** 0.9
    z = c.location.z
    f = F(t)
    drops[k + NR0] = f
    key(c, 1, location=(c.location.x, 0, z + 40))
    key(c, f - 6, location=(c.location.x, 0, z + 9))
    key(c, f, location=(c.location.x, 0, z))
    ease_all(c, "LINEAR")


def top(n):
    return TH * n


# 58.5% 金旗：兩塔頂各一面
pole_m = mat("Pole", "#D9C7A0", metallic=0.6, rough=0.3)
flag_m = emission("Flag", GOLD, 1.0)


def flag(x, z):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.025, depth=1.0, location=(x, 0, z + 0.5))
    pole = bpy.context.object
    pole.data.materials.append(pole_m)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x + 0.5, -0.01, z + 0.66), rotation=(math.radians(90), 0, 0))
    fl = bpy.context.object
    fl.scale = (1.0, 0.44, 1)
    fl.data.materials.append(flag_m)
    lab = text("58.5%", 0.3, "#032027", (x + 0.5, -0.03, z + 0.66), name=f"F585_{x}")
    g = bpy.data.objects.new(f"Flag_{x}", None)
    bpy.context.collection.objects.link(g)
    for o in (pole, fl, lab):
        o.parent = g
        o.location.z -= z
        o.location.x -= x
    g.location = (x, 0, z)
    return g


fl = flag(XL, top(NL))
fr = flag(XR, top(NR0))
key(fr, 1, location=(XR, 0, top(NR0)))
for n, f in sorted(drops.items()):
    if n % 4 == 0 or n == NR - 1:
        key(fr, f, location=(XR, 0, top(n + 1)))
ease_all(fr, "LINEAR")

cam, tgt = camera((0.0, -8.6, 1.05), (0.0, 0, 1.15), lens=38)
key(cam, 1, location=(0.0, -8.6, 1.05))
key(tgt, 1, location=(0.0, 0, 1.15))
key(cam, F(A("h1", 0.98)), location=(0.25, -7.9, 1.3))
key(tgt, F(A("h1", 0.98)), location=(0.1, 0, 1.3))
key(cam, F(A("h2", 0.55)), location=(1.8, -10.9, 3.3))
key(tgt, F(A("h2", 0.55)), location=(0.3, 0, 2.45))
key(cam, FRAMES, location=(2.2, -11.6, 3.6))
key(tgt, FRAMES, location=(0.3, 0, 2.5))

# 數字與名牌（面向鏡頭）
l298 = text("$298", 0.5, GOLD, (XL - 1.35, 0, top(NL) + 0.45), name="L298", extrude=0.01)
q = text("?", 0.55, TXT, (XR + 0.95, 0, top(NR0) + 0.35), name="Q")
l1360 = text("$1,360", 0.5, COST, (XR + 1.45, 0, top(NR) - 0.25), name="L1360", extrude=0.01)
f1360 = F(A("h2", 0.40))
key(q, 1, scale=(1, 1, 1))
key(q, max(2, F(g0)), scale=(1, 1, 1))
key(q, F(g0) + 6, scale=(0.001, 0.001, 0.001))
key(l1360, 1, scale=(0.001, 0.001, 0.001))
key(l1360, f1360 - 1, scale=(0.001, 0.001, 0.001))
key(l1360, f1360 + 8, scale=(1.12, 1.12, 1.12))
key(l1360, f1360 + 14, scale=(1, 1, 1))
f298 = F(A("h2", 0.82))
key(l298, 1, scale=(1, 1, 1))
key(l298, f298, scale=(1, 1, 1))
key(l298, f298 + 7, scale=(1.18, 1.18, 1.18))
key(l298, f298 + 15, scale=(1, 1, 1))

nl = text("動態選題", 0.3, PRIORITY, (XL - 1.35, 0, 0.55), name="NameL", strength=1.2)
nr = text("隨機順序", 0.3, MUTED, (XR + 1.4, 0, 0.55), name="NameR", strength=1.2)
cap = text("GAIA2・驗證集", 0.034, MUTED, (-0.6, -0.2, -1.5), name="Cap", align="LEFT")
cap.rotation_euler = (0, 0, 0)
cap.parent = cam
for o in (l298, q, l1360, nl, nr):  # 固定朝向鏡頭路線的平均方向；鏡頭拉遠時字一起放大，維持可讀
    o.rotation_euler = (math.radians(90), 0, math.radians(8))
    s0 = tuple(o.scale)
    key(o, F(A("h2", 0.30)), scale=s0) if o not in (q, l1360, l298) else None
for o in (nl, nr):
    key(o, F(A("h2", 0.60)), scale=(1.45, 1.45, 1.45))

area_light((-4, -6, 7), 900, "#FFE9C8", size=7, rot=(math.radians(50), 0, math.radians(-30)))
area_light((5, -3, 5), 500, "#9FE3FF", size=5, rot=(math.radians(60), 0, math.radians(40)))
area_light((0, 6, 6), 400, "#FFB070", size=8, rot=(math.radians(-60), 0, 0))

render(OUT, FRAMES)
