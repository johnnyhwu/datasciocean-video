"""v006 衍生 Short v2（9:16，1080×1920）：Dark Terminal Editorial × Bento，複用 ../world.py 元件庫。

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
CAP_Y = -3.55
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


def end_state():
    """Main 最後一格＝兩個片尾的第一格（接縫一致）。"""
    hdr = btxt("什麼時候該用 Bash？", 0.066, C_WHITE, {"Bash": C_GREEN}, max_w=CW)
    hdr.move_to([CX, HDR_Y, 0])
    hdr.label = "end_hdr"
    img = ImageMobject(str(THUMB)).set_resampling_algorithm(RESAMPLING_ALGORITHMS["bicubic"])
    img.width = CW - 0.2
    top = hdr.get_bottom()[1] - GAP - 0.05
    img.move_to([CX, top - 0.06 - img.height / 2, 0])
    frame = RoundedRectangle(corner_radius=0.14, width=img.width + 0.12, height=img.height + 0.12)\
        .set_fill(opacity=0).set_stroke(C_AMBER, 3.2).move_to(img)
    thumb = Group(img, frame)            # 長片縮圖原樣呈現，不再疊播放鈕／時長（ux 第 1 輪：壓到縮圖裡的卡片）
    thumb.label = "thumb"
    ttl = btxt("▶ 完整動畫・7 分 22 秒", 0.056, C_AMBER, max_w=CW)
    ttl.move_to([CX, frame.get_bottom()[1] - GAP - 0.03 - ttl.height / 2, 0])
    ttl.label = "end_ttl"
    chips = VGroup(pill("選型指南", C_GREEN, 0.040), pill("冷靜濾鏡", C_BLUE, 0.040), pill("作弊插曲", C_RED, 0.040))\
        .arrange(RIGHT, buff=0.35)
    chips.move_to([CX, ttl.get_bottom()[1] - GAP - 0.03 - chips.height / 2, 0])
    chips.label = "end_chips"
    return dict(hdr=hdr, thumb=thumb, play=frame, ttl=ttl, chips=chips)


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

    def clear(self, t, mobs, run=0.28):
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
                        for i, ch in enumerate(m.submobjects[1:], 1) if self._visible(ch)]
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


# ================= Main：共用前段 =================
class Main(ShortScene):
    SEG = "main"

    def construct(self):
        A, E = self.A, self.E

        # ---------- 拍 1（k1）：60 個工具 vs 1 個 Bash（第一幀就有內容） ----------
        hdr = lab(btxt("60 個工具 vs 1 個 Bash", 0.072, C_WHITE, {"60 個工具": C_RED, "vs": C_SUB, "1 個 Bash": C_GREEN}, max_w=CW), "hdr")
        hdr.move_to([CX, 5.55, 0])
        ctx = lab(pill("Microsoft × CMU 實測｜同一個 Opus-4.8", C_SUB, 0.038, C_WHITE, 0.12), "ctx")
        ctx.move_to([CX, hdr.get_bottom()[1] - GAP - 0.03 - ctx.height / 2, 0])
        top1 = ctx.get_bottom()[1] - GAP - 0.03

        red = card(2.75, top1, stroke=C_RED, fill=C_RED_BG, fill_op=0.85, stroke_w=2.8, label="red_card")
        r_ttl = put_tl(B("TOOL-ONLY", 0.044, C_RED), red)
        r_pill = put_tr(pill("60 個專用工具", C_RED, 0.040), red)
        body_y = (r_ttl.get_bottom()[1] - 0.25 + red.card_box.get_bottom()[1] + PADY) / 2
        tiles = tile_grid([IL + 1.55, body_y, 0])
        r_score = B("44.9%", 0.095, C_RED)
        r_score.move_to([IR - r_score.width / 2, body_y, 0])
        red.add(r_ttl, r_pill, tiles, r_score)

        top2 = red.card_box.get_bottom()[1] - GAP - 0.05
        ghost = VGroup(DashedVMobject(RoundedRectangle(corner_radius=0.22, width=CW, height=2.75)
                                      .set_stroke(C_GREEN, 2.4, opacity=0.6), num_dashes=64),
                       B("?", 0.13, C_GREEN).set_opacity(0.55)).move_to([CX, top2 - 2.75 / 2, 0])
        ghost.label = "ghost"
        green = card(2.75, top2, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.88, stroke_w=3.0, label="green_card")
        g_ttl = put_tl(B(">_ BASH ONLY", 0.044, C_GREEN), green)
        g_pill = put_tr(pill("只給 1 個 Shell", C_GREEN, 0.040, C_WHITE, 0.28), green)
        gby = (g_ttl.get_bottom()[1] - 0.25 + green.card_box.get_bottom()[1] + PADY) / 2
        tb, td, tc = term_box(3.3, 1.2, ["$ curl | jq", "  | grep bug"], [IL + 1.65, gby, 0])
        term = VGroup(tb, td, tc)
        score_v = ValueTracker(44.9)
        anchor = B("44.9%", 0.095, C_GREEN).move_to([IR, gby, 0]).get_right() + LEFT * 0.0
        anchor[0] = IR
        g_score = B("?", 0.095, C_GREEN)
        g_score.move_to([IR - 0.9, gby, 0])

        def upd(m):
            m.become(B(f"{score_v.get_value():.1f}%", 0.095, C_GREEN))
            m.move_to([anchor[0] - m.width / 2, gby, 0])
        green.add(g_ttl, g_pill, term, g_score)

        self.add(hdr, ctx, red, ghost)
        cut = stamp("全拿掉", C_RED, 0.062, angle=-8)
        cut[0].set_fill(DARK_BG, 0.85)
        cut.move_to(tiles)
        self.at(A("k1", 0.22), tiles.animate.set_opacity(0).scale(0.9), run_time=0.45, sfx="crunch", gain=0.5)
        red.remove(tiles)
        red.add(cut)
        self.at(A("k1", 0.34), GrowFromCenter(cut), run_time=0.3, sfx="thud", gain=0.5)
        self.at(A("k1", 0.44), ReplacementTransform(ghost, green), run_time=0.5, sfx="pop", gain=0.4)
        self.at(A("k1", 0.62), Indicate(r_score, scale_factor=1.0, color=C_WHITE), run_time=0.45)
        self.at(A("k1", 0.70))                 # 先等到「跳到」再掛 updater，之前一直顯示「?」
        g_score.add_updater(upd)
        self.at(A("k1", 0.70), score_v.animate.set_value(69.4), run_time=0.95, rate_func=rate_functions.ease_out_cubic,
                sfx="ding", gain=0.5)
        g_score.clear_updaters()
        self.at(E("k1", -0.45), green.card_box.animate.set_stroke(C_GREEN, 6), run_time=0.3)
        self.clear(E("k1", -0.08), [hdr, ctx, red, green])

        # ---------- 拍 2（k3–k5）：原本卡在哪 ----------
        h2 = lab(btxt("原本卡在哪？", 0.074, C_AMBER), "h2").move_to([CX, HDR_Y, 0])
        ctop = h2.get_bottom()[1] - GAP - 0.05
        bot = -2.3
        tc_ = card(ctop - bot, ctop, stroke=C_RED, fill=C_RED_BG, fill_op=0.85, label="pain_card")
        p_ttl = put_tl(B("TOOL-ONLY", 0.044, C_RED), tc_)
        p_pill = put_tr(pill("一次只能叫一個函式", C_RED, 0.040), tc_)
        row0 = p_ttl.get_bottom()[1] - 0.4
        chips = [fn_chip(s) for s in ("① list()", "② read()", "③ list()", "④ list()")]
        for i, c in enumerate(chips):
            c.move_to([IL + 1.25, row0 - 0.29 - i * 0.92, 0])
        bx_l, bx_r = IL + 2.5 + 0.45, IR
        ctx_box = RoundedRectangle(corner_radius=0.14, width=bx_r - bx_l, height=chips[0].get_top()[1] - chips[-1].get_bottom()[1] + 0.6)\
            .set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2.2)
        ctx_box.move_to([(bx_l + bx_r) / 2, (chips[0].get_top()[1] + chips[-1].get_bottom()[1]) / 2 - 0.3, 0])
        ctx_lab = B("對話框", 0.042, C_SUB).move_to(ctx_box.get_top() + DOWN * 0.38)
        full_lab = B("對話框 塞爆！", 0.042, C_RED).move_to(ctx_lab)
        packs, py = [], ctx_box.get_bottom()[1] + 0.22
        for i in range(4):
            pk = data_pack(w=ctx_box.width - 0.5, h=0.62)
            pk.move_to([ctx_box.get_x(), py + 0.31 + i * 0.74, 0])
            packs.append(pk)
        trips = pill("來回 4 趟", C_AMBER, 0.042)
        dup = pill("重複叫同一個動作", C_RED, 0.042)
        brow = tc_.card_box.get_bottom()[1] + PADY + trips.height / 2 + 0.05
        trips.move_to([IL + trips.width / 2, brow, 0])
        dup.move_to([IR - dup.width / 2, brow, 0])
        tc_.add(p_ttl, p_pill, ctx_box, ctx_lab)

        self.at(A("k3", 0.0, 0.02), FadeIn(h2), FadeIn(tc_), run_time=0.4, sfx="pop", gain=0.35)

        def call(i, t, run=0.3):
            tc_.add(chips[i])
            self.at(t, FadeIn(chips[i], scale=0.9), run_time=run, sfx="tick", gain=0.4)

        def ret(i, t):
            tc_.add(packs[i])
            self.at(t, FadeIn(packs[i], scale=0.85), run_time=0.4,
                    sfx="slide", gain=0.3)

        call(0, A("k3", 0.62))
        ret(0, A("k4", 0.05))
        call(1, A("k4", 0.32))
        ret(1, A("k4", 0.5))
        call(2, A("k5", 0.0, 0.02), run=0.25)
        ret(2, A("k5", 0.1))
        call(3, A("k5", 0.24), run=0.25)
        ret(3, A("k5", 0.33))
        self.at(A("k5", 0.47), ctx_box.animate.set_stroke(C_RED, 4), Transform(ctx_lab, full_lab), run_time=0.35,
                sfx="buzz", gain=0.35)
        tc_.add(trips)
        self.at(A("k5", 0.6), FadeIn(trips), run_time=0.25, sfx="tick", gain=0.4)
        tc_.add(dup)
        self.at(A("k5", 0.72), *[c[0].animate.set_stroke(C_RED, 3.5) for c in chips[2:]],
                *[c[1].animate.set_color(C_RED) for c in chips[2:]], FadeIn(dup), run_time=0.35, sfx="thud", gain=0.4)
        self.clear(E("k5", 0.0), [h2, tc_])

        # ---------- 拍 3（k6–k7）：Bash 現場寫小程式，在外面篩完 ----------
        h3 = lab(btxt("換成 Bash", 0.074, C_GREEN), "h3").move_to([CX, HDR_Y, 0])
        ctop = h3.get_bottom()[1] - GAP - 0.05
        bc = card(ctop - bot, ctop, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.88, stroke_w=3.0, label="bash_card")
        b_ttl = put_tl(B(">_ BASH", 0.044, C_GREEN), bc)
        b_pill = put_tr(pill("現場寫一段小程式", C_GREEN, 0.040, C_WHITE, 0.28), bc)
        t_top = b_ttl.get_bottom()[1] - 0.4
        tb3, td3, tc3 = term_box(IR - IL, 1.9, ["$ curl $API/issues \\", "  | jq '.[].title' \\", "  | grep -i bug"],
                                 [CX, t_top - 0.95, 0])
        lines = tc3
        frow = tb3.get_bottom()[1] - 0.45
        pile = gray_bricks([IL + 1.32, frow - 0.62, 0], rows=4, cols=6, cw=0.38, ch=0.24, gap=0.07, color="#64748B", op=0.88)
        pile_lab = T("原始資料", 0.040, C_SUB).next_to(pile, DOWN, buff=0.18)
        gate = RoundedRectangle(corner_radius=0.12, width=0.55, height=1.65).set_fill(C_GREEN, 0.25).set_stroke(C_GREEN, 3)\
            .move_to([IL + 3.12, pile.get_y(), 0])
        gate_lab = T("篩選", 0.040, C_GREEN).next_to(gate, DOWN, buff=0.18)
        cbx = RoundedRectangle(corner_radius=0.14, width=IR - (gate.get_right()[0] + 0.45), height=2.05)\
            .set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2.2)
        cbx.move_to([(gate.get_right()[0] + 0.45 + IR) / 2, pile.get_y() - 0.1, 0])
        cbx_lab = B("對話框", 0.042, C_SUB).move_to(cbx.get_top() + DOWN * 0.36)
        ans = VGroup(RoundedRectangle(corner_radius=0.08, width=cbx.width - 0.6, height=0.58).set_fill(C_AMBER, 0.9).set_stroke(width=0),
                     Text("乾淨答案", font=FONT, weight=BOLD, font_size=fs(0.046), color=DARK_BG))
        ans[1].move_to(ans[0])
        ans.move_to([cbx.get_x(), cbx.get_bottom()[1] + 0.3 + 0.29, 0])
        outside = pill("在外面一口氣跑完", C_GREEN, 0.042, C_WHITE, 0.28)
        outside.move_to([IL + outside.width / 2, bc.card_box.get_bottom()[1] + PADY + outside.height / 2 + 0.05, 0])
        bc.add(b_ttl, b_pill, tb3, td3, pile, pile_lab, gate, gate_lab, cbx, cbx_lab)
        gold_idx = [3, 10, 17]
        golds = [pile[i] for i in gold_idx]
        blocked = [b for i, b in enumerate(pile) if i not in gold_idx]

        self.at(A("k6", 0.0, 0.02), FadeIn(h3), FadeIn(bc), run_time=0.4, sfx="pop", gain=0.35)
        for i, fr in enumerate((0.45, 0.72)):
            bc.add(lines[i])
            self.at(A("k6", fr), AddTextLetterByLetter(lines[i]), run_time=0.4, sfx="tick", gain=0.3)
        bc.add(lines[2])
        self.at(A("k7", 0.0, 0.02), AddTextLetterByLetter(lines[2]), run_time=0.4, sfx="tick", gain=0.3)
        self.at(A("k7", 0.14), *[b.animate.set_fill(C_AMBER, 1) for b in golds], run_time=0.25, sfx="tick", gain=0.3)
        out_lab = T("擋在外面", 0.040, C_RED).move_to(pile_lab)
        self.at(A("k7", 0.24), *[b.animate.set_fill(C_RED, 0.22).set_stroke(C_RED, 0.8, opacity=0.4) for b in blocked],
                Transform(pile_lab, out_lab), Indicate(gate, scale_factor=1.0, color=C_GREEN), run_time=0.6,
                sfx="crunch", gain=0.4)
        bc.add(outside)
        self.at(A("k7", 0.42), FadeIn(outside), run_time=0.3, sfx="ding", gain=0.35)
        bc.add(ans)
        self.at(A("k7", 0.70), FadeIn(ans, scale=0.8), run_time=0.45, sfx="pop", gain=0.4)
        self.at(A("k7", 0.9), cbx.animate.set_stroke(C_GREEN, 4), run_time=0.3)
        self.clear(E("k7", 0.0), [h3, bc])

        # ---------- 拍 4（k8）：結果 ----------
        d1 = card(2.75, 4.95, stroke=C_SUB, label="dup_card")
        d_ttl = put_tl(B("重複呼叫", 0.046, C_WHITE), d1)
        rows_y = [d_ttl.get_bottom()[1] - 0.55, d_ttl.get_bottom()[1] - 1.35]
        lab_t = T("Tool-only", 0.042, C_RED)
        lab_b = T("Bash", 0.042, C_GREEN)
        lab_t.move_to([IL + lab_t.width / 2, rows_y[0], 0])
        lab_b.move_to([IL + lab_b.width / 2, rows_y[1], 0])
        bar_l, bar_w = IL + 1.85, 2.9
        bg_t = RoundedRectangle(corner_radius=0.17, width=bar_w, height=0.34).set_fill("#1E293B", 1).set_stroke(width=0)\
            .move_to([bar_l + bar_w / 2, rows_y[0], 0])
        bg_b = bg_t.copy().move_to([bar_l + bar_w / 2, rows_y[1], 0])
        fg_t = RoundedRectangle(corner_radius=0.17, width=bar_w * 0.95, height=0.34).set_fill(C_RED, 0.95).set_stroke(width=0)\
            .move_to([bar_l + bar_w * 0.95 / 2, rows_y[0], 0])
        fg_b = RoundedRectangle(corner_radius=0.17, width=0.34, height=0.34).set_fill(C_GREEN, 0.95).set_stroke(width=0)\
            .move_to([bar_l + 0.17, rows_y[1], 0])
        v_t = B("16.2%", 0.06, C_RED)
        v_b = B("0.3%", 0.06, C_GREEN)
        v_t.move_to([IR - v_t.width / 2, rows_y[0], 0])
        v_b.move_to([IR - v_b.width / 2, rows_y[1], 0])
        d1.add(d_ttl, lab_t, lab_b, bg_t, bg_b)
        d2 = card(2.6, d1.card_box.get_bottom()[1] - GAP - 0.05, stroke=C_AMBER, label="score_card")
        s_ttl = put_tl(B("分數", 0.046, C_WHITE), d2)
        s_sub = put_tr(T("TheAgentCompany・Opus-4.8", 0.038, C_SUB), d2, dy=0.04)
        s_big = btxt("44.9% → 69.4%", 0.085, C_WHITE, {"44.9%": C_RED, "69.4%": C_GREEN, "→": C_SUB})
        s_big.move_to([CX, (s_ttl.get_bottom()[1] + d2.card_box.get_bottom()[1] + PADY) / 2 - 0.05, 0])
        d2.add(s_ttl, s_sub)

        self.at(A("k8", 0.0, 0.02), FadeIn(d1), run_time=0.35, sfx="pop", gain=0.35)
        d1.add(fg_t, v_t)
        self.at(A("k8", 0.2), GrowFromEdge(fg_t, LEFT), Write(v_t), run_time=0.5, sfx="thud", gain=0.4)
        d1.add(fg_b, v_b)
        self.at(A("k8", 0.47), GrowFromEdge(fg_b, LEFT), Write(v_b), run_time=0.45, sfx="ding", gain=0.5)
        self.at(A("k8", 0.66), FadeIn(d2), run_time=0.35, sfx="pop", gain=0.35)
        d2.add(s_big)
        self.at(A("k8", 0.74), Write(s_big), run_time=0.55, sfx="ding", gain=0.45)
        self.clear(E("k8", 0.0), [d1, d2])

        # ---------- 拍 5（k9）：限定條件 Open Loop ----------
        amber_glow = Circle(radius=3.2).set_fill(C_AMBER, 0.07).set_stroke(width=0).move_to([-2.5, 3.5, 0])
        amber_glow.nocheck = True
        h5 = lab(pill("先別急著刪工具", C_AMBER, 0.060, C_AMBER, 0.2), "h5").move_to([CX, HDR_Y, 0])

        def bench(top, name, sub_s, val, ratio, col, stroke, label, lead_s="Bash 領先", h=2.75):
            c = card(h, top, stroke=stroke, fill=CARD_BG, fill_op=0.95, label=label)
            nm = put_tl(B(name, 0.046, C_WHITE), c)
            sb = T(sub_s, 0.040, C_SUB)
            sb.move_to([IL + sb.width / 2, nm.get_bottom()[1] - 0.16 - sb.height / 2, 0])
            ry = c.card_box.get_bottom()[1] + PADY + 0.42
            lead = T(lead_s, 0.040, C_SUB)
            lead.move_to([IL + lead.width / 2, ry, 0])
            v = B(val, 0.075, col)
            unit = T("百分點", 0.038, col)
            vu = VGroup(v, unit).arrange(RIGHT, buff=0.12, aligned_edge=DOWN)
            vu.move_to([IR - vu.width / 2, ry + 0.04, 0])
            bl = lead.get_right()[0] + 0.25
            bw = vu.get_left()[0] - 0.3 - bl
            bgb = RoundedRectangle(corner_radius=0.17, width=bw, height=0.34).set_fill("#1E293B", 1).set_stroke(width=0)\
                .move_to([bl + bw / 2, ry, 0])
            fgb = RoundedRectangle(corner_radius=0.17, width=max(0.34, bw * ratio), height=0.34).set_fill(col, 0.95)\
                .set_stroke(width=0)
            fgb.move_to([bl + fgb.width / 2, ry, 0])
            c.add(nm, sb, lead, bgb)
            return c, fgb, vu

        ea, ea_bar, ea_v = bench(h5.get_bottom()[1] - GAP - 0.05, "TheAgentCompany", "60 個工具・團隊自製", "+24.6", 0.95,
                                 C_GREEN, CARD_STROKE, "benchA", "Bash 平均領先", 3.45)
        # ux 第 2 輪：A 卡不放 +24.6（觀眾心算 69.4−44.9 會對不上），直接沿用前面那組分數
        ea.remove(ea[3], ea[4])
        sc = btxt("44.9% → 69.4%", 0.06, C_WHITE, {"44.9%": C_RED, "69.4%": C_GREEN, "→": C_SUB})
        sc.move_to([IL + sc.width / 2, ea.card_box.get_bottom()[1] + PADY + 0.42, 0])
        ea_bar, ea_v = VGroup(), sc
        own = stamp("自己寫的", C_AMBER, 0.05, angle=-8)
        own[0].set_fill(DARK_BG, 0.85)
        own.move_to([IR - own.width / 2 - 0.15, in_top(ea) - 1.3, 0])   # 「團隊自製」那一行的右側
        ea.add(ea_v)
        eb, eb_bar, eb_v = bench(ea.card_box.get_bottom()[1] - GAP - 0.05, "另一個測驗：APEX-Agents", "改用考場附的 20 個工具", "+6.2", 6.2 / 26,
                                 C_AMBER, C_AMBER, "benchB")

        self.add(amber_glow)
        self.at(A("k9", 0.0, 0.02), FadeIn(amber_glow), FadeIn(h5), FadeIn(ea), run_time=0.4, sfx="thud", gain=0.4)
        ea.add(own)
        self.at(A("k9", 0.3), GrowFromCenter(own), run_time=0.3, sfx="thud", gain=0.5)
        self.at(A("k9", 0.46), FadeIn(eb), run_time=0.4, sfx="slide", gain=0.35)
        eb.add(eb_bar, eb_v)
        self.at(A("k9", 0.72), GrowFromEdge(eb_bar, LEFT), Write(eb_v), run_time=0.5, sfx="ding", gain=0.5)
        self.at(A("k9", 0.92), Indicate(eb_v, scale_factor=1.0, color=C_WHITE), run_time=0.4)
        self.clear(E("k9", 0.0), [amber_glow, h5, ea, eb])

        # ---------- 拍 6（k10）：長片縮圖（＝片尾起始畫面） ----------
        es = end_state()
        self.at(A("k10", 0.0, 0.02), FadeIn(es["hdr"]), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k10", 0.28), FadeIn(es["thumb"]), run_time=0.45, sfx="slide", gain=0.4)
        self.at(A("k10", 0.55), Write(es["ttl"]), run_time=0.45, sfx="ding", gain=0.45)
        self.at(A("k10", 0.80), LaggedStart(*[FadeIn(c) for c in es["chips"]], lag_ratio=0.25), run_time=0.45,
                sfx="tick", gain=0.35)
        self.finish()


class _Outro(ShortScene):
    FADE_TTL = False

    def base(self):
        es = end_state()
        self.add(es["thumb"], es["hdr"], es["ttl"], es["chips"])
        out = [es["chips"]] + ([es["ttl"]] if self.FADE_TTL else [])
        self.at(0.0, *[FadeOut(m) for m in out], run_time=0.16)
        return es


class OutroYT(_Outro):
    SEG = "outro_yt"

    def setup(self):
        super().setup()
        self.cap_y = -1.35          # 字幕上移，左下角留給箭頭

    def construct(self):
        A = self.A
        es = self.base()
        arrow = Arrow(start=np.array([-2.1, -3.4, 0]), end=np.array([-3.55, -4.3, 0]), buff=0, color=C_AMBER,
                      stroke_width=26, max_tip_length_to_length_ratio=0.32, max_stroke_width_to_length_ratio=20, tip_length=0.6)
        arrow.label = "arrow"
        rel = lab(pill("相關影片", C_AMBER, 0.046, C_AMBER, 0.22), "rel")
        rel.move_to([-1.6 + rel.width / 2, -3.05, 0])   # 標籤→箭頭→左下角連成一線
        self.at(A("oy", 0.0, 0.02), GrowArrow(arrow), FadeIn(rel), Indicate(es["play"], scale_factor=1.0, color=C_AMBER),
                run_time=0.45, sfx="pop", gain=0.5)
        d = (arrow.get_end() - arrow.get_start())
        d = d / np.linalg.norm(d) * 0.09
        t = A("oy", 0.0, 0.5)
        end = self.seg["duration"]
        while t + 0.5 < end - 0.05:
            self.at(t, arrow.animate(rate_func=there_and_back).shift(-d), run_time=0.5)
            t += 0.58
        self.finish()


class OutroSocial(_Outro):
    SEG = "outro_social"
    FADE_TTL = True          # 社群版連「完整動畫・7 分鐘」一起讓位給搜尋列

    def construct(self):
        A = self.A
        es = self.base()
        top = es["thumb"].get_bottom()[1] - GAP - 0.05
        bar = RoundedRectangle(corner_radius=0.46, width=CW - 0.2, height=1.0).set_fill("#F8FAFC", 1).set_stroke(C_AMBER, 3)\
            .move_to([CX, top - 0.5, 0])
        mag = VGroup(Circle(radius=0.17).set_stroke("#0F172A", 5), Line(ORIGIN, np.array([0.16, -0.16, 0])).set_stroke("#0F172A", 6)
                     .shift(np.array([0.17, -0.17, 0])))
        mag.move_to([bar.get_left()[0] + PADX + 0.12 + mag.width / 2, bar.get_y(), 0])
        yt = Text("YouTube", font=FONT, weight=BOLD, font_size=fs(0.036), color="#64748B").next_to(mag, RIGHT, buff=0.22)
        q = Text("DataSci Ocean", font=FONT, weight=BOLD, font_size=fs(0.05), color="#0F172A").next_to(mag, RIGHT, buff=0.3)
        logo = ImageMobject(str(LOGO))
        logo.height = 0.46
        logo.move_to([bar.get_right()[0] - PADX - 0.1 - logo.width / 2, bar.get_y(), 0])
        sbar = Group(bar, mag, logo)
        sbar.card_box = bar
        sbar.label = "searchbar"
        com = lab(pill("完整動畫連結 → 留言區", C_AMBER, 0.046, C_AMBER, 0.22), "comment")
        com.move_to([CX, bar.get_bottom()[1] - GAP - 0.05 - com.height / 2, 0])
        self.at(A("os", 0.0, 0.02), FadeIn(sbar), run_time=0.3, sfx="pop", gain=0.45)
        sbar.add(q)
        self.at(A("os", 0.2), AddTextLetterByLetter(q), run_time=0.7, sfx="tick", gain=0.35)
        self.at(A("os", 0.62), FadeIn(com), Indicate(es["play"], scale_factor=1.0, color=C_AMBER), run_time=0.4, sfx="ding", gain=0.5)
        self.at(A("os", 0.9), Indicate(com, scale_factor=1.0, color=C_WHITE), run_time=0.45)
        self.finish()
