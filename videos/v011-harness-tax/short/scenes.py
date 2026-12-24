"""v011 衍生 Short（沿用 v006～v010 產線）（9:16，1080×1920）：Dark Terminal Editorial × Bento，複用 ../world.py 元件庫。

三個場景類別：Main（共用前段 k1–k8）＋ OutroYT（左下角相關影片）＋ OutroSocial（YouTube 搜尋＋留言區）。

v2 版面紀律（使用者回饋：播放中有元素重疊破版）：
- 每拍最多 2 張主卡片；卡片＝card()：底框＋所有內容包成同一個頂層 VGroup，不用 overlap_ok。
- 卡片內距左右 ≥ 0.30、上下 ≥ 0.25；獨立元件之間 ≥ 0.35；換場先 FadeOut 清場，再進下一拍。
- 自動檢查每 7 格（0.23 秒，含轉場中）：① 安全區 ② 任兩個可見頂層物件 bbox 重疊 ③ 間距 < 0.33 ④ 卡片內距。
  結果寫 out/<id>/short/layout-<場景>.txt，必須零違規。
渲染：uv run python videos/v011-harness-tax/short/build.py render -q h
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from world import *  # noqa: E402,F401,F403   （kit 在 16:9 預設下載入：字級單位與長片一致）

SDIR = Path(__file__).resolve().parent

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
CAP_Y = -3.5
CAPF = 0.062                               # 字幕字級（約 63 px 字高）
THUMB = SDIR.parent / "thumbs" / "A.png"
LOGO = ROOT / "assets/brand/logo.png"
HDR_Y = 5.45

HL = {  # 字幕上色
    "44.9%": C_RED, "16.2%": C_RED, "60 個": C_RED, "一次只能叫一個函式": C_RED, "塞進對話框": C_RED, "重複叫": C_RED,
    "69.4%": C_GREEN, "0.3%": C_GREEN, "Bash": C_GREEN, "小程式": C_GREEN, "外面": C_GREEN, "pipe": C_GREEN, "乾淨的答案": C_GREEN,
    "6.2 個百分點": C_AMBER, "7 分鐘": C_AMBER, "自己寫的": C_AMBER, "DataSci Ocean": C_AMBER, "大漲": C_AMBER,
    "左下角": C_AMBER, "留言區": C_AMBER, "問題是": C_AMBER,
}


def btxt(s, frac, color=C_WHITE, t2c=None, max_w=None, mono=False):
    t = Text(s, font=MONO if mono else FONT, weight=BOLD, font_size=fs(frac), color=color, t2c=t2c or {})
    if max_w and t.width > max_w:
        t.scale_to_fit_width(max_w)
    return t


def cap_mob(lines):
    ts = VGroup(*[btxt(l, CAPF, C_WHITE, {k: v for k, v in HL.items() if k in l}) for l in lines])
    ts.arrange(DOWN, buff=0.18)
    box = RoundedRectangle(corner_radius=0.24, width=max(t.width for t in ts) + 0.7, height=ts.height + 0.46)\
        .set_fill("#04060B", 0.86).set_stroke(CARD_STROKE, 2.2)
    ts.move_to(box)
    return VGroup(box, ts)


def vcanvas(accent=C_GREEN, pos=np.array([2.0, 4.5, 0])):
    bg = Rectangle(width=10, height=17).set_fill(DARK_BG, 1).set_stroke(width=0)
    grid = VGroup()
    for x in np.linspace(-4.5, 4.5, 11):
        grid.add(Line([x, -8.5, 0], [x, 8.5, 0]).set_stroke(GRID_LINE, 1.0, opacity=0.5))
    for y in np.linspace(-8.1, 8.1, 19):
        grid.add(Line([-5, y, 0], [5, y, 0]).set_stroke(GRID_LINE, 1.0, opacity=0.5))
    glow = Circle(radius=4.6).set_fill(accent, 0.08).set_stroke(width=0).move_to(pos)
    glow2 = Circle(radius=2.4).set_fill(accent, 0.06).set_stroke(width=0).move_to(pos)
    g = VGroup(bg, grid, glow, glow2)
    g.nocheck = True
    g.set_z_index(-10)
    return g


def card(h, top, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.92, stroke_w=2.6, label="card", w=CW):
    """Bento 卡片容器：底框是第 0 個子物件，其他內容一律 add 進同一個 VGroup。"""
    box = RoundedRectangle(corner_radius=0.22, width=w, height=h).set_fill(fill, fill_op).set_stroke(stroke, stroke_w)
    box.move_to([CX, top - h / 2, 0])
    g = VGroup(box)
    g.card_box = box
    g.label = label
    return g


def in_top(c, y_off=0.0):
    """卡片內第一列（標題列）的 y：距上框 PADY。"""
    return c.card_box.get_top()[1] - PADY - y_off


def put_tl(m, c, dy=0.0):
    return m.move_to([IL + m.width / 2, in_top(c) - m.height / 2 - dy, 0])


def put_tr(m, c, dy=0.0):
    return m.move_to([IR - m.width / 2, in_top(c) - m.height / 2 - dy, 0])


def tile_grid(center, rows=6, cols=10, w=0.26, h=0.17, gap=0.05, color=C_RED):
    c = np.array(center, dtype=float)
    g = VGroup()
    W, H = cols * w + (cols - 1) * gap, rows * h + (rows - 1) * gap
    for r in range(rows):
        for k in range(cols):
            g.add(RoundedRectangle(corner_radius=0.035, width=w, height=h).set_fill(color, 0.55).set_stroke(color, 1.2)
                  .move_to(c + np.array([-W / 2 + w / 2 + k * (w + gap), H / 2 - h / 2 - r * (h + gap), 0])))
    return g


def fn_chip(s, color=C_SUB, stroke=CARD_STROKE, w=2.5, h=0.58):
    b = RoundedRectangle(corner_radius=0.1, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(stroke, 2.2)
    t = Text(s, font=MONO, font_size=30, color=color, weight=BOLD)
    if t.width > w - 0.4:
        t.scale_to_fit_width(w - 0.4)
    t.move_to(b)
    return VGroup(b, t)


def data_pack(w=2.7, h=0.66, color="#64748B"):
    b = RoundedRectangle(corner_radius=0.08, width=w, height=h).set_fill(color, 0.85).set_stroke(DARK_BG, 1.5)
    rows = VGroup(*[Line([-w / 2 + 0.25, 0, 0], [w / 2 - 0.25 - 0.5 * (i % 2), 0, 0]).set_stroke("#CBD5E1", 3, opacity=0.6)
                    for i in range(3)]).arrange(DOWN, buff=0.12).move_to(b)
    return VGroup(b, rows)


def pill(text, color, frac=0.042, txt=None, fill_op=0.22):
    return pill_badge(text, color, fill_op, frac, txt or color)


def term_box(w, h, lines, pos, accent=C_GREEN, code_h=None):
    box = RoundedRectangle(corner_radius=0.16, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(accent, 2.0).move_to(pos)
    dots = VGroup(*[Dot(radius=0.065, color=c) for c in ("#FF5F56", "#FFBD2E", "#27C93F")]).arrange(RIGHT, buff=0.12)\
        .move_to(box.get_corner(UL) + np.array([0.42, -0.22, 0]))
    code = VGroup(*[Text(s, font=MONO, font_size=28, color=accent if i == 0 else C_WHITE) for i, s in enumerate(lines)])\
        .arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    avail_h = h - 0.5 - 0.2          # 圓點列下方
    code.scale_to_fit_height(min(code_h or avail_h, avail_h))
    if code.width > w - 0.7:
        code.scale_to_fit_width(w - 0.7)
    code.move_to([box.get_left()[0] + 0.35 + code.width / 2, box.get_bottom()[1] + 0.2 + avail_h / 2, 0])
    return box, dots, code

# ---------------- 場景基底 ----------------
def _fade_ins(anims):
    out = []
    for an in anims:
        if isinstance(an, (FadeIn, GrowFromEdge, GrowFromCenter)):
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
        self.cap_layer.nocheck = True        # 字幕另外檢查（只看正在顯示的那一條）
        self.cap_layer.set_z_index(200)
        self.cap_idx = -1
        self.cap_t0 = 0.0
        self.cap_vis = None
        self.add(self.cap_layer)
        self._n = 0
        self.cap_layer.add_updater(lambda m, dt: self._tick(dt))   # mobject updater → 每格重畫，不被烘進靜態背景

    def get_time_progression(self, run_time, *a, **kw):
        """同 kit.Timed：先把 run_time 對齊整數格再減半格，避免浮點誤差多畫一格。"""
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
            # 等待期間先藏起這一拍要淡入的物件（它們常先被 add 進卡片，否則會先露出來、再從透明淡入＝閃一下）
            hidden, seen = [], set()
            fam = [x for an in _fade_ins(anims) for x in an.mobject.get_family() if isinstance(x, VMobject)]
            for x in fam:                       # 先全部記下原始不透明度（同一物件只記一次），再一起藏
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
        """進場動畫（FadeIn／GrowFromCenter…）會把卡片裡的子物件另外加成頂層；播完就拿掉重複的那份。"""
        inner = set()
        for m in self.mobjects:
            for sm in m.get_family()[1:]:
                inner.add(id(sm))
        dup = [m for m in self.mobjects if id(m) in inner]
        if dup:
            self.remove(*dup)

    def clear(self, t, mobs, run=0.2):
        """換場：舊元件完整淡出（之後才進下一拍）。"""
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
                    if not self._visible(ch):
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




def bar_pair(c, y, ratio, col, w=None, x0=None):
    x0 = IL if x0 is None else x0
    w = (IR - x0) if w is None else w
    bg = RoundedRectangle(corner_radius=0.17, width=w, height=0.34).set_fill("#1E293B", 1).set_stroke(width=0)\
        .move_to([x0 + w / 2, y, 0])
    fw = max(0.34, w * ratio)
    fg = RoundedRectangle(corner_radius=0.17, width=fw, height=0.34).set_fill(col, 0.95).set_stroke(width=0)\
        .move_to([x0 + fw / 2, y, 0])
    return bg, fg



# ---------------- v011 Short 專屬設定 ----------------
THUMB = SDIR.parent / "thumbs" / "A.png"       # 長片縮圖 A
HL = {  # 字幕上色
    "5.1 倍": C_AMBER, "0.152": C_RED, "0.030": C_GREEN, "幾乎一樣": C_GREEN, "整包重送": C_HIST, "一份錢": C_AMBER,
    "5 個": C_GREEN, "18 個": C_RED, "31.2%": C_RED, "3 到 24 倍": C_SUB_A,
    "看不出差異": C_GREEN, "左下角": C_AMBER, "留言區": C_AMBER, "DataSci Ocean": C_AMBER,
}


def long_len():
    d = json.loads((SDIR.parent / "timeline.json").read_text())["duration"]
    m, s = divmod(int(round(d)), 60)
    return f"{m} 分 {s} 秒"


def end_state():
    """Main 最後一格＝兩個片尾的第一格：長片縮圖＋三個問題膠囊＋片長。"""
    hdr = btxt("哪些 Harness 功能，真的值得？", 0.060, C_WHITE, {"值得？": C_GREEN}, max_w=CW)
    hdr.move_to([CX, HDR_Y, 0])
    hdr.label = "end_hdr"
    img = ImageMobject(str(THUMB)).set_resampling_algorithm(RESAMPLING_ALGORITHMS["bicubic"])
    img.width = 3.2
    top = hdr.get_bottom()[1] - GAP - 0.05
    img.move_to([CX, top - 0.06 - img.height / 2, 0])
    frame = RoundedRectangle(corner_radius=0.12, width=img.width + 0.12, height=img.height + 0.12)\
        .set_fill(opacity=0).set_stroke(C_AMBER, 3.2).move_to(img)
    thumb = Group(img, frame)
    thumb.label = "thumb"
    chips = VGroup(pill("① 長任務：歷史越滾越貴", C_HIST, 0.044, C_WHITE), pill("② 早點壓縮，為什麼更貴？", C_GREEN, 0.044, C_WHITE),
                   pill("③ Harness 該做的三件基本功", C_BASIC, 0.044, C_WHITE)).arrange(DOWN, buff=0.34, aligned_edge=LEFT)
    if chips.width > CW - 0.2:
        chips.scale_to_fit_width(CW - 0.2)
    chips.move_to([CX, frame.get_bottom()[1] - GAP - 0.02 - chips.height / 2, 0])
    chips.label = "end_chips"
    ttl = btxt(f"▶ 完整動畫・{long_len()}", 0.052, C_AMBER, max_w=CW)
    ttl.move_to([CX, chips.get_bottom()[1] - GAP - 0.05 - ttl.height / 2, 0])
    ttl.label = "end_ttl"
    return dict(hdr=hdr, thumb=thumb, play=frame, ttl=ttl, chips=chips)


def crab_s(pos, s, mood, shell, **kw):
    """Short 用：殼往右後方退一點，眼睛和最近的工具方塊之間留出空隙（Short 審第 1 輪）。"""
    c = crab(pos, s, mood, shell, **kw)
    if shell:
        c[0].shift(RIGHT * 0.22 * s + UP * 0.06 * s)
    return c


def at_c(m, x, y):
    return m.move_to([x, y, 0])


def hdr_of(s, t2c=None, frac=0.066):
    return lab(btxt(s, frac, C_WHITE, t2c or {}, max_w=CW), "hdr").move_to([CX, HDR_Y, 0])


# ================= Main：共用前段 =================
class Main(ShortScene):
    SEG = "main"

    def construct(self):
        A, E = self.A, self.E
        LX, RX = CX - 1.75, CX + 1.75
        # ---------- 拍 1（k1–k2）：同一個模型換殼，帳單 5.1×、成功率相近（第 0 幀就是完整構圖） ----------
        hdr = hdr_of("同一個 AI 模型・換個 Harness", {"換個 Harness": C_HARN}, 0.060)
        ctop = hdr.get_bottom()[1] - GAP - 0.1
        c1 = card(5.1, ctop, label="vs_card")
        t1 = put_tl(B("GPT-5.6 Luna・SWE-bench Lite", 0.040, C_MODEL), c1)
        cr1 = crab_s(ORIGIN, 1.0, "sweat", "cc")
        cr2 = crab_s(ORIGIN, 1.0, "happy", "pi")
        y0 = t1.get_bottom()[1] - 0.35
        cr1.move_to([LX, y0 - cr1.height / 2, 0])
        cr2.move_to([RX, cr1.get_y() - 0.1, 0])
        n1 = B("Claude Code", 0.044, C_WHITE).move_to([LX, cr1.get_bottom()[1] - 0.3, 0])
        n2 = B("Pi", 0.044, C_WHITE).move_to([RX, n1.get_y(), 0])
        p1 = btxt("$0.152／題", 0.052, C_RED).move_to([LX, n1.get_bottom()[1] - 0.36, 0])
        p2 = btxt("$0.030／題", 0.052, C_GREEN).move_to([RX, p1.get_y(), 0])
        c1.add(t1, cr1, cr2, n1, n2, p1, p2)
        c2 = card(1.45, c1.card_box.get_bottom()[1] - GAP - 0.05, label="verdict_card", stroke=C_AMBER)
        big51 = btxt("帳單 5.1×", 0.068, C_AMBER)
        sim = VGroup(btxt("≈", 0.06, C_GREEN), btxt("成功率相近", 0.044, C_GREEN)).arrange(RIGHT, buff=0.12)
        big51.move_to([IL + big51.width / 2 + 0.3, c2.card_box.get_y(), 0])
        sim.move_to([IR - sim.width / 2 - 0.3, c2.card_box.get_y(), 0])
        c2.add(big51, sim)
        self.add(hdr, c1, c2)
        self.at(A("k1", 0.45), Indicate(big51, scale_factor=1.12, color=C_AMBER), run_time=0.6, sfx="thud", gain=0.45)
        self.at(A("k1", 0.8), Indicate(sim, scale_factor=1.1, color=C_GREEN), run_time=0.5)
        tools = B("4 個工具", 0.040, C_SUB).move_to([RX, p2.get_bottom()[1] - 0.27, 0])
        self.at(A("k2", 0.15), Indicate(p1, scale_factor=1.15, color=C_RED), Wiggle(cr1), run_time=0.6, sfx="pop", gain=0.35)
        c1.add(tools)
        self.at(A("k2", 0.5), FadeIn(tools, shift=DOWN * 0.1), Indicate(p2, scale_factor=1.15, color=C_GREEN), run_time=0.6, sfx="pop", gain=0.35)
        self.clear(E("k2", 0.05), [hdr, c1, c2], run=0.18)

        # ---------- 拍 2（k3）：過磅站：整包重送、按 token 計費 ----------
        h2 = hdr_of("錢燒在哪？", {"錢燒在哪？": C_AMBER})
        c3 = card(4.6, ctop, label="scale_card")
        t3 = put_tl(B("模型 API：不記得上一句", 0.044, C_PREFIX), c3)
        st = weigh_station(ORIGIN, 5.6, 3.6, None, C_PREFIX, 0.1)
        st.move_to([CX + 0.2, t3.get_bottom()[1] - 0.3 - st.height / 2, 0])
        st_hot = weigh_station(ORIGIN, 5.6, 3.6, None, C_PREFIX, 0.9).move_to(st)
        plat_y = st[1].get_top()[1]
        def walker_of(n):
            w = VGroup(crab_s(ORIGIN, 0.75, "sweat", "cc"), scroll(ORIGIN, n, C_HIST, 0.6, 0.12))
            w[0].move_to([IL + 0.2 + w[0].width / 2, plat_y + w[0].height / 2 + 0.02, 0])
            w[1].next_to(w[0], RIGHT, buff=0.05).align_to(w[0], DOWN)
            return w
        walker = walker_of(2)
        walker.pass_ok = True   # 刻意走上秤台
        rnd = B("第 1 輪", 0.040, C_SUB).move_to([IR - 0.7, t3.get_y(), 0])
        c3.add(t3, st)
        self.at(A("k3", 0.0, 0.02), FadeIn(h2), FadeIn(c3), run_time=0.35, sfx="pop", gain=0.35)
        c3.add(walker, rnd)
        self.at(A("k3", 0.12), FadeIn(walker, shift=RIGHT * 0.4), FadeIn(rnd), run_time=0.4, sfx="slide", gain=0.35)
        for i, (n, ndl, frac) in enumerate(((2, 0.3, 0.22), (4, 0.6, 0.4), (7, 0.92, 0.56))):
            on = walker_of(n).shift(RIGHT * 1.6)
            hot = weigh_station(ORIGIN, 5.6, 3.6, None, C_PREFIX, ndl).move_to(st)
            anims = [Transform(walker, on), Transform(st, hot)]
            if i:
                anims.append(Transform(rnd, B(f"第 {i + 1} 輪", 0.040, C_SUB).move_to(rnd)))
            self.at(A("k3", frac), *anims, run_time=0.45, sfx="thud" if i == 2 else "tick", gain=0.4)
            if i < 2:
                self.at(A("k3", frac + 0.07), Transform(walker, walker_of(n + 1)), run_time=0.3)
        c4 = card(2.0, c3.card_box.get_bottom()[1] - GAP - 0.05, label="bill_card")
        chips = VGroup(pill("工具說明書", C_PREFIX, 0.044, C_WHITE), pill("歷史", C_HIST, 0.044, C_WHITE)).arrange(RIGHT, buff=0.3)
        chips.move_to([CX, in_top(c4) - chips.height / 2, 0])
        cost = btxt("一個 token 一份錢", 0.050, C_AMBER).move_to([CX, chips.get_bottom()[1] - 0.25 - 0.3, 0])
        c4.add(chips)
        self.at(A("k3", 0.68), FadeIn(c4), run_time=0.3)
        c4.add(cost)
        self.at(A("k3", 0.85), FadeIn(cost, shift=UP * 0.1), run_time=0.35, sfx="ding", gain=0.35)
        self.clear(E("k3", 0.05), [h2, c3, c4], run=0.18)

        # ---------- 拍 3（k4–k5）：23 個工具只用過 5 個；18 個沒用過的定義吃掉 31.2% ----------
        h3 = hdr_of("拆帳單：Claude Fable 5", {"Claude Fable 5": C_MODEL}, 0.056)
        c5 = card(4.5, ctop, label="wall_card", stroke=C_PREFIX)
        t5 = put_tl(B("Claude Code：23 個工具", 0.046, C_WHITE), c5)
        wall = tool_wall(ORIGIN, 23, (), 6, 0.62, 0.16)
        wall.move_to([CX, t5.get_bottom()[1] - 0.35 - wall.height / 2, 0])
        wall_on = tool_wall(ORIGIN, 23, (0, 3, 8, 13, 19), 6, 0.62, 0.16).move_to(wall)
        wall_grey = tool_wall(ORIGIN, 23, (0, 3, 8, 13, 19), 6, 0.62, 0.16, grey=True).move_to(wall)
        c5.add(t5, wall)
        c6 = card(2.1, c5.card_box.get_bottom()[1] - GAP - 0.05, label="share_card")
        used = btxt("90 次執行：只用過 5 個", 0.050, C_GREEN).move_to([CX, in_top(c6) - 0.3, 0])
        bar_bg, bar_fg = bar_pair(c6, used.get_y() - 0.68, 0.312, C_RED, w=4.6)
        share = btxt("31.2%", 0.058, C_RED).next_to(bar_bg, RIGHT, buff=0.3)
        c6.add(used)
        self.at(A("k4", 0.0, 0.02), FadeIn(h3), FadeIn(c5), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k4", 0.65), Transform(wall, wall_on), run_time=0.6, sfx="tick", gain=0.35)
        self.at(A("k4", 0.85), FadeIn(c6), run_time=0.35)
        self.at(A("k5", 0.05), Transform(wall, wall_grey), run_time=0.5, sfx="thud", gain=0.4)
        c6.add(bar_bg, bar_fg, share)
        self.at(A("k5", 0.6), FadeIn(bar_bg), GrowFromEdge(bar_fg, LEFT), FadeIn(share), run_time=0.6, sfx="pop", gain=0.4)
        self.clear(E("k5", 0.05), [h3, c5, c6], run=0.18)

        # ---------- 拍 5（k7）：子代理：成本 3～24 倍、成功率看不出差異 ----------
        h5 = hdr_of("更誇張：子代理", {"子代理": C_SUB_A})
        c9 = card(4.0, ctop, label="sub_card", stroke=C_SUB_A)
        boss = crab_s(ORIGIN, 1.0, "neutral", "codex")
        boss.move_to([IL + 0.3 + boss.width / 2, in_top(c9) - 0.25 - boss.height / 2, 0])
        kids = VGroup(*[crab_s(ORIGIN, 0.42, "neutral", "pi", col=C_SUB_A) for _ in range(6)]).arrange_in_grid(2, 3, buff=(0.25, 0.3))
        kids.move_to([IR - 0.1 - kids.width / 2, boss.get_y(), 0])
        tg = B("Codex：只加一段鼓勵派工的指令", 0.038, C_SUB).move_to([CX, c9.card_box.get_bottom()[1] + PADY + 0.25, 0])
        c9.add(boss, tg)
        c10 = card(2.6, c9.card_box.get_bottom()[1] - GAP - 0.05, label="mult_card")
        mult = btxt("成本 3～24 倍", 0.072, C_SUB_A).move_to([CX, in_top(c10) - 0.45, 0])
        ok = pill("成功率：看不出差異", C_GREEN, 0.044, C_WHITE)
        ok.move_to([CX, mult.get_bottom()[1] - 0.35 - ok.height / 2, 0])
        self.at(A("k7", 0.0, 0.02), FadeIn(h5), FadeIn(c9), run_time=0.35, sfx="pop", gain=0.35)
        c9.add(kids)
        self.at(A("k7", 0.25), LaggedStart(*[FadeIn(k, scale=0.5) for k in kids], lag_ratio=0.15), run_time=0.8, sfx="tick", gain=0.35)
        c10.add(mult)
        self.at(A("k7", 0.45), FadeIn(c10), run_time=0.4, sfx="thud", gain=0.45)
        c10.add(ok)
        self.at(A("k7", 0.78), FadeIn(ok, shift=UP * 0.1), run_time=0.35, sfx="ding", gain=0.35)

        # ---------- 拍 6（k8）：前提一句帶過 → 長片縮圖（＝片尾起始畫面） ----------
        es = end_state()
        auto = lab(note_slip("沒人按確認的自動跑分", ORIGIN, C_SUB), "auto")
        self.at(A("k8", 0.0, 0.02), FadeOut(c9), FadeOut(c10), ReplacementTransform(h5, es["hdr"]), run_time=0.3, sfx="swoosh", gain=0.3)
        self.at(A("k8", 0.1), FadeIn(es["thumb"]), run_time=0.35, sfx="slide", gain=0.4)
        self.at(A("k8", 0.4), LaggedStart(*[FadeIn(c) for c in es["chips"]], lag_ratio=0.3), run_time=0.75, sfx="tick", gain=0.35)
        self.at(A("k8", 0.8), Write(es["ttl"]), run_time=0.4, sfx="ding", gain=0.45)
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
        ry = es["ttl"].get_bottom()[1] - GAP - 0.3
        arrow = Arrow(start=np.array([-3.0, ry, 0]), end=np.array([-3.85, -4.2, 0]), buff=0, color=C_AMBER,
                      stroke_width=26, max_tip_length_to_length_ratio=0.32, max_stroke_width_to_length_ratio=20, tip_length=0.6)
        arrow.label = "arrow"
        rel = lab(pill("相關影片", C_AMBER, 0.046, C_AMBER, 0.22), "rel")
        rel.move_to([-2.55 + rel.width / 2, ry, 0])   # 標籤→箭頭→左下角連成一線；字幕留在原位（ux 第 2 輪）
        self.at(A("oy", 0.0, 0.17), GrowArrow(arrow), FadeIn(rel), Indicate(es["play"], scale_factor=1.0, color=C_AMBER),
                run_time=0.45, sfx="pop", gain=0.5)
        d = (arrow.get_end() - arrow.get_start())
        d = d / np.linalg.norm(d) * 0.09
        t = A("oy", 0.0, 0.66)
        end = self.seg["duration"]
        while t + 0.5 < end - 0.05:
            self.at(t, arrow.animate(rate_func=there_and_back).shift(-d), run_time=0.5)
            t += 0.58
        self.finish()


class OutroSocial(_Outro):
    SEG = "outro_social"
    FADE_TTL = True          # 社群版連「完整動畫・片長」一起讓位給搜尋列

    def construct(self):
        A = self.A
        es = self.base()
        top = es["chips"].get_bottom()[1] - GAP - 0.02
        bar = RoundedRectangle(corner_radius=0.45, width=CW - 0.2, height=0.9).set_fill("#F8FAFC", 1).set_stroke(C_AMBER, 3)\
            .move_to([CX, top - 0.45, 0])
        mag = VGroup(Circle(radius=0.17).set_stroke("#0F172A", 5), Line(ORIGIN, np.array([0.16, -0.16, 0])).set_stroke("#0F172A", 6)
                     .shift(np.array([0.17, -0.17, 0]))).scale(0.8)
        mag.move_to([bar.get_left()[0] + PADX + 0.12 + mag.width / 2, bar.get_y(), 0])
        yt = Text("YouTube", font=FONT, weight=BOLD, font_size=fs(0.036), color="#64748B").next_to(mag, RIGHT, buff=0.22)
        q = Text("DataSci Ocean", font=FONT, weight=BOLD, font_size=fs(0.046), color="#0F172A").next_to(mag, RIGHT, buff=0.3)
        sbar = Group(bar, mag)     # ux 第 2 輪：右側小 logo 手機上看不清，拿掉
        sbar.card_box = bar
        sbar.label = "searchbar"
        com = lab(pill("完整動畫連結 → 留言區", C_AMBER, 0.040, C_AMBER, 0.22), "comment")
        com.move_to([CX, bar.get_bottom()[1] - GAP - 0.02 - com.height / 2, 0])
        self.at(A("os", 0.0, 0.17), FadeIn(sbar), run_time=0.3, sfx="pop", gain=0.45)
        sbar.add(q)
        self.at(A("os", 0.2), AddTextLetterByLetter(q), run_time=0.7, sfx="tick", gain=0.35)
        self.at(A("os", 0.62), FadeIn(com), Indicate(es["play"], scale_factor=1.0, color=C_AMBER), run_time=0.4, sfx="ding", gain=0.5)
        self.at(A("os", 0.9), Indicate(com, scale_factor=1.0, color=C_WHITE), run_time=0.45)
        self.finish()
