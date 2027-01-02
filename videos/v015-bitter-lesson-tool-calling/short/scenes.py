"""v015 衍生 Short（9:16，1080×1920）。場景基底與密集版面檢查沿用 v014 的 short/scenes.py，道具用 ../world.py。

三個場景：Main（共用前段 k1–k12）＋OutroYT（左下角相關影片）＋OutroSocial（YouTube 搜尋＋留言區）。
渲染：.venv/bin/python videos/v015-bitter-lesson-tool-calling/short/build.py render -q h
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from world import *  # noqa: E402,F401,F403

SDIR = Path(__file__).resolve().parent

CARD_STROKE, C_GREEN, C_AMBER, GRID_LINE = EDGE, C_GOOD, C_KEY, "#16213A"

# ---------------- 9:16 畫布 ----------------
config.pixel_width, config.pixel_height = 1080, 1920
config.frame_width, config.frame_height = 9.0, 16.0
if os.environ.get("SHORT_Q", "h") == "l":
    config.pixel_width, config.pixel_height = 540, 960
config.frame_rate = 30

VIDS = SDIR.parent.name
TL = json.loads((SDIR / "timeline.json").read_text())
OUTD = ROOT / "out" / VIDS / "short"
SAFE = dict(l=-4.1, r=3.15, b=-4.4, t=6.0)
CX = (SAFE["l"] + SAFE["r"]) / 2          # 安全區水平中心（-0.475）
CW = 7.1                                   # 主卡片寬度（x ∈ [-4.025, 3.075]）
PADX, PADY, GAP = 0.30, 0.25, 0.35
IL, IR = CX - CW / 2 + PADX, CX + CW / 2 - PADX   # 卡片內容可用的左右界（-3.725, 2.775）
IW = IR - IL                               # 6.50
CAP_Y = -3.5
CAPF = 0.060                               # 字幕字級（手機清晰大字）
THUMB = SDIR.parent / "thumbs" / "A.png"
LOGO = ROOT / "assets/brand/logo.png"
HDR_Y = 5.45


def btxt(s, frac, color=C_WHITE, t2c=None, max_w=None, mono=False):
    t = Text(s, font=MONO if mono else FONT, weight=BOLD, font_size=fs(frac), color=color, t2c=t2c or {})
    if max_w and t.width > max_w:
        t.scale_to_fit_width(max_w)
    return t


def cap_mob(lines):
    def non_overlap(l):
        keys = [k for k in sorted(HL, key=len, reverse=True) if k in l]
        kept = []
        for k in keys:
            if not any(k in prev for prev in kept):
                kept.append(k)
        return {k: HL[k] for k in kept}
    ts = VGroup(*[btxt(l, CAPF, C_WHITE, non_overlap(l), max_w=CW - 0.7) for l in lines])
    ts.arrange(DOWN, buff=0.16)
    box = RoundedRectangle(corner_radius=0.24, width=max(t.width for t in ts) + 0.64, height=ts.height + 0.42)\
        .set_fill("#04060B", 0.88).set_stroke(CARD_STROKE, 2.2)
    ts.move_to(box)
    return VGroup(box, ts)


def vcanvas(accent=C_BUG, pos=np.array([2.0, 4.5, 0])):
    bg = Rectangle(width=10, height=17).set_fill(DARK_BG, 1).set_stroke(width=0)
    grid = VGroup()
    for x in np.linspace(-4.5, 4.5, 11):
        grid.add(Line([x, -8.5, 0], [x, 8.5, 0]).set_stroke(GRID_LINE, 1.0, opacity=0.5))
    for y in np.linspace(-8.1, 8.1, 19):
        grid.add(Line([-5, y, 0], [5, y, 0]).set_stroke(GRID_LINE, 1.0, opacity=0.5))
    glow = VGroup(*[Circle(radius=.6 + .4 * n).set_fill(accent, .012).set_stroke(width=0).move_to(pos) for n in range(12)])
    g = VGroup(bg, grid, glow)
    g.nocheck = True
    g.set_z_index(-10)
    return g


# ---------------- 場景基底 ----------------
def _fade_ins(anims):
    out = []
    for an in anims:
        if isinstance(an, FadeIn):
            out.append(an)
        out += _fade_ins(getattr(an, "animations", []) or [])
    return out


class ShortScene(MovingCameraScene):
    SEG = None
    CHECK_EVERY = 7          # 格（≈ 0.23 秒）

    def setup(self):
        super().setup()
        self.camera.background_color = DARK_BG
        self.seg = TL["segments"][self.SEG]
        self.f = 0
        self.clock = 0.0
        self.cues, self.problems = [], []
        self.add(vcanvas())
        self.caps = [(c["start"], cap_mob(c["lines"])) for s in self.seg["sentences"] for c in s["cap_t"]]
        self.cap_y = CAP_Y
        self.cap_base = [m for _, m in self.caps]
        self.cap_live = [m.copy().set_opacity(0) for m in self.cap_base]
        self.cap_layer = VGroup(*self.cap_live)
        self.cap_layer.nocheck = True
        self.cap_layer.set_z_index(200)
        self.cap_idx = -1
        self.cap_t0 = 0.0
        self.cap_vis = None
        self.add(self.cap_layer)
        self._n = 0
        self.cap_layer.add_updater(lambda m, dt: self._tick(dt))

    def get_time_progression(self, run_time, *a, **kw):
        fps = config.frame_rate
        return super().get_time_progression((max(1, round(run_time * fps)) - .5) / fps, *a, **kw)

    def _tick(self, dt):
        self.clock += dt
        t = self.clock
        started = [i for i, (st, _) in enumerate(self.caps) if st <= t + 1e-6]
        idx = max(started) if started else -1
        if idx != self.cap_idx:
            if self.cap_idx >= 0:
                self.cap_live[self.cap_idx].set_opacity(0)
            self.cap_idx, self.cap_t0 = idx, t
        if idx >= 0:
            age = t - self.cap_t0
            k = 0.92 + 0.08 * min(1.0, age / 0.12)
            self.cap_live[idx].become(self.cap_base[idx].copy().scale(k).move_to([CX, self.cap_y, 0]))
            self.cap_vis = self.cap_live[idx]
        else:
            self.cap_vis = None
        self._n += 1
        if self._n % self.CHECK_EVERY == 0:
            self.check()

    def A(self, sid, frac=0.0, off=0.0):
        s = next(x for x in self.seg["sentences"] if x["id"] == sid)
        return s["start"] + frac * (s["end"] - s["start"]) + off

    def E(self, sid, off=0.0):
        return self.A(sid, 1.0, off)

    def at(self, t, *anims, run_time=0.6, sfx=None, gain=1.0, **kw):
        fps = config.frame_rate
        target = round(t * fps)
        if target > self.f:
            hidden, seen = [], set()
            fam = [x for an in _fade_ins(anims) for x in an.mobject.get_family() if isinstance(x, VMobject)]
            for x in fam:
                if id(x) in seen:
                    continue
                seen.add(id(x))
                hidden.append((x, x.get_fill_opacity(), x.get_stroke_opacity()))
            for x, _, _ in hidden:
                x.set_fill(opacity=0).set_stroke(opacity=0)
            self.clock = self.f / fps
            self.wait((target - self.f) / fps)
            self.f = target
            for x, fo, so in hidden:
                x.set_fill(opacity=fo).set_stroke(opacity=so)
        elif target < self.f - 1:
            self.problems.append(f"{self.f / fps:6.2f}s 動畫晚開始：排在 {t:.2f}s")
        if sfx:
            self.cues.append({"t": round(self.f / fps, 3), "kind": sfx, "gain": gain})
        if anims:
            n = max(1, round(run_time * fps))
            self.clock = self.f / fps
            self.play(*anims, run_time=n / fps, **kw)
            self.f += n
            self._dedupe()

    def _dedupe(self):
        inner = set()
        for m in self.mobjects:
            for sm in m.get_family()[1:]:
                inner.add(id(sm))
        dup = [m for m in self.mobjects if id(m) in inner]
        if dup:
            self.remove(*dup)

    def clear(self, t, mobs, run=0.2):
        self.at(t, *[FadeOut(m) for m in mobs], run_time=run, sfx="swoosh", gain=0.3)

    def finish(self):
        fps = config.frame_rate
        end = self.seg["frames"]
        if self.f > end:
            self.problems.append(f"動畫超出段落 {(self.f - end) / fps:.2f}s")
        elif self.f < end:
            self.clock = self.f / fps
            self.wait((end - self.f) / fps)
            self.f = end
        self.check()

    # ---------- 密集版面檢查 ----------
    @staticmethod
    def _visible(m):
        for sm in m.get_family():
            if isinstance(sm, ImageMobject):
                if np.max(sm.pixel_array[:, :, 3]) > 12:
                    return True
                continue
            if not isinstance(sm, VMobject) or not sm.has_points():
                continue
            fo = sm.get_fill_opacities()
            so = sm.get_stroke_opacities()
            if (len(fo) and np.max(fo) > 0.05) or (len(so) and np.max(so) > 0.05 and sm.get_stroke_width() > 0):
                return True
        return False

    @staticmethod
    def _bbox(m):
        return m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]

    def check(self):
        t = round(self.clock, 2)
        objs = []
        inner = {id(sm) for m in self.mobjects for sm in m.get_family()[1:]}
        for m in self.mobjects:
            if id(m) in inner:
                continue
            if getattr(m, "nocheck", False) or m is self.camera.frame or not self._visible(m):
                continue
            objs.append((getattr(m, "label", type(m).__name__), m, self._bbox(m)))
        if self.cap_vis is not None:
            objs.append(("字幕", self.cap_vis, self._bbox(self.cap_vis)))
        tol = 0.02
        for name, m, (l, r, b, tp) in objs:
            if l < SAFE["l"] - tol or r > SAFE["r"] + tol or b < SAFE["b"] - tol or tp > SAFE["t"] + tol:
                self.problems.append(f"{t:6.2f}s 出安全區：{name} x[{l:.2f},{r:.2f}] y[{b:.2f},{tp:.2f}]")
            box = getattr(m, "card_box", None)
            if box is not None:
                bl, br, bb, bt = self._bbox(box)
                kids = [(getattr(ch, "label", f"#{i}{type(ch).__name__}"), self._bbox(ch))
                        for i, ch in enumerate(m.submobjects[1:], 1) if self._visible(ch) and not getattr(ch, "pass_ok", False)]
                for x in range(len(kids)):
                    for y in range(x + 1, len(kids)):
                        (na, (al, ar, ab, at_)), (nb, (cl_, cr_, cb_, ct_)) = kids[x], kids[y]
                        if min(ar, cr_) - max(al, cl_) > tol and min(at_, ct_) - max(ab, cb_) > tol:
                            inside = (al >= cl_ - tol and ar <= cr_ + tol and ab >= cb_ - tol and at_ <= ct_ + tol) or \
                                     (cl_ >= al - tol and cr_ <= ar + tol and cb_ >= ab - tol and ct_ <= at_ + tol)
                            if not inside:
                                self.problems.append(f"{t:6.2f}s 卡片內重疊：{name}/{na} × {nb}")
                for i, ch in enumerate(m.submobjects[1:], 1):
                    if not self._visible(ch) or getattr(ch, "nocheck", False):
                        continue
                    cl, cr, cb, ct = self._bbox(ch)
                    if cl - bl < PADX - tol or br - cr < PADX - tol or cb - bb < PADY - tol or bt - ct < PADY - tol:
                        cn = getattr(ch, "label", f"#{i}{type(ch).__name__}")
                        self.problems.append(f"{t:6.2f}s 卡片內距不足：{name}/{cn} 左{cl - bl:.2f} 右{br - cr:.2f} 下{cb - bb:.2f} 上{bt - ct:.2f}")
        for i in range(len(objs)):
            for j in range(i + 1, len(objs)):
                (n1, _, (l1, r1, b1, t1)), (n2, _, (l2, r2, b2, t2)) = objs[i], objs[j]
                dx, dy = max(l2 - r1, l1 - r2), max(b2 - t1, b1 - t2)
                if dx < 0 and dy < 0:
                    self.problems.append(f"{t:6.2f}s 重疊：{n1} × {n2}")
                elif max(dx, dy) < GAP - 0.02:
                    self.problems.append(f"{t:6.2f}s 太近：{n1} × {n2} 間距 {max(dx, dy):.2f}")

    def tear_down(self):
        super().tear_down()
        OUTD.mkdir(parents=True, exist_ok=True)
        (OUTD / f"sfx-{type(self).__name__}.json").write_text(json.dumps(self.cues, ensure_ascii=False, indent=1))
        seen, uniq = set(), []
        for p in self.problems:
            key = p[8:].split(" x[")[0].split(" 左")[0].split(" 間距")[0]
            if key not in seen:
                seen.add(key)
                uniq.append(p)
        rep = "OK（0 違規）" if not self.problems else f"{len(self.problems)} 筆違規（{len(uniq)} 種）：\n  " + "\n  ".join(uniq[:60])
        (OUTD / f"layout-{type(self).__name__}.txt").write_text(rep + "\n")


def lab(m, name):
    m.label = name
    return m


# ---------------- v015 Short ----------------
HL = {"JSON": C_JSON, "Python": C_PTC, "GPT-4o": C_BUG, "26.9": C_BAD, "跟著大摔": C_BAD, "換行": C_BUG, "反斜線加一個 n": C_BUG,
      "報錯": C_BAD, "零分": C_BAD, "刀套沒拆": C_BUG, "不會切菜": C_BAD, "打平或小贏": C_GOOD, "4.2 到 10.6": C_GOOD, "反超": C_GOOD,
      "先別急著下結論": C_KEY, "左下角": C_KEY, "留言區": C_KEY, "DataSci Ocean": C_KEY, "突然垮掉": C_BAD}


def T(s, frac, col=C_WHITE, x=CX, y=0.0, mono_=False, t2c=None, max_w=CW):
    return btxt(s, frac, col, t2c or {}, max_w=max_w, mono=mono_).move_to([x, y, 0])


def tag(s, col, *_a):
    """膠囊標籤；後面的參數沿用片尾程式的呼叫方式（填色透明度、字級、字色）。"""
    frac = _a[1] if len(_a) > 1 else .042
    t = btxt(s, frac, C_WHITE)
    b = RoundedRectangle(corner_radius=.2, width=t.width + .6, height=t.height + .36).set_fill(col, .22).set_stroke(col, 2.6)
    return VGroup(b, t.move_to(b))


def hdr(s, t2c=None, frac=.066):
    return lab(btxt(s, frac, C_WHITE, t2c or {}, max_w=CW).move_to([CX, HDR_Y, 0]), "hdr")


def stage(*m):
    return lab(VGroup(*m), "stage")


def long_len():
    m, s = divmod(int(round(json.loads((SDIR.parent / "timeline.json").read_text())["duration"])), 60)
    return f"{m} 分鐘" if s < 5 else f"{m} 分 {s} 秒"


def faller(x, v, name, y0=3.75, k=.135, w=1.95, s=1.0, num=.062):
    """從 JSON 線往下掉：柱長＝落後的百分點（三根同一比例）。"""
    h = v * k
    bar = Rectangle(width=w, height=h).set_fill(C_BUG, .95).set_stroke(width=0).move_to([x, y0 - .05 - h / 2, 0])
    n = btxt(f"−{v}", num, "#1B1030").move_to([x, y0 - .05 - h * .42, 0])
    bot = agent(P(x, y0 - h - 1.05 * s), .82 * s, "bad", "shrug")
    return VGroup(bar, n, bot, btxt(name, .037, C_WHITE, max_w=2.2).move_to([x, y0 + .42, 0]))


def end_state():
    h = lab(btxt("完整動畫還拆了這些", .058, C_WHITE, {"完整動畫": C_KEY}, max_w=CW).move_to([CX, HDR_Y, 0]), "end_hdr")
    img = ImageMobject(str(THUMB)).set_resampling_algorithm(RESAMPLING_ALGORITHMS["bicubic"])
    img.width = 3.9
    img.move_to([CX, h.get_bottom()[1] - GAP - .1 - img.height / 2, 0])
    fr = RoundedRectangle(corner_radius=.12, width=img.width + .12, height=img.height + .12).set_fill(opacity=0).set_stroke(C_KEY, 3.2).move_to(img)
    thumb = lab(Group(img, fr), "thumb")
    chips = VGroup(tag("哪些任務該留給 JSON？", C_JSON, .22, .046), tag("有的模型為何突然垮掉？", C_BAD, .22, .046)).arrange(DOWN, buff=.34)
    chips.move_to([CX, fr.get_bottom()[1] - GAP - .02 - chips.height / 2, 0])
    chips.label = "end_chips"
    ttl = btxt(f"▶ 完整動畫・{long_len()}", .050, C_KEY, max_w=CW)
    ttl.move_to([CX, chips.get_bottom()[1] - GAP - .05 - ttl.height / 2, 0])
    ttl.label = "end_ttl"
    return dict(hdr=h, thumb=thumb, play=fr, ttl=ttl, chips=chips)


class Main(ShortScene):
    SEG = "main"

    def pop(self, st, t, *mobs, sfx="pop", gain=.38, run=.35, **kw):
        """把道具加進舞臺再淡入（同一個頂層物件，內部關係由構圖負責）。"""
        self.at(t)
        st.add(*mobs)
        self.at(t, *[FadeIn(m, **kw) for m in mobs], run_time=run, sfx=sfx, gain=gain)

    def construct(self):
        A, E = self.A, self.E
        # ---- k1：第 0 格就是完整構圖 ----
        h = hdr("JSON → 寫 Python", {"JSON": C_JSON, "Python": C_PTC}, .078)
        line = Line([-4.0, 3.75, 0], [3.05, 3.75, 0]).set_stroke(C_JSON, 9)
        big_ = faller(-2.35, 26.9, "GPT-4o", w=2.4, s=1.08, num=.072)
        num = VGroup(T("−26.9", .128, C_BAD, 1.05, 1.75, max_w=4.0), T("個百分點", .060, C_WHITE, 1.05, .75), T("同一份考卷", .044, C_SUB, 1.05, -.05))
        st = stage(line, T("JSON 的分數", .040, C_JSON, 1.7, 4.2), big_, num)
        self.add(h, st)
        self.at(.25, big_[2].animate(rate_func=wiggle).shift(RIGHT * .12), run_time=.6, sfx="thud", gain=.5)
        self.at(A("k1", .42), big_[2].animate(rate_func=there_and_back).shift(DOWN * .45), run_time=.5, sfx="thud", gain=.4)
        self.at(A("k1", .70), Indicate(num[0], scale_factor=1.12, color=C_BAD), run_time=.6, sfx="thud", gain=.45)
        # ---- k2 ----
        self.clear(E("k1", .02), [h, st])
        h = hdr("三款 OpenAI 模型都摔", {"都摔": C_BAD})
        f1, f2, f3 = faller(-3.0, 26.9, "GPT-4o", w=1.9), faller(-.55, 24.3, "GPT-5.4-mini", w=1.9), faller(1.85, 19.8, "GPT-4.1", w=1.8)
        st = stage(Line([-4.0, 3.75, 0], [3.05, 3.75, 0]).set_stroke(C_JSON, 9), f1)
        self.at(A("k2", 0, .02), FadeIn(h), FadeIn(st), run_time=.25)
        self.pop(st, A("k2", .14), f2, f3, sfx="thud", gain=.5, shift=DOWN * .5)
        self.at(A("k2", .74), *[Indicate(f[2], scale_factor=1.12, color=C_KEY) for f in (f1, f2, f3)], run_time=.6, sfx="tick", gain=.4)
        self.clear(E("k2", .12), [h, st])
        # ---- k3：一張一張填 ----
        h = hdr("用 JSON：一張一張填", {"JSON": C_JSON})
        me, box_ = agent(P(-2.9, .3), 1.35, "happy", "stand"), machine(P(1.75, .55), .98, "idle")
        nm = T("工具", .046, C_WHITE, 1.75, 2.3)
        st = stage(me, box_, nm)
        r1 = VGroup(slip(P(-.5, 3.75), .8), T("查訂單", .044, C_JSON, -.5, 4.62), arrow(P(-1.5, 2.8), P(.6, 2.8), C_JSON, 10))
        b1 = VGroup(arrow(P(.6, 1.45), P(-1.5, 1.45), C_SUB, 10), T("等結果", .044, C_SUB, -.5, 1.98))
        r2 = VGroup(arrow(P(-1.5, .1), P(.6, .1), C_JSON, 10), T("再填一張：查物流", .040, C_JSON, -.5, -1.9), slip(P(-.5, -.95), .8))
        self.at(A("k3", 0, .02), FadeIn(h), FadeIn(st), run_time=.35, sfx="pop", gain=.35)
        self.at(A("k3", .12), Indicate(me, scale_factor=1.06, color=C_WHITE), run_time=.5)
        self.pop(st, A("k3", .46), r1, sfx="slide", shift=RIGHT * .4)
        self.pop(st, A("k3", .68), b1, sfx="slide", shift=LEFT * .4)
        self.pop(st, A("k3", .84), r2, sfx="slide", shift=RIGHT * .4)
        self.clear(E("k3", .04), [h, st])
        # ---- k4：一支腳本 ----
        h = hdr("寫 Python：一次寫完", {"Python": C_PTC})
        sc = sheet(P(CX, 3.0), 1.3)
        ln = arrow(P(CX, 1.2), P(CX, -1.9), C_PTC, 16)
        c1 = VGroup(data_card(P(-2.6, .1), 1.5), T("查訂單", .046, C_WHITE, -2.6, -1.35))
        c2 = VGroup(data_card(P(1.65, .1), 1.5), T("查物流", .046, C_WHITE, 1.65, -1.35))
        st = stage(sc)
        self.at(A("k4", 0, .02), FadeIn(h), FadeIn(st), run_time=.35, sfx="pop", gain=.35)
        self.at(A("k4", .55))
        st.add(ln)
        self.at(A("k4", .55), GrowArrow(ln) if isinstance(ln, Arrow) else FadeIn(ln, shift=DOWN * .5), run_time=.4, sfx="whoosh", gain=.35)
        self.pop(st, A("k4", .75), c1, c2, sfx="ding", scale=1.1)
        self.clear(E("k4", .12), [h, st])
        # ---- k5：論文與考卷 ----
        h = lab(VGroup(btxt("The Bitter Lesson", .062), btxt("of Tool Calling", .062, C_KEY)).arrange(DOWN, buff=.14).move_to([CX, 5.2, 0]), "hdr")

        def exam(x, name, col):
            p = RoundedRectangle(corner_radius=.1, width=3.0, height=4.0).set_fill("#F5EAD3", 1).set_stroke(col, 7).move_to([x, .9, 0])
            ls = VGroup(*[Line([x - 1.05, y, 0], [x + (1.05 if i % 2 else .7), y, 0]).set_stroke("#A08B62", 5) for i, y in enumerate((.95, .4, -.15, -.7))])
            return VGroup(p, btxt(name, .056, "#33291A").move_to([x, 2.2, 0]), ls)
        e1, e2 = exam(-2.35, "JSON", C_JSON), exam(1.4, "Python", C_PTC)
        q = VGroup(T("同一份 309 題", .062, C_WHITE, CX, 3.75), T("BFCL v4 子集", .036, C_SUB, CX, -1.65))
        st = stage(e1, e2)
        self.at(A("k5", 0, .02), FadeIn(h), run_time=.35, sfx="pop", gain=.35)
        self.at(A("k5", .30), FadeIn(st, shift=UP * .3), run_time=.35, sfx="slide", gain=.35)
        self.pop(st, A("k5", .55), q, sfx="ding", scale=.95)
        self.at(A("k5", .82), Indicate(e1, scale_factor=1.05, color=C_JSON), Indicate(e2, scale_factor=1.05, color=C_PTC), run_time=.55)
        self.clear(E("k5", .12), [h, st])
        # ---- k6：同一個地方 ----
        h = hdr("全栽在同一個地方", {"同一個": C_KEY})
        bots = VGroup(*[VGroup(agent(P(x, 2.9), .95, "bad", "shrug"), btxt(n, .036, C_WHITE, max_w=2.2).move_to([x, 4.45, 0]))
                        for x, n in ((-3.0, "GPT-4o"), (-.55, "GPT-5.4-mini"), (1.95, "GPT-4.1"))])
        st = stage(bots)
        hole = VGroup(*[arrow(P(x, 1.4), P(CX + (x - CX) * .3, .15), C_BUG, 10) for x in (-3.0, -.55, 1.95)])
        key = VGroup(RoundedRectangle(corner_radius=.28, width=3.6, height=1.9).set_fill("#241A3D", 1).set_stroke(C_BUG, 7).move_to([CX, -1.05, 0]), T("換行", .105, C_BUG, CX, -1.05))
        self.at(A("k6", 0, .02), FadeIn(h), FadeIn(st), run_time=.35, sfx="pop", gain=.35)
        self.pop(st, A("k6", .52), hole, sfx="slide", shift=DOWN * .3)
        self.pop(st, A("k6", .85), key, sfx="thud", gain=.5, scale=1.2)
        self.clear(E("k6", .22), [h, st])
        # ---- k7：真的斷行 vs 寫成 \n ----
        h = hdr("換行，寫成了兩個字", {"兩個字": C_BUG})

        def code(y, hh, col, title, rows):
            b = RoundedRectangle(corner_radius=.2, width=CW, height=hh).set_fill("#0B1220", 1).set_stroke(col, 5).move_to([CX, y, 0])
            t = btxt(title, .046, col)
            t.move_to([IL + t.width / 2, y + hh / 2 - .5, 0])
            return VGroup(b, t, *rows)
        good = VGroup(*[btxt(s_, .046, C_WHITE, mono=True) for s_ in ("a = 查訂單()", "b = 查物流(a)", "print(b)")]).arrange(DOWN, buff=.2, aligned_edge=LEFT)
        good.move_to([IL + good.width / 2, 2.85, 0])
        one = VGroup(btxt("a=查訂單()", .038, C_WHITE, mono=True), btxt("\\n", .070, C_BUG, mono=True), btxt("b=查物流(a)", .038, C_WHITE, mono=True), btxt("\\n", .070, C_BUG, mono=True)).arrange(RIGHT, buff=.1)
        if one.width > IW:
            one.scale_to_fit_width(IW)
        one.move_to([CX, -.95, 0])
        g1 = code(3.2, 2.9, C_GOOD, "本來要真的斷行", [good])
        g2 = code(-.6, 2.5, C_BUG, "它們寫成這樣", [one])
        st = stage(g1)
        self.at(A("k7", 0, .02), FadeIn(h), FadeIn(st), run_time=.35, sfx="pop", gain=.35)
        self.pop(st, A("k7", .50), g2, sfx="slide")
        self.at(A("k7", .76), Indicate(one[1], scale_factor=1.35, color=C_BUG), Indicate(one[3], scale_factor=1.35, color=C_BUG), run_time=.6, sfx="thud", gain=.45)
        self.clear(E("k7", .12), [h, st])
        # ---- k8：卡在門口 ----
        h = hdr("還沒跑，就報錯", {"報錯": C_BAD})
        strip = VGroup(RoundedRectangle(corner_radius=.16, width=CW, height=1.15).set_fill("#0B1220", 1).set_stroke(C_BUG, 5).move_to([CX, 3.75, 0]), one.copy().scale(.97).move_to([CX, 3.75, 0]))
        m0, m1 = machine(P(CX, 1.4), .85, "idle"), machine(P(CX, 1.4), .85, "bad")
        dn = arrow(P(CX, 3.08), P(CX, 2.5), C_BUG, 12)
        st = stage(strip)
        self.at(A("k8", 0, .02), FadeIn(h), FadeIn(st), run_time=.35, sfx="pop", gain=.35)
        self.pop(st, A("k8", .22), dn, m0, sfx="slide")
        err = VGroup(RoundedRectangle(corner_radius=.14, width=5.2, height=2.3).set_fill("#2A1018", 1).set_stroke(C_BAD, 5).move_to([CX, -1.05, 0]), T("SyntaxError", .062, C_BAD, CX, -.42))     # 機器吐出來的錯誤單，不蓋在機器上
        self.at(A("k8", .55))
        st.remove(m0)
        st.add(m1)
        self.remove(m0)
        self.at(A("k8", .55), m1.animate(rate_func=wiggle).shift(RIGHT * .1), run_time=.4, sfx="thud", gain=.5)
        self.pop(st, A("k8", .64), err, sfx="thud", scale=1.3)
        z = T("0 分", .115, C_WHITE, CX, -1.42)
        self.pop(st, A("k8", .86), z, sfx="thud", gain=.55, scale=1.4)
        self.clear(E("k8", .24), [h, st])
        # ---- k9：刀套 ----
        h = hdr("刀套沒拆，切得斷嗎？", {"刀套": C_BUG})
        chef = agent(P(-2.6, .15), 1.45, "sweat", "shrug", True)
        kn, ca = knife(P(1.0, 3.1), 1.25, True, angle=-14), carrot(P(1.3, 1.45), 1.15, 0)
        board_ = VGroup(RoundedRectangle(corner_radius=.12, width=3.1, height=1.9).set_fill("#F5EAD3", 1).set_stroke("#8A6A45", 6).move_to([1.35, -.95, 0]),
                        btxt("評分表", .036, "#7A6A4C").move_to([1.35, -.4, 0]), btxt("不會切菜", .062, "#B3261E").move_to([1.35, -1.1, 0]))
        st = stage(chef, kn, ca)
        self.at(A("k9", 0, .02), FadeIn(h), FadeIn(st), run_time=.35, sfx="pop", gain=.35)
        self.at(A("k9", .30), kn.animate(rate_func=there_and_back).shift(DOWN * .55), run_time=.55, sfx="thud", gain=.45)
        self.pop(st, A("k9", .62), board_, sfx="slide")
        self.clear(E("k9", .2), [h, st])
        # ---- k10、k10b：拿掉三個 ----
        h = hdr("把三個先拿掉", {"拿掉": C_KEY})
        out3 = VGroup(*[chip(P(x, 4.0), 1.5, C_BUG) for x in (-2.2, CX, 1.25)])
        an = VGroup(*[chip(P(CX + (i - 2) * 1.22, 1.75), 1.45, C_PTC) for i in range(5)])
        t1 = VGroup(T("Anthropic 五款", .046, C_WHITE, CX, 2.75), an, T("打平或小贏", .064, C_GOOD, CX, .75))
        op = VGroup(*[chip(P(-3.35 + i * .98, -1.3), 1.15, C_PTC) for i in range(3)])
        t2 = VGroup(T("最新三款 GPT-5.6", .046, C_WHITE, CX, -.3), op, T("+4.2～+10.6", .066, C_GOOD, 1.25, -1.12, max_w=3.3), T("個百分點", .036, C_SUB, 1.25, -1.85))
        st = stage(out3)
        self.at(A("k10", 0, .02), FadeIn(h), FadeIn(st), run_time=.3, sfx="pop", gain=.35)
        self.at(A("k10", .30))
        st.remove(out3)
        self.at(A("k10", .30), out3.animate.set_opacity(.0).shift(UP * .5), run_time=.45, sfx="whoosh", gain=.4)
        self.remove(out3)
        self.pop(st, A("k10", .52), t1, sfx="ding")
        self.pop(st, A("k10b", 0, .02), t2, sfx="ding")
        self.at(A("k10b", .62), Indicate(t2[2], scale_factor=1.12, color=C_GOOD), run_time=.6, sfx="ding", gain=.4)
        self.clear(E("k10b", .3), [h, st])
        # ---- k11 ----
        h = hdr("AI 變笨了？先問一句", {"先問一句": C_KEY})
        a1 = VGroup(agent(P(-2.4, 2.2), 1.3, "bad", "shrug"), T("真的不會？", .054, C_WHITE, -2.4, -.3, max_w=3.3))
        a2 = VGroup(knife(P(1.35, 1.7), 1.0, True, angle=-14), T("刀套沒拆？", .054, C_BUG, 1.35, -.3, max_w=3.3))
        orr = T("還是", .050, C_KEY, -.5, 3.95)
        st = stage(a1)
        self.at(A("k11", 0, .02), FadeIn(h), FadeIn(st), run_time=.35, sfx="pop", gain=.35)
        self.pop(st, A("k11", .74), orr, a2, sfx="ding")
        self.clear(E("k11", .16), [h, st])
        # ---- k12 ----
        es = end_state()
        self.at(A("k12", 0, .02), FadeIn(es["hdr"]), FadeIn(es["thumb"]), run_time=.3, sfx="pop", gain=.35)
        self.at(A("k12", .34), FadeIn(es["chips"][0]), run_time=.35, sfx="tick", gain=.4)
        self.at(A("k12", .64), FadeIn(es["chips"][1]), run_time=.35, sfx="tick", gain=.4)
        self.at(A("k12", .84), FadeIn(es["ttl"]), run_time=.35, sfx="ding", gain=.45)
        self.finish()


class _Outro(ShortScene):
    FADE_TTL = False

    def base(self):
        es = end_state()
        self.add(es["thumb"], es["hdr"], es["ttl"], es["chips"])
        if self.FADE_TTL:
            self.at(0.0, FadeOut(es["ttl"]), run_time=0.16)
        return es


class OutroYT(_Outro):
    SEG = "outro_yt"

    def construct(self):
        A = self.A
        es = self.base()
        ry = es["ttl"].get_bottom()[1] - GAP - 0.42
        arr = Arrow(start=np.array([-3.0, ry, 0]), end=np.array([-3.85, -4.2, 0]), buff=0, color=C_KEY,
                    stroke_width=26, max_tip_length_to_length_ratio=0.32, max_stroke_width_to_length_ratio=20, tip_length=0.6)
        arr.label = "arrow"
        rel = lab(tag("相關影片", C_KEY, .22, 0.046, C_KEY), "rel")
        rel.move_to([-2.55 + rel.width / 2, ry, 0])
        self.at(A("oy", 0.0, 0.17), GrowArrow(arr), FadeIn(rel), Indicate(es["play"], scale_factor=1.0, color=C_KEY),
                run_time=0.45, sfx="pop", gain=0.5)
        d = (arr.get_end() - arr.get_start())
        d = d / np.linalg.norm(d) * 0.09
        t = A("oy", 0.0, 0.66)
        end = self.seg["duration"]
        while t + 0.5 < end - 0.05:
            self.at(t, arr.animate(rate_func=there_and_back).shift(-d), run_time=0.5)
            t += 0.58
        self.finish()


class OutroSocial(_Outro):
    SEG = "outro_social"
    FADE_TTL = True

    def construct(self):
        A = self.A
        es = self.base()
        top = es["chips"].get_bottom()[1] - GAP - 0.02
        bar = RoundedRectangle(corner_radius=0.45, width=CW - 0.2, height=0.9).set_fill("#F8FAFC", 1).set_stroke(C_KEY, 3)\
            .move_to([CX, top - 0.45, 0])
        mag = VGroup(Circle(radius=0.17).set_stroke("#0F172A", 5), Line(ORIGIN, np.array([0.16, -0.16, 0])).set_stroke("#0F172A", 6)
                     .shift(np.array([0.17, -0.17, 0]))).scale(0.8)
        mag.move_to([bar.get_left()[0] + PADX + 0.12 + mag.width / 2, bar.get_y(), 0])
        q = Text("DataSci Ocean", font=FONT, weight=BOLD, font_size=fs(0.046), color="#0F172A").next_to(mag, RIGHT, buff=0.3)
        mag.nocheck = True
        sbar = Group(bar, mag)
        sbar.card_box = bar
        sbar.label = "searchbar"
        com = lab(tag("完整動畫連結 → 留言區", C_KEY, .22, 0.040, C_KEY), "comment")
        com.move_to([CX, bar.get_bottom()[1] - 0.34 - com.height / 2, 0])
        self.at(A("os", 0.0, 0.17), GrowFromCenter(sbar), run_time=0.3, sfx="pop", gain=0.45)
        sbar.add(q)
        self.at(A("os", 0.2), AddTextLetterByLetter(q), run_time=0.7, sfx="tick", gain=0.35)
        self.at(A("os", 0.62), FadeIn(com), Indicate(es["play"], scale_factor=1.0, color=C_KEY), run_time=0.4, sfx="ding", gain=0.5)
        self.at(A("os", 0.9), Indicate(com, scale_factor=1.0, color=C_WHITE), run_time=0.45)
        self.finish()
