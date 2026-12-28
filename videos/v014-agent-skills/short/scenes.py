"""v014 衍生 Short v3（9:16，1080×1920）：Dark Terminal Editorial × Bento，複用 ../world.py 元件庫。

三個場景類別：Main（共用前段 k1–k11）＋ OutroYT（左下角相關影片）＋ OutroSocial（YouTube 搜尋＋留言區）。
主軸：起承轉合完整版「治得好粗心，治不好判斷力」＋ 論文點名 ＋ 4.5% vs 65.7% 原因拆解。

版面紀律：
- 每拍最多 2–3 張主卡片；卡片＝card()：底框＋所有內容包成同一個頂層 VGroup。
- 卡片內距左右 ≥ 0.30、上下 ≥ 0.25；獨立元件之間 ≥ 0.35；換場先 FadeOut 清場，再進下一拍。
- 自動檢查每 7 格（0.23 秒，含轉場中）：① 安全區 ② 任兩個可見頂層物件 bbox 重疊 ③ 間距 < 0.33 ④ 卡片內距。
  結果寫 out/<id>/short/layout-<場景>.txt，必須零違規。
渲染：DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" uv run python videos/v014-agent-skills/short/build.py render -q h
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from world import *  # noqa: E402,F401,F403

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
    return c.card_box.get_top()[1] - PADY - y_off


def put_tl(m, c, dy=0.0):
    return m.move_to([IL + m.width / 2, in_top(c) - m.height / 2 - dy, 0])


def put_tr(m, c, dy=0.0):
    return m.move_to([IR - m.width / 2, in_top(c) - m.height / 2 - dy, 0])


def term_box(w, h, lines, pos, accent=C_SKILL, code_h=None):
    box = RoundedRectangle(corner_radius=0.16, width=w, height=h).set_fill(CARD_BG2, 1).set_stroke(accent, 2.2).move_to(pos)
    dots = VGroup(*[Dot(radius=0.065, color=c) for c in ("#FF5F56", "#FFBD2E", "#27C93F")]).arrange(RIGHT, buff=0.12)\
        .move_to(box.get_corner(UL) + np.array([0.46, -0.24, 0]))
    code = VGroup(*[Text(s, font=MONO, font_size=26, color=accent if i == 0 else C_WHITE) for i, s in enumerate(lines)])\
        .arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    avail_h = h - 0.56 - 0.22
    if code.height > (code_h or avail_h):
        code.scale_to_fit_height(min(code_h or avail_h, avail_h))
    if code.width > w - 0.65:
        code.scale_to_fit_width(w - 0.65)
    code.move_to([box.get_left()[0] + 0.34 + code.width / 2, box.get_bottom()[1] + 0.22 + avail_h / 2, 0])
    return VGroup(box, dots, code)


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


# ---------------- v014 Short v3 專屬 ----------------
HL = {  # 字幕上色
    "Skill": C_SKILL, "SKILL.md": C_SKILL, "Demystifying Agent Skills": C_SKILL,
    "粗心": C_GREEN, "當下判斷": C_RED, "判斷力": C_RED,
    "5.3% → 0.2%": C_GREEN, "幾乎消失": C_GREEN, "7.4% → 3.2%": C_GREEN, "少了一半以上": C_GREEN,
    "8.3%": C_RED, "7.4%": C_RED, "幾乎沒動": C_RED, "12.5%": C_RED, "11.7%": C_RED,
    "528 組": C_AMBER, "三種做法": C_AMBER, "AI 模型": C_AMBER,
    "4.5%": C_KNOW, "補新知識": C_KNOW, "補上 AI 不會的新知識": C_KNOW,
    "超過六成五": C_SKILL, "65.7%": C_SKILL, "把固定步驟釘死": C_SKILL, "「先做什麼、再做什麼」釘死": C_SKILL,
    "治得好粗心": C_GREEN, "治不好判斷力": C_RED, "光靠說明書不夠": C_RED,
    "左下角": C_AMBER, "留言區": C_AMBER, "DataSci Ocean": C_AMBER,
}


def B(s, frac, col=C_WHITE):
    return btxt(s, frac, col)


def long_len():
    d = json.loads((SDIR.parent / "timeline.json").read_text())["duration"]
    m, s = divmod(int(round(d)), 60)
    return f"{m} 分 {s} 秒"


def hdr_of(s, t2c=None, frac=0.056):
    return lab(btxt(s, frac, C_WHITE, t2c or {}, max_w=CW), "hdr").move_to([CX, HDR_Y, 0])


def compare_row(y, title, val_raw, val_skill, col, vmax=13.0):
    """兩條橫條對比（Raw 灰 vs Skill 亮色），固定在 [IL, IR] 內。回傳 (標籤＋數字組, Raw條, Skill條)。"""
    lbl = btxt(title, 0.036, C_WHITE, max_w=3.55)
    lbl.move_to([IL + lbl.width / 2, y + 0.26, 0])
    num = btxt(f"{val_raw}% → {val_skill}%", 0.038, col, max_w=2.75)
    num.move_to([IR - num.width / 2, y + 0.26, 0])
    bw = IW - 1.15
    bx0 = IL + 1.15
    t_raw = btxt("Raw", 0.026, C_SUB)
    t_raw.move_to([IL + t_raw.width / 2, y - 0.12, 0])
    t_sk = btxt("Skill", 0.026, col)
    t_sk.move_to([IL + t_sk.width / 2, y - 0.42, 0])

    rw = max(0.18, bw * (val_raw / vmax))
    sw = max(0.18, bw * (val_skill / vmax))
    bg1 = RoundedRectangle(corner_radius=0.08, width=bw, height=0.20).set_fill("#1E293B", 0.7).set_stroke(width=0)\
        .move_to([bx0 + bw / 2, y - 0.12, 0])
    b1 = RoundedRectangle(corner_radius=0.08, width=rw, height=0.20).set_fill(GREY, 0.85).set_stroke(width=0)\
        .move_to([bx0 + rw / 2, y - 0.12, 0])
    bg2 = RoundedRectangle(corner_radius=0.08, width=bw, height=0.20).set_fill("#1E293B", 0.7).set_stroke(width=0)\
        .move_to([bx0 + bw / 2, y - 0.42, 0])
    b2 = RoundedRectangle(corner_radius=0.08, width=sw, height=0.20).set_fill(col, 0.95).set_stroke(width=0)\
        .move_to([bx0 + sw / 2, y - 0.42, 0])
    b1.pass_ok = b2.pass_ok = bg1.pass_ok = bg2.pass_ok = True
    head = lab(VGroup(lbl, num, t_raw, t_sk, bg1, bg2), f"row_{title}")
    return head, b1, b2


def end_state():
    """Main 最後一格＝兩個片尾的第一格：長片縮圖＋完整版看點＋片長。"""
    hdr = lab(btxt("Demystifying Agent Skills 完整拆解", 0.048, C_WHITE, {"完整拆解": C_AMBER, "Demystifying Agent Skills": C_SKILL}, max_w=CW).move_to([CX, HDR_Y, 0]), "end_hdr")
    img = ImageMobject(str(THUMB)).set_resampling_algorithm(RESAMPLING_ALGORITHMS["bicubic"])
    img.width = 3.25
    img.move_to([CX, hdr.get_bottom()[1] - GAP - 0.11 - img.height / 2, 0])
    frame = RoundedRectangle(corner_radius=0.12, width=img.width + 0.12, height=img.height + 0.12)\
        .set_fill(opacity=0).set_stroke(C_AMBER, 3.2).move_to(img)
    thumb = lab(Group(img, frame), "thumb")
    chips = VGroup(pill_badge("① 該拿成功還是失敗案例寫？", C_GREEN, .22, 0.042, C_WHITE),
                   pill_badge("② 塞到 100 個 Skill 會怎樣？", C_RED, .22, 0.042, C_WHITE),
                   pill_badge("③ 到底有沒有贏過什麼都不給？", C_SKILL, .22, 0.042, C_WHITE)).arrange(DOWN, buff=0.34, aligned_edge=LEFT)
    if chips.width > CW - 0.2:
        chips.scale_to_fit_width(CW - 0.2)
    chips.move_to([CX, frame.get_bottom()[1] - GAP - 0.02 - chips.height / 2, 0])
    chips.label = "end_chips"
    ttl = btxt(f"▶ 完整動畫・{long_len()}", 0.050, C_AMBER, max_w=CW)
    ttl.move_to([CX, chips.get_bottom()[1] - GAP - 0.05 - ttl.height / 2, 0])
    ttl.label = "end_ttl"
    return dict(hdr=hdr, thumb=thumb, play=frame, ttl=ttl, chips=chips)


# ================= Main：共用前段（k1–k11） =================
class Main(ShortScene):
    SEG = "main"

    def construct(self):
        A, E = self.A, self.E
        lxx, rxx = CX - 1.75, CX + 1.75

        # ---------- 拍 1（k1）：第 0 幀完整構圖（SKILL.md 鉤子＋反差預告，垂直居中平衡） ----------
        h1 = hdr_of("寫 SKILL.md，AI 就不會犯錯？", {"SKILL.md": C_SKILL, "不會犯錯": C_AMBER}, 0.052)
        ctop = h1.get_bottom()[1] - GAP - 0.08
        c1 = card(6.2, ctop, label="hook_card")
        doc = lab(skill_doc(P(0, 0), 0.82, 4), "doc")
        p_good = lab(pill_badge("✓  治得好粗心｜環境錯 5.3% → 0.2%", C_GREEN, .22, 0.042, C_GREEN), "p_good")
        if p_good.width > IW - 0.45:
            p_good.scale_to_fit_width(IW - 0.45)
        p_bad = lab(pill_badge("✗  治不好判斷力｜演算法錯 8.3% → 7.4%", C_RED, .22, 0.042, C_RED), "p_bad")
        if p_bad.width > IW - 0.45:
            p_bad.scale_to_fit_width(IW - 0.45)
        sub_h = lab(btxt("實測對比：不給 Skill vs 給 SKILL.md 錯誤率", 0.032, C_SUB, max_w=IW), "sub_h")
        VGroup(doc, p_good, p_bad, sub_h).arrange(DOWN, buff=0.40).move_to(c1.card_box)
        c1.add(doc, p_good, p_bad, sub_h)
        self.add(h1, c1)
        self.at(A("k1", 0.06), Indicate(doc, scale_factor=1.06, color=C_SKILL), run_time=0.55)
        self.at(A("k1", 0.45), Indicate(p_good, scale_factor=1.06, color=C_GREEN), run_time=0.55, sfx="ding", gain=0.40)
        self.at(A("k1", 0.72), Indicate(p_bad, scale_factor=1.06, color=C_RED), run_time=0.55, sfx="thud", gain=0.42)
        self.clear(E("k1", 0.10), [h1, c1], run=0.18)

        # ---------- 拍 2（k2）：點名論文《Demystifying Agent Skills》＋終端機實測 ----------
        h2 = hdr_of("論文實測拆解", {"實測拆解": C_AMBER}, 0.056)
        c2 = card(6.2, ctop, label="paper_card", stroke=C_SKILL)
        yt2, yb2 = c2.card_box.get_top()[1], c2.card_box.get_bottom()[1]
        tag_p = lab(pill_badge("RESEARCH PAPER", C_SKILL, .18, 0.034, C_SKILL), "tag_p")
        tag_p.move_to([CX, yt2 - PADY - 0.14 - tag_p.height / 2, 0])
        ptitle = lab(VGroup(btxt("Demystifying", 0.064, C_WHITE), btxt("Agent Skills", 0.064, C_SKILL)).arrange(DOWN, buff=0.12), "ptitle")
        ptitle.move_to([CX, tag_p.get_bottom()[1] - 0.30 - ptitle.height / 2, 0])
        tbox = lab(term_box(IW - 0.2, 2.05, [
            "$ eval --bench terminal-tasks",
            "> compare: Raw vs SKILL.md",
            "> paired runs: 528"
        ], [CX, ptitle.get_bottom()[1] - 0.38 - 1.025, 0], accent=C_SKILL), "tbox")
        scope = lab(pill_badge("終端機與工具操作任務實測", C_AMBER, .20, 0.042, C_AMBER), "scope")
        if scope.width > IW:
            scope.scale_to_fit_width(IW)
        scope.move_to([CX, yb2 + PADY + 0.16 + scope.height / 2, 0])
        c2.add(tag_p, ptitle)
        self.at(A("k2", 0.0, 0.02), FadeIn(h2), FadeIn(c2), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k2", 0.32))
        c2.add(tbox)
        self.at(A("k2", 0.32), FadeIn(tbox, scale=1.04), run_time=0.45, sfx="click", gain=0.35)
        self.at(A("k2", 0.65))
        c2.add(scope)
        self.at(A("k2", 0.65), FadeIn(scope, scale=1.06), run_time=0.40, sfx="ding", gain=0.40)
        self.clear(E("k2", 0.12), [h2, c2], run=0.18)

        # ---------- 拍 3（k3–k5）：實驗對照（Raw vs Skill）＋兩種完全不同的錯 ----------
        h3 = hdr_of("失敗紀錄裡的兩種錯", {"兩種錯": C_AMBER}, 0.056)
        c_exp = card(1.55, ctop, label="exp_card", stroke=CARD_STROKE)
        p_raw = lab(pill_badge("什麼都不給 (Raw)", GREY, .24, 0.038, C_WHITE), "p_raw")
        p_vs = lab(btxt("VS", 0.044, C_AMBER), "p_vs")
        p_sk = lab(pill_badge("給 SKILL.md", C_SKILL, .24, 0.038, C_WHITE), "p_sk")
        exp_row = lab(VGroup(p_raw, p_vs, p_sk).arrange(RIGHT, buff=0.24), "exp_row")
        if exp_row.width > IW:
            exp_row.scale_to_fit_width(IW)
        exp_row.move_to(c_exp.card_box)
        c_exp.add(exp_row)

        c_slip = card(2.25, c_exp.card_box.get_bottom()[1] - GAP, label="slip_card", stroke=C_GREEN)
        s_ttl = lab(put_tl(btxt("① 粗心失誤", 0.048, C_GREEN), c_slip, 0.06), "s_ttl")
        s_sub = lab(put_tr(btxt("像清單漏打勾", 0.036, C_SUB), c_slip, 0.10), "s_sub")
        s_p1 = pill_badge("✓ 環境沒裝好", C_GREEN, .18, 0.038, C_WHITE)
        s_p2 = pill_badge("✓ 輸出漏欄位", C_GREEN, .18, 0.038, C_WHITE)
        s_row = lab(VGroup(s_p1, s_p2).arrange(RIGHT, buff=0.35), "s_row")
        if s_row.width > IW - 0.40:
            s_row.scale_to_fit_width(IW - 0.40)
        s_row.move_to([CX, c_slip.card_box.get_bottom()[1] + PADY + 0.18 + s_row.height / 2, 0])
        c_slip.add(s_ttl, s_sub, s_row)

        c_jud = card(2.25, c_slip.card_box.get_bottom()[1] - GAP, label="judge_card", stroke=C_RED)
        j_ttl = lab(put_tl(btxt("② 當下判斷", 0.048, C_RED), c_jud, 0.06), "j_ttl")
        j_sub = lab(put_tr(btxt("臨場選錯路", 0.036, C_SUB), c_jud, 0.10), "j_sub")
        j_p1 = pill_badge("? 演算法邏輯對不對", C_RED, .18, 0.036, C_WHITE)
        j_p2 = pill_badge("? 測試夠不夠嚴格", C_RED, .18, 0.036, C_WHITE)
        j_row = lab(VGroup(j_p1, j_p2).arrange(RIGHT, buff=0.28), "j_row")
        if j_row.width > IW - 0.40:
            j_row.scale_to_fit_width(IW - 0.40)
        j_row.move_to([CX, c_jud.card_box.get_bottom()[1] + PADY + 0.18 + j_row.height / 2, 0])
        c_jud.add(j_ttl, j_sub, j_row)

        self.at(A("k3", 0.0, 0.02), FadeIn(h3), FadeIn(c_exp), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k3", 0.45), Indicate(p_vs, scale_factor=1.2, color=C_AMBER), run_time=0.45, sfx="click", gain=0.35)
        self.at(A("k4", 0.0, 0.02), FadeIn(c_slip, shift=UP * 0.15), run_time=0.40, sfx="pop", gain=0.38)
        self.at(A("k4", 0.55), Indicate(s_row, scale_factor=1.05, color=C_GREEN), run_time=0.45, sfx="click", gain=0.35)
        self.at(A("k5", 0.0, 0.02), FadeIn(c_jud, shift=UP * 0.15), run_time=0.40, sfx="pop", gain=0.38)
        self.at(A("k5", 0.50), Indicate(j_row, scale_factor=1.05, color=C_RED), run_time=0.45, sfx="thud", gain=0.40)
        self.clear(E("k5", 0.12), [h3, c_exp, c_slip, c_jud], run=0.18)

        # ---------- 拍 4（k6–k8）：強烈反差數據（粗心大幅下降 vs 判斷幾乎沒動） ----------
        h4 = hdr_of("加上 Skill 後的強烈反差", {"強烈反差": C_AMBER}, 0.054)
        c_good = card(3.25, ctop, label="good_card", stroke=C_GREEN)
        gt = lab(put_tl(btxt("粗心失誤", 0.044, C_GREEN), c_good, 0.04), "gt")
        gb = lab(put_tr(pill_badge("大幅下降", C_GREEN, .22, 0.032, C_GREEN), c_good, 0.01), "gb")
        gt.set_y(gb.get_y())
        c_good.add(gt, gb)
        gtop = c_good.card_box.get_top()[1]
        g1_h, g1_r, g1_s = compare_row(gtop - 1.38, "環境沒弄好", 5.3, 0.2, C_GREEN)
        g2_h, g2_r, g2_s = compare_row(gtop - 2.46, "輸出格式不符", 7.4, 3.2, C_GREEN)

        c_bad = card(3.25, c_good.card_box.get_bottom()[1] - GAP, label="bad_card", stroke=C_RED)
        bt = lab(put_tl(btxt("當下判斷", 0.044, C_RED), c_bad, 0.04), "bt")
        bb = lab(put_tr(pill_badge("幾乎沒動", C_RED, .22, 0.032, C_RED), c_bad, 0.01), "bb")
        bt.set_y(bb.get_y())
        c_bad.add(bt, bb)
        btop = c_bad.card_box.get_top()[1]
        b1_h, b1_r, b1_s = compare_row(btop - 1.38, "演算法邏輯寫錯", 8.3, 7.4, C_RED)
        b2_h, b2_r, b2_s = compare_row(btop - 2.46, "有驗證仍沒實際跑", 12.5, 11.7, C_RED)

        self.at(A("k6", 0.0, 0.02), FadeIn(h4), FadeIn(c_good), run_time=0.32, sfx="pop", gain=0.35)
        c_good.add(g1_h, g1_r, g1_s)
        self.at(A("k6", 0.14), FadeIn(g1_h), GrowFromEdge(g1_r, LEFT), GrowFromEdge(g1_s, LEFT), run_time=0.55, sfx="ding", gain=0.40)
        self.at(A("k6", 0.56))
        c_good.add(g2_h, g2_r, g2_s)
        self.at(A("k6", 0.56), FadeIn(g2_h), GrowFromEdge(g2_r, LEFT), GrowFromEdge(g2_s, LEFT), run_time=0.55, sfx="ding", gain=0.40)

        self.at(A("k7", 0.0, 0.02), FadeIn(c_bad, shift=UP * 0.12), run_time=0.32, sfx="pop", gain=0.38)
        c_bad.add(b1_h, b1_r, b1_s)
        self.at(A("k7", 0.25), FadeIn(b1_h), GrowFromEdge(b1_r, LEFT), GrowFromEdge(b1_s, LEFT), run_time=0.55, sfx="thud", gain=0.45)

        self.at(A("k8", 0.28))
        c_bad.add(b2_h, b2_r, b2_s)
        self.at(A("k8", 0.28), FadeIn(b2_h), GrowFromEdge(b2_r, LEFT), GrowFromEdge(b2_s, LEFT), run_time=0.60, sfx="thud", gain=0.45)
        self.clear(E("k8", 0.14), [h4, c_good, c_bad], run=0.18)

        # ---------- 拍 5a（k9a）：背景鋪陳——528 組同題三種做法 → AI 模型逐組判讀 ----------
        h5a = hdr_of("為什麼會這樣？", {"為什麼": C_AMBER}, 0.056)
        c5a = card(6.2, ctop, label="judge_setup_card", stroke=C_AMBER)
        r_ttl = btxt("同一道題目・三種做法", 0.044, C_WHITE, max_w=IW)
        r_p1 = pill_badge("Raw", GREY, .20, 0.036, C_WHITE)
        r_p2 = pill_badge("Workflow", C_SUB, .20, 0.036, C_WHITE)
        r_p3 = pill_badge("Skill", C_SKILL, .20, 0.036, C_WHITE)
        r_pills = VGroup(r_p1, r_p2, r_p3).arrange(RIGHT, buff=0.22)
        if r_pills.width > IW - 0.1:
            r_pills.scale_to_fit_width(IW - 0.1)
        grp_runs = lab(VGroup(r_ttl, r_pills).arrange(DOWN, buff=0.22), "grp_runs")

        badge_528 = lab(pill_badge("湊成一組 × 528 組", C_AMBER, .24, 0.044, C_AMBER), "badge_528")
        arr_down = lab(btxt("↓", 0.056, C_AMBER), "arr_down")

        j_box = RoundedRectangle(corner_radius=0.18, width=IW - 0.16, height=1.55)\
            .set_fill(CARD_BG2, 0.95).set_stroke(C_SKILL, 2.2)
        j_t1 = btxt("AI 模型逐組判讀", 0.046, C_SKILL, max_w=IW - 0.6)
        j_t2 = btxt("判斷 Skill 到底幫了什麼忙？", 0.038, C_WHITE, max_w=IW - 0.6)
        j_txt = VGroup(j_t1, j_t2).arrange(DOWN, buff=0.16).move_to(j_box)
        grp_judge = lab(VGroup(j_box, j_txt), "grp_judge")

        note_a = lab(btxt("Codex (GPT-5.3-Codex)・LLM 輔助標註", 0.028, C_SUB, max_w=IW), "note_a")
        VGroup(grp_runs, badge_528, arr_down, grp_judge, note_a).arrange(DOWN, buff=0.26).move_to(c5a.card_box)

        c5a.add(grp_runs, note_a)
        self.at(A("k9a", 0.0, 0.02), FadeIn(h5a), FadeIn(c5a), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k9a", 0.34))
        c5a.add(badge_528)
        self.at(A("k9a", 0.34), FadeIn(badge_528, scale=1.08), run_time=0.40, sfx="click", gain=0.38)
        self.at(A("k9a", 0.62))
        c5a.add(arr_down, grp_judge)
        self.at(A("k9a", 0.62), FadeIn(arr_down), FadeIn(grp_judge, shift=DOWN * 0.12), run_time=0.45, sfx="ding", gain=0.40)
        self.clear(E("k9a", 0.14), [h5a, c5a], run=0.18)

        # ---------- 拍 5b（k9b）：揭曉數字——4.5% 補上新知識 vs 65.7% 釘死固定步驟 ----------
        h5b = hdr_of("528 組判讀結果", {"528 組": C_AMBER}, 0.056)
        c5b = card(6.6, ctop, label="tower_card")
        note = lab(btxt("528 組配對・Codex (GPT-5.3-Codex)・LLM 輔助標註", 0.028, C_SUB, max_w=IW), "note")
        note.move_to([CX, c5b.card_box.get_bottom()[1] + PADY + 0.12 + note.height / 2, 0])
        base = note.get_top()[1] + 0.88
        tall = lab(tower(P(rxx, base), 65.7, C_SKILL, 3.0, 2.3, unit=4), "tall")
        low = lab(tower(P(lxx, base), 4.5, C_KNOW, 3.0, 2.3, unit=1.5), "low")
        nb = lab(btxt("65.7%", 0.072, C_SKILL).move_to([rxx, tall.get_top()[1] + 0.45, 0]), "nb")
        na = lab(btxt("4.5%", 0.080, C_KNOW).move_to([lxx, low.get_top()[1] + 0.48, 0]), "na")
        la = lab(B("補上新知識", 0.044).move_to([lxx, base - 0.42, 0]), "la")
        lb = lab(B("釘死固定步驟", 0.042).move_to([rxx, base - 0.42, 0]), "lb")
        c5b.add(low, na, la, note)
        self.at(A("k9b", 0.0, 0.02), FadeIn(h5b), FadeIn(c5b), run_time=0.35, sfx="pop", gain=0.35)
        self.at(A("k9b", 0.28), Indicate(na, scale_factor=1.15, color=C_KNOW), run_time=0.45, sfx="thud", gain=0.40)
        self.at(A("k9b", 0.48))
        c5b.add(tall, nb, lb)
        self.at(A("k9b", 0.48), GrowFromEdge(tall, DOWN), FadeIn(nb, scale=1.12), FadeIn(lb), run_time=0.65, sfx="ding", gain=0.45)
        self.clear(E("k9b", 0.14), [h5b, c5b], run=0.18)

        # ---------- 拍 6（k10）：一句帶走總結卡 ----------
        h6 = hdr_of("一句話看懂 Skill 的邊界", {"邊界": C_AMBER}, 0.054)
        c_ok = card(2.85, ctop, label="ok_card", stroke=C_GREEN)
        ok_b = lab(pill_badge("✓  治得好粗心", C_GREEN, .24, 0.054, C_GREEN), "ok_b")
        ok_b.move_to([CX, c_ok.card_box.get_top()[1] - PADY - 0.30 - ok_b.height / 2, 0])
        ok_t = lab(btxt("把固定步驟寫死，很有用", 0.044, C_WHITE, max_w=IW), "ok_t")
        ok_t.move_to([CX, c_ok.card_box.get_bottom()[1] + PADY + 0.32 + ok_t.height / 2, 0])
        c_ok.add(ok_b, ok_t)

        c_no = card(2.85, c_ok.card_box.get_bottom()[1] - GAP, label="no_card", stroke=C_RED)
        no_b = lab(pill_badge("✗  治不好判斷力", C_RED, .24, 0.054, C_RED), "no_b")
        no_b.move_to([CX, c_no.card_box.get_top()[1] - PADY - 0.30 - no_b.height / 2, 0])
        no_t = lab(btxt("判斷對不對，光靠說明書不夠", 0.044, C_WHITE, max_w=IW), "no_t")
        no_t.move_to([CX, c_no.card_box.get_bottom()[1] + PADY + 0.32 + no_t.height / 2, 0])
        c_no.add(no_b, no_t)

        self.at(A("k10", 0.0, 0.02), FadeIn(h6), FadeIn(c_ok, shift=UP * 0.12), run_time=0.40, sfx="ding", gain=0.42)
        self.at(A("k10", 0.45), FadeIn(c_no, shift=UP * 0.12), run_time=0.40, sfx="thud", gain=0.45)
        self.clear(E("k10", 0.12), [h6, c_ok, c_no], run=0.18)

        # ---------- 拍 7（k11）：收成長片縮圖（＝片尾起始畫面） ----------
        es = end_state()
        self.at(A("k11", 0.0, 0.02), FadeIn(es["hdr"]), FadeIn(es["thumb"]), run_time=0.30, sfx="pop", gain=0.35)
        self.at(A("k11", 0.25), LaggedStart(*[FadeIn(c) for c in es["chips"]], lag_ratio=0.5), run_time=1.35, sfx="tick", gain=0.35)
        self.at(A("k11", 0.80), FadeIn(es["ttl"]), run_time=0.35, sfx="ding", gain=0.45)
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
        arr = Arrow(start=np.array([-3.0, ry, 0]), end=np.array([-3.85, -4.2, 0]), buff=0, color=C_AMBER,
                    stroke_width=26, max_tip_length_to_length_ratio=0.32, max_stroke_width_to_length_ratio=20, tip_length=0.6)
        arr.label = "arrow"
        rel = lab(pill_badge("相關影片", C_AMBER, .22, 0.046, C_AMBER), "rel")
        rel.move_to([-2.55 + rel.width / 2, ry, 0])
        self.at(A("oy", 0.0, 0.17), GrowArrow(arr), FadeIn(rel), Indicate(es["play"], scale_factor=1.0, color=C_AMBER),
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
        bar = RoundedRectangle(corner_radius=0.45, width=CW - 0.2, height=0.9).set_fill("#F8FAFC", 1).set_stroke(C_AMBER, 3)\
            .move_to([CX, top - 0.45, 0])
        mag = VGroup(Circle(radius=0.17).set_stroke("#0F172A", 5), Line(ORIGIN, np.array([0.16, -0.16, 0])).set_stroke("#0F172A", 6)
                     .shift(np.array([0.17, -0.17, 0]))).scale(0.8)
        mag.move_to([bar.get_left()[0] + PADX + 0.12 + mag.width / 2, bar.get_y(), 0])
        q = Text("DataSci Ocean", font=FONT, weight=BOLD, font_size=fs(0.046), color="#0F172A").next_to(mag, RIGHT, buff=0.3)
        mag.nocheck = True
        sbar = Group(bar, mag)
        sbar.card_box = bar
        sbar.label = "searchbar"
        com = lab(pill_badge("完整動畫連結 → 留言區", C_AMBER, .22, 0.040, C_AMBER), "comment")
        com.move_to([CX, bar.get_bottom()[1] - 0.34 - com.height / 2, 0])
        self.at(A("os", 0.0, 0.17), GrowFromCenter(sbar), run_time=0.3, sfx="pop", gain=0.45)
        sbar.add(q)
        self.at(A("os", 0.2), AddTextLetterByLetter(q), run_time=0.7, sfx="tick", gain=0.35)
        self.at(A("os", 0.62), FadeIn(com), Indicate(es["play"], scale_factor=1.0, color=C_AMBER), run_time=0.4, sfx="ding", gain=0.5)
        self.at(A("os", 0.9), Indicate(com, scale_factor=1.0, color=C_WHITE), run_time=0.45)
        self.finish()
