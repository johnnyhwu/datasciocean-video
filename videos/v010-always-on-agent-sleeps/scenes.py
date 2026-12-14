"""v010 動畫（引擎沿用 v007～v009）：Dark Terminal Bento 獨立章節舞臺，直接把分鏡（board.py）的每一拍接成動作。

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
    if getattr(a, "travel", False) and getattr(b, "travel", False):
        return abs(a.width - b.width) < .05     # 會移動的主角（木箱、信封）：同一個東西走到新位置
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


def _with_text(mobs, s):
    for m in mobs:
        if any(isinstance(x, Text) and s in x.text for x in m.get_family()):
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


def m_pulse(word, frac=0.7, sc_=1.12):
    """句中強調：找到含 word 的字，放大再回來（保留原色）。"""
    def f(sc, mobs):
        hit = [x for x in _find(mobs, Text) if word in x.text]
        return [(frac, [Indicate(hit[0], scale_factor=sc_)], 0.8, None)] if hit else []
    return f


def m_flash(word, frac=0.4, col=C_INBOX, rt=1.2):
    """一道光繞著含 word 的物件跑一圈（掃描、讀一遍）。"""
    def f(sc, mobs):
        hit = [x for x in _find(mobs, Text) if word in x.text]
        if not hit:
            return []
        box = SurroundingRectangle(hit[0], buff=.12, corner_radius=.08).set_stroke(col, 5)
        return [(frac, [ShowPassingFlash(box, time_width=.5)], rt, None)]
    return f


def m_wiggle(word, frac=0.45):
    """抖一下（扭蛋機轉把手、錶狂跳、保險絲跳下）。"""
    def f(sc, mobs):
        hit = [x for x in _find(mobs, Text) if word in x.text]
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


def m_alarm(frac=0.5):
    """小鬧被叫醒／響鈴：抖一下。"""
    def f(sc, mobs):
        al = next((m for m in mobs if getattr(m, "is_alarm", False)), None)
        if al is None:
            for m in mobs:
                al = next((x for x in m.submobjects if getattr(x, "is_alarm", False)), None)
                if al is not None:
                    break
        if al is None:
            return []
        return [(frac, [Wiggle(al, scale_value=1.08, rotation_angle=.05 * TAU)], 0.8, None)]
    return f


MOTIONS = {
    "c6": both(m_pulse("Day2", .3, 1.25), m_pulse("Day3", .55, 1.25), m_pulse("Day4", .8, 1.25)),   # 成片審：時間在過去
    "e1": both(m_pulse("#engineering", .45)),
    "h2": m_flash("while True", .5, C_STALE, 1.2),
    "h3": m_pulse("失控", .6, 1.15),
    "h5": m_pulse("0 token", .7, 1.15),
    "h6": m_alarm(.3),
    "h7": m_pulse("休眠 ＝ 常態", .6, 1.12),
    "h9": m_pulse("不被駭", .75),
    "a3": m_alarm(.5),
    "a9": m_alarm(.55),
    "a12": m_pulse("收到了！", .6, 1.15),
    "a16b": m_pulse("雜訊", .6),
    "a17": m_pulse("只准一個", .6),
    "a18": m_pulse("1 個回合", .6),
    "a21": m_pulse("同一個漏斗", .6, 1.12),
    "b2": m_pulse("容器被回收", .4),
    "b5": m_flash("讀快取", .45, C_GREEN, 1.2),
    "b6": m_pulse("雞湯 × 1", .7),
    "b9": m_pulse("休眠：計費 0", .4),
    "b10": m_pulse("同時 1% 在動", .7),
    "c2": m_pulse("權限 Hook", .6),
    "c7": m_pulse("paid", .7),
    "c10": m_pulse("refunded", .5),
    "c12": m_pulse("v3 ≠ v4", .6, 1.15),
    "c13": m_pulse("TOCTOU", .4, 1.15),
    "c18": m_pulse("409 Conflict", .5, 1.12),
    "c19": m_pulse("已經過了 72 小時", .55),
    "c21": m_pulse("VOID", .5),
    "d3": m_pulse("重複提醒", .8),
    "d11": m_pulse("已被覆寫", .7),
    "d12": m_pulse("只看到週四", .5),
    "d15b": m_pulse("改期 × 3", .6),
    "d17": m_pulse("寫不進去", .7),
    "e4": m_pulse("我來！", .7),
    "e7": m_pulse("又沒用，又尷尬", .5),
    "e9": m_pulse("漏接", .75),
    "e13": m_pulse("沉默＝合法結果", .5, 1.12),
    "e15": m_pulse("這歸我嗎？", .5),
    "f3b": m_pulse("常駐代理：防內鬼", .6),
    "f5": m_pulse("Bug：0 ✓", .7, 1.15),
    "f6": m_pulse("獎勵駭客", .4),
    "f11": m_pulse("Proxy", .6),
    "f15": m_pulse("斷電", .6),
    "f17": m_pulse("權限：系統外部強制", .6),
}

# 主角走一段路的拍子，給比較長的動作時間
SLOW = {"h4": 1.6, "a10": 1.8, "a21": 1.8, "b7": 1.8, "c6": 1.8, "c15": 1.8, "c23": 1.6, "d4": 1.6, "d10": 1.6, "d13": 1.8,
        "d16": 1.6, "e8": 1.6, "e10": 1.6, "e14": 1.6, "e16": 1.6, "e20": 1.6, "f4": 1.6, "f7": 1.8, "f16": 1.6}

# 轉折點音效（只放在真正的轉折；Agent 聽不到，審查包註明沒經人耳）
SFX = {
    "h3": ("thud", .45), "h5": ("pop", .35), "h7": ("ding", .4), "h8": ("pop", .35),
    "a3": ("tick", .4), "a6": ("pop", .35), "a7": ("pop", .35), "a8": ("pop", .35), "a9": ("pop", .35),
    "a12": ("ding", .4), "a13": ("click", .35), "a16b": ("click", .35), "a17": ("click", .35), "a21": ("ding", .4),
    "b2": ("thud", .45), "b5": ("ding", .4), "b9": ("pop", .35), "b10": ("ding", .4),
    "c2": ("thud", .4), "c10": ("pop", .4), "c11": ("click", .35), "c12": ("scratch", .45), "c13": ("bell", .45),
    "c16": ("thud", .4), "c18": ("thud", .45), "c19": ("ding", .35), "c21": ("scratch", .4), "c22": ("ding", .4),
    "d3": ("pop", .35), "d11": ("click", .4), "d13": ("ding", .35), "d14": ("scratch", .35), "d15b": ("ding", .4), "d17": ("thud", .4),
    "e5": ("thud", .4), "e7": ("scratch", .4), "e13": ("ding", .45), "e15": ("pop", .35),
    "f3b": ("thud", .45), "f5": ("scratch", .4), "f6": ("thud", .4), "f9": ("click", .35), "f11": ("click", .35),
    "f12": ("click", .35), "f15": ("click", .35), "f17": ("ding", .45),
    "g2": ("ding", .4), "g4": ("ding", .4), "g5": ("ding", .4),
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
                self.at(t0, *anims, run_time=min(SLOW.get(sid, 1.1) if k else (2.0 if self.idx else .5), room), sfx=snd[0] if snd else None, gain=snd[1] if snd else 1.0)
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
            small = [x for x in focus if x.width < 4] or [x for x in order if 0.6 < x.width < 4]
            focus = small or focus          # 實測時間軸：大卡片放大 2.5% 會被判成靜止，優先強調小物件
            if not done_mid and dur > 3.6 and focus:
                marks = (0.55,) if dur < 5 else ((0.38, 0.75) if dur < 8 else (0.3, 0.55, 0.8))  # 實測時間軸：靜止 7.1% → 壓低
                for j, fr in enumerate(marks):
                    tt = A(sid, fr)
                    f_ = focus[-1 - (j % len(focus))]
                    if tt + .6 < nxt and tt > self.f / config.frame_rate + .3:
                        self.at(tt, Indicate(f_, scale_factor=1.1 if f_.width < 4 else 1.04), run_time=.6)
            self.last_focus = focus[-1] if focus else None
            if self.PLUMB_LAST and k == len(sents) - 1:
                self.last_hook(order)
        self.cur = cur
        # 場景收尾：v006 的 tail 寫法，最後 0.9 秒前再強調一次這場的主角，接縫空檔才不會太長
        if self.idx + 1 < len(TL_["scenes"]) and getattr(self, "last_focus", None) is not None:
            end = self.sc["frames"] / config.frame_rate
            tt = end - 0.9 - 0.5
            if tt > self.f / config.frame_rate + .02:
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
            self.at(max(self.A(z, .75), self.f / config.frame_rate + .05), *pl.hop(-.22), run_time=.45)

    def end_clear(self):
        rest = [m for m in self.cur[1:] if m is not getattr(self, "pl", None)]
        an = [FadeOut(m) for m in rest]
        if getattr(self, "pl", None) is not None:
            an.append(self.pl.animate.shift(UP * 6))
        return an
