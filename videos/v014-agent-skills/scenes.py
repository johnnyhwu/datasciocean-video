"""v014 動畫：岩壁世界。引擎源自 v012（分鏡 board.py 的每一拍就是關鍵影格），本片改了三件事：

- 換場＝鏡頭平移：上一場的最後一格往旁邊挪一個螢幕（ROUTE），鏡頭從那裡平移到這一站；接縫仍然一格不差。
- 推近：CAMS 裡的句子鏡頭推到該處特寫，下一句再拉回來。
- 會走動的東西（travel：小岩、骰子組）整組移到新位置，不拆開變形。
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


class Swap(ReplacementTransform):
    """小岩換表情或姿勢：先直接換成新姿勢，再走到新位置（硬變形會碎成線條，成片審第 1 輪）。"""

    def __init__(self, o, m, **kw):
        self.o = o
        super().__init__(m.copy().move_to(o), m, **kw)

    def _setup_scene(self, scene):
        scene.remove(self.o)
        super()._setup_scene(scene)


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
                pairs.append((m.copy().move_to(o) if climb else o.copy(), m.copy()))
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


def m_flash(word, frac=0.4, col=C_AMBER, rt=1.2):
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
    """小岩跳一下。"""
    def f(sc, mobs):
        c = _climbers(mobs)
        if len(c) <= i:
            return []
        return [(frac + .16 * k, [c[i].animate(rate_func=there_and_back).shift(UP * dy)], .5, None) for k in range(n)]
    return f


def m_shake(frac=.5, i=0):
    """小岩搖頭／冒汗：左右抖。"""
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
    """執行機的齒輪轉起來。"""
    def f(sc, mobs):
        gs = [x for m in mobs for x in m.get_family() if isinstance(x, VGroup) and len(x) in (9, 10) and isinstance(x[0], Rectangle) and isinstance(x[-1], Circle)]
        return [(frac, [Rotate(x, angle=TAU / 3 * (1 if i == 0 else -1.2), about_point=x[-1].get_center()) for i, x in enumerate(gs)], rt, None)] if gs else []
    return f


MOTIONS = {
    "h1": both(m_pulse("SKILL.md", .3), m_hop(.7)), "h2": m_pulse("4.5%", .75, 1.2), "h3": m_pulse("？", .55, 1.3), "h4": both(m_pulse("65.7%", .35, 1.15), m_pulse("固定步驟", .8, 1.15)),
    "h5": m_pulse("100個", .75, 1.12), "h6": both(m_pulse("3.3%", .35, 1.2), m_pulse("39.3%", .8, 1.2)), "h8": both(m_hop(.35), m_hop(.7, i=1)),
    "b1": m_hop(.6), "b2": m_hop(.65, 2), "b4": m_shake(.6), "b8": both(m_pulse("Workflowmemory", .35), m_pulse("Workflowmemory", .8, 1.06)), "b10": m_hop(.75, i=2),
    "b11": m_pulse("SKILL.md", .7), "b12": m_hop(.65), "b14": m_pulse("只差包裝", .7), "b15": m_pulse("＝", .6, 1.3), "b16": m_all(.45),
    "b17": m_pulse("驗證程式", .65), "b18": both(m_nudge("我做完了", .3, UP * .2), m_shake(.7)),
    "c1": m_shake(.5), "c2": m_pulse("新知識", .7, 1.15), "c3": both(m_shake(.45), m_pulse("新知識", .8, 1.15)), "c4": both(m_hop(.45, 2, .3), m_shake(.85)),
    "c5": m_hop(.75), "c6": both(m_pulse("程序錨點", .35, 1.12), m_pulse("程序錨點", .85, 1.08)),
    "c7": both(m_pulse("先做什麼", .3, 1.15), m_pulse("什麼順序", .55, 1.15), m_pulse("檢查什麼", .85, 1.15)),
    "c9": m_pulse("結帳", .6), "c10": both(m_pulse("使用者", .1), m_pulse("設定", .3), m_pulse("個人檔案", .5)), "c11": m_pulse("id", .6, 1.35),
    "c14": m_pulse("915", .45, 1.3), "c16": m_pulse("712", .6, 1.3), "c17": m_pulse("Promise.all", .7, 1.06), "c19": m_pulse("差在順序", .55, 1.15),
    "c21": both(m_pulse("528組", .55, 1.15), m_pulse("LLM裁判", .85, 1.15)), "c23": both(m_pulse("65.7%", .3, 1.15), m_pulse("4.5%", .7, 1.25)), "c24": m_pulse("約三成", .5, 1.15),
    "c25": both(m_hop(.45), m_pulse("短計畫", .75, 1.15)), "c26": both(m_pulse("47.7%", .5, 1.2), m_pulse("50.0%", .85, 1.15)), "c27": m_pulse("79.2%", .7, 1.2),
    "c30": m_pulse("公開知識", .6), "c31": both(m_pulse("可能看過", .3, 1.12), m_hop(.7)), "c32": both(m_pulse("內部規則", .3, 1.15), m_hop(.7)), "c33": both(m_shake(.35), m_pulse("？", .77, 1.35)),
    "d1": m_hop(.6, 2), "d2": m_hop(.6), "d4": m_shake(.55), "d6": m_pulse("粗心", .5, 1.15), "d7": both(m_pulse("安裝順序", .1), m_pulse("路徑", .4), m_pulse("欄位", .7)), "d8": m_all(.5, 1.05),
    "d9": both(m_pulse("判斷", .3, 1.15), m_shake(.7)), "d11": m_pulse("0.2%", .65, 1.25), "d12": m_pulse("3.2%", .5, 1.25), "d13": m_pulse("7.4%", .6, 1.1),
    "d14": both(m_hop(.4), m_pulse("記得驗證", .75, 1.12)), "d15": m_pulse("##Verify", .7, 1.15), "d16": m_pulse("11.7%", .75, 1.2),
    "d17": both(m_spin(.2), m_pulse("能照著執行嗎？", .7, 1.1)), "d18": both(m_nudge("npminstall", .25, RIGHT * .5), m_nudge("npmrunbuild", .55, RIGHT * .5), m_spin(.75, 1.2)),
    "d19": both(m_nudge("確認結果正確", .25, RIGHT * .45), m_nudge("確認結果正確", .45, RIGHT * .45), m_pulse("？", .8, 1.4)),
    "d21": both(m_nudge("run-tests", .25, RIGHT * .5), m_spin(.4, 1.2), m_pulse("成功", .65, 1.15), m_pulse("失敗", .82, 1.15)), "d22": both(m_pulse("測試", .4, 1.15), m_hop(.75)),
    "d23": both(m_pulse("10%", .5, 1.12), m_pulse("沒把指引用好", .8)), "d24": m_shake(.55), "d25": both(m_shake(.5, 1), m_pulse("沒有Skill", .75, 1.12)), "d26": both(m_hop(.3), m_pulse("何時不該用", .65, 1.15), m_hop(.845)),
    "e2": m_pulse("踩雷筆記", .6, 1.12), "e3": m_hop(.5), "e5": m_shake(.65), "e6": m_shake(.55), "e8": both(m_pulse("全成功", .35, 1.15), m_pulse("全失敗", .75, 1.15)),
    "e10": m_pulse("12場全贏", .6, 1.15), "e11": m_pulse("6場全輸", .6, 1.15), "e12": m_pulse("還不如不寫", .6, 1.12), "e15": both(m_pulse("62%", .5, 1.15), m_pulse("基準線56%", .8, 1.12)),
    "e17": both(m_pulse("標清楚成敗", .35, 1.12), m_all(.65, 1.06, 9)), "e18": both(m_pulse("74.6%", .6, 1.15), m_pulse("40.0%", .85, 1.15)), "e20": m_pulse("24／30", .6, 1.15), "e21": both(m_all(.45, 1.04), m_all(.80, 1.04)),
    "f1": m_pulse("100個", .8, 1.12), "f2": m_shake(.55), "f3": m_hop(.6), "f5": m_pulse("1個正解", .7, 1.15), "f7": both(m_pulse("？", .45, 1.2), m_pulse("正解的比例", .8, 1.12)),
    "f8": m_pulse("3.3%", .6, 1.2, LEFT), "f9": both(m_pulse("成功率", .45, 1.12), m_pulse("39.3%", .8, 1.2, LEFT)), "f10": m_pulse("正解常常還在", .6, 1.1), "f11": m_pulse("54.3%～73.6%", .6, 1.12),
    "f13": m_pulse("分母變大", .7, 1.15), "f15": both(m_shake(.35), m_hop(.75, i=1)), "f16": m_pulse("≈", .6, 1.35), "f17": m_all(.5, 1.05), "f18": both(m_pulse("長得很像", .4, 1.12), m_pulse("53.4%", .75, 1.2, LEFT)), "f19": m_pulse("93.2%", .75, 1.2, LEFT),
    "f20": m_all(.6, 1.02), "f21": both(m_pulse("token", .4, 1.15), m_pulse("？", .75, 1.3)),
    "g2": m_all(.4, 1.05), "g3": m_pulse("528組", .6, 1.15), "g1": both(m_hop(.3), m_hop(.55, i=1), m_pulse("？", .8, 1.25)), "g4": m_pulse("+6.06", .65, 1.2), "g5": m_pulse("比錄影帶", .6, 1.1), "g6": m_pulse("+2.84", .65, 1.2), "g7": m_pulse("+2.84", .5, 1.15),
    "g9": m_pulse("只跑一次", .7, 1.15), "g10": m_pulse("全失敗也算進去", .6, 1.1), "g12": both(m_pulse("約66%", .4, 1.15), m_pulse("約55%", .7, 1.15)), "g13": m_all(.45, 1.03), "g14": both(m_pulse("原料", .4, 1.15), m_pulse("優勢大小", .75, 1.15)),
    "g16": m_pulse("LLM標註", .6, 1.12), "g17": m_pulse("同一批題目", .6, 1.12), "g18": both(m_pulse("？", .4, 1.3), m_pulse("新任務", .8, 1.15)),
    "g20": both(m_hop(.4), m_hop(.4, i=1)), "g21": both(m_pulse("行為差在哪", .6, 1.12), m_hop(.8)),
    "r3": m_pulse("釘住步驟", .7, 1.12), "r5": m_pulse("治粗心", .6, 1.12), "r6": m_pulse("run-tests", .6, 1.1), "r7": m_pulse("從成功寫起", .6, 1.1),
    # 對齊定稿句（motion_check.py 檢查）
    "h5": m_pulse("5個→100個", .75, 1.12),
    "h6": m_pulse("選準率", .7, 1.15),
    "h7": m_pulse("成功率", .4, 1.15),
    "h9": both(m_hop(.35), m_hop(.745, i=1)),
    "b3": m_pulse("Agent", .3, 1.15),
    "b5": m_pulse("Raw", .35, 1.15),
    "b6": m_hop(.6),
    "b7": m_shake(.65),
    "b9": m_pulse("SKILL.md", .75, 1.08),
    "b11": m_pulse("Skill", .4, 1.15),
    "b13": m_pulse("同一批紀錄", .75, 1.12),
    "c8": m_pulse("結帳", .5),
    "c12": both(m_pulse("使用者", .35, 1.12), m_pulse("設定", .5, 1.12), m_pulse("使用者", .73, 1.18)),
    "c13": m_pulse("個人檔案", .75, 1.15),
    "c15": m_pulse("個人檔案", .7, 1.1),
    "c18": m_pulse("Promise.all", .5, 1.06),
    "c19": both(m_pulse("等全部", .4, 1.15), m_pulse("先發動", .7, 1.15)),
    "c20": both(m_pulse("Raw", .4), m_pulse("Workflow", .55), m_pulse("Skill", .7)),
    "c22": m_pulse("528組", .4, 1.08),
    "c28": m_pulse("79.2%", .7, 1.1),
    "c29": m_pulse("只是一組考題", .5, 1.15),
    "d3": m_hop(.6),
    "d5": m_all(.6, 1.04),
    "d10": m_pulse("環境沒弄好", .75, 1.12),
    "d20": m_shake(.5),
    "e1": m_pulse("？", .6, 1.25),
    "e4": m_hop(.4),
    "e7": m_pulse("五筆紀錄", .75, 1.15),
    "e9": m_pulse("成功為主", .4, 1.15),
    "e13": m_pulse("Codex", .75, 1.15),
    "e14": m_pulse("GeminiCLI", .7, 1.15),
    "e16": m_pulse("？", .5, 1.25),
    "e19": m_pulse("最極端的一格", .6, 1.12),
    "f1": m_pulse("5個→100個", .8, 1.12),
    "f4": m_shake(.7),
    "f5": m_pulse("1個正解", .75, 1.1),
    "f6": m_shake(.6),
    "f12": m_shake(.5),
    "f14": m_pulse("分母變大", .5, 1.1),
    "g8": both(m_pulse("很可能有", .4, 1.15), m_pulse("還不能打包票", .8, 1.12)),
    "g11": m_pulse("每題5次", .5, 1.15),
    "g14": m_pulse("原料", .75, 1.15),
    "g19": both(m_hop(.4), m_hop(.55, i=1)),
    "r1": both(m_hop(.35), m_pulse("看你拿什麼做", .8, 1.12)),
    "r2": m_hop(.5),
    "r4": m_hop(.6),
    "r8": m_pulse("先合併太像的", .6, 1.12),
}
SLOW = {k: 1.6 for k in "h4 h6 b10 c5 c7 c14 c16 c23 c27 d4 d8 d16 e5 e6 e8 e10 e11 e17 e18 e20 f4 f6 f8 f9 f12 f14 f20 g6 g7 g12 g14 g20 g21 r4".split()} | {"h5": 3.6, "f1": 4.2}
SFX = {
    "h2": ("pop", .35), "h4": ("ding", .4), "h5": ("tick", .35), "h6": ("scratch", .35), "h9": ("pop", .35),
    "b6": ("slide", .35), "b9": ("pop", .35), "b10": ("ding", .35), "b14": ("click", .35), "b18": ("thud", .4),
    "c3": ("thud", .35), "c5": ("tick", .4), "c6": ("click", .45), "c11": ("click", .35), "c14": ("thud", .45), "c16": ("ding", .4), "c19": ("click", .35),
    "c23": ("pop", .4), "c27": ("ding", .4), "c33": ("scratch", .35), "d4": ("thud", .4), "d8": ("tick", .4), "d11": ("ding", .35), "d13": ("thud", .35), "d16": ("thud", .35),
    "d18": ("ding", .4), "d19": ("thud", .4), "d21": ("ding", .35), "d23": ("pop", .35), "e3": ("slide", .35), "e5": ("scratch", .4), "e6": ("thud", .35), "e10": ("ding", .4), "e11": ("thud", .45),
    "e15": ("click", .35), "e17": ("click", .4), "e18": ("pop", .35), "f1": ("tick", .35), "f4": ("slide", .35), "f8": ("scratch", .45), "f9": ("ding", .35), "f12": ("slide", .4), "f16": ("click", .35),
    "f20": ("ding", .35), "g5": ("ding", .35), "g7": ("scratch", .4), "g12": ("pop", .35), "g17": ("slide", .3), "g21": ("ding", .4), "r3": ("ding", .35), "r5": ("ding", .35), "r7": ("ding", .35),
}
# 上一站在哪個方向（鏡頭從那裡平移過來）：左右一個背景寬、上下一個背景高
ROUTE = {"sc02": (-18, 0), "sc03": (0, -11), "sc04": (-18, 0), "sc05": (0, -11), "sc06": (-18, 0), "sc07": (0, -11), "sc08": (-18, 0)}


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
            nxt = A(sents[k + 1]["id"], .04) if k + 1 < len(sents) else self.sc["frames"] / fps - 1.2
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
                t0 = A(sid, .04)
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


class Sc07(BoardScene):
    SID = "sc07"


class Sc08(BoardScene):
    SID = "sc08"
    END_BRAND = True
    PLUMB_LAST = True
    def last_hook(self, order):
        pl = next((m for m in order if isinstance(m, Plumb)), None)
        self.pl = pl
        if pl is not None:
            self.lipsync(pl)
            z = self.sc["sentences"][-1]["id"]
            self.at(max(self.A(z, .55), self.f / config.frame_rate + .05), *pl.look(DOWN), run_time=.4)
            self.at(max(self.A(z, .75), self.f / config.frame_rate + .05), *pl.hop(.16), run_time=.45)

    def end_clear(self):
        rest = [m for m in self.cur[1:] if m is not getattr(self, "pl", None)]
        an = [FadeOut(m) for m in rest]
        if getattr(self, "pl", None) is not None:
            an.append(self.pl.animate.shift(UP * 6))
        return an
