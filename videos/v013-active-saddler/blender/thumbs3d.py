"""3D 縮圖 A／B／C（正片同一座修理廠、同一批道具；只放片中講到的數字與物件）。

用法：Blender -b --factory-startup -P thumbs3d.py -- <輸出資料夾> 1 -- A|B|C      → <輸出資料夾>/thumb-<x>.png（1920×1080）
A 數字：矮塔 $298 vs 高塔 $1,360，大字「先修哪一題？」（h1、h2、h6）
B 對錯：先易後難的課表被打 ✗，大字「別照順序修」（c2、c11、c14）
C 角色：小調拿著貴 45% 的補丁，大字「貴 45% 反而省？」（h4、h5）
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import *  # noqa: F403,E402
from props import *  # noqa: F403,E402
from studio import camera_rig  # noqa: E402

W = sys.argv[-1]
OUT = Path(sys.argv[sys.argv.index("--") + 1])
sc = reset(1, False)
render_setup(sc, False, samples=64)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
world_bg(sc)
cyc = cyclorama()
if W != "A":
    workshop_backdrop(rng_seed=5, pegboard=False)
three_point(center=(0, 0, 1.8), scale=1.2, wash="#1E8C96")
exclude_from_lights(cyc, ("RimL", "RimR"))


def cam_at(loc, tgt, lens=35):
    c, _ = camera_rig(loc, tgt, lens=lens, fstop=1.4)
    return c


def big(cam, body, x, y, size, color, d=6.0):
    """掛在鏡頭上的大字：x、y 是畫面比例（-1..1），正對鏡頭；背後墊同字深色粗影，和背景分開。"""
    hw = 18 / cam.data.lens * d
    hh = hw * 9 / 16
    for k, (c, st, dz) in enumerate((("#010A0D", 1.0, -.06), (color, 1.25, 0))):
        t = text(body, size, c, (x * hw + (.045 if k == 0 else 0), y * hh - (.045 if k == 0 else 0), -d + dz), name=f"B{k}{body}", strength=st, extrude=.03, align="LEFT")
        t.rotation_euler = (0, 0, 0)
        t.parent = cam


if W == "A":
    cam = cam_at((.2, -9.6, 1.5), (.2, 0, 2.55))
    L = tower("", -.6, PRIORITY, "L", 12, -1, None, on=True)
    R = tower("", 1.4, MUTED, "R", 55, 1, None, on=True)
    for t_ in (L, R):
        t_.ft.scale = ONE
    b = bot("bot", 3.75, -.6, on=True, side=-1)
    b.root.scale = (.8,) * 3
    b.root.rotation_euler = (0, 0, rad(-25))
    big(cam, "先修", -.93, .66, 1.75, TXT)
    big(cam, "哪一題？", -.93, .22, 1.75, GOLD)
    big(cam, "$298", -.86, -.5, 1.9, PRIORITY)
    big(cam, "$1,360", .37, .02, 1.5, COST)
elif W == "B":
    cam = cam_at((0, -8.6, 1.7), (0, 0, 1.75))
    s = scroll("s", 2.15, 0, on=True, rows=6, w=2.4)
    s.root.scale = (1.15,) * 3
    s.root.rotation_euler = (0, 0, rad(-8))
    cr = empty("X", (2.15, -1.1, 1.75))
    for a in (45, -45):
        b = box("Bar", (3.1, .22, .42), (0, 0, 0), ma("#E0202A", .35), bev=.06)
        b.rotation_euler = (0, rad(a), 0)
        b.parent = cr
    big(cam, "別照順序", -.93, .42, 2.05, TXT)
    big(cam, "修 AI", -.93, -.14, 2.7, GOLD)
else:
    cam = cam_at((0, -7.2, 1.55), (0, 0, 1.6))
    b = bot("bot", 1.4, 0, on=True, tool="clamp", side=1)
    b.root.scale = (1.45,) * 3
    key(b.arm, 1, rotation_euler=(0, rad(20), 0))
    b.root.rotation_euler = (0, 0, rad(-14))
    pt = empty("PT", (2.72, -.7, 2.6))
    patch(pt, "pt", (0, 0, 0), 1.5)
    big(cam, "貴 45%", -.93, .4, 2.3, COST)
    big(cam, "反而省？", -.93, -.14, 2.1, TXT)
OUT.mkdir(parents=True, exist_ok=True)
sc.frame_set(1)
sc.render.filepath = str(OUT / f"thumb-{W}.png")
bpy.ops.render.render(write_still=True)
