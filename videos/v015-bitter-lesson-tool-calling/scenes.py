"""v015 動畫：終端機廚房。引擎沿用 v014／v012（分鏡 board.py 的每一拍就是關鍵影格），特點：

- 換場＝鏡頭平移：上一場的最後一格往旁邊挪一個螢幕（ROUTE），鏡頭從那裡平移到這一站；接縫仍然一格不差。
- 推近：CAMS 裡的句子鏡頭推到該處特寫，下一句再拉回來。
- 會走動的東西（travel：小端、呼叫單、腳本）整組移到新位置，不拆開變形。
每一句：沒變的留著、同位置同類的變形、新的依序進場、離場的先退（同一拍有退有進時先退後進，避免疊字）。
長句再加 MOTIONS（對準主角的動作）；沒寫的長句自動強調這一句的新物件，避免靜止。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from board import *  # noqa: E402,F401,F403
from board import BUILDERS, CAM, CAMS  # noqa: E402

_Indicate = Indicate


def layered(mobs):
    """前後層次照分鏡的順序：變形時新加進來的框才不會蓋住已經在場的內容。"""
    for i, m in enumerate(mobs):
        for x in m.get_family():
            x.z_index += i * .001
    return mobs


class Indicate(_Indicate):  # noqa: F811
    """保留原色、只放大再回來（預設 Indicate 會閃黃色，不在配色裡）。"""

    def __init__(self, mobject, scale_factor=1.10, color=None, **kw):
        self._keep = color is None
        super().__init__(mobject, scale_factor=scale_factor, color=color or YELLOW, **kw)

    edge = None

    def create_target(self):
        if not self._keep:
            return super().create_target()
        kw = {} if self.edge is None else {"about_edge": self.edge}
        return self.mobject.copy().scale(self.scale_factor, **kw)


class Swap(Animation):
    """小端換表情或姿勢：新舊疊化（約 0.2 秒）並一起走到新位置。硬變形會碎成線條（成片審第 1 輪）；
    直接換則是一格跳掉（v015 frames.py 抓到 21 處）。"""

    def __init__(self, o, m, **kw):
        self.o, self.m = o, m
        self.a, self.b = o.copy(), m.copy()
        ho, hm = (o[3], m[3]) if len(o) > 3 and len(m) > 3 else (o, m)      # 用頭對齊：汗滴、手勢會讓整體中心偏掉
        self.k, self.c0, self.c1 = hm.height / max(ho.height, .01), ho.get_center(), hm.get_center()
        self.d = self.c1 - self.c0
        self.fam = [[(x, x.points.copy(), x.get_fill_opacity(), x.get_stroke_opacity()) for x in g.get_family() if isinstance(x, VMobject)] for g in (self.a, self.b)]
        super().__init__(VGroup(self.a, self.b), **kw)

    def _setup_scene(self, scene):
        scene.remove(self.o)
        scene.add(self.mobject)

    def interpolate_mobject(self, alpha):
        t = self.rate_func(alpha)
        c = self.c0 + t * self.d
        inn, out = min(1., alpha / .25), 1 - min(1., max(0., (alpha - .2) / .2))
        s0, s1 = 1 + t * (self.k - 1), (1 + t * (self.k - 1)) / self.k
        for fam, ctr, sc_, op in ((self.fam[0], self.c0, s0, out), (self.fam[1], self.c1, s1, inn)):
            for x, p, fo, so in fam:
                if len(p):
                    x.points = c + (p - ctr) * sc_
                x.set_fill(opacity=fo * op, family=False).set_stroke(opacity=so * op, family=False)

    def clean_up_from_scene(self, scene):
        super().clean_up_from_scene(scene)
        scene.remove(self.mobject)
        scene.add(self.m)


class Fill(Animation):
    """工具牆：先掛 5 張，再一批批長滿。"""

    def __init__(self, m, **kw):
        self.st = [[(x, x.get_fill_opacity(), x.get_stroke_opacity()) for x in c.get_family() if isinstance(x, VMobject)] for c in m.submobjects]
        super().__init__(m, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        a, n = self.rate_func(alpha), len(self.st)
        for i, fam in enumerate(self.st):
            t0 = 0 if i <= 5 else .30 + .62 * (i - 5) / n
            v = 1.0 if alpha >= 1 else min(1.0, max(0.0, (a - t0) / .05))
            for x, fo, so in fam:
                x.set_fill(opacity=fo * v).set_stroke(opacity=so * v)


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
    if getattr(a, "travel", False) and getattr(b, "travel", False):
        return .7 < a.height / b.height < 1.4   # 會移動的主角：同一個東西走到新位置、換個姿勢
    if isinstance(a, Text) and a.text != b.text:         # 換字用淡出淡入，不讓字形互相變形
        return False
    na, nb = len(_fam(a)), len(_fam(b))
    if max(na, nb) > 1.6 * min(na, nb) + 2:         # 零件數差太多：是不同的東西，不要硬變形
        return False
    da = np.linalg.norm(a.get_center() - b.get_center())
    wa, wb = max(a.width, .05), max(b.width, .05)
    ha, hb = max(a.height, .05), max(b.height, .05)
    size_ok = .4 < wa / wb < 2.5 and .4 < ha / hb < 2.5
    ta, tb = _texts(a), _texts(b)
    text_ok = (not ta and not tb) or bool(set(ta) & set(tb))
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
                climb = getattr(o, "is_climber", False) and getattr(m, "is_climber", False) and sig(o) != s_
                if climb:                       # 組內的角色同樣用疊化
                    pairs.append((o.copy(), _hide(o).move_to(m)))
                    pairs.append((_hide(m).move_to(o), m.copy()))
                else:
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
    if getattr(o, "is_climber", False) and getattr(m, "is_climber", False):
        return Swap(o, m)
    if (getattr(o, "is_climber", False) and getattr(m, "is_climber", False)) or (getattr(o, "travel", False) and getattr(m, "travel", False) and len(o) == len(m)):
        return ReplacementTransform(o, m)
    if type(o) is VGroup and type(m) is VGroup and len(o) and len(m):
        return Morph(o, m)
    return ReplacementTransform(o, m)


def _enter(m, big=False):
    if getattr(m, "fill_in", False):
        return Fill(m)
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


def _with_text(mobs, s):
    for m in mobs:
        if any(isinstance(x, Text) and s.replace(" ", "") in x.text for x in m.get_family()):
            return m
    return None


def _press(mobs):
    for m in mobs:
        if isinstance(m, VGroup) and len(m) == 3 and isinstance(m[2], RoundedRectangle) and abs(m[2].height - .22) < .05:
            return m
        for c in m.submobjects:
            if isinstance(c, VGroup) and len(c) == 3 and isinstance(c[2], RoundedRectangle) and abs(c[2].height - .22) < .05:
                return c
    return None


def _hits(mobs, word):
    """含 word 的字（比對前去空格：Text.text 不含空格）；畫面頂端的章節膠囊不算（v012 成片審：會只放大膠囊裡的字而破框）。"""
    w = word.replace(" ", "")
    return [x for x in _find(mobs, Text) if w in x.text and "・" not in x.text[:3]]


def _host(mobs, t):
    """字若包在膠囊／小框裡，回傳整顆膠囊：只放大框裡的字會頂到框線（v012 成片審）。"""
    best = None
    for m in mobs:
        for x in m.get_family():
            if x is t or isinstance(x, Text) or not x.submobjects:
                continue
            if t in x.get_family() and x.width < t.width + 0.9 and x.height < t.height + 0.7:
                if best is None or x.width < best.width:
                    best = x
    return best or t


def m_pulse(word, frac=0.7, sc_=1.12, edge=None):
    """句中強調：找到含 word 的字（或包住它的膠囊），放大再回來（保留原色）。"""
    def f(sc, mobs):
        hit = _hits(mobs, word)
        if not hit:
            return []
        an = Indicate(_host(mobs, hit[0]), scale_factor=sc_)
        an.edge = edge                  # 旁邊有箭頭的數字：從靠箭頭那一側往外長
        return [(frac, [an], 0.8, None)]
    return f


def m_flash(word, frac=0.4, col=C_KEY, rt=1.2):
    """一道光繞著含 word 的物件跑一圈（掃描、讀一遍）。"""
    def f(sc, mobs):
        hit = _hits(mobs, word)
        if not hit:
            return []
        box = SurroundingRectangle(hit[0], buff=.12, corner_radius=.08).set_stroke(col, 5)
        return [(frac, [ShowPassingFlash(box, time_width=.5)], rt, None)]
    return f


def m_wiggle(word, frac=0.45):
    """抖一下（扭蛋機轉把手、錶狂跳、保險絲跳下）。"""
    def f(sc, mobs):
        hit = _hits(mobs, word)
        if not hit:
            return []
        tgt = next((m for m in mobs if hit[0] in m.get_family() and m.width < 4), hit[0])
        return [(frac, [Wiggle(tgt, scale_value=1.08, rotation_angle=.04 * TAU)], 0.9, None)]
    return f


def both(*fs):
    def f(sc, mobs):
        out = []
        for g in fs:
            out += g(sc, mobs)
        return out
    return f


def _climbers(mobs):
    out = []
    for m in mobs:
        out += [x for x in m.get_family() if getattr(x, "is_climber", False)]
    return out


def m_hop(frac=.5, n=1, dy=.18, i=0):
    """小端跳一下。"""
    def f(sc, mobs):
        c = _climbers(mobs)
        if len(c) <= i:
            return []
        return [(frac + .16 * k, [c[i].animate(rate_func=there_and_back).shift(UP * dy)], .5, None) for k in range(n)]
    return f


def m_shake(frac=.5, i=0):
    """小端搖頭／冒汗：左右抖。"""
    def f(sc, mobs):
        c = _climbers(mobs)
        return [(frac, [Wiggle(c[i], scale_value=1.04, rotation_angle=.03 * TAU)], .9, None)] if len(c) > i else []
    return f


def m_nudge(cls_word, frac, d):
    """含某字的物件往某方向推一下再回來（卡進入口、撞線）。"""
    def f(sc, mobs):
        m = _with_text(mobs, cls_word)
        return [(frac, [m.animate(rate_func=there_and_back).shift(d)], .7, None)] if m is not None else []
    return f


def m_all(frac=.6, sc_=1.05, wmax=5.0):
    """這一拍的主要物件依序放大一下。"""
    def f(sc, mobs):
        ms = [m for m in mobs if .5 < m.width < wmax and m.get_center()[1] < 2.45 and not getattr(m, "nocheck", False)][:5]
        return [(frac, [LaggedStart(*[Indicate(m, scale_factor=sc_) for m in ms], lag_ratio=.35)], 1.3, None)] if ms else []
    return f


def m_spin(frac=.3, rt=1.6):
    """工具機的齒輪轉起來。"""
    def f(sc, mobs):
        gs = [x for m in mobs for x in m.get_family() if getattr(x, "is_gear", False)]
        return [(frac, [Rotate(x, angle=TAU / 3 * (1 if i % 2 == 0 else -1.2), about_point=x[-1].get_center()) for i, x in enumerate(gs)], rt, None)] if gs else []
    return f


def m_move(i, frac, d, rt=.7):
    """第 i 個物件（扣掉背景）往某方向推一下再回來。"""
    def f(sc, mobs):
        return [(frac, [mobs[i].animate(rate_func=there_and_back).shift(d)], rt, None)] if len(mobs) > i else []
    return f


def m_wave(i, frac, d=UP * .16, rt=1.2):
    """第 i 個物件的零件一個接一個跳一下（一排模型、一疊呼叫單、一圈呼叫點）。"""
    def f(sc, mobs):
        return [(frac, [LaggedStart(*[x.animate(rate_func=there_and_back).shift(d) for x in mobs[i]], lag_ratio=.12)], rt, None)] if len(mobs) > i and len(mobs[i]) else []
    return f


def m_swing(ids, frac, d=1.6, rt=1.6):
    """兩個點在各自的範圍裡來回晃，左右名次一直互換。"""
    def f(sc, mobs):
        return [(frac, [mobs[i].animate(rate_func=lambda t: np.sin(2 * TAU * t) * (1 - t)).shift(RIGHT * d * (1 if n % 2 == 0 else -1)) for n, i in enumerate(ids)], rt, None)]
    return f


def m_sag(ids, frac, d=.28, rt=.6):
    """站不穩：一起往下沉一下再撐回來。"""
    def f(sc, mobs):
        return [(frac, [mobs[i].animate(rate_func=there_and_back).shift(DOWN * d) for i in ids], rt, None)]
    return f


def m_ind(i, frac, sc_=1.08, rt=.8):
    def f(sc, mobs):
        return [(frac, [Indicate(mobs[i], scale_factor=sc_)], rt, None)] if len(mobs) > i else []
    return f


# 提早換畫面：這一句的畫面改在上一句的某個比例就開始（開場 3 秒內就要看到摔下去，成片審第 2 輪）
EARLY = {"h1b": ("h1", .6)}

MOTIONS = {
    "b9": both(m_ind(2, .4, 1.04), m_move(3, .6, DOWN * .25)), "b9a": both(m_pulse("拿掉三個", .4, 1.12), m_move(2, .65, UP * .2)),
    "d1a": both(m_ind(2, .4, 1.08), m_ind(4, .65, 1.08)),
    "h3b": both(m_pulse("該換", .4, 1.15), m_pulse("會踩雷", .72, 1.15)),
    "d6b": m_move(6, .5, LEFT * .6),
    "d5b": both(m_pulse("格式對不對", .35, 1.08), m_pulse("事情做完沒", .75, 1.08)),
    "d3b": both(m_pulse("考法的限制", .45, 1.12), m_pulse("論文補上的洞", .78, 1.12)),
    "b8a": both(m_ind(1, .4, 1.05), m_ind(2, .65, 1.05)),
    "h1": m_sag(range(1, 7), .3, .25), "h1b": both(m_sag((2, 4, 6), .28, .16), m_pulse("20～27", .7, 1.12)), "h2": both(m_move(0, .3, RIGHT * .7, .5), m_move(1, .32, LEFT * .7, .5), m_pulse("該換嗎？", .7, 1.15)),
    "h3": both(m_wave(0, .3, UP * .14, 1.6), m_pulse("14個模型", .75, 1.08)), "h4": both(m_ind(3, .4, 1.15), m_pulse("假訊號", .7, 1.12)), "h5": both(m_ind(2, .35), m_pulse("單號", .6, 1.2), m_ind(5, .8)),
    "h6": both(m_pulse("JSON呼叫", .3, 1.1), m_spin(.55)), "h7": both(m_spin(.25, 2), m_shake(.5), m_pulse("一步一趟", .75, 1.1)), "h8": both(m_hop(.3), m_pulse("PTC", .7, 1.15)),
    "h9": both(m_move(2, .35, LEFT * .2), m_hop(.75)), "h10": both(m_spin(.25, 2), m_pulse("訂單", .68, 1.15), m_pulse("物流", .8, 1.15)), "h11": both(m_hop(.4), m_pulse("完勝？", .7, 1.15)),
    "h12": both(m_hop(.35), m_pulse("怎麼摔的？", .65, 1.12)),
    "b1": both(m_shake(.35), m_shake(.6, 1), m_shake(.8, 2)), "b2": m_shake(.55), "b3": both(m_hop(.25), m_pulse("刀套沒拆", .6, 1.12), m_shake(.8, 1)), "b4": both(m_shake(.4), m_pulse("不會切菜", .75, 1.08)),
    "b5": m_pulse("同一個Bug", .6, 1.15), "b6": both(m_pulse("字面的", .35, 1.12), m_pulse("真的斷行", .75, 1.12)), "b7": both(m_move(1, .25, LEFT * .25, .5), m_pulse("0分", .75, 1.15)),
    "b8": both(m_hop(.35), m_pulse("BFCL", .75, 1.1)), "b8b": both(m_pulse("−26.9", .7, 1.15)),  "b10": m_pulse("打平或小贏", .7, 1.12), "b11": both(m_pulse("+4.2", .55, 1.15), m_pulse("+10.6", .75, 1.15)),
    "b12": both(both(m_hop(.35, i=2), m_pulse("看世代", .65, 1.1)), m_pulse("看世代和Bug", .85, 1.08)),
    "c1": m_pulse("打平或小贏", .6, 1.1), "c2": both(m_move(1, .35, P(.9, -.165), 1.2), m_pulse("慢慢變差？", .8, 1.12)), "c2b": both(m_pulse("單號", .45, 1.2), m_pulse("一步接一步", .75, 1.1)), "c2c": both(m_hop(.3), m_pulse("並行", .75, 1.12)),
    "c3": m_hop(.55), "c4": both(m_shake(.45), m_pulse("一直加", .8, 1.12)), "c5": m_pulse("作廢", .5, 1.06),
    "c6": m_pulse("一條一條", .6, 1.1), "c6b": both(m_shake(.4), m_pulse("回應長度上限", .7, 1.1)), "c7": both(m_ind(0, .35, 1.05, 1), m_hop(.7)), "c8": m_ind(1, .5, 1.05), "c9": both(m_hop(.35), m_pulse("全部發齊了嗎？", .7, 1.12)),
    "c9b": m_pulse("發齊率", .4, 1.15), "c10": m_pulse("JSON", .6, 1.12), "c10b": m_pulse("0%", .75, 1.15), "c11": m_pulse("PTC100%", .6, 1.08), "c12": m_pulse("只在", .6, 1.08), "c13": m_hop(.6, 2),
    "c14": both(m_hop(.35), m_pulse("幾次開始省？", .7, 1.12)), "c15": both(m_pulse("約26次", .3, 1.1), m_pulse("JSON省", .55, 1.12), m_pulse("PTC省", .8, 1.12)), "c16": m_pulse("3,535", .75, 1.12),
    "c17": m_pulse("誰比較快", .6, 1.1), "c17b": both(m_pulse("約一半", .75, 1.12), m_pulse("13／14", .4, 1.12)), "c18": both(both(m_shake(.35), m_pulse("2.8倍", .6, 1.15)), m_pulse("2.8倍", .85, 1.12)),
    "d1": both(m_wave(0, .3, UP * .14), m_pulse("？:？", .75, 1.1)), "d1b": both(m_move(1, .4, P(-.8, .5), 1.1), m_pulse("怎麼考的？", .8, 1.1)), "d2": m_hop(.4), "d3": m_pulse("沒真的訂", .5, 1.12), "d4": both(m_hop(.35), m_pulse("309題", .6, 1.12)),
    "d5": both(m_spin(.15, 1.4), m_pulse("結果沒人看", .55, 1.1)), "d6": m_pulse("不做真運算", .55, 1.12), "d6a": both(m_hop(.3), m_move(3, .6, RIGHT * .5)), "d7": both(m_shake(.35), m_pulse("心算", .5, 1.08), m_pulse("填進下一步", .8, 1.1)), "d8": m_pulse("心算", .75, 1.12),
    "d9": both(m_nudge("結果", .4, LEFT * .4), m_pulse("偷看", .75, 1.08)), "d9b": both(m_hop(.35), m_pulse("免費多考", .75, 1.1)), "d10": both(m_nudge("結果", .4, LEFT * .28), m_nudge("結果", .7, LEFT * .28)),
    "d11": both(m_shake(.4), m_pulse("跳過工具", .6, 1.1)), "d12": m_pulse("滿分？", .6, 1.15), "d12b": m_pulse("另外算", .7, 1.08), "d13": both(m_ind(2, .45, 1.06), m_ind(3, .75, 1.06)), "d13b": m_wave(0, .5, UP * .16, 1.5),
    "d13c": both(m_pulse("JSON贏6", .4, 1.12), m_pulse("PTC贏6", .55, 1.12), m_pulse("平1", .8, 1.15)), "d14": both(m_hop(.3), m_pulse("18.8%", .8, 1.12)), "d14b": both(m_pulse("找不到", .5, 1.12), m_shake(.75)),
    "d15": both(m_wave(1, .25, UP * .3, 1.0), m_wave(2, .45, UP * .3, 1.0), m_hop(.75)), "d16": both(m_swing((1, 2), .28), m_pulse("重疊", .82, 1.08)),
    "e1": m_hop(.5), "e2": m_spin(.3, 2), "e3": both(m_hop(.35), m_hop(.65, i=1)), "e4": m_pulse("結果？", .7, 1.12), "e5": m_ind(3, .6, 1.08), "e6": m_pulse("規則明確", .5, 1.1), "e7": both(m_move(1, .35, LEFT * .35, .5), m_shake(.7)), "e7b": m_pulse("不退", .5, 1.08),
    "e8": m_pulse("轉資料", .5, 1.08), "e9": m_pulse("看內容拿捏", .6, 1.1), "e9b": both(m_pulse("看結果", .35, 1.12), m_pulse("改一版", .6, 1.12)), "e10": m_pulse("超過約26次", .5, 1.12), "e11": both(m_hop(.4), m_pulse("先找出斷崖", .75, 1.1)),
    "z1": m_pulse("先拆異常值", .6, 1.1), "z2": m_pulse("先拆異常值", .6, 1.1), "z3": m_pulse("先測斷崖", .6, 1.1), "z4": m_pulse("看任務選", .6, 1.1),
}
SLOW = {k: 1.6 for k in "h1b h7 h10 h12 b8 b8b b11 c2c c4 c6b c10 c10b c11 c16 c18 d6 d10 d13c d16 e5 e9b z2".split()}
SFX = {
    "h1b": ("thud", .5), "h2": ("thud", .4), "h3": ("tick", .35), "h7": ("slide", .35), "h10": ("ding", .4), "h12": ("thud", .4), "b2": ("click", .35), "b4": ("scratch", .4), "b5": ("pop", .35), "b7": ("thud", .4),
    "b8b": ("tick", .35), "b9": ("slide", .35), "b11": ("ding", .35), "c2c": ("pop", .35), "c4": ("scratch", .35), "c5": ("thud", .5), "c6b": ("thud", .4), "c7": ("ding", .35), "c8": ("tick", .35), "c10": ("slide", .35), "c10b": ("thud", .5), "c11": ("ding", .35),
    "c15": ("click", .4), "c16": ("tick", .35), "c18": ("slide", .4), "d2": ("tick", .35), "d3": ("pop", .35), "d5b": ("tick", .35), "d6b": ("slide", .35), "d3b": ("pop", .35), "b8a": ("tick", .3), "d8": ("scratch", .4), "d10": ("thud", .45), "d12b": ("scratch", .35), "d13c": ("tick", .35), "d14b": ("scratch", .35),
    "d16": ("slide", .35), "e2": ("slide", .3), "e5": ("click", .45), "e6": ("ding", .35), "e7b": ("thud", .4), "e10": ("slide", .35), "e11": ("click", .35), "z1": ("ding", .35), "z3": ("ding", .35), "z4": ("ding", .35),
}
# 上一站在哪個方向（鏡頭從那裡平移過來）：左右一個背景寬、上下一個背景高
ROUTE = {"sc02": (-18, 0), "sc03": (0, -11), "sc04": (-18, 0), "sc05": (0, -11), "sc06": (-18, 0)}


class BoardScene(Timed):
    BG = "flat"
    PLUMB_LAST = False

    def setup(self):
        super().setup()
        self.camera.background_color = DARK_BG

    def construct(self):
        A, fps = self.A, config.frame_rate
        now = lambda: self.f / fps
        fn, sents = (lambda k: layered(BUILDERS[self.SID](k))), self.sc["sentences"]
        prev, cur, zoomed = [], [], False
        if self.idx:
            ps = TL_["scenes"][self.idx - 1]
            off = P(*ROUTE[self.SID])
            prev = BUILDERS[ps["id"]](len(ps["sentences"]) - 1)
            for m in prev:
                m.shift(off)
                m.nocheck = True
            self.cam_set(CAM[0] + off, CAM[1])
        else:
            self.cam_set(*CAM)
        for k, s in enumerate(sents):
            sid, new = s["id"], fn(k)
            nxt = A(*EARLY.get(sents[k + 1]["id"], (sents[k + 1]["id"], .04))) if k + 1 < len(sents) else self.sc["frames"] / fps - 1.2
            if k == 0:
                self.add(new[0], *prev)
                cur = [new[0]]
                if prev:                    # 這一站的第一格已經在那裡，鏡頭平移過去就看到
                    self.add(*new[1:])
                    cur = list(new)
                    t0 = .05
                    self.at(t0, self.cam(*CAM), run_time=min(1.5, max(.5, nxt - t0 - .8)), sfx="slide", gain=.3)
                    self.remove(*prev)
                    t0 = now()
                else:
                    t0 = .05
            else:
                t0 = A(*EARLY.get(sid, (sid, .04)))
            new = new[1:]
            old = list(cur[1:])
            room = max(.35, nxt - t0 - .1)
            osig, used, keep, trans, rest = {id(o): sig(o) for o in old}, set(), [], [], []
            fresh = []
            for m in new:
                s_ = sig(m)
                hit = next((o for o in old if id(o) not in used and osig[id(o)] == s_), None)
                if hit is not None:
                    used.add(id(hit))
                    keep.append(hit)
                else:
                    fresh.append(m)
            for m in fresh:
                c = [o for o in old if id(o) not in used and _close(o, m)]
                if c:
                    o = min(c, key=lambda o: np.linalg.norm(o.get_center() - m.get_center()))
                    used.add(id(o))
                    trans.append((o, m))
                else:
                    rest.append(m)
            leave = [o for o in old if id(o) not in used]
            seq = bool(leave) and bool(rest)
            anims = [FadeOut(o, rate_func=(lambda t: smooth(min(1., t / .4))) if seq else smooth) for o in leave] + [_morph(o, m) for o, m in trans]
            if rest:
                anims.append(LaggedStart(*[_enter(m, big=m.width > 4) for m in rest], lag_ratio=.18,
                                         rate_func=(lambda t: max(0., (t - .26) / .74)) if seq else linear))
            cam = CAMS.get(sid)
            if cam or zoomed:
                anims.append(self.cam(*(cam or CAM)))
                zoomed = bool(cam)
            snd = SFX.get(sid)
            if anims:
                rt = min(SLOW.get(sid, 1.1) if k else (1.0 if prev else .5), room)
                self.at(t0, *anims, run_time=rt, sfx=snd[0] if snd else None, gain=snd[1] if snd else 1.0)
            order = fn_order(new, keep, trans, rest)
            cur = [cur[0]] + order
            dur, done = s["end"] - s["start"], False
            for frac, an, rt, sx in (MOTIONS[sid](self, order) if sid in MOTIONS else []):
                tt = max(A(sid, frac), now() + .03)
                if nxt - tt < .4:
                    continue
                self.at(tt, *an, run_time=min(rt, max(.3, nxt - tt - .1)), sfx=sx, gain=.4)
                done = True
            low = lambda x: x.get_center()[1] < 2.45 and not getattr(x, "nocheck", False)
            focus = [x for x in rest + [m for _, m in trans] if low(x) and x.width < 4] or [x for x in order if low(x) and .6 < x.width < 4] or [x for x in order if low(x) and x.width < 9]
            if not done and dur > 3 and focus:
                for j, fr in enumerate((.6,) if dur < 5 else (.4, .78)):
                    tt, f_ = A(sid, fr), focus[-1 - (j % len(focus))]
                    if tt + .6 < nxt and tt > now() + .2:
                        self.at(tt, Indicate(f_, scale_factor=1.08), run_time=.6)
            if focus:
                self.last_focus = focus[-1]
            if self.PLUMB_LAST and k == len(sents) - 1:
                self.last_hook(order)
        self.cur = cur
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
    END_BRAND = True
    PLUMB_LAST = True
    def last_hook(self, order):
        pl = next((m for m in order if isinstance(m, Plumb)), None)
        self.pl = pl
        if pl is not None:
            self.lipsync(pl)
            z = self.sc["sentences"][-1]["id"]
            self.at(max(self.A(z, .55), self.f / config.frame_rate + .05), *pl.look(DOWN), run_time=.4)
            self.at(max(self.A(z, .75), self.f / config.frame_rate + .05), pl.animate(rate_func=there_and_back).shift(DOWN * .16), run_time=.5)

    def end_clear(self):
        rest = [m for m in self.cur[1:] if m is not getattr(self, "pl", None)]
        an = [FadeOut(m) for m in rest]
        if getattr(self, "pl", None) is not None:
            an.append(self.pl.animate.shift(UP * 6))
        return an
