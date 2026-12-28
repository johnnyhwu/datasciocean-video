"""v013 Blender 共用：在 Blender 內（bpy）建場景的小工具。只用程式建模與程序材質，不用外部模型／HDRI。

用法（不要直接跑，由 build.py 呼叫）：
  Blender -b --factory-startup -P videos/<id>/blender/<shot>.py -- <out_dir> <frames> [preview]
字型只用 assets/fonts/NotoSansCJKtc-Bold.otf（OFL）。顏色照 config/style.json 與本集 design.md 的語意色碼。
"""
import json
import math
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
VID = HERE.parent.name
ROOT = HERE.parents[2]
FONT_PATH = ROOT / "assets/fonts/NotoSansCJKtc-Bold.otf"
FPS = 30

BG = "#032027"
SEA = "#01353F"
GOLD = "#DDA642"
TXT = "#F2E0C0"
COST = "#FF9F5A"      # 成本
HARNESS = "#7EC8F2"   # Harness
PATTERN = "#C9A7FF"   # 失敗模式
PRIORITY = "#5FE0C8"  # 優先度
MUTED = "#8FB3B0"


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = Path(a[0]) if a else ROOT / "out" / VID / "blender" / "_test"
    frames = int(a[1]) if len(a) > 1 else 300
    preview = len(a) > 2 and a[2].startswith("stills")
    global STILLS
    STILLS = [int(x) for x in a[2].split(":")[1].split(",")] if preview else []
    return out, frames, preview


STILLS = []
SAMPLES = 12


def timeline_scene(sid):
    tl = json.loads((ROOT / "videos" / VID / "timeline.json").read_text())
    return next(s for s in tl["scenes"] if s["id"] == sid)


def srgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


def reset(frames, preview=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = (960, 540) if preview else (1920, 1080)
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, frames
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    ee = sc.eevee
    for k, v in (("taa_render_samples", 16 if preview else 48), ("use_raytracing", True), ("use_shadows", True)):
        if hasattr(ee, k):
            setattr(ee, k, v)
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    bgn = w.node_tree.nodes["Background"]
    bgn.inputs[0].default_value = srgb(BG)
    bgn.inputs[1].default_value = 1.0
    sc.world = w
    return sc


def mat(name, color, metallic=0.0, rough=0.5, emit=0.0, emit_color=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = srgb(emit_color or color)
        p.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    return m


def emission(name, color, strength=1.0):
    """純發光材質：顏色在 Standard 轉換下等於指定的 sRGB 值（strength=1）。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = srgb(color)
    e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def text(body, size, color, loc, name=None, strength=1.0, extrude=0.0, align="CENTER"):
    cu = bpy.data.curves.new(name or f"T_{body}", type="FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(str(FONT_PATH), check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    ob = bpy.data.objects.new(name or f"T_{body}", cu)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, 0)   # 立起來、面向 -Y
    ob.data.materials.append(emission(f"M_{body}", color, strength))
    return ob


def billboard(ob, cam):
    """讓文字一直面向鏡頭（只繞 Z 轉，保持直立）。"""
    c = ob.constraints.new("LOCKED_TRACK")
    c.target = cam
    c.track_axis = "TRACK_NEGATIVE_Y"
    c.lock_axis = "LOCK_Z"


def key(ob, frame, **kw):
    for k, v in kw.items():
        setattr(ob, k, v)
        ob.keyframe_insert(data_path=k, frame=frame)


def ease_all(ob, mode="BEZIER"):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = mode


def camera(loc, target_loc, lens=35):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    tgt = bpy.data.objects.new("Target", None)
    bpy.context.collection.objects.link(tgt)
    tgt.location = target_loc
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, tgt


def area_light(loc, energy, color="#FFFFFF", size=6, rot=(0, 0, 0)):
    ld = bpy.data.lights.new("L", type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = srgb(color)[:3]
    lo = bpy.data.objects.new("L", ld)
    bpy.context.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = rot
    return lo


def floor(color=SEA, size=80, rough=0.25):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.object
    f.data.materials.append(mat("Floor", color, metallic=0.0, rough=rough))
    return f


def render(out, frames):
    out.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    if STILLS:
        for f in STILLS:
            sc.frame_set(f)
            sc.render.filepath = str(out / f"still_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        return
    import os
    if os.environ.get("BL_RANGE"):        # 平行渲染：只渲這一段（build.py --par）
        a_, b_ = os.environ["BL_RANGE"].split("-")
        sc.frame_start, sc.frame_end = int(a_), int(b_)
    sc.render.filepath = str(out / "f_")
    bpy.ops.render.render(animation=True)
