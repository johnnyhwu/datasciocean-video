"""縮圖 A（3D，Blender）：sc01 同一組道具——矮塔 $298（動態選題）vs 高塔 $1,360（隨機順序），兩塔同插 58.5% 金旗；
左上大字「先修哪一題？」。輸出 <work>/thumb-a.png（1920×1080）。畫面字詞：先修哪一題？、$298、$1,360、58.5%（4 組）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from common import COST, GOLD, PRIORITY, TXT, area_light, args, camera, emission, floor, mat, reset, text  # noqa: E402

OUT, _, PREVIEW = args()
sc = reset(1, PREVIEW)
sc.frame_end = 1
if hasattr(sc.eevee, "taa_render_samples"):
    sc.eevee.taa_render_samples = 96

floor(rough=0.3)
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=26, depth=30, location=(0, 8, 0), end_fill_type="NOTHING")
bpy.context.object.data.materials.append(mat("Cyc", "#0B4450", rough=0.9, emit=1.0, emit_color="#032027"))

coin_m = mat("Coin", COST, metallic=0.75, rough=0.26, emit=0.2)
cheap_m = mat("CoinCheap", COST, metallic=0.75, rough=0.26, emit=0.35)
TH, R = 0.085, 0.55
XL, XR = 1.6, 4.3
NL, NR = 12, 55


def coin(x, z, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=TH * 0.92, location=(x, 0, z))
    c = bpy.context.object
    c.data.materials.append(m)
    bev = c.modifiers.new("Bevel", "BEVEL")
    bev.width, bev.segments = 0.018, 2
    c.rotation_euler[2] = (x * 7 + z * 13) % 1.0


for i in range(NL):
    coin(XL + 0.02 * math.sin(i * 1.7), TH * (i + 0.5), cheap_m)
for i in range(NR):
    coin(XR + 0.025 * math.sin(i * 2.3), TH * (i + 0.5), coin_m)

pole_m = mat("Pole", "#D9C7A0", metallic=0.6, rough=0.3)
flag_m = emission("Flag", GOLD, 1.3)


def flag(x, z):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.045, depth=1.6, location=(x, 0, z + 0.8))
    bpy.context.object.data.materials.append(pole_m)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x + 1.0, -0.01, z + 1.2), rotation=(math.radians(90), 0, 0))
    fl = bpy.context.object
    fl.scale = (2.0, 0.8, 1)
    fl.data.materials.append(flag_m)
    text("58.5%", 1.25, "#032027", (x + 1.0, -0.02, z + 1.2))


flag(XL, TH * NL)
flag(XR, TH * NR)

# 金色虛線：兩面旗同一個高度（同樣準確率）——用一排小方塊排成的虛線，連接兩塔
dash_m = emission("Dash", GOLD, 1.0)

rot = (math.radians(90), 0, math.radians(12))
l298 = text("$298", 1.7, PRIORITY, (XL - 2.35, -0.6, 0.75), extrude=0.02, strength=1.3)
l1360 = text("$1,360", 1.45, COST, (XR + 2.6, 0, TH * NR - 2.2), extrude=0.02, strength=1.15)

cam, tgt = camera((2.2, -13.6, 2.4), (2.2, 0, 2.55), lens=34)

# 大字：掛在鏡頭上（永遠正對、不透視變形）
hl = text("先修", 0.26, TXT, (-0.49, 0.13, -1.0), align="LEFT", strength=1.2)
hl2 = text("哪一題？", 0.26, GOLD, (-0.49, 0.02, -1.0), align="LEFT", strength=1.3)
for o in (hl, hl2):
    o.rotation_euler = (0, 0, 0)
    o.parent = cam

area_light((-4, -6, 7), 1000, "#FFE9C8", size=7, rot=(math.radians(50), 0, math.radians(-30)))
area_light((7, -3, 5), 600, "#9FE3FF", size=5, rot=(math.radians(60), 0, math.radians(40)))
area_light((2, 6, 6), 500, "#FFB070", size=8, rot=(math.radians(-60), 0, 0))
area_light((XL, -2.5, 3.0), 160, "#7FF5DF", size=2, rot=(math.radians(70), 0, 0))

OUT.mkdir(parents=True, exist_ok=True)
sc.frame_set(1)
sc.render.filepath = str(OUT / "thumb-a.png")
bpy.ops.render.render(write_still=True)
