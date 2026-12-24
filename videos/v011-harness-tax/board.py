"""v011 靜態分鏡：每句一拍，Dark Terminal Bento 獨立章節舞臺（鏡頭 UP*0.95、寬 14）。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v011-harness-tax \
    PYTHONPATH=lib:videos/v011-harness-tax \
    uv run python -m manim -qm videos/v011-harness-tax/board.py Storyboard
  uv run python lib/checks/board.py v011-harness-tax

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


def badge(text, col):
    return chapter_badge(text, col, P(-4.7, 3.35))






FOOT_Y = -1.81   # 條件標註帶（畫面高 78～82%），在主畫面下緣與字幕區之間


def foot(text, pos, col=C_SUB):
    """細節規格型限定的小字（畫面小字＋說明欄承接）。"""
    m = T(text, 0.038, col).move_to(P(0, FOOT_Y))
    m.is_foot = True
    m.fixed_layout = True
    return m


def vs_card(x, kind, name, price, extra=None, lit=True, mood="neutral", col=C_HARN, y=0.2, w=4.6, h=3.7, sub=None):
    g = VGroup(card(w, h, P(x, y), col if lit else CARD_STROKE))
    g.add(pill_badge(name, col, 0.2, 0.040, C_WHITE, P(x, y + h / 2 - 0.38)))
    g.add(crab(P(x - 0.25, y - 0.5), 0.82, mood, kind))
    if extra:
        g.add(lbl(extra, P(x + 1.45, y + 0.05), C_SUB))
    g.add(big(price, P(x, y - h / 2 + 0.5), C_WHITE, 0.060))
    if sub:
        g.add(lbl(sub, P(x, y - h / 2 + 1.02), C_SUB))
    if not lit:
        fade(g, 0.25)
    return g


# ============================ sc01 同一個模型，換個 Harness ============================
def sc01(k):
    S = _Seq("sc01", k)
    out = [dark_canvas(C_HARN, P(0, 1.8))]
    if S.only("h1", "h5"):
        out.append(lbl("同一個模型：GPT-5.6 Luna・SWE-bench Lite", P(0, 2.62), C_MODEL, True))
        out.append(vs_card(-3.6, "cc", "Claude Code", "$0.152／題", mood="sweat" if S.on("h4") else "neutral"))
        out.append(vs_card(3.6, "pi", "Pi", "$0.030／題", extra="4 個工具", lit=S.on("h2"), mood="happy" if S.on("h4") else "neutral"))
        if S.on("h3"):
            out.append(VGroup(B("≈", 0.07, C_GREEN), B("成功率", 0.040, C_GREEN), B("相近", 0.040, C_GREEN))
                       .arrange(DOWN, buff=0.12).move_to(P(0, 1.15)))
        if S.on("h4"):
            out.append(big("5.1×", P(0, -0.55), C_AMBER, 0.075))
        return out
    # h5～h9：Harness 是什麼
    CS, CY = 1.4, -0.45
    out.append(crab(P(-3.6, CY), CS, "tired" if S.on("h8") else "neutral", "cc"))
    out.append(DashedVMobject(Circle(radius=CS * SHELL_R["cc"] + 0.3), num_dashes=40)
               .set_stroke(C_HARN, 3).move_to(P(-3.6 + 0.28 * CS + CS * SHELL_R["cc"] * 0.35, CY + 0.18 * CS + CS * SHELL_R["cc"] * 0.8)))
    out.append(pill_badge("Harness", C_HARN, 0.2, 0.042, C_WHITE, P(-3.4, -1.6)))
    if S.at("h6"):
        for x, kd, nm in ((1.7, "cc", "Claude Code"), (3.75, "codex", "Codex"), (5.4, "pi", "Pi")):
            out.append(VGroup(shell_icon(kd, P(x, 1.25), 1.0), lbl(nm, P(x, 0.0), C_WHITE, True)))
    if S.at("h7"):
        items = ["給工具", "管上下文", "收拾卡住的指令", "派子代理"]
        shc = np.array([-3.6 + 0.28 * CS + CS * SHELL_R["cc"] * 0.35, CY + 0.18 * CS + CS * SHELL_R["cc"] * 0.8, 0])
        RR = CS * SHELL_R["cc"] + 0.3
        for i, t in enumerate(items):
            pb = pill_badge(t, C_HARN, 0.18, 0.042, C_WHITE, P(2.4, 2.0 - 0.95 * i))
            ang = 0.75 - 0.5 * i
            st = shc + np.array([np.cos(ang), np.sin(ang), 0]) * (RR + 0.05)
            ln = Line(st, pb.get_left() + LEFT * 0.12).set_stroke(C_HARN, 2.5)
            ln.dots_ok = True
            out.append(VGroup(ln, pb))
    if S.on("h8"):
        out.append(pill_badge("錢燒在哪？", C_AMBER, 0.2, 0.052, C_WHITE, P(1.6, 1.3)))
        if S.on("h9"):
            out.append(pill_badge("哪些值得？", C_GREEN, 0.2, 0.052, C_WHITE, P(1.6, -0.2)))
        out.append(plumb_at(P(4.75, 0.2), 0.40, curled=True))
    return out


# ============================ sc02 01・能力看模型，帳單兩邊都有份 ============================
def sc02(k):
    S = _Seq("sc02", k)
    out = [dark_canvas(C_HARN, P(-3.5, 1.8)), badge("01・能力看模型，帳單兩邊都有份", C_HARN)]
    if S.only("b1", "b4"):
        lit = S.on("b2")
        if not S.on("b3"):
            c = crab(P(-3.6, 0.2), 1.7, "neutral", None)
            out.append(c if lit else fade(c, 0.25))
            sh = VGroup(*[shell_icon(kd, P(x, 0.9), 1.0) for x, kd in ((1.2, "cc"), (3.3, "codex"), (5.1, "pi"))])
            out.append(sh if lit else fade(sh, 0.25))
            if lit:
                out.append(pill_badge("模型", C_MODEL, 0.2, 0.046, C_WHITE, P(-3.6, -1.25)))
                out.append(pill_badge("Harness", C_HARN, 0.2, 0.046, C_WHITE, P(3.2, -0.9)))
        else:
            out.append(pill_badge("HarnessTax：蟹不換，只換殼", C_AMBER, 0.18, 0.046, C_WHITE, P(0, 2.35)))
            for x, kd, nm in ((-4.1, "cc", "Claude Code"), (0, "codex", "Codex CLI"), (4.1, "pi", "Pi")):
                out.append(VGroup(card(3.6, 3.2, P(x, -0.05)), crab(P(x - 0.2, -0.22), 0.72, "neutral", kd),
                                  lbl(nm, P(x, -1.2), C_WHITE, True)))
        return out
    if S.only("b4", "b6"):
        g = VGroup(card(5.8, 4.3, P(-3.1, 0.35)), lbl("3 套 Harness", P(-3.1, 2.1), C_HARN, True))
        for x, kd, nm in ((-4.95, "cc", "Claude Code"), (-3.0, "codex", "Codex"), (-1.45, "pi", "Pi")):
            g.add(shell_icon(kd, P(x, 1.15), 0.8), lbl(nm, P(x, 0.25), C_WHITE, True))
        for i in range(8):
            g.add(crab(P(-5.2 + 0.62 * i, -0.75), 0.36, "neutral", None))
        g.add(lbl("× 8 個模型", P(-3.1, -1.4), C_MODEL, True))
        out.append(g)
        r = VGroup(card(5.8, 4.3, P(3.1, 0.35)), big("7,092", P(3.1, 1.25), C_AMBER, 0.08), lbl("次執行", P(3.1, 0.35), C_SUB, True),
                   lbl("短：SWE-bench Lite・TB2", P(3.1, -0.45), C_WHITE, True), lbl("長：TB4・TB-Science", P(3.1, -1.05), C_WHITE, True))
        out.append(r)
        return out
    if S.only("b6", "b9"):
        holm = S.on("b8")
        lit_c = 51 if S.on("b7") else 0
        lit_s = 0 if holm else (2 if S.on("b7") else 0)
        for x, nm, n, txt in ((-3.2, "成本", lit_c, "51／72"), (3.2, "成功率", lit_s, "2／72 → 0" if holm else "2／72")):
            g = VGroup(card(5.6, 3.9, P(x, 0.2)), lbl(nm, P(x - 1.9, 1.8), C_WHITE, True),
                       dot_board(P(x, 0.6), 72, n, cols=12, r=0.09, gap=0.36, col=C_BLUE))
            if S.on("b7"):
                g.add(big(txt, P(x, -1.1), C_BLUE if n else C_SUB, 0.058))
            out.append(g)
        out.append(lbl("72 組配對：同一模型、兩套 Harness", P(0, 2.6), C_SUB, True))
        if holm:
            out.append(foot("更嚴格的 Holm 校正後：成本 37 組、成功率 0 組", P(0, -2.25)))
        return out
    if S.at("b9"):
        g = VGroup(card(10.6, 3.8, P(0, 0.3), C_AMBER))
        g.add(crab(P(-3.9, 1.0), 0.9, "neutral", None), B("能力 → 模型", 0.066, C_WHITE).move_to(P(0.6, 1.05)))
        g.add(crab(P(-3.9, -0.65), 0.9, "neutral", "codex"), B("帳單 → 模型＋Harness", 0.066, C_AMBER).move_to(P(0.6, -0.55)))
        out.append(g)
        return out
    if S.on("b10"):
        rc = VGroup(card(5.0, 4.2, P(-3.4, 0.3), C_AMBER), B("Harness Tax", 0.046, C_AMBER).move_to(P(-3.4, 1.85)))
        if S.on("b11"):
            rc.add(B("貴的 Harness 成本", 0.042, C_WHITE).move_to(P(-3.4, 0.85)),
                   Line(P(-5.0, 0.45), P(-1.8, 0.45)).set_stroke(C_WHITE, 3),
                   B("便宜的 Harness 成本", 0.042, C_WHITE).move_to(P(-3.4, 0.05)),
                   pill_badge("條件：成功率相近", C_GREEN, 0.18, 0.040, C_WHITE, P(-3.4, -1.0)))
        out.append(rc)
        if S.on("b12"):
            ax = VGroup(card(6.4, 4.2, P(3.0, 0.3)), lbl("36 組成功率相近的配對", P(3.0, 1.85), C_WHITE, True))
            x0, x1 = 0.6, 5.5
            def X(v):
                return x0 + (v - 1) / (5.1 - 1) * (x1 - x0)
            axl = Line(P(x0, 0.0), P(x1, 0.0)).set_stroke(C_SUB, 3)
            axl.dots_ok = True
            ax.add(axl)
            for v, t in ((1, "1×"), (5.1, "")):
                ax.add(Line(P(X(v), -0.12), P(X(v), 0.12)).set_stroke(C_SUB, 3))
            ax.add(lbl("1×", P(X(1), -0.45), C_SUB))
            ax.add(Dot(P(X(1.33), 0), radius=0.13, color=C_HARN), B("中位數 1.33×", 0.044, C_HARN).move_to(P(X(1.33) + 0.45, 0.75)))
            if S.on("b13"):
                ax.add(Dot(P(X(5.1), 0), radius=0.16, color=C_AMBER), B("最高 5.1×", 0.050, C_AMBER).move_to(P(X(5.1) - 0.55, -0.85)))
            out.append(ax)
        return out
# ============================ sc03 02・短任務：替沒用到的工具買單 ============================
def sc03(k):
    S = _Seq("sc03", k)
    out = [dark_canvas(C_PREFIX, P(3.5, 1.8)), badge("02・短任務：替沒用到的工具買單", C_PREFIX)]
    if S.only("c1", "c5"):
        on_scale = S.on("c2")
        st = weigh_station(P(3.0, 0.35), 5.0, 4.3, reading="模型 API：無狀態", needle=0.85 if on_scale else 0.0)
        out.append(st)
        cx = 2.4 if on_scale else -3.9
        cr = VGroup(crab(P(cx - 0.2, -0.86), 0.65, "sweat" if on_scale else "neutral", "cc"),
                    scroll(P(cx + 0.95, -1.0), 3 if on_scale else 2, C_HIST, 0.6, 0.12))
        cr.travel = True
        if on_scale and not S.on("c3"):
            pa = pill_badge("指令＋工具定義", C_PREFIX, 0.2, 0.040, C_WHITE, P(-2.6, 0.9))
            pb = pill_badge("歷史", C_HIST, 0.2, 0.040, C_WHITE, P(-2.6, -0.2))
            la = Line(pa.get_right() + RIGHT * 0.1, P(cx + 0.05, -0.35)).set_stroke(C_PREFIX, 2.5)
            lb = Line(pb.get_right() + RIGHT * 0.1, P(cx + 0.55, -0.85)).set_stroke(C_HIST, 2.5)
            la.dots_ok = lb.dots_ok = True
            out.append(VGroup(la, pa, lb, pb, lbl("每叫一次，整包重送", P(-2.6, -1.1), C_SUB)))
        if S.on("c3"):
            rows = [("前綴", C_PREFIX, 0.45), ("累積上下文", C_HIST, 0.45), ("新輸出", C_WHITE, 0.45)] if S.on("c4") else \
                   [("按 token 計費", C_SUB, 0.45)]
            out.append(receipt(P(-3.6, 0.35), rows, 3.6, "帳單"))
        out.append(cr)
        return out
    if S.only("c5", "c7"):
        rows = [("pi", "Pi", "4 個工具", 2.1, "2.1K", 1.6), ("codex", "Codex", "13 個工具", 14.2, "14.2K", 0.35), ("cc", "Claude Code", "23 個工具", 32, "32K", -0.9)]
        g = VGroup(card(12.2, 4.3, P(0, 0.35)))
        for kd, nm, nt, v, vs, y in rows:
            if kd != "pi" and not S.on("c6"):
                continue
            g.add(shell_icon(kd, P(-5.3, y), 0.5 if kd == "cc" else 0.65), lbl(nm, P(-3.45, y + 0.17), C_WHITE, True),
                  lbl(nt, P(-3.45, y - 0.25), C_SUB), hbar(P(-1.9, y), 6.1, v / 32, C_PREFIX, value=vs))
        out.append(g)
        out.append(foot("搭配 Claude Fable 5 的首通請求・SWE-bench Lite", P(0, -2.25 + 0.6)))
        return out
    if S.only("c7", "c9"):
        g = VGroup(card(12.2, 3.6, P(0, 0.5)), lbl("Claude Code 第一通請求：33.5K tokens", P(0, 1.85), C_WHITE, True))
        segs = [(600 / 33500, C_GREEN, None), (6000 / 33500, C_SUB, None), (1 - 6600 / 33500, C_PREFIX if S.on("c8") else C_DIM, None)]
        g.add(token_strip(P(0, 0.6), 11.0, segs, 0.7))
        g.add(lbl("題目 ≈ 600", P(-4.9, -0.25), C_GREEN, True))
        if S.on("c8"):
            g.add(lbl("準則・防呆 ≈ 6K", P(-3.1, -0.85), C_SUB, True), lbl("工具 schema（說明書）", P(2.1, -0.25), C_PREFIX, True))
        out.append(g)
        out.append(foot("SWE-bench Lite", P(0, -1.6)))
        return out
    if S.only("c9", "c13"):
        used = (0, 3, 8, 13, 19) if S.on("c10") else ()
        pulled = 22 if S.on("c12") else None
        wall = VGroup(card(5.8, 4.3, P(-3.1, 0.35), C_PREFIX), lbl("Claude Code：23 個工具", P(-3.1, 2.1), C_WHITE, True),
                      tool_wall(P(-3.1, 0.15), 23, used, 6, 0.48, 0.14, grey=S.on("c11"), pulled=pulled))
        out.append(wall)
        if S.on("c10"):
            r = VGroup(card(5.8, 4.3, P(3.1, 0.35)), lbl("90 次執行", P(3.1, 2.1), C_SUB, True),
                       big("用過：5 個", P(3.1, 1.2), C_GREEN, 0.056))
            if S.on("c11"):
                r.add(lbl("18 個沒用過的定義", P(3.1, 0.25), C_WHITE, True),
                      hbar(P(1.0, -0.4), 3.2, 0.312, C_DIM, value="31.2%"))
            if S.on("c12"):
                r.add(lbl("Workflow 一個", P(3.1, -1.05), C_WHITE, True), hbar(P(1.0, -1.6), 3.2, 0.102, C_AMBER, value="10.2%"))
            out.append(r)
        out.append(foot("Claude Code・Fable 5・SWE-bench Lite", P(0, -2.25)))
        return out
    if S.only("c13", "c15"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)))
        g.add(crab(P(-4.6, 0.6), 1.0, "sweat", "cc"), lbl("Claude Code", P(-4.6, -0.6), C_WHITE, True))
        g.add(crab(P(4.4, 0.6), 1.0, "happy", "pi"), lbl("Pi", P(4.4, -0.6), C_WHITE, True))
        g.add(lbl("≈ 15 次呼叫", P(-4.6, -1.15), C_SUB), lbl("≈ 15 次呼叫", P(4.4, -1.15), C_SUB))
        x = 2 if S.on("c14") else 0
        g.add(coin_stack(P(-1.4, -1.3), 16, C_AMBER, 1.0, 0.16, top_col=C_PREFIX if S.on("c14") else None, top_n=8),
              lbl("$1.33", P(-1.4, 1.5), C_WHITE, True))
        g.add(coin_stack(P(1.4, -1.3), 8, C_AMBER, 1.0, 0.16), lbl("$0.67", P(1.4, 0.2), C_WHITE, True))
        if S.on("c14"):
            g.add(pill_badge("多花的 94%：指令＋工具定義", C_PREFIX, 0.2, 0.042, C_WHITE, P(1.3, 2.1)))
        out.append(g)
        out.append(foot("Claude Code・Fable 5・SWE-bench Lite", P(0, -2.6)))
        return out
    if S.only("c15", "c17"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("提示快取：重複的開頭打折計費", P(0, 2.1), C_WHITE, True))
        g.add(vbar(P(-4.3, -1.3), 2.6, 1.0, C_SUB, 1.1, label="一般輸入價"))
        g.add(vbar(P(-2.4, -1.3), 2.6, 0.09, C_PREFIX, 1.1, label="快取讀取"))
        g.add(B("< 1/10", 0.05, C_PREFIX).move_to(P(-2.4, -0.3)))
        if S.on("c16"):
            for j in range(4):
                g.add(coin_stack(P(1.2 + 1.2 * j, -1.2), 3 + 3 * j, C_PREFIX, 0.8, 0.13))
            g.add(lbl("次數一多 → 還是一座小山", P(2.95, 1.35), C_PREFIX, True))
        out.append(g)
        out.append(foot("Claude Code・Fable 5・SWE-bench Lite", P(0, -2.25)))
        return out
    # c17
    g = VGroup(card(12.2, 4.3, P(0, 0.35), C_SUB_A), lbl("換成 GPT-5.6 Luna", P(0, 2.1), C_WHITE, True))
    g.add(crab(P(-4.0, 0.4), 1.2, "neutral", "cc"))
    for i in range(3 if S.on("c18") else 0):
        g.add(crab(P(-1.7 + 0.85 * i, -0.65), 0.45, "neutral", "pi", col=C_SUB_A))
    g.add(lbl("Claude Code 多花的錢", P(3.0, 1.0), C_WHITE, True))
    if S.on("c18"):
        g.add(hbar(P(1.4, 0.3), 3.6, 0.72, C_SUB_A, value="72%"), lbl("來自 Subagent", P(3.0, -0.4), C_SUB_A, True))
    out.append(g)
    out.append(foot("Claude Code・GPT-5.6 Luna・SWE-bench Lite", P(0, -2.25)))
    return out


# ============================ sc04 03・長任務：歷史越滾越貴 ============================
def sc04(k):
    S = _Seq("sc04", k)
    out = [dark_canvas(C_HIST, P(-3.5, 1.8)), badge("03・長任務：歷史越滾越貴", C_HIST)]
    if S.only("d1", "d3"):
        n = 3 if S.on("d2") else 1
        for i in range(3):
            if i >= n:
                continue
            x = -4.1 + 4.1 * i
            g = VGroup(card(3.7, 4.2, P(x, 0.3), C_HIST if i == n - 1 else CARD_STROKE),
                       lbl(f"第 {i + 1} 輪", P(x, 1.95), C_WHITE, True),
                       crab(P(x - 0.3, -0.8), 0.85, "sweat" if i == 2 else "neutral", "generic"),
                       scroll(P(x + 0.95, -0.55), i * 3 + 2, C_HIST, 0.7, 0.12))
            out.append(g)
        return out
    if S.at("d3"):
        g = VGroup(card(11.6, 4.3, P(0, 0.35)))
        ox, oy = -4.6, -1.3
        g.add(Line(P(ox, oy), P(4.4, oy)).set_stroke(C_SUB, 3), Line(P(ox, oy), P(ox, 1.9)).set_stroke(C_SUB, 3))
        g.add(lbl("輪數", P(4.6, oy - 0.35), C_SUB), lbl("重送的 token", P(ox + 0.9, 2.15), C_SUB))
        g.add(ParametricFunction(lambda t: P(ox + t * 8.5, oy + t * 1.0), t_range=[0, 1]).set_stroke(C_PREFIX, 5))
        g.add(ParametricFunction(lambda t: P(ox + t * 8.5, oy + t * t * 3.1), t_range=[0, 1]).set_stroke(C_HIST, 5))
        g.add(B("前綴 ∝ 輪數", 0.046, C_PREFIX).move_to(P(2.4, -1.0 + 0.1)), B("歷史 ∝ 輪數²", 0.046, C_HIST).move_to(P(0.6, 1.35)))
        out.append(g)
        return out
    if S.only("d4", "d6"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("舉個例子：每輪 +100 tokens，4 輪 → 40 輪", P(0, 2.1), C_WHITE, True))
        g.add(lbl("前綴總量", P(-4.9, 1.05), C_PREFIX, True), hbar(P(-3.6, 1.05), 8.2, 600 / 78000, C_PREFIX, value=""))
        g.add(lbl("重送歷史", P(-4.9, -0.35), C_HIST, True), hbar(P(-3.6, -0.35), 8.2, 600 / 78000, C_HIST))
        if not S.on("d5"):
            g.add(lbl("4 輪", P(-3.0, 0.55), C_SUB), lbl("600", P(-3.0, -0.85), C_SUB))
        else:
            g.add(lbl("4 → 40 輪", P(-2.6, 0.55), C_SUB))
        if S.on("d5"):
            g.remove(*[m for m in g if isinstance(m, VGroup) and len(m) >= 2 and isinstance(m[0], RoundedRectangle) and m[0].height < 0.4])
            g.add(hbar(P(-3.6, 1.05), 8.2, 6000 / 78000, C_PREFIX), hbar(P(-3.6, -0.35), 8.2, 1.0, C_HIST))
            g.add(B("×10", 0.05, C_PREFIX).move_to(P(-1.9, 1.05)), B("600 → 78,000", 0.046, C_WHITE).move_to(P(0.6, -0.95)),
                  B("×130", 0.07, C_AMBER).move_to(P(3.3, -1.15)))
        out.append(g)
        return out
    if S.at("d6"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("長任務題庫 TB4：同一筆工具輸出被送進模型", P(0, 2.1), C_WHITE, True))
        for i in range(9):
            g.add(file_doc(P(-5.0 + 1.0 * i, 0.55), PAPER if i == 0 else C_HIST, 0.9))
        g.add(big("20～112 次", P(0, -1.0), C_HIST, 0.066))
        out.append(g)
        return out
    if S.only("d7", "d10"):
        g = VGroup(card(12.2, 4.2, P(0, 0.45)), lbl("Fable 5・TB4", P(-4.6, 2.15), C_MODEL, True))
        g.add(lbl("輪數", P(1.6, 2.15), C_WHITE, True))
        g.add(hbar(P(-2.6, 1.5), 6.0, 52 / 52 * 0.4, C_SUB, label="Claude Code", value="52"))
        g.add(hbar(P(-2.6, 0.95), 6.0, 40 / 52 * 0.4, C_SUB, label="Pi", value="40"))
        if S.on("d8"):
            g.add(hbar(P(-2.6, 0.15), 6.0, 1.0, C_HIST, label="Claude Code", value="$26.26"))
            g.add(hbar(P(-2.6, -0.4), 6.0, 12.24 / 26.26, C_HIST, label="Pi", value="$12.24"))
        if S.on("d8") and not S.on("d9"):
            g.add(pill_badge("輪數 1.3× → 帳單 2.1×", C_AMBER, 0.18, 0.044, C_WHITE, P(0, -1.15)))
        if S.on("d9"):
            g.add(pill_badge("多花的錢：51% 來自累積上下文", C_HIST, 0.2, 0.042, C_WHITE, P(0, -1.15)))
        out.append(g)
        out.append(foot("這組只比成本，成功率不一定相近", P(0, -2.75)))
        return out
    if S.at("d10"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("歷史裡最肥的：工具輸出成本", P(0, 2.1), C_WHITE, True))
        g.add(VGroup(RoundedRectangle(corner_radius=0.3, width=4.4, height=2.3).set_fill(C_HIST, 0.8).set_stroke(width=0).move_to(P(-3.4, 0.3)),
                     B("Shell 輸出", 0.05, DARK_BG).move_to(P(-3.4, 0.3))))
        g.add(VGroup(RoundedRectangle(corner_radius=0.3, width=3.6, height=2.3).set_fill(C_HIST, 0.6).set_stroke(width=0).move_to(P(0.9, 0.3)),
                     B("讀檔", 0.05, DARK_BG).move_to(P(0.9, 0.3))))
        g.add(VGroup(RoundedRectangle(corner_radius=0.1, width=0.5, height=0.5).set_fill(C_SUB, 0.8).set_stroke(width=0).move_to(P(4.2, 0.3)),
                     lbl("改檔 < 5.1%", P(4.6, -0.3), C_SUB)))
        g.add(big("合計 ≥ 90.7%", P(-1.2, -1.35), C_AMBER, 0.056))
        out.append(g)
        out.append(foot("跨全部 24 組模型 × Harness 組合", P(0, -2.25)))
        return out
    if S.at("d14"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35), C_HIST))
        g.add(crab(P(-4.4, -0.4), 1.0, "sweat", "cc"), scroll(P(-2.55, 0.1), 9, C_HIST, 0.8, 0.13))
        g.add(crab(P(-0.6, -0.4), 1.0, "happy", "pi"), scroll(P(1.0, -0.4), 4, C_HIST, 0.8, 0.13))
        g.add(lbl("Claude Code", P(-3.9, -1.45), C_WHITE, True), lbl("Pi", P(-0.3, -1.45), C_WHITE, True))
        g.add(dim(pill_badge("多跑幾輪", C_SUB, 0.18, 0.044, C_WHITE, P(3.9, 1.0)), 0.35),
              pill_badge("重送歷史", C_HIST, 0.2, 0.050, C_WHITE, P(3.9, -0.3)))
        out.append(g)
        return out
    # d11～d13 截斷
    g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("Codex：每筆工具輸出只留頭尾", P(0, 2.1), C_WHITE, True))
    g.add(lbl("預設 ≈ 10K", P(-4.9, 1.2), C_SUB, True), lbl("Cap：頭尾 2,000", P(4.5, 1.2), C_GREEN, True))
    g.add(token_strip(P(-3.9, 0.45), 1.5, [(1, C_HIST, None)], 0.5), token_strip(P(3.9, 0.45), 1.5, [(1, C_HIST, None)], 0.5))
    if not S.on("d12"):
        g.add(token_strip(P(0, 0.45), 6.3, [(1, C_DIM, None)], 0.5))
        g.add(scissors(P(0, -0.35), 1.3))
    if S.on("d12"):
        g.add(pill_badge("Luna −26%", C_GREEN, 0.2, 0.046, C_WHITE, P(-3.4, -0.6)),
              pill_badge("Sol −14%", C_GREEN, 0.2, 0.046, C_WHITE, P(-0.4, -0.6)),
              pill_badge("Sol 成功率 −5.6 pp", C_RED, 0.18, 0.044, C_WHITE, P(3.6, -0.6)))
        g.add(lbl("觸發 107／180 次執行", P(-3.4, -1.2), C_SUB))
    if S.on("d13"):
        nl = VGroup()
        x0, x1 = 0.9, 5.6
        def X(v):
            return x0 + (v + 16) / 20 * (x1 - x0)
        YL = -1.2
        nll = Line(P(x0, YL), P(x1, YL)).set_stroke(C_SUB, 2.5)
        nll.dots_ok = True
        nl.add(nll)
        nl.add(Rectangle(width=X(2.2) - X(-14.4), height=0.22).set_fill(C_RED, 0.45).set_stroke(width=0).move_to(P((X(2.2) + X(-14.4)) / 2, YL)))
        nl.add(Line(P(X(0), YL - 0.28), P(X(0), YL + 0.28)).set_stroke(C_WHITE, 3.5), Dot(P(X(-5.6), YL), radius=0.1, color=C_RED))
        nl.add(lbl("0", P(X(0) + 0.3, YL - 0.32), C_WHITE))
        g.add(nl)
    out.append(g)
    out.append(foot("30 題 TB2" + ("・95% CI [−14.4, +2.2]" if S.on("d13") else ""), P(0, -2.25)))
    return out


# ============================ sc05 04・早點壓縮，反而更貴 ============================
def sc05(k):
    S = _Seq("sc05", k)
    out = [dark_canvas(C_GREEN, P(3.5, 1.8)), badge("04・早點壓縮，反而更貴", C_GREEN)]
    if S.only("e1", "e3"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)))
        g.add(crab(P(-4.4, -0.6), 1.2, "wow" if not S.on("e2") else "neutral", "generic"), scroll(P(-3.5, 0.7), 6, C_HIST, 1.0, 0.14))
        g.add(compactor(P(0.4, 0.3), 1.2))
        if S.on("e2"):
            g.add(Arrow(P(-2.6, 0.3), P(-0.7, 0.3), buff=0, stroke_width=4, tip_length=0.2).set_color(C_SUB),
                  Arrow(P(1.5, 0.3), P(2.9, 0.3), buff=0, stroke_width=4, tip_length=0.2).set_color(C_SUB),
                  summary_card(P(4.1, 0.3)), lbl("壓縮（Compaction）", P(0.4, 1.85), C_GREEN, True))
        out.append(g)
        return out
    if S.at("e3"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("Claude Code 搭 Opus 5.5・15 道 TB4", P(0, 2.1), C_MODEL, True))
        x0, x1 = -5.2, 5.2
        def X(v):
            return x0 + v / 200 * (x1 - x0)
        g.add(prog_bar(x1 - x0, 0.42, 167 / 200, C_HIST, pos=P(0, 0.4)))
        for v, t, c in ((167, "預設 167K", C_WHITE), (100.8, "100.8K", C_GREEN), (64.8, "64.8K", C_GREEN)):
            g.add(Line(P(X(v), 0.0), P(X(v), 0.85)).set_stroke(c, 4), B(t, 0.042, c).move_to(P(X(v), -0.45)))
        g.add(lbl("門檻往下調 ←", P(-1.6, -1.2), C_GREEN, True))
        out.append(g)
        return out
    if S.only("e4", "e7"):
        cfg = [("預設 167K", "$13.76", "66.7%", None, C_WHITE), ("100.8K", "$23.38", None, "1.70×", C_GREEN), ("64.8K", None, "42.2%", None, C_GREEN)]
        for i, (nm, cost, succ, mul, c) in enumerate(cfg):
            x = -4.1 + 4.1 * i
            lit = i == 0 or (i == 1 and S.on("e5")) or (i == 2 and S.on("e6"))
            g = VGroup(card(3.8, 4.3, P(x, 0.35), c if lit and i else CARD_STROKE), B(nm, 0.046, c).move_to(P(x, 2.05)))
            if lit:
                if cost:
                    g.add(lbl("成本", P(x - 1.15, 1.15), C_SUB), big(cost, P(x + 0.45, 1.15), C_WHITE, 0.05))
                if mul and S.on("e5b"):
                    g.add(big(mul, P(x, 0.3), C_AMBER, 0.06))
                if succ:
                    g.add(lbl("成功率", P(x - 1.05, -0.45), C_SUB), big(succ, P(x + 0.5, -0.45), C_RED if i == 2 else C_WHITE, 0.05))
                if i and S.on("e6"):
                    g.add(stopwatch(P(x - 0.7, -1.3), 0.6, 0.9), lbl("耗時 " + ("1.66×" if i == 1 else "1.56×"), P(x + 0.6, -1.3), C_WHITE, True))
            else:
                fade(g, 0.25)
            out.append(g)
        return out
    if S.only("e7", "e9"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("100.8K 對比預設：每次執行帳單", P(0, 2.1), C_WHITE, True))
        g.add(lbl("快取讀取費", P(-4.4, 1.0), C_WHITE, True), big("−$0.22", P(-1.0, 1.0), C_GREEN, 0.05))
        if S.on("e8"):
            g.add(lbl("輸出費", P(-4.4, -0.05), C_WHITE, True), big("1.98×", P(-1.0, -0.05), C_RED, 0.05),
                  lbl("主代理輪數", P(-4.4, -1.1), C_WHITE, True), big("141 → 177", P(-0.6, -1.1), C_RED, 0.05))
            g.add(crab(P(3.8, -0.3), 1.2, "sweat", "cc"))
        out.append(g)
        return out
    if S.only("e9", "e11"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)))
        g.add(summary_card(P(-3.6, 0.5), 2.6, 1.8, erased=True), lbl("摘要丟了細節", P(-3.6, -0.85), C_WHITE, True))
        g.add(crab(P(0.6, 0.1), 1.0, "tired", "generic"), lbl("重做一部分", P(0.6, -1.2), C_SUB, True))
        if S.on("e10"):
            g.add(VGroup(RoundedRectangle(corner_radius=0.1, width=2.4, height=1.2).set_fill(CARD_BG2, 1).set_stroke(C_DIM, 2.4).move_to(P(4.3, 0.7)),
                         B("快取", 0.046, C_DIM).move_to(P(4.3, 0.7))))
            g.add(big_stamp("失效・重新寫入", C_RED, P(4.0, -0.55), -6, 0.040))
        g.add(lbl("我們的推斷", P(4.6, 2.1), C_SUB))
        out.append(g)
        return out
    # e11～e12
    g = VGroup(card(10.2, 3.2, P(-0.8, 0.85), C_AMBER))
    g.add(B("逃生閥 ✓", 0.07, C_GREEN).move_to(P(-3.0, 1.25)), B("省錢鈕 ✗", 0.07, C_RED).move_to(P(1.5, 1.25)))
    g.add(lbl("上下文快爆掉時才用", P(-3.0, 0.2), C_SUB, True))
    out.append(g)
    if S.on("e12"):
        out.append(note_slip("範圍很窄：1 模型・1 Harness・15 題", P(-0.8, -1.4), C_AMBER))
    out.append(plumb_at(P(5.4, 0.1), 0.38, lit=True, mood="happy"))
    return out


# ============================ sc06 05・愛派工的 Subagent ============================
def sc06(k):
    S = _Seq("sc06", k)
    out = [dark_canvas(C_SUB_A, P(-3.5, 1.8)), badge("05・愛派工的 Subagent", C_SUB_A)]
    if S.at("f1"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("主代理", P(-3.6, -1.3), C_WHITE, True), lbl("子代理：各有獨立上下文", P(2.6, -1.3), C_SUB_A, True))
        g.add(crab(P(-3.8, 0.1), 1.15, "neutral", "cc"))
        for i in range(3):
            g.add(crab(P(0.9 + 1.7 * i, 0.4), 0.7, "neutral", "pi", col=C_SUB_A))
        out.append(g)
        return out
    if S.at("f2"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35), C_HARN), lbl("同一個 Claude Code 殼、同一個子代理工具", P(0, 2.1), C_WHITE, True))
        g.add(shell_icon("cc", P(0, 0.2), 1.6, C_HARN, 0.35))
        g.add(crab(P(-2.2, -0.05), 0.95, "neutral", None), lbl("Claude 系列", P(-2.2, -1.35), C_MODEL, True))
        g.add(crab(P(2.2, -0.05), 0.95, "wow", None, col=C_SUB_A), lbl("GPT-5.6 Sol", P(2.2, -1.35), C_SUB_A, True))
        out.append(g)
        return out
    if S.only("f2b", "f5"):
        for x, nm, n, txt, kd in ((-3.2, "Claude 系列", 7, "≤ 7／63", "neutral"), (3.2, "GPT-5.6 Sol", 63, "63／63", "wow")):
            show = S.on("f3") if n == 7 else S.on("f4")
            g = VGroup(card(5.8, 4.3, P(x, 0.35)), lbl(nm, P(x, 2.1), C_WHITE, True),
                       dot_board(P(x, 0.7), 63, n if show else 0, cols=9, r=0.1, gap=0.34, col=C_SUB_A))
            if show:
                g.add(big(txt, P(x, -1.35), C_SUB_A, 0.056))
            out.append(g)
        out.append(foot("同在 Claude Code 殼裡、同一個子代理工具・TB4（長任務題庫）", P(0, -2.25)))
        return out
    if S.only("f5", "f6"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("同一個 GPT-5.6 Sol・TB4：每次執行", P(0, 2.1), C_WHITE, True))
        w = 7.0
        g.add(lbl("Claude Code", P(-4.6, 1.0), C_WHITE, True), token_strip(P(-3.4 + w / 2, 1.0), w, [(0.376, C_HARN, None), (0.624, C_SUB_A, None)], 0.5),
              lbl("$27.81", P(4.4, 1.6), C_WHITE, True))
        g.add(lbl("Pi", P(-4.6, -0.2), C_WHITE, True), token_strip(P(-3.4 + w * 4.56 / 27.81 / 2, -0.2), w * 4.56 / 27.81, [(1, C_HARN, None)], 0.5),
              lbl("$4.56", P(-1.7, -0.2), C_WHITE, True))
        if S.on("f5b"):
            seg_x = -3.4 + w * 0.376 + w * 0.624 / 2
            g.add(pill_badge("子代理 62.4%", C_SUB_A, 0.2, 0.042, C_WHITE, P(seg_x, 0.35)), big("6.1×", P(1.2, -1.25), C_AMBER, 0.062))
        out.append(g)
        out.append(foot("這組只比成本，成功率不一定相近", P(0, -2.25)))
        return out
    if S.only("f6", "f8"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)))
        g.add(file_doc(P(0, 0.6), PAPER, 1.6))
        for i, (x, y) in enumerate(((-3.6, 1.0), (-3.6, -0.6), (3.6, 1.0), (3.6, -0.6))):
            g.add(crab(P(x, y), 0.6, "neutral", "pi", col=C_SUB_A))
        g.add(lbl("每隻都重付前綴、重新摸索", P(0, -1.35), C_SUB, True))
        out.append(g)
        if S.on("f7"):
            out.append(big_stamp("重讀 73%", C_SUB_A, P(1.5, 1.9), -8, 0.05))
            out.append(foot("GPT-5.6 Sol 的子代理讀檔", P(0, -2.25)))
        return out
    if S.only("f8", "f11"):
        sw = VGroup(card(4.5, 4.3, P(-3.85, 0.35)), lbl("Codex：只改一個元件", P(-3.85, 2.1), C_WHITE, True))
        for i, nm in enumerate(["Subagent", "工具集", "工具描述", "輸出處理"]):
            on = i == 0
            sw.add(toggle(P(-4.8, 1.35 - 0.68 * i), on, None, C_SUB_A), lbl(nm, P(-3.0, 1.35 - 0.68 * i), C_WHITE if on else C_SUB, on))
        if S.on("f10"):
            sw.add(pill_badge("成功率：看不出差異", C_GREEN, 0.2, 0.040, C_WHITE, P(-3.85, -1.35)))
        out.append(sw)
        if S.on("f9"):
            g = VGroup(card(7.4, 4.3, P(2.35, 0.35)), lbl("成本／原版", P(2.35, 2.1), C_WHITE, True))
            for i, (v, nm) in enumerate(((3.0, "TB2・high"), (10.0, "TB2・max"), (14.2, "TB-Sci・max"), (24.1, "SWE-Lite・max"))):
                g.add(hbar(P(2.05, 1.3 - 0.78 * i), 2.4, v / 24.1, C_SUB_A, label=nm, value=f"{v:.1f}×"))
            out.append(g)
        return out
    if S.at("f11"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("子代理再生子代理", P(4.3, 1.75), C_WHITE, True))
        g.add(crab(P(-4.4, 0.4), 1.0, "neutral", "cc"))
        lv = [(-1.6, (1.2, -0.4)), (1.4, (1.6, 0.6, -0.4, -1.4))]
        for x, ys in lv:
            for y in ys:
                g.add(crab(P(x, y), 0.45, "neutral", "pi", col=C_SUB_A))
        g.add(big("78%", P(4.3, 0.75), C_SUB_A, 0.07), lbl("由其他子代理生出", P(4.3, -0.15), C_WHITE, True))
        out.append(g)
        out.append(foot("TB-Science・2,736 個子代理", P(0, -2.25)))
        return out
    if S.at("f12"):
        g = VGroup(card(12.2, 4.3, P(0, 0.35)), lbl("平行跑，換到速度了嗎？", P(0, 2.1), C_WHITE, True))
        g.add(stopwatch(P(-4.3, 0.55), 0.55, 2.0), lbl("原版", P(-4.3, -0.85), C_SUB, True))
        g.add(stopwatch(P(-1.3, 0.55), 0.85, 2.0, C_RED), lbl("鼓勵派工", P(-1.3, -0.85), C_WHITE, True))
        g.add(big("總耗時 +24%～54%", P(3.3, 0.35), C_RED, 0.056))
        out.append(g)
        out.append(foot("SWE-bench Lite・TB2", P(0, -2.25)))
        return out
    # f13～f14
    g = VGroup(card(12.2, 4.3, P(0, 0.35), C_AMBER), lbl("我們的建議", P(0, 2.1), C_WHITE, True))
    g.add(toggle(P(-3.6, 0.9), False, None, C_SUB_A, 2.0), B("Subagent 預設關閉", 0.05, C_WHITE).move_to(P(-3.6, -0.2)))
    on14 = S.on("f14")
    for i, nm in enumerate(["深度", "併發", "預算"]):
        lk = VGroup(lock_icon(P(1.4 + 1.6 * i, 0.9), C_BASIC if on14 else C_DIM, 1.6), lbl(nm, P(1.4 + 1.6 * i, 0.0), C_WHITE if on14 else C_DIM, True))
        g.add(lk)
    g.add(lbl("由 Harness 硬性限制" if on14 else "真的要開的話……", P(3.0, -0.8), C_BASIC if on14 else C_SUB, True))
    out.append(g)
    if S.on("f14"):
        out.append(foot("工程推論：當起點，用自己的任務校準", P(0, -2.25)))
    return out


# ============================ sc07 06・Harness 真正該做的事 ============================
SLOTS = [("① 逾時", C_BASIC), ("② 行程管理", C_BASIC), ("③ 規則下發", C_BASIC)]


def slot_row(lit, y=-1.1, icons=False):
    g = VGroup()
    for i, (nm, c) in enumerate(SLOTS):
        x = -3.9 + 3.9 * i
        on = i in lit
        b = RoundedRectangle(corner_radius=0.16, width=3.2, height=1.0).set_fill(CARD_BG2, 1).set_stroke(c if on else C_DIM, 2.6).move_to(P(x, y))
        g.add(VGroup(b, B(nm, 0.044, C_WHITE if on else C_DIM).move_to(P(x, y))))
    return g


def premises(S, out):
    """兩個前提（結論性限定）：放在第 6 章結尾、回顧之前，貼回開場那張 5.1× 對照。"""
    m = VGroup(card(6.2, 4.3, P(-3.0, 0.35), C_HARN), lbl("開場那一組", P(-4.6, 2.1), C_SUB, True))
    m.add(crab(P(-4.7, 0.55), 0.7, "sweat", "cc"), crab(P(-1.6, 0.55), 0.7, "happy", "pi"))
    m.add(lbl("$0.152", P(-4.5, -0.55), C_WHITE, True), lbl("$0.030", P(-1.5, -0.55), C_WHITE, True), big("5.1×", P(-3.0, -1.3), C_AMBER, 0.05))
    if S.on("b16"):
        m.add(big_stamp("自動跑分", C_RED, P(-1.75, 2.0), -6, 0.042))
    out.append(m)
    out.append(note_slip("前提 1：公開題庫，模型可能練過", P(3.1, 1.75), C_AMBER))
    if S.on("b16"):
        out.append(note_slip("前提 2：沒人在旁邊按確認", P(3.1, 0.75), C_AMBER))
    if S.on("b17"):
        out.append(VGroup(person_icon(P(1.6, -0.75), C_SUB, 1.2),
                          pill_badge("列待辦", C_GREEN, 0.15, 0.040, C_WHITE, P(2.85, -0.45)),
                          pill_badge("要執行嗎？", C_GREEN, 0.15, 0.040, C_WHITE, P(4.75, -0.45)),
                          lbl("真人在用時，可能還值得", P(3.9, -1.3), C_SUB, True)))
    return out


def sc07(k):
    S = _Seq("sc07", k)
    out = [dark_canvas(C_BASIC, P(3.5, 1.8)), badge("06・Harness 真正該做的事", C_BASIC)]
    if S.only("g1", "g3"):
        out.append(crab(P(0, 0.5), 1.1, "neutral", "generic"))
        out.append(slot_row([0, 1, 2] if S.on("g2") else []))
        if S.on("g2"):
            out.append(lbl("系統基本功：模型自己顧不到的地方", P(0, 2.62), C_BASIC, True))
        return out
    if S.only("g3", "g7"):
        l = VGroup(card(5.9, 4.3, P(-3.1, 0.35), C_RED if S.on("g4") else CARD_STROKE), lbl("Pi：bash 沒有預設逾時", P(-3.1, 2.1), C_WHITE, True),
                   terminal_spin(P(-3.1, 0.85), 4.6, 1.3, "lean verify"))
        if S.on("g4"):
            l.add(stopwatch(P(-4.3, -0.7), 0.95, 1.4), big("卡住 7.5 小時", P(-2.4, -0.7), C_RED, 0.05))
        out.append(l)
        if S.on("g5"):
            r = VGroup(card(5.9, 4.3, P(3.1, 0.35), C_GREEN), lbl("Claude Code：預設 2 分鐘逾時", P(3.1, 2.1), C_WHITE, True),
                       terminal_spin(P(3.1, 0.85), 4.6, 1.3, "wait loop" if not S.on("g6") else "", spin=False),
                       lbl("5 次等待迴圈・2 次被收回", P(3.1, -0.3), C_SUB, True), big("卡死 0 次", P(3.1, -1.1), C_GREEN, 0.05))
            out.append(r)
        if S.on("g6"):
            out[-1].add(big_stamp("Harness 強制收回", C_BASIC, P(3.1, 0.75), -4, 0.040))
        return out
    if S.only("g7", "g10"):
        l = VGroup(card(5.9, 4.3, P(-3.1, 0.35)), lbl("Claude Code・Codex", P(-3.1, 2.1), C_WHITE, True))
        swept = S.on("g8")
        l.add(server_box(P(-3.6, 0.6), not swept), lbl("套件伺服器：收工後要活著", P(-3.1, -0.55), C_SUB))
        if swept:
            l.add(broom(P(-2.1, 0.7), 1.2))
        if S.on("g9"):
            l.add(big("失敗 17／48", P(-3.1, -1.3), C_RED, 0.05))
        out.append(l)
        if S.on("g9"):
            r = VGroup(card(5.9, 4.3, P(3.1, 0.35), C_GREEN), lbl("Pi：沒有清理背景行程", P(3.1, 2.1), C_WHITE, True),
                       server_box(P(3.1, 0.6), True), big("通過 24／24", P(3.1, -1.3), C_GREEN, 0.05))
            out.append(r)
        return out
    if S.only("g10", "g15"):
        top = VGroup(card(12.2, 1.3, P(0, 2.1)), crab(P(-5.25, 1.84), 0.3, "neutral", "cc"),
                     rule_card(P(-2.75, 2.1), "禁止上網找解答"))
        if S.on("g14"):
            top.add(lbl("我們認為：規則由 Harness 統一下發", P(2.4, 2.1), C_BASIC, True))
        elif S.on("g11"):
            top.add(lbl("寫給子代理的提示詞：重述禁令", P(1.75, 2.1), C_SUB), big("24%", P(5.05, 2.1), C_BASIC, 0.05))
        out.append(top)
        if S.on("g12"):
            l = VGroup(card(5.9, 2.8, P(-3.1, -0.25), C_GREEN), lbl("提示詞有禁令：187 個", P(-3.1, 0.75), C_WHITE, True))
            for i in range(5):
                l.add(crab(P(-4.9 + 0.85 * i, -0.05), 0.36, "neutral", "pi", col=C_SUB_A))
            l.add(big("抓取 0", P(-3.1, -1.12), C_GREEN, 0.05))
            out.append(l)
        if S.on("g13"):
            r = VGroup(card(5.9, 2.8, P(3.1, -0.25), C_RED), lbl("沒有禁令：680 個", P(3.1, 0.75), C_WHITE, True))
            for i in range(5):
                r.add(crab(P(1.3 + 0.85 * i, -0.05), 0.36, "wow", "pi", col=C_SUB_A))
            r.add(big("抓取 26", P(3.1, -1.12), C_RED, 0.05))
            out.append(r)
        out.append(foot("TB-Science・Claude Code 搭 GPT-5.6" + ("・論文未測試強制繼承" if S.on("g14") else ""), P(0, -2.85)))
        return out
    if S.on("b15"):
        return premises(S, out)
    # g15～g16
    out.append(crab(P(0, 0.5), 1.1, "happy", "generic"))
    out.append(slot_row([0, 1, 2]))
    out.append(lbl("論文的看法：寫程式是模型深度訓練過的領域", P(0, 2.62), C_SUB, True))
    if S.on("g16"):
        out.append(big("成本效率", P(-4.0, 0.9), C_AMBER, 0.058))
        out.append(big("執行穩定", P(4.0, 0.9), C_AMBER, 0.058))
    return out


# ============================ sc08 三句帶走 ============================
def sc08(k):
    S = _Seq("sc08", k)
    out = [dark_canvas(C_GREEN, P(0, 1.8)), badge("3 句帶走", C_GREEN)]
    data = [("r2", ["換殼不換蟹", "帳單最高 5.1×"], C_HARN),
            ("r4", ["錢燒在三處", "工具・歷史・子代理"], C_PREFIX),
            ("r6", ["早壓縮・多派工", "都沒省到錢", "該做的是基本功"], C_BASIC)]
    for i, (sid, lines, col) in enumerate(data):
        x = -4.25 + 4.0 * i
        on = S.on(sid)
        g = VGroup(bento_card(3.8, 4.3, stroke=col if on else CARD_STROKE, pos=P(x, 0.5)), num_badge(f"0{i + 1}", col, P(x - 1.35, 2.2)))
        if on:
            tx = [B(lines[0], 0.044, C_WHITE)] + [B(l, 0.040, C_WHITE if j < len(lines) - 2 else col) for j, l in enumerate(lines[1:])]
            g.add(VGroup(*tx).arrange(DOWN, buff=0.12 if len(lines) > 2 else 0.16).move_to(P(x, -0.72 if len(lines) > 2 else -0.85)))
            if i == 0:
                g.add(crab(P(x - 0.85, 0.8), 0.55, "sweat", "cc"), crab(P(x + 0.95, 0.8), 0.55, "happy", "pi"))
            elif i == 1:
                g.add(tool_wall(P(x - 0.95, 0.8), 9, (0,), 3, 0.24, 0.08, grey=True), scroll(P(x + 0.2, 0.6), 4, C_HIST, 0.55, 0.1),
                      crab(P(x + 1.15, 0.6), 0.32, "neutral", "pi", col=C_SUB_A))
            else:
                g.add(compactor(P(x - 0.85, 0.8), 0.6), cross(P(x - 0.85, 0.8), C_RED, 1.6), toggle(P(x + 0.95, 0.8), False, None, C_SUB_A, 1.2))
        else:
            fade(g, 0.25)
        out.append(g)
    if S.on("r8"):
        out.append(plumb_at(P(6.1, -1.2), 0.24, mood="happy"))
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


FIT_BOX = (-6.2, 6.2, -1.44, 2.86)
NOFIT = {"sc08"}
RECENTER = {"sc01", "sc02", "sc03", "sc04", "sc05", "sc06", "sc07"}   # 每拍再垂直置中（子舞臺一拍一換、上下空間差很多的場）   # x0, x1, y0, y1：卡片與道具可用區（章節膠囊在上方、字幕區在下方）
_FIT = {}


def _body(out):
    return [m for m in out[1:] if not getattr(m, "is_badge", False) and not getattr(m, "is_foot", False) and not isinstance(m, Plumb)]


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
                                       "sc06": sc06, "sc07": sc07, "sc08": sc08}.items()}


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
