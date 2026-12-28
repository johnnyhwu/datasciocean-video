"""v013 Blender 高質感攝影棚模組（bpy，在 Blender 內 import；只用程式建模與程序材質，不用外部模型／HDRI／AI 資產）。

- render_setup()：EEVEE（光追反射、Fast GI 當 AO、柔陰影）、Standard 色彩轉換（語意色不偏色）、compositor Glare 微光暈＋暗角。
- cyclorama()：柔和無縫弧形背景（地板 → 弧面 → 牆一體成形），地板帶微細網格與柔反光，網格隨距離淡出。
- three_point()：電影級主光／補光／強 Rim 輪廓光＋頂部柔光箱＋左右語意色側緣光。
- workshop_backdrop()：遠景「Agent 修理廠」結構（機櫃、LED 點、燈條、天花桁架），被景深柔化成有層次的背景。
- dust()：微景深浮塵粒子（緩慢漂移；近鏡頭的被 DOF 打散成光斑）。
- 材質：metal()、brushed()、frosted_glass()、glow()、coin_mat()；倒角 bevel()。
- 相機：camera_rig()（追蹤目標＋微景深，對焦在目標空物件上）。
"""
import math
import random

import bpy

from common import BG, srgb

# ---------------- 渲染 ----------------


def render_setup(sc, preview=False, samples=64):
    import os
    ee = sc.eevee
    samples = int(os.environ.get("BL_SAMPLES", samples))
    ee.taa_render_samples = 16 if preview else samples
    if os.environ.get("BL_FULL"):          # 基準測試：靜態圖也用 1080p 與正式取樣數
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
        ee.taa_render_samples = samples
    ee.use_raytracing = True
    ee.use_shadows = True
    ee.use_fast_gi = True
    ee.fast_gi_distance = 2.0
    ee.shadow_ray_count = 2
    ee.shadow_step_count = 8
    try:
        ee.ray_tracing_options.resolution_scale = os.environ.get("BL_RTSCALE", "2")
        ee.ray_tracing_options.use_denoise = True
    except Exception:
        pass
    if os.environ.get("BL_NODOF"):
        for c in bpy.data.cameras:
            c.dof.use_dof = False
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.render.filter_size = 1.2
    try:
        sc.render.compositor_device = "GPU"
    except Exception:
        pass
    _compositor(sc)


def _compositor(sc):
    ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers")
    out = N.new("NodeGroupOutput")
    gl = N.new("CompositorNodeGlare")
    for k, v in (("Type", "Bloom"), ("Quality", "Medium"), ("Threshold", 0.82), ("Smoothness", 0.4),
                 ("Strength", 0.32), ("Saturation", 1.0), ("Size", 0.62)):
        try:
            gl.inputs[k].default_value = v
        except Exception:
            pass
    L.new(rl.outputs["Image"], gl.inputs["Image"])
    last = gl.outputs["Image"]
    # 暗角：橢圓遮罩（柔邊）× 影像
    try:
        em = N.new("CompositorNodeEllipseMask")
        em.inputs["Size"].default_value = (1.25, 1.05)
        bl = N.new("CompositorNodeBlur")
        try:
            bl.inputs["Size"].default_value = (420, 420)
        except Exception:
            bl.size_x = bl.size_y = 420
        L.new(em.outputs["Mask"], bl.inputs["Image"])
        mr = N.new("ShaderNodeMapRange")
        L.new(bl.outputs["Image"], mr.inputs[0])
        mr.inputs[3].default_value = 0.72
        mr.inputs[4].default_value = 1.0
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs[0].default_value = 1.0
        L.new(last, mx.inputs[6])
        L.new(mr.outputs[0], mx.inputs[7])
        last = mx.outputs[2]
    except Exception as e:  # 暗角失敗不影響主畫面
        print("vignette skipped:", e)
    L.new(last, out.inputs[0])
    sc.compositing_node_group = ng


# ---------------- 材質 ----------------


def _p(m):
    return m.node_tree.nodes["Principled BSDF"]


def metal(name, color, rough=0.28, aniso=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = _p(m)
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = rough
    if aniso:
        p.inputs["Anisotropic"].default_value = aniso
    if emit:
        p.inputs["Emission Color"].default_value = srgb(color)
        p.inputs["Emission Strength"].default_value = emit
    return m


def coin_mat(name, color, edge="#B8662E"):
    """硬幣：PBR 金屬＋程序細節（徑向細紋 bump、面上微刮痕、邊緣較暗的鋸齒紋）。"""
    m = metal(name, color, rough=0.26, emit=0.05)
    nt = m.node_tree
    p = _p(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.inputs["Scale"].default_value = 9.0
    wave.inputs["Distortion"].default_value = 0.6
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    nz.inputs["Detail"].default_value = 8.0
    mixb = nt.nodes.new("ShaderNodeMath")
    mixb.operation = "ADD"
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mixb.inputs[0])
    nt.links.new(nz.outputs["Fac"], mixb.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(mixb.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs[3].default_value = 0.18
    rr.inputs[4].default_value = 0.42
    nt.links.new(nz.outputs["Fac"], rr.inputs[0])
    nt.links.new(rr.outputs[0], p.inputs["Roughness"])
    return m


def brushed(name, color, rough=0.34):
    """髮絲紋深色金屬（底座、機身）。"""
    m = metal(name, color, rough=rough, aniso=0.6)
    nt = m.node_tree
    p = _p(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 1)
    mp.inputs["Scale"].default_value = (0.5, 80.0, 0.5)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs[3].default_value = rough - 0.08
    rr.inputs[4].default_value = rough + 0.1
    nt.links.new(nz.outputs["Fac"], rr.inputs[0])
    nt.links.new(rr.outputs[0], p.inputs["Roughness"])
    return m


def frosted_glass(name, color, rough=0.32, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = _p(m)
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Transmission Weight"].default_value = 1.0
    p.inputs["Roughness"].default_value = rough
    p.inputs["IOR"].default_value = 1.45
    if emit:
        p.inputs["Emission Color"].default_value = srgb(color)
        p.inputs["Emission Strength"].default_value = emit
    try:
        m.surface_render_method = "DITHERED"
        m.use_raytrace_refraction = True
    except Exception:
        pass
    return m


def glow(name, color, strength=4.0):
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


def matte(name, color, rough=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = _p(m)
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Roughness"].default_value = rough
    return m


def bevel(ob, width=0.02, segs=3):
    b = ob.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments = width, segs
    b.limit_method = "ANGLE"
    try:
        b.harden_normals = True
    except Exception:
        pass
    return b


def link(ob):
    bpy.context.collection.objects.link(ob)
    return ob


_mesh = {}


def _obj(name, loc, rot, material, k, make, deg=None):
    """同尺寸同材質的零件共用一個 mesh（不走 bpy.ops：物件一多，每次 ops 都會重算整個場景，很慢）。"""
    k = (*k, material.name)
    me = _mesh.get(k)
    if me is None:
        import bmesh
        me = _mesh[k] = bpy.data.meshes.new(name)
        bm = bmesh.new()
        make(bmesh, bm)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(material)
        if deg:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(deg))
    o = link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = loc, rot
    return o


def box(name, size, loc, material, bev=0.03, segs=3):
    def make(bmesh, bm):
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = _obj(name, loc, (0, 0, 0), material, ("box", *(round(v, 4) for v in size)), make)
    if bev:
        bevel(o, bev, segs)
    return o


# ---------------- 攝影棚 ----------------


def cyclorama(color="#06303A", wall_y=9.0, radius=6.0, width=90, height=26, floor_front=-30):
    """無縫弧形背景：地板（網格、柔反光）與弧面＋牆一體；顏色從地面中心向外、向上漸暗。"""
    import bmesh
    me = bpy.data.meshes.new("Cyc")
    bm = bmesh.new()
    prof = [(floor_front, 0.0)]
    n = 24
    for i in range(n + 1):
        a = math.pi / 2 * i / n
        prof.append((wall_y + radius * math.sin(a), radius * (1 - math.cos(a))))
    prof.append((wall_y + radius, height))
    rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new("Cyc", me))
    for poly in me.polygons:
        poly.use_smooth = True

    m = bpy.data.materials.new("CycMat")
    m.use_nodes = True
    nt = m.node_tree
    p = _p(m)
    p.inputs["Roughness"].default_value = 0.22
    p.inputs["Metallic"].default_value = 0.0
    p.inputs["Specular IOR Level"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # 網格線：|frac(x/s) - .5| 接近 .5 的細線（x、y 兩向），只在地面（z≈0）出現，並隨距離淡出
    def gridline(axis_out, s):
        d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = s
        nt.links.new(axis_out, d.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(d.outputs[0], fr.inputs[0])
        sb = nt.nodes.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], sb.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sb.outputs[0], ab.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.488
        nt.links.new(ab.outputs[0], gt.inputs[0])
        return gt.outputs[0]
    gx = gridline(sep.outputs["X"], 0.5)
    gy = gridline(sep.outputs["Y"], 0.5)
    gmax = nt.nodes.new("ShaderNodeMath"); gmax.operation = "MAXIMUM"
    nt.links.new(gx, gmax.inputs[0]); nt.links.new(gy, gmax.inputs[1])
    # 淡出：距離原點 → 0..1
    vl = nt.nodes.new("ShaderNodeVectorMath"); vl.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], vl.inputs[0])
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs[1].default_value = 2.0; fade.inputs[2].default_value = 12.0
    fade.inputs[3].default_value = 1.0; fade.inputs[4].default_value = 0.0
    nt.links.new(vl.outputs["Value"], fade.inputs[0])
    onfloor = nt.nodes.new("ShaderNodeMath"); onfloor.operation = "LESS_THAN"; onfloor.inputs[1].default_value = 0.05
    nt.links.new(sep.outputs["Z"], onfloor.inputs[0])
    g1 = nt.nodes.new("ShaderNodeMath"); g1.operation = "MULTIPLY"
    nt.links.new(gmax.outputs[0], g1.inputs[0]); nt.links.new(fade.outputs[0], g1.inputs[1])
    g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = "MULTIPLY"
    nt.links.new(g1.outputs[0], g2.inputs[0]); nt.links.new(onfloor.outputs[0], g2.inputs[1])
    # 底色：中心亮、往外與往上暗
    base = nt.nodes.new("ShaderNodeMapRange")
    base.inputs[1].default_value = 0.0; base.inputs[2].default_value = 22.0
    nt.links.new(vl.outputs["Value"], base.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = srgb(color)
    cr.color_ramp.elements[1].color = srgb("#021419")
    nt.links.new(base.outputs[0], cr.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(g2.outputs[0], mix.inputs[0])
    nt.links.new(cr.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = srgb("#2A7F86")
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    # 網格線微微發光（極淡），讓暗部也看得到結構
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 0.35
    nt.links.new(g2.outputs[0], em.inputs[0])
    p.inputs["Emission Color"].default_value = srgb("#3FA9B0")
    nt.links.new(em.outputs[0], p.inputs["Emission Strength"])
    # 地面微起伏（避免鏡面太完美）
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs[3].default_value = 0.3; rr.inputs[4].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], rr.inputs[0])
    nt.links.new(rr.outputs[0], p.inputs["Roughness"])
    ob.data.materials.append(m)
    return ob


def area(name, loc, energy, color="#FFFFFF", size=4.0, size_y=None, target=(0, 0, 1)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.color = srgb(color)[:3]
    if size_y:
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = size, size_y
    else:
        ld.size = size
    lo = link(bpy.data.objects.new(name, ld))
    lo.location = loc
    _aim(lo, target)
    return lo


def spot(name, loc, energy, color="#FFFFFF", angle=40, blend=0.6, target=(0, 0, 1), radius=0.3):
    ld = bpy.data.lights.new(name, type="SPOT")
    ld.energy = energy
    ld.color = srgb(color)[:3]
    ld.spot_size = math.radians(angle)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    lo = link(bpy.data.objects.new(name, ld))
    lo.location = loc
    _aim(lo, target)
    return lo


def _aim(ob, target):
    from mathutils import Vector
    d = Vector(target) - Vector(ob.location)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def three_point(center=(0, 0, 1.5), scale=1.0, wash="#1E8C96"):
    cx, cy, cz = center
    s = scale
    area("Key", (cx - 5.5 * s, cy - 6.5 * s, cz + 5.5 * s), 1400 * s * s, "#FFE6C4", size=5.0 * s, target=center)
    area("Fill", (cx + 7.0 * s, cy - 5.0 * s, cz + 2.0 * s), 380 * s * s, "#A8D8FF", size=7.0 * s, target=center)
    # 強 Rim：兩盞在主體後方高處，打出亮邊把主體從背景切出來
    area("RimL", (cx - 4.0 * s, cy + 4.5 * s, cz + 4.0 * s), 1700 * s * s, "#9FF3FF", size=2.4 * s, size_y=6.0 * s, target=center)
    area("RimR", (cx + 4.0 * s, cy + 4.5 * s, cz + 4.0 * s), 1500 * s * s, "#FFC690", size=2.4 * s, size_y=6.0 * s, target=center)
    area("Top", (cx, cy - 0.5 * s, cz + 8.0 * s), 900 * s * s, "#FFFFFF", size=6.0 * s, size_y=3.0 * s, target=(cx, cy, 0))
    # 背景洗牆：弧面上一圈柔和的光斑，製造景深層次
    spot("Wash", (cx, cy - 2.0, cz + 7.0), 3000, wash, angle=55, blend=1.0, target=(cx, cy + 11, 3.0), radius=1.5)


def smooth(ob, deg=35):
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(deg))
    return ob


def cyl(name, r, h, loc, material, rot=(0, 0, 0), verts=48, bev=0.0):
    def make(bmesh, bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    o = _obj(name, loc, rot, material, ("cyl", round(r, 4), round(h, 4), verts), make, 35)
    if bev:
        bevel(o, bev, 3)
    return o


def ball(name, r, loc, material):
    def make(bmesh, bm):
        bmesh.ops.create_uvsphere(bm, u_segments=48 if r > .15 else 24, v_segments=24 if r > .15 else 12, radius=r)
    return _obj(name, loc, (0, 0, 0), material, ("ball", round(r, 4)), make, 80)


def torus(name, R_, r_, loc, material, rot=(0, 0, 0), seg=64, sub=12):
    def make(bmesh, bm):
        rows = [[bm.verts.new(((R_ + r_ * math.cos(b)) * math.cos(a), (R_ + r_ * math.cos(b)) * math.sin(a), r_ * math.sin(b)))
                 for b in (math.tau * j / sub for j in range(sub))] for a in (math.tau * i / seg for i in range(seg))]
        for i in range(seg):
            for j in range(sub):
                bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % sub], rows[i][(j + 1) % sub]))
    return _obj(name, loc, rot, material, ("torus", round(R_, 4), round(r_, 4), seg), make, 80)


def exclude_from_lights(ob, names):
    """讓指定的燈不照某物件（light linking）：輪廓光只打主體，不在地板字幕區留下亮斑。"""
    coll = bpy.data.collections.new("NoRim")
    coll.objects.link(ob)
    coll.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for n in names:
        bpy.data.objects[n].light_linking.receiver_collection = coll


def workshop_backdrop(y=6.0, rng_seed=3, pegboard=True):
    """遠景修理廠：工具層架（零件箱、料罐）、洞洞板上的扳手、工業吊燈、管線。都在景深外。"""
    rnd = random.Random(rng_seed)
    frame = brushed("ShelfSteel", "#3A5058", rough=0.38)
    bins = [matte(f"Bin{i}", c, 0.45) for i, c in enumerate(("#1F6E78", "#A65E30", "#2C4B66", "#8A6A2C", "#26444C"))]
    lamp = glow("LampGlow", "#FFD9A0", 5.0)
    tool = matte("Tool", "#16363E", 0.6)
    for x in (-10.4, -7.2, 7.2, 10.4):
        for dx in (-1.4, 1.4):
            box("Post", (0.08, 0.7, 4.0), (x + dx, y, 2.0), frame, bev=0.01, segs=1)
        for z in (0.35, 1.3, 2.25, 3.2):
            box("Shelf", (2.9, 0.8, 0.07), (x, y, z), frame, bev=0.01, segs=1)
            cx = x - 1.2
            while cx < x + 1.1:
                w = rnd.uniform(0.28, 0.6)
                h = rnd.uniform(0.25, 0.62)
                if rnd.random() < 0.3:
                    cyl("Can", w / 2.4, h, (cx + w / 2, y - 0.1, z + 0.04 + h / 2), rnd.choice(bins), verts=24)
                else:
                    box("BinBox", (w, 0.5, h), (cx + w / 2, y - 0.1, z + 0.04 + h / 2), rnd.choice(bins), bev=0.03, segs=2)
                cx += w + rnd.uniform(0.05, 0.2)
    if pegboard:
      box("Pegboard", (8.6, 0.1, 2.5), (0, y + 1.6, 2.9), matte("Peg", "#04161B", 0.85), bev=0.04)
    for i in range(9 if pegboard else 0):
        x, L = -3.7 + i * 0.92, rnd.uniform(0.9, 1.5)
        box("Handle", (0.12, 0.06, L), (x, y + 1.5, 3.0), tool, bev=0.03)
        torus("Ring", 0.17, 0.055, (x, y + 1.5, 3.0 + L / 2 + 0.12), tool, rot=(math.radians(90), 0, 0), seg=48)
    for x in (-8.8, -3.0, 3.0, 8.8):
        cyl("Cord", 0.02, 4.0, (x, y - 1.0, 7.6), frame, verts=8)
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.6, radius2=0.12, depth=0.45, location=(x, y - 1.0, 5.6))
        smooth(bpy.context.object).data.materials.append(frame)
        cyl("Bulb", 0.42, 0.04, (x, y - 1.0, 5.37), lamp)
    for z, r in ((5.0, 0.14), (5.5, 0.09)):
        cyl("Pipe", r, 30, (0, y + 2.2, z), frame, rot=(0, math.radians(90), 0))


def dust(n=140, box_min=(-7, -7, 0.2), box_max=(7, 6, 6.5), frames=300, seed=7, color="#FFE7C2", drift=1.0):
    """drift：長場景放慢漂移（位移＝速度×秒數÷drift）。"""
    rnd = random.Random(seed)
    m = glow("Dust", color, 1.0)
    me = None
    for i in range(n):
        if me is None:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
            proto = bpy.context.object
            me = proto.data
            me.materials.append(m)
            bpy.data.objects.remove(proto)
        o = link(bpy.data.objects.new(f"Dust{i}", me))
        r = 0.005 + rnd.random() ** 2 * 0.012
        o.scale = (r, r, r)
        p0 = [box_min[k] + rnd.random() * (box_max[k] - box_min[k]) for k in range(3)]
        v = (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.15, 0.15), rnd.uniform(0.05, 0.25))
        sec = frames / 30 / max(1.0, drift)
        o.location = p0
        o.keyframe_insert("location", frame=1)
        o.location = [p0[k] + v[k] * sec for k in range(3)]
        o.keyframe_insert("location", frame=frames)
        for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        _linear(o)


def _linear(ob):
    ad = ob.animation_data
    if not (ad and ad.action):
        return
    fcs = getattr(ad.action, "fcurves", None)
    if fcs is None:
        try:
            fcs = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
        except Exception:
            fcs = []
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def fcurves(ob):
    ad = ob.animation_data
    if not (ad and ad.action):
        return []
    fcs = getattr(ad.action, "fcurves", None)
    if fcs is not None:
        return list(fcs)
    try:
        return [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
    except Exception:
        return []


def interp(ob, mode="BEZIER", easing=None):
    for fc in fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = mode
            if easing:
                kp.easing = easing


def camera_rig(loc, target, lens=35, fstop=2.8):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36
    cd.clip_start = 0.1
    cd.clip_end = 200
    cam = link(bpy.data.objects.new("Cam", cd))
    cam.location = loc
    tgt = link(bpy.data.objects.new("Target", None))
    tgt.location = target
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    cd.dof.use_dof = True
    cd.dof.focus_object = tgt
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 7
    bpy.context.scene.camera = cam
    return cam, tgt


def world_bg(sc, color=BG, strength=0.35):
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    b = w.node_tree.nodes["Background"]
    b.inputs[0].default_value = srgb(color)
    b.inputs[1].default_value = strength
    sc.world = w
