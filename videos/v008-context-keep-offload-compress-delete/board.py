"""v008 靜態分鏡：每句一拍，Dark Terminal Bento 獨立章節舞臺（鏡頭 UP*0.95、寬 14）。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH=<repos>/datasciocean-video/.sysdeps/lib YTV_VIDEO=v008-context-keep-offload-compress-delete \
    PYTHONPATH=lib:videos/v008-context-keep-offload-compress-delete \
    uv run python -m manim -qm videos/v008-context-keep-offload-compress-delete/board.py Storyboard
  uv run python lib/checks/board.py v008-context-keep-offload-compress-delete

每場一個 builder：scNN(k) 回傳第 k 句（0 起算）時畫面上的所有物件。builder 內用句子 ID 判斷（S.on("p6")），
腳本插句、刪句時不必改索引。之後動畫（scenes.py）沿用同一套 builder 當關鍵影格。
"""
from kit import *  # noqa: F401,F403
from world import *  # noqa: F401,F403
from world import _icon  # noqa: F401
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


# ============================ sc01 Context 爆了 ============================
TERM_LINES = ['$ search "context"', "$ read doc_07.md", '$ search "cache"', "$ read notes.txt"]


def sc01(k):
    S = _Seq("sc01", k)
    out = [dark_canvas(C_RED, P(3.5, 1.8))]
    if S.only("h1", "h7"):
        n = {"h1": 4, "h2": 11, "h3": 16}.get(S.sid, 22)
        term = terminal_window(TERM_LINES[: (2 if S.at("h1") else 4)], 7.4, 2.0, P(-2.0, 1.95), C_SUB)
        out.append(term)
        frac = {"h1": 0.22, "h2": 0.5, "h3": 0.66}.get(S.sid, 0.9)
        if S.on("h6"):
            frac = 0.15
        gauge = token_gauge(frac, P(4.25, 1.95), 3.2, mark75=S.on("h5"))
        out.append(gauge)
        if S.on("h5") and not S.on("h6"):
            out.append(caption("75%", P(4.25 + 3.2 * 0.25, 1.45), C_AMBER))
        tray = ctx_tray(0 if S.on("h6") else n, P(0, -0.35), 11.6, cap=S.on("h4"), squashed=S.on("h6"))
        out.append(tray)
        if S.on("h4") and not S.on("h6"):
            out.append(T("上限", 0.038, C_RED).move_to(P(5.45, -1.15)))
        if S.on("h6"):
            pr = press(P(0, -0.12), 6.0, rod=0.08).set_z_index(4)
            pr.overlap_ok = True   # 液壓機正壓在托盤上（本場唯一的 overlap_ok）
            out.append(pr)
            out.append(caption("整段換成摘要", P(3.4, -1.25), C_SUB))
    else:
        tag = S.on("h12")
        if not tag:
            g_state = {"h7": "plain", "h8": "marked", "h9": "marked", "h10": "marked"}.get(S.sid, "crushed")
            grid = grid100(P(-2.2, 0.75), state=g_state)
            out.append(grid)
            out.append(T("100 條搜尋結果", 0.040, C_SUB).move_to(P(-2.2, -0.95)))
            if S.on("h8"):
                lg = VGroup(*[pill_badge(t, C_RED, 0.2, 0.038, C_WHITE) for t in ("#30", "#31", "#57")]).arrange(RIGHT, buff=0.18)
                lg.move_to(P(2.9, 1.7))
                out.append(lg)
            if S.on("h9"):
                out.append(T("97 條要原文", 0.040, C_GREEN).move_to(P(2.9, 0.95)))
            if S.on("h10"):
                if S.at("h10"):
                    out.append(press(P(-2.2, 2.3), 3.2, rod=0.3).set_z_index(4))
                    out.append(T("全部壓成摘要", 0.040, C_SUB).move_to(P(2.9, 0.2)))
            if S.on("h11"):
                out.append(big_stamp("97 條原文被改寫", C_RED, P(2.9, -0.35), -6, 0.044))
        else:
            xs = [-2.55, -0.45, 1.65, 3.75, 5.6]
            bins = bins_row(BIN_Y)
            bins.seam_bins = True      # _boxed 會把它對齊到 sc02 第一拍的五格，接縫只換亮度
            out.append(bins)
            pile = VGroup(*[text_block(P(-0.9 + dx, 1.4 + dy), c, 1.5, 1.0, 3, op=0.55).rotate(r * DEGREES)
                            for dx, dy, c, r in ((-1.1, -0.1, C_BLUE, -8), (0.0, 0.15, C_GREEN, 4), (1.1, -0.05, C_ORANGE, -3),
                                                 (-0.5, 0.75, C_PURPLE, 7), (0.6, 0.8, C_SUB, -6))])
            pile.seam_pile = True      # 「面前一堆內容」
            pile.overlap_ok = True
            out.append(pile)
            out.append(plumb_at(P(0, 1.3), 0.30, curled=True, mood="think"))
    return out


# ============================ sc02 三個問題，五個去處 ============================
LAMP_Y = 2.4
LAMPS = [("之後要原文？", -1.7), ("有多大？", 0.75), ("常常小改？", 3.1)]
BIN_Y = -0.85


def _lamps(lit_idx):
    return VGroup(*[q_lamp(t, P(x, LAMP_Y), j in lit_idx) for j, (t, x) in enumerate(LAMPS)])


def sc02(k):
    S = _Seq("sc02", k)
    out = [dark_canvas(C_GREEN, P(-3.0, 1.6))]
    out.append(chapter_badge("01・三個問題，五個去處", C_GREEN))
    # ---- harness 外殼（p15 起）----
    if S.on("p15"):
        if S.on("p18"):
            out.append(bins_row(BIN_Y, lit=["留", "壓摘要", "刪"], missing=("存檔", "原地改")))
        else:
            out.append(dim(bins_row(BIN_Y), 0.35))
        shell = box(5.6, 2.1, C_SUB, CARD_BG2, 0.9, P(0.6, 1.3), 0.3, 2.6)
        out.append(VGroup(shell, chip(P(0.6, 1.5), "模型", C_SUB, 0.95),
                          T("組裝 context 的那層程式", 0.040, C_SUB).move_to(P(0.6, 0.58))))
        out.append(B("harness", 0.048, C_WHITE).move_to(P(-1.2, 2.72)))
        if S.at("p15"):
            out.append(VGroup(blocks_row([C_BLUE, C_GREEN, C_PURPLE, C_ORANGE], -5.6, 1.6, 0.42, 0.5),
                              Arrow(P(-3.6, 1.6), P(-2.35, 1.6), buff=0, stroke_width=5).set_color(C_SUB)))
        return out
    # ---- 全景：p1–p4、p14 之後 ----
    close = S.only("p5", "p14")
    if not close:
        lit = BIN_ORDER if S.on("p14") else []
        out.append(bins_row(BIN_Y, lit=lit))
        mood = "happy" if S.on("p14") else ("think" if S.on("p4") else "neutral")
        out.append(claw(P(-4.5, 1.55), 1.3, mood=mood, open_=True, rod=0.3))
        if S.at("p2"):
            out.append(VGroup(*[file_icon("", P(-1.6 + 1.5 * i, 1.4), C_SUB, 0.85, 1.05)[:2] for i in range(5)]))
        if S.on("p3"):
            out.append(_lamps([0, 1, 2] if S.on("p4") else []))
        return out
    # ---- 特寫：每個去處一拍一件事 ----
    if S.at("p5"):
        out.append(_lamps([0]))
        cl = claw(P(-0.2, 1.05), 1.6, mood="think", open_=False, rod=0.25)
        out.append(cl)
        out.append(text_block(cl.grip + P(0, -0.55), KEEP, 1.6, 1.1, 4))
        return out
    if S.at("p5b"):
        out.append(_lamps([0, 1]))
        out.append(text_block(P(0.6, 1.25), KEEP, 1.4, 0.95, 3))
        out.append(VGroup(Arrow(P(-0.1, 0.65), P(-2.2, -0.15), buff=0, stroke_width=5).set_color(KEEP),
                          Arrow(P(1.3, 0.65), P(3.4, -0.15), buff=0, stroke_width=5).set_color(OFFL)))
        out.append(VGroup(caption("不大", P(-2.4, 0.75), KEEP), caption("很大", P(3.6, 0.75), OFFL)))
        out.append(VGroup(bin_box("留", P(-3.0, -1.05), 2.6, 1.3, icon_s=1.3, icon_dy=0.15),
                          bin_box("存檔", P(4.2, -1.05), 2.6, 1.3, icon_s=1.3, icon_dy=0.15)))
        return out
    out.append(claw(P(-4.8, 1.1), 1.1, mood="neutral", open_=True, rod=0.3))
    if S.at("p6"):
        out.append(_lamps([0, 1]))
        out.append(bin_box("留", P(-0.4, 0.15), 3.6, 3.0, icon_s=2.2, frac=0.052, icon_dy=0.75,
                           content=text_block(P(-0.4, -0.05), KEEP, 1.6, 1.0, 3)))
        out.append(note_card("任何改寫都可能失真", P(3.9, 0.15), KEEP, 0.044))
    if S.at("p7", "p8"):
        out.append(_lamps([0, 1]))
        out.append(bin_box("存檔", P(-1.2, 0.15), 3.2, 3.0, icon_s=2.2, frac=0.052, icon_dy=0.75,
                           content=drawer_tag("→ results.txt", P(-1.2, -0.25))))
        out.append(file_icon("results.txt", P(3.6, 0.6), OFFL, 1.9, 2.1))
        if S.at("p7"):
            out.append(Arrow(P(0.6, 0.35), P(2.4, 0.35), buff=0, stroke_width=5).set_color(OFFL))
        else:
            out.append(VGroup(Line(P(2.6, 0.75), P(0.55, -0.25)).set_stroke(OFFL, 5),
                              pill_badge("grep", OFFL, 0.2, 0.044, C_WHITE, P(1.55, 0.85))))
            out.append(caption("摘要有損，存檔無損", P(3.6, -1.5), C_WHITE, 0.046))
    if S.at("p9"):
        out.append(_lamps([0]))
        out.append(caption("不要原文", P(-1.7, 1.75), COMP))
        out.append(text_block(P(-2.0, 0.0), COMP, 2.4, 1.9, 6))
        out.append(VGroup(press(P(1.0, 0.75), 1.6, rod=0.3), Arrow(P(-0.5, 0.0), P(0.9, 0.0), buff=0, stroke_width=5).set_color(COMP)))
        slab = RoundedRectangle(corner_radius=0.05, width=2.6, height=0.32).set_fill(COMP, 0.85).set_stroke(width=0).move_to(P(3.6, 0.0))
        crumbs = VGroup(*[Dot(P(2.7 + 0.35 * i, -0.45 - 0.22 * (i % 3)), radius=0.06, color=COMP) for i in range(6)])
        out.append(VGroup(slab, crumbs))
        out.append(B("壓摘要：省空間，失真可接受", 0.046, COMP).move_to(P(1.0, -1.35)))
    if S.at("p10"):
        out.append(_lamps([0]))
        out.append(bin_box("刪", P(0.6, -0.1), 3.2, 2.7, icon_s=2.2, frac=0.052, icon_dy=0.55))
        chunk = text_block(P(3.9, 1.3), C_SUB, 1.3, 0.9, 3, op=0.12)
        chunk.add(Line(chunk.get_corner(UL), chunk.get_corner(DR)).set_stroke(DEL, 4), Line(chunk.get_corner(DL), chunk.get_corner(UR)).set_stroke(DEL, 4))
        out.append(chunk)
        out.append(Arrow(P(3.2, 0.9), P(2.3, 0.3), buff=0, stroke_width=5).set_color(DEL))
        out.append(caption("已經沒用：直接刪", P(4.1, -0.9), DEL, 0.046))
    if S.on("p11"):
        out.append(_lamps([2]))
        if S.at("p11"):
            out.append(sudoku(P(0.6, 0.15), 3.4))
        elif S.at("p12"):
            out.append(sudoku(P(0.6, 0.15), 3.4))
            out.append(VGroup(sudoku_cell(P(0.6, 0.15), 3.4, (6, 9)), pencil(P(1.55, 0.45), 1.3)))
            out.append(B("16 × 16", 0.050, C_WHITE).move_to(P(4.0, 0.9)))
            out.append(T("每回合只改一格", 0.044, EDIT).move_to(P(4.0, 0.2)))
        else:
            out.append(VGroup(sudoku(P(-1.3, 0.35), 2.7, hi=(6, 9)), pencil(P(-0.55, 0.6), 1.1),
                              B("原地改", 0.046, EDIT).move_to(P(-1.3, -1.35))))
            out.append(VGroup(sudoku(P(3.5, 0.35), 2.7, hi=None, err=(3, 11)),
                              B("重寫整盤：又貴又易錯", 0.044, C_SUB).move_to(P(3.5, -1.35))))
    return out


# ============================ sc03 把 context 變成一個檔案 ============================
def sc03(k):
    S = _Seq("sc03", k)
    out = [dark_canvas(C_BLUE, P(2.5, 1.6))]
    out.append(chapter_badge("02・把 context 變成一個檔案", C_BLUE))
    if S.only("m1", "m10"):
        out.append(title_pill("Context Language Models", 1.6))
    if S.at("m1"):
        out.append(bin_box("原地改", P(-0.6, 0.4), 3.6, 2.8, icon_s=2.2, frac=0.052, icon_dy=0.65))
        out.append(big_stamp("缺", C_RED, P(2.4, -0.7), -24, 0.060).set_opacity(0.8))
    if S.at("m2"):
        out.append(VGroup(gear_lock(P(-3.0, 0.95)), T("規則定死", 0.040, C_SUB).move_to(P(-3.0, -0.25))))
        out.append(VGroup(vending(P(2.6, 0.85)), T("人設計的選單", 0.040, C_SUB).move_to(P(2.6, -0.95))))
    if S.only("m3", "m8"):
        if S.only("m3", "m5"):
            out.append(file_icon("context 檔案", P(-4.4, 1.0), C_BLUE))
        else:
            out.append(VGroup(grid100(P(-4.4, 1.05), cell=0.14, gap=0.035, state="plucked"),
                              *[pill_badge(t, C_RED, 0.2, 0.038, C_WHITE, P(-5.85 + 1.28 * j, -0.45)) for j, t in enumerate(("#30", "#31", "#57"))]))
        lines = ["$ sed -i ...", "  [turn 1] ..."] if S.only("m3", "m5") else ["$ python3 ...", "  removed #30 #31 #57"]
        out.append(terminal_window(lines if S.on("m4") else [], 5.2, 2.0, P(0.6, 1.0), C_BLUE))
        out.append(pill_badge("CLM", C_BLUE, 0.2, 0.040, C_WHITE, P(-4.4, 2.55)))
        if S.on("m4"):
            out.append(pill_badge("Bash", C_GREEN, 0.18, 0.038, C_WHITE, P(2.65, 2.5)))
        if S.on("m6"):
            out.append(VGroup(Arrow(P(3.3, 1.0), P(4.4, 1.0), buff=0, stroke_width=5).set_color(C_BLUE), chip(P(5.2, 1.0), "模型", C_BLUE, 0.8)))
    if S.only("m8", "m10"):
        sb = VGroup(box(4.2, 2.2, C_GREEN, CARD_BG, 0.95, P(-2.9, 0.8), 0.18, 2.2), B("計分板", 0.040, C_GREEN).move_to(P(-4.2, 1.55)))
        for r in range(3):
            sb.add(T(f"sub-agent {r + 1}", 0.038, C_WHITE).move_to(P(-3.6, 0.9 - 0.45 * r)),
                   *[Dot(P(-2.2 + 0.36 * c, 0.9 - 0.45 * r), radius=0.1, color=(C_GREEN if (r + c) % 3 else C_AMBER)) for c in range(4)])
        out.append(sb)
        dx = 0 if S.on("m9") else 2.9    # 單獨出場時置中，m9 函式卡進來才讓位
        sb.shift(RIGHT * dx)
        if S.on("m8b"):
            out.append(counter_box("163", P(-2.9 + dx, -0.85), C_GREEN, 0.05, "次原地編輯"))
        if S.on("m9"):
            fn = VGroup(box(4.2, 2.2, C_BLUE, CARD_BG, 0.95, P(2.9, 0.8), 0.18, 2.2),
                        Text("def compact_turns():", font=MONO, font_size=21, color=C_BLUE).move_to(P(2.9, 1.25)),
                        Text("    ...", font=MONO, font_size=24, color=C_SUB).move_to(P(2.2, 0.75)))
            out.append(fn)
            out.append(counter_box("37", P(2.9, -0.85), C_BLUE, 0.05, "次呼叫"))
    if S.on("m10"):
        out.append(title_pill("ContextBench", 1.6))
        paper = VGroup(box(3.6, 2.9, C_BLUE, CARD_BG, 0.95, P(-3.3, 0.55), 0.14, 2.2))
        for r, (t, ok) in enumerate((("推理", False), ("知識", False), ("管理 context", True))):
            y = 1.0 - 0.6 * r
            tt = T(t, 0.044, C_WHITE if ok else C_DIM).move_to(P(-3.6, y))
            paper.add(tt)
            if ok:
                paper.add(Text("✓", font=FONT, font_size=34, color=C_GREEN).move_to(P(-1.9, y)))
            else:
                st = Line(tt.get_left() + LEFT * 0.08, tt.get_right() + RIGHT * 0.08).set_stroke(C_RED, 4)
                st.cross_ok = True
                paper.add(st)
        if not S.on("m13"):
            paper.shift(RIGHT * 3.3)     # 單獨出場時置中
        out.append(paper)
        if S.at("m13"):
            bars = VGroup()
            for r, (lab, wv, col) in enumerate((("現有方法", 1.5, C_SUB), ("CLM", 4.4, C_ORANGE))):
                y = 1.15 - 1.0 * r
                bars.add(T(lab, 0.044, col).move_to(P(0.55, y), aligned_edge=LEFT))
                bars.add(Rectangle(width=wv, height=0.42).set_fill(col, 0.85).set_stroke(width=0).move_to(P(0.6 + wv / 2, y - 0.45)))
            bars.add(T("接近滿分", 0.040, C_ORANGE).move_to(P(3.6, 0.15)))
            out.append(bars)
        if S.on("m15"):
            out.append(note_card("同一團隊出的題", P(0.2, 2.35), C_AMBER, 0.042).rotate(3 * DEGREES))
            out.append(pill_badge("刪哪段：題目已寫明", C_AMBER, 0.2, 0.042, C_WHITE, P(-3.3, -1.38)))
        if S.on("m18"):
            out.append(VGroup(box(4.6, 1.0, C_GREEN, CARD_BG, 0.95, P(2.6, 1.2), 0.14, 2.4),
                              B("能動手的範圍　✓", 0.046, C_GREEN).move_to(P(2.6, 1.2))))
            out.append(VGroup(box(4.6, 1.0, C_DIM, CARD_BG, 0.95, P(2.6, -0.05), 0.14, 1.8),
                              T("會判斷該留什麼　？", 0.046, C_SUB).move_to(P(2.6, -0.05))))
        if S.on("m19"):
            out.append(T("GPT-5.4・32K・附操作說明＋用量顯示", 0.040, C_SUB).move_to(P(2.6, -1.05)))
    return out


# ============================ sc04 改在哪裡，價差好幾倍 ============================
def sc04(k):
    S = _Seq("sc04", k)
    out = [dark_canvas(C_ORANGE, P(-2.5, 1.6))]
    out.append(chapter_badge("03・改在哪裡，計算量差好幾倍", C_ORANGE))
    if S.only("d1", "d7"):
        ff = 6 if S.on("d4") else None
        out.append(domino_row(12, P(0, 1.0), fallen_from=ff, cache=S.on("d2")))
        if S.on("d2") and not S.on("d4"):
            out.append(pill_badge("prefix cache", C_GREEN, 0.16, 0.040, C_WHITE, P(0, -0.35)))
        if S.on("d3") and not S.on("d4"):
            kv = VGroup(RoundedRectangle(corner_radius=0.08, width=7.9, height=0.34).set_fill(opacity=0).set_stroke(C_GREEN, 2.5).move_to(P(0, 0.33)),
                        Arrow(P(5.0, 0.33), P(4.05, 0.33), buff=0, stroke_width=4).set_color(C_GREEN))
            kv.cross_ok = True   # 外框圈住每張骨牌底下那一格中間狀態
            out.append(kv)
            out.append(T("KV cache", 0.040, C_GREEN).move_to(P(5.75, 0.33)))
        if S.on("d4"):
            out.append(VGroup(B("沿用", 0.040, C_GREEN).move_to(P(-2.9, 2.2)), B("重算", 0.040, C_RED).move_to(P(3.0, 2.2))))
        if S.at("d6"):
            step = 0.66
            x0 = -5.5 * step
            links = VGroup(*[ArcBetweenPoints(P(x0 + i * step, 1.7), P(x0 + (i + 1) * step, 1.7), angle=-PI / 2).set_stroke(C_AMBER, 3)
                             for i in range(11)])
            links.cross_ok = True
            out.append(links)
            out.append(caption("每一張都取決於前面全部", P(0, -0.4), C_AMBER, 0.044))
    if S.only("d7", "d11"):
        xs = [-3.6, -1.0, 1.6]
        a = seg_block("A", P(xs[0], 1.0), 2.3, C_GREEN)
        if S.on("d9"):
            b = seg_block("B′", P(xs[1], 1.0), 2.3, C_RED, fallen=True)
            c = seg_block("C", P(xs[2], 1.0), 2.3, C_RED, fallen=True)
        else:
            b = seg_block("B", P(xs[1], 1.0), 2.3, C_GREEN)
            c = seg_block("C", P(xs[2], 1.0), 2.3, C_GREEN)
        out += [a, b, c]
        ghost = Rectangle(width=10.0, height=2.1).set_fill(opacity=0).set_stroke(opacity=0).move_to(P(0.18, 0.45))
        ghost.nocheck = True     # d7–d10 共用同一個外框：每拍置中時 A／B／C 不跟著上下跳，原地變色就好
        out.append(ghost)
        if S.at("d8"):
            out.append(seg_block("+", P(4.1, 1.0), 2.0, C_ORANGE))
            out.append(caption("只追加", P(4.1, -0.25), C_ORANGE))
        if S.at("d10"):
            out.append(B("沒變也要重算", 0.044, C_RED).move_to(P(1.6, -0.35)))
    if S.only("d11", "d14"):
        out.append(ruler_bar(P(1.0, 1.95), 9.0))
        out.append(T("20,000 tokens", 0.040, C_SUB).move_to(P(1.0, 2.6)))
        if S.on("d12"):
            out[-2] = ruler_bar(P(1.0, 1.95), 9.0, mark=18000, red_from=18000)
            out.append(VGroup(T("改在 18,000", 0.038, C_WHITE).move_to(P(-5.0, 1.95)), T("重算約 2,000", 0.038, C_RED).move_to(P(4.4, 1.1))))
        if S.on("d13"):
            out.append(ruler_bar(P(1.0, 0.15), 9.0, mark=2000, red_from=2000))
            out.append(VGroup(T("改在 2,000", 0.038, C_WHITE).move_to(P(-5.0, 0.15)), T("重算約 18,000", 0.038, C_RED).move_to(P(2.6, -0.7))))
            out.append(pill_badge("差 9 倍", C_AMBER, 0.2, 0.046, C_AMBER, P(-5.0, 1.05)))
    if S.only("d14", "d18"):
        out.append(T("Qwen3.6-27B", 0.040, C_SUB).move_to(P(-4.6, 2.6)))
        base_y = -0.75
        vals = [(1.41, "只追加", C_GREEN), (5.74, "改中間", C_ORANGE), (10.81, "改開頭", C_RED)]
        for j, (v, nm, col) in enumerate(vals):
            x = -4.0 + 2.0 * j
            if S.on("d15"):
                out.append(col_bar(v, 10.81, P(x, base_y), 2.6, 1.1, col, top=f"{v:.2f}", bottom=nm))
            else:
                out.append(col_bar(v, 10.81, P(x, base_y), 2.6, 1.1, C_DIM, bottom=nm, op=0.2))
        if S.on("d15"):
            out.append(T("×10¹⁴ FLOPs", 0.038, C_SUB).move_to(P(-4.6, 2.05)))
            out.append(pill_badge("7.7 倍", C_AMBER, 0.2, 0.046, C_AMBER, P(4.6, 1.6)))
        if S.on("d16"):
            out.append(VGroup(note_card("長度為說明而選", P(3.4, 0.75), C_SUB), note_card("理論計算量 ≠ 實測延遲／帳單", P(3.4, 0.0), C_SUB)))
    if S.only("d18", "d21"):
        zones = [("system prompt・長期筆記", 5.0, C_GREEN), ("已定案摘要", 3.0, C_PURPLE), ("最近幾輪", 3.4, C_ORANGE)]
        x = -5.5
        g = VGroup()
        for j, (nm, w, col) in enumerate(zones):
            cx = x + w / 2
            b = box(w - 0.15, 1.0, col, CARD_BG, 0.95, P(cx, 1.3), 0.12, 2.2)
            item = VGroup(b)
            if S.on("d19"):
                item.add(T(nm, 0.038, C_WHITE).move_to(P(cx, 1.3)))
            g.add(item)
            x += w
        out.append(g)
        out.append(VGroup(T("穩定 → 前", 0.040, C_GREEN).move_to(P(-4.0, 2.25)), T("常變 → 後", 0.040, C_ORANGE).move_to(P(4.0, 2.25))))
    if S.on("d21"):
        xs = [-3.0, -0.4, 2.2]
        out += [seg_block("A", P(xs[0], 1.0), 2.3, C_GREEN), seg_block("B′", P(xs[1], 1.0), 2.3, C_ORANGE),
                seg_block("C", P(xs[2], 1.0), 2.3, C_GREEN)]
        brace = VGroup(Line(P(0.95, 1.55), P(0.95, 0.2)).set_stroke(C_BLUE, 7),
                       Line(P(0.95, 0.2), P(0.55, -0.2)).set_stroke(C_BLUE, 7))
        brace.cross_ok = True
        out.append(brace)
        out.append(B("C 還站著", 0.044, C_GREEN).move_to(P(2.2, 0.1)))
        if S.on("d22"):
            out.append(B("快取照樣重用", 0.048, C_GREEN).move_to(P(2.2, 2.15)))
    return out


# ============================ sc05 別整份搬進來 ============================
LANE_A, LANE_B = P(0.15, 1.6), P(0.15, -0.4)
LW = 10.0


def sc05(k):
    S = _Seq("sc05", k)
    out = [dark_canvas(C_BLUE, P(3.0, 1.0))]
    out.append(chapter_badge("04・別整份搬進來", C_BLUE))
    if S.only("r8", "r14"):
        done = 9 if S.on("r11") else 0
        out.append(lane(LANE_A, LW, 9, done=done, lit_nums=False))
        out.append(lane(LANE_B, LW, 9, done=9 if S.on("r12") else 0, lit_nums=False))
    if S.at("r1"):
        out.append(bin_box("存檔", P(-2.0, 0.5), 3.4, 2.8, icon_s=2.2, frac=0.052, icon_dy=0.65))
        out.append(VGroup(crate(P(2.6, 0.9), 1.6), T("大東西？", 0.046, C_SUB).move_to(P(2.6, -0.3))))
    if S.only("r2", "r5"):
        ZL = P(0.4, 0.2)
        out.append(lane(ZL, 10.0, 3, done=1 if S.at("r2") else 3))
        n_lit = 1 if S.at("r2") else 3
        for i in range(3):
            gx = lane_gate_x(ZL, i, 10.0, 3)
            lit = i < n_lit
            out.append(counter_box("整份" if lit else "—", P(gx, 2.05), C_RED if lit else C_DIM, 0.042, ("第一輪", "第二輪", "第三輪")[i]))
        cx = lane_gate_x(ZL, 0, 10.0, 3) + 1.3 if S.at("r2") else lane_gate_x(ZL, 1, 10.0, 3) + 1.45
        out.append(crate(P(cx, ZL[1] + 0.25), 1.3))
        out.append(B("每輪重送一次" if S.at("r2") else "每一輪都再付一次錢", 0.050, C_RED if S.at("r3") else C_WHITE).move_to(P(0.4, -1.1)))
    if S.only("r5", "r8"):
        if S.at("r5"):
            out.append(VGroup(box(7.6, 2.6, C_BLUE, CARD_BG, 0.95, P(0, 0.6), 0.2, 2.4),
                              B("Is Bash All You Need?", 0.060, C_WHITE).move_to(P(0, 1.0)),
                              T("Microsoft・CMU", 0.044, C_SUB).move_to(P(0, 0.05))))
        else:
            out.append(title_pill("Is Bash All You Need?", 1.4))
        if S.on("r5b"):
            g = VGroup()
            hi = set(range(0, 500, 25))
            for i in range(500):
                r, c = divmod(i, 25)
                g.add(Rectangle(width=0.16, height=0.1).set_fill(C_AMBER if (i in hi and S.on("r6")) else "#334155", 0.95).set_stroke(width=0)
                      .move_to(P(-4.2 + 0.2 * c, 2.3 - 0.135 * r)))
            out.append(g)
            out.append(pill_badge("GitLab", C_ORANGE, 0.16, 0.040, C_WHITE, P(3.6, 2.0)))
            out.append(T("標題含「bug」", 0.040, C_SUB).move_to(P(3.6, 1.3)))
            if S.on("r6"):
                out.append(VGroup(T("500 個 issue", 0.040, C_WHITE), T("20 個符合", 0.040, C_AMBER)).arrange(DOWN, buff=0.2).move_to(P(3.6, 0.15)))
    if S.only("r8", "r14"):
        out.append(VGroup(Text("list_issues()", font=MONO, font_size=24, color=C_RED), T("typed tools", 0.044, C_SUB)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
                   .move_to(P(-6.4, LANE_A[1] + 0.05), aligned_edge=LEFT))
        end_a = S.on("r11")
        xa = lane_gate_x(LANE_A, 8, LW) + 0.85 if end_a else lane_gate_x(LANE_A, 0, LW) - 0.85
        out.append(crate(P(xa, LANE_A[1] + 0.12), 1.45))
        if S.at("r8"):
            out.append(caption("500 筆全進來", P(1.6, LANE_A[1] + 0.8), C_RED))
        if S.on("r9"):
            out.append(VGroup(Text("curl | jq | grep", font=MONO, font_size=24, color=C_GREEN)).move_to(P(-6.4, LANE_B[1] + 0.05), aligned_edge=LEFT))
            xb = lane_gate_x(LANE_B, 8, LW) + 0.6 if S.on("r12") else lane_gate_x(LANE_B, 0, LW) - 0.6
            out.append(envelope(P(xb, LANE_B[1] + 0.1), 0.8))
            if S.at("r9"):
                out.append(caption("20 行標題", P(1.6, LANE_B[1] + 0.8), C_GREEN))
        if S.only("r10", "r11"):
            out.append(B("≈ 100,000 token", 0.044, C_RED).move_to(P(xa + 1.0, LANE_A[1] - 0.95)))
        if S.only("r10a", "r11"):
            out.append(B("≈ 400 token", 0.044, C_GREEN).move_to(P(xb + 0.6, LANE_B[1] - 0.8)))
        if S.at("r10b"):
            out.append(B("起始 5,000・之後 9 輪", 0.046, C_WHITE).move_to(P(1.6, LANE_A[1] + 0.8)))
        if S.at("r11"):
            out.append(B("每過一關，整箱重讀一次", 0.044, C_RED).move_to(P(1.6, LANE_A[1] + 0.8)))
        if S.on("r11a"):
            out.append(counter_box("≈ 945,000", P(1.6, LANE_A[1] + 0.8), C_RED, 0.046))
        if S.on("r12"):
            out.append(counter_box("≈ 48,600", P(1.6, LANE_B[1] - 0.85), C_GREEN, 0.046))
            out.append(pill_badge("約 19 倍", C_AMBER, 0.2, 0.050, C_AMBER, P(4.9, 0.45)))
    if S.only("r14", "r18"):
        out.append(title_pill("TheAgentCompany", 1.4))
        full = 7.2
        cut = full * 0.62
        out.append(VGroup(T("未快取輸入", 0.042, C_WHITE).move_to(P(-4.4, 2.3)),
                          T("之前", 0.040, C_SUB).move_to(P(-4.4, 1.6))))
        out.append(VGroup(Rectangle(width=full, height=0.5).set_fill("#64748B", 0.9).set_stroke(width=0).move_to(P(0.4, 1.6))))
        if not S.on("r14a"):
            # 骨架：之後、輸出兩列先暗著（不露數字），r14a 才點亮，版面不跳
            out.append(VGroup(T("之後", 0.040, C_DIM).move_to(P(-4.4, 0.75)),
                              Rectangle(width=full, height=0.5).set_fill(C_DIM, 0.18).set_stroke(C_DIM, 1.5).move_to(P(0.4, 0.75))))
            out.append(VGroup(T("輸出", 0.042, C_DIM).move_to(P(-4.6, -0.4)),
                              Rectangle(width=0.9, height=0.4).set_fill(C_DIM, 0.18).set_stroke(C_DIM, 1.5).move_to(P(-2.6, -0.4))))
            return out
        after = VGroup(Rectangle(width=full - cut, height=0.5).set_fill("#64748B", 0.9).set_stroke(width=0).move_to(P(0.4 - full / 2 + (full - cut) / 2, 0.75)),
                       DashedVMobject(Rectangle(width=cut, height=0.5).set_stroke(C_BLUE, 2.5), num_dashes=36).move_to(P(0.4 + full / 2 - cut / 2, 0.75)))
        out.append(after)
        out.append(T("之後", 0.040, C_SUB).move_to(P(-4.4, 0.75)))
        out.append(B("−97.6k", 0.050, C_BLUE).move_to(P(0.4 + full / 2 - cut / 2, 0.75)))
        out.append(VGroup(T("輸出", 0.042, C_WHITE).move_to(P(-4.6, -0.4)),
                          Rectangle(width=0.9, height=0.4).set_fill(C_SUB, 0.9).set_stroke(width=0).move_to(P(-2.6, -0.4)),
                          T("+0.2k，幾乎沒變", 0.040, C_SUB).move_to(P(-0.6, -0.4))))
        if S.on("r14b"):
            out.append(VGroup(box(2.6, 1.2, C_GREEN, CARD_BG, 0.95, P(3.8, -0.55), 0.12, 2.2),
                              Text("run.py", font=MONO, font_size=22, color=C_GREEN).move_to(P(3.8, -0.25)),
                              T("中間結果留在這", 0.038, C_SUB).move_to(P(3.8, -0.75))))
        if S.on("r14c"):
            out.append(note_card("原文：「可能」", P(3.8, 2.35), C_AMBER, 0.042))
        if S.on("r16"):
            out.append(VGroup(note_card("快取：單價變便宜", P(-3.9, -1.3), C_BLUE, 0.042),
                              note_card("token 數：沒變少", P(0.3, -1.3), C_SUB, 0.042)))
    if S.on("r18"):
        out.append(VGroup(bin_box("留", P(-2.4, 0.4), 3.4, 2.5, icon_s=1.6, frac=0.048, icon_dy=0.4), bin_box("存檔", P(2.4, 0.4), 3.4, 2.5, icon_s=1.6, frac=0.048, icon_dy=0.4)))
        out.append(crate(P(2.4, 2.2), 0.6))
        out.append(drawer_tag("→ issues.json", P(2.4, -1.3)))
        if S.on("r19"):
            out.append(envelope(P(-2.2, 2.25), 1.0))
    return out


# ============================ sc06 丟掉歷史，是一場賭注 ============================
PATH_A, PATH_B = 1.95, -0.25


def sc06(k):
    S = _Seq("sc06", k)
    out = [dark_canvas(C_RED, P(-2.8, 1.4))]
    out.append(chapter_badge("05・丟掉歷史，是一場賭注", C_RED))
    if S.at("s1"):
        out.append(bin_box("刪", P(0, 0.6), 2.8, 2.0))
    if S.only("s2", "s7"):
        out.append(Line(P(-5.6, PATH_A - 0.55), P(5.8, PATH_A - 0.55)).set_stroke(C_DIM, 3))
        out.append(pill_badge("ReAct", C_GREEN, 0.18, 0.040, C_WHITE, P(-4.9, PATH_A + 0.75)))
        big = S.on("s3")
        out.append(backpack(P(1.6 if big else -2.9, PATH_A + (0.15 if big else 0)), 1.35 if big else 0.75, C_GREEN))
        sl = VGroup(*[slip(t, P(0, 0), C_GREEN) for t in ("推理", "動作", "觀察")]).arrange(RIGHT, buff=0.15)
        sl.move_to(P(-0.8 if not big else 4.1, PATH_A + 0.1))
        out.append(sl)
        if S.on("s4"):
            out.append(Line(P(-5.6, PATH_B - 1.2), P(5.8, PATH_B - 1.2)).set_stroke(C_DIM, 3))
            out.append(pill_badge("SKILL.state", C_RED, 0.18, 0.040, C_WHITE, P(-4.6, PATH_B + 0.6)))
            rows = ("任務指令", "結構化狀態", "最新觀察") if S.on("s6") else (("任務指令", "結構化狀態") if S.on("s5") else ())
            if rows:
                out.append(clipboard(P(-1.6, PATH_B - 0.05), rows, 2.6))
            if S.on("s6"):
                out.append(VGroup(shredder(P(2.0, PATH_B + 0.25), 0.8, shreds=True), T("推理用完就丟", 0.038, C_SUB).move_to(P(4.3, PATH_B + 0.2))))
    if S.only("s7", "s11"):
        gone = (0,) if S.on("s8") else ()
        out.append(shelf(P(-1.4, 1.2), [("shelf_42", "item_12"), ("shelf_43", "item_9")], 5.6, gone=gone))
        out.append(slip("訂單：item_12", P(3.6, 2.2), C_AMBER))
        if S.on("s8"):
            out.append(slip("shelf_42: null", P(3.6, 1.2), C_RED))
            out.append(check_mark(C_GREEN, 0.35).move_to(P(5.25, 1.2)))
            out.append(crate(P(3.6, 0.1), 0.6))
    if S.only("s11", "s14"):
        g = VGroup()
        for i in range(10):
            g.add(Rectangle(width=0.42, height=0.24 * (i + 1)).set_fill(C_GREEN, 0.8).set_stroke(width=0).move_to(P(-5.2 + 0.52 * i, 0.4 + 0.12 * (i + 1))))
        out.append(g)
        out.append(B("1+2+…+10 = 55", 0.052, C_GREEN).move_to(P(2.6, 1.3)))
        if S.on("s11b"):
            out.append(VGroup(*[Rectangle(width=0.42, height=0.24).set_fill(C_RED, 0.85).set_stroke(width=0).move_to(P(-5.2 + 0.52 * i, -1.0)) for i in range(10)]))
            out.append(B("1×10 = 10", 0.052, C_RED).move_to(P(2.6, -1.0)))
    if S.only("s14", "s15"):
        out.append(VGroup(backpack(P(0, 0.7), 2.6, C_GREEN), B("？", 0.08, C_AMBER).move_to(P(1.9, 2.3))))
    NL = P(0.4, 0.55)
    if S.only("s15", "s18"):
        out.append(num_line(NL, 0.70, 1.00, 9.0, ticks=[0.70, 0.80, 0.90, 1.00]))
        out.append(VGroup(T("Gemini-3-Flash", 0.040, C_WHITE), T("論文自建的合成環境", 0.038, C_SUB)).arrange(RIGHT, buff=0.6).move_to(P(0.4, 2.5)))
        if S.on("s16"):
            out.append(nl_point(NL, 0.70, 1.00, 0.90, 9.0, C_GREEN, filled=False, label="T=10：0.90"))
            out.append(nl_point(NL, 0.70, 1.00, 0.74, 9.0, C_GREEN, filled=True, label="T=200：0.74", err=0.95 if S.on("s17") else 0.13))
        if S.on("s17"):
            out.append(caption("標準差 ×7", P(-2.6, -0.65), C_WHITE))
    if S.only("s18", "s21"):
        out.append(Line(P(-5.6, -0.65), P(5.8, -0.65)).set_stroke(C_DIM, 3))
        out.append(clipboard(P(-4.2, 0.35), ("任務指令", "結構化狀態", "最新觀察"), 2.5))
        out.append(shredder(P(-0.6, 0.45), 0.9, shreds=S.on("s19")))
        sweat = S.on("s20")
        out.append(claw(P(1.6 if not sweat else 3.0, 1.95), 0.85, mood="worry" if sweat else "think", sweat=sweat, open_=not S.at("s18")))
        if S.at("s18"):
            out.append(slip("早期觀察", P(1.6, 0.85), C_SUB))
        if S.at("s19"):
            out.append(caption("早期觀察", P(-0.6, 1.6), C_SUB))
        if sweat:
            door = VGroup(box(1.1, 2.0, C_SUB, "#1E293B", 1.0, P(5.0, 0.4), 0.06, 2),
                          gear_lock(P(5.0, 0.5), 0.45)[3].copy().move_to(P(5.0, 0.4)))
            out.append(door)
            out.append(caption("找不回來", P(-0.6, 1.75), C_RED))
    if S.only("s21", "s22"):
        out.append(num_line(NL, 0.70, 1.00, 9.0, ticks=[0.70, 0.80, 0.90, 1.00]))
        out.append(T("軟體版本庫 T=25", 0.040, C_WHITE).move_to(P(0.4, 2.5)))
        if S.on("s21b"):
            out.append(nl_point(NL, 0.70, 1.00, 0.94, 9.0, C_GREEN, filled=True, label="保留歷史 0.94", dx=0.7))
            out.append(nl_point(NL, 0.70, 1.00, 0.88, 9.0, C_RED, filled=True, label="SKILL.state 0.88", dx=-1.0))
    if S.only("s22", "s24"):
        out.append(VGroup(shredder(P(-3.8, -0.35), 1.0), T("只留狀態", 0.042, C_RED).move_to(P(-3.8, -1.35))))
        out.append(VGroup(backpack(P(-0.4, -0.35), 1.15, C_GREEN), T("保留歷史", 0.042, C_GREEN).move_to(P(-0.4, -1.35))))
    if S.on("s22"):
        lit = S.on("s23")
        out.append(plumb_at(P(5.0, 1.0), 0.34, curled=not lit, lit=lit, mood="happy" if lit else "think"))
        ghost = Rectangle(width=10.0, height=4.3).set_fill(opacity=0).set_stroke(opacity=0).move_to(P(0.6, 0.45))
        ghost.nocheck = True     # s22–s25 共用同一外框：加新的一行時整組不跟著重新置中跳動（第 2 輪 10:47）
        out.append(ghost)
        if lit:
            out.append(pill_badge("當下就能判斷相關性？", C_AMBER, 0.2, 0.048, C_AMBER, P(-0.6, 2.3)))
        if S.on("s24"):
            post = VGroup(Line(P(1.0, -0.6), P(1.0, 1.4)).set_stroke(C_SUB, 5))
            post.add(pill_badge("能 → 只留狀態", C_RED, 0.2, 0.040, C_WHITE, P(-0.9, 0.85)),
                     pill_badge("沒把握 → 保留歷史", C_GREEN, 0.2, 0.040, C_WHITE, P(3.1, 0.15)))
            out.append(post)
        if S.on("s25"):
            out.append(note_card("或：狀態＋一小段近期歷史", P(1.0, -1.25), C_WHITE))
    return out


# ============================ sc07 壓縮與交接，都會掉東西 ============================
def sc07(k):
    S = _Seq("sc07", k)
    out = [dark_canvas(C_PURPLE, P(0, 1.4))]
    out.append(chapter_badge("06・壓縮與交接，都會掉東西", C_PURPLE))
    if S.at("k1"):
        out.append(bin_box("壓摘要", P(0, 0.6), 2.8, 2.0))
    if S.only("k2", "k7"):
        L, R = P(-3.05, 0.75), P(3.05, 0.75)
        lc = VGroup(box(5.8, 4.0, C_SUB, CARD_BG, 0.95, L + P(0, -0.2), 0.2, 2.0), pill_badge("LLMLingua", C_SUB, 0.16, 0.038, C_WHITE, L + P(-1.55, 1.35)))
        marks = {0: "hl", 1: "x", 2: "x"} if S.on("k3") else None
        lc.add(doc_card(L + P(-1.65, -0.3), ["治療", "病因", "流行病學"], 1.8, marks=marks))
        lc.add(q_bubble("糖尿病怎麼治療？", L + P(1.02, 0.35), frac=0.038))
        if S.on("k3"):
            lc.add(T("有當下問題 → 按相關性刪", 0.038, C_WHITE).move_to(L + P(0.6, -1.65)))
        if not S.on("k5"):
            lc.shift(RIGHT * 3.0)        # 單獨出場時置中，SkillZip 卡進來才讓位
        out.append(lc)
        if S.on("k5"):
            rc = VGroup(box(5.8, 4.0, C_PURPLE, CARD_BG, 0.95, R + P(0, -0.2), 0.2, 2.2), pill_badge("SkillZip", C_PURPLE, 0.16, 0.038, C_WHITE, R + P(-1.7, 1.35)))
            rc.add(skill_book(R + P(-1.0, -0.3), 2.4, 2.1))
            rc.add(q_bubble("？", R + P(1.5, 0.95)))
            rc.add(T("載入時：不知道會被問什麼", 0.038, C_PURPLE).move_to(R + P(0.4, -1.65)))
            out.append(rc)
    if S.only("k7", "k12"):
        out.append(title_pill("SkillZip", 1.4, C_PURPLE))
        if not S.on("k9"):
            torn = True
            out.append(skill_book(P(-2.2, 0.35), 3.4, 3.0, torn=torn))
            if S.at("k7"):
                out.append(q_bubble("代數？", P(1.0, 2.2)))
                page = VGroup(box(2.0, 1.3, C_RED, CARD_BG2, 1.0, P(3.2, 0.9), 0.08, 2.2),
                              T("階乘規則", 0.044, C_RED).move_to(P(3.2, 0.9))).rotate(-14 * DEGREES)
                out.append(page)
                out.append(caption("壓縮時被撕掉", P(3.2, -0.95), C_SUB, 0.042))
            else:
                out.append(q_bubble("階乘？", P(1.0, 2.2)))
                out.append(B("那一頁不見了", 0.050, C_RED).move_to(P(3.0, 0.5)))
        else:
            if not S.on("k11"):
                out.append(VGroup(T("第 3 輪", 0.044, C_SUB).move_to(P(-3.6, 1.4)),
                                  note_card("城市名要 URL encode", P(0.6, 1.4), C_PURPLE, 0.048)))
                if S.on("k10"):
                    out.append(VGroup(T("第 12 輪", 0.044, C_SUB).move_to(P(-3.6, 0.1)),
                                      note_card("城市名要 URL encode", P(0.6, 0.1), C_PURPLE, 0.048)))
            else:
                out.append(note_card("城市名要 URL encode", P(0.0, 0.8), C_GREEN, 0.052))
                out.append(B("兩張合成一張", 0.046, C_GREEN).move_to(P(0.0, -0.2)))
            out.append(T("沒有當下問題 → 只能合併重複", 0.044, C_WHITE).move_to(P(0.0, -1.3)))
    if S.on("k12"):
        merged = S.on("k20")
        if not merged:
            out.append(agent_bot(P(-4.6, 0.45), "主 agent", C_WHITE, 1.5, check=S.on("k19")))
            out.append(handoff_window(P(-2.0, 0.55), 3.0))
            out.append(agent_bot(P(0.3, 0.45), "退貨 agent", C_PURPLE, 1.35, check=S.on("k19")))
        if S.on("k13") and not merged:
            out.append(T("subagent 邊界 = 有損交接", 0.042, C_SUB).move_to(P(0.9, 2.45)))
        rows = ["訂單原文", "發票：已開立，需先作廢"]
        if S.on("k14"):
            marks = {1: "red"} if S.on("k17") else None
            out.append(doc_card(P(3.7, 0.55) if not merged else P(1.4, 0.55), rows, 4.4, marks=marks))
        if S.at("k14"):
            sm = slip("摘要", P(-2.0, 0.55), C_PURPLE); sm.overlap_ok = True  # 從交接窗的缺口遞過去
            out.append(sm)
        if S.on("k15") and not merged:
            out.append(VGroup(q_bubble("能退嗎？", P(-5.5, 2.3)), q_bubble("發票？", P(-3.3, 2.3))))
        if S.on("k16") and not merged:
            rs = slip("可退貨", P(-2.0, 0.55), C_PURPLE); rs.overlap_ok = True  # 從交接窗的缺口穿回來
            out.append(rs)
        if S.on("k18") and not merged:
            # 掉在交接牆正下方的地上（第 2 輪：原本貼著退貨 agent 標籤、底線穿過牆）
            out.append(VGroup(Line(P(-3.5, -1.62), P(0.1, -1.62)).set_stroke(C_DIM, 3),
                              T("發票：已開立，需先作廢", 0.040, C_RED if S.at("k18") else C_DIM).move_to(P(-1.7, -1.3))))
        if merged:
            out.append(agent_bot(P(-3.6, 0.45), "單一 agent loop", C_WHITE, 1.1))
            out.append(T("折回單一 loop", 0.042, C_WHITE).move_to(P(-3.6, 2.2)))
            if S.on("k21"):
                out.append(handoff_window(P(4.2, 0.55), 1.8))
                out.append(T("有些情況仍保留 subagent", 0.040, C_SUB).move_to(P(3.0, -1.3)))
    return out


# ============================ sc08 三句帶走 ============================
def sc08(k):
    S = _Seq("sc08", k)
    out = [dark_canvas(C_GREEN, P(0, 1.0))]
    out.append(chapter_badge("3 句帶走", C_GREEN))
    data = [("01", ["先問三件事", "原文？多大？", "常小改？"], C_GREEN, S.on("z2")),
            ("02", ["改在後面", "大的別整份搬進來"], C_ORANGE, S.on("z3")),
            ("03", ["當下能判斷", "相關性嗎？"], C_RED, S.on("z4"))]
    for i, (n, lines, col, on) in enumerate(data):
        x = -4.45 + 4.0 * i
        card = bento_card(3.65, 3.6, col if on else CARD_STROKE, CARD_BG, 0.95, P(x, 0.95))
        g = VGroup(card, num_badge(n, col, P(x - 1.08, 2.25)))
        if on:
            txt = VGroup(*[B(l, 0.038 if len(l) > 7 else 0.040, C_WHITE) for l in lines]).arrange(DOWN, buff=0.12 if len(lines) > 2 else 0.16).move_to(P(x, 1.22 if len(lines) > 2 else 1.35))
            g.add(txt)
            if i == 0:
                g.add(claw(P(x - 0.95, 0.1), 0.42, mood="happy", rod=0.3))
                g.add(VGroup(*[_icon(kd, P(x + 0.05 + 0.42 * (j % 3), 0.25 - 0.42 * (j // 3)), BIN_COL[kd], 0.55) for j, kd in enumerate(BIN_ORDER)]))
            elif i == 1:
                g.add(domino_row(6, P(x - 0.4, -0.05), fallen_from=5, w=0.16, h=0.55, gap=0.14))
                g.add(envelope(P(x + 1.05, -0.1), 0.8))
            else:
                g.add(shredder(P(x - 0.6, 0.15), 0.55))
                if S.on("z4b"):
                    g.add(note_card("近期紀錄", P(x + 0.62, -0.1), C_GREEN))
        out.append(g)
    if S.on("z5"):
        out.append(plumb_at(P(5.98, -0.45), 0.24, mood="happy"))
        out.append(T("完整文章／在說明欄", 0.038, C_SUB).move_to(P(0.0, -1.35)))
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


FIT_BOX = (-5.95, 5.95, -1.72, 2.95)
NOFIT = {"sc08"}
RECENTER = {"sc01", "sc02", "sc03", "sc04", "sc05", "sc06", "sc07"}   # 每拍再垂直置中（子舞臺一拍一換、上下空間差很多的場）   # x0, x1, y0, y1：卡片與道具可用區（章節膠囊在上方、字幕區在下方）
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


def _seam_align(out):
    """sc01 最後一拍的五格：直接套 sc02 第一拍五格的實際位置與大小（兩場各自的自動縮放不同）。"""
    sb = [m for m in out if getattr(m, "seam_bins", False)]
    if not sb:
        return
    nxt = BUILDERS["sc02"](0)
    tgt = next(m for m in nxt if getattr(m, "is_binsrow", False))
    for a, b in zip(sb[0], tgt):
        a.scale_to_fit_width(b.width).move_to(b.get_center())
    sb[0].fixed_layout = True
    top = tgt.get_top()[1]
    for m in out:
        if getattr(m, "seam_pile", False):
            m.move_to(P(-1.0, top + 1.5))
        if isinstance(m, Plumb):
            m.move_to(P(2.6, top + 1.45))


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
            # kit 的平衡檢查把左上徽章也算進內容範圍：徽章頂～內容底的中心要落在主畫面中心（v007 recenter 同一算法）
            dy = (2 * CAM[0][1] - tb - bot) if badges else (Y0 + Y1) / 2 - (top + bot) / 2
            dy = max(min(dy, Y1 - top), Y0 - bot)
            for m in body:
                m.shift(UP * dy)
        for m in out:
            if getattr(m, "is_badge", False):
                m.fixed_layout = True     # scenes.recenter 不再逐拍移動（整場已置中）
        if scid == "sc01":
            _seam_align(out)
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
