"""v009 衍生 Short（沿用 v006 v2／v008 產線）（9:16，1080×1920）：Dark Terminal Editorial × Bento，複用 ../world.py 元件庫。

三個場景類別：Main（共用前段 k1–k10）＋ OutroYT（左下角相關影片）＋ OutroSocial（YouTube 搜尋＋留言區）。

v2 版面紀律（使用者回饋：播放中有元素重疊破版）：
- 每拍最多 2 張主卡片；卡片＝card()：底框＋所有內容包成同一個頂層 VGroup，不用 overlap_ok。
- 卡片內距左右 ≥ 0.30、上下 ≥ 0.25；獨立元件之間 ≥ 0.35；換場先 FadeOut 清場，再進下一拍。
- 自動檢查每 7 格（0.23 秒，含轉場中）：① 安全區 ② 任兩個可見頂層物件 bbox 重疊 ③ 間距 < 0.33 ④ 卡片內距。
  結果寫 out/<id>/short/layout-<場景>.txt，必須零違規。
渲染：uv run python videos/v009-coding-agents-spend-your-money/short/build.py render -q h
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



# ---------------- v009 Short 專屬設定 ----------------
THUMB = SDIR.parent / "thumbs" / "A.png"       # 長片縮圖 A：「便宜的 / 最貴」收據，和這支 Short 的爆點同一件事
HL = {  # 字幕上色
    "cache read": C_CACHE, "回顧": C_CACHE, "15 萬": C_CACHE, "154 個": C_CACHE, "整包再讀一遍": C_CACHE, "重複": C_CACHE,
    "output": C_OUT, "80 倍": C_OUT, "80 元": C_OUT, "4 萬": C_OUT, "程式碼": C_OUT,
    "最大的一塊": C_AMBER, "30 倍": C_AMBER, "只增不減": C_AMBER, "左下角": C_AMBER, "留言區": C_AMBER, "DataSci Ocean": C_AMBER,
    "成功率也沒比較高": C_RED,
}


def long_len():
    """長片片長（timeline.json），用在「▶ 完整動畫・N 分 M 秒」。"""
    d = json.loads((SDIR.parent / "timeline.json").read_text())["duration"]
    m, s = divmod(int(round(d)), 60)
    return f"{m} 分 {s} 秒"


def end_state():
    """Main 最後一格＝兩個片尾的第一格：長片縮圖＋三個問題膠囊＋片長。"""
    hdr = btxt("錢燒在哪？又該怎麼管？", 0.064, C_WHITE, {"怎麼管？": C_AMBER}, max_w=CW)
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
    chips = VGroup(pill("① 重讀為什麼會滾雪球？", C_CACHE, 0.044, C_WHITE), pill("② 燒很多，是努力還是鬼打牆？", C_LOOP, 0.044, C_WHITE),
                   pill("③ 為什麼沒辦法先報價？", C_EST, 0.044, C_WHITE)).arrange(DOWN, buff=0.37, aligned_edge=LEFT)
    if chips.width > CW - 0.2:
        chips.scale_to_fit_width(CW - 0.2)
    chips.move_to([CX, frame.get_bottom()[1] - GAP - 0.02 - chips.height / 2, 0])
    chips.label = "end_chips"
    ttl = btxt(f"▶ 完整動畫・{long_len()}", 0.052, C_AMBER, max_w=CW)
    ttl.move_to([CX, chips.get_bottom()[1] - GAP - 0.05 - ttl.height / 2, 0])
    ttl.label = "end_ttl"
    return dict(hdr=hdr, thumb=thumb, play=frame, ttl=ttl, chips=chips)


def sticker(bar_bg, i):
    st = RoundedRectangle(corner_radius=0.06, width=bar_bg.width - 0.12, height=0.4).set_fill(C_AMBER, 0.97)\
        .set_stroke(width=0).move_to(bar_bg).rotate((3 if i % 2 else -3) * DEGREES)
    g = VGroup(st, B("?", 0.042, INK).move_to(st))
    g.pass_ok = True        # 貼紙刻意蓋在長條上
    return g


def tiles(n, cols, cell, gap, col, origin):
    g = VGroup()
    for k in range(n):
        r, c = divmod(k, cols)
        g.add(Square(side_length=cell).set_fill(col, 0.9).set_stroke(width=0)
              .move_to(np.array(origin) + np.array([cell / 2 + c * (cell + gap), -cell / 2 - r * (cell + gap), 0])))
    return g


# ================= Main：共用前段 =================
class Main(ShortScene):
    SEG = "main"

    def construct(self):
        A, E = self.A, self.E
        bot = -2.2

        # ---------- 拍 1（k1–k2）：帳單四行，最大一塊是誰？ ----------
        hdr = lab(btxt("修一個 bug 的帳單", 0.072, C_WHITE, {"bug": C_RED}), "hdr").move_to([CX, HDR_Y, 0])
        ctop = hdr.get_bottom()[1] - GAP - 0.05
        c1 = card(6.55, ctop, label="bill_card")
        t1 = put_tl(B("TOKEN 費用，分四行", 0.05, C_WHITE), c1)
        names = [("output・寫的 code", C_OUT, ROW_RATIO["output"]), ("沒快取的 input", C_SUB, ROW_RATIO["沒快取的 input"]),
                 ("cache creation", C_SUB, ROW_RATIO["cache creation"]), ("cache read", C_CACHE, ROW_RATIO["cache read"])]
        bx0 = IL + 3.5
        bw = IR - 0.12 - bx0
        rows, fgs, sts = [], [], []
        for i, (nm, col, ratio) in enumerate(names):
            y = t1.get_bottom()[1] - 0.8 - i * 1.1
            lb = T(nm, 0.048, col if i in (0, 3) else C_SUB)
            if lb.width > bx0 - IL - 0.3:
                lb.scale_to_fit_width(bx0 - IL - 0.3)
            lb.move_to([IL + lb.width / 2, y, 0])
            bg, fg = bar_pair(c1, y, ratio, col, bw, bx0)
            st = sticker(bg, i)
            rows.append(VGroup(lb, bg))
            fgs.append(fg)
            sts.append(st)
        c1.add(t1, *rows, *sts)
        price = lab(pill("單價 ×80", C_OUT, 0.040, C_WHITE, fill_op=0.95), "price")
        price[0].set_fill(DARK_BG, 0.95)
        price.move_to([IR - 0.1 - price.width / 2, rows[0][1].get_y(), 0]).set_z_index(3)
        price.pass_ok = True      # 刻意蓋在 output 長條右端，說明的就是這一行
        ofrm = SurroundingRectangle(rows[0][1], color=C_OUT, buff=0.09, corner_radius=0.1, stroke_width=4)
        ofrm.pass_ok = True
        big = stamp("最大塊", C_AMBER, 0.05, angle=-6)
        big[0].set_fill(DARK_BG, 0.95)
        big.move_to([IR - 0.1 - big.width / 2, rows[3][1].get_bottom()[1] - 0.28 - big.height / 2, 0])
        big.label = "stamp_big"   # 緊貼在 cache read 長條正下方
        self.add(hdr, c1)
        c1.add(ofrm)
        self.at(A("k1", 0.0, 0.15), Create(ofrm), rows[1].animate.set_opacity(0.4), rows[2].animate.set_opacity(0.4),
                sts[1].animate.set_opacity(0.4), sts[2].animate.set_opacity(0.4), run_time=0.5)
        self.at(A("k1", 0.42), *[s.animate(rate_func=there_and_back).shift(UP * 0.08) for s in (sts[0], sts[3])], run_time=0.4, sfx="tick", gain=0.3)
        self.at(A("k1", 0.78), rows[0][0].animate(rate_func=there_and_back).shift(RIGHT * 0.12),
                sts[0].animate(rate_func=there_and_back).rotate(8 * DEGREES), run_time=0.45)
        c1.add(price)
        self.at(A("k2", 0.12), sts[0].animate.set_opacity(0), FadeIn(price, scale=1.2), run_time=0.35, sfx="pop", gain=0.4)
        c1.remove(sts[0])
        self.at(A("k2", 0.22), price.animate(rate_func=there_and_back).scale(1.12), run_time=0.4)
        self.at(A("k2", 0.52), *[s.animate.shift(UP * 0.12).set_opacity(0) for s in sts[1:]], ofrm.animate.set_stroke(opacity=0),
                rows[1].animate.set_opacity(1), rows[2].animate.set_opacity(1), run_time=0.3, sfx="swoosh", gain=0.35)
        for s_ in sts[1:]:
            c1.remove(s_)
        c1.remove(ofrm)
        c1.add(*fgs)
        self.at(A("k2", 0.58), *[GrowFromEdge(f, LEFT) for f in fgs], run_time=0.6, sfx="slide", gain=0.4)
        frm = SurroundingRectangle(rows[3][1], color=C_AMBER, buff=0.09, corner_radius=0.1, stroke_width=4)
        frm.pass_ok = True
        c1.add(frm)
        self.at(A("k2", 0.8), Create(frm), run_time=0.3, sfx="thud", gain=0.55)
        c1.add(big)
        self.at(A("k2", 0.88), GrowFromCenter(big), run_time=0.3)
        self.clear(E("k2", 0.1), [hdr, c1])

        # ---------- 拍 2（k4）：每一輪，都把之前的對話整包再讀一遍 ----------
        h2 = lab(btxt("每一輪，都整包重讀", 0.07, C_CACHE), "h2").move_to([CX, HDR_Y, 0])
        c2 = card(ctop - bot, ctop, label="reread_card")
        t2 = put_tl(B("每一輪送進模型的內容", 0.044, C_WHITE), c2)
        lg = VGroup(VGroup(RoundedRectangle(corner_radius=0.05, width=0.36, height=0.3).set_fill(C_CACHE, 0.85).set_stroke(width=0),
                           T("之前的對話（重讀）", 0.040, C_CACHE)).arrange(RIGHT, buff=0.14),
                    VGroup(RoundedRectangle(corner_radius=0.05, width=0.18, height=0.3).set_fill(C_OUT, 0.95).set_stroke(width=0),
                           T("新寫的", 0.040, C_OUT)).arrange(RIGHT, buff=0.14)).arrange(RIGHT, buff=0.5)
        lg.move_to([IL + lg.width / 2, t2.get_bottom()[1] - 0.22 - lg.height / 2, 0])
        lg.label = "legend"
        c2.add(t2, lg)
        rws, scans = [], []
        bw2, gp2 = 0.5, 0.08
        for i in range(4):
            y = lg.get_bottom()[1] - 0.75 - i * 1.08
            lb = T(f"第 {i + 1} 輪", 0.040, C_SUB)
            lb.move_to([IL + lb.width / 2, y, 0])
            blks = VGroup()
            x = IL + 1.45
            for j in range(2 + i):
                blks.add(RoundedRectangle(corner_radius=0.07, width=bw2, height=0.56).set_fill(C_CACHE, 0.8).set_stroke(width=0)
                         .move_to([x + bw2 / 2, y, 0]))
                x += bw2 + gp2
            new = RoundedRectangle(corner_radius=0.05, width=0.2, height=0.56).set_fill(C_OUT, 0.95).set_stroke(width=0)\
                .move_to([x + 0.1, y, 0])
            row = VGroup(lb, blks, new)
            rws.append(row)
            scans.append(Line([IL + 1.45, y - 0.32, 0], [x - gp2, y - 0.32, 0]).set_stroke(C_WHITE, 4))
        grow = pill("回合越多，要重讀的越長", C_CACHE, 0.042, C_WHITE)
        grow.move_to([CX, rws[3].get_bottom()[1] - 0.6 - grow.height / 2, 0])
        self.at(A("k4", 0.0, 0.02), FadeIn(h2), FadeIn(c2), run_time=0.35, sfx="pop", gain=0.35)
        for r in rws:
            r.set_opacity(0.15)
            c2.add(r)
        for i, r in enumerate(rws):
            self.at(A("k4", 0.12 + 0.17 * i), r.animate.set_opacity(1), run_time=0.28, sfx="tick", gain=0.3)
            sc_ = scans[i].copy()
            sc_.nocheck = True
            self.at(A("k4", 0.12 + 0.17 * i, 0.3), ShowPassingFlash(sc_, time_width=0.5), run_time=0.45)
        c2.add(grow)
        self.at(A("k4", 0.86), FadeIn(grow, scale=0.9), run_time=0.3, sfx="thud", gain=0.4)
        self.clear(E("k4", 0.05), [h2, c2])

        # ---------- 拍 3（k5–k7）：舉例：回顧 1 元 vs 寫 80 元 → 15 萬 vs 4 萬 ----------
        h3 = lab(btxt("舉個例子", 0.07, C_WHITE), "h3").move_to([CX, HDR_Y, 0])
        c3 = card(2.75, ctop, label="price_card")
        t3 = put_tl(B("假設的價目表", 0.044, C_SUB), c3)
        p_a = VGroup(pill("回顧 1 字 = 1 元", C_CACHE, 0.044, C_WHITE), T("＝ cache read", 0.040, C_CACHE)).arrange(RIGHT, buff=0.25)
        p_b = pill("寫 1 字 = 80 元", C_OUT, 0.044, C_WHITE)
        py = t3.get_bottom()[1] - 0.25 - p_a.height / 2
        p_a.move_to([IL + p_a.width / 2, py, 0])
        p_b.move_to([IL + p_b.width / 2, py - p_a.height - 0.3, 0])
        c3.add(t3)
        c4 = card(3.85, c3.card_box.get_bottom()[1] - GAP - 0.05, label="bill2_card")
        t4 = put_tl(B("修完這個 bug 的帳", 0.044, C_WHITE), c4)
        r1y = t4.get_bottom()[1] - 0.5
        r2y = r1y - 1.55
        la = T("回顧 15 萬字", 0.042, C_CACHE).move_to([IL, r1y, 0], aligned_edge=LEFT)
        lb_ = T("寫 500 字", 0.042, C_OUT).move_to([IL, r2y, 0], aligned_edge=LEFT)
        bgA, fgA = bar_pair(c4, r1y - 0.62, 1.0, C_CACHE)
        bgB, fgB = bar_pair(c4, r2y - 0.62, 40000 / 150000, C_OUT)
        va, vb = ValueTracker(0), ValueTracker(0)

        def counter(vt, y, col):
            m = B("0 元", 0.054, col)
            m.move_to([IR - m.width / 2, y, 0])

            def upd(mm):
                v = vt.get_value()
                mm.become(B(f"{v / 10000:.0f} 萬元" if v >= 10000 else f"{int(v):,} 元", 0.054, col))
                mm.move_to([IR - mm.width / 2, y, 0])
            return m, upd
        na, ua = counter(va, r1y, C_CACHE)
        nb, ub = counter(vb, r2y, C_OUT)
        c4.add(t4, la, lb_, bgA, bgB, na, nb)
        st3 = stamp("重複太多次", C_AMBER, 0.052, angle=-4)
        st3[0].set_fill(DARK_BG, 0.9)
        st3.move_to([CX + 0.12, r1y - 0.62 - 0.55, 0]).set_z_index(3)
        st3.label = "stamp_rep"
        st3.pass_ok = True        # 刻意斜蓋在「回顧 15 萬字」長條下緣
        c4.set_opacity(0.22)          # 骨架先暗著，講到這一輪的帳才點亮
        self.at(A("k5", 0.0, 0.02), FadeIn(h3), FadeIn(c3), FadeIn(c4), run_time=0.35, sfx="pop", gain=0.35)
        c3.add(p_a)
        self.at(A("k5", 0.2), FadeIn(p_a, shift=UP * 0.12), run_time=0.3, sfx="tick", gain=0.3)
        c3.add(p_b)
        self.at(A("k5", 0.56), FadeIn(p_b, shift=UP * 0.12), run_time=0.3, sfx="tick", gain=0.3)
        self.at(A("k6", 0.0, 0.02), c4.animate.set_opacity(1), run_time=0.3)
        self.at(A("k6", 0.08))
        c4.add(fgA)
        na.add_updater(ua)
        self.at(A("k6", 0.08), GrowFromEdge(fgA, LEFT), va.animate.set_value(150000), run_time=1.3,
                rate_func=rate_functions.ease_out_cubic, sfx="slide", gain=0.4)
        na.clear_updaters()
        self.at(A("k6", 0.58))
        c4.add(fgB)
        nb.add_updater(ub)
        self.at(A("k6", 0.58), GrowFromEdge(fgB, LEFT), vb.animate.set_value(40000), run_time=0.8,
                rate_func=rate_functions.ease_out_cubic, sfx="ding", gain=0.4)
        nb.clear_updaters()
        self.at(A("k7", 0.1), fgA.animate(rate_func=there_and_back).stretch(1.0, 0).set_fill(C_WHITE), run_time=0.45)
        c4.add(st3)
        self.at(A("k7", 0.5), GrowFromCenter(st3), run_time=0.32, sfx="thud", gain=0.55)
        self.at(A("k7", 0.85), st3.animate(rate_func=there_and_back).scale(1.07), run_time=0.4)
        self.clear(E("k7", 0.05), [h3, c3, c4])

        # ---------- 拍 4（k8）：每寫 1 個，先讀約 154 個 ----------
        h4q = lab(btxt("寫 1 個，要先讀幾個？", 0.066, C_WHITE, {"幾個？": C_CACHE, "寫 1 個": C_OUT}), "h4").move_to([CX, HDR_Y, 0])
        h4 = lab(btxt("寫 1 個，先讀約 154 個", 0.066, C_WHITE, {"154 個": C_CACHE, "寫 1 個": C_OUT}), "h4").move_to([CX, HDR_Y, 0])
        c5 = card(ctop - bot, ctop, label="ratio_card")
        t5 = put_tl(B("模型每寫出 1 個 token", 0.044, C_WHITE), c5)
        one = Square(side_length=0.3).set_fill(C_OUT, 0.95).set_stroke(width=0)
        one.move_to([IR - 0.2, t5.get_y() - 0.1, 0])
        cols, cell, gp = 14, 0.27, 0.08
        gw = cols * cell + (cols - 1) * gp
        t5b = T("要先讀進的", 0.042, C_CACHE)
        t5b.move_to([IL + t5b.width / 2, t5.get_bottom()[1] - 0.45 - t5b.height / 2, 0])
        tl = tiles(154, cols, cell, gp, C_CACHE, [CX - gw / 2, t5b.get_bottom()[1] - 0.25, 0])
        note = VGroup(T("只增不減的設計（OpenHands）", 0.040, C_SUB),
                      T("input : output ≈ 153.85 : 1", 0.040, C_SUB)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        note.move_to([IL + note.width / 2, c5.card_box.get_bottom()[1] + PADY + note.height / 2 + 0.02, 0])
        note.label = "note"
        c5.add(t5, t5b, note)
        self.at(A("k8", 0.0, 0.02), FadeIn(h4q), FadeIn(c5), run_time=0.35, sfx="pop", gain=0.35)
        c5.add(one)
        self.at(A("k8", 0.38), GrowFromCenter(one), run_time=0.3, sfx="tick", gain=0.35)
        c5.add(tl)
        self.at(A("k8", 0.6), LaggedStart(*[FadeIn(s, scale=0.5) for s in tl], lag_ratio=0.03), run_time=0.8,
                sfx="slide", gain=0.4)
        self.at(A("k8", 0.76), ReplacementTransform(h4q, h4), one.animate(rate_func=there_and_back).shift(UP * 0.15), run_time=0.35)
        self.clear(E("k8", 0.05), [h4, c5])

        # ---------- 拍 5（k9）：同一題跑四次，差到 30 倍；最貴的成功率沒比較高 ----------
        h5 = lab(btxt("同一題，跑四次", 0.07, C_WHITE), "h5").move_to([CX, HDR_Y, 0])
        c6 = card(3.6, ctop, label="gacha_card")
        t6 = put_tl(B("每次的花費", 0.044, C_WHITE), c6)
        gm = gacha([0, 0, 0], 1.0)
        gm.move_to([IL + gm.width / 2 + 0.1, c6.card_box.get_bottom()[1] + PADY + 0.1 + gm.height / 2, 0])
        sx = np.linspace(gm.get_right()[0] + 0.75, IR - 0.25, 4)
        sy = t6.get_bottom()[1] - 0.3
        hs = [0.08, 0.45, 1.0, 2.4]
        strips = VGroup(*[bill_strip([x, sy, 0], h, C_CACHE if k < 3 else C_RED, w=0.42) for k, (x, h) in enumerate(zip(sx, hs))])
        x30 = pill("極端：30 倍", C_AMBER, 0.042, C_WHITE)
        x30.move_to([(sx[0] + sx[2]) / 2, c6.card_box.get_bottom()[1] + PADY + x30.height / 2 + 0.02, 0])
        c6.add(t6, gm)
        c7 = card(2.45, c6.card_box.get_bottom()[1] - GAP - 0.05, label="succ_card")
        t7 = put_tl(B("成功率（由便宜到貴，只畫形狀）", 0.040, C_SUB), c7)
        base = c7.card_box.get_bottom()[1] + PADY + 0.05
        bx = np.linspace(IL + 0.45, IL + 2.6, 4)
        hh = [0.75, 1.2, 1.2, 1.05]
        sbars = VGroup(*[RoundedRectangle(corner_radius=0.06, width=0.5, height=h).set_fill(C_GREEN if k < 2 else C_SUB, 0.9)
                         .set_stroke(width=0).move_to([x, base + h / 2, 0]) for k, (x, h) in enumerate(zip(bx, hh))])
        flat = pill("最貴的，沒比較高", C_RED, 0.040, C_WHITE)
        flat.move_to([IR - 0.2 - flat.width / 2, base + 0.5, 0])
        c7.add(t7)
        self.at(A("k9", 0.0, 0.02), FadeIn(h5), FadeIn(c6), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k9", 0.08), gm[3].animate(rate_func=there_and_back).rotate(PI), run_time=0.4, sfx="click", gain=0.4)
        c6.add(strips)
        self.at(A("k9", 0.14), LaggedStart(*[GrowFromEdge(s, UP) for s in strips], lag_ratio=0.25), run_time=0.8, sfx="slide", gain=0.35)
        c6.add(x30)
        self.at(A("k9", 0.38), FadeIn(x30, scale=0.8), strips[3].animate.set_stroke(C_AMBER, 4), run_time=0.3, sfx="thud", gain=0.5)
        self.at(A("k9", 0.55), FadeIn(c7, shift=UP * 0.1), run_time=0.3)
        c7.add(sbars)
        self.at(A("k9", 0.6), LaggedStart(*[GrowFromEdge(b, DOWN) for b in sbars], lag_ratio=0.3), run_time=0.7, sfx="tick", gain=0.3)
        c7.add(flat)
        self.at(A("k9", 0.86), FadeIn(flat, shift=LEFT * 0.15), sbars[3].animate.set_fill(C_RED, 0.9), run_time=0.3,
                sfx="buzz", gain=0.35)

        # ---------- 拍 6（k10）：錢燒在哪、怎麼管 → 長片縮圖（＝片尾起始畫面） ----------
        es = end_state()
        self.at(A("k10", 0.0, 0.02), FadeOut(c6), FadeOut(c7), ReplacementTransform(h5, es["hdr"]), run_time=0.3,
                sfx="swoosh", gain=0.3)
        self.at(A("k10", 0.12), FadeIn(es["thumb"]), run_time=0.35, sfx="slide", gain=0.4)
        self.at(A("k10", 0.3), LaggedStart(*[FadeIn(c) for c in es["chips"]], lag_ratio=0.3), run_time=0.75,
                sfx="tick", gain=0.35)
        self.at(A("k10", 0.72), Write(es["ttl"]), run_time=0.4, sfx="ding", gain=0.45)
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
