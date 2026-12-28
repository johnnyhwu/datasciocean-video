"""v013 Short 的直式 3D 場景（1080×1920，Blender 裡跑）：道具與自動鏡頭沿用長片 ../blender/，全部重新構圖。
SHORT_SEG=outro_yt|outro_social：主段後面接哪個片尾（同一個時間軸，格數＝main＋片尾）。字幕、箭頭由 build.py compose 疊上去。"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "blender"))
import rig  # noqa: E402
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402

SEG = os.environ.get("SHORT_SEG", "outro_yt")
TL = json.loads((HERE / "timeline.json").read_text())["segments"]
N0 = TL["main"]["frames"]
SENT = TL["main"]["sentences"] + [{**q, "start": q["start"] + N0 / 30, "end": q["end"] + N0 / 30} for q in TL[SEG]["sentences"]]
rig.timeline_scene = lambda sid: {"sentences": SENT}
safeframe.SAFE = (0.055, 0.845, 0.365, 0.815)     # 右 15%、上 12%＋小字、下方 22%＋燒入字幕
safeframe.MIN_TEXT = 0.024                       # 1920 高的 46 px


class VStage(Stage):
    ASPECT = 16 / 9

    def finish(self):
        self.sc.render.resolution_x, self.sc.render.resolution_y = (540, 960) if self.PREVIEW else (1080, 1920)
        self.bake(lens=46.0, dmin=7.0, dmax=30.0)
        print(f"SAFEFRAME 鏡頭距離 {self.cam_stats[0]:.1f}–{self.cam_stats[1]:.1f}；字 {sorted(rig.USED)}")
        if not self.PREVIEW and not os.environ.get("BL_CHECKED"):
            viol = safeframe.check_fast(self.sc, self.subj, self.frames, self.P, self.scl, self.pose.get)
            print("SAFEFRAME", len(viol))
            for ln in safeframe.summarize(viol):
                print("  ", ln)
            sys.stdout.flush()
            if viol and not self.CHECK:
                sys.exit(3)
        if self.CHECK:
            sys.exit(0)
        self.sc.frame_set(1)
        render(self.OUT, self.FRAMES)


st = VStage("short", "teal")
F, cam = st.F, st.cam


def pile(tag, x, c, n, cost, pc, on):
    p = Prop(tag, x, 0, TH * n + 2.7, on=on)
    plinth(p, 1.9, 1.5, .42, c)
    stack(p, n, (0, 0, .42), r=.62)
    p.cost = label(cost, 2.5, pc, (0, -.1, .42 + TH * n + .82), p.lift, tag, plate=True)
    return p


def pair(tag, on=False):
    """高低兩塔（11：50 枚 ≈ 298：1,360），價錢壓在塔頂；「同樣修到 58.5%」由字幕層當標題。"""
    return pile(tag + "L", -1.08, PRIORITY, 11, "$298", OK, on), pile(tag + "R", 1.08, COST, 50, "$1,360", COST, on)


# k1 第一幀就是完整對比
L, R = pair("a", True)
for o, s_ in ((R.cost, .52), (L.cost, .84)):
    pulse(o, F("k1", s_), 1.18)
# k2 補丁＋價籤
R.exit(F("k2", .1))
L.exit(F("k2", .1))
P = Prop("tag", 0, 0, 4.0)
plinth(P, 2.2, 1.5, .45, HARNESS)
pt = empty("PT", (0, 0, 2.75), P.lift)
patch(pt, "tag", (0, 0, 0), 2.7)
tg = empty("TG", (0, -.1, 1.15), P.lift)
P.add(cyl("Cd", .012, .8, (0, .05, .5), mt("#E2D3B0", .22), verts=10), tg)
P.add(box("Tg", (2.1, .06, .78), (0, 0, 0), mt(COST, .4, .5), bev=.03), tg)
label("+45%", 1.8, "#1A0E05", (0, -.045, 0), tg, "tag")
P.enter(F("k2", .14))
spin(pt, [(F("k2", .2), -30), (F("k2", .6), 14), (F("k3", 0), -8)])
pulse(tg, F("k2", .72), 1.15)
# k3 排好的順序 → Harness 每補一次就變樣
P.exit(F("k3", 0))
sc = scroll("sc", 0, 0, rows=6, w=2.0)
sc.enter(F("k3", .04))
for i, (a, b) in enumerate(sc.rows):
    show(a, F("k3", .14) + i * 5)
sc.exit(F("k3", .44))
H = harness("har", 0, 0)
H.enter(F("k3", .46))
hl = label("Harness", 1.7, HARNESS, (0, -.1, 3.4), H.lift, "har", plate=True)
show(hl, F("k3", .6))
for i, (sl, fr) in enumerate(((3, .72), (0, .82), (1, .92))):
    f = F("k3", fr)
    show(patch(H.shell, "har", H.slots[sl], 1.3), f, 1.4)
    key(H.shell, f + 3, scale=tuple(H.shell.scale))
    key(H.shell, f + 13, scale=((1.0, 1.0, 1.06), (1.08, 1.0, .96), (.97, 1.0, 1.1))[i])
# k4 上個月的複習表：一列列褪灰
H.exit(F("k4", 0))
s2 = scroll("s2", 0, 0, rows=6, w=2.2)
s2.enter(F("k4", .03))
t2 = label("複習表", 1.7, TXT, (0, -.25, 4.15), s2.lift, "s2", plate=True)
show(t2, F("k4", .22))
fade_rows(s2, F("k4", .42), 9)
ov = label("過時", 2.4, BAD, (0, -.32, 1.9), s2.lift, "s2", plate=True)
show(ov, F("k4", .82), 1.3)
# k5 先看哪些毛病還沒修好，再挑
s2.exit(F("k5", 0))
C = cabinet("cab", 0, .6, 4, 4, .85, .72, "#6B58A8", tc=PATTERN)
red = [(0, 1), (1, 3), (2, 0), (3, 2)]
left = [(0, 3), (2, 2), (3, 0)]                                   # 到最後還是紅燈：同分是 58.5%，不是全部修好
for r in range(4):
    for c in range(4):
        C.d[r][c].light("red" if (r, c) in red + left else "green")
C.enter(F("k5", .03))
B = bot("bot", -1.0, -1.9)
B.enter(F("k5", .1))
wave(B, [(1, 20), (F("k5", .4), 20), (F("k5", .5), -10), (F("k5", .62), 25), (F("k5", .75), 10), (F("k6", 1), 15)])
look(B, [(1, 0), (F("k5", .35), 0), (F("k5", .45), 150), (F("k5", .6), 205), (F("k6", .1), 180)])
for k, (r, c) in enumerate(red):
    for j in range(2):
        pulse(C.d[r][c].lamp[0], F("k5", .42) + k * 9 + j * 30, 1.9)
D = C.d[1][3]
D.tug(F("k5", .78), .5, 40)
# k6 硬幣只飛進還亮紅燈的抽屜，燈轉綠
for i in range(24):
    r, c = red[i // 6]
    h = C.d[r][c].home
    dst = (h[0], .4, h[2])
    o = coin(None, "fly", (-.4, -1.9, 1.6), r=.34)
    f = F("k6", .2) + i * 4
    key(o, 1, scale=Z0)
    key(o, f, scale=Z0, location=(-.4, -1.9, 1.6), rotation_euler=(rad(90), 0, 0))
    key(o, f + 5, scale=ONE)
    key(o, f + 13, location=((-.4 + dst[0]) / 2, -1.1, max(1.6, dst[2]) + .4), rotation_euler=(rad(90), 0, rad(180)))
    key(o, f + 24, location=dst, rotation_euler=(rad(90), 0, rad(360)))
    key(o, f + 27, scale=Z0)
for k, (r, c) in enumerate(red):
    f = F("k6", .2) + k * 24 + 40
    C.d[r][c].tug(f - 22, .35, 30)
    C.d[r][c].light("green", f + 6)
# k7 同分便宜 ≠ 整場一定省
C.exit(F("k7", 0))
B.exit(F("k7", 0))
L2, R2 = pair("b")
L2.enter(F("k7", .03))
R2.enter(F("k7", .03))
pulse(L2.cost, F("k7", .38), 1.15)
qm = qmark(L2.lift, "bL", (-.3, -.1, 3.45), .95, BAD)            # 放在矮塔上方的空位，不壓底座
show(qm, F("k7", .58), 1.3)
spin(qm, [(F("k7", .6), -30), (F("k7", .85), 25), (F("k8", 0), 0)])
# k8 真的修好，還是矇對？
for p in (L2, R2):
    p.exit(F("k8", 0))
K = Prop("card", -.95, .3, 3.2)
plinth(K, 2.1, 1.4, .4, OK)
cd = Card(K.lift, "card", (0, 0, .42), 2.4, "ok", edge=OK)
K.enter(F("k8", .03))
M = bot("mag", 1.0, -.6, tool="mag", side=-1)
M.enter(F("k8", .08))
wave(M, [(1, -34), (F("k8", .25), -34), (F("k8", .42), -28), (F("k8", .8), -34), (F("k8", 1), -28)])
look(M, [(1, 0), (F("k8", .3), -45)])
Z = Prop("dice", .1, -2.3, 1.7)
dd = dice(Z.lift, "dice", (0, 0, .4), .62)
Z.enter(F("k8", .5))
for i, (z, a, b) in enumerate(((.4, 0, 0), (1.0, 170, 90), (.4, 360, 180), (.75, 450, 270), (.32, 540, 360))):
    key(dd, F("k8", .62) + i * 12, location=(0, 0, z), rotation_euler=(rad(a), rad(b), rad(20)))
# 片尾：立牌放長片縮圖
o0 = SENT[-1]["id"]
for p in (K, M, Z):
    p.exit(N0 - 8)
W, Hh = 3.9, 3.9 * 9 / 16
bd = board("doc", 0, .3, W + .24, Hh + .24, "#0B2A33", GOLD, z0=2.0)
im = bpy.data.materials.new("Thumb")
im.use_nodes = True
nt = im.node_tree
nt.nodes.clear()
tx, em, out = (nt.nodes.new(x) for x in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
tx.image = bpy.data.images.load(str(HERE.parent / "thumbs/A.png"))
nt.links.new(tx.outputs[0], em.inputs[0])
nt.links.new(em.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1, rotation=(rad(90), 0, 0), location=(0, -.03, 0))
pl = bpy.context.object
pl.scale = (W, Hh, 1)
pl.data.materials.append(im)
bd.add(pl, bd.c)
bd.enter(N0 - 4)
E_ = bot("end", -1.1 if SEG == "outro_yt" else 1.1, -3.1, side=-1)
E_.root.scale = (.75,) * 3
E_.enter(N0)
wave(E_, [(1, -20), (N0 + 24, -20), (N0 + 36, -125 if SEG == "outro_yt" else -30), (N0 + 48, -110 if SEG == "outro_yt" else 10), (N0 + 60, -125 if SEG == "outro_yt" else -30), (st.FRAMES, -118 if SEG == "outro_yt" else -20)])
if SEG == "outro_social":
    show(label("DataSci Ocean", 1.7, GOLD, (0, -.1, Hh / 2 + .55), bd.c, "doc", plate=True), F(o0, .45))

for s_, az, el in (("k1", -16, 6), ("k2", 14, 7), ("k3", -14, 8), ("k4", 12, 5), ("k5", -16, 10), ("k6", 12, 12), ("k7", -12, 8), ("k8", 14, 8), (o0, -8, 7)):
    cam(s_, .1, az, el)
    cam(s_, .95, az * .25, el + 1)
st.finish()
