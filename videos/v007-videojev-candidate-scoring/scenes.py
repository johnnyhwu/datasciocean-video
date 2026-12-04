"""v007 動畫：Dark Terminal Bento 獨立章節舞臺，直接把分鏡（board.py）的每一拍接成動作。

做法（分鏡審過的版面就是動畫的關鍵影格）：
- 每一句旁白開頭（A(句, 0.04)），把畫面從「上一句的分鏡格」演進到「這一句的分鏡格」：
  完全沒變的物件留著不動；同一位置、同類的物件用 ReplacementTransform 變過去（長條長高、指針轉、圓餅變灰、旋鈕 0→−8）；
  新物件依序進場（LaggedStart）；功成身退的淡出。
- 機制點另外補實體動作（MOTIONS）：掃描光掃過序列、剪刀剪指針、水流倒進桶子、膠卷開進快取車庫、碼表轉動等，
  都錨在對應那一句。
- 長句中段補一個對應那句主角的強調（Indicate 保留原色），避免 ≥ 4 秒靜止。
鏡頭一律 CAM = (UP*0.95, 14.0)（kit.view 會減 MIDY）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from board import *  # noqa: E402,F401,F403
from board import BUILDERS, CAM  # noqa: E402

_Indicate = Indicate


class Indicate(_Indicate):  # noqa: F811
    """保留原色、只放大再回來（預設 Indicate 會閃黃色，不在配色裡）。"""

    def __init__(self, mobject, scale_factor=1.10, color=None, **kw):
        self._keep = color is None
        super().__init__(mobject, scale_factor=scale_factor, color=color or YELLOW, **kw)

    def create_target(self):
        if not self._keep:
            return super().create_target()
        return self.mobject.copy().scale(self.scale_factor)


def _fam(m):
    return [x for x in m.get_family() if x.has_points()] or [m]


def sig(m):
    """物件外觀指紋：點座標＋每個子物件的填色、描邊、不透明度。完全一樣才算「沒變」。"""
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
    if isinstance(a, Text) and a.text != b.text and len(a.text) > 4:
        return False
    da = np.linalg.norm(a.get_center() - b.get_center())
    wa, wb = max(a.width, .05), max(b.width, .05)
    ha, hb = max(a.height, .05), max(b.height, .05)
    size_ok = .4 < wa / wb < 2.5 and .4 < ha / hb < 2.5
    ta, tb = _texts(a), _texts(b)
    text_ok = (not ta and not tb) or bool(set(ta) & set(tb)) or (len(ta) == len(tb) == 1 and len(ta[0]) <= 4)
    return da < 0.9 and size_ok and text_ok


def _hide(m):
    m = m.copy()
    for x in m.get_family():
        x.set_fill(opacity=0).set_stroke(opacity=0)
    return m


class Morph(Animation):
    """同一張卡（同一組）換內容：組內逐件比對——外觀完全一樣的不動、同位置同類的變形、新的原地淡入、拿掉的淡出，
    最後換成新的那一組。卡片底框和內容包在同一個 VGroup 之後（v007 版面規範）才需要；
    ReplacementTransform 會照索引硬配，新加的字會從別的子物件「長」出來。"""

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


def _enter(m, big=False):
    if isinstance(m, Text) or (isinstance(m, VGroup) and len(m) and all(isinstance(x, Text) for x in m)):
        return FadeIn(m, shift=UP * .15)
    if big:
        return FadeIn(m, scale=.92)
    return FadeIn(m, shift=UP * .12, scale=.96)


# 機制點的實體動作：sid → fn(scene, mobs) 回傳 [(比例, [動畫], run_time, sfx)]
def _find(mobs, cls):
    out = []
    for m in mobs:
        out += [x for x in m.get_family() if isinstance(x, cls)]
    return out


def m_scan(sc, mobs):
    """s5：一道掃描光從序列左端掃到右端，只掃一次。"""
    # 錨在序列列的框上：高度＝框高減上下內距，只在框裡左右移動（v007 第 2 輪成片審：原本凸出框外、沒對齊）
    rows = [m for m in _find(mobs, RoundedRectangle) if m.width > 8]
    row = max(rows, key=lambda r: r.width) if rows else None
    cy, h = (row.get_center()[1], row.height - 0.16) if row else (.75, 1.0)
    x0, x1 = (row.get_left()[0] + 0.25, row.get_right()[0] - 0.25) if row else (-6.0, 5.75)
    bar = Rectangle(width=.22, height=h).set_fill(C_GREEN, .40).set_stroke(width=0).move_to(np.array([x0, cy, 0]))
    bar.transient = True
    bar.overlap_ok = True   # 一道掃描光，刻意掃過序列（同畫面唯一一個 overlap_ok）
    sc.add(bar)
    return [(0.10, [bar.animate.move_to(np.array([x1, cy, 0]))], 2.2, "whoosh"), (0.75, [FadeOut(bar)], .3, None)]


def m_flash_lines(sc, mobs, col=C_GREEN):
    arcs = [x for x in _find(mobs, ArcBetweenPoints)]
    if not arcs:
        return []
    return [(0.35, [LaggedStart(*[ShowPassingFlash(a.copy().set_stroke(col, 5), time_width=.5) for a in arcs], lag_ratio=.12)], 1.6, None)]


def m_cut(sc, mobs):
    """s10：剪刀沿虛線剪過去，三根長短不一的指針虛線以上的部分掉下去，剪完三根一樣長（＝長度 1）。
    v007 成片審（兩輪都有人點）：原本剪完三根還是不一樣長，和旁白「剪成一樣長」對不上。"""
    lines = [m for m in mobs if isinstance(m, VGroup) and _find([m], DashedLine)]
    if not lines:
        return []
    g = lines[0]
    cut, sc_ = g[3], g[4]
    cy = cut.get_center()[1]
    shrink, pieces = [], []
    for nd in list(g[:3]):
        st, en = nd.get_start(), nd.get_end()
        if en[1] <= cy + .05:
            continue
        piece = Line(np.array([st[0], cy, 0]), en).set_stroke(C_GREEN, 9, 0.9)
        piece.transient = True
        piece.nocheck = True
        sc.add(piece)
        pieces.append(piece)
        shrink.append(Transform(nd, needle(st, PI / 2, cy - st[1], C_GREEN, 9)))
    return [(0.22, [sc_.animate.shift(LEFT * 2.3)], 1.0, "scratch"),
            (0.45, shrink + [FadeOut(p_, shift=DOWN * .7) for p_ in pieces], .8, None)]


def m_stopwatch(sc, mobs):
    w = _find(mobs, AnnularSector)
    if not w:
        return []
    return [(0.3, [Rotate(w[0], angle=-PI * .9, about_point=w[0].arc_center if hasattr(w[0], "arc_center") else w[0].get_center())], 1.6, None)]


def m_train(sc, mobs, d=RIGHT * .8):
    """t17／t19：題目車廂往前開（只位移、會回到分鏡位置）。"""
    cars = [m for m in mobs if isinstance(m, VGroup) and len(m) >= 3 and m.width > 2 and m.get_center()[1] < 1.2 and _find([m], RoundedRectangle)]
    if not cars:
        return []
    c = cars[-1]
    return [(0.2, [c.animate(rate_func=there_and_back).shift(d)], 1.4, None)]


def m_pulse(sc, mobs):
    return [(0.55, [Indicate(mobs[-1], scale_factor=1.06)], .6, None)]


MOTIONS = {
    "s5": m_scan,
    "s10": m_cut,
    "i18": lambda sc, ms: m_flash_lines(sc, ms, C_GREEN),
    "i18b": lambda sc, ms: m_flash_lines(sc, ms, C_BLUE),
    "p10": m_stopwatch,
    "h2": m_stopwatch,
    "t17": m_train,
    "t19": m_train,
}

# 轉折點音效（只放在真正的轉折；Agent 聽不到，審查包註明沒經人耳）
SFX = {
    "h4": ("thud", .4), "h6": ("ding", .45), "h7": ("pop", .4), "p12": ("thud", .4), "p15": ("ding", .45),
    "s7": ("pop", .35), "s12": ("ding", .4), "s15": ("chime", .45),
    "r13": ("knob", .45), "r14": ("thud", .4), "r18": ("pop", .4), "r19": ("ding", .4),
    "i3": ("pop", .35), "i14": ("thud", .4), "i17": ("ding", .4), "i19": ("chime", .45),
    "t6": ("pop", .4), "t8": ("thud", .45), "t9": ("ding", .4), "t13": ("ding", .4), "t21": ("thud", .4),
    "z1": ("ding", .4), "z2": ("ding", .4), "z5": ("ding", .4),
}


MAIN_Y = CAM[0][1]          # 主畫面中心（世界座標）
TOP_LIM, BOT_LIM = 2.95, -2.1


def recenter(mobs):
    """把這一拍的內容（不含背景與左上章節徽章）垂直置中到主畫面中心；
    限制在徽章下方、字幕區上方。分鏡只排了位置，前幾拍內容少時會偏上（kit 平衡檢查容許 14%）。"""
    if any(getattr(m, "fixed_layout", False) for m in mobs):
        return                      # 這場自己排好垂直位置（sc01）
    body = [m for m in mobs if not getattr(m, "nocheck", False) and m.get_center()[1] < 3.0]
    if not body:
        return
    top = max(m.get_top()[1] for m in body)
    bot = min(m.get_bottom()[1] for m in body)
    # kit 的平衡檢查把左上徽章也算進內容範圍：整體（徽章頂～內容底）的中心要落在主畫面中心
    badge = [m for m in mobs if not getattr(m, "nocheck", False) and m.get_center()[1] >= 3.0]
    tb = max([m.get_top()[1] for m in badge], default=top)
    dy = (2 * MAIN_Y - tb - bot) if top < tb else (MAIN_Y - (top + bot) / 2)
    dy = max(min(dy, TOP_LIM - top), BOT_LIM - bot)
    if abs(dy) > .05:
        for m in body:
            m.shift(UP * dy)


class BoardScene(Timed):
    BG = "flat"
    PLUMB_LAST = False

    def setup(self):
        super().setup()
        self.camera.background_color = DARK_BG

    def construct(self):
        A = self.A
        self.cam_set(*CAM)
        fn = BUILDERS[self.SID]
        sents = self.sc["sentences"]
        cur = []
        prev = []
        if self.idx > 0:
            # 接縫：先擺上一場的最後一格（同一份 builder），第一句開始時交叉淡化成這一場的舞臺
            ps = TL_["scenes"][self.idx - 1]
            prev = BUILDERS[ps["id"]](len(ps["sentences"]) - 1)
            recenter(prev[1:])
            for m in prev:
                m.nocheck = True
        for k, s in enumerate(sents):
            sid = s["id"]
            new = fn(k)
            recenter(new[1:])
            if k == 0:
                self.add(new[0])
                if prev:
                    self.add(*prev)
                cur = [new[0]]
                new = new[1:]
            else:
                new = new[1:]
                cur_body = cur[1:]
            t0 = A(sid, 0.04) if k else .05
            nxt = A(sents[k + 1]["id"], 0.04) if k + 1 < len(sents) else self.sc["frames"] / config.frame_rate - 1.2
            room = max(.35, nxt - t0 - .1)
            keep, trans, enter, leave = [], [], [], []
            old = list(cur[1:]) if k else []
            osig = {id(o): sig(o) for o in old}
            used = set()
            for m in new:
                s_ = sig(m)
                hit = next((o for o in old if id(o) not in used and osig[id(o)] == s_), None)
                if hit is not None:
                    used.add(id(hit))
                    keep.append(hit)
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
            # 先退後進（v007 成片回看）：同一拍有東西離場時，離場在前 45% 做完、新物件 40% 才進場，避免新舊兩段字疊在一起
            seq = bool(leave) and bool(rest) and k > 0
            out_rf = (lambda t: smooth(min(1.0, t / .45))) if seq else smooth
            anims = [FadeOut(o, rate_func=out_rf) for o in leave] + [_morph(o, m) for o, m in trans]
            if k == 0 and prev:
                anims.insert(0, FadeOut(VGroup(*prev)))
            if rest:
                anims.append(LaggedStart(*[_enter(m, big=(m.width > 4)) for m in rest], lag_ratio=.18,
                                         rate_func=(lambda t: max(0.0, (t - .4) / .6)) if seq else linear))
            snd = SFX.get(sid)
            if anims:
                self.at(t0, *anims, run_time=min(1.1 if k else (2.0 if self.idx else .5), room), sfx=snd[0] if snd else None, gain=snd[1] if snd else 1.0)
            # 新畫面順序：keep 物件要照分鏡順序（z 疊放）
            order = []
            mp = {id(m): m for m in keep}
            for m in fn_order(new, keep, trans, rest):
                order.append(m)
            cur = [cur[0]] + order
            # 機制動作
            dur = s["end"] - s["start"]
            mot = MOTIONS.get(sid)
            done_mid = False
            if mot:
                for frac, an, rt, sx in mot(self, order):
                    tt = max(A(sid, frac), self.f / config.frame_rate + .02)
                    rt = min(rt, max(.3, nxt - tt - .1))
                    self.at(tt, *an, run_time=rt, sfx=sx, gain=.4)
                    done_mid = True
            # 長句中段補一個對應主角的強調（避免 ≥ 4 秒靜止）：優先強調這句新出現或變化的物件
            focus = [x for x in (rest + [m for _, m in trans]) if x.width < 9] or [x for x in order if x.width < 9]
            if not done_mid and dur > 3.6 and focus:
                marks = (0.55,) if dur < 5 else ((0.38, 0.75) if dur < 8 else (0.3, 0.55, 0.8))  # 實測時間軸：靜止 7.1% → 壓低
                for j, fr in enumerate(marks):
                    tt = A(sid, fr)
                    f_ = focus[-1 - (j % len(focus))]
                    if tt + .6 < nxt and tt > self.f / config.frame_rate + .3:
                        self.at(tt, Indicate(f_, scale_factor=1.06), run_time=.6)
            self.last_focus = focus[-1] if focus else None
            if self.PLUMB_LAST and k == len(sents) - 1:
                self.last_hook(order)
        self.cur = cur
        # 場景收尾：v006 的 tail 寫法，最後 0.9 秒前再強調一次這場的主角，接縫空檔才不會太長
        if self.idx + 1 < len(TL_["scenes"]) and getattr(self, "last_focus", None) is not None:
            end = self.sc["frames"] / config.frame_rate
            tt = end - 0.9 - 0.5
            if tt > self.f / config.frame_rate + .3:
                self.at(tt, Indicate(self.last_focus, scale_factor=1.06), run_time=.5)
        self.finish()

    def last_hook(self, order):
        pass


def fn_order(new, keep, trans, rest):
    """依分鏡順序排出這一拍的物件（新物件本身或對應留下來的舊物件）。"""
    kept = {sig(m): m for m in keep}
    out = []
    tmap = {id(m): m for _, m in trans}
    for m in new:
        if id(m) in tmap or m in rest:
            out.append(m)
        else:
            o = kept.get(sig(m))
            out.append(o if o is not None else m)
    return out


class Sc01(BoardScene):
    SID = "sc01"


class Sc02(BoardScene):
    SID = "sc02"


class Sc03(BoardScene):
    SID = "sc03"


class Sc04(BoardScene):
    SID = "sc04"


class Sc05(BoardScene):
    SID = "sc05"


class Sc06(BoardScene):
    SID = "sc06"


class Sc07(BoardScene):
    SID = "sc07"
    END_BRAND = True
    PLUMB_LAST = True

    def last_hook(self, order):
        pl = next((m for m in order if isinstance(m, Plumb)), None)
        self.pl = pl
        if pl is not None:
            self.lipsync(pl)
            z = self.sc["sentences"][-1]["id"]
            self.at(max(self.A(z, .55), self.f / config.frame_rate + .05), *pl.look(DOWN), run_time=.4)
            self.at(max(self.A(z, .75), self.f / config.frame_rate + .05), *pl.hop(-.22), run_time=.45)

    def end_clear(self):
        rest = [m for m in self.cur[1:] if m is not getattr(self, "pl", None)]
        an = [FadeOut(m) for m in rest]
        if getattr(self, "pl", None) is not None:
            an.append(self.pl.animate.shift(UP * 6))
        return an
