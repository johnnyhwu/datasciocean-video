"""v012 靜態分鏡：每句一拍，Dark Terminal Bento 獨立章節舞臺（鏡頭 UP*0.95、寬 14）。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v012-harness-design \
    PYTHONPATH=lib:videos/v012-harness-design \
    uv run python -m manim -qm videos/v012-harness-design/board.py Storyboard
  uv run python lib/checks/board.py v012-harness-design

每場一個 builder：scNN(k) 回傳第 k 句（0 起算）時畫面上的所有物件；builder 內用句子 ID 判斷（S.on("c7")）。
之後動畫（scenes.py）沿用同一套 builder 當關鍵影格（引擎同 v007～v011）。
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






FOOT_Y = -2.02   # 條件標註帶（畫面高 78～82%），在主畫面下緣與字幕區之間


def foot(text, pos, col=C_SUB):
    """細節規格型限定的小字（畫面小字＋說明欄承接）。"""
    m = T(text, 0.038, col).move_to(P(0, FOOT_Y))
    m.is_foot = True
    m.fixed_layout = True
    return m


def tag(text, col, pos, frac=0.042, op=0.2):
    return pill_badge(text, col, op, frac, C_WHITE, pos)


def num_pair(a, b, col_b, pos, frac=0.050, col_a=C_SUB):
    """「a → b」：前值灰、後值上色。"""
    g = VGroup(B(a, frac, col_a), B("→", frac, C_SUB), B(b, frac, col_b)).arrange(RIGHT, buff=0.2)
    return g.move_to(pos)


def split_card(x, label, k_on, S, w=5.7, h=4.6, y=0.3):
    """sc01 分屏卡：機器人＋（被剪掉的）工具盤＋Bash 終端機；數字依句子出現。"""
    big_ = label == "550B"
    col = C_GREEN if big_ else C_RED
    lit_nums = S.on("h2") if big_ else S.on("h4")
    g = VGroup(card(w, h, P(x, y), col if lit_nums else CARD_STROKE))
    mood = "neutral"
    if big_ and S.on("h2"):
        mood = "happy"
    if not big_ and S.on("h4"):
        mood = "sweat"
    g.add(bot(P(x - 1.55, y + (0.68 if big_ else 0.75)), 1.3 if big_ else 0.9, mood, label))
    tr = tool_tray(P(x + 1.4, y + 1.65), 8, 4, 0.26, 0.09, None, C_TOOLS)
    g.add(fade(tr, 0.3), cross(tr.get_center(), C_RED, 1.5))
    g.add(bash_term(P(x + 1.4, y + 0.6), 2.3, 0.95, ("$ bash",), C_BASH))
    if not big_ and S.on("h4"):
        g.add(tag("？工具", C_RED, P(x, y - 1.85), 0.046))
    by = y - 0.55
    if lit_nums:
        r = 0.694 if big_ else 0.102
        g.add(hbar(P(x - w / 2 + 0.45, by), w - 0.9, r, col, h=0.36))
        g.add(num_pair("65.8%" if big_ else "25.2%", "69.4%" if big_ else "10.2%", col, P(x, by - 0.62), 0.064))
    if big_ and S.on("h3"):
        g.add(num_pair("$2.33", "$1.11／題", C_AMBER, P(x, by - 1.35), 0.056))
    return g


# ============================ sc01 只留一個 Bash，結果兩極 ============================
def sc01(k):
    S = _Seq("sc01", k)
    out = [dark_canvas(C_GREEN, P(0, 1.8))]
    if S.only("h1", "h7"):
        out.append(split_card(-3.3, "550B", k, S))
        out.append(split_card(3.3, "30B", k, S))
        top = tag("8 個工具 → 只留 Bash", C_BASH, P(0, 3.05), 0.044)
        if S.on("h5"):
            top = tag("同一刀", C_AMBER, P(0, 3.05), 0.048)
        if S.on("h6"):
            top = tag("看模型", C_AMBER, P(0, 3.05), 0.048)
        out.append(top)
        if S.at("h5"):
            ln = DashedLine(P(0, -1.8), P(0, 2.4), dash_length=0.18).set_stroke(C_AMBER, 4)
            ln.dots_ok = True
            out.append(ln)
        if S.on("h6"):
            out.append(plumb_at(P(0, 0.2), 0.30, curled=True))
        out.append(foot("SWE-Bench Verified・預設管理・128k・開規劃", None))
        return out
    pn = panel(P(0, 0.9), (0, 1, 2), (), 9.0, 2.6, flipped=(0, 1, 2))
    out.append(pn)
    out.append(B("Harness 控制台", 0.044, C_SUB).move_to(P(0, 2.6)))
    for x, t in ((-3.0, "換模型"), (0, "換任務"), (3.0, "換視窗")):
        out.append(tag(t, C_AMBER, P(x, -1.1), 0.046))
    return out


# ============================ sc02 01・Harness 的三個開關 ============================
def harness_frame(x, y, solid, w=4.0, h=3.7):
    r = RoundedRectangle(corner_radius=0.3, width=w, height=h).move_to(P(x, y))
    if solid:
        r.set_fill(C_CTX, 0.06).set_stroke(C_CTX, 4)
        return r
    d = DashedVMobject(r, num_dashes=44).set_stroke(C_CTX, 3)
    return d


def sc02(k):
    S = _Seq("sc02", k)
    out = [dark_canvas(C_CTX, P(-3.5, 1.8)), badge("01・Harness 的三個開關", C_CTX)]
    if S.only("b1", "b5"):
        x0 = -3.0 if S.on("b3") else 0.0
        g = VGroup(harness_frame(x0, 0.35, S.on("b2")), bot(P(x0, 0.45), 1.3, "neutral", "LLM"))
        if S.on("b2"):
            g.add(tag("Harness", C_CTX, P(x0, 2.55), 0.044))
            g.add(B("語言模型", 0.042, C_MODEL).move_to(P(x0, -0.95)))
        out.append(g)
        if S.on("b3"):
            nodes = [("① 組輸入", C_SUB, P(2.6, 1.85)), ("② 執行工具", C_BASH, P(4.5, -0.75)), ("③ 寫回歷史", C_CTX, P(0.7, -0.75))]
            for t, c, q in nodes:
                out.append(VGroup(card(2.9, 0.95, q, c), B(t, 0.046, C_WHITE).move_to(q)))
            for a_, b_, c in ((nodes[0][2] + np.array([1.2, -0.5, 0]), nodes[1][2] + np.array([0.2, 0.5, 0]), C_BASH),
                              (nodes[1][2] + np.array([-1.5, 0, 0]), nodes[2][2] + np.array([1.5, 0, 0]), C_CTX),
                              (nodes[2][2] + np.array([-0.2, 0.5, 0]), nodes[0][2] + np.array([-1.2, -0.5, 0]), C_SUB)):
                out.append(CurvedArrow(a_, b_, angle=-PI / 5, color=c, stroke_width=4, tip_length=0.22))
            out.append(B("每一回合", 0.042, C_AMBER).move_to(P(2.6, 0.45)))

        return out
    if S.at("b5"):
        bx = VGroup(RoundedRectangle(corner_radius=0.3, width=4.0, height=3.7).set_fill("#03050A", 1).set_stroke(C_DIM, 3).move_to(P(-3.0, 0.35)),
                    B("?", 0.12, C_SUB).move_to(P(-3.0, 0.35)), B("黑盒子", 0.044, C_SUB).move_to(P(-3.0, -1.0)))
        out.append(bx)
        out.append(tag("差異來自哪？", C_AMBER, P(2.6, 0.35), 0.056))
        return out
    if S.at("b9"):
        out.append(panel(P(0, 0.75), (0, 1, 2), (0,), 9.0, 2.6, lock=True))
        out.append(tag("固定底座", C_SUB, P(-2.6, -1.2), 0.044))
        out.append(tag("一次只撥一個", C_AMBER, P(2.6, -1.2), 0.044))
        out.append(foot("規劃與動作空間只在預設管理・128k 下切換，不是全因子設計", None))
        return out
    if S.only("b10", "b12"):
        lit = (0,) if S.at("b10") else (0, 1, 2)
        out.append(panel(P(0, 1.75), lit, (), 9.0, 2.0))
        if S.at("b10"):
            out.append(VGroup(card(4.2, 2.4, P(-2.4, -0.75), C_TOOLS), tool_tray(P(-2.4, -0.45), 8, 4, 0.3, 0.09),
                              B("8 個工具", 0.044, C_TOOLS).move_to(P(-2.4, -1.45))))
            out.append(VGroup(card(4.2, 2.4, P(2.4, -0.75), C_BASH), bash_term(P(2.4, -0.4), 2.0, 0.9, ("$ bash",)),
                              B("只給 Bash", 0.044, C_BASH).move_to(P(2.4, -1.45))))
        else:
            out.append(VGroup(card(2.9, 2.4, P(-3.0, -0.75), C_TOOLS), tool_tray(P(-3.0, -0.4), 8, 4, 0.26, 0.08),
                              B("工具 or Bash", 0.042, C_TOOLS).move_to(P(-3.0, -1.4))))
            out.append(VGroup(card(2.9, 2.4, P(0, -0.75), C_PLAN), checklist(P(0, -0.7), ("done", "doing", "todo"), 2.0)))
            out.append(VGroup(card(2.9, 2.4, P(3.0, -0.75), C_CTX), window_frame(P(3.0, -0.75), 1.6, 1.8, 0.8)))
        return out
    if S.at("b12"):
        xs = (-5.1, -3.0, -0.3)
        for x, lb in zip(xs, ("30B", "120B", "550B")):
            out.append(bot(P(x, -0.1 + 0.35 * BOT_S[lb] * 1.35), BOT_S[lb] * 1.35, "neutral", lb))
        out.append(tag("Nemotron-3：同一家族三種尺寸", C_MODEL, P(-2.7, 2.75), 0.042))
        out.append(bot(P(3.6, 0.35), 1.4, "neutral", "Mistral"))
        out.append(tag("另一家族", C_MIS, P(3.6, 2.75), 0.042))
        out.append(foot("Mistral-Medium-3.5-128B", None))
        return out
    if S.at("b14"):
        for x, title, n, ic, col in ((-3.0, "SWE-Bench Verified", "500 題", "py", C_TOOLS), (3.0, "Terminal-Bench 2.1", "89 題", "sh", C_BASH)):
            g = VGroup(card(5.4, 3.7, P(x, 0.4), col), B(title, 0.044, C_WHITE).move_to(P(x, 1.8)))
            g.add(py_files(P(x - 1.2, 0.35), 4, 1.1) if ic == "py" else bash_term(P(x - 1.1, 0.35), 2.0, 1.3, ("$ make",)))
            g.add(B(n, 0.070, col).move_to(P(x + 1.3, 0.35)))
            g.add(B("Python 專案" if ic == "py" else "命令列任務", 0.042, C_SUB).move_to(P(x, -1.05)))
            out.append(g)
        out.append(foot("32k～128k 四檔視窗・共 176 組設定", None))
        return out
    return out
    # b15（已併入 b14 小字）
    g = VGroup(card(6.2, 3.7, P(-3.0, 0.4), C_CTX), B("4 檔視窗", 0.044, C_WHITE).move_to(P(-3.0, 1.8)))
    for i, ww in enumerate((0.7, 1.0, 1.3, 1.6)):
        g.add(RoundedRectangle(corner_radius=0.06, width=ww, height=1.5).set_fill(C_CTX, 0.18 + 0.12 * i).set_stroke(C_CTX, 2.4)
              .move_to(P(-5.25 + sum((0.7, 1.0, 1.3, 1.6)[:i]) + 0.25 * i + ww / 2, 0.35)))
    g.add(B("32k", 0.042, C_SUB).move_to(P(-4.9, -0.75)), B("128k", 0.042, C_SUB).move_to(P(-1.2, -0.75)))
    out.append(g)
    out.append(VGroup(card(4.6, 3.7, P(3.6, 0.4), C_AMBER), B("176", 0.11, C_AMBER).move_to(P(3.6, 0.6)),
                      B("組設定", 0.044, C_WHITE).move_to(P(3.6, -0.75))))
    return out


# ============================ sc03 02・只留 Bash：誰變強、誰崩掉 ============================
def stat_card(pos, big_txt, sub, col, w=4.6, h=1.5, frac=0.064):
    p = np.array(pos, dtype=float)
    return VGroup(card(w, h, p, col), B(big_txt, frac, col).move_to(p + UP * 0.22), B(sub, 0.042, C_WHITE).move_to(p + DOWN * 0.42))


def sc03(k):
    S = _Seq("sc03", k)
    out = [dark_canvas(C_BASH, P(3.5, 1.8)), badge("02・只留 Bash：誰變強、誰崩掉", C_BASH)]
    if S.only("c1", "c4"):
        L = VGroup(card(5.6, 4.0, P(-3.1, 0.35), C_TOOLS), B("全工具集：8 個", 0.044, C_TOOLS).move_to(P(-3.1, 1.95)))
        tr = tool_tray(P(-3.1, 0.75), 8, 4, 0.5, 0.16)
        L.add(tr)
        L.add(Text("read_file・edit_file・grep…", font=MONO, font_size=20, color=C_SUB).move_to(P(-3.1, -0.3)))
        if S.on("c2"):
            L.add(guard(tr, C_GREEN, 0.2))
            L.add(tag("先讀後寫", C_GREEN, P(-4.35, -1.05), 0.042), tag("改完自動診斷", C_GREEN, P(-1.85, -1.05), 0.042))
        out.append(L)
        lit = S.on("c3")
        R = VGroup(card(5.6, 4.0, P(3.1, 0.35), C_BASH if lit else CARD_STROKE), B("純 Bash", 0.044, C_BASH).move_to(P(3.1, 1.95)),
                   bash_term(P(3.1, 0.55), 3.4, 1.5, ("$ bash", "> _")))
        if lit:
            R.add(note_slip("改完自己讀回確認", P(3.1, -1.0), C_AMBER))
        else:
            fade(R, 0.3)
        out.append(R)
        return out
    if S.only("c4", "c10"):
        L = VGroup(card(5.0, 4.2, P(-3.5, 0.35), C_RED), tag("30B・純 Bash", C_MODEL, P(-4.6, 2.05), 0.042))
        L.add(bot(P(-4.6, 0.25), None, "sweat", "30B"))
        L.add(bash_term(P(-2.55, -0.85), 2.3, 1.0, ("$ bash",)))
        L.add(tool_tray(P(-2.55, 0.85), 1, 1, 0.6, 0.1, hole=0))
        L.add(Text("read_file", font=MONO, font_size=20, color=C_RED).move_to(P(-2.55, 1.5)))
        if S.at("c4"):
            L.add(tag("不存在", C_RED, P(-2.55, 0.1), 0.042))
        out.append(L)
        if S.only("c6", "c9"):
            g = VGroup(card(6.0, 2.0, P(2.9, 1.25), C_RED), dot_board(P(1.55, 1.25), 100, 66, 20, 0.05, 0.13, C_RED),
                       B("66%", 0.062, C_RED).move_to(P(4.3, 1.45)), B("解題中斷", 0.042, C_WHITE).move_to(P(4.3, 0.85)))
            out.append(g)
            out.append(foot("Terminal-Bench（66%）・SWE-Bench（75.4%）", None))
        if S.at("c7"):
            g = VGroup(card(6.0, 2.2, P(2.9, -0.95), C_RED),
                       turn_band(P(0.35, -0.45), 15, 0.040, 0.28, C_RED, "71 → 15 回合", ghost=71),
                       B("75.4%", 0.058, C_RED).move_to(P(1.35, -1.45)), B("沒改檔就結束", 0.042, C_WHITE).move_to(P(3.6, -1.45)))
            out.append(g)
        if S.at("c9"):
            g = VGroup(card(6.0, 4.2, P(2.9, 0.35), C_AMBER), B("動作詞彙 ↔ 介面", 0.048, C_AMBER).move_to(P(2.9, 1.95)))
            for i, w in enumerate(("read_file", "edit_file", "glob_files")):
                g.add(VGroup(RoundedRectangle(corner_radius=0.1, width=2.1, height=0.5).set_fill(C_TOOLS, 0.3).set_stroke(C_TOOLS, 2),
                             Text(w, font=MONO, font_size=20, color=C_WHITE)).move_to(P(1.4, 1.0 - 0.7 * i)))
                g[-1][1].move_to(g[-1][0])
            g.add(bash_term(P(4.4, 0.3), 2.1, 1.3, ("$ bash",)))
            g.add(cross(P(3.0, 0.3), C_RED, 1.3))
            g.add(B("對不上", 0.044, C_RED).move_to(P(2.9, -1.25)))
            out.append(g)
        return out
    if S.only("c10", "c15"):
        L = VGroup(card(5.0, 4.2, P(-3.5, 0.35), C_GREEN), tag("550B・純 Bash", C_MODEL, P(-4.4, 2.05), 0.042))
        L.add(bot(P(-4.6, 0.45), None, "happy" if S.on("c11") else "wow", "550B"))
        L.add(bash_term(P(-2.55, -0.85), 2.3, 1.0, ("$ grep && sed", "&& pytest") if S.on("c11") else ("$ bash",)))
        out.append(L)
        if S.at("c11"):
            g = VGroup(card(6.0, 4.2, P(2.9, 0.35)), B("同樣 4 件事", 0.044, C_WHITE).move_to(P(2.9, 1.95)))
            g.add(B("工具集", 0.042, C_TOOLS).move_to(P(0.75, 1.0)))
            for i in range(4):
                g.add(RoundedRectangle(corner_radius=0.08, width=0.75, height=0.42).set_fill(C_TOOLS, 0.4).set_stroke(C_TOOLS, 2)
                      .move_to(P(1.95 + 0.98 * i, 1.0)))
            g.add(B("4 趟來回", 0.042, C_TOOLS).move_to(P(3.4, 0.35)))
            g.add(B("Bash", 0.042, C_BASH).move_to(P(0.75, -0.55)))
            g.add(RoundedRectangle(corner_radius=0.1, width=3.7, height=0.46).set_fill(C_BASH, 0.45).set_stroke(C_BASH, 2).move_to(P(3.4, -0.55)))
            g.add(B("1 條指令", 0.042, C_BASH).move_to(P(3.4, -1.2)))
            out.append(g)
        if S.at("c13"):
            g = VGroup(card(6.0, 4.2, P(2.9, 0.35), C_BASH))
            g.add(B("工具呼叫", 0.042, C_WHITE).move_to(P(1.05, 1.5)), B("−32%", 0.056, C_BASH).move_to(P(4.6, 1.5)))
            g.add(prog_bar(4.8, 0.3, 1.0, C_DIM, pos=P(2.9, 0.95)), prog_bar(4.8, 0.3, 0.68, C_BASH, pos=P(2.9, 0.5)))
            g.add(B("重複修補", 0.042, C_WHITE).move_to(P(1.05, -0.3)), B("4.6 → 1.5 次", 0.050, C_BASH).move_to(P(4.1, -0.3)))
            g.add(prog_bar(4.8, 0.3, 1.0, C_DIM, pos=P(2.9, -0.85)), prog_bar(4.8, 0.3, 1.5 / 4.6, C_BASH, pos=P(2.9, -1.3)))
            out.append(g)
            out.append(foot("550B・SWE-Bench・全工具集 vs 純 Bash", None))
        if S.at("c14"):
            g = VGroup(card(6.0, 4.2, P(2.9, 0.35), C_GREEN), B("成功率", 0.042, C_WHITE).move_to(P(2.9, 1.7)),
                       num_pair("65.8%", "69.4%", C_GREEN, P(2.9, 0.95), 0.064),
                       B("每題成本", 0.042, C_WHITE).move_to(P(2.9, -0.1)),
                       num_pair("$2.33", "$1.11", C_AMBER, P(2.9, -0.85), 0.064))
            out.append(g)
            out.append(foot("SWE-Bench・預設管理・128k・開規劃", None))
        if S.at("c10"):
            out.append(VGroup(card(6.0, 4.2, P(2.9, 0.35), C_AMBER),
                              bot(P(1.6, 0.75), 0.75, "down", "30B"), B("崩掉", 0.046, C_RED).move_to(P(1.6, -0.55)),
                              arrow(P(2.45, 0.6), P(3.35, 0.6), C_AMBER, 4),
                              bot(P(4.3, 0.85), 1.05, "happy", "550B"), B("變強", 0.046, C_GREEN).move_to(P(4.3, -0.55)),
                              B("劇情反過來", 0.054, C_AMBER).move_to(P(2.9, -1.3))))
        return out
    if S.only("c15", "c17"):
        g = VGroup(card(12.0, 4.6, P(0, 0.3)), B("工具集贏幾個百分點（SWE-Bench）", 0.042, C_WHITE).move_to(P(-2.6, 2.25)))
        y0, sc_ = 0.05, 0.065
        zl = Line(P(-4.6, y0), P(5.4, y0)).set_stroke(C_SUB, 3)
        zl.dots_ok = True
        g.add(zl, B("0", 0.042, C_SUB).move_to(P(-5.0, y0)))
        pts = [(-3.0, 15.0, "+15.0", "30B"), (0.6, 1.6, "+1.6", "120B"), (4.0, -3.6, "−3.6", "550B")]
        show = 3 if S.on("c16") else 0
        for i, (x, v, t, lb) in enumerate(pts):
            g.add(bot(P(x, -1.45), 0.5, "neutral", lb))
            if i < show:
                y = y0 + v * sc_
                c = C_TOOLS if v > 0 else C_BASH
                st = Line(P(x, y0), P(x, y)).set_stroke(c, 5)
                st.dots_ok = True
                g.add(st, Dot(P(x, y), radius=0.14, color=c),
                      B(t, 0.050, c).move_to(P(x, y + (0.45 if v > 0 else -0.45))))
        if S.on("c16"):
            g.add(tag("交叉點", C_AMBER, P(2.3, -0.5), 0.042))
        out.append(g)
        out.append(foot("SWE-Bench・成功率差（百分點）＝全工具集 − 純 Bash", None))
        return out
    if S.only("c17", "c20"):
        out.append(bot(P(0, 0.5), None, "wow" if S.at("c17") else "neutral", "Mistral"))
        for x, nm, v, t, c, sid in ((-4.0, "SWE-Bench", 23.2, "工具集 +23.2", C_TOOLS, "c18"), (4.0, "Terminal-Bench", 6.7, "Bash +6.7", C_BASH, "c19")):
            on = S.on(sid)
            g = VGroup(card(4.2, 4.2, P(x, 0.35), c if on else CARD_STROKE), B(nm, 0.044, C_WHITE).move_to(P(x, 1.95)))
            if on:
                g.add(vbar(P(x, -1.35), 2.1 * v / 23.2, 1.0, c, 1.1))
                g.add(B(t, 0.046, c).move_to(P(x, -1.35 + 2.1 * v / 23.2 + 0.4)))
            else:
                fade(g, 0.3)
            out.append(g)
        out.append(foot("Mistral-Medium-3.5-128B・全工具集 vs 純 Bash・成功率差（百分點）", None))
        return out
    # c20
    g = VGroup(card(10.0, 3.6, P(0, 0.35), C_AMBER), B("切到純 Bash：一起換掉", 0.046, C_AMBER).move_to(P(0, 1.65)))
    for i, t in enumerate(("Prompt", "檔案追蹤", "自動診斷")):
        g.add(tag(t, C_WHITE, P(-3.0 + 3.0 * i, 0.45), 0.044, 0.12))
    g.add(RoundedRectangle(corner_radius=0.2, width=8.8, height=1.1).set_fill(opacity=0).set_stroke(C_AMBER, 3).move_to(P(0, 0.45)))
    g.add(B("比的是整套介面的總和效應", 0.044, C_WHITE).move_to(P(0, -0.7)))
    out.append(g)
    return out


# ============================ sc04 03・規劃：30B 的鷹架 ============================
def sc04(k):
    S = _Seq("sc04", k)
    out = [dark_canvas(C_PLAN, P(-3.5, 1.8)), badge("03・規劃：30B 的鷹架", C_PLAN)]
    if S.only("d1", "d5"):
        out.append(bot(P(-2.6, 0.3), 1.3, "focus" if S.on("d3") else "neutral", "同一個模型"))
        sts = ("todo", "todo", "todo") if S.at("d1") else ("done", "doing", "todo")
        out.append(VGroup(card(4.4, 4.0, P(3.2, 0.35), C_PLAN), Text("update_plan", font=MONO, font_size=24, color=C_PLAN).move_to(P(3.2, 1.9)),
                          checklist(P(3.2, 0.3), sts, 3.2)))
        if S.at("d3"):
            out.append(VGroup(tag("① 先寫計畫", C_PLAN, P(-3.1, -1.45), 0.042), tag("一次一項", C_PLAN, P(-0.6, -1.45), 0.042)))
        return out
    if S.at("d5"):
        out.append(input_band(P(0, 0.3), "tail", None, 11.4, 0.8))
        out.append(tag("不寫進歷史", C_CTX, P(0.3, 1.45), 0.042))
        out.append(tag("貼在輸入尾端", C_PLAN, P(4.6, 1.45), 0.042))
        out.append(B("每回合送進模型的輸入", 0.042, C_SUB).move_to(P(0, -0.8)))
        return out
    on = S.on("d9")
    L = VGroup(card(5.2, 4.3, P(-3.4, 0.35), C_PLAN if on else C_RED),
               tag("30B・有規劃" if on else "30B・沒規劃", C_GREEN if on else C_RED, P(-4.35, 2.1), 0.042))
    if S.at("d12"):
        L.add(scaffold(P(-4.0, 0.15), 1.3, 2.4))
        L.add(bot(P(-4.0, 0.95), 0.62, "happy", "30B"))
        L.add(file_doc(P(-2.2, 1.0), PAPER, 1.0))
        L.add(tag("鷹架", C_AMBER, P(-2.2, -0.65), 0.046))
    else:
        L.add(bot(P(-4.2, 0.45), None, "neutral" if on else "sleep", "30B"))
        if on:
            L.add(checklist(P(-2.3, 0.55), ("done", "doing", "todo"), 1.8))
        if S.at("d8"):
            L.add(white_flag(P(-2.5, 0.65), 1.2))
        L.add(turn_band(P(-5.6, -1.1), 40 if on else 5, 0.06, 0.3, C_PLAN if on else C_RED, "40 回合" if on else "5 回合", ghost=5 if on else None))
    out.append(L)
    if S.only("d6", "d9"):
        if S.on("d7"):
            g = VGroup(card(6.0, 4.3, P(3.0, 0.35), C_RED))
            g.add(B("沒改檔就結束", 0.042, C_WHITE).move_to(P(1.4, 1.5)), B("68.6%", 0.054, C_RED).move_to(P(4.9, 1.5)))
            g.add(prog_bar(5.0, 0.3, 0.686, C_RED, pos=P(3.0, 0.95)))
            g.add(B("還停在找檔案", 0.042, C_WHITE).move_to(P(1.4, -0.05)), B("58.4%", 0.054, C_RED).move_to(P(4.9, -0.05)))
            g.add(prog_bar(5.0, 0.3, 0.584, C_RED, pos=P(3.0, -0.6)))
            if S.at("d8"):
                g.add(B("太早放棄", 0.054, C_AMBER).move_to(P(3.0, -1.35)))
            out.append(g)
        else:
            out.append(VGroup(card(6.0, 4.3, P(3.0, 0.35)), B("一半的執行只走", 0.044, C_WHITE).move_to(P(3.0, 0.9)),
                              B("≤ 5 回合", 0.080, C_RED).move_to(P(3.0, -0.1))))
        out.append(foot("SWE-Bench・預設管理・128k・全工具集", None))
        return out
    if S.only("d9", "d12"):
        g = VGroup(card(6.0, 4.3, P(3.0, 0.35), C_GREEN))
        g.add(B("沒改檔就結束", 0.042, C_SUB).move_to(P(3.0, 1.95)), num_pair("68.6%", "27.8%", C_GREEN, P(3.0, 1.45), 0.050))
        if S.on("d10"):
            g.add(B("成功率", 0.042, C_SUB).move_to(P(3.0, 0.75)), num_pair("13.6%", "25.2%", C_GREEN, P(3.0, 0.25), 0.054))
        if S.on("d11"):
            g.add(coin_stack(P(1.3, -1.05), 5, C_AMBER, 0.6, 0.11), num_pair("$0.02", "$0.09／題", C_AMBER, P(3.6, -0.95), 0.046))
        out.append(g)
        out.append(foot("SWE-Bench・預設管理・128k・全工具集", None))
        return out
    return out


# ============================ sc05 04・規劃：強模型的煞車 ============================
def sc05(k):
    S = _Seq("sc05", k)
    out = [dark_canvas(C_PLAN, P(3.5, 1.8)), badge("04・規劃：強模型的煞車", C_PLAN)]
    if S.only("e1", "e3"):
        if S.at("e1"):
            out.append(bot(P(-3.6, 0.45), 1.6, "neutral", "550B"))
            out.append(VGroup(card(3.0, 2.2, P(0, 0.4), C_PLAN), toggle(P(0, 0.75), True, None, C_PLAN, 1.6), B("規劃", 0.044, C_PLAN).move_to(P(0, -0.2))))
            out.append(bot(P(3.6, 0.45), 1.45, "neutral", "Mistral"))
        else:
            g = VGroup(card(6.0, 4.2, P(-2.9, 0.35), C_PLAN))
            g.add(bot(P(-4.5, 0.4), None, "focus", "550B"))
            g.add(file_doc(P(-1.9, 0.6), PAPER, 1.1), magnifier(P(-1.55, 0.35), 1.2, C_WHITE))
            g.add(Arc(radius=0.95, start_angle=0.3, angle=1.6 * PI).set_stroke(C_PLAN, 3).move_to(P(-1.9, 0.6)))
            g[-1].nocheck = True
            out.append(g)
            out.append(tag("改完一直驗證", C_PLAN, P(3.3, 0.9), 0.050))
            out.append(B("（論文推測）", 0.042, C_SUB).move_to(P(3.3, -0.1)))
        return out
    if S.only("e3", "e5"):
        g = VGroup(card(12.0, 4.4, P(0, 0.3)))
        u = 0.06
        for i, (lb, a, b) in enumerate((("550B", 108, 74), ("Mistral", 68, 53))):
            y = 1.15 - 1.65 * i
            g.add(B(lb, 0.044, C_MIS if lb == "Mistral" else C_MODEL).move_to(P(-5.0, y)))
            x0 = -4.1
            g.add(turn_band(P(x0, y), b, u, 0.4, C_PLAN, f"{a} → {b} 回合", ghost=a))
            if S.on("e4"):
                gx0, gx1 = x0 + b * u, x0 + a * u
                seg_ = RoundedRectangle(corner_radius=0.06, width=gx1 - gx0 - 0.08, height=0.4).set_fill(C_RED, 0.25).set_stroke(C_RED, 2).move_to(P((gx0 + gx1) / 2, y))
                lab_ = B("驗證", 0.042, C_RED)
                # 紅色段太窄（Mistral）時標籤放到段的上方，不塞在框裡（v012 成片審）
                lab_.move_to(P((gx0 + gx1) / 2, y) if gx1 - gx0 > lab_.width + 0.6 else P((gx0 + gx1) / 2, y + 0.5))
                g.add(VGroup(seg_, lab_))
        if S.on("e4"):
            g.add(VGroup(tag("剪掉的主要是：改檔後的驗證", C_PLAN, ORIGIN, 0.042),
                         tag("定位・修補幾乎沒變", C_SUB, ORIGIN, 0.042)).arrange(RIGHT, buff=0.5).move_to(P(0, -1.35)))
        out.append(g)
        out.append(foot("SWE-Bench・預設管理・128k・全工具集・中位數", None))
        return out
    if S.only("e5", "e9"):
        for i, (lb, a, b, ca, cb, pct) in enumerate((("550B", "67.8%", "65.8%", "$3.31", "$2.33", "約 −30%"),
                                                    ("Mistral", "69.0%", "68.6%", "$4.65", "$3.14", "約 −32%"))):
            x = -3.1 + 6.2 * i
            g = VGroup(card(5.7, 3.9, P(x, 0.6), C_PLAN), tag(lb, C_MIS if lb == "Mistral" else C_MODEL, P(x, 2.2), 0.042))
            g.add(B("成功率：幾乎沒動", 0.042, C_SUB).move_to(P(x, 1.5)), num_pair(a, b, C_WHITE, P(x, 1.0), 0.046))
            g.add(coin_stack(P(x - 2.0, -0.55), 4, C_AMBER, 0.5, 0.1),
                  B("每題成本", 0.042, C_SUB).move_to(P(x + 0.3, 0.25)), num_pair(ca, cb, C_AMBER, P(x + 0.3, -0.3), 0.056),
                  B(pct, 0.050, C_GREEN).move_to(P(x + 0.3, -0.95)))
            out.append(g)
        if S.at("e8"):
            out.append(note_slip("Terminal-Bench：550B 只省 3.6%", P(0, -1.95), C_AMBER))
        out.append(foot("SWE-Bench・預設管理・128k・全工具集・關規劃 → 開規劃", None)) if not S.at("e8") else None
        return out
    if S.at("e9"):
        g = VGroup(card(5.6, 4.2, P(-3.1, 0.35), C_PLAN))
        g.add(bot(P(-4.5, 0.45), None, "happy", "550B"), file_doc(P(-2.6, 0.9), PAPER, 1.0), check(P(-2.6, 0.2), C_GREEN, 1.3))
        g.add(brake(P(-2.3, -1.05), 1.0))
        out.append(g)
        out.append(VGroup(card(5.6, 4.2, P(3.1, 0.35), C_AMBER),
                          B("通過率：持平", 0.044, C_WHITE).move_to(P(3.1, 1.25)), B("成本：大降", 0.044, C_GREEN).move_to(P(3.1, 0.45)),
                          B("煞車", 0.074, C_AMBER).move_to(P(3.1, -0.65))))
        return out
    # e10～e14：Prefix Cache
    if S.only("e10", "e13"):
        out.append(input_band(P(0, 0.5), "tail", "hit", 11.4, 0.8, plan_new=S.on("e12")))
        if S.at("e10"):
            out.append(tag("為什麼放最後？", C_AMBER, P(4.5, 1.95), 0.044))
        if S.at("e10"):
            out.append(tag("Prefix Cache：從頭完全相同才能重用", C_GREEN, P(-2.2, 1.95), 0.042))
        if S.at("e12"):
            out.append(tag("全部命中", C_GREEN, P(-1.0, 1.95), 0.046))
        out.append(B("計畫放尾端", 0.042, C_PLAN).move_to(P(0, -0.65)))
        return out
    out.append(input_band(P(0, 1.6), "tail", "hit", 11.4, 0.62))
    out.append(B("計畫放尾端：全部命中", 0.042, C_GREEN).move_to(P(-3.3, 0.75)))
    out.append(input_band(P(0, -0.5), "head", "miss", 11.4, 0.62, plan_new=True))
    out.append(B("放在歷史前面：後面 30k～100k tokens 全部失效", 0.042, C_RED).move_to(P(-1.0, -1.35)))
    if S.at("e14"):
        out.append(note_slip("我們的工程推論・論文未討論快取", P(0, -2.2), C_AMBER))
    return out


# ============================ sc06 05・上下文管理：保命，不是加分 ============================
def history_roll(pos, w=11.0, h=0.8, mid_on=True):
    p = np.array(pos, dtype=float)
    parts = [("前言區", 0.2, True), ("中段", 0.5, False), ("近期視窗", 0.3, True)]
    g = VGroup()
    x = p[0] - w / 2
    for nm, r, locked in parts:
        ww = w * r
        col = C_SUB if locked else (C_CTX if mid_on else C_DIM)
        rect = Rectangle(width=ww - 0.06, height=h).set_fill(col, 0.85 if not locked else 0.35).set_stroke(col, 2).move_to(P(x + ww / 2, p[1]))
        t = B(nm, 0.042, C_WHITE if locked else DARK_BG).move_to(rect)
        g.add(VGroup(rect, t))
        if locked:
            g.add(lock_icon(P(x + ww / 2, p[1] + h / 2 + 0.32), C_SUB, 0.8))
        x += ww
    return g


def sc06(k):
    S = _Seq("sc06", k)
    out = [dark_canvas(C_CTX, P(-3.5, 1.8)), badge("05・上下文管理：保命，不是加分", C_CTX)]
    if S.only("f2", "f4"):
        burst = S.on("f3")
        out.append(VGroup(card(5.0, 4.3, P(-3.0, 0.35), C_RED if burst else C_CTX),
                          window_frame(P(-3.0, 0.45), 3.0, 3.0, 1.0 if burst else 0.6, burst=burst),
                          B("視窗上限", 0.042, C_SUB).move_to(P(-3.0, -1.45))))
        out.append(bot(P(2.3, 0.3), 1.2, "down" if burst else "neutral", "Agent"))
        if burst:
            out.append(tag("完全不管 → 報錯終止", C_RED, P(2.3, 2.15), 0.042))
        else:
            out.append(tag("每一步：工具輸出 → 歷史", C_CTX, P(2.3, 2.15), 0.042))
        return out
    if S.only("f4", "f7"):
        out.append(history_roll(P(0, 1.35)))
        if S.on("f5"):
            g = VGroup(card(3.7, 2.4, P(-4.1, -0.75), C_GREEN), B("① 省略", 0.044, C_GREEN).move_to(P(-4.1, 0.05)))
            g.add(RoundedRectangle(corner_radius=0.06, width=1.1, height=0.9).set_fill(C_CTX, 0.5).set_stroke(width=0).move_to(P(-4.85, -0.95)),
                  arrow(P(-4.2, -0.95), P(-3.7, -0.95), C_WHITE, 3),
                  VGroup(RoundedRectangle(corner_radius=0.05, width=0.9, height=0.3).set_fill(PAPER, 1).set_stroke(width=0),
                         Text("stub", font=MONO, font_size=18, color=DARK_BG)).move_to(P(-3.05, -0.95)))
            g[-1][1].move_to(g[-1][0])
            g.add(B("零成本", 0.042, C_WHITE).move_to(P(-4.1, -1.65)))
            out.append(g)
        if S.on("f6"):
            out.append(VGroup(card(3.7, 2.4, P(0, -0.75), C_CTX), B("② 存起來", 0.044, C_CTX).move_to(P(0, 0.05)),
                              drawer(P(0, -0.85), 1.0), B("存到外面", 0.042, C_WHITE).move_to(P(0, -1.65))))
            out.append(VGroup(card(3.7, 2.4, P(4.1, -0.75), C_AMBER), B("③ 摘要", 0.044, C_AMBER).move_to(P(4.1, 0.05)),
                              summary_card(P(4.1, -0.85), 1.2, 0.7, False, C_AMBER), B("另外寫摘要", 0.042, C_WHITE).move_to(P(4.1, -1.65))))
        return out
    if S.at("f7"):
        g = VGroup(card(5.6, 4.4, P(-3.2, 0.3), C_CTX), tag("預設套餐", C_CTX, P(-3.2, 2.05), 0.044))
        g.add(gauge(P(-4.3, 0.15), 3.0, 0.7))
        out.append(g)
        out.append(VGroup(card(5.8, 1.9, P(3.1, 1.35), C_GREEN), B("超過 60%", 0.044, C_GREEN).move_to(P(1.6, 1.35)),
                          B("先免費省略", 0.044, C_WHITE).move_to(P(4.15, 1.35))))
        out.append(VGroup(card(5.8, 1.9, P(3.1, -0.8), C_RED), B("超過 85%", 0.044, C_RED).move_to(P(1.6, -0.8)),
                          B("才花錢摘要", 0.044, C_WHITE).move_to(P(4.3, -0.8))))
        return out
    if S.only("f8", "f12"):
        def adv(x, wnd, v, lbl_, on):
            g = VGroup(card(4.0, 4.4, P(x, 0.3), C_CTX if on else CARD_STROKE), B(wnd, 0.046, C_WHITE).move_to(P(x, 2.05)))
            if on:
                g.add(vbar(P(x, -1.5), 2.6 * v / 35.7, 1.0, C_CTX, 1.2), B(lbl_, 0.050, C_CTX).move_to(P(x, -1.5 + 2.6 * v / 35.7 + 0.35)))
            else:
                fade(g, 0.3)
            return g
        out.append(adv(-4.2, "32k", 35.7, "+35.7 百分點", True))
        out.append(adv(-0.1, "128k", 2.7, "+2.7 百分點", S.on("f10")))
        g = VGroup(card(4.0, 4.4, P(4.0, 0.3), C_RED if not S.on("f10") else C_AMBER))
        if S.on("f10"):
            g.add(B("完全不管・撐爆視窗", 0.042, C_WHITE).move_to(P(4.0, 1.6)), B("78.7%", 0.050, C_RED).move_to(P(4.35, 0.85)),
                  B("↓", 0.050, C_SUB).move_to(P(4.35, 0.25)), B("8.7%", 0.060, C_GREEN).move_to(P(4.35, -0.4)),
                  B("32k", 0.040, C_SUB).move_to(P(3.0, 0.85)), B("128k", 0.040, C_SUB).move_to(P(3.0, -0.4)))
        elif S.on("f9"):
            g.add(tag("550B・32k", C_MODEL, P(4.0, 1.85), 0.042), B("沒管理", 0.042, C_SUB).move_to(P(4.0, 1.05)),
                  B("6.4%", 0.058, C_RED).move_to(P(4.0, 0.5)), B("開管理", 0.042, C_SUB).move_to(P(4.0, -0.3)),
                  B("51%～66%", 0.054, C_GREEN).move_to(P(4.0, -0.9)))
        else:
            g.add(B("有管理 vs 不管", 0.042, C_WHITE).move_to(P(4.0, 1.85)),
                  bot(P(3.05, 0.1), 0.95, "down", "不管"), bot(P(4.95, 0.2), 0.95, "happy", "有管理"))
        out.append(g)
        out.append(foot("SWE-Bench・有管理平均 − 完全不管・四個模型平均", None))
        return out
    if S.at("f12"):
        out.append(VGroup(card(10.0, 4.0, P(0, 0.35), C_AMBER), lifebuoy(P(-2.8, 0.35), 1.35), bot(P(-2.8, 0.5), 0.75, "happy", "Agent", chest=False),
                          B("保命，", 0.070, C_AMBER).move_to(P(1.6, 0.8)), B("不是加分", 0.070, C_WHITE).move_to(P(1.6, -0.2))))
        return out
    if S.only("f13", "f15"):
        g = VGroup(card(5.6, 4.3, P(-3.1, 0.35), C_AMBER), B("8 組實驗", 0.044, C_WHITE).move_to(P(-3.1, 2.0)))
        for i in range(8):
            rr, cc = divmod(i, 4)
            c = P(-4.75 + 1.1 * cc, 0.95 - 1.1 * rr)
            g.add(RoundedRectangle(corner_radius=0.08, width=0.9, height=0.9).set_fill(CARD_BG2, 1).set_stroke(C_AMBER if i < 7 else C_DIM, 2).move_to(c))
            if i < 7:
                g.add(crown(c, 0.9))
        g.add(B("預設套餐：7／8 最省", 0.046, C_AMBER).move_to(P(-3.1, -1.4)))
        out.append(g)
        if S.at("f14"):
            out.append(VGroup(card(5.6, 4.3, P(3.1, 0.35), C_GREEN), gauge(P(2.0, 0.25), 3.0, 0.6),
                              scissors(P(3.8, 0.55), 1.2), B("先免費攔下", 0.044, C_GREEN).move_to(P(3.9, -0.4)),
                              B("少叫摘要", 0.044, C_WHITE).move_to(P(3.9, -1.1))))
        out.append(foot("8 組＝4 個模型 × 2 個考場・每題成本・不含完全不管", None))
        return out
    g = VGroup(card(5.6, 4.3, P(-3.1, 0.35), C_CTX), tag("② 存起來再叫回", C_CTX, P(-3.1, 2.0), 0.042), drawer(P(-3.1, 0.55), 1.8, True),
               B("recall_event：0", 0.042, C_SUB).move_to(P(-3.1, -0.85)))
    out.append(g)
    out.append(VGroup(card(5.6, 4.3, P(3.1, 0.35), C_AMBER), B("開了它的設定", 0.042, C_WHITE).move_to(P(3.1, 1.6)),
                      B("56.3%", 0.074, C_AMBER).move_to(P(3.1, 0.7)), B("從沒叫過", 0.044, C_WHITE).move_to(P(3.1, -0.1)),
                      tag("準確率沒變好", C_SUB, P(3.1, -1.05), 0.042)))
    return out


# ============================ sc07 06・沒有通用最佳解，那怎麼調？ ============================
def sc07(k):
    S = _Seq("sc07", k)
    out = [dark_canvas(C_AMBER, P(0, 1.8)), badge("06・沒有通用最佳解，那怎麼調？", C_AMBER)]
    if S.at("g1"):
        out.append(panel(P(0, 0.4), (0, 1, 2), (0, 1), 9.0, 2.6, flipped=(0, 1, 2)))
        out.append(B("沒有通用最佳解", 0.064, C_AMBER).move_to(P(0, 2.45)))
        return out
    if S.only("g2", "g4"):
        r1 = VGroup(card(12.0, 2.0, P(0, 1.45), C_PLAN), tag("規劃", C_PLAN, P(-4.8, 1.45), 0.044),
                    bot(P(-3.2, 1.5), 0.62, "happy", "30B"), B("救命", 0.050, C_GREEN).move_to(P(-1.8, 1.45)),
                    bot(P(0.3, 1.5), 0.62, "neutral", "550B"), bot(P(2.4, 1.5), 0.62, "neutral", "Mistral"),
                    B("省錢", 0.050, C_AMBER).move_to(P(4.5, 1.45)))
        out.append(r1)
        if S.on("g3"):
            r2 = VGroup(card(12.0, 2.0, P(0, -0.8), C_BASH), tag("動作空間", C_BASH, P(-4.55, -0.8), 0.044),
                        bot(P(-2.65, -0.75), 0.62, "neutral", "30B"), bot(P(-1.0, -0.75), 0.62, "neutral", "120B"),
                        tool_tray(P(0.6, -0.8), 8, 4, 0.2, 0.06), bot(P(2.75, -0.75), 0.62, "happy", "550B"),
                        bash_term(P(4.5, -0.8), 1.5, 0.9, ("$ bash",)))
            out.append(r2)
        return out
    if S.only("g4", "g7"):
        fails = {0: C_RED}
        if S.on("g5"):
            fails[2] = C_RED
        g = VGroup(card(12.0, 4.4, P(0, 0.3)), flow_line(P(0, -0.15), w=9.6, fails=fails))
        g.add(bot(P(-4.8, 0.95), None, "down", "30B"), B("56.3%", 0.050, C_RED).move_to(P(-3.45, 1.2)))
        if S.on("g5"):
            g.add(bot(P(0.6, 0.95), 0.7, "focus", "550B"), bot(P(2.6, 0.95), 0.7, "focus", "Mistral"),
                  B("約 57%～65%", 0.046, C_RED).move_to(P(1.6, 2.0)))
        if S.at("g6"):
            g.add(B("找不到該改哪裡", 0.042, C_WHITE).move_to(P(-4.0, -1.4)), B("改得對不對", 0.042, C_WHITE).move_to(P(1.6, -1.4)))
        out.append(g)
        out.append(foot("各模型沒解出來的 SWE-Bench 執行：最早失敗的階段", None))
        return out
    if S.only("g7", "g9"):
        out.append(VGroup(card(3.6, 4.3, P(-4.3, 0.35), CARD_STROKE), B("通過率", 0.046, C_SUB).move_to(P(-4.3, 0.9)),
                          B("不夠看", 0.044, C_RED).move_to(P(-4.3, 0.0))))
        names = ("沒改檔就結束", "重複修補次數", "改檔後驗證回合")
        for i, nm in enumerate(names):
            x = -0.5 + 3.3 * i
            on = S.on("g8")
            g = VGroup(card(3.0, 4.3, P(x, 0.35), C_AMBER if on else CARD_STROKE), meter(P(x, 0.6), 0.75, 0.25 + 0.25 * i))
            g.add(B(nm, 0.042, C_WHITE).move_to(P(x, -0.75)))
            if not on:
                fade(g, 0.3)
            out.append(g)
        return out
    if S.at("g9"):
        out.append(VGroup(card(5.2, 4.3, P(-3.3, 0.35), C_AMBER), file_doc(P(-4.4, 0.7), PAPER, 1.2), B("你的任務", 0.044, C_WHITE).move_to(P(-4.4, -0.55)),
                          toggle(P(-2.2, 0.6), True, None, C_AMBER, 1.5), B("A／B", 0.044, C_AMBER).move_to(P(-2.2, -0.15))))
        out.append(VGroup(card(2.9, 4.3, P(0.95, 0.35), C_TOOLS), tool_tray(P(0.95, 0.9), 8, 4, 0.26, 0.08), B("全工具", 0.044, C_TOOLS).move_to(P(0.95, -0.55))))
        out.append(VGroup(card(2.9, 4.3, P(4.2, 0.35), C_BASH), bash_term(P(4.2, 0.9), 2.0, 1.1, ("$ bash",)), B("純 Bash", 0.044, C_BASH).move_to(P(4.2, -0.55))))
        return out
    g = VGroup(card(12.0, 4.4, P(0, 0.3), C_AMBER), B("證據的範圍", 0.046, C_AMBER).move_to(P(-4.3, 2.1)))
    items = [("g10", lambda c: dice(c, 1.0), "每題只跑一次"), ("g10", lambda c: py_files(c, 3, 0.8), "全是 Python"),
             ("g10b", lambda c: bash_term(c, 0.9, 0.6, ("$",)), "Terminal-Bench 許多差距不顯著"),
             ("g10b", lambda c: bot(c, 0.55, "neutral", "550B", chest=False), "尺寸≈能力（粗略）"),
             ("g11", lambda c: lock_icon(c, C_SUB, 1.4), "綁定這一份實作"), ("g11", lambda c: check(c, C_GREEN, 1.6), "自己再驗一次")]
    for i, (sid, mk, t) in enumerate(items):
        if S.on(sid):
            col_, row_ = i % 2, i // 2
            c = P(-5.25 + 7.0 * col_, 1.15 - 1.1 * row_)   # 最長的一句放左欄（v012 成片審第 2 輪）
            ic = mk(c)
            tx = B(t, 0.042, C_WHITE)
            tx.move_to(P(c[0] + 0.62 + tx.width / 2, c[1]))
            g.add(ic, tx)
    out.append(g)
    return out


# ============================ sc08 三句帶走 ============================
def sc08(k):
    S = _Seq("sc08", k)
    out = [dark_canvas(C_GREEN, P(0, 1.8)), badge("3 句帶走", C_GREEN)]
    data = [("r2", ["開關方向會翻", "換模型・任務・視窗"], C_AMBER),
            ("r3", ["弱模型：鷹架", "強模型：打包＋煞車"], C_PLAN),
            ("r5", ["保命不是加分", "成本失敗點一起看"], C_CTX)]
    for i, (sid, lines, col) in enumerate(data):
        x = -4.25 + 4.0 * i
        on = S.on(sid)
        g = VGroup(bento_card(3.8, 4.3, stroke=col if on else CARD_STROKE, pos=P(x, 0.5)), num_badge(f"0{i + 1}", col, P(x - 1.35, 2.2)))
        if on:
            tx = [B(lines[0], 0.044, C_WHITE), B(lines[1], 0.040, col)]
            if i == 1 and not S.on("r4"):
                tx = [B(lines[0], 0.044, C_WHITE)]
            g.add(VGroup(*tx).arrange(DOWN, buff=0.18).move_to(P(x, -0.85)))
            if i == 0:
                for j in range(3):
                    tg = toggle(P(x - 1.0 + 1.0 * j, 0.85), j % 2 == 0, None, SW_COLS[j], 0.95)
                    tg[0].set_stroke(C_AMBER, 3)
                    g.add(tg)
            elif i == 1:
                g.add(scaffold(P(x - 0.9, 0.8), 0.7, 1.2), bot(P(x - 0.9, 1.25), 0.4, "happy", "30B", chest=False))
                if S.on("r4"):
                    g.add(brake(P(x + 0.85, 0.65), 0.7), bot(P(x + 0.85, 1.35), 0.45, "happy", "550B", chest=False))
            else:
                g.add(lifebuoy(P(x - 0.8, 0.8), 0.5), meter(P(x + 0.85, 0.65), 0.45, 0.6))
        else:
            fade(g, 0.25)
        out.append(g)
    if S.on("r6"):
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


FIT_BOX = (-6.2, 6.2, -1.62, 2.86)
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
