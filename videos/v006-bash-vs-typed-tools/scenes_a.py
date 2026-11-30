"""v006 Is Bash All You Need?：動畫 sc01～sc05。大圖在 world.py，分鏡在 board.py。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403

EASE = rate_functions.ease_in_out_sine
_Indicate = Indicate


class Indicate(_Indicate):
    """不給 color 時只放大、不改色。"""
    def __init__(self, mobject, scale_factor=1.18, color=None, **kw):
        self._keep = color is None
        super().__init__(mobject, scale_factor=scale_factor, color=color or YELLOW, **kw)

    def create_target(self):
        if not self._keep:
            return super().create_target()
        return self.mobject.copy().scale(self.scale_factor)


class Sheet6(Timed):
    BG = "flat"

    def plumb_in(self, p, scale=.54):
        top = self.camera.frame.get_top()[1] + .8
        pl = Plumb(scale, top_y=top).place(p + UP * 4.2)
        pl.set_mood("neutral")
        tgt = pl.copy().place(p)
        return pl, [Transform(pl, tgt, rate_func=rate_functions.ease_out_back)]

    def plumb_out(self, pl):
        tgt = pl.copy()
        tgt.bodyg.shift(UP * (self.camera.frame.get_top()[1] + 1.2 - tgt.bodyg.get_bottom()[1]))
        tgt.rope.become(tgt._straight_rope())
        return [Transform(pl, tgt, rate_func=rate_functions.ease_in_cubic)]

    def tail(self, *anims, run=.55, gap=1.0):
        """場景收尾小動作：結束在下一場開始前 gap 秒（確保接縫空檔在 0.8～1.6 秒）。"""
        end = self.sc["frames"] / config.frame_rate
        self.at(max(self.t + 0.05, end - gap - run), *anims, run_time=run)


# ---------------- 共用輔助道具 ----------------
def box_text(text, w, h, stroke, fill_op=0.18, frac=0.038, txt_col=None, pos=ORIGIN):
    t = T(text, max(0.038, frac), txt_col or stroke)
    bw = max(w, t.width + 0.50)
    bh = max(h, t.height + 0.34)
    box = RoundedRectangle(corner_radius=.14, width=bw, height=bh)\
        .set_fill(stroke, fill_op).set_stroke(stroke, 2.5).move_to(pos)
    t.move_to(box)
    g = VGroup(box, t)
    g.overlap_ok = True
    return g


def bar_pair(lbl, h_before, h_after, v_text, col_after, pos, base_w=0.62):
    p = np.array(pos, dtype=float)
    b0 = Rectangle(width=base_w, height=h_before).set_fill(C_GRAY, .55).set_stroke(C_GRAY, 2)\
        .move_to(p + np.array([-.44, h_before / 2, 0]))
    b1 = Rectangle(width=base_w, height=h_after).set_fill(col_after, .85).set_stroke(col_after, 2)\
        .move_to(p + np.array([.44, h_after / 2, 0]))
    base = Line(p + LEFT * 1.05, p + RIGHT * 1.05).set_stroke(LINE, 2.5)
    t_lbl = T(lbl, .038, INK).next_to(base, DOWN, buff=.22)
    t_val = B(v_text, .040, col_after).move_to(p + np.array([0, max(h_before, h_after) + 0.38, 0]))
    g = VGroup(b0, b1, base, t_lbl, t_val)
    g.overlap_ok = True
    return g


def padlock(pos, s=1.0, color=BAD):
    p = np.array(pos, dtype=float)
    shackle = Arc(radius=.26 * s, start_angle=0, angle=PI, color=color, stroke_width=5 * s)\
        .move_to(p + UP * .30 * s)
    body = RoundedRectangle(corner_radius=.08 * s, width=.72 * s, height=.56 * s)\
        .set_fill(color, .85).set_stroke(INK, 2).move_to(p - UP * .06 * s)
    hole = Dot(p - UP * .06 * s, radius=.07 * s, color=BG)
    g = VGroup(shackle, body, hole)
    g.overlap_ok = True
    return g


def gray_bricks(center, rows=5, cols=8, cw=0.19, ch=0.14, gap=0.05, color=C_GRAY, op=0.75):
    c = np.array(center, dtype=float)
    g = VGroup()
    w_tot = cols * cw + (cols - 1) * gap
    h_tot = rows * ch + (rows - 1) * gap
    for r in range(rows):
        for col in range(cols):
            b = Rectangle(width=cw, height=ch).set_fill(color, op).set_stroke(BG, 0.8)\
                .move_to(c + np.array([-w_tot / 2 + cw / 2 + col * (cw + gap),
                                       h_tot / 2 - ch / 2 - r * (ch + gap), 0]))
            g.add(b)
    g.overlap_ok = True
    return g


def sieve(center, name):
    c = np.array(center, dtype=float)
    frame = RoundedRectangle(corner_radius=.08, width=1.05, height=1.35)\
        .set_fill(SCREEN, .95).set_stroke(C_BASH, 3).move_to(c)
    mesh = VGroup()
    for i in range(-2, 3):
        ln = Line(c + np.array([-0.42, i * 0.22 - 0.12, 0]),
                  c + np.array([0.42, i * 0.22 + 0.12, 0])).set_stroke(C_BASH, 1.4, opacity=.45)
        mesh.add(ln)
    lbl = B(name, .040, C_BASH).next_to(frame, DOWN, buff=.14)
    g = VGroup(frame, mesh, lbl)
    g.overlap_ok = True
    return g


def cash_stack(pos, n=3, color=GOLD, lbl=""):
    p = np.array(pos, dtype=float)
    g = VGroup()
    for i in range(n):
        bill = RoundedRectangle(corner_radius=.06, width=1.35, height=.48)\
            .set_fill(color, .28 + i * .12).set_stroke(color, 2.2)\
            .move_to(p + UP * (i * .16))
        g.add(bill)
    if lbl:
        t = B(lbl, .040, color).next_to(g, UP, buff=.16)
        g.add(t)
    g.overlap_ok = True
    return g


# ---------------- 接縫 builders ----------------
CAM_Y = UP * 0.45   # 鏡頭中心微上移，讓各站視覺重心精準落在主畫面中央


def sc01_end():
    """sc01 結束定格（sc02 開頭載入）：回傳 tuple 避免 Plumb 繩子影響外層 bbox。"""
    wall_d = s1_tool_wall(S1, dim=True).shift(DOWN * .25)
    term = s1_bash_term(S1).shift(DOWN * .25)
    pl = Plumb(0.56, top_y=S1[1] + 5.0).place(S1 + np.array([0.0, 0.25, 0])).set_curled("think")
    return wall_d, term, pl


# ================= Sc01：一個終端機贏過 60 個工具（Hook） =================
class Sc01(Sheet6):
    SID = "sc01"

    def construct(self):
        A = self.A
        self.cam_set(S1 + CAM_Y, 14.0)
        self.add(road())

        wall = s1_tool_wall(S1, dim=False).shift(DOWN * .25)
        cw = char_window(S1 + np.array([2.4, 0.70, 0]), s=1.05, mood="calm")
        card = box_text("查詢工單(編號)", 3.0, 0.85, C_TOOL, 0.16, 0.038, INK, S1 + np.array([2.4, -0.95, 0]))

        self.add(wall[0])
        self.at(0.05, FadeIn(wall[2]), LaggedStart(*[FadeIn(c, scale=.8) for c in wall[1]], lag_ratio=.015), run_time=1.3, sfx="pop", gain=.35)
        self.at(A("h1", 0.65), FadeIn(cw, shift=UP * .3), run_time=.6)
        self.at(A("h1b", 0.10), FadeIn(card, shift=UP * .25), run_time=.6)
        self.at(A("h1b", 0.65), Indicate(card, scale_factor=1.08), run_time=.5)

        term = s1_bash_term(S1).shift(DOWN * .25)
        cp = char_pipe(S1 + np.array([3.5, -1.35, 0]), s=0.78, mood="cool")
        vs = num("VS", .052, color=MUTED).move_to(S1 + np.array([0, 0.30, 0]))

        self.at(A("h2", 0.15), wall.animate.set_opacity(.35), FadeOut(cw, card), run_time=.7, sfx="thud", gain=.4)
        self.at(A("h2b", 0.08), Create(term[0]), Write(term[1]), FadeIn(term[2], vs), run_time=.9, sfx="ding", gain=.4)
        self.at(A("h2b", 0.55), FadeIn(cp, shift=UP * .3), run_time=.5)

        # h3 / h3b：分數柱暴衝（44.9% -> 69.4%）
        hdr = tag_pill("TheAgentCompany｜Opus-4.8", GOLD, 0.16, 0.038, GOLD).move_to(S1 + np.array([0, 2.50, 0]))
        bar_w = Rectangle(width=1.8, height=1.55).set_fill(C_TOOL, .65).set_stroke(C_TOOL, 2.5)\
            .move_to(S1 + np.array([-3.0, -1.35 + 1.55 / 2, 0]))
        bar_b = Rectangle(width=1.8, height=2.55).set_fill(GOLD, .80).set_stroke(GOLD, 3)\
            .move_to(S1 + np.array([3.0, -1.35 + 2.55 / 2, 0]))
        base_s1 = Line(S1 + np.array([-5.2, -1.35, 0]), S1 + np.array([5.2, -1.35, 0])).set_stroke(LINE, 2.5)
        l_w = T("Tool-only（60 工具）", .038, C_TOOL).next_to(bar_w, DOWN, buff=.22)
        l_b = T("Bash（1 個終端機）", .038, C_BASH).next_to(bar_b, DOWN, buff=.22)
        n_w = num("44.9%", .056, C_TOOL).next_to(bar_w, UP, buff=.18)
        n_b = num("69.4%", .062, GOLD).next_to(bar_b, UP, buff=.18)
        arr_up = Arrow(bar_w.get_top() + RIGHT * .75, bar_b.get_top() + LEFT * .75, color=GOLD, stroke_width=5)
        dlt = B("+24.5 百分點", .042, GOLD).next_to(arr_up, UP, buff=.14)

        self.at(A("h3", 0.0), FadeOut(wall, term, cp, vs), FadeIn(hdr, shift=DOWN * .2), Create(base_s1), run_time=.7)
        self.at(A("h3b", 0.05), GrowFromEdge(bar_w, DOWN), FadeIn(l_w, n_w), run_time=.7)
        self.at(A("h3b", 0.45), GrowFromEdge(bar_b, DOWN), FadeIn(l_b, n_b), GrowArrow(arr_up), FadeIn(dlt), run_time=.9, sfx="ding", gain=.45)

        # h4 / h4b：token 縮水柱 + 美鈔疊變薄
        tok_pair = bar_pair("每題總 token", 2.35, 0.68, "945k → 264k", C_BASH, S1 + np.array([-3.0, -1.15, 0]), base_w=0.82)
        c_old = cash_stack(S1 + np.array([1.7, -0.55, 0]), n=4, color=C_GRAY, lbl="$1.20")
        c_new = cash_stack(S1 + np.array([4.3, -0.55, 0]), n=1, color=GOLD, lbl="$0.37")
        arr_c = Arrow(c_old.get_right() + RIGHT * .18, c_new.get_left() + LEFT * .18, color=GOLD, stroke_width=4.5)
        c_lbl = T("每題帳單砍七成", .038, GOLD).move_to(S1 + np.array([3.0, -1.45, 0]))

        self.at(A("h4", 0.0), FadeOut(base_s1, bar_w, bar_b, l_w, l_b, n_w, n_b, arr_up, dlt), FadeIn(tok_pair, shift=UP * .2), run_time=.8, sfx="whoosh", gain=.35)
        self.at(A("h4b", 0.08), FadeIn(c_old, c_lbl), GrowArrow(arr_c), FadeIn(c_new, scale=.85), run_time=.9, sfx="pop", gain=.4)

        # h5：回到雙主角＋錘錘捲成問號（與 sc01_end 一致）
        wall_end = s1_tool_wall(S1, dim=True).shift(DOWN * .25)
        term_end = s1_bash_term(S1).shift(DOWN * .25)
        pl, pl_drop = self.plumb_in(S1 + np.array([0.0, 0.25, 0]), scale=.56)
        self.at(A("h5", 0.0), FadeOut(hdr, tok_pair, c_old, c_new, arr_c, c_lbl), FadeIn(wall_end, term_end), *pl_drop, run_time=.85)
        self.at(A("h5", 0.50), *pl.curl(), *pl.mood("think"), run_time=.75, sfx="pop", gain=.35)
        self.tail(Indicate(term_end[1], scale_factor=1.12), run=.5, gap=0.55)
        self.finish()


# ================= Sc02：五種介面受控對決 =================
class Sc02(Sheet6):
    SID = "sc02"

    def construct(self):
        A = self.A
        self.cam_set(S1 + CAM_Y, 14.0)
        self.add(road())
        wall_d, term, pl = sc01_end()
        self.add(wall_d, term, pl)

        # i1：錘錘收起（0.50s 啟動讓 sc01→sc02 空檔 ≈ 1.03s ✓）
        self.at(0.50, *self.plumb_out(pl), run_time=.8)
        self.at(A("i1", 0.60), Indicate(term[1], scale_factor=1.12), run_time=.6)

        # i2 / i2b / i3 / i3b：晶片換插槽
        brain = RoundedRectangle(corner_radius=.22, width=2.85, height=1.55)\
            .set_fill(GOLD, .16).set_stroke(GOLD, 3.2).move_to(S1 + np.array([0, 0.05, 0]))
        br_t = B("同模型晶片\nOpus / GPT", .038, GOLD).move_to(brain)
        br_g = VGroup(brain, br_t)
        br_g.overlap_ok = True
        lk_top = VGroup(padlock(S1 + np.array([-2.3, 1.95, 0]), s=0.55, color=C_GRAY),
                        T("固定模型・同任務・同基礎 prompt", .038, INK).move_to(S1 + np.array([0.7, 1.95, 0])))
        cw2 = char_window(S1 + np.array([-4.0, 0.05, 0]), s=0.92, mood="calm")
        cp2 = char_pipe(S1 + np.array([4.0, 0.05, 0]), s=0.92, mood="cool")
        p_l = Arrow(cw2.get_right() + RIGHT * .18, brain.get_left() + LEFT * .18, color=C_TOOL, stroke_width=4)
        p_r = Arrow(cp2.get_left() + LEFT * .18, brain.get_right() + RIGHT * .18, color=C_BASH, stroke_width=4)
        t_l = T("Tool-only：一次叫一個函式", .038, C_TOOL).next_to(cw2, DOWN, buff=.35)
        t_r = T("Bash：自己寫指令", .038, C_BASH).next_to(cp2, DOWN, buff=.35)

        self.at(A("i2", 0.05), FadeOut(wall_d, term), FadeIn(br_g, scale=.85), run_time=.8)
        self.at(A("i2b", 0.10), FadeIn(lk_top, shift=DOWN * .2), run_time=.7, sfx="pop", gain=.35)
        self.at(A("i3", 0.10), FadeIn(cw2, t_l, shift=RIGHT * .3), GrowArrow(p_l), run_time=.8)
        self.at(A("i3b", 0.10), FadeIn(cp2, t_r, shift=LEFT * .3), GrowArrow(p_r), run_time=.8)

        # i4 / i4b / i4c / i5 / i5b / i5c：五條軌道 + 雙考場（重心居中）
        rails = VGroup()
        extra_tags = VGroup()
        r_specs = [
            ("Tool-only", C_TOOL, False),
            ("Bash", C_BASH, False),
            ("Bash+Tool", C_GRAY, False),
            ("Bash+Synthesis", C_GRAY, True),
            ("PTC（Python 叫工具）", C_PTC, True),
        ]
        for i, (nm, col, extra) in enumerate(r_specs):
            yy = S1[1] + 1.85 - i * 0.72
            ln = Line(np.array([S1[0] - 5.7, yy, 0]), np.array([S1[0] - 1.3, yy, 0])).set_stroke(col, 4.5)
            ln.nocheck = True
            ball = Dot(np.array([S1[0] - 1.6, yy, 0]), radius=.13, color=col)
            txt = T(nm, .038, col).move_to(np.array([S1[0] - 3.8, yy + 0.24, 0]))
            rg = VGroup(ln, ball, txt)
            rg.overlap_ok = True
            rails.add(rg)
            if extra:
                extra_tags.add(T("+專屬 prompt", .038, GOLD).next_to(ball, RIGHT, buff=.40))

        bm_hdr = B("兩個考場", .042, INK).move_to(S1 + np.array([3.6, 2.40, 0]))
        bm1 = Rectangle(width=1.45, height=0.56).set_fill(C_BASE, .75).set_stroke(C_BASE, 2)\
            .move_to(S1 + np.array([2.2, 1.60, 0]))
        bm1_t = T("TheAgentCompany\n174 題", .038, C_BASE).next_to(bm1, DOWN, buff=.22).align_to(bm1, LEFT)
        bm2 = Rectangle(width=3.85, height=0.56).set_fill(C_BASH, .75).set_stroke(C_BASH, 2)\
            .move_to(S1 + np.array([3.4, -0.15, 0]))
        bm2_t = T("APEX-Agents｜480 題", .038, C_BASH).next_to(bm2, DOWN, buff=.22).align_to(bm2, LEFT)
        m_tag = tag_pill("2 考場 × 2 模型 ＝ 4 組", GOLD, 0.16, 0.038, GOLD).move_to(S1 + np.array([3.4, -1.68, 0]))

        self.at(A("i4", 0.0), FadeOut(lk_top, br_g, cw2, cp2, p_l, p_r, t_l, t_r),
                LaggedStart(*[FadeIn(r, shift=RIGHT * .25) for r in rails[:4]], lag_ratio=.15), run_time=1.0)
        self.at(A("i4b", 0.10), FadeIn(rails[4], shift=RIGHT * .25), run_time=.7, sfx="pop", gain=.35)
        self.at(A("i4c", 0.15), FadeIn(extra_tags, shift=RIGHT * .15), run_time=.7)
        self.at(A("i5", 0.10), FadeIn(bm_hdr), GrowFromEdge(bm1, LEFT), FadeIn(bm1_t), run_time=.8)
        self.at(A("i5b", 0.10), GrowFromEdge(bm2, LEFT), FadeIn(bm2_t), run_time=.8)
        self.at(A("i5c", 0.15), FadeIn(m_tag, scale=.9), run_time=.7, sfx="ding", gain=.35)

        # i6 / i6b / i7 / i7b：四組同向箭頭 + 管線串三步 + 重複呼叫進度條（重心居中）
        up_g = VGroup(*[Arrow(S1 + np.array([-4.8 + i * 0.90, 0.45, 0]),
                              S1 + np.array([-4.8 + i * 0.90, 0.45 + h, 0]), color=GOOD, stroke_width=5, buff=0)
                        for i, h in enumerate([1.05, 1.30, 1.55, 1.80])])
        up_t = B("四組全贏：+4.8 ~ +24.5 百分點", .040, GOOD).move_to(S1 + np.array([-3.3, 0.08, 0]))
        dn_g = VGroup(*[Arrow(S1 + np.array([1.7 + i * 0.90, 2.25, 0]),
                              S1 + np.array([1.7 + i * 0.90, 2.25 - h, 0]), color=C_BASH, stroke_width=5, buff=0)
                        for i, h in enumerate([1.05, 1.30, 1.55, 1.80])])
        dn_t = B("四組全省：token −19% ~ −72%", .040, C_BASH).move_to(S1 + np.array([3.2, 0.08, 0]))

        nodes = VGroup(*[Circle(radius=.26).set_fill(C_BASH, .35).set_stroke(C_BASH, 3) for _ in range(3)])\
            .arrange(RIGHT, buff=.95).move_to(S1 + np.array([-3.2, -0.85, 0]))
        p12 = Line(nodes[0].get_right(), nodes[1].get_left()).set_stroke(C_BASH, 5)
        p23 = Line(nodes[1].get_right(), nodes[2].get_left()).set_stroke(C_BASH, 5)
        pipe_g = VGroup(nodes, p12, p23)
        pipe_g.overlap_ok = True
        pipe_l = T("94%+ 組合式呼叫（一次串多步）", .038, INK).next_to(nodes, DOWN, buff=.24)

        dup_bg = Rectangle(width=3.6, height=.30).set_fill(BAD, .75).set_stroke(BAD, 2)\
            .move_to(S1 + np.array([3.2, -0.58, 0]))
        dup_sm = Rectangle(width=0.16, height=.30).set_fill(C_BASH, .95).set_stroke(C_BASH, 2)\
            .move_to(np.array([dup_bg.get_left()[0] + 0.08, S1[1] - 1.00, 0]))
        dup_l = T("重複呼叫：16.2% → 0.3%", .038, GOLD).move_to(S1 + np.array([3.2, -1.58, 0]))

        self.at(A("i6", 0.0), FadeOut(rails, extra_tags, bm_hdr, bm1, bm1_t, bm2, bm2_t, m_tag),
                LaggedStart(*[GrowArrow(a) for a in up_g], lag_ratio=.12), FadeIn(up_t), FadeIn(nodes), run_time=1.0, sfx="ding", gain=.4)
        self.at(A("i6b", 0.08), LaggedStart(*[GrowArrow(a) for a in dn_g], lag_ratio=.12), FadeIn(dn_t), run_time=1.0)
        self.at(A("i7", 0.10), Create(p12), Create(p23), FadeIn(pipe_l), run_time=1.0, sfx="pop", gain=.35)
        self.at(A("i7b", 0.10), GrowFromEdge(dup_bg, LEFT), GrowFromEdge(dup_sm, LEFT), FadeIn(dup_l), run_time=.9)

        # i8：收成 build_s1() 準備滑向 S2
        s1_final = build_s1()
        self.at(A("i8", 0.15), FadeOut(up_g, up_t, dn_g, dn_t, pipe_g, pipe_l, dup_bg, dup_sm, dup_l),
                FadeIn(s1_final), run_time=.9)
        self.tail(Indicate(s1_final[6], scale_factor=1.10), run=.5, gap=0.95)
        self.finish()


# ================= Sc03：500 筆資料車間 =================
class Sc03(Sheet6):
    SID = "sc03"

    def construct(self):
        A = self.A
        self.cam_set(S1 + CAM_Y, 14.0)
        self.add(road(), build_s1())

        # w1 / w1b：滑向 S2，500 灰磚找 20 金卡
        src_bricks = gray_bricks(S2 + np.array([-3.6, 0.85, 0]), rows=6, cols=9, cw=0.22, ch=0.16)
        src_lbl = T("GitLab：500 筆 open issue", .040, INK).next_to(src_bricks, DOWN, buff=.30)
        gc_s2 = gold_cards(S2 + np.array([3.0, 0.85, 0]), s=1.35)
        gc_lbl = T("目標：20 筆 bug 標題", .042, GOLD).next_to(gc_s2, DOWN, buff=.35)
        arr_find = Arrow(src_bricks.get_right() + RIGHT * .35, gc_s2.get_left() + LEFT * .35, color=GOLD, stroke_width=4.5)

        self.at(A("w1", 0.0), self.cam(S2 + CAM_Y, 14.0),
                Succession(Wait(.55), FadeIn(src_bricks, src_lbl, shift=UP * .2)), run_time=1.3, sfx="whoosh", gain=.35)
        self.at(A("w1b", 0.10), GrowArrow(arr_find), FadeIn(gc_s2, gc_lbl, scale=.85), run_time=.9, sfx="pop", gain=.35)

        # w2 / w2b / w3 / w3b：上路灰磚塞爆腦
        top_y = S2[1] + 1.15
        top_hdr = tag_pill("Tool-only：500 × 200 ＝ 100,000 token 全塞進腦", BAD, 0.16, 0.038, BAD).move_to(S2 + np.array([0, 2.48, 0]))
        br_l = gray_bricks(np.array([S2[0] - 4.4, top_y, 0]), rows=5, cols=7)
        room_box = RoundedRectangle(corner_radius=.18, width=3.4, height=1.55)\
            .set_fill(BAD, .22).set_stroke(BAD, 3.5).move_to(np.array([S2[0] + 3.8, top_y, 0]))
        br_in = gray_bricks(room_box.get_center() + DOWN * .15, rows=4, cols=8, cw=0.24, ch=0.14, color=BAD, op=0.55)
        rm_t = B("Context 爆倉", .040, INK).move_to(room_box.get_top() + DOWN * .28)
        rm_g = VGroup(room_box, br_in, rm_t)
        rm_g.overlap_ok = True
        arr_t = Arrow(br_l.get_right() + RIGHT * .25, room_box.get_left() + LEFT * .25, color=BAD, stroke_width=7)
        cw_sw = char_window(np.array([S2[0] - 0.3, top_y - 1.75, 0]), s=0.85, mood="sweat")

        self.at(A("w2", 0.0), FadeOut(src_bricks, src_lbl, gc_s2, gc_lbl, arr_find), FadeIn(br_l, cw_sw), run_time=.7)
        self.at(A("w2b", 0.05), GrowArrow(arr_t), FadeIn(rm_g, scale=1.08), run_time=.9, sfx="thud", gain=.45)
        self.at(A("w3", 0.10), FadeIn(top_hdr, shift=DOWN * .2), run_time=.7)
        self.at(A("w3b", 0.15), Indicate(rm_g, scale_factor=1.06), run_time=.7)

        # w4 / w4b / w5 / w5b：下路門外三篩網 + 20 筆金色小卡進房（全片唯一 bell！）
        bot_y = S2[1] - 0.85
        br_b = gray_bricks(np.array([S2[0] - 4.4, bot_y, 0]), rows=5, cols=7)
        sieves = VGroup(*[sieve(np.array([S2[0] - 1.5 + i * 1.35, bot_y, 0]), fn) for i, fn in enumerate(["curl", "jq", "grep"])])
        drop_lbl = T("480 筆雜訊擋在門外", .038, C_BASH).next_to(sieves, UP, buff=.22)
        room_ok = RoundedRectangle(corner_radius=.18, width=3.4, height=1.35)\
            .set_fill(GOLD, .16).set_stroke(GOLD, 3.2).move_to(np.array([S2[0] + 3.8, bot_y, 0]))
        gc_in = gold_cards(room_ok.get_center() + LEFT * .75, s=0.72, with_label=False)
        ok_t = B("20 筆\n400 tok", .038, GOLD).move_to(room_ok.get_center() + RIGHT * .68)
        ok_g = VGroup(room_ok, gc_in, ok_t)
        ok_g.overlap_ok = True
        arr_b = Arrow(sieves.get_right() + RIGHT * .18, room_ok.get_left() + LEFT * .18, color=GOLD, stroke_width=4.5)

        self.at(A("w4", 0.0), FadeOut(cw_sw), FadeIn(br_b), run_time=.6)
        self.at(A("w4b", 0.05), LaggedStart(*[FadeIn(sv, shift=UP * .2) for sv in sieves], lag_ratio=.22), run_time=1.0, sfx="pop", gain=.4)
        self.at(A("w5", 0.10), FadeIn(drop_lbl, shift=DOWN * .15), run_time=.7)
        pl2, pl2_drop = self.plumb_in(S2 + np.array([4.3, 1.35, 0]), scale=.54)
        self.at(A("w5b", 0.08), GrowArrow(arr_b), FadeIn(ok_g, scale=.85), run_time=.9, sfx="chime", gain=.5)

        # w6：PTC 門外盒 + 錘錘驚嘆發光 -> 收成 build_s2()
        py_box = RoundedRectangle(corner_radius=.16, width=4.2, height=1.55)\
            .set_fill(C_PTC, .16).set_stroke(C_PTC, 3).move_to(S2 + np.array([-2.2, 1.45, 0]))
        py_in = gray_bricks(py_box.get_left() + RIGHT * 1.05, rows=3, cols=4, cw=0.18, ch=0.14)
        py_t = B("PTC\nPython 盒", .038, C_PTC).move_to(py_box.get_right() + LEFT * 1.1)
        py_gc = gold_cards(py_box.get_right() + RIGHT * 1.25, s=0.72, with_label=False)
        py_arr = Arrow(py_box.get_right() + RIGHT * .08, py_gc.get_left() + LEFT * .08, color=GOLD, stroke_width=4)
        py_g = VGroup(py_box, py_in, py_t, py_arr, py_gc)
        py_g.overlap_ok = True

        self.at(A("w6", 0.0), FadeOut(top_hdr, br_l, rm_g, arr_t), FadeIn(py_g, shift=RIGHT * .2), *pl2_drop, run_time=.9)
        self.at(A("w6", 0.48), *pl2.mood("wow"), *pl2.light_on(), run_time=.5)
        s2_final = build_s2()
        self.tail(FadeOut(br_b, sieves, drop_lbl, ok_g, arr_b, py_g, pl2), FadeIn(s2_final), run=.65, gap=0.9)
        self.finish()


# ================= Sc04：帳單放大機 =================
class Sc04(Sheet6):
    SID = "sc04"

    def construct(self):
        A = self.A
        self.cam_set(S2 + CAM_Y, 14.0)
        self.add(road(), build_s1(), build_s2())

        st_hdr = tag_pill("無狀態：每輪整份重讀｜成本 ＝ 大小 × 剩餘輪數", GOLD, 0.14, 0.038, GOLD).move_to(S3 + np.array([0, 2.45, 0]))
        cond = T("假設：起始 5,000 token｜第 1 輪 → 第 9 輪（累積重讀量）", .038, C_GRAY).move_to(S3 + np.array([0, 1.80, 0]))
        s3_obj = build_s3()
        red_bars, r_num, r_sub, grn_bars, g_num, g_sub, mult = s3_obj
        r_num.move_to(S3 + np.array([-1.8, 1.15, 0]))
        gc_s3 = gold_cards(S3 + np.array([2.9, 0.05, 0]), s=0.68, with_label=False)

        # b1～b3b：先演出「無狀態每輪整份重讀」3 輪堆疊示意，徹底消除中央空白 27 秒！
        r_demo = VGroup()
        for k in range(3):
            col_x = S3[0] - 3.4 + k * 3.4
            stack = VGroup(*[
                RoundedRectangle(corner_radius=.06, width=2.0, height=.34).set_fill(BAD if j == 0 else C_GRAY, .65).set_stroke(INK, 1.5)
                .move_to(np.array([col_x, S3[1] - 0.85 + j * .42, 0]))
                for j in range(k + 1)
            ])
            lbl_k = T(f"第 {k + 1} 輪：重讀 {k + 1} 份", .038, INK).move_to(np.array([col_x, S3[1] - 1.32, 0]))
            g_k = VGroup(stack, lbl_k)
            g_k.overlap_ok = True
            r_demo.add(g_k)

        axis_s3 = Line(S3 + np.array([-5.4, -1.65, 0]), S3 + np.array([5.2, -1.65, 0])).set_stroke(LINE, 2.5)
        self.at(A("b1", 0.0), self.cam(S3 + CAM_Y, 14.0),
                Succession(Wait(.55), FadeIn(st_hdr, shift=DOWN * .2), Create(axis_s3), FadeIn(r_demo[0], shift=UP * .2)), run_time=1.3, sfx="whoosh", gain=.35)
        self.at(A("b1b", 0.08), FadeIn(r_demo[1], shift=UP * .2), run_time=.8, sfx="pop", gain=.35)
        self.at(A("b2", 0.12), FadeIn(r_demo[2], shift=UP * .2), run_time=.9, sfx="pop", gain=.35)
        self.at(A("b3", 0.08), FadeIn(cond, shift=DOWN * .15), run_time=.7)
        self.at(A("b3b", 0.25), Indicate(cond, scale_factor=1.04), run_time=.6)

        self.at(A("b4", 0.0), FadeOut(r_demo),
                LaggedStart(*[GrowFromEdge(b, DOWN) for b in red_bars], lag_ratio=.08),
                FadeIn(r_num, r_sub), run_time=1.3, sfx="thud", gain=.4)
        self.at(A("b4b", 0.05), LaggedStart(*[GrowFromEdge(b, DOWN) for b in grn_bars], lag_ratio=.08),
                FadeIn(g_num, g_sub, gc_s3), Write(mult), run_time=1.2, sfx="ding", gain=.45)

        # b5 / b5b：快取打折吊牌
        tag_box = box_text("快取：單價打折\n體積不變", 2.9, 0.95, C_BASE, 0.22, 0.038, C_BASE, S3 + np.array([-4.7, 0.72, 0]))
        str_ln = Line(tag_box.get_right(), S3 + np.array([-2.3, 0.15, 0])).set_stroke(C_BASE, 2.5)
        str_ln.nocheck = True
        self.at(A("b5", 0.10), Create(str_ln), FadeIn(tag_box, shift=DOWN * .2), run_time=.8, sfx="pop", gain=.35)
        self.at(A("b5b", 0.20), Indicate(red_bars, scale_factor=1.04), run_time=.7)

        # b6 / b6b / b7 / b7b：三組真實對比長條圖
        ptc_h = tag_pill("Tool-only → PTC（TheAgentCompany：平均 2.0 呼叫／次）", C_PTC, 0.16, 0.038, C_PTC).move_to(S3 + np.array([0, 2.48, 0]))
        leg_g = VGroup(
            Rectangle(width=.28, height=.28).set_fill(C_GRAY, .65).set_stroke(C_GRAY, 1.5),
            T("Tool-only", .038, C_GRAY),
            Rectangle(width=.28, height=.28).set_fill(C_BASH, .85).set_stroke(C_BASH, 1.5),
            T("PTC", .038, C_BASH),
        ).arrange(RIGHT, buff=.22).move_to(S3 + np.array([3.6, 1.85, 0]))
        leg_g.overlap_ok = True
        p_unc = bar_pair("未快取輸入", 1.85, 0.60, "−97.6k", C_BASH, S3 + np.array([-3.8, -0.55, 0]))
        p_cac = bar_pair("快取讀取", 1.75, 0.66, "−86.8k", C_BASH, S3 + np.array([0.0, -0.55, 0]))
        p_out = bar_pair("模型輸出", 1.10, 1.13, "+0.2k（持平）", C_GRAY, S3 + np.array([3.8, -0.55, 0]))
        rule_t = B("原則：大資料只用一小塊 → 留腦外", .042, GOLD).move_to(S3 + np.array([0, -1.55, 0]))

        self.at(A("b6", 0.0), FadeOut(st_hdr, cond, axis_s3, s3_obj, gc_s3, tag_box, str_ln),
                FadeIn(ptc_h, leg_g, p_unc, p_cac, p_out), run_time=.9)
        self.at(A("b6b", 0.05), Indicate(p_unc, scale_factor=1.08), Indicate(p_cac, scale_factor=1.08), run_time=.9, sfx="ding", gain=.35)
        self.at(A("b7", 0.15), Indicate(p_unc, scale_factor=1.06), Indicate(p_cac, scale_factor=1.06), run_time=.7)
        self.at(A("b7b", 0.08), Write(rule_t), run_time=.9, sfx="pop", gain=.4)

        s3_final = build_s3()
        self.tail(FadeOut(ptc_h, leg_g, p_unc, p_cac, p_out, rule_t), FadeIn(s3_final), run=.65, gap=0.9)
        self.finish()


# ================= Sc05：加掛工具沒用？±2 公斤的體重計 =================
class Sc05(Sheet6):
    SID = "sc05"

    def construct(self):
        A = self.A
        self.cam_set(S3 + CAM_Y, 14.0)
        self.add(road(), build_s1(), build_s2(), build_s3())

        z_line = DashedLine(S4 + np.array([-1.2, 2.15, 0]), S4 + np.array([-1.2, -1.35, 0])).set_stroke(GOLD, 3)
        z_line.nocheck = True
        z_lbl = B("0", .044, GOLD).next_to(z_line, UP, buff=.12)
        cis = VGroup()
        rows_ci = [
            ("Bash+Tool (TAC)", -0.6, C_TOOL),
            ("Bash+Tool (APEX)", -0.2, C_TOOL),
            ("Bash+Synth (TAC)", -1.6, C_GRAY),
            ("Bash+Synth (APEX)", -0.2, C_GRAY),
        ]
        for idx, (nm, val, col) in enumerate(rows_ci):
            yy = S4[1] + 1.65 - idx * 0.85
            lbl = T(nm, .038, INK).move_to(np.array([S4[0] - 4.45, yy, 0]))
            cx = S4[0] - 1.2 + val * 0.25
            bar = Line(np.array([cx - 0.80, yy, 0]), np.array([cx + 0.80, yy, 0])).set_stroke(col, 5)
            bar.nocheck = True
            dot = Dot(np.array([cx, yy, 0]), radius=.09, color=col)
            vt = T(f"{val:+.1f}", .038, col).next_to(bar, RIGHT, buff=.18)
            rg = VGroup(lbl, bar, dot, vt)
            rg.overlap_ok = True
            cis.add(rg)

        t_bar = bar_pair("Opus-4.8 (TAC)", 0.95, 2.05, "264k → 569k", BAD, S4 + np.array([3.6, -0.35, 0]), base_w=0.68)
        cells8 = VGroup()
        for idx in range(8):
            r, col_i = divmod(idx, 4)
            sq = RoundedRectangle(corner_radius=.04, width=.32, height=.24)\
                .set_fill(BAD if idx < 7 else C_BASH, .85).set_stroke(BG, 1)\
                .move_to(S4 + np.array([2.95 + col_i * 0.42, -1.35 - r * 0.30, 0]))
            cells8.add(sq)
        cells8.overlap_ok = True
        c8_t = T("7/8 組變貴", .038, BAD).next_to(cells8, RIGHT, buff=.22)
        fail_tag = tag_pill("Bash+Tool：shell 失敗率變高", BAD, 0.20, 0.038, BAD).move_to(S4 + np.array([-2.8, -1.72, 0]))

        cis[2].set_opacity(.25)
        cis[3].set_opacity(.25)
        self.at(A("s1", 0.0), self.cam(S4 + CAM_Y, 14.0), Succession(Wait(.55), Create(z_line), FadeIn(z_lbl, cis)), run_time=1.3, sfx="whoosh", gain=.35)
        self.at(A("s2", 0.08), Indicate(cis[0], scale_factor=1.06), Indicate(cis[1], scale_factor=1.06), run_time=.8)
        self.at(A("s2b", 0.08), cis[2].animate.set_opacity(1), cis[3].animate.set_opacity(1), run_time=.8, sfx="pop", gain=.35)
        self.at(A("s3", 0.08), FadeIn(t_bar, shift=UP * .2), LaggedStart(*[FadeIn(c, scale=.8) for c in cells8], lag_ratio=.06), FadeIn(c8_t), run_time=1.0, sfx="thud", gain=.4)
        self.at(A("s4", 0.10), FadeIn(fail_tag, shift=DOWN * .2), run_time=.7)
        self.at(A("s4b", 0.15), Indicate(z_line, scale_factor=1.06), run_time=.7)

        # s5 / s6：大型 ±2 kg 抖動體重計
        sc_big = s4_scale_prop(S4 + np.array([-1.6, 0.15, 0]), s=1.42)
        wt = RoundedRectangle(corner_radius=.08, width=1.6, height=.58)\
            .set_fill(GOLD, .30).set_stroke(GOLD, 3).next_to(sc_big, UP, buff=.12)
        wt_t = B("+0.5 kg", .038, GOLD).move_to(wt)
        wt_g = VGroup(wt, wt_t)
        wt_g.overlap_ok = True
        stat_t = B("跨過 0 ≠ 證明沒差\n只能排除 > 2~3 pp", .042, INK).move_to(S4 + np.array([3.5, 0.35, 0]))

        self.at(A("s5", 0.0), FadeOut(z_line, z_lbl, cis, t_bar, cells8, c8_t, fail_tag), FadeIn(sc_big, scale=.9), run_time=.8)
        self.at(A("s5", 0.45), FadeIn(wt_g, shift=DOWN * .35), Rotate(sc_big[3], angle=.35, about_point=sc_big[4].get_center()), run_time=.7, sfx="pop", gain=.35)
        self.at(A("s6", 0.08), Rotate(sc_big[3], angle=-.65, about_point=sc_big[4].get_center()), FadeIn(stat_t, shift=LEFT * .2), run_time=.9)
        self.tail(Rotate(sc_big[3], angle=.30, about_point=sc_big[4].get_center()), run=.55, gap=0.95)
        self.finish()
