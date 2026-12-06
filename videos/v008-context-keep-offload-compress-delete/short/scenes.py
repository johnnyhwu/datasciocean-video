"""v008 衍生 Short（沿用 v006 v2 產線）（9:16，1080×1920）：Dark Terminal Editorial × Bento，複用 ../world.py 元件庫。

三個場景類別：Main（共用前段 k1–k10）＋ OutroYT（左下角相關影片）＋ OutroSocial（YouTube 搜尋＋留言區）。

v2 版面紀律（使用者回饋：播放中有元素重疊破版）：
- 每拍最多 2 張主卡片；卡片＝card()：底框＋所有內容包成同一個頂層 VGroup，不用 overlap_ok。
- 卡片內距左右 ≥ 0.30、上下 ≥ 0.25；獨立元件之間 ≥ 0.35；換場先 FadeOut 清場，再進下一拍。
- 自動檢查每 7 格（0.23 秒，含轉場中）：① 安全區 ② 任兩個可見頂層物件 bbox 重疊 ③ 間距 < 0.33 ④ 卡片內距。
  結果寫 out/<id>/short/layout-<場景>.txt，必須零違規。
渲染：uv run python videos/v006-bash-vs-typed-tools/short/build.py render -q h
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


# ---------------- v008 Short 專屬設定 ----------------
THUMB = SDIR.parent / "thumbs" / "C.png"   # ux 第 1 輪：A 的「別急著壓縮／97 條」短片沒鋪陳，改用「留？存？壓？刪？」
HL = {  # 字幕上色
    "19 倍": C_AMBER, "三個問題": C_AMBER, "左下角": C_AMBER, "留言區": C_AMBER, "DataSci Ocean": C_AMBER, "沒有記憶": C_AMBER,
    "945,000": C_RED, "再付一次錢": C_RED, "全倒進來": C_RED, "大木箱": C_RED,
    "48,600": C_GREEN, "小程式": C_GREEN, "在外面篩完": C_GREEN, "20 行標題": C_GREEN, "還是該留": C_GREEN,
}


def end_state():
    """Main 最後一格＝兩個片尾的第一格。ux 第 2 輪：三個問題從 k10 一路留到片尾結束；縮圖縮小、標題對上「放哪一格」。"""
    hdr = btxt("三個問題，決定放哪一格", 0.064, C_WHITE, {"三個問題": C_AMBER}, max_w=CW)
    hdr.move_to([CX, HDR_Y, 0])
    hdr.label = "end_hdr"
    img = ImageMobject(str(THUMB)).set_resampling_algorithm(RESAMPLING_ALGORITHMS["bicubic"])
    img.width = 3.0
    top = hdr.get_bottom()[1] - GAP - 0.05
    img.move_to([CX, top - 0.06 - img.height / 2, 0])
    frame = RoundedRectangle(corner_radius=0.12, width=img.width + 0.12, height=img.height + 0.12)\
        .set_fill(opacity=0).set_stroke(C_AMBER, 3.2).move_to(img)
    thumb = Group(img, frame)
    thumb.label = "thumb"
    chips = VGroup(pill("① 之後還要原文嗎？", C_GREEN, 0.044, C_WHITE), pill("② 它有多大？", C_BLUE, 0.044, C_WHITE),
                   pill("③ 會一直小改嗎？", C_PURPLE, 0.044, C_WHITE)).arrange(DOWN, buff=0.37, aligned_edge=LEFT)
    chips.move_to([CX, frame.get_bottom()[1] - GAP - 0.02 - chips.height / 2, 0])
    chips.label = "end_chips"
    ttl = btxt("▶ 完整動畫・13 分 55 秒", 0.052, C_AMBER, max_w=CW)
    ttl.move_to([CX, chips.get_bottom()[1] - GAP - 0.05 - ttl.height / 2, 0])
    ttl.label = "end_ttl"
    return dict(hdr=hdr, thumb=thumb, play=frame, ttl=ttl, chips=chips)


def cell_grid(center, cols=25, rows=20, cell=0.105, gap=0.03, hot=(), col="#64748B", op=0.75):
    """500 格 issue 板；hot 是含 bug 的那 20 格的索引。"""
    c = np.array(center, dtype=float)
    W, H = cols * cell + (cols - 1) * gap, rows * cell + (rows - 1) * gap
    g = VGroup()
    for r in range(rows):
        for k in range(cols):
            g.add(Square(side_length=cell).set_fill(col, op).set_stroke(width=0)
                  .move_to(c + np.array([-W / 2 + cell / 2 + k * (cell + gap), H / 2 - cell / 2 - r * (cell + gap), 0])))
    return g


def wood_crate(pos, s=1.0, label=None):
    """看得出是木箱：外框＋兩條橫木板縫＋兩側立柱＋四角釘子（ux 第 1 輪：棕框加 X 像破圖示）。"""
    p = np.array(pos, dtype=float)
    w, h = 1.6 * s, 1.15 * s
    body = Rectangle(width=w, height=h).set_fill("#9A7550", 1).set_stroke("#5C4128", 3).move_to(p)
    planks = VGroup(*[Line(p + np.array([-w / 2, -h / 2 + h * k / 3, 0]), p + np.array([w / 2, -h / 2 + h * k / 3, 0]))
                      .set_stroke("#5C4128", 2.2) for k in (1, 2)])
    edge = VGroup(Rectangle(width=0.14 * s, height=h).set_fill("#7A5A3A", 1).set_stroke(width=0).move_to(p + np.array([-w / 2 + 0.07 * s, 0, 0])),
                  Rectangle(width=0.14 * s, height=h).set_fill("#7A5A3A", 1).set_stroke(width=0).move_to(p + np.array([w / 2 - 0.07 * s, 0, 0])))
    nails = VGroup(*[Dot(p + np.array([sx * (w / 2 - 0.07 * s), sy * (h / 2 - 0.1 * s), 0]), radius=0.035 * s, color="#2B1D10")
                     for sx in (-1, 1) for sy in (-1, 1)])
    g = VGroup(body, planks, edge, nails)
    if label:
        t = Text(label, font=FONT, weight=BOLD, font_size=fs(0.044) * s, color=C_WHITE)
        bg = RoundedRectangle(corner_radius=0.06 * s, width=t.width + 0.24 * s, height=t.height + 0.14 * s)\
            .set_fill("#2B1D10", 0.85).set_stroke(width=0).move_to(p)
        t.move_to(p)
        g.add(bg, t)
    return g


HOT = sorted({(37 * i + 11) % 500 for i in range(20)})
# ---------------- 場景基底 ----------------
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
            self.clock = self.f / fps
            self.wait((target - self.f) / fps)
            self.f = target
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


# ================= Main：共用前段 =================
class Main(ShortScene):
    SEG = "main"

    def construct(self):
        A, E = self.A, self.E
        bot = -2.2

        # ---------- 拍 1（k1）：同一個任務，要讀的量差約 19 倍（第一幀就有內容；數字先是 ?） ----------
        hdr = lab(btxt("AI 找 bug，要讀多少？", 0.072, C_WHITE, {"bug": C_RED}), "hdr").move_to([CX, HDR_Y, 0])
        ctop = hdr.get_bottom()[1] - GAP - 0.05
        c1 = card(3.55, ctop, label="hook_card")
        t1 = put_tl(B("同一個任務，總共要讀的量", 0.046, C_WHITE), c1)
        ys = [t1.get_bottom()[1] - 0.62, t1.get_bottom()[1] - 1.62]
        l_a, l_b = T("整份倒進來", 0.042, C_RED), T("只帶需要的", 0.042, C_GREEN)
        l_a.move_to([IL + l_a.width / 2, ys[0], 0])
        l_b.move_to([IL + l_b.width / 2, ys[1], 0])
        q_a, q_b = B("?", 0.062, C_RED), B("?", 0.062, C_GREEN)
        q_a.move_to([IR - q_a.width / 2, ys[0], 0])
        q_b.move_to([IR - q_b.width / 2, ys[1], 0])
        bx0 = IL + 2.15
        bw = IR - 0.65 - bx0
        bg_a, fg_a = bar_pair(c1, ys[0], 1.0, C_RED, bw, bx0)
        bg_b, fg_b = bar_pair(c1, ys[1], 48600 / 945000, C_GREEN, bw, bx0)
        c1.add(t1, l_a, l_b, q_a, q_b, bg_a, bg_b)
        st1 = stamp("約 19 倍", C_AMBER, 0.08, angle=-6)
        st1[0].set_fill(DARK_BG, 0.9)
        st1.move_to([CX, c1.card_box.get_bottom()[1] - GAP - 0.25 - st1.height / 2, 0])
        st1.label = "stamp19"
        self.add(hdr, c1)
        self.at(A("k1", 0.12))            # 先等到再掛上長條（ux 第 2 輪：第一幀紅條是滿的、再縮回去重長）
        c1.add(fg_a)
        self.at(A("k1", 0.12), GrowFromEdge(fg_a, LEFT), run_time=0.55, sfx="slide", gain=0.35)
        self.at(A("k1", 0.34))
        c1.add(fg_b)
        self.at(A("k1", 0.34), GrowFromEdge(fg_b, LEFT), run_time=0.35, sfx="tick", gain=0.35)
        self.at(A("k1", 0.66), GrowFromCenter(st1), run_time=0.32, sfx="thud", gain=0.55)
        self.at(A("k1", 0.9), st1.animate(rate_func=there_and_back).scale(1.07), run_time=0.4)
        self.clear(E("k1", -0.08), [hdr, c1, st1])

        # ---------- 拍 2（k2–k3）：模型沒有記憶，每一輪都重讀；同一塊每輪都再付一次 ----------
        h2 = lab(btxt("每一輪，都重讀一遍", 0.07, C_AMBER), "h2").move_to([CX, HDR_Y, 0])
        c2 = card(ctop - bot, ctop, label="reread_card")
        t2 = put_tl(B("每一輪整包重讀的 context", 0.044, C_WHITE), c2)
        lg = VGroup(VGroup(RoundedRectangle(corner_radius=0.05, width=0.36, height=0.3).set_fill("#64748B", 0.85).set_stroke(width=0),
                           T("之前的對話", 0.040, C_SUB)).arrange(RIGHT, buff=0.14),
                    VGroup(RoundedRectangle(corner_radius=0.05, width=0.36, height=0.3).set_fill(C_RED, 0.85).set_stroke(width=0),
                           T("塞進來的資料", 0.040, C_RED)).arrange(RIGHT, buff=0.14)).arrange(RIGHT, buff=0.5)
        lg.move_to([IL + lg.width / 2, t2.get_bottom()[1] - 0.22 - lg.height / 2, 0])
        lg.label = "legend"
        c2.add(t2, lg)
        rows, reds, coins = [], [], []
        bw2, bg2 = 0.56, 0.1
        for i in range(4):
            y = lg.get_bottom()[1] - 0.7 - i * 1.1
            lb = T(f"第 {i + 1} 輪", 0.040, C_SUB)
            lb.move_to([IL + lb.width / 2, y, 0])
            blks = VGroup()
            for j in range(2 + i):
                colr = C_RED if j == 1 else "#64748B"
                blks.add(RoundedRectangle(corner_radius=0.07, width=bw2, height=0.5).set_fill(colr, 0.85).set_stroke(width=0)
                         .move_to([IL + 1.55 + bw2 / 2 + j * (bw2 + bg2), y, 0]))
            row = VGroup(lb, blks)
            rows.append(row)
            reds.append(blks[1])
            cn = pill("＄", C_AMBER, 0.046)
            cn.move_to([IR - cn.width / 2, y, 0])
            coins.append(cn)
        pay = pill("同一塊，每輪都再付一次", C_RED, 0.042)
        pay.move_to([CX, c2.card_box.get_bottom()[1] + PADY + pay.height / 2 + 0.05, 0])
        self.at(A("k2", 0.0, 0.02), FadeIn(h2), FadeIn(c2), run_time=0.35, sfx="pop", gain=0.35)
        for r in rows:              # 4 列骨架先暗著，講到才點亮（ux 第 1 輪：前 2 秒下半整片空白）
            r.set_opacity(0.15)
            c2.add(r)
        for i, r in enumerate(rows):
            self.at(A("k2", 0.3 + 0.16 * i), r[0].animate.set_opacity(1), *[b.animate.set_fill(opacity=0.85) for b in r[1]],
                    run_time=0.3, sfx="tick", gain=0.3)
        self.at(A("k3", 0.0, 0.03), *[r.animate.set_stroke(C_WHITE, 3) for r in reds], run_time=0.35, sfx="buzz", gain=0.3)
        for i, cn in enumerate(coins):
            c2.add(cn)
            self.at(A("k3", 0.45 + 0.09 * i), FadeIn(cn, scale=0.7), run_time=0.22, sfx="click", gain=0.35)
        c2.add(pay)
        self.at(A("k3", 0.86), FadeIn(pay, scale=0.9), run_time=0.3, sfx="thud", gain=0.4)
        self.clear(E("k3", -0.08), [h2, c2])

        # ---------- 拍 3（k4、k6）：500 筆全倒進來 → 每一輪扛著大木箱 ----------
        h3 = lab(btxt("整份倒進來", 0.07, C_RED), "h3").move_to([CX, HDR_Y, 0])
        c3 = card(3.85, ctop, stroke=C_RED, fill=C_RED_BG, fill_op=0.85, label="issues_card")
        t3 = put_tl(B("500 張問題單", 0.044, C_WHITE), c3)
        p3 = put_tr(pill("20 張含 bug", C_AMBER, 0.040), c3)
        gy = (t3.get_bottom()[1] - 0.25 + c3.card_box.get_bottom()[1] + PADY) / 2
        grid = cell_grid([0, 0, 0])
        grid.move_to([IL + grid.width / 2, gy, 0])
        c3.add(t3, p3, grid)
        hot = [grid[i] for i in HOT]
        box_x = (grid.get_right()[0] + 0.45 + IR) / 2
        crt = wood_crate([box_x, gy + 0.25, 0], 1.25, "500 張")
        crt_l = T("整包丟回來", 0.042, C_RED).move_to([box_x, crt.get_bottom()[1] - 0.32, 0])
        self.at(A("k4", 0.0, 0.02), FadeIn(h3), FadeIn(c3), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k4", 0.05), *[h.animate.set_fill(C_AMBER, 1) for h in hot], run_time=0.35, sfx="tick", gain=0.35)
        c3.add(crt, crt_l)
        self.at(A("k4", 0.6), grid.animate.set_opacity(0.35), FadeIn(crt, scale=0.6), FadeIn(crt_l), run_time=0.5, sfx="thud", gain=0.5)
        self.at(A("k4", 0.86), crt.animate(rate_func=there_and_back).scale(1.08), run_time=0.4)

        c4 = card(2.7, c3.card_box.get_bottom()[1] - GAP - 0.05, label="lane_card")
        t4 = put_tl(B("之後每一輪", 0.044, C_WHITE), c4)
        p4 = put_tr(pill("每一輪都扛著", C_RED, 0.040), c4)
        ly = c4.card_box.get_bottom()[1] + PADY + 0.62
        xs = np.linspace(IL + 0.5, IR - 0.5, 9)
        track = Line([xs[0], ly, 0], [xs[-1], ly, 0]).set_stroke(C_DIM, 3)
        dots = VGroup(*[Dot([x, ly, 0], radius=0.09, color=C_DIM) for x in xs])
        nums = VGroup(*[T(str(i + 1), 0.038, C_SUB).move_to([x, ly - 0.36, 0]) for i, x in enumerate(xs)])
        mini = wood_crate([xs[0], ly + 0.55, 0], 0.5)
        c4.add(t4, p4, track, dots, nums)
        self.at(A("k6", 0.0, 0.02), FadeIn(c4), run_time=0.3, sfx="pop", gain=0.35)
        c4.add(mini)
        self.at(A("k6", 0.14), FadeIn(mini, shift=DOWN * 0.15), dots[0].animate.set_color(C_RED), run_time=0.2)
        t = A("k6", 0.14) + 0.24
        for i in range(1, 9):     # 木箱落在哪一格，就點亮哪一格
            self.at(t, mini.animate(path_arc=-0.6).move_to([xs[i], ly + 0.55, 0]), dots[i].animate.set_color(C_RED),
                    run_time=0.22, sfx="tick" if i % 2 else None, gain=0.25)
            t += 0.24
        self.clear(E("k6", -0.08), [h3, c3, c4])

        # ---------- 拍 4（k7）：寫段小程式，在外面篩完，只帶回 20 行標題 ----------
        h4 = lab(btxt("換個做法", 0.07, C_GREEN), "h4").move_to([CX, HDR_Y, 0])
        c5 = card(ctop - bot, ctop, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.88, stroke_w=3.0, label="filter_card")
        t5 = put_tl(B(">_ 寫段小程式", 0.044, C_GREEN), c5)
        p5 = put_tr(pill("在外面篩完", C_GREEN, 0.040, C_WHITE, 0.28), c5)
        tb, td, tcode = term_box(IR - IL, 1.55, ["$ list_issues --open \\", "  | grep -i bug"],
                                 [CX, t5.get_bottom()[1] - 0.4 - 0.78, 0])
        fy = tb.get_bottom()[1] - 0.5 - 1.15
        sg = cell_grid([0, 0, 0], cell=0.062, gap=0.02)
        sg.move_to([IL + sg.width / 2, fy, 0])
        s_hot = [sg[i] for i in HOT]
        s_cold = [b for i, b in enumerate(sg) if i not in set(HOT)]
        sg_l = T("500 張", 0.040, C_SUB).next_to(sg, DOWN, buff=0.2)
        gate = RoundedRectangle(corner_radius=0.12, width=0.5, height=1.75).set_fill(C_GREEN, 0.25).set_stroke(C_GREEN, 3)\
            .move_to([sg.get_right()[0] + 0.45 + 0.25, fy, 0])
        gate_l = T("篩選", 0.040, C_GREEN).next_to(gate, DOWN, buff=0.2)
        cx0 = gate.get_right()[0] + 0.45
        cbx = RoundedRectangle(corner_radius=0.14, width=IR - cx0, height=2.15).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2.2)
        cbx.move_to([(cx0 + IR) / 2, fy - 0.1, 0])
        cbx_l = B("context", 0.042, C_SUB).move_to(cbx.get_top() + DOWN * 0.36)
        env = envelope([cbx.get_x(), cbx.get_y() - 0.05, 0], 1.25)
        env_l = T("20 行標題", 0.040, C_GREEN).move_to([cbx.get_x(), cbx.get_bottom()[1] + 0.36, 0])
        c5.add(t5, p5, tb, td, sg, sg_l, gate, gate_l, cbx, cbx_l)
        self.at(A("k7", 0.0, 0.02), FadeIn(h4), FadeIn(c5), run_time=0.35, sfx="pop", gain=0.35)
        c5.add(tcode[0])
        self.at(A("k7", 0.2), AddTextLetterByLetter(tcode[0]), run_time=0.45, sfx="tick", gain=0.3)
        c5.add(tcode[1])
        self.at(A("k7", 0.34), AddTextLetterByLetter(tcode[1]), run_time=0.35, sfx="tick", gain=0.3)
        out_l = T("擋在外面", 0.040, C_RED).move_to(sg_l)
        self.at(A("k7", 0.4), *[b.animate.set_fill(C_AMBER, 1) for b in s_hot], run_time=0.25, sfx="tick", gain=0.3)
        fly = VGroup(*[b.copy() for b in s_hot])      # ux 第 1 輪：20 格真的穿過篩選閘、變成 context 裡的信封
        fly.pass_ok = True
        fly.set_z_index(5)
        c5.add(fly)
        self.at(A("k7", 0.5), fly.animate.arrange_in_grid(5, 4, buff=0.03).scale_to_fit_width(0.34).move_to(gate), *[b.animate.set_fill("#334155", 0.6) for b in s_hot],
                *[b.animate.set_fill(C_RED, 0.2) for b in s_cold], Transform(sg_l, out_l), run_time=0.45, sfx="slide", gain=0.35)
        c5.add(env, env_l)
        self.at(A("k7", 0.66), fly.animate.scale(0.4).move_to(env).set_opacity(0), FadeIn(env, scale=0.6), FadeIn(env_l),
                gate.animate.set_fill(C_GREEN, 0.55), run_time=0.4, sfx="pop", gain=0.45)
        c5.remove(fly)
        self.remove(fly)
        self.at(A("k7", 0.9), cbx.animate.set_stroke(C_GREEN, 4), run_time=0.3)
        self.clear(E("k7", -0.08), [h4, c5])

        # ---------- 拍 5（k8–k9）：粗估 9 輪：945,000 vs 48,600，約 19 倍 ----------
        c6 = card(3.62, 5.85, label="result_card")
        t6 = put_tl(B("9 輪合計要讀的 token", 0.048, C_WHITE), c6)
        p6 = put_tr(pill("我們粗估", C_AMBER, 0.040), c6, dy=0.03)
        r1 = t6.get_bottom()[1] - 0.72
        b1 = r1 - 0.52
        r2 = b1 - 0.68
        b2 = r2 - 0.52
        la, lbb = T("整份倒進來", 0.044, C_RED), T("只帶標題", 0.044, C_GREEN)
        la.move_to([IL + la.width / 2, r1, 0])
        lbb.move_to([IL + lbb.width / 2, r2, 0])
        bga, fga = bar_pair(c6, b1, 1.0, C_RED)
        bgb, fgb = bar_pair(c6, b2, 48600 / 945000, C_GREEN)
        va, vb = ValueTracker(0), ValueTracker(0)

        def counter(vt, y, col):
            m = B("?", 0.058, col)
            m.move_to([IR - m.width / 2, y, 0])

            def upd(mm):
                mm.become(B(f"{int(round(vt.get_value())):,}", 0.058, col))
                mm.move_to([IR - mm.width / 2, y, 0])
            return m, upd
        na, ua = counter(va, r1, C_RED)
        nb, ub = counter(vb, r2, C_GREEN)
        c6.add(t6, p6, la, lbb, bga, bgb, na, nb)
        st2 = stamp("約 19 倍", C_AMBER, 0.08, angle=-6)
        st2[0].set_fill(DARK_BG, 0.9)
        st2.move_to([CX, c6.card_box.get_bottom()[1] - GAP - 0.2 - st2.height / 2, 0])
        st2.label = "stamp19b"
        c7 = card(1.95, st2.get_bottom()[1] - GAP - 0.2, stroke=CARD_STROKE, fill=CARD_BG2, label="assume_card")
        lines = VGroup(T("粗估・代入公式計算", 0.044, C_AMBER),
                       T("每張約 200 token、標題約 20", 0.044, C_WHITE),
                       T("有快取會便宜些，token 數不變", 0.042, C_SUB)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        if lines.width > IR - IL:
            lines.scale_to_fit_width(IR - IL)
        if lines.height > 1.95 - 2 * PADY - 0.04:
            lines.scale_to_fit_height(1.95 - 2 * PADY - 0.04)
        lines.move_to([IL + lines.width / 2, c7.card_box.get_y(), 0])
        c7.add(lines)
        self.at(A("k8", 0.0, 0.02), FadeIn(c6), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k8", 0.12), FadeIn(c7, shift=UP * 0.1), run_time=0.3)
        self.at(A("k8", 0.5))
        c6.add(fga)
        na.add_updater(ua)
        self.at(A("k8", 0.5), GrowFromEdge(fga, LEFT), va.animate.set_value(945000), run_time=1.1,
                rate_func=rate_functions.ease_out_cubic, sfx="slide", gain=0.4)
        na.clear_updaters()
        self.at(A("k9", 0.02))
        c6.add(fgb)
        nb.add_updater(ub)
        self.at(A("k9", 0.02), GrowFromEdge(fgb, LEFT), vb.animate.set_value(48600), run_time=0.55,
                rate_func=rate_functions.ease_out_cubic, sfx="ding", gain=0.45)
        nb.clear_updaters()
        self.at(A("k9", 0.62), GrowFromCenter(st2), run_time=0.32, sfx="thud", gain=0.55)
        self.at(A("k9", 0.88), st2.animate(rate_func=there_and_back).scale(1.07), run_time=0.4)
        self.clear(E("k9", -0.08), [c6, st2, c7])

        # ---------- 拍 6（k10）：不是全部都搬出去 → 長片縮圖（＝片尾起始畫面） ----------
        h6 = lab(btxt("也不是全部都搬出去", 0.066, C_AMBER), "h6").move_to([CX, HDR_Y, 0])
        ca = card(2.2, ctop, stroke=C_GREEN, label="keep_card")
        ta = put_tl(B("小的、要對照原文的", 0.046, C_WHITE), ca)
        pa = pill("→ 留在 context", C_GREEN, 0.042, C_WHITE, 0.28)
        pa.move_to([IR - pa.width / 2, ca.card_box.get_bottom()[1] + PADY + pa.height / 2 + 0.02, 0])
        ca.add(ta, pa)
        cb = card(2.2, ca.card_box.get_bottom()[1] - GAP - 0.05, stroke=C_RED, label="move_card")
        tb_ = put_tl(B("又大、只用一小部分的", 0.046, C_WHITE), cb)
        pb = pill("→ 別整份搬進來", C_RED, 0.042)
        pb.move_to([IR - pb.width / 2, cb.card_box.get_bottom()[1] + PADY + pb.height / 2 + 0.02, 0])
        cb.add(tb_, pb)
        self.at(A("k10", 0.0, 0.02), FadeIn(h6), FadeIn(ca), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k10", 0.16), FadeIn(cb), run_time=0.3, sfx="tick", gain=0.3)
        es = end_state()     # ux 第 2 輪：不留空舞臺——標題直接變過去，兩卡淡出的同時縮圖接上
        self.at(A("k10", 0.40), FadeOut(ca), FadeOut(cb), ReplacementTransform(h6, es["hdr"]), run_time=0.3,
                sfx="swoosh", gain=0.3)
        self.at(A("k10", 0.47), FadeIn(es["thumb"]), run_time=0.35, sfx="slide", gain=0.4)
        self.at(A("k10", 0.56), LaggedStart(*[FadeIn(c) for c in es["chips"]], lag_ratio=0.3), run_time=0.75,
                sfx="tick", gain=0.35)
        self.at(A("k10", 0.84), Write(es["ttl"]), run_time=0.4, sfx="ding", gain=0.45)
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
    FADE_TTL = True          # 社群版連「完整動畫・13 分 55 秒」一起讓位給搜尋列

    def construct(self):
        A = self.A
        es = self.base()
        top = es["chips"].get_bottom()[1] - GAP - 0.02
        bar = RoundedRectangle(corner_radius=0.45, width=CW - 0.2, height=0.92).set_fill("#F8FAFC", 1).set_stroke(C_AMBER, 3)\
            .move_to([CX, top - 0.46, 0])
        mag = VGroup(Circle(radius=0.17).set_stroke("#0F172A", 5), Line(ORIGIN, np.array([0.16, -0.16, 0])).set_stroke("#0F172A", 6)
                     .shift(np.array([0.17, -0.17, 0]))).scale(0.8)
        mag.move_to([bar.get_left()[0] + PADX + 0.12 + mag.width / 2, bar.get_y(), 0])
        yt = Text("YouTube", font=FONT, weight=BOLD, font_size=fs(0.036), color="#64748B").next_to(mag, RIGHT, buff=0.22)
        q = Text("DataSci Ocean", font=FONT, weight=BOLD, font_size=fs(0.05), color="#0F172A").next_to(mag, RIGHT, buff=0.3)
        sbar = Group(bar, mag)     # ux 第 2 輪：右側小 logo 手機上看不清，拿掉
        sbar.card_box = bar
        sbar.label = "searchbar"
        com = lab(pill("完整動畫連結 → 留言區", C_AMBER, 0.044, C_AMBER, 0.22), "comment")
        com.move_to([CX, bar.get_bottom()[1] - GAP - 0.02 - com.height / 2, 0])
        self.at(A("os", 0.0, 0.17), FadeIn(sbar), run_time=0.3, sfx="pop", gain=0.45)
        sbar.add(q)
        self.at(A("os", 0.2), AddTextLetterByLetter(q), run_time=0.7, sfx="tick", gain=0.35)
        self.at(A("os", 0.62), FadeIn(com), Indicate(es["play"], scale_factor=1.0, color=C_AMBER), run_time=0.4, sfx="ding", gain=0.5)
        self.at(A("os", 0.9), Indicate(com, scale_factor=1.0, color=C_WHITE), run_time=0.45)
        self.finish()
