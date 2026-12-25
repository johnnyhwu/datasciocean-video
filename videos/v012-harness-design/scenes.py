"""v012 動畫（引擎沿用 v007～v011）：Dark Terminal Bento 獨立章節舞臺，直接把分鏡（board.py）的每一拍接成動作。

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
    return [x for x in _find(mobs, Text) if w in x.text and x.get_center()[1] < 2.9]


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


def m_pulse(word, frac=0.7, sc_=1.12):
    """句中強調：找到含 word 的字（或包住它的膠囊），放大再回來（保留原色）。"""
    def f(sc, mobs):
        hit = _hits(mobs, word)
        return [(frac, [Indicate(_host(mobs, hit[0]), scale_factor=sc_)], 0.8, None)] if hit else []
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


def m_bot(frac=0.5):
    """機器人被點名／冒汗：抖一下。"""
    def f(sc, mobs):
        bt = next((m for m in mobs if getattr(m, "is_bot", False)), None)
        if bt is None:
            for m in mobs:
                bt = next((x for x in m.submobjects if getattr(x, "is_bot", False)), None)
                if bt is not None:
                    break
        if bt is None:
            return []
        return [(frac, [Wiggle(bt, scale_value=1.08, rotation_angle=.04 * TAU)], 0.8, None)]
    return f


MOTIONS = {
    "h2": m_pulse("69.4%", .7, 1.2),
    "h3": m_pulse("$1.11／題", .6, 1.15),
    "h4": both(m_pulse("10.2%", .6, 1.25), m_bot(.75)),
    "h5": m_pulse("同一刀", .4, 1.2),
    "h6": m_pulse("看模型", .7, 1.2),
    "h7": both(m_pulse("動作空間", .1), m_pulse("規劃", .3), m_pulse("上下文管理", .5), m_pulse("換模型", .6), m_pulse("換任務", .72), m_pulse("換視窗", .84)),
        "b2": m_pulse("Harness", .4, 1.12),
    "b3": both(m_pulse("① 組輸入", .2), m_pulse("② 執行工具", .5), m_pulse("③ 寫回歷史", .8)),
    "b5": m_pulse("差異來自哪？", .7, 1.15),
    "b9": m_pulse("一次只撥一個", .7, 1.15),
    "b10": both(m_pulse("8 個工具", .55), m_pulse("只給 Bash", .85)),
    "c2": both(m_pulse("先讀後寫", .45), m_pulse("改完自動診斷", .75)),
    "c3": m_pulse("改完自己讀回確認", .75, 1.1),
    "c4": m_pulse("不存在", .8, 1.2),
    "c6": m_pulse("66%", .4, 1.2),
    "c7": both(m_pulse("71 → 15 回合", .3, 1.1), m_pulse("75.4%", .8, 1.2)),
    "c9": m_pulse("對不上", .7, 1.2),
    "c11": both(m_pulse("4 趟來回", .55), m_pulse("1 條指令", .85, 1.15)),
    "c13": both(m_pulse("−32%", .3, 1.15), m_pulse("4.6 → 1.5 次", .8, 1.15)),
    "c14": both(m_pulse("69.4%", .35, 1.15), m_pulse("$1.11", .8, 1.2)),
    "c16": both(m_pulse("+15.0", .15), m_pulse("+1.6", .45), m_pulse("−3.6", .75, 1.2), m_pulse("交叉點", .9, 1.15)),
    "c18": m_pulse("工具集 +23.2", .7, 1.15),
    "c19": m_pulse("Bash +6.7", .7, 1.15),
    "c20": m_pulse("比的是整套介面的總和效應", .8, 1.08),
    "d3": both(m_pulse("① 先寫計畫", .3), m_pulse("一次一項", .7)),
    "d5": both(m_pulse("不寫進歷史", .3), m_pulse("貼在輸入尾端", .75)),
    "d6": m_pulse("5 回合", .7, 1.2),
    "d7": both(m_pulse("68.6%", .3, 1.15), m_pulse("58.4%", .8, 1.15)),
    "d8": m_pulse("太早放棄", .5, 1.2),
    "d10": m_pulse("25.2%", .7, 1.2),
    "d11": m_pulse("$0.09／題", .4, 1.15),
    "d12": m_pulse("鷹架", .6, 1.2),
    "e2": m_pulse("改完一直驗證", .6, 1.12),
    "e4": m_pulse("剪掉的主要是：改檔後的驗證", .5, 1.08),
    "e9": m_pulse("煞車", .8, 1.2),
    "e10": both(m_pulse("為什麼放最後？", .25, 1.15), m_pulse("Prefix Cache：從頭完全相同才能重用", .75, 1.06)),
    "e12": m_pulse("全部命中", .8, 1.15),
    "e13": m_pulse("放在歷史前面：後面 30k～100k tokens 全部失效", .75, 1.06),
    "f3": m_bot(.4),
    "f4": both(m_pulse("前言區", .35), m_pulse("近期視窗", .55), m_flash("中段", .8)),
    "f7": both(m_pulse("超過 60%", .45), m_pulse("超過 85%", .8)),
    "f8": m_pulse("+35.7 百分點", .7, 1.2),
    "f9": both(m_pulse("6.4%", .3, 1.15), m_pulse("51%～66%", .8, 1.15)),
    "f10": both(m_pulse("+2.7 百分點", .3, 1.2), m_pulse("8.7%", .85, 1.2)),
    "f12": m_pulse("不是加分", .75, 1.15),
    "f13": m_pulse("預設套餐：7／8 最省", .75, 1.1),
    "f14": m_pulse("先免費攔下", .5, 1.15),
    "f15": m_pulse("56.3%", .4, 1.2),
    "g1": m_pulse("沒有通用最佳解", .7, 1.12),
    "g2": both(m_pulse("救命", .3, 1.2), m_pulse("省錢", .8, 1.2)),
    "g4": m_pulse("56.3%", .8, 1.2),
    # 1080p 成片：章節膠囊不再被自動強調後，這幾句靜止 5～7 秒，補對準主角的強調（v012 成片審）
    "g3": both(m_flash("$ bash", .3), m_pulse("$ bash", .75, 1.12)),
    "g10": both(m_pulse("每題只跑一次", .45), m_pulse("全是 Python", .8)),
    "g10b": both(m_pulse("尺寸≈能力（粗略）", .35), m_pulse("許多差距不顯著", .75)),
    "g5": m_pulse("約 57%～65%", .75, 1.15),
    "g8": both(m_pulse("沒改檔就結束", .15), m_pulse("重複修補次數", .5), m_pulse("改檔後驗證回合", .85)),
    "g9": m_pulse("A／B", .5, 1.2),
    "g11": m_pulse("自己再驗一次", .8, 1.15),
    "r2": m_pulse("開關方向會翻", .5, 1.1),
    "r4": m_pulse("強模型：打包＋煞車", .5, 1.1),
    "r5": m_pulse("成本失敗點一起看", .7, 1.1),
}

# 主角走一段路的拍子，給比較長的動作時間
SLOW = {"h7": 1.6, "b3": 1.6, "b5": 1.6, "b9": 1.6, "b10": 1.6, "b12": 1.6, "c4": 1.6, "c10": 1.6, "e5": 1.6, "c15": 1.6, "c17": 1.6,
        "c20": 1.6, "d5": 1.6, "d6": 1.6, "d9": 1.6, "d12": 1.6, "e2": 1.6, "e3": 1.6, "e5": 1.6, "e9": 1.6, "e10": 1.6,
        "e13": 1.6, "f3": 1.6, "f4": 1.6, "f7": 1.6, "f8": 1.6, "f12": 1.6, "f13": 1.6, "f15": 1.6, "g1": 1.6, "g4": 1.6,
        "g7": 1.6, "g9": 1.6, "g10": 1.6}

# 轉折點音效（只放在真正的轉折；Agent 聽不到，審查包註明沒經人耳）
SFX = {
    "h2": ("pop", .35), "h3": ("pop", .35), "h4": ("thud", .45), "h5": ("scratch", .4), "h6": ("ding", .4), "h7": ("click", .35),
    "b2": ("click", .35), "b3": ("tick", .35), "b5": ("thud", .4), "b9": ("click", .35), "b10": ("pop", .35), "b11": ("pop", .35),
    "b12": ("pop", .35), "b14": ("slide", .35),
    "c2": ("click", .35), "c3": ("scratch", .35), "c4": ("thud", .4), "c6": ("tick", .35), "c7": ("scratch", .4), "c9": ("thud", .35),
    "c10": ("slide", .35), "c11": ("click", .35), "c13": ("pop", .35), "c14": ("ding", .4), "c16": ("pop", .4), "c18": ("pop", .35),
    "c19": ("pop", .35), "c20": ("click", .35),
    "d1": ("click", .35), "d3": ("tick", .35), "d5": ("slide", .35), "d6": ("thud", .35), "d8": ("thud", .4), "d9": ("pop", .35),
    "d10": ("ding", .4), "d11": ("tick", .35), "d12": ("ding", .4),
    "e2": ("tick", .35), "e3": ("scratch", .4), "e5": ("pop", .4), "e8": ("click", .35), "e9": ("thud", .45), "e10": ("slide", .35),
    "e12": ("ding", .4), "e13": ("scratch", .45), "e14": ("click", .35),
    "f3": ("thud", .45), "f5": ("click", .35), "f6": ("pop", .35), "f7": ("tick", .35), "f8": ("pop", .4), "f10": ("scratch", .4),
    "f12": ("ding", .45), "f13": ("pop", .35), "f15": ("thud", .35),
    "g1": ("ding", .4), "g3": ("pop", .35), "g4": ("thud", .4), "g5": ("thud", .35), "g8": ("tick", .35), "g9": ("click", .35),
    "g11": ("ding", .4),
    "r2": ("ding", .35), "r4": ("ding", .35), "r5": ("ding", .35),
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
            # 場景開頭（k == 0）也先退後進：上一場的膠囊與這一場的膠囊同位置，交叉淡化會疊字（v012 成片審）
            seq = (bool(leave) and bool(rest) and k > 0) or (k == 0 and bool(prev) and bool(rest))
            out_rf = (lambda t: smooth(min(1.0, t / .45))) if seq else smooth
            anims = [FadeOut(o, rate_func=out_rf) for o in leave] + [_morph(o, m) for o, m in trans]
            if k == 0 and prev:
                anims.insert(0, FadeOut(VGroup(*prev), rate_func=out_rf))
            if rest:
                anims.append(LaggedStart(*[_enter(m, big=(m.width > 4)) for m in rest], lag_ratio=.18,
                                         rate_func=((lambda t: max(0.0, (t - .25) / .75)) if k == 0 else (lambda t: max(0.0, (t - .4) / .6))) if seq else linear))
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
            # 章節膠囊（畫面頂端）不當強調對象：只放大膠囊裡的字會破框（v012 成片審）
            focus = [x for x in (rest + [m for _, m in trans]) if x.width < 9 and x.get_center()[1] < 2.9] or \
                [x for x in order if x.width < 9 and x.get_center()[1] < 2.9]
            small = [x for x in focus if x.width < 4] or [x for x in order if 0.6 < x.width < 4 and x.get_center()[1] < 2.9]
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
