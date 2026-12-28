"""v013 sc03 之後共用的「舞臺＋自動鏡頭」：同一座 Agent 修理廠，每場只寫道具、進退場與鏡頭角度。

- Stage(sid)：建場景（攝影棚、修理廠遠景、浮塵），F(句 id, 比例) → 格數（永遠讀 timeline.json，旁白一換就自動對齊）。
- Prop：root（平面位移、旋轉）→ lift（升降機）。enter()/exit() 從地板升起／降下；不在焦點的道具沉到地板下，不會被畫面切到。
- 自動鏡頭：每格把「臺上看得到的主體」框進 Safe-Frame，方位角／仰角／鬆緊由 cam() 的關鍵點給；
  先用高斯平滑成連續運鏡，再對會出框的格往後拉（峰值濾波＋平滑），所以破版在構造上就排除，safeframe.py 再獨立逐格驗一次。
"""
import os
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import common  # noqa: E402
from common import ROOT, VID, args, render, reset, text, timeline_scene  # noqa: E402
import safeframe  # noqa: E402
from studio import (box, cyclorama, dust, exclude_from_lights, glow, link, matte, render_setup, three_point,  # noqa: E402
                    workshop_backdrop, world_bg)

T0 = time.time()


def clock(tag):
    print(f"CLOCK {time.time() - T0:6.1f}s {tag}", flush=True)


Z0, ONE = (0.001,) * 3, (1, 1, 1)
rad = math.radians
S = None                      # 目前的 Stage（一個 Blender 程序只有一場）
_mats = {}


def cached(fn, *a, **k):
    """同一種材質只建一次（EEVEE 編譯 shader 與切換材質都要時間）。"""
    kk = (fn.__name__, a, tuple(sorted(k.items())))
    if kk not in _mats:
        _mats[kk] = fn("_".join(str(x) for x in (fn.__name__,) + a), *a, **k)
    return _mats[kk]


def key(ob, f, **kw):
    f = max(1, int(round(f)))
    for k, v in kw.items():
        setattr(ob, k, v)
        ob.keyframe_insert(data_path=k, frame=f)


def empty(name, loc=(0, 0, 0), par=None):
    e = link(bpy.data.objects.new(name, None))
    e.location = loc
    e.parent = par
    return e


def put(ob, par, group):
    ob.parent = par
    if group:
        ob["safe"] = group
    return ob


class Prop:
    def __init__(self, name, x=0.0, y=0.0, h=3.0, rot=0.0, on=False):
        self.name, self.h = name, h
        self.root = empty(f"R_{name}", (x, y, 0))
        self.root.rotation_euler = (0, 0, rad(rot))
        self.lift = empty(f"L_{name}", (0, 0, 0), self.root)
        self.up = on
        key(self.lift, 1, location=(0, 0, 0 if on else -h - 1.8))

    def add(self, ob, par=None):
        return put(ob, par or self.lift, self.name)

    def enter(self, f, dur=16):
        self.up = True
        ex = getattr(S, "ex", None)          # 換場：前一批退場的同時就開始升起，不留空地板
        if ex is not None and 0 <= f - ex <= 30:
            f = ex + 4 + (f - ex) * .4
        d = -self.h - 1.8        # 多沉 1.8：招牌高過 h 也不會露在地板上
        key(self.lift, f, location=(0, 0, d))
        key(self.lift, f + dur, location=(0, 0, 0))
        return self

    def exit(self, f, dur=12):
        S.ex = f
        assert self.up, f"{self.name} 還沒進場就退場"
        self.up = False
        key(self.lift, f, location=(0, 0, 0))
        key(self.lift, f + dur, location=(0, 0, -self.h - 1.8))
        return self

    def move(self, f0, f1, x=None, y=None):
        a = self.root.location.copy()
        b = (a.x if x is None else x, a.y if y is None else y, 0)
        key(self.root, f0, location=a)
        key(self.root, f1, location=b)
        return self

    def turn(self, f0, f1, deg):
        key(self.root, f0, rotation_euler=tuple(self.root.rotation_euler))
        key(self.root, f1, rotation_euler=(0, 0, rad(deg)))
        return self


# ---------------- 縮放進退 ----------------
def hidden(ob):
    key(ob, 1, scale=Z0)
    return ob


def show(ob, f, big=1.12):
    if not ob.animation_data:
        key(ob, 1, scale=Z0)
    key(ob, f, scale=Z0)
    key(ob, f + 7, scale=(big,) * 3)
    key(ob, f + 11, scale=ONE)
    return ob


def hide(ob, f, dur=7):
    key(ob, f, scale=ONE)
    key(ob, f + dur, scale=Z0)
    return ob


def swap(a, b, f):
    """a 縮掉、b 同位置長出來（換數字、換燈號）。"""
    hide(a, f - 4, 4)
    show(b, f)


def pulse(ob, f, k=1.15):
    key(ob, f, scale=ONE)
    key(ob, f + 6, scale=(k,) * 3)
    key(ob, f + 13, scale=ONE)


def glide(ob, pts, hop=0.0):
    """沿 [(格, (x,y,z)), …] 移動；hop＞0 時每段中間抬高（像被拋起來）。"""
    prev = None
    for f, p in pts:
        if prev and hop:
            m = [(a + b) / 2 for a, b in zip(prev[1], p)]
            key(ob, (prev[0] + f) / 2, location=(m[0], m[1], max(prev[1][2], p[2]) + hop))
        key(ob, f, location=p)
        prev = (f, p)


def spin(ob, pts, axis=2):
    base = list(ob.rotation_euler)
    for f, d in pts:
        r = list(base)
        r[axis] = rad(d)
        key(ob, f, rotation_euler=tuple(r))


# ---------------- 字 ----------------
USED = []


def label(body, size, color, loc, par, group, strength=1.1, plate=False, extrude=0.01):
    """字。plate=True 加實體招牌底板（字後面不管是什麼都乾淨）。回傳字物件（底板掛在它底下，一起縮放）。"""
    USED.append(body)
    t = text(body, size, color, loc, name=f"T{len(USED)}_{group}_{body}", strength=strength, extrude=extrude)
    put(t, par, group)
    if plate:
        bpy.context.view_layer.update()
        xs, ys = [c[0] for c in t.bound_box], [c[1] for c in t.bound_box]
        w, h = max(xs) - min(xs) + 0.28, max(ys) - min(ys) + 0.2
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        put(box("Sign", (w, h, 0.05), (cx, cy, -0.06), cached(matte, "#06222A", 0.6), bev=0.02), t, group)
        put(box("SignLine", (w - 0.1, 0.02, 0.012), (cx, cy - h / 2 + 0.03, -0.028), cached(glow, color, 1.6), bev=0), t, group)
    return t


def sign(body, size, color, loc, group=None, par=None):
    return label(body, size, color, loc, par, group or f"sg_{body}", plate=True)


LOOKS = {   # 同一座廠、不同工作站：遠景排列、洗牆色、側光色
    "std": {}, "teal": {"seed": 5, "wash": "#1E8C96"}, "violet": {"seed": 8, "wash": "#5A4A9E", "peg": False},
    "amber": {"seed": 11, "wash": "#8A5A2A"}, "blue": {"seed": 14, "wash": "#2A5C9E", "peg": False},
}


class Stage:
    ASPECT = 9 / 16              # 高／寬；直式 Short（short/scene3d.py）改成 16 / 9

    def __init__(self, sid, look="std", center=1.7, samples=None):
        global S
        S = self
        self.sid = sid
        self.OUT, self.FRAMES, self.PREVIEW = args()
        self.CHECK = "--check" in sys.argv
        self.sc = reset(self.FRAMES, self.PREVIEW)
        render_setup(self.sc, self.PREVIEW, samples=samples or common.SAMPLES)
        world_bg(self.sc)
        self.T = timeline_scene(sid)
        self.sent = {s["id"]: (s["start"], s["end"]) for s in self.T["sentences"]}
        self.ids = [s["id"] for s in self.T["sentences"]]
        lk = LOOKS[look]
        self.cyc = cyclorama()
        if not self.CHECK:                                     # 遠景與浮塵不是受檢主體，只檢查時不建（省時間）
            workshop_backdrop(rng_seed=lk.get("seed", 3), pegboard=lk.get("peg", True))
        three_point(center=(0, 0, center), scale=1.25, wash=lk.get("wash", "#1E8C96"))
        exclude_from_lights(self.cyc, ("RimL", "RimR"))
        if not self.CHECK:
            dust(n=70, frames=self.FRAMES, drift=self.FRAMES / 1300)
        self.cams = []

    def F(self, sid, frac=0.0, off=0):
        a, b = self.sent[sid]
        return max(1, min(self.FRAMES, round((a + frac * (b - a)) * 30) + 1 + off))

    def cam(self, sid, frac, az, el, fill=1.0, off=0):
        """az：0＝正面，正值＝鏡頭在右；el：仰角；fill：1＝撐滿安全框，越小越遠。"""
        self.cams.append((self.F(sid, frac, off), az, el, fill))

    # ---- 自動鏡頭 ----
    def _corners(self, step):
        sc = self.sc
        subj = [o for o in sc.objects if o.get("safe")]
        sc.frame_set(1)
        dg = bpy.context.evaluated_depsgraph_get()
        bb = np.array([[list(c) + [1.0] for c in o.evaluated_get(dg).bound_box] for o in subj])        # n×8×4
        names = sorted({o["safe"] for o in subj})
        gi = np.array([names.index(o["safe"]) for o in subj])
        frames = list(range(1, self.FRAMES + 1, step))
        out = []
        self.subj, self.P, self.scl = subj, [], []
        for f in frames:
            sc.frame_set(f)
            M = np.array([o.matrix_world for o in subj])                             # n×4×4
            scl = np.linalg.norm(M[:, :3, :3], axis=1).min(axis=1)
            P = np.einsum("nij,nkj->nki", M, bb)[:, :, :3]
            self.P.append(P.astype(np.float32))
            self.scl.append(scl.astype(np.float32))
            ok = (scl >= 0.05) & (P[:, :, 2].max(axis=1) > 0.0)
            for i, o in enumerate(subj):
                if ok[i] and o.get("safe_win") and not safeframe._win(o, f):
                    ok[i] = False
            pts = []
            for g in set(gi[ok].tolist()):
                Q = P[ok & (gi == g)].reshape(-1, 3)
                lo, hi = Q.min(axis=0), Q.max(axis=0)
                lo[2] = max(lo[2], 0.0)
                pts += [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
            out.append(np.array(pts) if pts else None)
        return frames, out

    def bake(self, lens=35.0, dmin=6.2, dmax=24.0, step=1):
        cd = bpy.data.cameras.new("Cam")
        cd.lens = lens
        cd.sensor_fit = "HORIZONTAL"
        cam = link(bpy.data.objects.new("Cam", cd))
        cam.rotation_mode = "QUATERNION"
        self.sc.camera = cam
        frames, C = self._corners(step)
        clock("逐格取樣")
        n = len(frames)
        last = next((c for c in C if c is not None), np.array([[-3, 0, 0], [3, 0, 3.0]]))
        for i in range(n):                                     # 空拍沿用前一個構圖
            if C[i] is None:
                C[i] = last
            last = C[i]
        ks = sorted(self.cams)
        kf = np.array([k[0] for k in ks], float)
        fr = np.array(frames, float)

        def ease(col):
            v = np.array([k[col] for k in ks], float)
            j = np.clip(np.searchsorted(kf, fr, side="right") - 1, 0, len(ks) - 1)
            j2 = np.minimum(j + 1, len(ks) - 1)
            u = np.where(j2 > j, (fr - kf[j]) / np.maximum(1, kf[j2] - kf[j]), 0).clip(0, 1)
            return v[j] + (v[j2] - v[j]) * (u * u * (3 - 2 * u))

        def gauss(v, sig):
            r = int(sig * 3)
            k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
            k /= k.sum()
            return np.convolve(np.pad(v, r, mode="edge"), k, mode="valid")

        az, el, fill = (gauss(ease(c), 10 / step) for c in (1, 2, 3))
        tx, ty = 18.0 / lens, 18.0 / lens * self.ASPECT
        x0, x1, y0, y1 = safeframe.SAFE
        BX, BY = (2 * x0 - 1, 2 * x1 - 1), (2 * y0 - 1, 2 * y1 - 1)     # NDC [-1,1]
        m = 0.012
        cx, cy = 0.0, (BY[0] + BY[1]) / 2

        def axes(i):
            a, e = rad(az[i]), rad(el[i])
            d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])   # 目標 → 相機
            r = np.array([math.cos(a), math.sin(a), 0.0])
            return d, r, np.cross(d, r)

        def ndc(P, T, D, ax):
            d, r, u = ax
            q = P - (T + d * D)
            z = np.maximum(-(q @ d), 0.05)
            return q @ r / z / tx, q @ u / z / ty

        AX = [axes(i) for i in range(n)]
        T, L = np.zeros((n, 3)), np.zeros(n)
        for i in range(n):
            P, (d, r, u) = C[i], AX[i]
            t, D = P.mean(axis=0), 12.0
            for _ in range(14):
                X, Y = ndc(P, t, D, AX[i])
                ex, ey = (X.max() + X.min()) / 2 - cx, (Y.max() + Y.min()) / 2 - cy
                t = t + r * ex * D * tx + u * ey * D * ty
                s = max((X.max() - X.min()) / (BX[1] - BX[0]), (Y.max() - Y.min()) / (BY[1] - BY[0]))
                D = float(np.clip(D * (s / (0.93 * fill[i])) ** 0.8, dmin, dmax))
            T[i], L[i] = t, math.log(D)
        sig = 17 / step
        T = np.stack([gauss(T[:, k], sig) for k in range(3)], axis=1)
        L = gauss(L, sig)

        def worst(i, D):
            X, Y = ndc(C[i], T[i], D, AX[i])
            return max(BX[0] + m - X.min(), X.max() - BX[1] + m, BY[0] + m - Y.min(), Y.max() - BY[1] + m)

        for _ in range(4):                                     # 會出框的格往後拉，前後幾格一起緩推
            need = np.zeros(n)
            for i in range(n):
                D = math.exp(L[i])
                if worst(i, D) > 0:
                    lo, hi = 0.0, 1.4
                    for _b in range(12):
                        mid = (lo + hi) / 2
                        lo, hi = (lo, mid) if worst(i, D * math.exp(mid)) <= 0 else (mid, hi)
                    need[i] = hi
            if need.max() < 1e-3:
                break
            w = int(14 / step)
            pk = np.array([need[max(0, i - w):i + w + 1].max() for i in range(n)])
            L = L + gauss(pk, 6 / step)
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = 1.1
        for i, f in enumerate(frames):
            d, r, u = AX[i]
            D = math.exp(L[i])
            R = Matrix((r, u, d)).transposed()                 # 相機 +Z 朝後＝d
            key(cam, f, location=tuple(T[i] + d * D), rotation_quaternion=R.to_quaternion())
            cd.dof.focus_distance = D * 0.99
            cd.dof.keyframe_insert("focus_distance", frame=f)
        self.pose = {f: (T[i] + AX[i][0] * math.exp(L[i]), AX[i][1], AX[i][2], AX[i][0], tx, ty) for i, f in enumerate(frames)}
        if os.environ.get("BL_POSE"):                        # 每格相機位置，用來比對改版前後哪些格要重渲
            np.save(os.environ["BL_POSE"], np.array([np.concatenate([np.asarray(self.pose[f][0]), np.asarray(self.pose[f][3])]) for f in frames]))
        self.frames = frames
        self.cam_stats = (math.exp(L.min()), math.exp(L.max()))
        return cam

    def finish(self, extra_ok=()):
        clock("建模")
        self.bake()
        clock("鏡頭")
        spec = json.loads((ROOT / "videos" / VID / "script.json").read_text())
        want = [x for s in spec["scenes"] if s["id"] == self.sid for q in s["sentences"] for x in q.get("screen", [])]
        body = "|".join(USED).replace(" ", "")
        miss = [w for w in want if w.replace(" ", "") not in body and w not in extra_ok]
        allow = "|".join(want).replace(" ", "")
        extra = sorted({u for u in USED if u.replace(" ", "") not in allow})
        print("SAFEFRAME 不在腳本 screen 的字：", extra)
        print("SAFEFRAME 畫面字缺漏" if miss else "SAFEFRAME 畫面字齊全", miss or "")
        print(f"SAFEFRAME 鏡頭距離 {self.cam_stats[0]:.1f}–{self.cam_stats[1]:.1f}；物件 {len(self.sc.objects)}")
        if self.PREVIEW or os.environ.get("BL_CHECKED"):        # BL_CHECKED：build.py 已先跑過整場檢查，分段渲染不重跑
            self.sc.frame_set(1)
            render(self.OUT, self.FRAMES)
            return
        viol = safeframe.check_fast(self.sc, self.subj, self.frames, self.P, self.scl, self.pose.get)
        if "--verify" in sys.argv:                             # 抽格用原版 check() 對答案（真的相機、真的物件）
            fs = self.frames[::97]
            a = {(v["frame"], v["kind"], v["obj"]) for v in safeframe.check(self.sc, frames=fs)}
            b = {(v["frame"], v["kind"], v["obj"]) for v in viol if v["frame"] in set(fs)}
            print("SAFEFRAME 對答案", len(fs), "格：", "一致" if a == b else f"不一致 {sorted(a ^ b)[:6]}")
        clock("檢查")
        self.OUT.mkdir(parents=True, exist_ok=True)
        rep = safeframe.write_report(self.OUT.parent / f"safeframe-{self.sid}.json", viol, self.FRAMES)
        print("SAFEFRAME", rep["violations"])
        for ln in rep["summary"]:
            print("  ", ln)
        sys.stdout.flush()
        if self.CHECK:
            sys.exit(0)
        if viol:
            print("Safe-Frame 有違規，不渲染")
            sys.exit(3)
        self.sc.frame_set(1)
        render(self.OUT, self.FRAMES)
