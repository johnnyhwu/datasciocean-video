"""sc01＋sc02（h1–h6）全 3D：同一個「Agent 修理廠」裡一鏡到底，build.py 再切成 sc01.mp4／sc02.mp4。

時間對齊 timeline.json；數字與文字只用查核過的 screen。55／12 枚＝4.58 ≈ 1,360／298。
舞臺升降機：不在焦點的主體降到地板下（不是被畫面邊緣切掉），所以推近時也能守住 Safe-Frame。

- h1 低角度雙塔　- h2 右柱從底座升到 55 枚，鏡頭升高拉遠
- h3 修理臂在中間，先彎向左塔、再彎向右塔；鏡頭從右側繞到左側
- h4 右塔與修理臂降下，推近左塔：補丁＋價籤 +45%
- h5 右塔升回，拉遠、從左繞到右；錘錘垂下，繩子捲成「？」
- h6 兩塔降下，推近題卡桌：金夾子夾起一張，「先修哪一題」
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from common import COST, GOLD, HARNESS, MUTED, PRIORITY, TXT, args, render, reset, text, timeline_scene  # noqa: E402
from studio import (ball, box, brushed, camera_rig, coin_mat, cyclorama, cyl, dust, exclude_from_lights, frosted_glass, glow, interp,  # noqa: E402
                    link, matte, metal, render_setup, smooth, three_point, workshop_backdrop, world_bg)
import safeframe  # noqa: E402

OUT, FRAMES, PREVIEW = args()
CHECK = "--check" in sys.argv
sc = reset(FRAMES, PREVIEW)
render_setup(sc, PREVIEW, samples=12)
world_bg(sc)
T1, T2 = timeline_scene("sc01"), timeline_scene("sc02")
OFF2 = T1["frames"] / 30
S = {s["id"]: (s["start"], s["end"]) for s in T1["sentences"]}
S.update({s["id"]: (s["start"] + OFF2, s["end"] + OFF2) for s in T2["sentences"]})
END = FRAMES - 10
Z0 = (0.001,) * 3
ONE = (1, 1, 1)
rad = math.radians


def FA(sid, frac):
    a, b = S[sid]
    return max(1, min(FRAMES, round((a + frac * (b - a)) * 30) + 1))


def key(ob, f, **kw):
    for k, v in kw.items():
        setattr(ob, k, v)
        ob.keyframe_insert(data_path=k, frame=f)


def empty(name, loc=(0, 0, 0), par=None):
    e = link(bpy.data.objects.new(name, None))
    e.location = loc
    e.parent = par
    return e


def put(ob, par, group):
    """以父物件的局部座標擺放（建的時候 location 就是局部座標）。"""
    ob.parent = par
    ob["safe"] = group
    return ob


def label(body, size, color, loc, par, group, strength=1.1, extrude=0.01):
    return put(text(body, size, color, loc, name=f"T_{group}_{body}", strength=strength, extrude=extrude), par, group)


def plate(t, group, color, pad=(0.13, 0.09)):
    """字的實體招牌底板：擋住背後的扳手與層架，字永遠落在乾淨底色上。掛在字底下，跟著縮放。"""
    bpy.context.view_layer.update()
    xs, ys = [c[0] for c in t.bound_box], [c[1] for c in t.bound_box]
    w, h = max(xs) - min(xs) + 2 * pad[0], max(ys) - min(ys) + 2 * pad[1]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    put(box("Sign", (w, h, 0.05), (cx, cy, -0.06), sign_m, bev=0.02), t, group)
    put(box("SignLine", (w - 0.1, 0.02, 0.012), (cx, cy - h / 2 + 0.03, -0.028), glow(f"SL{color}", color, 1.6), bev=0), t, group)


def pop(ob, f, f_out=None):
    key(ob, 1, scale=Z0)
    key(ob, f, scale=Z0)
    key(ob, f + 8, scale=(1.1,) * 3)
    key(ob, f + 13, scale=ONE)
    if f_out:
        key(ob, f_out, scale=ONE)
        key(ob, f_out + 8, scale=Z0)


def pulse(ob, f):
    key(ob, f, scale=ONE)
    key(ob, f + 6, scale=(1.15,) * 3)
    key(ob, f + 14, scale=ONE)


def lift_z(ob, steps):
    """升降機：[(格, z)]，兩點之間平滑移動。"""
    x, y = ob.location.x, ob.location.y
    for f, z in steps:
        key(ob, f, location=(x, y, z))


sign_m = matte("SignM", "#06222A", 0.6)
CYC = cyclorama()
workshop_backdrop()
three_point(center=(0, 0, 2.0), scale=1.25)
exclude_from_lights(CYC, ("RimL", "RimR"))
dust(n=90, frames=FRAMES)

# ---------------- 塔 ----------------
XL, XR, PZ, TH, R = -1.6, 1.6, 0.52, 0.062, 0.48
NL, NR = 12, 55
DOWN_L, DOWN_R = -4.0, -7.0
steel = brushed("Plinth", "#2B3F46", rough=0.32)
bolt_m = metal("Bolt", "#8FA3A8", 0.3)
coin_m = coin_mat("Coin", COST)
pole_m = metal("Pole", "#E2D3B0", 0.22)
flag_m = metal("FlagM", GOLD, 0.35, emit=0.55)


def coin_mesh():
    """車床式硬幣：外圈凸緣、內面凹陷、倒角邊。所有硬幣共用一個 mesh。"""
    h = TH * 0.46
    prof = [(0, h - .012), (R * .78, h - .012), (R * .82, h), (R * .96, h), (R, h - .012),
            (R, -h + .012), (R * .96, -h), (R * .82, -h), (R * .78, -h + .012), (0, -h + .012)]
    n, vs, fs = 96, [], []
    for i in range(n):
        a = math.tau * i / n
        vs += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    m = len(prof)
    for i in range(n):
        j = (i + 1) % n
        fs += [(i * m + k, i * m + k + 1, j * m + k + 1, j * m + k) for k in range(m - 1)]
    me = bpy.data.meshes.new("Coin")
    me.from_pydata(vs, [], fs)
    me.validate()
    me.materials.append(coin_m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=rad(50))
    return me


COIN = coin_mesh()


def tower(x, name, color, g, n, side):
    root = empty(f"Lift{g}", (x, 0, 0))
    put(box(f"Plinth{g}", (1.9, 1.6, PZ), (0, 0, PZ / 2), steel, bev=0.05, segs=4), root, g)
    put(box(f"Strip{g}", (1.7, 0.02, 0.03), (0, -0.81, 0.035), glow(f"G{g}", color, 2.5), bev=0), root, g)
    for dx in (-0.85, 0.85):
        put(cyl("Bolt", 0.03, 0.02, (dx, -0.81, PZ - 0.08), bolt_m, rot=(rad(90), 0, 0), verts=16), root, g)
    label(name, 0.88, color, (0, -0.83, 0.3), root, g)
    col = empty(f"Col{g}", (0, 0, PZ), root)          # 硬幣柱＋旗：整根一起升降
    for i in range(n):
        c = link(bpy.data.objects.new(f"Coin{g}{i}", COIN))
        c.location = (0.012 * math.sin(i * 1.7), 0.01 * math.cos(i * 2.3), TH * (i + 0.5))
        c.rotation_euler[2] = i * 0.61
        put(c, col, f"col{g}")
    z = TH * n
    put(cyl("Pole", 0.026, 1.0, (0, 0, z + 0.5), pole_m, verts=20), col, f"flag{g}")
    put(ball("Knob", 0.05, (0, 0, z + 1.02), pole_m), col, f"flag{g}")
    put(box("FlagPlate", (1.66, 0.04, 0.58), (side * 0.86, 0, z + 0.7), flag_m, bev=0.015), col, f"flag{g}")
    ft = text("58.5%", 1.2, "#032027", (side * 0.86, -0.03, z + 0.69), name=f"F585{g}")
    put(ft, col, f"flag{g}")
    return root, col


LL, colL = tower(XL, "動態選題", PRIORITY, "L", NL, -1)
LR, colR = tower(XR, "隨機順序", MUTED, "R", NR, 1)
hid = PZ - TH * (NR - NL)                              # 一開始只露出 12 枚，其餘藏在底座與地板下
key(colR, 1, location=(0, 0, hid))
key(colR, FA("h2", 0.03), location=(0, 0, hid))
key(colR, FA("h2", 0.42), location=(0, 0, PZ))

p298 = label("$298", 1.6, GOLD, (-0.86, 0, PZ + TH * NL + 1.6), LL, "p298")
plate(p298, "p298", GOLD)
key(p298, 1, scale=ONE)
for s_, fr in (("h2", 0.82), ("h4", 0.12), ("h5", 0.55)):
    pulse(p298, FA(s_, fr))
q = label("?", 1.7, TXT, (0.86, 0, PZ + TH * NL + 1.6), LR, "q")
plate(q, "q", TXT)
key(q, 1, scale=ONE)
key(q, FA("h2", 0.0), scale=ONE)
key(q, FA("h2", 0.0) + 7, scale=Z0)
p1360 = label("$1,360", 1.6, COST, (1.55, 0, PZ + TH * NR - 0.4), LR, "p1360")
plate(p1360, "p1360", COST)
pop(p1360, FA("h2", 0.40))
cap = label("GAIA2・驗證集", 0.62, "#B9D3D0", (0, 0, 2.95), None, "cap")
key(cap, 1, scale=ONE)
key(cap, FA("h2", 0.0), scale=ONE)
key(cap, FA("h2", 0.0) + 8, scale=Z0)

# 升降：h4 只留左塔；h5 兩塔都在；h6 都降下
lift_z(LR, [(1, 0), (FA("h3", 1.0) - 6, 0), (FA("h4", 0.17), DOWN_R), (FA("h4", 1.0) + 2, DOWN_R), (FA("h5", 0.26), 0),
            (FA("h5", 1.0), 0), (FA("h6", 0.15), DOWN_R)])
lift_z(LL, [(1, 0), (FA("h5", 1.0), 0), (FA("h6", 0.13), DOWN_L)])

# ---------------- 修理臂（h3） ----------------
dark = brushed("ArmSteel", "#4A6670", rough=0.28)
joint_m = metal("Joint", "#C4D3D6", 0.2)
accent = glow("ArmGlow", HARNESS, 3.5)
AZ = -5.0
arm = empty("Arm", (0, 0.9, AZ))
put(cyl("Base", 0.5, 0.3, (0, 0, 0.15), dark, bev=0.04), arm, "arm")
bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.025, major_segments=96, location=(0, 0, 0.31))
bpy.context.object.data.materials.append(accent)
put(smooth(bpy.context.object, 80), arm, "arm")
tur = empty("Turret", (0, 0, 0.3), arm)
put(box("Seg1", (0.3, 0.34, 1.5), (0, 0, 0.75), dark, bev=0.07, segs=4), tur, "arm")
for sx in (-0.17, 0.17):
    put(cyl("Piston", 0.035, 1.1, (sx, -0.2, 0.75), joint_m, verts=20), tur, "arm")
put(cyl("J1", 0.24, 0.42, (0, 0, 1.55), joint_m, rot=(0, rad(90), 0), bev=0.03), tur, "arm")
elb = empty("Elbow", (0, 0, 1.55), tur)
put(box("Seg2", (0.24, 0.26, 1.0), (0, 0, 0.55), dark, bev=0.06, segs=4), elb, "arm")
put(cyl("J2", 0.17, 0.34, (0, 0, 1.1), joint_m, rot=(0, rad(90), 0), bev=0.02), elb, "arm")
put(cyl("Tool", 0.13, 0.3, (0, 0, 1.32), dark, bev=0.02), elb, "arm")
put(cyl("Tip", 0.1, 0.06, (0, 0, 1.49), accent, bev=0.01), elb, "arm")
lift_z(arm, [(1, AZ), (FA("h3", 0.03), AZ), (FA("h3", 0.2), 0), (FA("h3", 1.0) - 6, 0), (FA("h4", 0.17), AZ)])
for f, a, b in ((1, 0, 0), (FA("h3", 0.24), 0, 0), (FA("h3", 0.38), -80, 38), (FA("h3", 0.58), -80, 38),
                (FA("h3", 0.76), 80, 38), (FA("h3", 0.95), 80, 38), (FA("h4", 0.12), 0, 0)):
    key(tur, f, rotation_euler=(0, 0, rad(a)))
    key(elb, f, rotation_euler=(rad(b), 0, 0))

# ---------------- 補丁＋價籤（h4） ----------------
PC = (0.55, -0.3, 1.78)
patch = empty("Patch", PC)
glass = frosted_glass("PatchGlass", HARNESS, rough=0.25, emit=0.4)
edge = glow("PatchEdge", "#9FDCFF", 1.6)
stitches = []
put(box("Tile", (0.95, 0.12, 0.95), (0, 0, 0), glass, bev=0.1, segs=5), patch, "patch")
for k in range(4):                                     # 四邊縫線
    a = k * math.pi / 2
    for d in (-0.27, -0.09, 0.09, 0.27):
        x, z = d * math.cos(a) - 0.38 * math.sin(a), d * math.sin(a) + 0.38 * math.cos(a)
        stitches.append(put(box("Stitch", (0.1 if k % 2 == 0 else 0.025, 0.03, 0.025 if k % 2 == 0 else 0.1), (x, -0.075, z), edge, bev=0), patch, "patch"))
for z in (-0.12, 0.0, 0.12):                           # 補丁上的程式碼行
    put(box("Code", (0.4 - abs(z), 0.03, 0.035), (-0.03, -0.075, z), matte("CodeM", "#0B3A50", 0.4), bev=0), patch, "patch")
lp = label("每個補丁", 0.95, HARNESS, (0, -0.05, 0.78), patch, "patch")
plate(lp, "patch", HARNESS)
tagp = empty("TagPivot", (0, -0.02, -0.82), patch)
put(cyl("TagCord", 0.012, 0.3, (0, 0.01, 0.3), pole_m, verts=10), tagp, "patch")
put(box("Tag", (1.35, 0.05, 0.5), (0, 0, 0), metal("TagM", COST, 0.4, emit=0.5), bev=0.03), tagp, "patch")
t45 = text("+45%", 1.12, "#1A0E05", (0, -0.035, -0.01), name="T45")
put(t45, tagp, "patch")
f_p = FA("h4", 0.3)
pop(patch, f_p, FA("h4", 1.0))
key(patch, f_p, rotation_euler=(0, 0, rad(-70)))
key(patch, f_p + 20, rotation_euler=(0, 0, rad(6)))
key(patch, FA("h4", 1.0), rotation_euler=(0, 0, rad(-6)))
f45 = FA("h4", 0.76)
for i, st in enumerate(stitches):                      # 等價籤前一針一針縫上去
    fs = round(f_p + 16 + (f45 - 10 - f_p - 16) * i / len(stitches))
    key(st, 1, scale=Z0)
    key(st, fs, scale=Z0)
    key(st, fs + 5, scale=ONE)
key(tagp, 1, scale=Z0)                                 # 價籤縫好才掉出來，不掛空白牌
key(tagp, f45 - 3, scale=Z0)
key(tagp, f45 + 8, scale=ONE)
key(tagp, f45, rotation_euler=(0, 0, rad(180)))
key(tagp, f45 + 14, rotation_euler=(0, 0, 0))

# ---------------- 錘錘（h5） ----------------
brass = metal("Brass", GOLD, 0.2, emit=0.12)
PLZ = 2.55
plumb = empty("Plumb", (0, -0.4, 11))
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.34, radius2=0.02, depth=0.72, location=(0, 0, -0.36), rotation=(rad(180), 0, 0))
bpy.context.object.data.materials.append(brass)
put(smooth(bpy.context.object), plumb, "plumb")
put(cyl("Collar", 0.36, 0.12, (0, 0, 0.05), brass, bev=0.03), plumb, "plumb")
put(cyl("Neck", 0.13, 0.2, (0, 0, 0.2), brass, bev=0.03), plumb, "plumb")
eye_w, eye_b = glow("EyeW", "#FFF6E0", 1.0), matte("EyeB", "#08161A", 0.2)
for dx in (-0.12, 0.12):
    put(ball("Eye", 0.075, (dx, -0.24, -0.17), eye_w), plumb, "plumb")
    put(ball("Pupil", 0.036, (dx, -0.31, -0.17), eye_b), plumb, "plumb")
cu = bpy.data.curves.new("Rope", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth, cu.bevel_resolution = 0.034, 4
RQ, CZ = 0.36, 1.18                                    # 問號弧半徑與中心高
pts = [(-RQ, 9.0), (-RQ, CZ + 0.05)]
pts += [(RQ * math.cos(a), CZ + RQ * math.sin(a)) for a in [math.pi - i * math.pi * 1.35 / 28 for i in range(29)]]
pts += [(0.05, 0.72), (0.0, 0.58), (0.0, 0.28)]
sp = cu.splines.new("POLY")
sp.points.add(len(pts) - 1)
for p_, (x, z) in zip(sp.points, pts):
    p_.co = (x, 0, z, 1)
rope = link(bpy.data.objects.new("Rope", cu))
rope.data.materials.append(metal("RopeM", "#F2DDAE", 0.4, emit=0.5))
rope.parent = plumb                                    # 繩子本來就要從畫面上緣垂下，不做框內檢查
fi, fo = FA("h5", 0.27), FA("h5", 1.0) - 8
for f, z in ((1, 11), (fi, 11), (fi + 24, PLZ - 0.12), (fi + 32, PLZ), (fo, PLZ), (fo + 20, 11)):
    key(plumb, f, location=(0, -0.4, z))
for fr, a in ((0.42, 0), (0.5, -38), (0.64, -38), (0.74, 38), (0.9, 38), (0.97, 0)):
    key(plumb, FA("h5", fr), rotation_euler=(0, 0, rad(a)))
for o in plumb.children:                               # 唯一例外：錘錘從上緣進出場的約 1 秒
    if o.get("safe"):
        o["safe_win"] = f"{fi + 24}-{fo}"

# ---------------- 題卡桌（h6） ----------------
desk = empty("Desk", (0, -0.6, -3.0))
card_m, card_e = brushed("CardM", "#1D4A54", rough=0.42), glow("CardE", PRIORITY, 1.3)
gold_m = metal("Clamp", GOLD, 0.2, emit=0.1)
put(box("DeskTop", (4.6, 1.3, 0.3), (0, 0, 0.35), steel, bev=0.06, segs=4), desk, "desk")
put(box("DeskStrip", (4.3, 0.02, 0.03), (0, -0.655, 0.26), card_e, bev=0), desk, "desk")
CARDS = []
for i, x in enumerate((-1.7, -0.85, 0.0, 0.85, 1.7)):
    hero = i == 2
    c = empty(f"CardP{i}", (x, 0.25 if not hero else 0.1, 0.5), desk)
    c.rotation_euler = (rad(-8), 0, rad(-7 * (i - 2)))
    g = "hero" if hero else f"card{i}"
    CARDS.append(c)
    put(box("CardB", (0.7, 0.06, 0.92), (0, 0, 0.46), card_m, bev=0.04, segs=4), c, g)
    for z_ in (0.03, 0.89):
        put(box("CardL", (0.6, 0.02, 0.018), (0, -0.035, z_), card_e, bev=0), c, g)
    label("?", 1.55, GOLD if hero else MUTED, (0, -0.045, 0.52), c, g)
    if hero:
        HERO = c
        for sx in (-0.13, 0.13):
            put(box("Jaw", (0.09, 0.16, 0.34), (sx, 0, 0.98), gold_m, bev=0.02), c, g)
        put(box("Bridge", (0.42, 0.16, 0.1), (0, 0, 1.17), gold_m, bev=0.03), c, g)
        put(cyl("Rod", 0.04, 0.3, (0, 0, 1.36), gold_m, verts=24), c, g)
CARDS.pop(2)
for i, c in enumerate(CARDS):                          # 掃過題卡：一張張點名
    f0, (x, y, z) = round(FA("h6", 0.34) + i * 9), c.location
    for f, dz in ((1, 0), (f0, 0), (f0 + 7, 0.16), (f0 + 16, 0)):
        key(c, f, location=(x, y, z + dz))
lift_z(desk, [(1, -3.0), (FA("h5", 1.0), -2.3), (FA("h6", 0.222), 0)])   # 塔沒入地板時卡片就冒出來
fl = FA("h6", 0.62)
key(HERO, 1, location=(0, 0.1, 0.5), scale=ONE)
key(HERO, fl, location=(0, 0.1, 0.5), scale=ONE)
key(HERO, fl + 22, location=(0, -0.25, 1.0), scale=(1.12,) * 3)
q6 = label("先修哪一題", 2.0, GOLD, (0, -0.6, 3.14), None, "qlab", strength=1.15)
plate(q6, "qlab", GOLD)
pop(q6, FA("h6", 0.72))

# ---------------- 鏡頭（一鏡到底） ----------------
cam, tgt = camera_rig((0, -9, 1), (0, 0, 1), lens=35, fstop=0.7)
W = 0.92
CAMK = [  # 格、相機、目標、光圈
    (1, (-0.9, -9.2, 0.75), (0.0, 0, 1.2), .9),
    (FA("h1", 1.0), (0.5, -8.6, 1.0), (0.0, 0, 1.2), .9),
    (FA("h2", 0.42), (2.6, -13.3, 3.3), (0.25, 0, 2.1), .7),
    (FA("h2", 1.0), (3.6, -13.2, 3.0), (0.3, 0, 2.1), .7),
    (FA("h3", 0.95), (-3.2, -13.3, 1.9), (0.3, 0, 2.1), .7),
    (FA("h4", 0.28), (-1.9, -8.75, 1.95), (-0.7, 0, 1.27), 1.1),
    (FA("h4", 0.96), (0.5, -8.55, 1.65), (-0.7, 0, 1.27), 1.1),
    (FA("h5", 0.28), (-2.8, -13.5, 3.4), (0.25, 0, 2.1), .7),
    (FA("h5", 0.97), (2.4, -13.2, 2.2), (0.25, 0, 2.1), .7),
    (FA("h6", 0.38), (1.9, -10.2, 2.5), (0, -0.6, 1.5), 1.0),
    (END, (-0.6, -9.7, 1.8), (0, -0.6, 1.5), 1.0),
]
for f, cl, tl, fs in CAMK:
    key(cam, f, location=cl)
    key(tgt, f, location=tl)
    cam.data.dof.aperture_fstop = fs
    cam.data.dof.keyframe_insert("aperture_fstop", frame=f)

viol = safeframe.check(sc, step=1 if not PREVIEW else 20)
OUT.mkdir(parents=True, exist_ok=True)
rep = safeframe.write_report(OUT.parent / ("safeframe-hook.json" if not PREVIEW else "safeframe-hook-stills.json"), viol, FRAMES)
print("SAFEFRAME", rep["violations"])
for ln in rep["summary"]:
    print("  ", ln)
if CHECK:
    sys.stdout.flush()
    sys.exit(0)
if viol and not PREVIEW:
    print("Safe-Frame 有違規，不渲染")
    sys.exit(3)
sc.frame_set(1)
render(OUT, FRAMES)
