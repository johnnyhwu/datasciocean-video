"""v007 靜態分鏡：每句一拍，Dark Terminal Bento 獨立章節舞臺（鏡頭 UP*0.35、寬 14）。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH=<repos>/datasciocean-video/.sysdeps/lib YTV_VIDEO=v007-videojev-candidate-scoring \
    PYTHONPATH=lib:videos/v007-videojev-candidate-scoring \
    uv run python -m manim -qm videos/v007-videojev-candidate-scoring/board.py Storyboard
  uv run python lib/checks/board.py v007-videojev-candidate-scoring

每場一個 builder：sc0N(k) 回傳第 k 句（0 起算）時畫面上的所有物件。之後動畫沿用同一套座標與元件。
"""
from kit import *  # noqa: F401,F403
from world import *  # noqa: F401,F403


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


# ============================ sc01 視覺謎題 ============================
def sc01(k):
    """版面（v007 精修，使用者看前 25 秒的回饋）：膠捲條／問題列／兩張卡之間各留 ≥ 0.35；
    卡片內所有字距四邊 ≥ 0.30（左右）／0.25（上下）；碼表、終端機、標題、數字都包在卡片同一組裡。"""
    out = [dark_canvas(C_RED, np.array([-3.5, 1.5, 0])), dark_canvas(C_GREEN, np.array([3.6, 1.0, 0]))[2:]]
    out[1].nocheck = True
    strip = film_strip(16, 0.6, 0.30, np.array([0, 3.45, 0]), lit=(), base_col="#24324A")
    strip.fixed_layout = k >= 1      # 這場自己排好垂直位置，不交給 recenter（會把問題列推進膠捲條）
    out.append(strip)
    ROW = 2.45
    if k <= 5:
        q = gray_bar_card(2.7, np.array([-0.85, ROW, 0]), C_SUB)
        opts = VGroup(*[opt_chip(L, C_PURPLE, np.array([1.25 + 0.9 * i, ROW, 0])) for i, L in enumerate("ABC")])
        out += [q, opts]
    if k >= 6:
        out.append(pill_badge("快 129 倍？", C_AMBER, 0.20, 0.046, C_AMBER, np.array([0, ROW + 0.02, 0])))
    if k >= 4:
        out.append(chapter_badge("LVBench・1,549 題", C_SUB, np.array([-4.42, ROW, 0])))
    CY, CH = -0.12, 3.84             # 卡片 y ∈ [-2.04, 1.8]
    top = CY + CH / 2
    TY = top - 0.25 - 0.17           # 標題列中心
    NY, SY = -1.18, -1.66            # 大數字、說明
    # 左紅卡：Thinking
    if k >= 1:
        lc = bento_card(6.0, CH, C_RED, C_RED_BG, 0.82, np.array([-3.3, CY, 0]), 2.8)
        x0 = lc.get_left()[0] + 0.30
        lt = B("THINKING 模式", 0.040, C_RED)
        lt.move_to(np.array([x0 + lt.width / 2, TY, 0]))
        fill = 0.45 if k == 1 else 1.0
        term = reason_term(6, 5.3, 1.6, np.array([-3.3, 0.14, 0]), C_RED, fill, dim=(k >= 3))
        sw = stopwatch(np.array([-0.80, TY - 0.04, 0]), 0.18, C_RED, 0.35 if k == 1 else 0.98)
        left = VGroup(lc, lt, term, sw)
        if k >= 2:
            num = B("144.9 秒／題", 0.054, C_RED)
            sub = T("Qwen3.5-4B Thinking", 0.038, C_SUB)
            left.add(num.move_to(np.array([x0 + num.width / 2, NY, 0])), sub.move_to(np.array([x0 + sub.width / 2, SY, 0])))
        if k >= 3:
            left.add(opt_chip("B", C_PURPLE, np.array([-1.30, NY, 0]), 0.35, 0.8, 0.62))
        out.append(left)
    # 右綠卡：VideoJev
    if k >= 4:
        rc = bento_card(6.0, CH, C_GREEN, C_GREEN_BG, 0.86, np.array([3.3, CY, 0]), 3.0)
        x0 = rc.get_left()[0] + 0.30
        rt = B("VideoJev-4B", 0.040, C_GREEN)
        rt.move_to(np.array([x0 + rt.width / 2, TY, 0]))
        rterm = terminal_window([], 5.3, 0.46, np.array([3.3, 0.70, 0]), C_GREEN)   # 和碼表、標題各留 ≥ 0.22
        cur = Rectangle(width=0.1, height=0.22).set_fill(C_GREEN, 0.9).set_stroke(width=0)\
            .move_to(np.array([rterm[1].get_right()[0] + 0.35, 0.70, 0]))   # 游標放在三圓點右邊，不壓到圓點
        sw2 = stopwatch(np.array([5.80, TY - 0.04, 0]), 0.18, C_GREEN, 0.02 if k == 4 else 0.08)
        right = VGroup(rc, rt, rterm, cur, sw2)
        if k >= 5:
            for i, (L, r) in enumerate(zip("ABC", (0.42, 0.85, 0.3))):
                y = 0.12 - 0.36 * i
                right.add(B(L, 0.040, C_PURPLE).move_to(np.array([1.0, y, 0])),   # 不加框：三個方框上下會擠在一起
                          prog_bar(4.2, 0.18, r, C_GREEN if i == 1 else C_DIM, pos=np.array([3.65, y, 0])))
            num = B("1.12 秒／題", 0.054, C_GREEN)
            sub = T("每題平均前向時間", 0.038, C_SUB)
            pill = pill_badge("一個字都沒寫", C_GREEN, 0.18, 0.038, C_GREEN)
            pill.move_to(np.array([rc.get_right()[0] - 0.32 - pill.width / 2, NY, 0]))   # 右邊留 0.32，不壓綠框
            right.add(num.move_to(np.array([x0 + num.width / 2, NY, 0])), sub.move_to(np.array([x0 + sub.width / 2, SY, 0])), pill)
        out.append(right)
    if k >= 7:
        out.append(plumb_at(np.array([5.95, 2.45, 0]), 0.30, curled=True, mood="think"))
    return out


# ============================ sc02 答案很短 ============================
def sc02(k):
    out = [dark_canvas(C_RED, np.array([-3.0, 2.0, 0]))]
    out.append(chapter_badge("01・答案很短", C_RED))
    top = k <= 5
    if top:
        # 兩張任務卡
        lc = bento_card(6.0, 3.9, C_BLUE if k >= 2 else CARD_STROKE, CARD_BG, 0.95, np.array([-3.25, 0.55, 0]))
        lt = B("時間定位", 0.044, C_BLUE).move_to(np.array([-3.25, 2.05, 0]))
        rc = bento_card(6.0, 3.9, C_PURPLE if k >= 4 else CARD_STROKE, CARD_BG, 0.95, np.array([3.25, 0.55, 0]))
        rt = B("選擇題", 0.044, C_PURPLE).move_to(np.array([3.25, 2.05, 0]))
        L = VGroup(lc, lt)
        R = VGroup(rc, rt)
        if k < 2:
            dim(lt, 0.35)
        if k < 4:
            dim(rt, 0.35)
        out += [L, R]
        if k >= 2:
            ev = gray_bar_card(3.4, np.array([-3.25, 1.3, 0]), C_BLUE)
            strip = film_strip(9, 0.58, 0.42, np.array([-3.25, 0.35, 0]), lit=(3, 4, 5, 6) if k >= 3 else (), lit_col=C_BLUE)
            out += [ev, strip]
            if k >= 3:
                x0, x1 = cell_x(strip, 3) - 0.29, cell_x(strip, 6) + 0.29
                cur = VGroup(Line([x0, 0.75, 0], [x0, -0.1, 0]).set_stroke(C_BLUE, 4),
                             Line([x1, 0.75, 0], [x1, -0.1, 0]).set_stroke(C_BLUE, 4))
                out.append(cur)
                if k >= 5:
                    out.append(pill_badge("2 個時間點", C_BLUE, 0.2, 0.040, C_WHITE, np.array([-3.25, -0.75, 0])))
                else:
                    out.append(T("開始秒", 0.038, C_BLUE).move_to([x0 - 0.1, -0.6, 0]))
                    out.append(T("結束秒", 0.038, C_BLUE).move_to([x1 + 0.1, -0.6, 0]))
        if k >= 4:
            q = gray_bar_card(4.2, np.array([3.25, 1.3, 0]), C_PURPLE)
            chips = VGroup(*[opt_chip(Lr, C_PURPLE, np.array([2.25 + 1.0 * i, 0.35, 0]), 0.45 if Lr == "B" else 0.15)
                             for i, Lr in enumerate("ABC")])
            out += [q, chips]
            out.append(check_mark(C_GREEN, 0.28).move_to([3.25, -0.2, 0]))
            if k >= 5:
                out.append(pill_badge("1 個字母", C_PURPLE, 0.2, 0.040, C_WHITE, np.array([3.25, -0.75, 0])))
    else:
        # 打字機終端機 + 三個瓶頸
        if k <= 7:
            term = terminal_window([], 9.0, 2.6, np.array([0, 0.45, 0]), C_RED)
            out.append(term)
            out.append(pill_badge("MLLM", C_RED, 0.2, 0.040, C_RED, np.array([-2.55, 1.2, 0])))   # 讓開視窗三圓點
            n = 3 if k == 6 else 7
            toks = VGroup(*[RoundedRectangle(corner_radius=0.06, width=0.62, height=0.5)
                            .set_fill(C_RED, 0.25 + 0.08 * i).set_stroke(C_RED, 2) for i in range(n)])
            toks.arrange(RIGHT, buff=0.28).move_to(np.array([-3.9 + (0.9 * n) / 2, 0.3, 0]))
            out.append(toks)
            if k == 7:
                out.append(T("一個 token、一個 token……", 0.040, C_SUB).move_to(np.array([0, -0.35, 0])))
        else:
            tabs = [("生成太貴", 9), ("標籤寫死", 10), ("重算影片", 12)]
            cur = {9: 0, 10: 1, 11: 1, 12: 2, 13: 2}.get(k, -1)
            for i, (ttl, k0) in enumerate(tabs):
                on = (i == cur)
                tb = pill_badge(ttl, C_RED if on else C_DIM, 0.25 if on else 0.08, 0.040, C_WHITE if on else C_SUB,
                                np.array([-3.6 + 3.6 * i, 2.45, 0]))
                out.append(tb)
            stage = bento_card(12.2, 3.6, C_RED if cur >= 0 else CARD_STROKE, CARD_BG, 0.95, np.array([0, 0.0, 0]))
            out.append(stage)
            if cur == 0:
                out.append(opt_chip("B", C_PURPLE, np.array([-4.6, 0.3, 0]), 0.35, 0.8, 0.7))
                tail = VGroup(*[RoundedRectangle(corner_radius=0.05, width=6.4 - 0.7 * j, height=0.14)
                                .set_fill(C_RED, 0.65).set_stroke(width=0) for j in range(6)])\
                    .arrange(DOWN, buff=0.16, aligned_edge=LEFT).move_to(np.array([-0.4, 0.3, 0]))
                out.append(tail)
                out.append(stopwatch(np.array([4.6, 0.3, 0]), 0.75, C_RED, 0.97))
                out.append(T("開場那 144.9 秒", 0.040, C_RED).move_to(np.array([4.6, -1.15, 0])))
            elif cur == 1:
                xs = [-4.3, -2.6, -0.9]
                for j, shp in enumerate(("sq", "ci", "tr")):
                    sock = RoundedRectangle(corner_radius=0.12, width=1.3, height=1.5).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2.5)\
                        .move_to(np.array([xs[j], 0.4, 0]))
                    hole = (Square(0.55) if shp == "sq" else Circle(0.3) if shp == "ci" else Triangle().scale(0.36))\
                        .set_fill(DARK_BG, 1).set_stroke(C_SUB, 2).move_to(sock)
                    g = VGroup(sock, hole)
                    out.append(g)
                out.append(T("固定標籤", 0.040, C_SUB).move_to(np.array([-2.6, -0.95, 0])))
                if k >= 11:
                    star = Star(5, outer_radius=0.55).set_fill(C_PURPLE, 0.6).set_stroke(C_PURPLE, 3).move_to(np.array([2.6, 0.75, 0]))
                    arc = CurvedArrow(np.array([1.9, 0.4, 0]), np.array([0.6, -0.5, 0]), angle=-PI / 3, color=C_SUB)
                    arc.dots_ok = True
                    out += [star, arc, cross_mark(C_RED, 0.3).move_to(np.array([0.25, 0.45, 0])),
                            T("每題選項都不同", 0.040, C_PURPLE).move_to(np.array([3.9, -0.75, 0]))]
            elif cur == 2:
                n = 3 if k >= 13 else 1
                for j in range(n):
                    y = 0.95 - 0.8 * j
                    out.append(film_strip(6, 0.5, 0.36, np.array([-3.6, y, 0]), holes=False, lit=tuple(range(6)), lit_col=C_SUB, lit_op=0.5))
                    out.append(prog_bar(3.2, 0.2, 0.95 if k >= 13 else 0.5, C_RED, pos=np.array([0.6, y, 0])))
                    if k >= 13:
                        out.append(T(f"第 {j + 1} 題：重看一次", 0.038, C_RED).move_to(np.array([3.9, y, 0])))
                if k == 12:
                    qs = VGroup(*[gray_bar_card(1.6, np.array([3.9, 0.95 - 0.6 * j, 0]), C_SUB) for j in range(3)])
                    out.append(qs)
            if k >= 14:
                out.append(pill_badge("不寫答案，替候選打分", C_GREEN, 0.22, 0.056, C_WHITE, np.array([0, 0.0, 0])))
    return out



# ============================ sc03 打分頭 ============================
SC3 = ["s1", "s2", "s3", "s4", "s4b", "s5", "s6", "s7", "s8", "s9", "s10", "s11", "s12", "s13", "s14", "s15"]


def sc03(k):
    sid = SC3[k]

    def K(x):
        return k >= SC3.index(x)
    out = [dark_canvas(C_GREEN, np.array([0.0, 0.5, 0]))]
    out.append(chapter_badge("02・替候選打分", C_GREEN))
    Y = 0.75
    xs = [-2.45, -0.25, 1.95]
    end_x = [x + 1.0 for x in xs]
    if not K("s9"):
        out.append(bento_card(12.6, 1.5, CARD_STROKE, CARD_BG2, 0.9, np.array([0, Y, 0]), 1.8))
        if K("s2"):
            seq = VGroup(film_strip(4, 0.42, 0.42, np.array([-5.28, Y, 0]), holes=False, lit=(0, 1, 2, 3), lit_col=C_SUB, lit_op=0.5),
                         gray_bar_card(1.05, np.array([-3.66, Y, 0]), C_SUB))   # 影片格和題目膠囊之間留空隙（原本黏在一起）
            for i, L in enumerate("ABC"):
                seq.add(opt_chip(L, C_PURPLE, np.array([xs[i], Y, 0]), 0.22, 0.72, 0.72))
                if K("s3"):
                    seq.add(seq_token("end", C_GREEN, np.array([end_x[i], Y, 0]), w=0.95, size=26))
            if K("s4"):
                seq.add(seq_token("decide", C_AMBER, np.array([4.6, Y, 0]), w=1.55, size=28, fill_op=0.35 if sid == "s4b" else 0.25))
            out.append(seq)
            lab = {"s2": "影片＋題目＋候選，排成一條序列", "s3": "每個候選尾巴貼一個 <|option_end|>",
                   "s4": "最後放一個 <|decide|>", "s4b": "決策記號：讀完整題、做決定的位置"}.get(sid)
            if lab:
                out.append(B(lab, 0.044, C_AMBER if sid.startswith("s4") else C_WHITE).move_to(np.array([0, 2.35, 0])))
        if K("s5"):
            msg = "一次前向，從頭讀到尾" if not K("s7") else "只在記號位置抓出隱藏狀態"
            out.append(pill_badge(msg, C_GREEN, 0.18, 0.044, C_WHITE, np.array([0, -0.75, 0])))
        if K("s6"):
            out.append(T("不往下生成任何字", 0.040, C_SUB).move_to(np.array([0, -1.5, 0])))
        if K("s7"):
            pts = [np.array([x, Y + 1.0, 0]) for x in end_x] + [np.array([4.6, Y + 1.0, 0])]
            angs = [PI * 0.36, PI * 0.66, PI * 0.2, PI / 2]
            lens = [0.75, 1.05, 0.55, 0.9]
            g = VGroup()
            for j, p in enumerate(pts):
                col = C_AMBER if j == 3 else C_GREEN
                if sid == "s7":
                    g.add(Dot(p, radius=0.16, color=col))
                else:
                    g.add(needle(p + DOWN * 0.3, angs[j], lens[j], col, 8))
            out.append(g)
        return out
    # ---- 羅盤成為主角 ----
    p = np.array([0, 0.45, 0])
    mood = "happy" if K("s12") else "neutral"
    head = compass_head(p, 1.75, mood)
    out.append(head)
    dl = B("decide（標準方向）", 0.040, C_AMBER)
    dl.move_to(p + UP * 2.25 + LEFT * (dl.width / 2 + 0.2))   # 貼著黃指針正上方（右緣對齊指針）
    out.append(dl)
    if sid == "s9":
        for sx, lbl, col in ((-4.55, "候選翻譯", C_GREEN), (4.55, "decide 翻譯", C_AMBER)):
            gate = bento_card(2.7, 1.6, col, CARD_BG, 0.95, np.array([sx, 0.45, 0]))
            g = VGroup(gate, B(lbl, 0.040, col).move_to(np.array([sx, 0.75, 0])), T("→ 同一種語言", 0.040, C_WHITE).move_to(np.array([sx, 0.2, 0])))
            out.append(g)
    if sid == "s10":
        base = np.array([-5.6, -0.9, 0])
        g = VGroup()
        for j, L in enumerate((1.9, 1.2, 2.4)):
            g.add(needle(base + RIGHT * 0.75 * j, PI / 2, L, C_GREEN, 9))
        cut = DashedLine(base + np.array([-0.4, 1.0, 0]), base + np.array([2.0, 1.0, 0]), dash_length=0.1).set_stroke(C_RED, 3)
        cut.dots_ok = True
        sc_ = VGroup(Circle(0.16).set_stroke(C_WHITE, 3), Circle(0.16).set_stroke(C_WHITE, 3).shift(DOWN * 0.38),
                     Line(ORIGIN, RIGHT * 0.6 + DOWN * 0.3).set_stroke(C_WHITE, 4),
                     Line(DOWN * 0.38, RIGHT * 0.6 + DOWN * 0.08).set_stroke(C_WHITE, 4))
        sc_.move_to(base + np.array([2.45, 1.0, 0]))
        g.add(cut, sc_)
        out.append(g)
        out.append(B("長度 = 1", 0.044, C_GREEN).move_to(np.array([-4.85, -1.4, 0])))   # 當三根指針的圖說，不再懸在最高那根上方
    if K("s11"):
        angs = {"A": PI * 0.40, "B": PI * 0.22, "C": PI * 0.03}
        g = VGroup()
        for L, a in angs.items():
            col = C_GREEN if L == "A" else (C_SUB if (K("s12") and L == "C") else C_PURPLE)   # C 落選用亮灰，深底看得到
            g.add(needle(p, a, 1.4, col, 8))
            lb = B(L, 0.046, col).move_to(p + 2.1 * np.array([np.cos(a), np.sin(a), 0]))   # 貼在各自指針延長線、錶圈外
            g.add(lb)
        g.add(Arc(radius=0.9, start_angle=PI * 0.40, angle=PI * 0.10, arc_center=p).set_stroke(C_AMBER, 6))
        head.add(*g)   # 指針與標籤屬於錶面本身（同一個頂層，標籤貼著錶圈不算互壓）
    if K("s12"):
        out.append(pill_badge("cosine：方向越近分數越高", C_GREEN, 0.15, 0.038, C_WHITE, np.array([-3.75, -1.65, 0])))
    if K("s13"):
        out.append(pill_badge("分數 = 10 × cos + b", C_WHITE, 0.10, 0.046, C_WHITE, np.array([4.0, -1.65, 0])))
        rows = VGroup()
        for i, (L, r) in enumerate(zip("ABC", (0.9, 0.55, 0.25))):
            y = 1.2 - 0.6 * i
            rows.add(opt_chip(L, C_PURPLE, np.array([3.15, y, 0]), 0.18, 0.5, 0.46))
            rows.add(prog_bar(2.4, 0.24, r if K("s14") else r * 0.55, C_GREEN if i == 0 else C_DIM, pos=np.array([4.85, y, 0])))
        out.append(rows)
    if K("s14"):
        out.append(pill_badge("共用打分頭・一次前向", C_GREEN, 0.22, 0.042, C_GREEN, np.array([-4.2, 0.45, 0])))
        if sid == "s14":
            out.append(plumb_at(np.array([4.75, 2.7, 0]), 0.24, lit=True, mood="wow"))
    if K("s15"):
        out.append(big_stamp("前綴只算一次", C_GREEN, np.array([-4.2, 1.55, 0]), -4, 0.040))
    return out


# ============================ sc04 兩種讀法 ============================
def sc04(k):
    out = [dark_canvas(C_BLUE, np.array([2.5, 0.5, 0])), dark_canvas(C_PURPLE, np.array([-3.0, 0.5, 0]))[2:]]
    out[1].nocheck = True
    out.append(chapter_badge("03・兩種讀法", C_BLUE))
    LX, RX, CY = -3.4, 3.4, 0.45
    lon = k >= 2 and not (15 <= k <= 18)
    ron = k >= 5
    if k >= 21:   # 過場：兩張卡收掉，只留下一站（原本疊在半透明卡片上）
        nx = pill_badge("下一站：從格子到一整段", C_BLUE, 0.2, 0.050, C_WHITE, np.array([0, 0.45, 0]))
        nx.fixed_layout = True      # 只剩兩行字：固定在主畫面中央（recenter 會把它推到下緣）
        out.append(nx)
        out.append(T("講完就來拆那個 129×", 0.042, C_SUB).move_to(np.array([0, -0.45, 0])))
        return out
    if k <= 1:    # 開頭兩拍：卡片收窄、往兩側讓開，中間的問題膠囊不壓到卡
        LX, RX = -4.15, 4.15
    CW = 4.2 if k <= 1 else 5.5
    lc = bento_card(CW, 4.5, C_PURPLE if lon else CARD_STROKE, CARD_BG, 0.95, np.array([LX, CY, 0]))
    rc = bento_card(CW, 4.5, C_BLUE if ron else CARD_STROKE, CARD_BG, 0.95, np.array([RX, CY, 0]))
    lt = B("選擇題・softmax", 0.042, C_PURPLE).move_to(np.array([LX, 2.33, 0]))
    exp = 9 <= k <= 14
    rt = B("偏差 b 實驗" if exp else "時間定位・sigmoid", 0.042, C_AMBER if exp else C_BLUE).move_to(np.array([RX, 2.33, 0]))
    if exp:
        rc.set_stroke(C_AMBER)
    if k < 2:
        dim(lt, 0.35)
    if k < 5:
        dim(rt, 0.35)
    out += [VGroup(lc, lt), VGroup(rc, rt)]
    if k <= 1:
        out.append(pill_badge("分數 → 機率" if k == 0 else "要不要互相競爭？", C_WHITE, 0.10, 0.042, C_WHITE, np.array([0, 0.3, 0])))
        return out
    pcols = [C_PURPLE, "#A78BFA", "#7C6BB0"]
    if k <= 8:
        # 機制介紹
        fr = (0.62, 0.23, 0.15)
        out.append(pie3(fr, pcols, np.array([LX, 0.75, 0]), 1.05, ["A", "B", ""]))
        if k >= 3:
            out.append(pill_badge("加總 = 1，大家搶同一塊餅", C_PURPLE, 0.15, 0.038, C_WHITE, np.array([LX, -0.75, 0])))
        if k >= 4:
            out.append(T("cross-entropy・挑最大", 0.038, C_SUB).move_to(np.array([LX, -1.35, 0])))
        if k >= 5:
            lit = (2, 3, 4, 5) if k >= 6 else ()
            strip = film_strip(7, 0.68, 0.42, np.array([RX, 1.55, 0]), lit=lit, lit_col=C_BLUE)
            out.append(strip)
            if k in (7,):
                lv = [0.1, 0.25, 0.85, 0.95, 0.9, 0.8, 0.15]
                gs = VGroup(*[gauge(v, C_BLUE, np.array([cell_x(strip, i), -0.05, 0]), 1.5, 0.4) for i, v in enumerate(lv)])
                out.append(gs)
                out.append(T("每格各自判斷", 0.038, C_SUB).move_to(np.array([RX, -1.25, 0])))
            if k == 6:
                out.append(pill_badge("4 格同時說「是」", C_BLUE, 0.15, 0.040, C_WHITE, np.array([RX, 0.45, 0])))
            if k == 8:
                mini = pie3((0.28, 0.26, 0.24, 0.22), [C_BLUE, "#2B8FC0", "#1F6E94", "#16506C"], np.array([RX - 0.6, -0.05, 0]), 0.85)
                out.append(mini)
                out.append(cross_mark(C_RED, 0.45).move_to(np.array([RX - 0.6, -0.05, 0])))
                out.append(T("格子互搶？", 0.040, C_RED).move_to(np.array([RX + 1.45, -0.05, 0])))
        return out
    # ---- 小實驗 ----
    shifted = k >= 12
    if exp:
        kp = np.array([RX - 1.55, 0.75, 0])
        out.append(Circle(0.55).set_fill(CARD_BG2, 1).set_stroke(C_AMBER, 4).move_to(kp))
        out.append(B("−8" if shifted else "0", 0.050, C_AMBER if shifted else C_WHITE).move_to(kp))
        out.append(B("b", 0.050, C_AMBER).move_to(kp + UP * 0.95))
        if k == 9:
            out.append(B("有沒有用？", 0.042, C_AMBER).move_to(kp + DOWN * 1.0))
        if k >= 10:
            bars = VGroup()
            y0 = -0.35
            for i, sc_v in enumerate((9.00, 7.61, 7.03)):
                v = sc_v - (8 if shifted else 0)
                h = max(abs(v) * 0.2, 0.04)
                x = RX + 0.1 + 0.85 * i
                bars.add(Rectangle(width=0.5, height=h).set_fill(C_WHITE, 0.8).set_stroke(width=0)
                         .move_to(np.array([x, y0 + (h / 2 if v >= 0 else -h / 2), 0])))
                if shifted:
                    bars.add(DashedVMobject(Rectangle(width=0.5, height=sc_v * 0.2), num_dashes=24).set_stroke(C_SUB, 1.5)
                             .move_to(np.array([x, y0 + sc_v * 0.1, 0])))
            bars.add(Line(np.array([RX - 0.35, y0, 0]), np.array([RX + 2.3, y0, 0])).set_stroke(C_SUB, 1.5))
            out.append(bars)
            if not shifted:
                out.append(VGroup(*[T(l, 0.038, C_WHITE).move_to(np.array([RX + 0.1 + 0.85 * i, y0 + v * 0.2 + 0.25, 0]))
                                    for i, (l, v) in enumerate((("9.00", 9.00), ("7.61", 7.61), ("7.03", 7.03)))]))
            if shifted:
                out.append(T("三個分數一起 −8", 0.040, C_AMBER).move_to(np.array([RX + 0.95, 1.6, 0])))
    # 左：圓餅
    pie = pie3((0.720, 0.179, 0.100), pcols, np.array([LX - 1.05, 0.85, 0]), 1.0)
    leg = VGroup()
    for i, (L, pct) in enumerate(zip("ABC", ("72.0%", "17.9%", "10.0%"))):
        row = VGroup(opt_chip(L, pcols[i], ORIGIN, 0.3, 0.46, 0.4), B(pct if k >= 11 else "", 0.040, C_WHITE) if k >= 11 else VGroup())
        row.arrange(RIGHT, buff=0.22).move_to(np.array([LX + 1.45, 1.4 - 0.55 * i, 0]), aligned_edge=LEFT)
        row.shift(LEFT * 1.1)   # 圖例往左，百分比不超出卡片右框
        leg.add(row)
    pie = VGroup(pie, leg)
    if 15 <= k <= 18:
        pie.set_fill(C_DIM).set_opacity(0.35)
    out.append(pie)
    if k >= 13 and not (15 <= k <= 18):
        out.append(big_stamp("不動", C_PURPLE, np.array([LX - 1.05, -0.65, 0]), -10, 0.044))
    if k == 14:
        f1 = T("分子 × c", 0.040, C_WHITE).move_to(np.array([LX + 1.3, -0.65, 0]))
        f2 = T("分母 × c", 0.040, C_WHITE).move_to(np.array([LX + 1.3, -1.35, 0]))
        bar = Line(np.array([LX + 0.4, -1.0, 0]), np.array([LX + 2.2, -1.0, 0])).set_stroke(C_WHITE, 2)
        s1 = Line(f1.get_corner(DL) + RIGHT * 0.95, f1.get_corner(UR)).set_stroke(C_RED, 4)
        s2 = Line(f2.get_corner(DL) + RIGHT * 0.95, f2.get_corner(UR)).set_stroke(C_RED, 4)
        g = VGroup(f1, f2, bar, s1, s2)
        out.append(g)
    if k >= 20:
        b2 = B("b", 0.050, C_AMBER).move_to(np.array([LX + 1.5, -1.0, 0]))
        out.append(VGroup(b2, cross_mark(C_RED, 0.22).move_to(b2)))
    # 右：三支量表
    if exp:
        return out
    if k <= 11 or k >= 16:
        vals = [0.9999, 0.9995, 0.9991] if k < 17 else [0.731, 0.404, 0.275]
    else:
        vals = [0.9999, 0.9995, 0.9991]
    xs = [RX - 1.4, RX, RX + 1.4]
    thr = 0.5 if k >= 18 else None
    gs = VGroup(*[gauge(v, C_BLUE, np.array([xs[i], 1.05, 0]), 1.5, 0.5, thresh=thr) for i, v in enumerate(vals)])
    out.append(gs)
    out.append(VGroup(*[T(f"格 {i + 1}", 0.038, C_SUB).move_to(np.array([xs[i], 0.0, 0])) for i in range(3)]))
    if k >= 16:
        labs = ["99.99%", "99.95%", "99.91%"] if k < 17 else ["73.1%", "40.4%", "27.5%"]
        out.append(VGroup(*[T(l, 0.038, C_WHITE).move_to(np.array([xs[i], -0.5, 0])) for i, l in enumerate(labs)]))
        tot = "合計約 300%" if k < 17 else "合計約 141%"
        if k < 18:
            out.append(B(tot, 0.040, C_BLUE).move_to(np.array([RX, -1.1, 0])))
    if k >= 18:   # 換掉合計那一行（原本放在 −1.65，超出卡片下緣）
        out.append(pill_badge("平移 = 移動門檻", C_BLUE, 0.15, 0.038, C_WHITE, np.array([RX, -1.1, 0])))
    if k >= 19:
        out.append(B("b", 0.050, C_AMBER).move_to(np.array([RX + 2.25, 1.7, 0])))
    return out


# ============================ sc05 從格子到一整段 ============================
SC = [-2.6, -2.2, -1.5, -1.9, -0.5, 0.4, 0.9, 0.3, -1.75, -2.0, -0.9, -2.4]  # 第 8 格壓到門檻下：框內＝唯一連續過門檻的一段（成片審 must）


def sc05(k):
    out = [dark_canvas(C_BLUE, np.array([0, 1.0, 0]))]
    out.append(chapter_badge("04・一整段", C_BLUE))
    if k <= 6:
        strip = film_strip(12, 0.85, 0.46, np.array([0, 0.0, 0]), lit=(4, 5, 6, 7) if k >= 3 else (), lit_col=C_GREEN, lit_op=0.6)
        out.append(strip)
        floor, sc_ = 0.75, 0.42
        bars = VGroup()
        base = -1.10
        for i, s in enumerate(SC):
            x = cell_x(strip, i)
            col = (C_GREEN if s > base else C_RED) if k >= 2 else C_SUB
            h = (s + 3.0) * sc_
            bars.add(Rectangle(width=0.5, height=h).set_fill(col, 0.85).set_stroke(width=0).move_to(np.array([x, floor + h / 2, 0])))
        bars.add(Line(np.array([-5.3, floor, 0]), np.array([5.3, floor, 0])).set_stroke(C_SUB, 1.5))
        out.append(bars)
        if k >= 2:
            yb = floor + (base + 3.0) * sc_
            dl = DashedLine(np.array([-5.3, yb, 0]), np.array([5.3, yb, 0]), dash_length=0.1).set_stroke(C_AMBER, 2.5)
            out.append(dl)
            out.append(T("門檻 0.25", 0.044, C_AMBER).move_to(np.array([4.4, 2.95, 0])))
        if k >= 3:
            x0, x1 = cell_x(strip, 4) - 0.43, cell_x(strip, 7) + 0.43
            box = Rectangle(width=x1 - x0, height=2.3).set_stroke(C_GREEN, 3).set_fill(opacity=0).move_to(np.array([(x0 + x1) / 2, 1.25, 0]))
            out.append(box)
            if k == 3:
                ruler = VGroup(Line(np.array([x0, -0.82, 0]), np.array([x1, -0.82, 0])).set_stroke(C_GREEN, 5),
                               T("開始秒", 0.038, C_GREEN).move_to(np.array([x0 - 0.6, -1.22, 0])),
                               T("結束秒", 0.038, C_GREEN).move_to(np.array([x1 + 0.6, -1.22, 0])))
                out.append(ruler)
        if k >= 4:
            # 扣分方塊依每格錯多少變大小（成片審：一樣大看不出扣分有多有少）
            def _err(i):
                p = 1 / (1 + np.exp(-2.0 * (SC[i] + 1.1)))
                return abs((1.0 if 4 <= i <= 7 else 0.0) - p)
            ds = VGroup(*[Square(0.12 + 0.42 * _err(i)).set_fill(C_RED, 0.45).set_stroke(C_RED, 1.5)
                          .move_to(np.array([cell_x(strip, i), -0.82, 0])) for i in range(12)])
            out.append(ds if k == 4 else dim(ds, 0.3))
        if k >= 5:
            out.append(pill_badge("BCE：逐格扣分平均", C_RED, 0.18, 0.040, C_WHITE, np.array([-2.0, -1.65, 0])))
        if k >= 6:
            out.append(pill_badge("整段抓得好不好？", C_AMBER, 0.12, 0.040, C_AMBER, np.array([2.4, -1.65, 0])))
        return out
    # ---- 三條短膠卷 ----
    lx = -2.9
    rows = [("答案", 2.3, (2, 3, 4, 5), C_WHITE), ("A", 1.15, (2, 3), C_BLUE), ("B", 0.0, (1, 2, 3, 4, 5, 6), C_PURPLE)]  # 列距 1.15：膠卷之間留 ≥ 0.35
    focusB = 17 <= k <= 19
    for name, y, lit, col in rows:
        if 20 <= k:
            break
        s = film_strip(8, 0.58, 0.4, np.array([lx, y, 0]), lit=lit, lit_col=col, lit_op=0.7 if name != "答案" else 0.35)
        lab = B(name, 0.042, col).move_to(np.array([lx - 2.85, y, 0]))
        g = VGroup(s, lab)
        if k == 7 and name != "答案":
            continue
        if focusB and name == "A":
            continue
        if 14 <= k <= 16 or (focusB and name != "B"):
            dim(g, 0.3)
        out.append(g)
        if k >= 11 and name in ("A", "B") and k < 14:
            ov = (2, 3) if name == "A" else (2, 3, 4, 5)
            x0, x1 = cell_x(s, ov[0]) - 0.29, cell_x(s, ov[-1]) + 0.29
            out.append(Rectangle(width=x1 - x0, height=0.5).set_stroke(C_AMBER, 2.5).set_fill(opacity=0).move_to(np.array([(x0 + x1) / 2, y, 0])))
    if k == 8:
        out.append(T("A 漏抓 2 格", 0.040, C_BLUE).move_to(np.array([3.0, 1.15, 0])))
        out.append(T("B 多抓 2 格", 0.040, C_PURPLE).move_to(np.array([3.0, 0.0, 0])))
    RXc = 3.3
    if 9 <= k <= 10:
        out.append(seesaw(np.array([RXc, 1.0, 0]), 3.6, "0.54", "0.54"))
        out.append(B("BCE 一模一樣", 0.040, C_RED).move_to(np.array([RXc, -0.2, 0])))
    if k == 10 or k == 11:
        out.append(pill_badge("IoU = 重疊 ÷ 聯集", C_AMBER, 0.12, 0.042, C_AMBER, np.array([RXc, -1.1 if k == 10 else 1.6, 0])))
    if 12 <= k <= 13:
        axis_y = -1.4
        for i, (lbl, v, col, eq) in enumerate((("A", 0.50, C_BLUE, "2 ÷ 4 = 0.50"), ("B", 0.67, C_PURPLE, "4 ÷ 6 = 0.67"))):
            x = RXc - 0.9 + 1.8 * i
            h = v * 3.2
            out.append(Rectangle(width=0.8, height=h).set_fill(col, 0.85).set_stroke(width=0).move_to(np.array([x, axis_y + h / 2, 0])))
            out.append(T(eq, 0.038, col).move_to(np.array([x, axis_y + h + 0.3, 0])))
        out.append(Line(np.array([RXc - 1.7, axis_y, 0]), np.array([RXc + 1.7, axis_y, 0])).set_stroke(C_SUB, 2))
        out.append(T("代入公式計算", 0.038, C_SUB).move_to(np.array([RXc + 1.2, 2.55, 0])))
        if k == 13:
            out.append(T("BCE 一樣 0.54", 0.038, C_RED).move_to(np.array([RXc - 2.2, -1.85, 0])))
    if 14 <= k <= 16:
        ox, oy, W_, H_ = 1.0, -1.3, 4.6, 3.2
        ax = VGroup(Line(np.array([ox, oy, 0]), np.array([ox + W_, oy, 0])), Line(np.array([ox, oy, 0]), np.array([ox, oy + H_, 0])))
        ax.set_stroke(C_SUB, 2)
        out.append(ax)
        out.append(T("機率", 0.038, C_SUB).move_to(np.array([ox + W_ - 0.3, oy - 0.35, 0])))
        step = VMobject().set_points_as_corners([[ox, oy + 0.4, 0], [ox + W_ / 2, oy + 0.4, 0], [ox + W_ / 2, oy + 2.4, 0], [ox + W_, oy + 2.4, 0]])
        step.set_stroke(C_RED if k < 16 else C_DIM, 5)
        out.append(step)
        out.append(B("Hard IoU", 0.040, C_RED).move_to(np.array([ox + 1.1, oy + 2.9, 0])))
        if k >= 15:
            out.append(Dot(np.array([ox + W_ / 2 - 0.25, oy + 0.62, 0]), radius=0.16, color=C_WHITE))
            out.append(T("0.49 → 0.51", 0.038, C_WHITE).move_to(np.array([ox + W_ / 2 + 1.1, oy + 1.2, 0])))
            out.append(T("分界 0.5", 0.038, C_AMBER).move_to(np.array([ox + W_ / 2, oy - 0.35, 0])))
        if k >= 16:
            ramp = Line(np.array([ox, oy + 0.4, 0]), np.array([ox + W_, oy + 2.4, 0])).set_stroke(C_GREEN, 6)
            out.append(ramp)
            out.append(B("Soft IoU", 0.040, C_GREEN).move_to(np.array([ox + W_ - 0.7, oy + 2.95, 0])))
    if focusB:
        for i, (lbl, frac, on) in enumerate((("交集", 0.55, True), ("聯集", 0.85, k >= 18))):
            x = 2.0 + 2.4 * i
            bk = RoundedRectangle(corner_radius=0.1, width=1.5, height=2.2).set_stroke(C_SUB, 2).set_fill(CARD_BG2, 1).move_to(np.array([x, 0.6, 0]))
            g = VGroup(bk, B(lbl, 0.040, C_GREEN if i == 0 else C_BLUE).next_to(bk, DOWN, buff=0.18))
            if on:
                g.add(Rectangle(width=1.38, height=2.1 * frac).set_fill(C_GREEN if i == 0 else C_BLUE, 0.7).set_stroke(width=0)
                      .move_to(np.array([x, bk.get_bottom()[1] + 0.05 + 1.05 * frac, 0])))
            out.append(g if on else dim(g, 0.35))
        flows = VGroup()
        bs = film_strip(8, 0.58, 0.4, np.array([-2.9, 0.0, 0]))
        # B 的格子分事件內（綠框）／事件外（紅框），對應旁白「事件內整格、事件外多抓的機率」（成片審）
        marks = VGroup()
        for c in range(1, 7):
            inside = 2 <= c <= 5
            if not inside and k < 18:
                continue
            marks.add(Rectangle(width=0.5, height=0.48).set_stroke(C_GREEN if inside else C_RED, 2.5).set_fill(opacity=0)
                      .move_to(np.array([cell_x(bs, c), 0.0, 0])))
        marks.add(T("事件內", 0.038, C_GREEN).move_to(np.array([(cell_x(bs, 2) + cell_x(bs, 5)) / 2, -0.78, 0])))
        if k >= 18:
            marks.add(T("事件外", 0.038, C_RED).move_to(np.array([cell_x(bs, 6) + 0.25, -0.78, 0])))
        out.append(marks)
        for c in (2, 3, 4, 5):
            flows.add(ArcBetweenPoints(np.array([cell_x(bs, c), 0.42, 0]), np.array([1.75 + 0.15 * (c - 2), 1.75, 0]), angle=-PI / 7)
                      .set_stroke(C_GREEN, 3, 0.75))
        if k >= 18:
            for c in (1, 2, 3, 4, 5, 6):
                inside = 2 <= c <= 5
                flows.add(ArcBetweenPoints(np.array([cell_x(bs, c), 0.42, 0]), np.array([4.1 + 0.1 * (c - 1), 1.75, 0]), angle=-PI / 6)
                          .set_stroke(C_BLUE if inside else C_PURPLE, 3 if inside else 1.2, 0.75 if inside else 0.9))
        for f in flows:
            f.dots_ok = True
        flows.nocheck = True
        out.append(flows)
        if k == 19:
            out.append(pill_badge("全是 0 或 1 → 跟 IoU 一樣", C_GREEN, 0.15, 0.038, C_WHITE, np.array([3.2, -1.7, 0])))
    if k >= 20:
        blocks = VGroup(*[pill_badge(t, c, 0.18, 0.046, C_WHITE) for t, c in
                          (("BCE", C_RED), ("+", C_SUB), ("2 ×", C_WHITE), ("Soft IoU", C_GREEN))]).arrange(RIGHT, buff=0.3)
        if k < 22:  # i20～i21 只有公式：放大，兩項底下各放一個小圖示說明各自在管什麼（v007 成片回看：原本縮在畫面下緣、上方全空）
            blocks.scale(1.35).move_to(np.array([0, 1.2, 0]))
        else:
            blocks.move_to(np.array([-2.6, 2.3, 0]))
        out.append(blocks)
        if k < 22:
            bx, sx = blocks[0].get_center()[0], blocks[3].get_center()[0]
            cells = VGroup(*[Square(0.28).set_stroke(C_RED, 2).set_fill(C_RED, 0.25 if j % 2 else 0.6) for j in range(6)]).arrange(RIGHT, buff=0.08)
            cells.move_to(np.array([bx, 0.05, 0]))
            ans = RoundedRectangle(corner_radius=0.1, width=2.0, height=0.3).set_fill(C_SUB, 0.35).set_stroke(width=0).move_to(np.array([sx, 0.22, 0]))
            pred = RoundedRectangle(corner_radius=0.1, width=1.7, height=0.3).set_fill(C_GREEN, 0.55).set_stroke(width=0).move_to(np.array([sx + 0.3, -0.12, 0]))
            ic = VGroup(cells, ans, pred)
            out.append(ic)
            out.append(T("逐格扣分", 0.038, C_RED).move_to(np.array([bx, -0.7, 0])))
            out.append(T("整段對齊", 0.038, C_GREEN).move_to(np.array([sx, -0.7, 0])))
        if k >= 21:
            out.append(T("權重 2：論文未交代", 0.038, C_SUB).move_to(np.array([-2.6, 1.55, 0]) if k >= 22 else np.array([0, -1.4, 0])))
        if k >= 22:
            out.append(T("VideoJev-4B 對照實驗", 0.038, C_SUB).move_to(np.array([3.3, 2.9, 0])))
            out.append(T("3 個時間定位測驗平均 mIoU", 0.038, C_SUB).move_to(np.array([3.3, 2.25, 0])))
            axis_y = -1.75
            vals = [("只用 BCE", 60.7, C_RED, k >= 23), ("加上 Soft IoU", 65.3, C_GREEN, k >= 24)]
            for i, (lbl, v, col, on) in enumerate(vals):
                x = 2.2 + 2.2 * i
                h = v / 100 * 3.4
                r = Rectangle(width=1.1, height=h).set_fill(col, 0.85 if on else 0.15).set_stroke(col, 2).move_to(np.array([x, axis_y + h / 2, 0]))
                out.append(r)
                out.append(T(lbl, 0.038, col).move_to(np.array([x, axis_y - 0.32, 0])) if False else T(lbl, 0.038, col).move_to(np.array([x, axis_y + h + 0.75, 0])))
                if on:
                    out.append(B(f"{v}", 0.044, C_WHITE).move_to(np.array([x, axis_y + h / 2, 0])))
            out.append(Line(np.array([1.3, axis_y, 0]), np.array([5.3, axis_y, 0])).set_stroke(C_SUB, 2))
            if k >= 24:
                out.append(pill_badge("+4.6", C_AMBER, 0.2, 0.050, C_AMBER, np.array([0.5, -0.4, 0])))
    return out


# ============================ sc06 跟誰比 ============================
def sc06(k):
    out = [dark_canvas(C_AMBER, np.array([0, 1.0, 0]))]
    out.append(chapter_badge("05・跟誰比？", C_AMBER))
    if k == 0:
        out.append(pill_badge("快 129 倍？", C_AMBER, 0.2, 0.070, C_AMBER, np.array([0, 0.9, 0])))
        return out
    if k <= 10:
        claim = pill_badge("論文主打：快 100 倍以上", C_WHITE, 0.10, 0.040, C_WHITE, np.array([3.6, 3.4, 0]))
        out.append(claim)
        if k == 8:  # 切到時間定位（沒有 Thinking）就收掉
            out.append(pill_badge("只對 Thinking 成立", C_AMBER, 0.22, 0.040, C_AMBER, np.array([3.6, 2.42, 0])))
        tg = k >= 9
        lanes = [("Thinking：先推理", C_RED), ("Instruct：直接答", C_BLUE), ("VideoJev", C_GREEN)]
        if tg:
            lanes = lanes[1:]
        if not tg:
            vals = {0: (144.929, "144.9 秒"), 1: (1.355, "1.355 秒"), 2: (1.123, "1.12 秒")}
        else:
            vals = {0: (0.763, "0.763 秒"), 1: (0.276, "0.276 秒")}
        vmax = 144.929 if not tg else 0.8
        for i, (lbl, col) in enumerate(lanes):
            y = 1.6 - 0.75 * i
            show_val = (k >= 4) or tg
            if not tg and i == 1 and k < 6:
                show_val = False
            v, s = vals[i]
            ratio = v / vmax if show_val else 0
            lane_on = (k >= 2) or i == 2
            tb = track_bar(lbl, ratio, col, np.array([1.3, y, 0]), 8.2, 0.38, s if show_val else None, 2.7)
            out.append(tb if lane_on else dim(tb, 0.3))
        if tg:
            out.append(B("時間定位", 0.042, C_BLUE).move_to(np.array([-4.6, 2.55, 0])))
            out.append(pill_badge("2.8～3.1×", C_BLUE, 0.15, 0.040, C_WHITE, np.array([1.3, -0.2, 0])))
            if k == 10:
                toks = VGroup(*[seq_token(t, C_BLUE, size=16) for t in ("0", ":", "1", "1")]).arrange(RIGHT, buff=0.08)\
                    .move_to(np.array([-1.5, -1.1, 0]))
                out.append(toks)
                out.append(T("逐字寫時間戳", 0.038, C_BLUE).next_to(toks, RIGHT, buff=0.3))
                out.append(T("讀一個分數", 0.038, C_GREEN).move_to(np.array([3.8, -1.1, 0])))
            return out
        if k == 3:
            tail = VGroup(*[RoundedRectangle(corner_radius=0.04, width=0.9 - 0.12 * j, height=0.08).set_fill(C_RED, 0.6).set_stroke(width=0)
                            for j in range(4)]).arrange(DOWN, buff=0.06).move_to(np.array([4.6, 2.42, 0]))   # 推理尾巴放在長條上方，不壓長條
            out.append(tail)
        if k >= 5:
            out.append(dim(pill_badge("129×", C_RED, 0.15, 0.040, C_WHITE, np.array([-2.5, 2.5, 0])), 0.3 if k >= 7 else 1.0))
        if k >= 7:
            out.append(pill_badge("4B：1.2×", C_BLUE, 0.22, 0.046, C_WHITE, np.array([-0.3, 2.5, 0])))
        if k >= 6:
            panel = bento_card(9.6, 1.4, C_BLUE, CARD_BG, 0.95, np.array([0.9, -1.4, 0]))
            out.append(panel)
            out.append(T("放大 0～1.5 秒", 0.038, C_SUB).move_to(np.array([4.28, -1.4, 0])))   # 右內距和左邊一致
            for j, (v, col, s) in enumerate(((1.355, C_BLUE, "Instruct 1.355 秒"), (1.123, C_GREEN, "VideoJev 1.12 秒"))):
                y = -1.10 - 0.60 * j
                w = v / 1.5 * 3.6
                out.append(Rectangle(width=w, height=0.22).set_fill(col, 0.9).set_stroke(width=0).move_to(np.array([-0.55 + w / 2, y, 0])))
                out.append(T(s, 0.038, col).move_to(np.array([-2.35, y, 0])))
        return out
    if k <= 14:
        out.append(T("同一顆底層模型（4B）", 0.040, C_SUB).move_to(np.array([-4.3, 2.6, 0])))
        x0, x1, lo, hi = -3.2, 5.6, 55, 80

        def X(v):
            return x0 + (v - lo) / (hi - lo) * (x1 - x0)
        for j, (name, y) in enumerate((("時間定位 mIoU", 1.9), ("選擇題準確度", 0.05))):
            line = Line(np.array([x0, y, 0]), np.array([x1, y, 0])).set_stroke(C_SUB, 2)
            line.dots_ok = True
            lbl = B(name, 0.038, C_WHITE).move_to(np.array([-5.0, y, 0]))
            g = VGroup(line, lbl)
            for v in ((55, 60, 65, 70, 75, 80) if (j == 0 or k < 13) else ()):
                g.add(T(str(v), 0.038, C_DIM).move_to(np.array([X(v), y - 0.52, 0])))
            out.append(g)
        pts = [(58.6, 65.3, 1.9, "+6.7"), (66.3, 74.3, 0.05, "+8.0")]
        for a, b_, y, d in pts:
            out.append(Circle(0.13).set_stroke(C_BLUE, 3).set_fill(DARK_BG, 1).move_to(np.array([X(a), y, 0])))
            out.append(Dot(np.array([X(b_), y, 0]), radius=0.14, color=C_GREEN))
            if k >= 12:
                br = BraceBetweenPoints(np.array([X(a), y + 0.2, 0]), np.array([X(b_), y + 0.2, 0]), direction=UP, color=C_GREEN)
                out.append(VGroup(br, B(d, 0.038, C_GREEN).next_to(br, UP, buff=0.08)))
        if k >= 12:
            out.append(T("○ Instruct　● VideoJev", 0.038, C_SUB).move_to(np.array([3.3, 2.6, 0])))
        if k >= 13:
            ix, iy = 3.3, -1.3     # 放大框把兩個讀數收進框裡（原本掛在框外、貼著框線）
            box = bento_card(5.2, 1.65, C_RED, CARD_BG, 0.95, np.array([ix, iy, 0]))
            ln = Line(np.array([ix - 1.7, iy + 0.02, 0]), np.array([ix + 1.7, iy + 0.02, 0])).set_stroke(C_SUB, 2)
            ln.dots_ok = True
            g = VGroup(box, ln, T("選擇題 放大 74～75", 0.038, C_SUB).move_to(np.array([ix, iy + 0.42, 0])))
            for v, col, s, dx in ((74.3, C_GREEN, "VideoJev 74.3", -1.15), (74.9, C_RED, "Thinking 74.9", 1.15)):
                xx = ix - 1.7 + (v - 74.0) * 3.4
                g.add(Dot(np.array([xx, iy + 0.02, 0]), radius=0.11, color=col))
                g.add(T(s, 0.038, col).move_to(np.array([ix + dx, iy - 0.42, 0])))
            out.append(g)
        if k >= 14:
            out.append(stopwatch(np.array([-4.9, -1.35, 0]), 0.3, C_GREEN, 0.05))
            out.append(T("1.12 秒", 0.038, C_GREEN).move_to(np.array([-3.8, -1.35, 0])))
            out.append(stopwatch(np.array([-2.6, -1.35, 0]), 0.3, C_RED, 0.97))
            out.append(T("144.9 秒", 0.038, C_RED).move_to(np.array([-1.35, -1.35, 0])))
        return out
    # ---- 兩個但書 ----
    LX, RX = -3.3, 3.3
    l_on, r_on = k >= 15, k >= 19
    lc = bento_card(5.9, 4.5, C_BLUE if l_on else CARD_STROKE, CARD_BG, 0.95, np.array([LX, 0.45, 0]))   # 上緣和章節徽章留 ≥ 0.35
    rc = bento_card(5.9, 4.5, C_AMBER if r_on else CARD_STROKE, CARD_BG, 0.95, np.array([RX, 0.45, 0]))
    lt = B("但書 1：Joint", 0.042, C_BLUE).move_to(np.array([LX, 2.27, 0]))
    rt = B("但書 2：封閉式設定", 0.042, C_AMBER).move_to(np.array([RX, 2.27, 0]))
    if not r_on:
        dim(rt, 0.3)
    L = VGroup(lc, lt)
    R = VGroup(rc, rt)
    out += [L, R]
    if k >= 16:
        train = VGroup(film_strip(3, 0.36, 0.4, np.array([LX - 1.9, 1.5, 0]), holes=False, lit=(0, 1, 2), lit_col=C_SUB, lit_op=0.5))
        for j in range(3):
            train.add(gray_bar_card(0.9, np.array([LX - 0.6 + 1.05 * j, 1.5, 0]), C_BLUE))
        out.append(train)
        out.append(T("題目到齊，一次算完", 0.038, C_BLUE).move_to(np.array([LX, 0.95, 0])))
    if k >= 17:
        gar = RoundedRectangle(corner_radius=0.1, width=1.3, height=0.8).set_stroke(C_GREEN, 2.5).set_fill(CARD_BG2, 1).move_to(np.array([LX - 1.95, -0.4, 0]))
        g = VGroup(gar, T("快取", 0.038, C_GREEN).move_to(gar))
        for j in range(3):
            g.add(gray_bar_card(0.8, np.array([LX - 0.5 + 1.05 * j, -0.4, 0]), C_GREEN))
        out.append(g)
        cl = B("Cached", 0.040, C_GREEN)
        out.append(cl.move_to(np.array([lc.get_left()[0] + 0.32 + cl.width / 2, 0.38, 0])))
        out.append(T("題目陸續到：每題單獨算", 0.038, C_GREEN).move_to(np.array([LX, -1.2, 0])))
    if k >= 19:
        env = Rectangle(width=2.4, height=1.4).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2.5).move_to(np.array([RX - 1.3, 1.3, 0]))
        flap = VMobject().set_points_as_corners([env.get_corner(UL), env.get_center() + DOWN * 0.1, env.get_corner(UR)]).set_stroke(C_SUB, 2.5)
        g = VGroup(env, flap)
        out.append(g)
        out.append(T("題目・選項・事件", 0.038, C_SUB).move_to(np.array([RX - 1.3, 0.25, 0])))
        out.append(T("事先給好", 0.038, C_SUB).move_to(np.array([RX + 1.35, 1.3, 0])))
    if k >= 20:
        out.append(pill_badge("agent 工作流", C_WHITE, 0.08, 0.040, C_WHITE, np.array([RX, -0.42, 0])))   # 膠囊和印章拉開、印章離下框 ≥ 0.35
        out.append(big_stamp("Future Work：未驗證", C_RED, np.array([RX, -1.12, 0]), -2, 0.038))
    return out


# ============================ sc07 三句帶走 ============================
def sc07(k):
    out = [dark_canvas(C_GREEN, np.array([0, 1.0, 0]))]
    out.append(chapter_badge("3 句帶走", C_GREEN))
    data = [("01", ["不寫答案", "替候選打分"], C_GREEN, k >= 1),
            ("02", ["softmax 互搶", "sigmoid 各自判", "+ Soft IoU 對齊整段"], C_BLUE, k >= 2),
            ("03", ["先問跟誰比", "怎麼量"], C_AMBER, k >= 4)]
    for i, (n, lines, col, on) in enumerate(data):
        x = -4.45 + 4.0 * i   # 整排左移，右側留錘錘垂降通道
        card = bento_card(3.65, 3.6, col if on else CARD_STROKE, CARD_BG, 0.95, np.array([x, 0.95, 0]))   # 上緣離徽章 ≥ 0.35
        g = VGroup(card, num_badge(n, col, np.array([x - 1.08, 2.25, 0])))                                 # 編號離框 ≥ 0.25
        if on:
            show = lines if not (i == 1 and k < 3) else lines[:2]
            txt = VGroup(*[B(l, 0.038 if len(l) > 12 else 0.040, C_WHITE) for l in show]).arrange(DOWN, buff=0.18).move_to(np.array([x, 1.25 if len(show) < 3 else 1.08, 0]))   # 三行時往下，和編號徽章拉開
            g.add(txt)
            if i == 0:
                g.add(compass_head(np.array([x, -0.1, 0]), 0.55, "happy"))
            elif i == 1:
                g.add(pie3((0.6, 0.25, 0.15), [C_PURPLE, "#A78BFA", "#7C6BB0"], np.array([x - 0.75, -0.15, 0]), 0.42))
                g.add(*[gauge(v, C_BLUE, np.array([x + 0.45 + 0.4 * j, -0.15, 0]), 0.85, 0.26) for j, v in enumerate((0.8, 0.5, 0.2))])
            else:
                g.add(stopwatch(np.array([x - 0.65, -0.1, 0]), 0.32, C_RED, 0.95), stopwatch(np.array([x + 0.65, -0.1, 0]), 0.32, C_BLUE, 0.2))
        out.append(g)
    if k >= 5:
        out.append(plumb_at(np.array([5.98, -0.45, 0]), 0.24, mood="happy"))   # 吊線離 03 卡框、尖端停在字幕區上方
        out.append(T("完整文章／在說明欄", 0.038, C_SUB).move_to(np.array([3.9, -1.2, 0])))  # blog 固定句：比回顧小一級、低一點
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
    """v007 版面規範：中心落在卡片裡的頂層物件，一律併進那張卡的同一個 VGroup。
    這樣 kit 的容器內距檢查才看得到它（分開的頂層物件疊在卡上，重疊檢查會當成「整個包在裡面」而放過），
    也不必再用 overlap_ok 靜音。錘錘不併（要對嘴、跳動）。"""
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


def _boxed(fn):
    return lambda k: containerize(fn(k))


BUILDERS = {k: _boxed(f) for k, f in {"sc01": sc01, "sc02": sc02, "sc03": sc03, "sc04": sc04, "sc05": sc05,
                                       "sc06": sc06, "sc07": sc07}.items()}


class Storyboard(Board):
    ONLY = os.environ.get("BOARD_ONLY", "")

    def construct(self):
        self.camera.background_color = DARK_BG
        import kit as _k
        for sc in _k._SCRIPT["scenes"]:
            fn = BUILDERS.get(sc["id"])
            if fn is None or (self.ONLY and sc["id"] not in self.ONLY.split(",")):
                continue
            for k, s in enumerate(sc["sentences"]):
                self.clear()
                for m in fn(k):
                    self.add(m)
                self.beat(f"{s['id']}-{sc['id']}", s.get("visual", ""), cam=CAM)
