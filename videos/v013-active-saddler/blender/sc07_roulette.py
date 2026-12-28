"""sc07（3D 高光，Blender）：Softmax 輪盤。臂 X 0.80（青）vs 臂 Y 0.35（紫），溫度 0.15。

時間對齊 timeline.json 的 sc07（s1c、s2）：
- s1c「分差才 0.45，到了這個溫度下，卻被放大成約 20 倍」：Y 那一格從「照分數比例」的寬度縮成 Softmax 的 4.7%（只演形狀，不標比例數字）。
- s2「X 大約 95%，Y 還留著將近 5%」：小球沿邊滾、落進 X；95%、5% 依序亮出。
數字只用 script.json 的 screen（已過查核，scoring c6：95.3%／4.7%，說明用數值）。開頭與結尾各淡 0.4 秒到底色（build.py）。
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from common import (GOLD, PATTERN, PRIORITY, TXT, area_light, args, camera, emission, floor, key, mat,  # noqa: E402
                    render, reset, text, timeline_scene)

OUT, FRAMES, PREVIEW = args()
sc = reset(FRAMES, PREVIEW)
T = timeline_scene("sc07")
S = {s["id"]: s for s in T["sentences"]}


def F(sec):
    return max(1, round(sec * 30) + 1)


def A(sid, frac):
    s = S[sid]
    return s["start"] + frac * (s["end"] - s["start"])


floor(rough=0.55)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=26, depth=30, location=(0, 0, 0), end_fill_type="NOTHING")
bpy.context.object.data.materials.append(mat("Cyc", "#0B4450", rough=0.9, emit=1.0, emit_color="#032027"))

R0, R1, H = 0.35, 2.4, 0.18
# 底座與外圈
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=R1 + 0.28, depth=0.22, location=(0, 0, 0.11))
bpy.context.object.data.materials.append(mat("Base", "#0B2C33", metallic=0.4, rough=0.35))
bpy.ops.mesh.primitive_torus_add(major_radius=R1 + 0.2, minor_radius=0.07, location=(0, 0, 0.3))
bpy.context.object.data.materials.append(mat("Rim", "#D9C7A0", metallic=0.85, rough=0.25))
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=R0, depth=0.3, location=(0, 0, 0.33))
bpy.context.object.data.materials.append(mat("Hub", "#D9C7A0", metallic=0.85, rough=0.25))

mx = mat("SecX", PRIORITY, metallic=0.15, rough=0.35, emit=0.35)
my = mat("SecY", PATTERN, metallic=0.15, rough=0.35, emit=0.35)


def wedge_mesh(name, m):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m)
    return ob


WX, WY = wedge_mesh("WX", mx), wedge_mesh("WY", my)
PY0 = 0.35 / (0.80 + 0.35)      # 照分數比例的寬度（只演形狀，不上畫面）
PY1 = 0.047                      # Softmax 後（scoring c6）
YC = math.radians(90)            # Y 格的中心角（正面偏上，鏡頭看得到）
GAP = math.radians(0.8)


def build(ob, a0, a1):
    bm = bmesh.new()
    n = max(4, int(abs(a1 - a0) / math.radians(2)))
    top, bot = [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for r, lst in ((R0, None), (R1, None)):
            pass
        top.append((bm.verts.new((R0 * math.cos(a), R0 * math.sin(a), 0.24 + H)), bm.verts.new((R1 * math.cos(a), R1 * math.sin(a), 0.24 + H))))
        bot.append((bm.verts.new((R0 * math.cos(a), R0 * math.sin(a), 0.24)), bm.verts.new((R1 * math.cos(a), R1 * math.sin(a), 0.24))))
    for i in range(n):
        (ti, to), (tj, tk) = top[i], top[i + 1]
        (bi, bo), (bj, bk) = bot[i], bot[i + 1]
        bm.faces.new((ti, to, tk, tj))
        bm.faces.new((to, bo, bk, tk))
        bm.faces.new((ti, tj, bj, bi))
    for (t_in, t_out), (b_in, b_out) in ((top[0], bot[0]), (top[-1], bot[-1])):
        bm.faces.new((t_in, t_out, b_out, b_in))
    bm.normal_update()
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


f_s0, f_s1 = F(A("s1c", 0.40)), F(A("s1c", 0.95))


def py_at(f):
    u = min(1, max(0, (f - f_s0) / max(1, f_s1 - f_s0)))
    u = u * u * (3 - 2 * u)
    return PY0 + (PY1 - PY0) * u


def update(scene, *_):
    py = py_at(scene.frame_current)
    half = math.pi * py
    build(WY, YC - half + GAP, YC + half - GAP)
    build(WX, YC + half + GAP, YC - half + 2 * math.pi - GAP)


bpy.app.handlers.frame_change_pre.append(update)
update(sc)

# 小球：s2 開頭沿外圈滾，減速落進 X（Y 格正對面）
ball_m = mat("Ball", "#FFF6E6", metallic=0.3, rough=0.15, emit=0.4)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0, 0, 0))
ball = bpy.context.object
ball.data.materials.append(ball_m)
fb0, fb1 = F(A("s2", 0.0)) - 6, F(A("s2", 0.55))
RB = R1 - 0.22
a_end = YC + math.pi + 2 * math.pi * 3          # 轉 3 圈多，停在 Y 的正對面（X 的中央）
for f in range(1, FRAMES + 1):
    if f < fb0:
        a, z = YC + math.pi * 0.6, 0.24 + H + 0.13
    else:
        u = min(1.0, (f - fb0) / max(1, fb1 - fb0))
        e = 1 - (1 - u) ** 3
        a = YC + math.pi * 0.6 + (a_end - YC - math.pi * 0.6) * e
        z = 0.24 + H + 0.13 + 0.06 * abs(math.sin(u * 9)) * (1 - u)
    if f == 1 or f >= fb0 - 1:
        key(ball, f, location=(RB * math.cos(a), RB * math.sin(a), z))

# 文字：外圈標籤斜立面向鏡頭路線；95%／5% 平貼在格子上（深色字，俯視時讀得清楚）
def lab(body, size, color, loc, f_in, name, rot, strength=1.25):
    t = text(body, size, color, loc, name=name, strength=strength)
    t.rotation_euler = rot
    key(t, 1, scale=(0.001, 0.001, 0.001))
    key(t, max(2, f_in - 1), scale=(0.001, 0.001, 0.001))
    key(t, f_in + 7, scale=(1.1, 1.1, 1.1))
    key(t, f_in + 12, scale=(1, 1, 1))
    return t


STAND = (math.radians(65), 0, math.radians(30))
FLAT = (0, 0, math.radians(62))
TOPZ = 0.24 + H + 0.012
lab("X 0.80", 0.72, PRIORITY, (-3.4, -2.0, 0.7), F(A("s1c", 0.0)) + 8, "LX", STAND)
lab("Y 0.35", 0.62, PATTERN, (1.4, R1 + 1.7, 1.0), F(A("s1c", 0.0)) + 14, "LY", STAND)
lab("約 20 倍", 0.8, GOLD, (3.0, 1.2, 1.4), F(A("s1c", 0.78)), "L20", STAND)
lab("溫度 0.15", 0.5, TXT, (-2.4, 2.8, 1.2), F(A("s1c", 0.0)) + 2, "LT", STAND)
lab("95%", 1.0, "#032027", (0.35, -1.15, TOPZ), F(A("s2", 0.12)), "L95", FLAT, strength=1.0)
lab("5%", 0.6, PATTERN, (-0.15, R1 + 0.85, 0.32), F(A("s2", 0.62)), "L5", FLAT, strength=1.4)

# 鏡頭：低角度繞行 → 升到接近俯視
cam, tgt = camera((0, -8.2, 2.2), (0, 0, 0.5), lens=35)
D = FRAMES
pts = [(1, -100, 18, 12.0), (F(A("s1c", 0.9)), -72, 34, 12.0), (F(A("s2", 0.55)), -42, 63, 12.6), (D, -30, 74, 12.8)]
for f, az, el, dist in pts:
    a, e = math.radians(az), math.radians(el)
    key(cam, f, location=(dist * math.cos(e) * math.cos(a), dist * math.cos(e) * math.sin(a), dist * math.sin(e) + 0.4))
key(tgt, 1, location=(0, 0, 0.45))
key(tgt, D, location=(0, 0.2, 0.3))

area_light((-4, -5, 7), 450, "#FFE9C8", size=6, rot=(math.radians(45), 0, math.radians(-35)))
area_light((5, 2, 6), 450, "#9FE3FF", size=5, rot=(math.radians(-40), math.radians(30), 0))
bpy.ops.object.light_add(type="POINT", location=(0, 0, 2.2))
bpy.context.object.data.energy = 120
bpy.context.object.data.color = (1.0, 0.85, 0.6)

render(OUT, FRAMES)
