"""v012 衍生 Short（沿用 v006～v010 產線）（9:16，1080×1920）：Dark Terminal Editorial × Bento，複用 ../world.py 元件庫。

三個場景類別：Main（共用前段 k1–k8）＋ OutroYT（左下角相關影片）＋ OutroSocial（YouTube 搜尋＋留言區）。

v2 版面紀律（使用者回饋：播放中有元素重疊破版）：
- 每拍最多 2 張主卡片；卡片＝card()：底框＋所有內容包成同一個頂層 VGroup，不用 overlap_ok。
- 卡片內距左右 ≥ 0.30、上下 ≥ 0.25；獨立元件之間 ≥ 0.35；換場先 FadeOut 清場，再進下一拍。
- 自動檢查每 7 格（0.23 秒，含轉場中）：① 安全區 ② 任兩個可見頂層物件 bbox 重疊 ③ 間距 < 0.33 ④ 卡片內距。
  結果寫 out/<id>/short/layout-<場景>.txt，必須零違規。
渲染：uv run python videos/v012-harness-design/short/build.py render -q h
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




def bar_pair(c, y, ratio, col, w=None, x0=None):
    x0 = IL if x0 is None else x0
    w = (IR - x0) if w is None else w
    bg = RoundedRectangle(corner_radius=0.17, width=w, height=0.34).set_fill("#1E293B", 1).set_stroke(width=0)\
        .move_to([x0 + w / 2, y, 0])
    fw = max(0.34, w * ratio)
    fg = RoundedRectangle(corner_radius=0.17, width=fw, height=0.34).set_fill(col, 0.95).set_stroke(width=0)\
        .move_to([x0 + fw / 2, y, 0])
    return bg, fg



# ---------------- v012 Short 專屬設定 ----------------
THUMB = SDIR.parent / "thumbs" / "A.png"       # 長片縮圖 A
HL = {  # 字幕上色
    "Bash": C_BASH, "更準還省一半": C_GREEN, "直接崩掉": C_RED, "69.4%": C_GREEN, "10.2%": C_RED,
    "不存在的工具": C_RED, "66%": C_RED, "打包成一條指令": C_BASH, "三成多": C_GREEN, "1.11": C_AMBER, "少一半多": C_AMBER,
    "救命": C_GREEN, "省錢的煞車": C_AMBER, "可能翻轉": C_AMBER, "長片裡講": C_AMBER, "左下角": C_AMBER, "留言區": C_AMBER,
    "DataSci Ocean": C_AMBER, "崩在哪？": C_RED, "反過來": C_GREEN,
}


def long_len():
    d = json.loads((SDIR.parent / "timeline.json").read_text())["duration"]
    m, s = divmod(int(round(d)), 60)
    return f"{m} 分 {s} 秒"


def end_state():
    """Main 最後一格＝兩個片尾的第一格：長片縮圖＋三個問題膠囊＋片長。"""
    hdr = btxt("三個開關，怎麼調？", 0.060, C_WHITE, {"怎麼調？": C_AMBER}, max_w=CW)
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
    chips = VGroup(pill("① 只留 Bash：誰變強、誰崩掉", C_BASH, 0.044, C_WHITE), pill("② 規劃：鷹架還是煞車？", C_PLAN, 0.044, C_WHITE),
                   pill("③ 上下文管理：保命不是加分", C_CTX, 0.044, C_WHITE)).arrange(DOWN, buff=0.34, aligned_edge=LEFT)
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


def hdr_of(s, t2c=None, frac=0.066):
    return lab(btxt(s, frac, C_WHITE, t2c or {}, max_w=CW), "hdr").move_to([CX, HDR_Y, 0])


def tool_cells(n, col, w=0.5, h=0.34, gap=0.12):
    return VGroup(*[RoundedRectangle(corner_radius=0.06, width=w, height=h).set_fill(col, 0.45).set_stroke(col, 2) for _ in range(n)])\
        .arrange(RIGHT, buff=gap)


# ================= Main：共用前段 =================
class Main(ShortScene):
    SEG = "main"

    def construct(self):
        A, E = self.A, self.E
        LX, RX = CX - 1.75, CX + 1.75
        # ---------- 拍 1（k1–k2）：同樣只留 Bash，550B 更準又省、30B 崩掉（第 0 幀就是完整構圖） ----------
        hdr = hdr_of("8 個工具 → 只留 Bash", {"只留 Bash": C_BASH}, 0.060)
        ctop = hdr.get_bottom()[1] - GAP - 0.1
        c1 = card(4.85, ctop, label="vs_card")
        t1 = put_tl(B("SWE-Bench Verified・預設管理・128k", 0.038, C_SUB), c1)
        b1 = bot(ORIGIN, 1.1, "happy", "550B")
        b2 = bot(ORIGIN, 0.8, "sweat", "30B")
        y0 = t1.get_bottom()[1] - 0.25
        b1.move_to([LX, y0 - b1.height / 2, 0])
        b2.move_to([RX, b1.get_bottom()[1] + b2.height / 2, 0])
        n1 = B("大模型", 0.046, C_WHITE).move_to([LX, b1.get_bottom()[1] - 0.32, 0])
        n2 = B("小模型", 0.046, C_WHITE).move_to([RX, n1.get_y(), 0])
        p1 = VGroup(btxt("65.8% →", 0.044, C_SUB), btxt("69.4%", 0.078, C_GREEN)).arrange(DOWN, buff=0.1)
        p1.move_to([LX, n1.get_bottom()[1] - 0.2 - p1.height / 2, 0])
        p2 = VGroup(btxt("25.2% →", 0.044, C_SUB), btxt("10.2%", 0.078, C_RED)).arrange(DOWN, buff=0.1)\
            .move_to([RX, p1.get_y(), 0])
        c1.add(t1, b1, b2, n1, n2, p1, p2)
        c2 = card(1.5, c1.card_box.get_bottom()[1] - GAP - 0.05, label="cost_card", stroke=C_AMBER)
        cost = VGroup(B("550B 每題", 0.050, C_WHITE), btxt("$2.33 → $1.11", 0.072, C_AMBER)).arrange(RIGHT, buff=0.3)
        if cost.width > CW - 1.0:
            cost.scale_to_fit_width(CW - 1.0)
        cost.move_to(c2.card_box)
        c2.add(cost)
        self.add(hdr, c1, c2)
        self.at(A("k1", 0.5), Indicate(p1[1], scale_factor=1.15, color=C_GREEN), run_time=0.5, sfx="pop", gain=0.35)
        self.at(A("k1", 0.65), Indicate(cost[1], scale_factor=1.12, color=C_AMBER), run_time=0.5)
        self.at(A("k1", 0.85), Indicate(p2[1], scale_factor=1.15, color=C_RED), Wiggle(b2), run_time=0.6, sfx="thud", gain=0.45)
        # k2（v012 成片審）：交代前提＝拿掉的是讀檔、改檔、搜尋這些專用工具，只留 Bash；成本卡換成「7 格工具打叉 → $ bash」
        cells = tool_cells(7, C_TOOLS, w=0.42, h=0.34, gap=0.1)
        arr_ = B("→", 0.056, C_SUB)
        bsh = btxt("$ bash", 0.056, C_BASH)
        row = VGroup(cells, arr_, bsh).arrange(RIGHT, buff=0.3).move_to(c2.card_box)
        xs = VGroup(*[cross(c.get_center(), C_RED, 0.9) for c in cells])
        xs.pass_ok = True
        for x_ in xs:
            x_.pass_ok = True
        c2.add(row)
        row.set_opacity(0)
        cost.pass_ok = True      # 淡出中的成本字和新工具列短暫同位，刻意
        # 先退後進：成本字完全淡出後工具格才出現（v012 成片審第 2 輪：同時淡入淡出會互相穿透）
        self.at(A("k2", 0.02, 0.02), cost.animate.set_opacity(0), run_time=0.25, sfx="slide", gain=0.35)
        c2.remove(cost)
        self.at(A("k2", 0.02, 0.02) + 0.27, cells.animate.set_opacity(1), run_time=0.3)
        c2.add(xs)
        self.at(A("k2", 0.45), LaggedStart(*[FadeIn(x, scale=1.4) for x in xs], lag_ratio=0.12), cells.animate.set_opacity(0.25),
                run_time=0.8, sfx="scratch", gain=0.35)
        self.at(A("k2", 0.75), arr_.animate.set_opacity(1), bsh.animate.set_opacity(1), Indicate(p1, scale_factor=1.06, color=C_GREEN),
                run_time=0.5, sfx="ding", gain=0.4)
        self.clear(E("k2", 0.05), [hdr, c1, c2], run=0.18)

        # ---------- 拍 2（k3–k4）：30B 叫不存在的工具；66% 軌跡斷掉 ----------
        h2 = hdr_of("小模型崩在哪？", {"崩在哪？": C_RED})
        c3 = card(4.4, ctop, label="miss_card", stroke=C_RED)
        t3 = put_tl(B("30B・只剩 Bash", 0.044, C_WHITE), c3)
        bb = bot(ORIGIN, 1.1, "sweat", "30B")
        bb.move_to([IL + 0.3 + bb.width / 2, t3.get_bottom()[1] - 0.25 - bb.height / 2, 0])
        hole = DashedVMobject(RoundedRectangle(corner_radius=0.1, width=1.9, height=0.9), num_dashes=28).set_stroke(C_RED, 3)
        hole.move_to([IR - 0.2 - 1.9 / 2, bb.get_y() + 0.45, 0])
        slip = fn_chip("read_file", C_RED, C_RED, w=1.7, h=0.52).move_to([hole.get_x() - 0.6, hole.get_y() - 1.05, 0])
        term = VGroup(*term_box(3.0, 1.1, ["$ bash"], ORIGIN, C_BASH))
        term.move_to([CX + 1.0, c3.card_box.get_bottom()[1] + PADY + 0.15 + 0.55, 0])
        slip.pass_ok = True
        hole.pass_ok = True
        c3.add(t3, bb, hole, slip, term)
        nope = pill("不存在", C_RED, 0.050, C_WHITE).move_to(hole)
        c4 = card(2.2, c3.card_box.get_bottom()[1] - GAP - 0.05, label="dots_card")
        dots = dot_board(ORIGIN, 100, 66, 20, 0.06, 0.17, C_RED)
        dots.move_to([IL + dots.width / 2, c4.card_box.get_y() - 0.15, 0])
        tb = put_tl(B("Terminal-Bench", 0.040, C_SUB), c4)
        big66 = btxt("66%", 0.076, C_RED).move_to([IR - 0.95, c4.card_box.get_y() + 0.2, 0])
        brk = B("解題中斷", 0.042, C_WHITE).move_to([big66.get_x(), big66.get_bottom()[1] - 0.3, 0])
        self.at(A("k3", 0.0, 0.02), FadeIn(h2), FadeIn(c3), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k3", 0.55), slip.animate.move_to(hole), run_time=0.6, sfx="slide", gain=0.35)
        c3.add(nope)
        self.at(A("k3", 0.8), slip.animate.set_opacity(0).scale(0.6), FadeIn(nope, scale=1.3), Wiggle(bb), run_time=0.5, sfx="thud", gain=0.45)
        c3.remove(slip)
        c4.add(tb, dots)
        self.at(A("k4", 0.05), FadeIn(c4), run_time=0.35)
        c4.add(big66, brk)
        self.at(A("k4", 0.35), FadeIn(big66, scale=1.3), FadeIn(brk), run_time=0.45, sfx="thud", gain=0.4)
        self.clear(E("k4", 0.05), [h2, c3, c4], run=0.18)

        # ---------- 拍 3（k5–k6）：550B 把操作打包成一條指令；成本少一半多 ----------
        h3 = hdr_of("大模型反過來", {"反過來": C_GREEN})
        c5 = card(4.4, ctop, label="pack_card", stroke=C_GREEN)
        t5 = put_tl(B("550B・只剩 Bash（論文推斷）", 0.040, C_WHITE), c5)
        b5 = bot(ORIGIN, 1.15, "happy", "550B")
        b5.move_to([IL + 0.2 + b5.width / 2, t5.get_bottom()[1] - 0.4 - b5.height / 2, 0])
        rx = (b5.get_right()[0] + IR) / 2
        four = tool_cells(4, C_TOOLS).move_to([rx, b5.get_y() + 0.5, 0])
        lab4 = B("好幾步", 0.040, C_TOOLS).move_to([rx, four.get_bottom()[1] - 0.3, 0])
        one = RoundedRectangle(corner_radius=0.1, width=four.width, height=0.4).set_fill(C_BASH, 0.5).set_stroke(C_BASH, 2).move_to(four)
        lab1 = B("1 條指令", 0.040, C_BASH).move_to(lab4)
        c5.add(t5, b5, four, lab4)
        calls = VGroup(B("整體工具呼叫", 0.042, C_WHITE), btxt("−32%", 0.060, C_GREEN)).arrange(RIGHT, buff=0.3)
        calls.move_to([CX, c5.card_box.get_bottom()[1] + PADY + 0.35, 0])
        c6 = card(1.9, c5.card_box.get_bottom()[1] - GAP - 0.05, label="cost_card2", stroke=C_AMBER)
        coins = coin_stack(ORIGIN, 8, C_AMBER, 0.9, 0.13)
        coins_half = coin_stack(ORIGIN, 4, C_AMBER, 0.9, 0.13)
        coins.move_to([IL + 0.2 + coins.width / 2, c6.card_box.get_y(), 0])
        coins_half.move_to(coins).align_to(coins, DOWN)
        c2v = btxt("$2.33 → $1.11", 0.064, C_AMBER).move_to([IR - 0.1 - 2.3, c6.card_box.get_y(), 0])
        c2v.move_to([IR - 0.2 - c2v.width / 2, c6.card_box.get_y(), 0])
        self.at(A("k5", 0.0, 0.02), FadeIn(h3), FadeIn(c5), run_time=0.35, sfx="pop", gain=0.35)
        # 先退後進：小方塊完全淡出後長條才出現，避免半透明疊影（v012 成片審）
        # 長條與標籤加進卡片時先設成透明：加進去的當下就會被畫出來，不能靠之後的 FadeIn 遮住
        one_f = one.get_fill_opacity()
        c5.add(one, lab1)
        one.set_opacity(0)
        lab1.set_opacity(0)
        one.pass_ok = True
        lab1.pass_ok = True
        self.at(A("k5", 0.45), four.animate.set_opacity(0), lab4.animate.set_opacity(0), run_time=0.3, sfx="click", gain=0.4)
        c5.remove(four, lab4)
        one.pass_ok = False
        lab1.pass_ok = False
        self.at(A("k5", 0.45) + 0.32, one.animate.set_fill(opacity=one_f).set_stroke(opacity=1), lab1.animate.set_opacity(1), run_time=0.4)
        c5.add(calls)
        self.at(A("k5", 0.85), FadeIn(calls, shift=UP * 0.1), run_time=0.4, sfx="pop", gain=0.35)
        c6.add(coins, c2v)
        self.at(A("k6", 0.05), FadeIn(c6), run_time=0.35)
        c6.add(coins_half)
        self.at(A("k6", 0.55), coins.animate.set_opacity(0), FadeIn(coins_half), Indicate(c2v, scale_factor=1.06, color=C_AMBER), run_time=0.6,
                sfx="thud", gain=0.4)
        c6.remove(coins)
        self.clear(E("k6", 0.05), [h3, c5, c6], run=0.18)

        # ---------- 拍 4（k7）：規劃也翻轉：30B 鷹架救命、550B 煞車省錢 ----------
        h4 = hdr_of("連「規劃」也翻轉", {"「規劃」": C_PLAN})
        c7 = card(5.4, ctop, label="plan_card", stroke=C_PLAN)
        sc_ = scaffold(ORIGIN, 1.4, 2.2)
        sc_.move_to([LX, c7.card_box.get_y() - 0.27, 0])
        bs = bot(ORIGIN, 0.8, "happy", "30B")
        bs.move_to([LX, sc_.get_top()[1] + 0.1 + bs.height / 2, 0])    # 站在鷹架頂端，不卡在裡面（v012 成片審）
        bs.pass_ok = True
        sv = btxt("救命", 0.064, C_GREEN).move_to([LX, c7.card_box.get_bottom()[1] + PADY + 0.35, 0])
        bl = bot(ORIGIN, 1.12, "happy", "550B").move_to([RX, c7.card_box.get_y() + 0.75, 0])
        bk = brake(ORIGIN, 1.0).move_to([RX + 0.45, bl.get_bottom()[1] - 0.15 - 0.7, 0])   # 和身體分開（v012 成片審）
        sm_y = c7.card_box.get_bottom()[1] + PADY + 0.35 + 0.32      # 「省錢」字的上緣（字高約 0.64 的一半）
        lift = max(0.0, sm_y + 0.3 - bk.get_bottom()[1])                # 煞車底座至少離「省錢」0.3（v012 成片審第 2 輪：底座穿過「錢」字）
        bl.shift(UP * lift)
        bk.shift(UP * lift)
        bkl = B("煞車", 0.040, C_PLAN).next_to(bk, LEFT, buff=0.25)
        scl = B("鷹架", 0.040, C_PLAN).next_to(sc_, RIGHT, buff=0.15).align_to(sc_, DOWN)
        bk.pass_ok = True
        sm = btxt("省錢", 0.064, C_AMBER).move_to([RX, sv.get_y(), 0])
        c7.add(sc_, bs, scl)
        sep = Line([CX, c7.card_box.get_top()[1] - 0.4, 0], [CX, c7.card_box.get_bottom()[1] + 0.4, 0]).set_stroke(C_DIM, 2)
        sep.pass_ok = True
        c7.add(sep)
        self.at(A("k7", 0.0, 0.02), FadeIn(h4), FadeIn(c7), run_time=0.35, sfx="pop", gain=0.35)
        c7.add(sv)
        self.at(A("k7", 0.45), FadeIn(sv, scale=1.3), run_time=0.4, sfx="ding", gain=0.4)
        c7.add(bl, bk, bkl)
        self.at(A("k7", 0.62), FadeIn(bl), FadeIn(bk, shift=DOWN * 0.15), FadeIn(bkl), run_time=0.45, sfx="thud", gain=0.4)
        c7.add(sm)
        self.at(A("k7", 0.85), FadeIn(sm, scale=1.3), run_time=0.4, sfx="ding", gain=0.4)

        # ---------- 拍 5（k8）：收成長片縮圖（＝片尾起始畫面） ----------
        es = end_state()
        self.at(A("k8", 0.0, 0.02), FadeOut(c7), ReplacementTransform(h4, es["hdr"]), run_time=0.3, sfx="swoosh", gain=0.3)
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
        mag.nocheck = True       # 搜尋列整組長出來時，放大鏡和框一起縮放，過程中內距必然小於門檻（靜止後內距正常）
        sbar = Group(bar, mag)     # ux 第 2 輪：右側小 logo 手機上看不清，拿掉
        sbar.card_box = bar
        sbar.label = "searchbar"
        com = lab(pill("完整動畫連結 → 留言區", C_AMBER, 0.040, C_AMBER, 0.22), "comment")
        com.move_to([CX, bar.get_bottom()[1] - GAP - 0.02 - com.height / 2, 0])
        self.at(A("os", 0.0, 0.17), GrowFromCenter(sbar), run_time=0.3, sfx="pop", gain=0.45)   # 淡入的半透明白條像空膠囊殘影，改成長出來
        sbar.add(q)
        self.at(A("os", 0.2), AddTextLetterByLetter(q), run_time=0.7, sfx="tick", gain=0.35)
        self.at(A("os", 0.62), FadeIn(com), Indicate(es["play"], scale_factor=1.0, color=C_AMBER), run_time=0.4, sfx="ding", gain=0.5)
        self.at(A("os", 0.9), Indicate(com, scale_factor=1.0, color=C_WHITE), run_time=0.45)
        self.finish()
