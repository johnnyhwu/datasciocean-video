"""v010 衍生 Short（沿用 v006～v009 產線）（9:16，1080×1920）：Dark Terminal Editorial × Bento，複用 ../world.py 元件庫。

三個場景類別：Main（共用前段 k1–k10）＋ OutroYT（左下角相關影片）＋ OutroSocial（YouTube 搜尋＋留言區）。

v2 版面紀律（使用者回饋：播放中有元素重疊破版）：
- 每拍最多 2 張主卡片；卡片＝card()：底框＋所有內容包成同一個頂層 VGroup，不用 overlap_ok。
- 卡片內距左右 ≥ 0.30、上下 ≥ 0.25；獨立元件之間 ≥ 0.35；換場先 FadeOut 清場，再進下一拍。
- 自動檢查每 7 格（0.23 秒，含轉場中）：① 安全區 ② 任兩個可見頂層物件 bbox 重疊 ③ 間距 < 0.33 ④ 卡片內距。
  結果寫 out/<id>/short/layout-<場景>.txt，必須零違規。
渲染：uv run python videos/v010-always-on-agent-sleeps/short/build.py render -q h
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



# ---------------- v010 Short 專屬設定 ----------------
THUMB = SDIR.parent / "thumbs" / "A.png"       # 長片縮圖 A：睡著的小鬧
HL = {  # 字幕上色
    "三天後": C_STALE, "72 小時": C_STALE, "v3": C_GREEN, "v4": C_STALE, "refunded": C_STALE, "paid": C_GREEN,
    "TOCTOU": C_AMBER, "409": C_RED, "舊版本": C_RED, "前提早就不存在了": C_RED, "四道防線": C_GUARD,
    "左下角": C_AMBER, "留言區": C_AMBER, "DataSci Ocean": C_AMBER, "我們推出來的": C_SUB,
}


def long_len():
    d = json.loads((SDIR.parent / "timeline.json").read_text())["duration"]
    m, s = divmod(int(round(d)), 60)
    return f"{m} 分 {s} 秒"


def end_state():
    """Main 最後一格＝兩個片尾的第一格：長片縮圖＋三個問題膠囊＋片長。"""
    hdr = btxt("24 小時待命的代理，還有哪些坑？", 0.058, C_WHITE, {"哪些坑？": C_AMBER}, max_w=CW)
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
    chips = VGroup(pill("① 四道防線，各擋在哪？", C_GUARD, 0.044, C_WHITE), pill("② 記憶怎麼不放著爛？", C_MEM, 0.044, C_WHITE),
                   pill("③ 為什麼沉默是合法選項？", C_SLEEP, 0.044, C_WHITE)).arrange(DOWN, buff=0.34, aligned_edge=LEFT)
    if chips.width > CW - 0.2:
        chips.scale_to_fit_width(CW - 0.2)
    chips.move_to([CX, frame.get_bottom()[1] - GAP - 0.02 - chips.height / 2, 0])
    chips.label = "end_chips"
    ttl = btxt(f"▶ 完整動畫・{long_len()}", 0.052, C_AMBER, max_w=CW)
    ttl.move_to([CX, chips.get_bottom()[1] - GAP - 0.05 - ttl.height / 2, 0])
    ttl.label = "end_ttl"
    return dict(hdr=hdr, thumb=thumb, play=frame, ttl=ttl, chips=chips)


def at_c(m, x, y):
    return m.move_to([x, y, 0])


# ================= Main：共用前段 =================
class Main(ShortScene):
    SEG = "main"

    def construct(self):
        A, E = self.A, self.E
        # ---------- 拍 1（k1–k2）：主管三天後才按同意；這三天裡錢已被真人退掉 ----------
        hdr = lab(btxt("主管三天後才按同意", 0.072, C_WHITE, {"三天後": C_STALE}), "hdr").move_to([CX, HDR_Y, 0])
        ctop = hdr.get_bottom()[1] - GAP - 0.05
        c1 = card(4.0, ctop, label="approval_card")
        t1 = put_tl(B("代理想退款，先送審批", 0.046, C_WHITE), c1)
        ap = approval_card(ORIGIN, ("退款", "等主管按"), "open", w=2.6).scale(1.25)
        ap.move_to([IL + 0.15 + ap.width / 2, t1.get_bottom()[1] - 0.3 - ap.height / 2, 0])
        days = VGroup(*[btxt(f"Day {d}", 0.046, C_SUB if d < 4 else C_STALE) for d in (1, 2, 3, 4)]).arrange(DOWN, buff=0.3)
        days.move_to([IR - 0.25 - days.width / 2, ap.get_y(), 0])
        c1.add(t1, ap)
        c2 = card(2.6, c1.card_box.get_bottom()[1] - GAP - 0.05, label="phone_card")
        t2 = put_tl(B("Day 2：客人打給客服", 0.046, C_STALE), c2)
        ph = src_badge("phone", ORIGIN, C_STALE, 1.6)
        ph.move_to([IL + 0.3 + ph.width / 2, t2.get_bottom()[1] - 0.3 - ph.height / 2, 0])
        done = pill("真人客服：已退款", C_STALE, 0.046, C_WHITE)
        done.move_to([ph.get_right()[0] + 0.5 + done.width / 2, ph.get_y(), 0])
        c2.add(t2)
        self.add(hdr, c1)   # 第 0 幀就有主視覺（Short 審 should）
        c1.add(days)
        self.at(A("k1", 0.55), LaggedStart(*[FadeIn(d, shift=DOWN * 0.1) for d in days], lag_ratio=0.35), run_time=1.0, sfx="tick", gain=0.35)
        self.at(A("k1", 0.85), Indicate(days[3], scale_factor=1.25, color=C_AMBER), run_time=0.5)
        self.at(A("k2", 0.1), FadeIn(c2, shift=UP * 0.1), run_time=0.35, sfx="pop", gain=0.35)
        c2.add(ph)
        self.at(A("k2", 0.25), FadeIn(ph), Wiggle(ph), run_time=0.7)
        c2.add(done)
        self.at(A("k2", 0.7), FadeIn(done, shift=LEFT * 0.15), run_time=0.35, sfx="thud", gain=0.45)
        self.clear(E("k2", 0.0), [hdr, c1, c2], run=0.15)

        # ---------- 拍 2（k3–k4）：同一筆訂單 v3 → v4；Day 4 的同意前提已不存在 ----------
        h2 = lab(btxt("同一筆訂單", 0.072, C_WHITE), "h2").move_to([CX, HDR_Y, 0])
        c3 = card(3.9, ctop, label="orders_card")
        o1 = order_card(ORIGIN, "paid", "v3", w=3.0)
        o2 = order_card(ORIGIN, "refunded", "v4", w=3.0)
        l1, l2 = btxt("Day 1", 0.048, C_SUB), btxt("Day 2", 0.048, C_STALE)
        top3 = in_top(c3)
        o1.move_to([IR - 0.1 - o1.width / 2, top3 - o1.height / 2, 0])
        o2.move_to([IR - 0.1 - o2.width / 2, o1.get_bottom()[1] - 0.35 - o2.height / 2, 0])
        l1.move_to([IL + 0.2 + l1.width / 2, o1.get_y(), 0])
        l2.move_to([IL + 0.2 + l2.width / 2, o2.get_y(), 0])
        c3.add(l1, o1)
        c4 = card(2.85, c3.card_box.get_bottom()[1] - GAP - 0.05, label="crack_card")
        t4 = put_tl(B("Day 4：同意送到", 0.046, C_WHITE), c4)
        ap2 = approval_card(ORIGIN, ("退款", "paid・v3"), "pressed", w=2.6)
        _cr = approval_card(ORIGIN, ("退款", "paid・v3"), "cracked", w=2.6)[-1].copy().set_stroke(opacity=0)
        _cr.cross_ok = True
        ap2.add(_cr)          # 成片審：裂開時字形亂碼 → 先放一條透明裂痕，Transform 才會一一對應
        ap2.scale(0.74)
        ap2.move_to([IL + 0.2 + ap2.width / 2, t4.get_bottom()[1] - 0.2 - ap2.height / 2, 0])
        neq = btxt("v3 ≠ v4", 0.07, C_RED)
        neq.move_to([IR - 0.45 - neq.width / 2, ap2.get_y(), 0])
        c4.add(t4, ap2)
        self.at(A("k3", 0.0, 0.02), FadeIn(h2), FadeIn(c3), run_time=0.35, sfx="pop", gain=0.35)
        c3.add(l2, o2)
        self.at(A("k3", 0.5), FadeIn(o2, shift=DOWN * 0.3), FadeIn(l2), run_time=0.6, sfx="thud", gain=0.45)
        self.at(A("k4", 0.05), FadeIn(c4, shift=UP * 0.1), run_time=0.35)
        ap2c = approval_card(ORIGIN, ("退款", "paid・v3"), "cracked", w=2.6).scale(0.74).move_to(ap2)
        self.at(A("k4", 0.55), Transform(ap2, ap2c), run_time=0.35, sfx="scratch", gain=0.45)   # ap2 預留透明裂痕，子物件一一對應，字不會被打散
        c4.add(neq)
        self.at(A("k4", 0.65), FadeIn(neq), run_time=0.35, sfx="thud", gain=0.45)
        self.clear(E("k4", 0.0), [h2, c3, c4], run=0.18)

        # ---------- 拍 3（k5）：TOCTOU ----------
        h3 = lab(btxt("TOCTOU", 0.09, C_AMBER), "h3").move_to([CX, HDR_Y, 0])
        c5 = card(4.4, ctop, label="toctou_card")
        ay = c5.card_box.get_bottom()[1] + PADY + 0.75
        ax = Line([IL + 0.1, ay, 0], [IR - 0.1, ay, 0]).set_stroke(C_SUB, 3)
        xs = np.linspace(IL + 0.6, IR - 0.6, 4)
        dots = VGroup(*[Dot([x, ay, 0], radius=0.09, color=C_STALE if i in (0, 3) else C_DIM) for i, x in enumerate(xs)])
        dl = VGroup(*[btxt(f"Day {i + 1}", 0.040, C_SUB).move_to([x, ay - 0.4, 0]) for i, x in enumerate(xs)])
        f1 = VGroup(flag([xs[0], ay + 0.15, 0], C_GREEN, 1.3), btxt("檢查", 0.050, C_GREEN).move_to([xs[0] + 0.15, ay + 1.35, 0]))
        f2 = VGroup(flag([xs[3], ay + 0.15, 0], C_RED, 1.3), btxt("動手", 0.050, C_RED).move_to([xs[3] + 0.15, ay + 1.35, 0]))
        gapb = VGroup(DashedLine([xs[0] + 0.85, ay + 0.6, 0], [xs[3] - 0.85, ay + 0.6, 0]).set_stroke(C_AMBER, 3),
                      btxt("脫節", 0.050, C_AMBER).move_to([(xs[1] + xs[2]) / 2, ay + 1.1, 0]))
        ax.dots_ok = True
        c5.add(ax, dots, dl)
        self.at(A("k5", 0.0, 0.02), FadeIn(h3, scale=1.2), FadeIn(c5), run_time=0.4, sfx="bell", gain=0.45)
        c5.add(f1)
        self.at(A("k5", 0.3), FadeIn(f1, shift=DOWN * 0.15), run_time=0.35)
        c5.add(f2)
        self.at(A("k5", 0.55), FadeIn(f2, shift=DOWN * 0.15), run_time=0.35)
        c5.add(gapb)
        self.at(A("k5", 0.75), Create(gapb[0]), FadeIn(gapb[1]), run_time=0.5, sfx="scratch", gain=0.4)
        self.clear(E("k5", 0.1), [h3, c5])

        # ---------- 拍 4（k6–k8）：版本鎖 409；醒來重查 ----------
        h4 = lab(btxt("我們推出來的解法", 0.064, C_WHITE, {"解法": C_GUARD}), "h4").move_to([CX, HDR_Y, 0])
        c6 = card(3.5, ctop, label="lock_card")
        t6 = put_tl(B("① 後端版本對不上就拒絕", 0.046, C_GUARD), c6)
        ap3 = mini_approval(ORIGIN).scale(1.2)
        ap3.move_to([IL + 0.2 + ap3.width / 2, t6.get_bottom()[1] - 0.4 - ap3.height / 2, 0])
        tag = pill("預期 v3", C_WHITE, 0.044, C_WHITE)
        tag.move_to([ap3.get_x(), ap3.get_bottom()[1] - 0.3 - tag.height / 2, 0])
        be = pill("後端：v4", C_STALE, 0.046, C_WHITE)
        be.move_to([IR - 0.25 - be.width / 2, ap3.get_y(), 0])
        st = big_stamp("409", C_RED, ORIGIN, -6, 0.062)
        st.move_to([be.get_x(), tag.get_y(), 0])
        c6.add(t6, ap3)
        c7 = card(3.0, c6.card_box.get_bottom()[1] - GAP - 0.05, label="wake_card")
        t7 = put_tl(B("② 醒來先重查", 0.046, C_GUARD), c7)
        al = alarm(ORIGIN, 0.85, "awake", zzz=False)
        al.move_to([IL + 0.3 + al.width / 2, t7.get_bottom()[1] - 0.3 - al.height / 2, 0])
        note = note_slip("已經過了 72 小時", ORIGIN, C_STALE)
        note.move_to([IR - 0.05 - note.width / 2, al.get_y() + 0.35, 0])
        rq = pill("重查：refunded", C_STALE, 0.042, C_WHITE)
        rq.move_to([note.get_x(), note.get_bottom()[1] - 0.3 - rq.height / 2, 0])
        c7.add(t7, al)
        self.at(A("k6", 0.0, 0.02), FadeIn(h4), FadeIn(c6), run_time=0.35, sfx="pop", gain=0.35)
        c6.add(tag)
        self.at(A("k6", 0.6), FadeIn(tag, shift=UP * 0.1), run_time=0.35, sfx="click", gain=0.35)
        c6.add(be)
        self.at(A("k7", 0.15), FadeIn(be, shift=LEFT * 0.15), run_time=0.35)
        c6.add(st)
        self.at(A("k7", 0.45), FadeIn(st, scale=1.8), ap3.animate.set_opacity(0.4), run_time=0.3, sfx="thud", gain=0.5)
        self.at(A("k8", 0.02), FadeIn(c7, shift=UP * 0.1), run_time=0.35)
        c7.add(note)
        self.at(A("k8", 0.35), FadeIn(note, shift=DOWN * 0.1), Wiggle(al), run_time=0.6, sfx="ding", gain=0.4)
        c7.add(rq)
        self.at(A("k8", 0.75), FadeIn(rq), run_time=0.35)

        # ---------- 拍 5（k9）：還有哪些坑 → 長片縮圖（＝片尾起始畫面） ----------
        es = end_state()
        self.at(A("k9", 0.0, 0.02), FadeOut(c6), FadeOut(c7), ReplacementTransform(h4, es["hdr"]), run_time=0.3, sfx="swoosh", gain=0.3)
        self.at(A("k9", 0.12), FadeIn(es["thumb"]), run_time=0.35, sfx="slide", gain=0.4)
        self.at(A("k9", 0.35), LaggedStart(*[FadeIn(c) for c in es["chips"]], lag_ratio=0.3), run_time=0.75, sfx="tick", gain=0.35)
        self.at(A("k9", 0.75), Write(es["ttl"]), run_time=0.4, sfx="ding", gain=0.45)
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
