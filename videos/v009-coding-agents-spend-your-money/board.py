"""v009 靜態分鏡：每句一拍，Dark Terminal Bento 獨立章節舞臺（鏡頭 UP*0.95、寬 14）。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v009-coding-agents-spend-your-money \
    PYTHONPATH=lib:videos/v009-coding-agents-spend-your-money \
    uv run python -m manim -qm videos/v009-coding-agents-spend-your-money/board.py Storyboard
  uv run python lib/checks/board.py v009-coding-agents-spend-your-money

每場一個 builder：scNN(k) 回傳第 k 句（0 起算）時畫面上的所有物件；builder 內用句子 ID 判斷（S.on("a7")）。
之後動畫（scenes.py）沿用同一套 builder 當關鍵影格。
"""
from world import *  # noqa: F401,F403
import kit as _k


class _Seq:
    """把第 k 句換成句子 ID 判斷：on(sid) ＝ 已經講到（含）這一句；only(a, b) ＝ 在 a 與 b 之間（含 a、不含 b）。"""

    def __init__(self, scid, k):
        sc = next(s for s in _k._SCRIPT["scenes"] if s["id"] == scid)
        self.ids = [s["id"] for s in sc["sentences"]]
        self.k = k
        self.sid = self.ids[k]

    def i(self, sid):
        if sid not in self.ids:
            raise KeyError(f"分鏡用到不存在的句子 ID：{sid}")
        return self.ids.index(sid)

    def on(self, sid):
        return self.k >= self.i(sid)

    def only(self, a, b=None):
        return self.on(a) and (b is None or not self.on(b))

    def at(self, *sids):
        return self.sid in sids


def dim(m, op=0.25):
    m.set_opacity(op)
    return m


def plumb_at(p, scale=0.38, curled=False, lit=False, mood="neutral"):
    pl = Plumb(scale, top_y=4.9).place(p)
    pl.set_mood(mood)
    if curled:
        pl.rope.become(pl._question_rope())
    if lit:
        pl.halo.set_opacity(1)
        pl.rays.set_opacity(1)
    return pl


def title_pill(text, x, col=C_BLUE):
    """章節膠囊同一列的來源標題（不參與整場縮放）。"""
    g = pill_badge(text, col, 0.16, 0.040, C_WHITE, P(x, 3.35))
    g.is_badge = True
    return g


def caption(text, pos, col=C_WHITE, frac=0.040):
    return B(text, frac, col).move_to(pos)



def badge(text, col):
    return chapter_badge(text, col, P(-4.7, 3.35))


def lbl(text, pos, col=C_SUB, bold=False):
    return (B if bold else T)(text, 0.038, col).move_to(pos)


# ============================ sc01 帳單哪一行最大 ============================
def sc01(k):
    S = _Seq("sc01", k)
    out = [dark_canvas(C_CACHE, P(3.5, 1.8))]
    if S.only("h1", "h3"):
        lines = ["$ cat src/utils.py", "$ edit utils.py", "$ pytest tests/"]
        out.append(terminal_window(lines, 5.6, 2.3, P(-3.0, 1.55), C_SUB))
        out.append(printer(P(2.9, 2.75), 4.8))
        rc = receipt(P(2.9, 0.72), shown=0, bars=False, title="TOKEN 帳單")   # 四行等 h3「把帳單拆開」才浮出
        n_ln = 4 if S.on("h2") else 2          # 成片審 must：開場收據一行行吐出（灰色空行，名稱等 h3 才浮出）
        for i in range(n_ln):
            rc.add(RoundedRectangle(corner_radius=0.04, width=3.4 - 0.5 * (i % 2), height=0.16).set_fill("#B8C2D1", 1)
                   .set_stroke(width=0).move_to(P(2.9 - 0.35 - 0.25 * (i % 2), 0.72 + 0.82 - i * 0.62)))
        out.append(rc)
        out.append(meter(P(-3.0, -0.75), 1.0, "wide" if S.on("h2") else "calm", "$ 4.20" if S.on("h2") else "$ 0.85"))
        if S.on("h2"):
            out.append(lbl("計費錶「小計」", P(-5.35, -0.75), C_AMBER, True))
        return out
    if S.only("h3", "h9"):
        out.append(printer(P(-2.4, 2.75), 4.8))
        covered = [n for n, _ in ROWS]
        if S.on("h7"):
            covered = []          # h7 四行全部揭開：cache read 一眼最長
        rc = receipt(P(-2.4, 0.72), covered=covered, hot="output" if S.only("h5", "h7") else None,
                     reveal="cache read" if S.on("h7") else None)
        out.append(rc)
        if S.on("h4") and not S.on("h5"):
            out.append(B("哪一行最大？", 0.046, C_WHITE).move_to(P(3.3, 0.9)))
        if S.on("h6"):
            pt = price_tag("output 單價 ≈ cache read × 80", P(3.25, 2.2))
            out.append(fade(pt, 0.35) if S.on("h7") else pt)
        if S.on("h8"):
            card = bento_card(5.2, 2.3, pos=P(3.45, 0.45))
            ob = Rectangle(width=0.05, height=0.3).set_fill(C_OUT, 1).set_stroke(width=0).move_to(P(1.15, 1.25), aligned_edge=LEFT)
            ib = Rectangle(width=4.3, height=0.3).set_fill(C_CACHE, 0.85).set_stroke(width=0).move_to(P(1.15, 0.2), aligned_edge=LEFT)
            out.append(VGroup(card, ob, lbl("寫 1 個", P(1.95, 1.25), C_OUT, True), ib, B("先讀約 154 個", 0.046, C_CACHE).move_to(P(2.35, 0.68)),
                              lbl("input : output = 153.85 : 1", P(3.3, -0.35))))
        return out
    # h9～h11 扭蛋
    out.append(mini_receipt(P(-4.4, 1.9)))
    out.append(gacha(P(-0.6, 0.9), 1.1))
    out.append(lbl("同模型・同一題・跑 4 次", P(-0.6, -1.25)))
    if S.on("h10"):
        for x, h, c, t in [(0.95, 0.11, C_SUB, "最便宜"), (2.65, 0.22, C_WHITE, "平均 ×2"), (4.1, 3.3, C_AMBER, None)]:
            out.append(bill_strip(P(x, 2.45), h, c, w=0.7))
            if t:
                out.append(lbl(t, P(x, 2.45 - h - 0.4), c, True))
        out.append(B("最貴：極端 ×30", 0.044, C_AMBER).move_to(P(4.1, -1.4)))
    else:
        for i, c in enumerate([C_SUB] * 4):
            out.append(capsule(P(1.7 + 0.75 * i, -0.6), c, 0.8))
    if S.on("h11"):
        out.append(plumb_at(P(5.6, 0.6), 0.36, curled=True))
    return out


# ============================ sc02 最便宜的，變成最貴的 ============================
def sc02(k):
    S = _Seq("sc02", k)
    out = [dark_canvas(C_CACHE, P(-3.5, 1.8)), badge("01・最便宜的，變成最貴的", C_CACHE)]
    if S.only("a1", "a6"):
        card = bento_card(11.6, 4.2, pos=P(0, 0.6))
        g = VGroup(card)
        # 8 個小機器人，各自面前一疊題目卡
        for i in range(8):
            x = -4.55 + 1.3 * i
            g.add(mini_icon("bot", P(x, 1.75), C_CACHE, 1.1))
            for j in range(3):
                g.add(RoundedRectangle(corner_radius=0.03, width=0.62, height=0.4).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 1.2)
                      .move_to(P(x + 0.05 * j, 0.85 - 0.06 * j)))
        g.add(lbl("8 款模型", P(-3.9, 2.45), C_WHITE, True), lbl("各解 500 題", P(0, 2.45), C_WHITE, True))
        g.add(big_stamp("每題 ×4", C_CACHE, P(4.1, 2.45), -8, 0.040))
        if True:
            g.add(big_stamp("專家篩過", C_GREEN, P(-2.6, 0.05), -6, 0.038), lbl("SWE-bench Verified", P(-2.6, -0.6), C_GREEN))
            for i in range(9):
                g.add(Line(P(1.6, -0.45 + 0.07 * i), P(4.9, -0.2 + 0.07 * i)).set_stroke(C_CACHE, 2, 0.4 + 0.06 * i))
            g.add(B("16,000 條軌跡", 0.042, C_CACHE).move_to(P(3.3, -0.95)))
        out.append(g if S.on("a2") else fade(g, 0.28))     # 成片審 must：頻道介紹句時實驗陣列已暗著進場，不留空舞臺
        return out
    if S.only("a6", "a10"):
        row = VGroup(*[mini_icon("bot", ORIGIN, C_DIM, 0.6) for _ in range(8)]).arrange(RIGHT, buff=0.25).move_to(P(0, 2.45))
        out.append(VGroup(row, lbl("OpenHands", P(3.6, 2.45), C_CACHE, True)))
        card = bento_card(11.6, 2.7, pos=P(0, 0.2))
        g = VGroup(card)
        g.add(terminal_window(["$ pytest"], 1.9, 0.9, P(-4.55, 0.85), C_SUB))
        n = 6 if S.at("a6") else 11
        g.add(history_bar(P(-3.0, 0.85), n, label=None))
        g.add(lbl("歷史", P(-2.7, 0.15), C_CACHE))
        if S.on("a7"):
            g.add(Arrow(P(1.5, 0.15), P(4.6, 0.15), buff=0, stroke_width=4).set_color(C_CACHE), lbl("只增不減（append-only）", P(3.05, -0.4), C_CACHE, True))
        out.append(g)
        return out
    if S.only("a10", "a8"):
        card = bento_card(11.0, 4.3, pos=P(0, 0.6))
        g = VGroup(card)
        base = -1.15
        g.add(Line(P(-4.6, base), P(4.6, base)).set_stroke(C_SUB, 2))
        g.add(Square(0.22).set_fill(C_SUB, 0.95).set_stroke(width=0).move_to(P(-3.3, base + 0.11)), lbl("單輪程式推理", P(-3.3, base - 0.35)))
        g.add(lbl("× 1", P(-3.3, base + 0.55), C_SUB, True))
        if S.on("a12"):
            g.add(Rectangle(width=0.5, height=0.45).set_fill(C_SUB, 0.9).set_stroke(width=0).move_to(P(-0.3, base + 0.225)),
                  lbl("多輪程式對話", P(-0.3, base - 0.35)), lbl("× 1200", P(-0.3, base + 0.8), C_WHITE, True))
        if S.on("a11"):
            bar = Rectangle(width=1.1, height=3.6).set_fill(C_CACHE, 0.85).set_stroke(width=0).move_to(P(3.0, base + 1.8))
            g.add(bar, lbl("agent 動手做", P(3.0, base - 0.35)), B("× 3500", 0.050, C_WHITE).move_to(P(3.0, base + 1.2)))
            g.add(*[Line(P(2.4, base + 3.2 + d), P(3.6, base + 3.35 + d)).set_stroke(DARK_BG, 6) for d in (0, 0.18)])
        out.append(g)
        return out
    if S.only("a8", "a13"):
        card = bento_card(11.6, 4.0, pos=P(0, 0.55))
        g = VGroup(card)
        g.add(history_bar(P(-4.6, 1.95), 13, label=None), lbl("只增不減的歷史", P(-3.2, 1.35), C_CACHE, True))
        g.add(lbl("這集的數字，都建立在這個前提上", P(2.6, 1.35), C_SUB))
        for i, (kind, nm) in enumerate([("tree", "樹狀搜尋"), ("db", "RAG 式記憶"), ("bots", "多代理協作")]):
            x = -3.6 + 3.6 * i
            g.add(mini_icon(kind, P(x, 0.25), C_WHITE, 1.3 if kind == "bots" else 1.0), lbl(nm, P(x, -0.4), C_WHITE))
            g.add(B("≠", 0.050, C_RED).move_to(P(x - 1.1, 0.25)))
        g.add(B("換架構，數字不能直接搬", 0.044, C_RED).move_to(P(0, -1.05)))
        out.append(g)
        return out
    if S.only("a13", "a16"):
        out.append(receipt(P(-2.6, 0.75), bars=True, hot="cache read" if S.on("a14") else None))
        if S.on("a14"):
            out.append(history_bar(P(1.5, 1.6), 8, label=None))
            out.append(B("↻", 0.050, C_CACHE).move_to(P(5.3, 1.6)))
            out.append(lbl("每一輪再讀一次", P(3.2, 0.35), C_CACHE))
        if S.on("a15"):
            out.append(pill_badge("單價最便宜", C_CACHE, 0.2, 0.040, C_WHITE, P(3.2, -0.55)))
        return out
    if S.only("a16", "a23"):
        tilt = 0.0
        left = right = None
        if S.on("a19"):
            left = coin_pile(P(0, 0), 6, 5, 0.085, C_CACHE)
            tilt = 0.32
        if S.on("a20"):
            right = coin_pile(P(0, 0), 1, 3, 0.15, C_OUT)
            tilt = 0.24
        bal = balance(P(-0.2, 0.55), tilt, 5.0, left, right)
        out.append(bal)
        if S.on("a17"):
            out.append(price_tag("回顧 1 字 = 1 元", P(-4.2, 2.45), C_CACHE))
            out.append(price_tag("寫 1 字 = 80 元", P(3.8, 2.45), C_OUT))
        if S.at("a18"):
            out.append(history_bar(P(-5.5, -1.45), 9, w_cell=0.3, label=None))
            out.append(lbl("15 萬字", P(-4.3, -0.7), C_CACHE, True))
        if S.on("a19"):
            out.append(lbl("15 萬元", P(-4.5, -0.75), C_CACHE, True))
        if S.on("a20"):
            out.append(lbl("500 字 × 80 元 = 4 萬元", P(3.6, -1.35), C_OUT, True))
        if S.on("a21"):
            out.append(lbl("回顧 > 寫作", P(-4.5, -1.4), C_AMBER, True))
        if S.on("a22"):
            out.append(B("↻ ↻ ↻", 0.050, C_CACHE).move_to(P(-4.7, 0.95)))
        return out
    # a23～a27 雪球＋每回合重讀量的階梯（兩個一起長＝面積二次方）
    sl = slope(P(0.4, 0.55), 7.6, 3.0, 4)
    out.append(sl)
    a, b = sl.a, sl.b
    stage = {"a23": 0, "a24": 1, "a25": 2, "a26": 3, "a27": 3}[S.sid]
    rs = [0.18, 0.36, 0.62, 0.95]
    ts = [0.06, 0.35, 0.62, 0.9]
    for i in range(stage + 1):
        t = ts[i]
        q = a + (b - a) * t
        n = (b - a) / np.linalg.norm(b - a)
        nrm = np.array([-n[1], n[0], 0])
        sb = snowball(q + nrm * rs[i], rs[i], layers=i + 1)
        out.append(sb if i == stage else fade(sb))
    mood = {0: "calm", 1: "calm", 2: "wide", 3: "tired"}[stage]
    out.append(meter(P(5.2, 2.2), 0.7, mood, ["$ 0.10", "$ 0.40", "$ 1.20", "$ 4.20"][stage]))
    for i in range(1, 5):
        q = a + (b - a) * (i / 5)
        out.append(lbl(f"回合 {i * 5}", q + P(-0.25, -0.5)))
    if S.on("a24"):
        nb = [0, 3, 6, 9, 9][min(stage + 1, 4)] if stage < 3 else 10
        st = VGroup(*[Rectangle(width=0.2, height=0.1 + 0.11 * i).set_fill(C_CACHE, 0.85).set_stroke(width=0) for i in range(nb)])
        st.arrange(RIGHT, buff=0.06, aligned_edge=DOWN).move_to(P(-4.6, -0.8), aligned_edge=DOWN + LEFT)
        out.append(VGroup(st, lbl("每回合要重讀的歷史", P(-4.0, -1.25), C_SUB)))
    if S.on("a26"):
        out.append(lbl("總和＝二次方成長", P(-4.8, 0.7), C_CACHE, True))
    if S.on("a27"):
        out.append(mini_receipt(P(2.6, 2.2)))
    return out


# ============================ sc03 帳單上的尖峰，猜得到 ============================
def sc03(k):
    S = _Seq("sc03", k)
    out = [dark_canvas(C_AMBER, P(3.5, 1.8)), badge("02・帳單上的尖峰，猜得到", C_AMBER)]
    if S.on("b12"):
        card = bento_card(12.0, 3.4, pos=P(0, 0.7))
        g = VGroup(card, lbl("換個角度：數回合，不看錢｜另一條 Claude Sonnet 4.5 軌跡", P(0, 1.95)))
        lit = []
        if S.on("b13"):
            lit.append("Fix")
        if S.on("b14"):
            lit.append("Explore")
        rib = phase_ribbon(P(0, 0.85), 11.2, lit)
        g.add(rib)
        if S.on("b15"):
            ex, fx = rib.segs["Explore"], rib.segs["Fix"]
            br = Line(ex.get_corner(DL) + DOWN * 0.18, fx.get_corner(DR) + DOWN * 0.18).set_stroke(C_AMBER, 3)
            g.add(br, pill_badge("≈ 2/3 的回合", C_AMBER, 0.2, 0.040, C_WHITE, br.get_center() + DOWN * 0.42))
            g.add(lbl("Setup 9.98%｜Validate 16.59%｜Closeout 9.53%", P(0, -0.55)))
        if S.on("b15b"):
            ex, fx = rib.segs["Explore"], rib.segs["Fix"]
            xb = (ex.get_right()[0] + fx.get_left()[0]) / 2
            g.add(DashedLine(P(xb, 1.55), P(xb, 0.45)).set_stroke(C_CTRL, 4))
            g.add(lbl("第一招在這裡動手", P(xb + 2.2, 1.45), C_CTRL, True))
        out.append(g)
        return out
    card = bento_card(12.0, 4.3, pos=P(0, 0.6))
    g = VGroup(card)
    g.add(lbl("一次真實執行・逐回合成本", P(-3.6, 2.4)))
    if S.on("b2"):
        col_map = None
        if S.on("b8"):
            col_map = [C_WHITE, C_OUT if S.on("b9") else C_SUB, C_WHITE, C_OUT if S.on("b9") else C_SUB]
        elif S.on("b6"):
            col_map = [C_WHITE, C_WHITE, C_RED if S.on("b7") else C_SUB, C_WHITE if S.on("b7") else C_SUB]
        e = ekg(P(0, 0.45), 10.6, 1.7, spikes=4 if S.on("b4") else 0, base_h=0.8 if S.on("b3") else 0.2,
                cols=col_map, grey=not S.on("b6"), cut=0 if S.on("b11") else None)
        g.add(e)
        if S.on("b6"):
            icons = [("file", "讀大檔"), ("newfile", "建新檔"), ("log", "錯誤 log"), ("sum", "總結")]
            for i, (kind, nm) in enumerate(icons):
                if i >= 2 and not S.on("b7"):
                    break
                tp = e.spike_tops[i] if i != 0 or not S.on("b11") else e.spike_tops[0] + UP * 0.45
                # 成片審第 2 輪 must：圖示與標籤一律收在尖峰紙帶框內（右邊兩根放尖峰左側，不貼外卡右緣）
                iy = min(tp[1] + 0.38, e[0].get_top()[1] - 0.32)
                ip = P(tp[0], iy)
                g.add(mini_icon(kind, ip, C_RED if kind == "log" else C_WHITE, 0.8))
                lb_ = lbl(nm, ip, C_RED if kind == "log" else C_SUB)
                side = LEFT if i == 3 else RIGHT
                lb_.next_to(mini_icon(kind, ip, C_WHITE, 0.8), side, buff=0.18)
                g.add(lb_)
        if S.on("b3") and not S.on("b6"):
            g.add(lbl("cache read 基線", P(3.2, -0.15), C_CACHE, True))
        if S.on("b8") and not S.on("b10"):
            g.add(pill_badge("白＝input 吃重", C_WHITE, 0.16, 0.038, C_WHITE, P(1.0, 2.4)))
            if S.on("b9"):
                g.add(pill_badge("橘＝output 吃重", C_OUT, 0.2, 0.038, C_WHITE, P(4.5, 2.4)))
        if S.on("b10"):
            for i, nm in enumerate(["讀檔", "建檔", "跑測試", "總結"]):
                x = e.spike_tops[i][0]
                pb = pill_badge(nm, C_GREEN if S.on("b11") else C_SUB, 0.16, 0.038, C_WHITE, P(x, -1.05))
                g.add(DashedLine(P(x, -0.45), P(x, -0.8)).set_stroke(C_SUB, 1.5), pb)
        if S.on("b11"):
            x0 = e.spike_tops[0][0]
            g.add(DashedLine(e.spike_tops[0] + LEFT * 0.45, e.spike_tops[0] + RIGHT * 0.45).set_stroke(C_AMBER, 3))
            g.add(lbl("剪矮", e.spike_tops[0] + RIGHT * 0.9, C_AMBER, True))
            g.add(pill_badge("可預測・可迴避", C_AMBER, 0.2, 0.040, C_WHITE, P(3.6, 2.4)))
    else:
        g.add(printer(P(-4.0, 1.6), 3.2))
    out.append(g)
    if S.at("b5"):
        out.append(meter(P(5.2, 2.0), 0.5, "wide", "$ 2.40"))
    elif not S.on("b5"):
        out.append(meter(P(5.2, 2.0), 0.5, "calm", "$ 0.90"))
    return out


# ============================ sc04 花越多，不代表做越好 ============================
def sc04(k):
    S = _Seq("sc04", k)
    out = [dark_canvas(C_RED, P(3.5, 1.8)), badge("03・花越多，不代表做越好", C_RED)]
    if S.only("c14", "c22"):
        top = ["view src/api.py", "edit src/api.py", "run tests  ✓"]
        bot = ["view utils.py", "view io.py", "edit utils.py", "view utils.py",
               "edit utils.py", "view tests/", "view utils.py", "edit utils.py"]
        out.append(VGroup(pill_badge("精準型", C_GREEN, 0.2, 0.040, C_WHITE, P(-5.4, 2.55)),
                          lbl("GPT-5・GPT-5.2", P(-3.25, 2.55))))
        out.append(action_scroll(P(-4.4, 1.45), top, 3.4, C_GREEN))
        # 冗餘型先以低調骨架佔位（講到 c16 才點亮），版面一開始就平衡
        red = VGroup(pill_badge("冗餘型", C_LOOP, 0.2, 0.040, C_WHITE, P(0.85, 2.55)),
                     lbl("Qwen3-Coder・Kimi-K2・Claude Sonnet 4", P(3.2, -1.5)))
        hl = (3, 4, 6, 7) if S.on("c17") else ()
        scr = action_scroll(P(3.2, 0.52), bot, 5.0, C_LOOP, hl=hl)
        if not S.on("c16"):
            red, scr = fade(red, 0.22), fade(scr, 0.22)
        out.append(red)
        out.append(scr)
        if S.on("c17"):
            out.append(VGroup(B("一半是", 0.044, C_LOOP), B("重看重改", 0.044, C_LOOP), lbl("8 行裡 4 行（50%）", ORIGIN, C_LOOP))
                       .arrange(DOWN, buff=0.08).move_to(P(-1.05, 0.95)))
            out.append(Arrow(P(0.05, 0.95), P(0.6, 0.95), buff=0, stroke_width=4).set_color(C_LOOP))
        if S.on("c18"):
            q = VGroup(lbl("「這題我", ORIGIN, C_DIM), lbl("做不出來」？", ORIGIN, C_DIM)).arrange(DOWN, buff=0.06).move_to(P(-1.05, -0.55))
            bub = RoundedRectangle(corner_radius=0.3, width=q.width + 0.5, height=q.height + 0.35).set_stroke(C_WHITE, 2, 0.7).move_to(q)
            tail = Polygon(bub.get_right() + UP * 0.12, bub.get_right() + DOWN * 0.12, bub.get_right() + RIGHT * 0.35).set_stroke(C_WHITE, 2, 0.7)
            out.append(VGroup(bub, q, tail))
        if S.on("c19"):
            out.append(meter(P(-4.4, -0.5), 0.55, "panic", "$ 99.9"))
        return out
    if S.only("c9", "c22"):
        # 鬼打牆特寫：左、中兩卡收成左側小縮圖
        thumbs = VGroup(
            VGroup(bento_card(2.4, 1.7, pos=P(-5.0, 1.75)), gacha(P(-5.0, 1.75), 0.5)),
            VGroup(bento_card(2.4, 1.7, pos=P(-5.0, -0.35)),
                   col_bars(P(-5.0, -0.95), [0.2, 0.75, 0.73, 0.6], [C_GREEN, C_GREEN, C_GREEN, C_RED], 0.3, 0.12)))
        out.append(fade(thumbs, 0.35))
        R = VGroup(bento_card(8.6, 4.3, pos=P(1.6, 0.6)))
        ft = file_tree(P(-0.2, 1.0), hot="utils.py", names=("src/", "  models.py", "  utils.py", "  io.py", "tests/"))
        R.add(ft)
        if S.on("c10"):
            R.add(footprints(ft.hot, 3 if not S.on("c11") else 4))
            R.add(lbl("重複 view／modify ↑", P(-0.6, -1.3), C_LOOP))
            R.add(meter(P(4.6, 1.85), 0.6, "sweat", "$ 6.80"))
        if S.on("c11"):
            R.add(B("鬼打牆", 0.050, C_LOOP).move_to(P(2.75, 0.95)))
        if S.on("c12"):
            R.add(VGroup(pill_badge("view", C_LOOP, 0.14, 0.038, C_WHITE), B("⇄", 0.044, C_LOOP), pill_badge("edit", C_LOOP, 0.14, 0.038, C_WHITE))
                  .arrange(RIGHT, buff=0.15).move_to(P(2.75, 0.2)))
        if S.on("c13"):
            for j in range(3):
                R.add(Text("Error: AssertionError", font=MONO, font_size=18, color=C_RED).set_opacity(1 - 0.3 * j).move_to(P(3.3, -0.55 - 0.32 * j)))
        out.append(R)
        return out
    cards = [bento_card(3.9, 4.2, pos=P(x, 0.55)) for x in (-4.1, 0, 4.1)]
    # 左：扭蛋與收據
    L = VGroup(cards[0], gacha(P(-5.05, 1.1), 0.75))
    hs = [0.12, 0.18, 0.24, 2.6]
    for i, h in enumerate(hs):
        L.add(bill_strip(P(-4.15 + 0.48 * i, 2.35), h, C_RED if i == 3 else C_SUB))
    L.add(lbl("平均 2 倍｜極端 30 倍", P(-4.1, -1.2), C_RED, True))
    if S.on("c23"):
        L.add(big_stamp("故障訊號", C_AMBER, P(-3.8, 0.2), -12, 0.046))
    out.append(L if S.only("c1", "c4") or S.on("c22") else fade(L))
    # 中：成功率
    M = VGroup(cards[1], lbl("成功率（形狀示意）", P(0, 2.3)))
    if S.on("c4"):
        if S.on("c6"):
            hs = [0.45, 1.85, 1.8, 1.45 if S.on("c7") else 0]
        else:
            hs = [0, 0, 0, 0]
        cols = [C_GREEN, C_GREEN, C_GREEN, C_RED]
        bars = col_bars(P(0, -0.75), hs, cols, 0.55, 0.32, ["最省", "偏省", "偏貴", "最貴"])
        M.add(bars)
        if S.on("c8"):
            M.add(VMobject().set_points_as_corners([t + UP * 0.12 for t in bars.tops]).set_stroke(C_WHITE, 2.5))
        if S.on("c5"):
            M.add(lbl("控制題目與模型", P(0, 1.85)))
    out.append(M if S.only("c4", "c9") or S.on("c22") else fade(M))
    # 右：檔案樹與腳印（c22 回到三卡）
    R = VGroup(cards[2])
    if S.on("c22"):
        ft = file_tree(P(3.55, 1.25), hot="utils.py", names=("src/", "  models.py", "  utils.py", "tests/"))
        R.add(ft, B("鬼打牆", 0.044, C_LOOP).move_to(P(4.1, -0.75)))
    out.append(fade(R) if S.on("c22") else R)
    if S.on("c22"):
        out.append(plumb_at(P(5.55, 0.25), 0.22, lit=True, mood="wow"))
    return out


# ============================ sc05 為什麼沒辦法先報價 ============================
def sc05(k):
    S = _Seq("sc05", k)
    out = [dark_canvas(C_EST, P(3.5, 1.8)), badge("04・為什麼沒辦法先報價", C_EST)]
    if S.at("d1"):
        slip = RoundedRectangle(corner_radius=0.05, width=4.2, height=2.6).set_fill(PAPER, 0.97).set_stroke(width=0).move_to(P(0, 0.6))
        out.append(VGroup(slip, T("報價單", 0.044, INK).move_to(P(0, 1.5)), T("金額：＿＿＿＿", 0.040, INK).move_to(P(0, 0.4))))
        return out
    if S.only("d2", "d15"):
        Lc = bento_card(6.4, 4.4, pos=P(-3.1, 0.5))
        L = VGroup(Lc)
        if S.on("d3"):
            stick = [("< 15 分", C_GREEN), ("15 分～1 小時", C_AMBER), ("> 1 小時", C_RED)]
            ys = [2.0, 1.2, 0.4]
            rng = np.random.default_rng(3)
            for i, ((t, c), y) in enumerate(zip(stick, ys)):
                if S.on("d4") or i == 0:
                    L.add(pill_badge(t, c, 0.2, 0.038, C_WHITE, P(-4.95, y)))
                if S.on("d5"):
                    for xx in rng.uniform(-3.25, -0.9, 6) + i * 0.32:
                        L.add(Dot(P(xx, y), radius=0.06, color=C_WHITE))
            if S.on("d5"):
                L.add(lbl("實際 token →", P(-2.4, 2.45)))
            if S.on("d6"):
                L.add(gauge01(P(-1.9, -0.65), 0.32, 3.0, C_EST, "0.32"))
                L.add(lbl("0＝毫無關係・1＝完全一致", P(-3.1, -1.4)))
            if S.on("d8"):
                L.add(Dot(P(-0.55, ys[0]), radius=0.12, color=C_RED), lbl("6.7%", P(-0.55, ys[0] + 0.4), C_RED))
            if S.on("d9"):
                L.add(DashedLine(P(-2.0, 0.15), P(-2.0, 2.15)).set_stroke(C_RED, 2))
        else:
            for i in range(3):
                L.add(RoundedRectangle(corner_radius=0.06, width=2.4, height=1.4).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 1.5)
                      .move_to(P(-3.3 + 0.18 * i, 0.4 - 0.15 * i)))
        out.append(L if not S.on("d11") else fade(L))
        if S.on("d11"):
            Rc = bento_card(5.4, 4.4, pos=P(3.3, 0.5))
            R = VGroup(Rc)
            if S.at("d11", "d12"):
                R.add(mini_icon("person", P(2.1, 1.25), C_WHITE, 1.3), mini_icon("bot", P(4.5, 1.25), C_EST, 1.6))
                R.add(B("難", 0.044, C_AMBER).move_to(P(2.1, 2.25)), B("難", 0.044, C_AMBER).move_to(P(4.5, 2.25)))
                if S.on("d12"):
                    R.add(lbl("邏輯繞", P(2.1, 0.2)), lbl("找程式碼", P(4.5, 0.2)))
            else:
                note = sticky_note("改個名字", P(2.0, 1.8))
                R.add(note, call_chain(note.get_right(), 12, 4, 0.82, 0.62, lit=12 if S.on("d14") else 0, origin=P(2.85, 1.15)))
                R.add(lbl("藏在深呼叫鏈・散在十幾個檔案", P(3.3, -1.3)))
                if S.on("d14"):
                    R.add(meter(P(1.55, 0.35), 0.5, "panic", "$ 9.40"))
            out.append(R)
        return out
    if S.only("d15", "d27"):
        A = VGroup(bento_card(3.9, 4.4, pos=P(-4.1, 0.5)), estimator(P(-4.1, 1.55), 0.9))
        if S.on("d16"):
            A.add(lbl("grep / find / cat ✓", P(-4.1, 0.5), C_GREEN), lbl("跑現有測試 ✓", P(-4.1, 0.08), C_GREEN))
        if S.on("d17"):
            A.add(lbl("改 code・建測試 ✗", P(-4.1, -0.34), C_RED), lbl("commit ✗", P(-4.1, -0.76), C_RED))
            slip = RoundedRectangle(corner_radius=0.04, width=1.3, height=0.42).set_fill(PAPER, 0.97).set_stroke(width=0).move_to(P(-4.1, -1.22))
            A.add(slip, T("報價單", 0.038, INK).move_to(slip))
        out.append(A if S.only("d15", "d20") else fade(A))
        if S.on("d18"):
            Bc = VGroup(bento_card(3.9, 4.4, pos=P(0, 0.5)))
            if S.on("d20"):
                Bc.add(scatter_under(P(0.1, 0.3), 3.0, 2.6), lbl("完美校準", P(0, 2.3)))
            else:
                Bc.add(gauge01(P(0, 1.2), 0.39, 2.6, C_EST, "0.39"), lbl("最佳：Sonnet 4.5", P(0, 0.4)), lbl("（output token）", P(0, -0.0)))
                if S.on("d19"):
                    slip = RoundedRectangle(corner_radius=0.04, width=0.9, height=0.5).set_fill(PAPER, 0.97).set_stroke(width=0).move_to(P(-1.05, -0.65))
                    Bc.add(slip, T("報價", 0.038, INK).move_to(slip), meter(P(0.75, -0.65), 0.55, "sweat", "$ 9.0"),
                           lbl("實際一路超過報價", P(0, -1.3), C_RED))
            out.append(Bc if S.only("d18", "d22") else fade(Bc))
        if S.on("d22"):
            real = 0 if not S.on("d24") else 1 if S.at("d24") else 2
            C = VGroup(bento_card(3.9, 4.4, pos=P(4.1, 0.5)), route_map(P(4.1, 0.75), 3.3, 2.6, real=real, logs=S.on("d25")))
            if S.on("d23") and not S.on("d26"):
                C.add(lbl("讀 2 檔→改對", P(4.1, -0.85), C_GREEN), lbl("→通過→收工", P(4.1, -1.25), C_GREEN))
            if S.on("d25"):
                C.add(lbl("實際路徑", P(4.1, 2.3), C_RED))
            if S.on("d26"):
                C.add(Line(P(2.5, -0.85), P(3.1, -0.85)).set_stroke(C_GREEN, 8), lbl("理想", P(3.55, -0.85), C_GREEN),
                      Line(P(2.5, -1.3), P(5.7, -1.3)).set_stroke(C_RED, 8), lbl("實際", P(5.55, -0.95), C_RED))
            out.append(C)
        return out
    # d27～d32 估價單 vs 施工單
    card = bento_card(8.6, 4.4, pos=P(1.3, 0.5))
    g = VGroup(card)
    items = [("GPT-5.2", 0.05, C_GREEN), ("Sonnet 4.5", 0.32, C_SUB)]
    if S.on("d29"):
        items += [("Sonnet 3.7", 2.29, C_RED), ("Sonnet 4", 2.09, C_RED)]
    if S.on("d28"):
        eb = est_bars(P(-2.2, -0.6), items, 0.85, 0.5, 1.05)
        g.add(eb, lbl("估價成本 ÷ 任務成本", P(-0.6, 2.3)))
        g.add(DashedLine(P(-1.8, eb.unit_y), P(4.6, eb.unit_y)).set_stroke(C_WHITE, 1.5, 0.5))
    else:
        g.add(est_bars(P(-2.2, -0.6), [], 0.85))
    if S.on("d29"):
        g.add(pill_badge("估價比施工還貴", C_AMBER, 0.2, 0.040, C_WHITE, P(3.6, 2.3)))
    out.append(g)
    side = VGroup(gacha(P(-4.95, 1.2), 0.7))
    if S.on("d32"):
        slip = RoundedRectangle(corner_radius=0.05, width=2.2, height=1.3).set_fill(PAPER, 0.97).set_stroke(width=0).move_to(P(-4.95, -0.9))
        side.add(slip, T("固定報價", 0.038, INK).move_to(slip.get_center() + UP * 0.25), big_stamp("碰壁", C_RED, P(-4.95, -1.2), -8, 0.040))
    out.append(side if S.on("d31") else fade(side))
    return out


# ============================ sc06 算不準，就邊跑邊管 ============================
def sc06(k):
    """點亮哪一招，那張卡就放大成主舞臺；其餘兩招收成左側小縮圖。"""
    S = _Seq("sc06", k)
    out = [dark_canvas(C_CTRL, P(-3.5, 1.8)), badge("05・算不準，就邊跑邊管", C_CTRL)]
    if S.on("e2"):
        out.append(pill_badge("我們的設計｜非論文實測", C_SUB, 0.12, 0.038, C_SUB, P(3.9, 3.35)).set(is_badge=True))
    heads = ["① Context 垃圾回收", "② 動作感知熔斷器", "③ 風險分級＋動態預算"]
    SHORT_HEADS = [["① Context", "垃圾回收"], ["② 動作感知", "熔斷器"], ["③ 風險分級", "＋動態預算"]]
    act = 0 if S.only("e4", "e12") else 1 if S.only("e12", "e20") else 2 if S.on("e20") else -1
    if act < 0:
        for i, x in enumerate((-4.1, 0, 4.1)):
            out.append(fade(VGroup(bento_card(3.9, 4.3, pos=P(x, 0.62)), B(heads[i], 0.038, C_CTRL).move_to(P(x, 2.4)))))
        return out
    # 左側縮圖：另外兩招
    others = [i for i in range(3) if i != act]
    for j, i in enumerate(others):
        y = 1.6 - 2.05 * j
        th = VGroup(*[B(t, 0.038, C_CTRL) for t in SHORT_HEADS[i]]).arrange(DOWN, buff=0.1)
        out.append(fade(VGroup(bento_card(2.5, 1.75, pos=P(-4.95, y)), th.move_to(P(-4.95, y)))))
    cx = 1.45
    g = VGroup(bento_card(8.9, 4.3, pos=P(cx, 0.62)), B(heads[act], 0.044, C_CTRL).move_to(P(cx, 2.38)))
    if act == 0:
        if S.only("e4", "e5"):
            g.add(snowball(P(cx, 0.6), 0.95, layers=4))
        elif S.at("e5"):
            g.add(snowball(P(cx - 2.6, 0.6), 0.8, layers=4))
            book = VGroup(Rectangle(width=0.9, height=1.1).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2),
                          *[Line(P(-0.3, y), P(0.3, y)).set_stroke(C_SUB, 1.5) for y in (0.3, 0.1, -0.1, -0.3)]).move_to(P(cx - 0.3, 0.75))
            grid = VGroup(*[Square(0.34).set_fill(C_CTRL, 0.5 if (r + c) % 2 else 0.15).set_stroke(C_CTRL, 1.5) for r in range(2) for c in range(3)])
            grid.arrange_in_grid(2, 3, buff=0.08).move_to(P(cx + 2.7, 0.75))
            g.add(book, lbl("只能往後寫的日誌", P(cx - 0.3, -0.25)), Arrow(P(cx + 0.45, 0.75), P(cx + 1.95, 0.75), buff=0, stroke_width=4).set_color(C_CTRL),
                  grid, lbl("可清理的記憶體", P(cx + 2.7, -0.25), C_CTRL, True))
        else:
            xb = cx - 0.9
            g.add(DashedLine(P(xb, 1.85), P(xb, -1.05)).set_stroke(C_SUB, 2), lbl("Explore", P(xb - 1.7, 1.85)), lbl("Fix", P(xb + 0.9, 1.85)))
            if S.on("e8"):
                g.add(snowball(P(xb - 1.7, 0.6), 0.8), lbl("150k", P(xb - 1.7, 0.6), C_WHITE, True))
                g.add(Arrow(P(xb - 0.75, 0.6), P(xb + 0.45, 0.6), buff=0, stroke_width=4).set_color(C_CTRL))
                g.add(snowball(P(xb + 0.9, 0.6), 0.3), lbl("15k", P(xb + 0.9, 0.0), C_WHITE, True))
            elif S.on("e7"):
                g.add(snowball(P(xb - 1.7, 0.6), 0.8, layers=3))
                g.add(snowball(P(xb + 0.9, 0.6), 0.35, layers=2), lbl("錯誤原因・檔案行數", P(xb + 0.9, -0.2), C_WHITE))
            else:
                g.add(snowball(P(xb - 1.7, 0.6), 0.8, layers=4))
            chips = VGroup(*[VGroup(RoundedRectangle(corner_radius=0.06, width=1.0, height=0.42).set_fill(C_CACHE, 0.2).set_stroke(C_CACHE, 1.5),
                                    Text(t, font=MONO, font_size=20, color=C_CACHE)) for t in ("cat", "grep")])
            for c in chips:
                c[1].move_to(c[0])
            if S.at("e6"):
                chips.arrange(DOWN, buff=0.18).move_to(P(cx + 2.9, 0.9))
                g.add(chips, lbl("削下來", P(cx + 2.9, -0.1), C_SUB))
            if S.at("e9"):
                cells = VGroup()
                for i in range(6):
                    ghost = Rectangle(width=0.26, height=1.1).set_stroke(C_CACHE, 1.2, 0.5)
                    fill = Rectangle(width=0.26, height=0.22).set_fill(C_CACHE, 0.85).set_stroke(width=0)
                    cells.add(VGroup(ghost, fill.align_to(ghost, DOWN)))
                cells.arrange(RIGHT, buff=0.12).move_to(P(cx + 2.9, 0.6))
                g.add(cells, lbl("每回合 cache read", P(cx + 2.9, -0.3), C_CACHE))
            if S.on("e10"):
                chips.arrange(RIGHT, buff=0.18).move_to(P(cx + 2.9, 1.3))
                g.add(chips)
                g.add(SurroundingRectangle(chips[1], color=C_AMBER, buff=0.08, corner_radius=0.06), lbl("後來才發現重要？", P(cx + 2.9, 0.65), C_AMBER))
            if S.on("e11"):
                g.add(fridge(P(cx + 2.9, -0.4)))
    elif act == 1:
        tr = 1 if S.only("e16", "e19") else None
        bb = breaker_box(P(cx - 2.15, 0.6), ["同檔 > 80%", "traceback > 90%", "上限 例如 $8"], tr, 4.0)
        g.add(bb if not S.only("e16", "e19") else bb)
        hi = {"e13": [0], "e14": [1, 2]}.get(S.sid, [])
        for h in hi:
            bb[1][h][2].set_color(C_AMBER)
        if S.at("e16b"):
            for r in bb[1]:
                g.add(pill_badge("可調", C_SUB, 0.1, 0.038, C_SUB, P(cx + 0.45, r.get_center()[1])))
        wx = cx + 2.4
        if S.at("e13"):
            ft = Text("utils.py", font=MONO, font_size=24, color=C_WHITE).move_to(P(wx, 0.9))
            g.add(ft, footprints(ft, 3), lbl("5 回合裡 > 80% 碰同檔", P(wx, -0.15), C_AMBER))
        if S.at("e14"):
            for j in range(3):
                g.add(Text("Traceback … line 42", font=MONO, font_size=18, color=C_RED).set_opacity(1 - 0.25 * j).move_to(P(wx, 1.75 - 0.32 * j)))
            g.add(meter(P(wx - 0.4, 0.0), 0.55, "sweat", "$ 8.00"), DashedLine(P(wx + 0.35, 0.35), P(wx + 0.35, -0.35)).set_stroke(C_RED, 3),
                  lbl("$8", P(wx + 0.7, 0.0), C_RED, True))
        if S.at("e16", "e16b"):
            g.add(meter(P(wx, 0.6), 0.6, "tired", "$ 4.20"), lbl("斷電，錶停住", P(wx, -0.3), C_SUB, True))
            g.add(B("啪！跳閘", 0.044, C_RED).move_to(P(cx - 2.15, -1.05)))
        if S.on("e17"):
            g.add(printer(P(wx, 1.4), 2.4))
            if S.at("e17"):
                g.add(lbl("先不判 FAIL", P(wx, 0.6), C_SUB, True))
        if S.on("e18"):
            g.add(print_page("一頁總結：卡在哪裡", P(wx, 0.65)), mini_icon("person", P(wx, -0.55), C_WHITE, 1.0))
        if S.on("e19"):
            g.add(lbl("一句指引就救回", P(wx, -1.15), C_CTRL, True))
    else:
        on = 0 if S.on("e22") else None
        g.add(traffic_light(P(cx - 3.3, 0.85), on, 0.95))
        if S.at("e20"):
            slip = RoundedRectangle(corner_radius=0.05, width=2.2, height=0.8).set_fill(PAPER, 0.97).set_stroke(width=0).move_to(P(cx, 0.9))
            g.add(VGroup(slip, T("金額：？", 0.038, INK).move_to(slip)), lbl("不報金額", P(cx, 0.0), C_RED, True))
        if S.on("e21") and not S.on("e26"):
            g.add(mini_icon("bot", P(cx - 2.0, 1.4), C_CTRL, 1.1), lbl("先派 GPT-5.2 偵察", P(cx + 0.4, 1.55), C_WHITE), lbl("估價開銷約 5%", P(cx + 0.4, 1.1), C_CTRL))
        if S.at("e22"):
            g.add(lbl("只回報：低・中・高", P(cx - 0.6, 0.35), C_WHITE, True))
        if S.on("e23") and not S.on("e24"):
            g.add(Arrow(P(cx - 2.85, 0.35), P(cx + 0.9, 0.05), buff=0, stroke_width=3).set_color(C_GREEN),
                  pill_badge("綠：背景直接跑", C_GREEN, 0.18, 0.038, C_WHITE, P(cx + 2.4, 0.05)))
            dt = T("紅：設定止損金額？", 0.038, C_WHITE)
            dlg = RoundedRectangle(corner_radius=0.08, width=dt.width + 0.5, height=0.75).set_fill(CARD_BG2, 1).set_stroke(C_RED, 2).move_to(P(cx + 2.4, -0.95))
            g.add(Arrow(P(cx - 2.85, 0.15), P(cx + 2.4 - dlg.width / 2 - 0.1, -0.95), buff=0, stroke_width=3).set_color(C_RED), dlg, dt.move_to(dlg))
        if S.at("e24"):
            blocks = VGroup(*[Square(0.22 + 0.14 * i).set_fill(C_CTRL, 0.6).set_stroke(width=0) for i in range(4)]).arrange(RIGHT, buff=0.2, aligned_edge=DOWN)
            blocks.move_to(P(cx + 1.0, -0.55))
            g.add(blocks, lbl("只看順序 ✓", P(cx + 1.0, -1.15), C_GREEN, True))
        if S.on("e26"):
            v = 0.7 if not S.on("e28") else 0.12
            gp = P(cx - 1.4, 0.1)
            g.add(fuel_gauge(gp, v, 0.85), lbl("剩餘預算", gp + DOWN * 0.45))
            if S.on("e27") and not S.on("e28"):
                g.add(beam(gp + RIGHT * 0.95, cx + 3.3, 0.85), lbl("剩一半以上：整個 repo grep", P(cx + 1.3, -1.2), C_AMBER, True))
            if S.on("e28"):
                g.add(beam(gp + RIGHT * 0.95, cx + 2.6, 0.22), lbl("剩不到兩成：只看局部", P(cx + 1.3, -1.2), C_SUB, True))
    out.append(g)
    return out


# ============================ sc07 三句帶走 ============================
def sc07(k):
    S = _Seq("sc07", k)
    out = [dark_canvas(C_GREEN, P(0, 1.8)), badge("3 句帶走", C_GREEN)]
    txt = [["帳單大頭是重讀歷史", "不是寫 code"], ["異常高消耗", "是鬼打牆訊號"], ["人和模型都估不準", "邊跑邊設上限"]]
    cols = [C_CACHE, C_LOOP, C_EST]
    need = ["f2", "f4", "f5"]
    for i, (lines, col) in enumerate(zip(txt, cols)):
        x = -3.8 + 3.8 * i
        on = S.on(need[i])
        g = VGroup(bento_card(3.5, 4.0, stroke=col if on else CARD_STROKE, pos=P(x, 0.55)), num_badge(f"0{i + 1}", col, P(x - 1.35, 2.1)))
        if on:
            g.add(VGroup(*[B(l, 0.038, C_WHITE) for l in lines]).arrange(DOWN, buff=0.14).move_to(P(x, -0.55)))
            if i == 0:
                g.add(mini_receipt(P(x - 0.55, 1.0), 1.9), snowball(P(x + 1.0, 0.95), 0.5 if S.on("f3") else 0.28, layers=3).set_fill(C_CACHE, 0.6))
            elif i == 1:
                g.add(gacha(P(x - 1.05, 0.95), 0.45))
                ft = Text("utils.py", font=MONO, font_size=16, color=C_WHITE).move_to(P(x + 0.32, 0.95))
                g.add(ft, footprints(ft, 2))
            else:
                g.add(sticky_note("報價?", P(x - 0.8, 0.95), C_EST), fuel_gauge(P(x + 0.85, 0.75), 0.5, 0.5))
        out.append(g)
    if S.on("f6"):
        out.append(plumb_at(P(6.05, -1.2), 0.24, mood="happy"))
    return out
def card_rect(top):
    """頂層物件裡的卡片底框（寬 ≥ 2.5、高 ≥ 1.4、看得見），沒有就回 None。和 kit._containment_check 同一套判斷。"""
    if isinstance(top, Plumb) or getattr(top, "nocheck", False):
        return None
    rs = [m for m in top.family_members_with_points() if isinstance(m, (Rectangle, RoundedRectangle))
          and not getattr(m, "nocheck", False) and m.width >= 2.5 and m.height >= 1.4
          and (m.get_stroke_opacity() > 0.05 or m.get_fill_opacity() > 0.05)]
    return max(rs, key=lambda r: r.width * r.height) if rs else None


def containerize(out):
    """v007 版面規範：中心落在卡片裡的頂層物件，一律併進那張卡的同一個 VGroup。"""
    res = list(out)
    i = 0
    while i < len(res):
        c = card_rect(res[i])
        if c is not None:
            x0, y0 = c.get_corner(DL)[:2]
            x1, y1 = c.get_corner(UR)[:2]
            grab = []
            for u in res[i + 1:]:
                if isinstance(u, Plumb) or getattr(u, "nocheck", False) or getattr(u, "fixed_layout", False):
                    continue
                cx, cy = u.get_center()[:2]
                if x0 < cx < x1 and y0 < cy < y1 and u.width < c.width and u.height < c.height:
                    grab.append(u)
            if grab:
                t = res[i] if type(res[i]) is VGroup else VGroup(res[i])
                for u in grab:
                    res.remove(u)
                    t.add(u)
                res[i] = t
        i += 1
    return res


FIT_BOX = (-6.2, 6.2, -1.62, 2.86)
NOFIT = {"sc07"}
RECENTER = {"sc01", "sc03", "sc05", "sc06"}   # 每拍再垂直置中（子舞臺一拍一換、上下空間差很多的場）   # x0, x1, y0, y1：卡片與道具可用區（章節膠囊在上方、字幕區在下方）
_FIT = {}


def _body(out):
    return [m for m in out[1:] if not getattr(m, "is_badge", False) and not isinstance(m, Plumb)]


def _fit_for(scid, fn):
    """整場用同一個縮放與位移（取所有拍的聯集外框），讓每章填滿可用區、拍與拍之間不會忽大忽小。"""
    if scid in _FIT:
        return _FIT[scid]
    if scid in NOFIT:
        _FIT[scid] = (1.0, ORIGIN, ORIGIN)
        return _FIT[scid]
    n = len(next(s for s in _k._SCRIPT["scenes"] if s["id"] == scid)["sentences"])
    xs0, xs1, ys0, ys1 = [], [], [], []
    for k in range(n):
        for m in _body(fn(k)):
            xs0.append(m.get_left()[0]); xs1.append(m.get_right()[0])
            ys0.append(m.get_bottom()[1]); ys1.append(m.get_top()[1])
    if not xs0:
        _FIT[scid] = (1.0, ORIGIN, ORIGIN)
        return _FIT[scid]
    x0, x1, y0, y1 = min(xs0), max(xs1), min(ys0), max(ys1)
    X0, X1, Y0, Y1 = FIT_BOX
    sc = min((X1 - X0) / (x1 - x0), (Y1 - Y0) / (y1 - y0), 1.35)
    c_from = P((x0 + x1) / 2, (y0 + y1) / 2)
    c_to = P((X0 + X1) / 2, (Y0 + Y1) / 2)
    _FIT[scid] = (sc, c_from, c_to)
    return _FIT[scid]



def _boxed(fn, scid):
    def run(k):
        out = fn(k)
        sc, cf, ct = _fit_for(scid, fn)
        body = _body(out)
        for m in body:
            m.scale(sc, about_point=cf).shift(ct - cf)
        if scid in RECENTER and body:
            top = max(m.get_top()[1] for m in body)
            bot = min(m.get_bottom()[1] for m in body)
            Y0, Y1 = FIT_BOX[2], FIT_BOX[3]
            badges = [m for m in out if getattr(m, "is_badge", False)]
            tb = max([m.get_top()[1] for m in badges], default=Y1)
            dy = (2 * CAM[0][1] - tb - bot) if badges else (Y0 + Y1) / 2 - (top + bot) / 2
            dy = max(min(dy, Y1 - top), Y0 - bot)
            for m in body:
                m.shift(UP * dy)
        for m in out:
            if getattr(m, "is_badge", False):
                m.fixed_layout = True
        return containerize(out)
    return run


BUILDERS = {k: _boxed(f, k) for k, f in {"sc01": sc01, "sc02": sc02, "sc03": sc03, "sc04": sc04, "sc05": sc05,
                                       "sc06": sc06, "sc07": sc07}.items()}


class Storyboard(Board):
    ONLY = os.environ.get("BOARD_ONLY", "")

    def construct(self):
        self.camera.background_color = DARK_BG
        for sc in _k._SCRIPT["scenes"]:
            fn = BUILDERS.get(sc["id"])
            if fn is None or (self.ONLY and sc["id"] not in self.ONLY.split(",")):
                continue
            for k, s in enumerate(sc["sentences"]):
                self.clear()
                for m in fn(k):
                    self.add(m)
                self.beat(f"{s['id']}-{sc['id']}", s.get("visual", ""), cam=CAM)
