"""v013 動畫：v3 連續空間。分鏡（board.py）的每一拍就是關鍵影格，世界座標不變，鏡頭在站與站之間移動。

每一句開頭（A(句, 0.04)）：
- 鏡頭從上一拍的 (點, 寬) 移到這一拍的 (點, 寬)（平移、推近、拉遠），和物件的演進同一個動作播放；
- 物件比對：外觀完全一樣的不動；同位置同類的變形（抽屜燈變色、長條縮、指針轉、紙卷褪色）；新的進場；
  功成身退、還在畫面裡的淡出；鏡頭移開後已經在畫面外的直接收掉（觀眾看到的是它滑出畫面，不是消失）。
- 長句中段強調這句的主角（保留原色放大再回來），避免 ≥ 4 秒靜止；機制點另補實體動作（MOTIONS）。
場景之間：下一場從上一場最後一拍（同一份 builder、同一個鏡頭）接著演，所以接縫是同一個畫面。
sc01、sc07 是 Blender 3D 片段（out/<id>/blender/），這裡的 Sc01、Sc07 是沒有 Blender 時的 ThreeDScene 降級版。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from board import *  # noqa: E402,F401,F403
from board import BUILDERS, beat_of, safe_box  # noqa: E402

_Indicate = Indicate


class Indicate(_Indicate):  # noqa: F811
    """保留原色、只放大再回來。"""

    def __init__(self, mobject, scale_factor=1.10, **kw):
        super().__init__(mobject, scale_factor=scale_factor, color=YELLOW, **kw)

    def create_target(self):
        return self.mobject.copy().scale(self.scale_factor)


def _fam(m):
    return [x for x in m.get_family() if x.has_points()] or [m]


def sig(m):
    h = []
    for x in _fam(m):
        pts = np.round(x.points, 2) if x.has_points() else np.zeros((0, 3))
        h.append((type(x).__name__, pts.shape[0], hash(pts.tobytes()),
                  str(x.get_fill_color()), round(float(x.get_fill_opacity()), 2),
                  str(x.get_stroke_color()), round(float(x.get_stroke_opacity()), 2), round(float(x.get_stroke_width()), 1)))
    return hash((type(m).__name__, tuple(h)))


def _texts(m):
    return [x.text for x in m.get_family() if isinstance(x, Text)]


def _close(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, Text) and a.text != b.text and len(a.text) > 5:
        return False
    da = np.linalg.norm(a.get_center() - b.get_center())
    wa, wb = max(a.width, .05), max(b.width, .05)
    ha, hb = max(a.height, .05), max(b.height, .05)
    size_ok = .35 < wa / wb < 2.8 and .35 < ha / hb < 2.8
    ta, tb = _texts(a), _texts(b)
    text_ok = (not ta and not tb) or bool(set(ta) & set(tb)) or (len(ta) == len(tb) == 1 and len(ta[0]) <= 5)
    return da < 1.2 and size_ok and text_ok


def _hide(m):
    m = m.copy()
    for x in m.get_family():
        x.set_fill(opacity=0).set_stroke(opacity=0)
    return m


class Morph(Animation):
    """同一組物件換內容：組內逐件比對——外觀一樣的不動、同位置同類的變形、新的原地淡入、拿掉的淡出。"""

    def __init__(self, old, new, **kw):
        self.old, self.new = old, new
        olds = list(old.submobjects)
        used, pairs = set(), []
        for m in new.submobjects:
            s_ = sig(m)
            o = next((o for o in olds if id(o) not in used and sig(o) == s_), None)
            if o is None:
                c = [o for o in olds if id(o) not in used and _close(o, m)]
                o = min(c, key=lambda o: np.linalg.norm(o.get_center() - m.get_center())) if c else None
            if o is not None:
                used.add(id(o))
                pairs.append((o.copy(), m.copy()))
            else:
                pairs.append((_hide(m).shift(DOWN * .12), m.copy()))
        for o in olds:
            if id(o) not in used:
                pairs.append((o.copy(), _hide(o)))
        proxy, self.parts = VGroup(), []
        for s, e in pairs:
            s.align_data(e)
            p = s.copy()
            proxy.add(p)
            self.parts.append((p.get_family(), s.get_family(), e.get_family()))
        super().__init__(proxy, **kw)

    def _setup_scene(self, scene):
        scene.remove(self.old)
        scene.add(self.mobject)

    def interpolate_mobject(self, alpha):
        a = self.rate_func(alpha)
        for P_, S_, E_ in self.parts:
            for pm, sm, em in zip(P_, S_, E_):
                pm.interpolate(sm, em, a)

    def clean_up_from_scene(self, scene):
        super().clean_up_from_scene(scene)
        scene.remove(self.mobject)
        scene.add(self.new)


def _morph(o, m):
    if type(o) is VGroup and type(m) is VGroup and len(o) and len(m):
        return Morph(o, m)
    return ReplacementTransform(o, m)


def _enter(m):
    if isinstance(m, Text):
        return FadeIn(m, shift=UP * .15 * max(1, m.height))
    if isinstance(m, Plumb):
        return FadeIn(m, shift=DOWN * 1.2)
    return FadeIn(m, shift=UP * .12, scale=.96)


def _in_view(m, cam):
    x0, x1, y0, y1 = safe_box(cam)
    p, w = cam
    h = w * 9 / 16
    fx0, fx1 = x0 - .05 * w, x1 + .05 * w
    fy0, fy1 = y0 - .13 * h, y1 + .05 * h
    return not (m.get_right()[0] < fx0 or m.get_left()[0] > fx1 or m.get_top()[1] < fy0 or m.get_bottom()[1] > fy1)


# ---------------- 機制點的實體動作：sid → fn(scene, mobs) → [(比例, [動畫], run_time, sfx)] ----------------
def _find_text(mobs, s):
    w = s.replace(" ", "")
    for m in mobs:
        for x in m.get_family():
            if isinstance(x, Text) and w in x.text:
                return x
    return None


def m_pulse(word, frac=.6, sc_=1.15):
    def f(sc, mobs):
        t = _find_text(mobs, word)
        return [(frac, [Indicate(t, scale_factor=sc_)], .8, None)] if t is not None else []
    return f


def m_bot(frac=.5):
    def f(sc, mobs):
        bt = next((m for m in mobs if getattr(m, "is_bot", False)), None)
        return [(frac, [Wiggle(bt, scale_value=1.08, rotation_angle=.04 * TAU)], .8, None)] if bt is not None else []
    return f


def both(*fs):
    def f(sc, mobs):
        out = []
        for g in fs:
            out += g(sc, mobs)
        return out
    return f


MOTIONS = {
    "h4": m_pulse("+45%", .55, 1.25),
    "h6": m_pulse("先修哪一題", .7, 1.15),
    "b3": m_pulse("Harness", .5, 1.2),
    "b5": m_pulse("AutoSaddler", .7),
    "b6": both(m_pulse("ActiveSaddler", .6), m_bot(.85)),
    "b9b": m_bot(.6),
    "c5": m_pulse("複習表", .6),
    "c12": m_pulse("55.4", .75, 1.25),
    "c13": m_pulse("70.8", .7, 1.25),
    "d8": m_pulse("0.62 → 0.12", .7),
    "d14": m_pulse("6 → 52", .7, 1.2),
    "d16": m_pulse("35", .8, 1.25),
    "d20": both(m_pulse("+16.5", .35, 1.2), m_pulse("+35.3", .75, 1.2)),
    "e9": m_pulse("風險", .7),
    "e13": m_pulse("61.5% → 63.1%", .75, 1.12),
    "e17b": m_pulse("−3.1", .8, 1.25),
    "f10b": both(m_pulse("2.0×", .3, 1.2), m_pulse("6.9×", .75, 1.25)),
    "f11": m_pulse("0.8×", .6, 1.2),
    "g5": m_pulse("$298", .6, 1.25),
    "g5b": m_pulse("$1,838", .75, 1.2),
    "g7b": both(m_pulse("+4.4", .55, 1.2), m_pulse("+7.5", .85, 1.2)),
    "g8": m_pulse("80.0", .7, 1.2),
}

SFX = {
    "h3": ("pop", .35), "h4": ("tick", .35), "h6": ("ding", .4),
    "b1": ("swoosh", .35), "b5": ("click", .35), "b6": ("pop", .35), "b8": ("tick", .35), "b10": ("pop", .35),
    "c1": ("swoosh", .35), "c7": ("thud", .35), "c12": ("pop", .35), "c14": ("thud", .4),
    "d1": ("swoosh", .35), "d2": ("click", .35), "d8": ("tick", .35), "d10": ("pop", .35), "d14": ("thud", .35), "d15": ("ding", .4),
    "d20": ("pop", .35), "e1": ("swoosh", .35), "e4": ("thud", .35), "e9": ("tick", .35), "e13": ("ding", .4),
    "e15": ("ding", .4), "e17b": ("thud", .35), "f1": ("swoosh", .35), "f3": ("click", .35), "f9": ("pop", .35), "f12b": ("thud", .35),
    "g1": ("swoosh", .35), "g5": ("pop", .4), "g7b": ("pop", .35), "g10b": ("thud", .35), "r2": ("ding", .35), "r3": ("ding", .35),
    "r4": ("ding", .35),
}


def cam_dist(a, b):
    return np.linalg.norm(np.array(a[0]) - np.array(b[0])) + abs(a[1] - b[1]) * .5


class WorldScene(Timed):
    SID = None
    FADE_END = False

    def construct(self):
        A = self.A
        sents = self.sc["sentences"]
        cur, cam_now = [], None
        ps = TL_["scenes"][self.idx - 1] if self.idx > 0 else None
        if ps is not None and ps["id"] in BUILDERS:
            cam_now, prev = beat_of(ps["id"], len(ps["sentences"]) - 1)
            self.cam_set(*cam_now)
            self.add(*prev)
            cur = list(prev)
        fps = config.frame_rate
        last_focus = None
        for k, s in enumerate(sents):
            sid = s["id"]
            cam, new = beat_of(self.SID, k)
            if cam_now is None:
                self.cam_set(*cam)
                cam_now = cam
            moving = cam_dist(cam, cam_now) > .05
            far = cam_dist(cam, cam_now) > 6
            t0 = A(sid, .04) if k else (.3 if cur else .05)
            nxt = A(sents[k + 1]["id"], .04) if k + 1 < len(sents) else self.sc["frames"] / fps - 1.2
            room = max(.35, nxt - t0 - .1)
            old = list(cur)
            osig = {id(o): sig(o) for o in old}
            used, keep, enter, trans = set(), [], [], []
            for m in new:
                s_ = sig(m)
                hit = next((o for o in old if id(o) not in used and osig[id(o)] == s_), None)
                if hit is not None:
                    used.add(id(hit))
                    hit.nocheck = getattr(m, "nocheck", False)
                    keep.append((hit, m))
                    continue
                enter.append(m)
            rest = []
            for m in enter:
                cands = [o for o in old if id(o) not in used and _close(o, m)]
                if cands:
                    o = min(cands, key=lambda o: np.linalg.norm(o.get_center() - m.get_center()))
                    used.add(id(o))
                    trans.append((o, m))
                else:
                    rest.append(m)
            leave = [o for o in old if id(o) not in used]
            gone = [o for o in leave if moving and not _in_view(o, cam)]          # 鏡頭移開後在畫面外：滑出畫面，之後收掉
            fade = [o for o in leave if o not in gone]
            seq = bool(fade) and bool(rest)
            out_rf = (lambda t: smooth(min(1.0, t / .45))) if seq else smooth
            anims = [FadeOut(o, rate_func=out_rf) for o in fade] + [_morph(o, m) for o, m in trans]
            if moving:
                anims.insert(0, self.cam(*cam))
            if rest:
                lag = (lambda t: max(0.0, (t - .4) / .6)) if seq else ((lambda t: max(0.0, (t - .35) / .65)) if far else linear)
                anims.append(LaggedStart(*[_enter(m) for m in rest], lag_ratio=.15, rate_func=lag))
            snd = SFX.get(sid)
            rt = 2.0 if far else (1.4 if moving else 1.1)
            if anims:
                self.at(t0, *anims, run_time=min(rt, room), sfx=snd[0] if snd else None, gain=snd[1] if snd else 1.0)
            for o in gone:
                self.remove(o)
            cam_now = cam
            order = []
            kmap = {id(m): o for o, m in keep}
            tmap = {id(m): m for _, m in trans}
            for m in new:
                order.append(kmap.get(id(m), m))
            cur = order
            dur = s["end"] - s["start"]
            mot = MOTIONS.get(sid)
            done_mid = False
            if mot:
                for frac, an, rt_, sx in mot(self, order):
                    tt = max(A(sid, frac), self.f / fps + .02)
                    rt_ = min(rt_, max(.3, nxt - tt - .1))
                    self.at(tt, *an, run_time=rt_, sfx=sx, gain=.4)
                    done_mid = True
            focus = [x for x in rest + [m for _, m in trans] if not isinstance(x, Plumb) and _in_view(x, cam) and not getattr(x, "nocheck", False)]
            focus = [x for x in focus if x.width < cam[1] * .3] or focus
            if not focus:
                focus = [x for x in order if not isinstance(x, Plumb) and _in_view(x, cam) and not getattr(x, "nocheck", False) and x.width < cam[1] * .3]
            if not done_mid and dur > 3.6 and focus:
                marks = (0.55,) if dur < 5 else ((0.38, 0.75) if dur < 8 else (0.3, 0.55, 0.8))
                for j, fr in enumerate(marks):
                    tt = A(sid, fr)
                    f_ = focus[-1 - (j % len(focus))]
                    if tt + .6 < nxt and tt > self.f / fps + .3:
                        self.at(tt, Indicate(f_, scale_factor=1.08), run_time=.6)
            last_focus = focus[-1] if focus else last_focus
            plumbs = [m for m in order if isinstance(m, Plumb)]
            for pl in plumbs:
                if not getattr(pl, "_lip", False) and any(x.get("speaker") == "mascot" for x in sents):
                    pl._lip = True
        self.cur = cur
        end = self.sc["frames"] / fps
        if not self.FADE_END and self.idx + 1 < len(TL_["scenes"]) and last_focus is not None and last_focus in self.mobjects:
            tt = end - 1.4
            if tt > self.f / fps + .02:
                self.at(tt, Indicate(last_focus, scale_factor=1.06), run_time=.5)
        self.finish("fade" if self.FADE_END else None)


class Sc02(WorldScene):
    SID = "sc02"


class Sc03(WorldScene):
    SID = "sc03"


class Sc04(WorldScene):
    SID = "sc04"


class Sc05(WorldScene):
    SID = "sc05"


class Sc06(WorldScene):
    SID = "sc06"
    FADE_END = True          # 下一場是 3D 片段（從底色淡入）：這場淡到乾淨的底色


class Sc08(WorldScene):
    SID = "sc08"


class Sc09(WorldScene):
    SID = "sc09"


class Sc10(WorldScene):
    SID = "sc10"


class Sc11(WorldScene):
    SID = "sc11"
    END_BRAND = True

    def end_clear(self):
        return [FadeOut(m) for m in self.cur]


# ---------------- 降級版：沒有 Blender 片段時用 Manim ThreeDScene ----------------
class _Fallback3D(ThreeDScene):
    SID = None

    def setup(self):
        super().setup()
        self.sc = next(s for s in TL_["scenes"] if s["id"] == self.SID)
        self.camera.background_color = BG

    def A(self, sid, frac=0.0):
        s = next(x for x in self.sc["sentences"] if x["id"] == sid)
        return s["start"] + frac * (s["end"] - s["start"])

    def hold_to(self, t):
        now = self.renderer.time
        if t > now:
            self.wait(t - now)


class Sc01(_Fallback3D):
    """降級版 3D 硬幣塔：兩疊圓柱硬幣，右塔長到 4.6 倍高，鏡頭從低角度升起。"""
    SID = "sc01"

    def construct(self):
        self.set_camera_orientation(phi=78 * DEGREES, theta=-90 * DEGREES, zoom=1.1)
        def stack(n, x):
            g = VGroup()
            for i in range(n):
                g.add(Cylinder(radius=.5, height=.09, direction=OUT, fill_color=C_ORNG, fill_opacity=1, stroke_width=0, resolution=(1, 24))
                      .move_to([x, 0, .045 + i * .09]))
            return g
        L_ = stack(12, -1.3)
        R0 = stack(12, 1.3)
        self.add(L_, R0)
        extra = stack(55, 1.3)[12:]
        self.hold_to(self.A("h2", .02))
        self.play(LaggedStart(*[FadeIn(c, shift=IN * .3) for c in extra], lag_ratio=.05), run_time=max(.5, self.A("h2", .4) - self.A("h2", .02)))
        self.move_camera(phi=65 * DEGREES, theta=-80 * DEGREES, zoom=.8, run_time=1.5)
        self.hold_to(self.sc["frames"] / config.frame_rate - .4)
        self.play(FadeOut(VGroup(L_, R0, extra)), run_time=.4)


class Sc07(_Fallback3D):
    """降級版 3D 輪盤：青色大格、紫色細格由比例寬度縮到 Softmax 寬度，鏡頭繞一圈後俯視。"""
    SID = "sc07"

    def construct(self):
        self.set_camera_orientation(phi=70 * DEGREES, theta=-100 * DEGREES, zoom=1.0)
        py = ValueTracker(.35 / 1.15)

        def wheel():
            a = TAU * py.get_value()
            return VGroup(AnnularSector(inner_radius=.4, outer_radius=2.4, angle=TAU - a, start_angle=PI / 2 + a / 2).set_fill(P_AQUA, .9).set_stroke(width=0),
                          AnnularSector(inner_radius=.4, outer_radius=2.4, angle=a, start_angle=PI / 2 - a / 2).set_fill(F_PURP, 1).set_stroke(width=0))
        w = always_redraw(wheel)
        self.add(w)
        self.play(FadeIn(w), run_time=.4)
        self.hold_to(self.A("s1c", .4))
        self.play(py.animate.set_value(.047), run_time=max(.5, self.A("s1c", .95) - self.A("s1c", .4)))
        self.move_camera(phi=20 * DEGREES, theta=-60 * DEGREES, run_time=2.0)
        self.hold_to(self.sc["frames"] / config.frame_rate - .4)
        self.play(FadeOut(w), run_time=.4)


# ---------------- 全 3D 版的片尾：接在 sc11 的 3D 最後一格之後，播頻道片尾動畫 ----------------
class Sc11Tail(Timed):
    """build.py sc11 會先放好 out/<id>/blender/sc11-last.png（3D 最後一格），海水從那一格漲上來，接縫沒有跳動。"""
    SID = "sc11"

    def construct(self):
        fps = config.frame_rate
        es = round(TL_["end_screen"] * fps)
        self.f = self.sc["frames"] - es                       # 音效時間照整場算
        img = ImageMobject(str(ROOT / "out" / VID / "blender" / "sc11-last.png"))
        img.height = config.frame_height
        img.nocheck = True
        self.add(img)
        self.brand_outro(es)
