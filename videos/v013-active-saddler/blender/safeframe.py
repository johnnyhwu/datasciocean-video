"""v013 Blender Safe-Frame 自動檢查（bpy，在 Blender 內 import）。

把每個「主體」物件（`ob["safe"] = "群組名"`；同名的合成一個框）與文字的 3D bounding box 八個角，
逐格投影到相機畫面座標（world_to_camera_view：x 0→1 左到右、y 0→1 下到上），規則：

1. 群組只要有一角進到畫面（[0,1]×[0,1]）就必須**整個**落在安全框 x∈[0.08,0.92]、y∈[0.18,0.90] 內
   （下緣 18% 留給字幕，上緣 10%、左右 8% 留邊）；整個在畫面外的不算（觀眾看不到）。
2. 文字（FONT 曲線）在畫面內、而且已長到原尺寸（世界縮放 ≥ 0.9）時，投影高度 ≥ 0.038 畫面高（手機可讀下限）。
3b. 文字不可被別的主體擋住（前方物件蓋到字框 4% 以上）；地板下的部分不算露出。
3. 兩段文字的投影框不可互相重疊（含 0.006 邊距）。
4. 可見判定：任一軸世界縮放 < 0.05（縮到看不見）或 hide_render 的跳過；`ob["safe_win"] = "a-b,c-d"` 只在這些格檢查
   （例如錘錘從畫面上方垂下來的進場那幾格）。

check(scene, step) → 違規清單；write_report() 寫 JSON。build.py 的 --check 只跑這個；正式渲染前也會先跑，有違規就不渲。
"""
import json

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

SAFE = (0.08, 0.92, 0.18, 0.90)
MIN_TEXT = 0.038


def _win(ob, f):
    w = ob.get("safe_win")
    if not w:
        return True
    for part in str(w).split(","):
        a, b = part.split("-")
        if int(a) <= f <= int(b):
            return True
    return False


def _proj(sc, cam, ob, dg):
    ev = ob.evaluated_get(dg)
    mw = ev.matrix_world
    pts = []
    co = [mw @ Vector(c) for c in ev.bound_box]
    if max(p.z for p in co) <= 0.0:      # 整個在不透明地板下：看不到
        return None
    zmin = min(p.z for p in co)
    for w in co:
        w.z = max(w.z, 0.0)              # 只算露出地面的部分
        v = world_to_camera_view(sc, cam, w)
        if v.z <= 0:
            return None
        pts.append(v)
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    return min(xs), max(xs), min(ys), max(ys), min(p.z for p in pts), max(p.z for p in pts), zmin


def _visible(ob):
    if ob.hide_render:
        return False
    s = ob.matrix_world.to_scale()
    return min(abs(s.x), abs(s.y), abs(s.z)) >= 0.05


def check(sc, step=3, frames=None):
    cam = sc.camera
    subj = [o for o in sc.objects if o.get("safe")]
    texts = [o for o in subj if o.type == "FONT"]
    out = []
    fr = frames or list(range(sc.frame_start, sc.frame_end + 1, step))
    for f in fr:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        groups, boxes = {}, []
        for o in subj:
            if not _visible(o) or not _win(o, f):
                continue
            b = _proj(sc, cam, o, dg)
            if b is None:
                continue
            boxes.append((o, b))
            g = groups.setdefault(o["safe"], [9, -9, 9, -9])
            g[0], g[1], g[2], g[3] = min(g[0], b[0]), max(g[1], b[1]), min(g[2], b[2]), max(g[3], b[3])
        for name, (x0, x1, y0, y1) in groups.items():
            in_frame = x1 > 0 and x0 < 1 and y1 > 0 and y0 < 1
            if not in_frame:
                continue
            if x0 < SAFE[0] or x1 > SAFE[1] or y0 < SAFE[2] or y1 > SAFE[3]:
                out.append({"frame": f, "kind": "破版", "obj": name,
                            "box": [round(x0, 3), round(x1, 3), round(y0, 3), round(y1, 3)]})
        tb = []
        for o in texts:
            if not _visible(o) or not _win(o, f):
                continue
            b = _proj(sc, cam, o, dg)
            if b is None or b[1] < 0 or b[0] > 1 or b[3] < 0 or b[2] > 1:
                continue
            s = o.matrix_world.to_scale()
            if min(s) >= 0.9 and b[6] >= 0 and (b[3] - b[2]) < MIN_TEXT:
                out.append({"frame": f, "kind": "字太小", "obj": o.name, "h": round(b[3] - b[2], 4)})
            tb.append((o.name, b))
            if b[6] < 0:      # 文字正穿過地板（升降機進出中）：還沒完全露出，不算遮擋
                continue
            ta = max(1e-9, (b[1] - b[0]) * (b[3] - b[2]))
            for o2, b2 in boxes:           # 別的主體在文字前面、蓋到 ≥ 4% 的字框
                if o2["safe"] == o["safe"] or o2.type == "FONT" or b2[4] >= b[4] - 0.02:
                    continue
                w_, h_ = min(b[1], b2[1]) - max(b[0], b2[0]), min(b[3], b2[3]) - max(b[2], b2[2])
                if w_ > 0 and h_ > 0 and w_ * h_ / ta > 0.04:
                    out.append({"frame": f, "kind": "字被擋", "obj": f"{o.name} ← {o2.name}"})
        for i in range(len(tb)):
            for j in range(i + 1, len(tb)):
                a, b = tb[i][1], tb[j][1]
                e = 0.006
                if a[0] - e < b[1] and b[0] - e < a[1] and a[2] - e < b[3] and b[2] - e < a[3]:
                    out.append({"frame": f, "kind": "字壓字", "obj": f"{tb[i][0]} × {tb[j][0]}"})
    return out


def summarize(viol):
    by = {}
    for v in viol:
        k = (v["kind"], v["obj"])
        by.setdefault(k, []).append(v["frame"])
    lines = []
    for (kind, obj), fs in sorted(by.items(), key=lambda kv: kv[1][0]):
        ex = next(v for v in viol if v["kind"] == kind and v["obj"] == obj and v["frame"] == fs[0])
        extra = ex.get("box") or ex.get("h") or ""
        lines.append(f"{kind}  {obj}  格 {fs[0]}–{fs[-1]}（{len(fs)} 次） {extra}")
    return lines


def write_report(path, viol, frames_checked):
    rep = {"safe_box": SAFE, "min_text": MIN_TEXT, "frames_checked": frames_checked,
           "violations": len(viol), "summary": summarize(viol)}
    path.write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    return rep


def check_fast(sc, subj, frames, P, scl, cam_at):
    """check() 的向量化版（規則相同，逐格）：P[k]＝第 k 格所有主體的世界座標角點 n×8×3，scl[k]＝世界縮放（min, max 軸）n，
    cam_at(f)＝(位置, 右, 上, 後, tanx, tany)。rig.py 用；test：build.py <場> --check --verify 會和 check() 對答案。"""
    import numpy as np
    n = len(subj)
    names = [o["safe"] for o in subj]
    uniq = sorted(set(names))
    gi = np.array([uniq.index(x) for x in names])
    istext = np.array([o.type == "FONT" for o in subj])
    wins = {i: o for i, o in enumerate(subj) if o.get("safe_win")}
    out, blank = [], []
    for k, f in enumerate(frames):
        pos, r, u, b, tx, ty = cam_at(f)
        Q = P[k].astype(float)
        zmin = Q[:, :, 2].min(axis=1)
        ok = (scl[k] >= 0.05) & (Q[:, :, 2].max(axis=1) > 0.0)
        for i, o in wins.items():
            if ok[i] and not _win(o, f):
                ok[i] = False
        Q[:, :, 2] = np.maximum(Q[:, :, 2], 0.0)
        q = Q - pos
        z = -(q @ b)
        ok &= (z > 0).all(axis=1)
        zz = np.maximum(z, 1e-6)
        X, Y = q @ r / zz / tx / 2 + 0.5, q @ u / zz / ty / 2 + 0.5
        B = np.stack([X.min(1), X.max(1), Y.min(1), Y.max(1), z.min(1)], axis=1)
        for g in np.unique(gi[ok]):
            s = B[ok & (gi == g)]
            x0, x1, y0, y1 = s[:, 0].min(), s[:, 1].max(), s[:, 2].min(), s[:, 3].max()
            if x1 > 0 and x0 < 1 and y1 > 0 and y0 < 1 and (x0 < SAFE[0] or x1 > SAFE[1] or y0 < SAFE[2] or y1 > SAFE[3]):
                out.append({"frame": f, "kind": "破版", "obj": uniq[g], "box": [round(float(v), 3) for v in (x0, x1, y0, y1)]})
        ti = [i for i in np.nonzero(ok & istext)[0] if not (B[i, 1] < 0 or B[i, 0] > 1 or B[i, 3] < 0 or B[i, 2] > 1)]
        big = ok & (B[:, 3] > .2) & (B[:, 1] > 0) & (B[:, 0] < 1) & ((B[:, 3] - B[:, 2]) > .03)
        if not big.any():
            blank.append(f)
        for i in ti:
            h = B[i, 3] - B[i, 2]
            if scl[k][i] >= 0.9 and zmin[i] >= 0 and h < MIN_TEXT:
                out.append({"frame": f, "kind": "字太小", "obj": subj[i].name, "h": round(float(h), 4)})
            if zmin[i] < 0:
                continue
            c = ok & ~istext & (gi != gi[i]) & (B[:, 4] < B[i, 4] - 0.02)
            w_ = np.minimum(B[i, 1], B[:, 1]) - np.maximum(B[i, 0], B[:, 0])
            h_ = np.minimum(B[i, 3], B[:, 3]) - np.maximum(B[i, 2], B[:, 2])
            ta = max(1e-9, (B[i, 1] - B[i, 0]) * h)
            for j in np.nonzero(c & (w_ > 0) & (h_ > 0) & (w_ * h_ / ta > 0.04))[0]:
                out.append({"frame": f, "kind": "字被擋", "obj": f"{subj[i].name} ← {subj[j].name}"})
        e = 0.006
        for a in range(len(ti)):
            for c in range(a + 1, len(ti)):
                p, s = B[ti[a]], B[ti[c]]
                if p[0] - e < s[1] and s[0] - e < p[1] and p[2] - e < s[3] and s[2] - e < p[3]:
                    out.append({"frame": f, "kind": "字壓字", "obj": f"{subj[ti[a]].name} × {subj[ti[c]].name}"})
    runs = []
    for f in blank:
        if runs and f - runs[-1][1] <= 3:
            runs[-1][1] = f
        else:
            runs.append([f, f])
    print("SAFEFRAME 空地板（格）", " ".join(f"{a}–{b}" for a, b in runs if b - a >= 6) or "無")
    return out
