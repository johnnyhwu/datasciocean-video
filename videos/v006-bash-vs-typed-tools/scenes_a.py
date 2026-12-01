"""v006 v2 破框重做版：sc01～sc03（Dark Terminal Editorial × Bento 視覺語言）。

每章各自為獨立高對比深炭黑 Bento 舞臺：
- Sc01：封面級紅綠雙卡對撞（60 專用函式 vs 1 個 Bash 終端機）
- Sc02：受控實驗成績單（TheAgentCompany +24.6 百分點 vs APEX-Agents +6.2 百分點）
- Sc03：兩大關鍵機制慢慢演透（寫小程式 94%+／重複呼叫 16.2%→0.3% ＋ 500 筆濾網與 9 輪 19× 階梯）
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403

_Indicate = Indicate


class Indicate(_Indicate):
    def __init__(self, mobject, scale_factor=1.12, color=None, **kw):
        self._keep = color is None
        super().__init__(mobject, scale_factor=scale_factor, color=color or YELLOW, **kw)

    def create_target(self):
        if not self._keep:
            return super().create_target()
        return self.mobject.copy().scale(self.scale_factor)


class EditorialScene(Timed):
    BG = "flat"

    def setup(self):
        super().setup()
        self.camera.background_color = DARK_BG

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

    def tail(self, *anims, run=.55, gap=0.90):
        end = self.sc["frames"] / config.frame_rate
        self.at(max(self.t + 0.05, end - gap - run), *anims, run_time=run)


# ================= Sc01：反差開場（60 個工具輸給 1 個黑框） =================
class Sc01(EditorialScene):
    SID = "sc01"

    def construct(self):
        A = self.A
        self.cam_set(UP * 0.35, 14.0)
        self.add(dark_canvas(C_GREEN, np.array([3.6, 2.2, 0])))

        # 頂部徽章與主標題（安全頂緣內）
        top_b = chapter_badge("MICROSOFT × CMU 實測", C_GREEN, np.array([-4.0, 2.65, 0]))
        hdr = hero_header("別再狂寫 60 個工具了，只給 AI 一個 Bash", C_WHITE, np.array([0, 1.95, 0]), frac=0.050)

        # 左紅卡：TOOL-ONLY（60 個專用函式）
        l_card = bento_card(5.8, 3.35, stroke=C_RED, fill=C_RED_BG, fill_op=0.82, pos=np.array([-3.25, -0.35, 0]), stroke_w=2.8)
        l_title = B("TOOL-ONLY", 0.040, C_RED).move_to(l_card.get_corner(UL) + np.array([1.25, -0.38, 0]))
        l_pill = pill_badge("60 個專用函式", C_RED, 0.22, 0.038, C_RED, l_card.get_corner(UR) + np.array([-1.42, -0.38, 0]))
        fn_names = ["gitlab_list()", "slack_msgs()", "read_chunk()", "+ 57 more..."]
        fn_grp = VGroup()
        for s in fn_names:
            b = RoundedRectangle(corner_radius=0.08, width=2.45, height=0.42)\
                .set_fill(CARD_BG, 0.95).set_stroke(CARD_STROKE, 1.6)
            t = Text(s, font=MONO, font_size=18, color=C_RED if s.startswith("+") else C_SUB).move_to(b)
            g = VGroup(b, t)
            g.overlap_ok = True
            fn_grp.add(g)
        fn_grp.arrange_in_grid(rows=2, cols=2, buff=0.14).move_to(l_card.get_center() + UP * 0.20)
        l_score = B("44.9%", 0.062, C_RED).move_to(l_card.get_corner(DL) + np.array([1.28, 0.88, 0]))
        l_cost = B("$1.20/題", 0.048, C_WHITE).move_to(l_card.get_corner(DR) + np.array([-1.32, 0.88, 0]))
        l_tok = T("945k tokens / 題", 0.038, C_SUB).move_to(l_card.get_bottom() + UP * 0.30)
        l_grp = VGroup(l_card, l_title, l_pill, fn_grp)
        l_grp.overlap_ok = True

        # 右綠卡：BASH ONLY（只給 1 個 Shell）
        r_card = bento_card(5.8, 3.35, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.86, pos=np.array([3.25, -0.35, 0]), stroke_w=3.2)
        r_title = B("BASH ONLY", 0.040, C_GREEN).move_to(r_card.get_corner(UL) + np.array([1.25, -0.38, 0]))
        r_pill = pill_badge("只給 1 個 Shell", C_GREEN, 0.28, 0.038, C_WHITE, r_card.get_corner(UR) + np.array([-1.42, -0.38, 0]))
        term = terminal_window(["$ grep -rn \"bug\" issues/", "  | jq '.title' | head -20"], w=5.1, h=1.18, pos=r_card.get_center() + UP * 0.22, accent=C_GREEN)
        r_score = B("69.4%", 0.066, C_GREEN).move_to(r_card.get_corner(DL) + np.array([1.28, 0.88, 0]))
        r_cost = B("$0.37/題", 0.048, C_AMBER).move_to(r_card.get_corner(DR) + np.array([-1.32, 0.88, 0]))
        r_tok = T("264k tokens (−72%)", 0.038, C_GREEN).move_to(r_card.get_bottom() + UP * 0.30)
        r_grp = VGroup(r_card, r_title, r_pill, term)
        r_grp.overlap_ok = True

        # 演出節奏：逐一登場、每次留足消化時間
        self.add(l_card)
        self.at(0.05, FadeIn(hdr, shift=DOWN * .2), FadeIn(l_title, l_pill),
                LaggedStart(*[FadeIn(x, scale=.88) for x in fn_grp], lag_ratio=.12), run_time=1.3, sfx="pop", gain=.35)
        self.at(A("h2", 0.05), FadeIn(top_b, shift=DOWN * .15), l_card.animate.set_stroke(opacity=.45), run_time=.8, sfx="thud", gain=.4)
        self.at(A("h3", 0.05), FadeIn(r_grp, shift=LEFT * .25), run_time=1.0, sfx="ding", gain=.4)
        self.at(A("h4", 0.08), Write(l_score), Write(r_score), run_time=1.0, sfx="ding", gain=.45)
        self.at(A("h5", 0.08), FadeIn(l_tok, shift=UP * .15), FadeIn(r_tok, shift=UP * .15), run_time=.9, sfx="pop", gain=.4)
        self.at(A("h6", 0.08), Write(l_cost), Write(r_cost), run_time=.9, sfx="pop", gain=.4)

        # 錘錘垂在右上空白處（安全區內，絕不穿過文字！）
        pl, pl_drop = self.plumb_in(np.array([5.55, 2.05, 0]), scale=0.38)
        self.at(A("h7", 0.0), *pl_drop, run_time=.75)
        self.at(A("h7", 0.45), *pl.curl(), *pl.mood("think"), run_time=.7, sfx="pop", gain=.35)
        self.tail(Indicate(r_score, scale_factor=1.08), run=.5, gap=0.85)
        self.finish()


# ================= Sc02：受控實驗成績單（只換 AI 的雙手） =================
class Sc02(EditorialScene):
    SID = "sc02"

    def construct(self):
        A = self.A
        self.cam_set(UP * 0.35, 14.0)
        self.add(dark_canvas(C_GREEN, np.array([-3.5, 2.5, 0])))

        badge = chapter_badge("01・受控實驗成績單", C_GREEN, np.array([-4.4, 2.65, 0]))
        hdr = hero_header("同模型、同任務，只換 AI 的「雙手」", C_WHITE, np.array([0, 1.98, 0]), frac=0.052)

        # 上方 Bento 卡片：TheAgentCompany (174 題) +24.6 百分點
        c1 = bento_card(11.6, 2.20, stroke=C_GREEN, fill=CARD_BG, fill_op=0.92, pos=np.array([0, 0.45, 0]), stroke_w=2.4)
        c1_t = B("TheAgentCompany｜軟體公司 174 題", 0.040, C_WHITE).move_to(c1.get_corner(UL) + np.array([3.35, -0.34, 0]))
        c1_d = B("+24.6 百分點", 0.054, C_GREEN).move_to(c1.get_corner(UR) + np.array([-1.95, -0.36, 0]))

        row_specs = [
            ("分數 (Opus-4.8)", 0.45, 0.70, "44.9% → 69.4%", 0.30),
            ("每題 Token", 0.92, 0.26, "945k → 264k", -0.20),
            ("每題成本", 0.88, 0.28, "$1.20 → $0.37", -0.70),
        ]
        c1_rows = VGroup()
        for nm, r_red, r_grn, val_s, dy in row_specs:
            yy = c1.get_center()[1] + dy - 0.08
            lb = T(nm, 0.038, C_SUB).move_to(np.array([-4.05, yy, 0]))
            b_r = prog_bar(4.2, 0.14, r_red, C_RED, "#1E293B", np.array([0.0, yy + 0.09, 0]))
            b_g = prog_bar(4.2, 0.14, r_grn, C_GREEN, "#1E293B", np.array([0.0, yy - 0.09, 0]))
            vt = B(val_s, 0.038, C_GREEN).move_to(np.array([3.95, yy, 0]))
            rg = VGroup(lb, b_r, b_g, vt)
            rg.overlap_ok = True
            c1_rows.add(rg)

        c2 = bento_card(11.6, 1.05, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.92, pos=np.array([0, -1.25, 0]), stroke_w=2.2)
        c2_t = B("APEX-Agents｜480 題（原生 20 工具）", 0.038, C_WHITE).move_to(c2.get_left() + RIGHT * 0.42, aligned_edge=LEFT)
        c2_d = B("+6.2 百分點", 0.048, C_GREEN).move_to(c2.get_right() + LEFT * 0.42, aligned_edge=RIGHT)
        c2_g = VGroup(c2, c2_t, c2_d)
        c2_g.overlap_ok = True

        foot = bento_card(11.6, 0.68, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.75, pos=np.array([0, -2.25, 0]), stroke_w=2.2)
        foot_t = B("四組設定（2 模型 × 2 考場）全同向：Bash 更準，Token 省 19% ~ 72%", 0.038, C_WHITE).move_to(foot)
        foot_g = VGroup(foot, foot_t)
        foot_g.overlap_ok = True

        # 開場先呈現低調 Bento 骨架，講到該區塊再點亮（保持畫面重心平衡與揭露紀律）
        c1.set_opacity(0.28)
        c2.set_opacity(0.22)
        foot.set_opacity(0.20)
        self.add(badge, c1, c2, foot)
        self.at(A("e1", 0.05), FadeIn(hdr, shift=DOWN * .2), run_time=.8)
        self.at(A("e2", 0.10), Indicate(hdr, scale_factor=1.04), run_time=.7)
        self.at(A("e3", 0.05), c1.animate.set_fill(opacity=0.92).set_stroke(opacity=1.0), FadeIn(c1_t, shift=UP * .15), run_time=.8, sfx="pop", gain=.35)
        self.at(A("e4", 0.08), LaggedStart(*[FadeIn(r, shift=RIGHT * .2) for r in c1_rows], lag_ratio=.22), run_time=1.1)
        self.at(A("e5", 0.05), Write(c1_d), run_time=.9, sfx="ding", gain=.45)
        self.at(A("e6", 0.05), c2.animate.set_fill(opacity=0.92).set_stroke(opacity=1.0), FadeIn(c2_t, shift=UP * .15), run_time=.8, sfx="pop", gain=.35)
        self.at(A("e7", 0.08), Write(c2_d), run_time=.8, sfx="ding", gain=.4)
        self.at(A("e8", 0.05), foot.animate.set_fill(opacity=0.75).set_stroke(opacity=1.0), run_time=.6)
        self.at(A("e8b", 0.05), FadeIn(foot_t), run_time=.8, sfx="ding", gain=.4)
        self.tail(Indicate(foot_t, scale_factor=1.04), run=.5, gap=0.85)
        self.finish()


# ================= Sc03：兩大關鍵機制（寫小程式 ＋ 資料留腦外與 19× 階梯） =================
class Sc03(EditorialScene):
    SID = "sc03"

    def construct(self):
        A = self.A
        self.cam_set(UP * 0.35, 14.0)
        self.add(dark_canvas(C_GREEN, np.array([3.2, -1.5, 0])))

        badge = chapter_badge("02・關鍵機制", C_GREEN, np.array([-4.7, 2.65, 0]))
        hdr1 = hero_header("為什麼 Bash 會贏？AI 在拿它「寫小程式」", C_WHITE, np.array([0, 1.98, 0]), frac=0.050)

        # ---- 機制 1：Tool-only 原地打轉 vs Bash pipe + 迴圈 ----
        t_card = bento_card(11.6, 1.85, stroke=C_RED, fill=C_RED_BG, fill_op=0.80, pos=np.array([0, 0.78, 0]), stroke_w=2.4)
        t_lbl = B("Tool-only：一次叫一個，原地打轉", 0.042, C_RED).move_to(t_card.get_corner(UL) + np.array([3.3, -0.38, 0]))
        t_dup = pill_badge("重複呼叫 16.2% (軟體公司)", C_RED, 0.25, 0.038, C_RED, t_card.get_corner(UR) + np.array([-2.85, -0.38, 0]))
        steps = VGroup()
        for i, s in enumerate(["list_files()", "read(a)", "read(b)", "read(a) 又來一次"]):
            col = C_RED if i == 3 else CARD_STROKE
            b = RoundedRectangle(corner_radius=0.08, width=2.45 if i == 3 else 2.05, height=0.52)\
                .set_fill(CARD_BG, 0.95).set_stroke(col, 2.0)
            tx = Text(s, font=MONO if i < 3 else FONT, font_size=18, color=C_RED if i == 3 else C_WHITE).move_to(b)
            g = VGroup(b, tx)
            g.overlap_ok = True
            steps.add(g)
        steps.arrange(RIGHT, buff=0.35).move_to(t_card.get_center() + DOWN * 0.28)
        t_grp = VGroup(t_card, t_lbl, t_dup, steps)
        t_grp.overlap_ok = True

        b_card = bento_card(11.6, 2.15, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.84, pos=np.array([0, -1.42, 0]), stroke_w=2.8)
        b_lbl = B("Bash：pipe ＋ 迴圈，一次跑完", 0.042, C_GREEN).move_to(b_card.get_corner(UL) + np.array([2.95, -0.38, 0]))
        b_dup = pill_badge("重複呼叫僅 0.3% (軟體公司)", C_GREEN, 0.28, 0.038, C_WHITE, b_card.get_corner(UR) + np.array([-2.85, -0.38, 0]))
        big94 = VGroup(
            bento_card(3.1, 1.25, stroke=C_GREEN, fill=CARD_BG2, fill_op=0.95, pos=np.array([-3.75, -1.72, 0]), stroke_w=2.0),
            B("94%+", 0.072, C_GREEN).move_to(np.array([-3.75, -1.52, 0])),
            T("都是組合式呼叫", 0.038, C_WHITE).move_to(np.array([-3.75, -2.08, 0])),
        )
        big94.overlap_ok = True
        term_loop = terminal_window(["$ for f in *.csv; do", "    grep \"FAIL\" \"$f\" | wc -l; done"], w=6.8, h=1.22, pos=np.array([1.75, -1.72, 0]), accent=C_GREEN)
        b_grp = VGroup(b_card, b_lbl, b_dup, big94, term_loop)
        b_grp.overlap_ok = True

        t_card.set_opacity(0.25)
        b_card.set_opacity(0.22)
        self.add(badge, t_card, b_card)
        self.at(A("m1", 0.05), FadeIn(hdr1, shift=DOWN * .2), run_time=.8)
        self.at(A("m2", 0.05), t_card.animate.set_fill(opacity=0.80).set_stroke(opacity=1.0), FadeIn(t_lbl, shift=UP * .15), run_time=.8)
        self.at(A("m3", 0.05), LaggedStart(*[FadeIn(s, shift=RIGHT * .2) for s in steps], lag_ratio=.22), run_time=1.2, sfx="pop", gain=.35)
        self.at(A("m4", 0.08), FadeIn(t_dup, scale=1.08), Indicate(steps[3], scale_factor=1.08), run_time=.9, sfx="thud", gain=.4)
        self.at(A("m5", 0.05), b_card.animate.set_fill(opacity=0.84).set_stroke(opacity=1.0), FadeIn(b_lbl, big94, term_loop, shift=UP * .2), run_time=1.1, sfx="ding", gain=.45)
        self.at(A("m6", 0.08), FadeIn(b_dup, scale=1.10), Indicate(big94, scale_factor=1.06), run_time=.9, sfx="ding", gain=.45)

        # ---- 機制 2A：500 筆資料過濾（門外濾網） ----
        hdr2 = hero_header("第二機制：龐大中間資料「留腦外」", C_WHITE, np.array([0, 1.98, 0]), frac=0.050)
        up_card = bento_card(11.6, 1.80, stroke=C_RED, fill=C_RED_BG, fill_op=0.78, pos=np.array([0, 0.78, 0]), stroke_w=2.4)
        br_u = gray_bricks(np.array([-4.05, 0.78, 0]), rows=4, cols=7)
        br_ul = T("500 筆 issue", 0.038, C_WHITE).next_to(br_u, DOWN, buff=.12)
        rm_bad = bento_card(3.6, 1.25, stroke=C_RED, fill=CARD_BG2, fill_op=0.95, pos=np.array([3.4, 0.78, 0]), stroke_w=2.8)
        rm_bad_t = B("Context 爆倉\n100,000 token", 0.042, C_RED).move_to(rm_bad)
        arr_u = Arrow(br_u.get_right() + RIGHT * .25, rm_bad.get_left() + LEFT * .25, color=C_RED, stroke_width=6)
        arr_ut = T("Tool-only：全進腦", 0.038, C_RED).next_to(arr_u, DOWN, buff=.24).shift(RIGHT * 0.28)
        up_g = VGroup(up_card, br_u, br_ul, rm_bad, rm_bad_t, arr_u, arr_ut)
        up_g.overlap_ok = True

        dn_card = bento_card(11.6, 1.95, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.82, pos=np.array([0, -1.42, 0]), stroke_w=2.8)
        br_d = gray_bricks(np.array([-4.05, -1.42, 0]), rows=4, cols=7)
        sieves = VGroup()
        sieve_sub = [("curl", "抓資料"), ("jq", "拆欄位"), ("grep", "篩關鍵字")]
        for i, (fn, zh) in enumerate(sieve_sub):
            fb = RoundedRectangle(corner_radius=0.10, width=1.28, height=1.06)\
                .set_fill(CARD_BG2, 1).set_stroke(C_GREEN, 2.6).move_to(np.array([-1.60 + i * 1.56, -1.60, 0]))
            ft = Text(fn, font=MONO, font_size=22, weight=BOLD, color=C_GREEN).move_to(fb.get_center() + UP * 0.20)
            fz = T(zh, 0.038, C_SUB).move_to(fb.get_center() + DOWN * 0.24)
            fg = VGroup(fb, ft, fz)
            fg.overlap_ok = True
            sieves.add(fg)
        p_arr1 = Arrow(sieves[0].get_right() + RIGHT * .02, sieves[1].get_left() + LEFT * .02, color=C_GREEN, stroke_width=4, buff=0.02)
        p_arr2 = Arrow(sieves[1].get_right() + RIGHT * .02, sieves[2].get_left() + LEFT * .02, color=C_GREEN, stroke_width=4, buff=0.02)
        p_arr0 = Arrow(br_d.get_right() + RIGHT * .10, sieves[0].get_left() + LEFT * .06, color=C_GREEN, stroke_width=4, buff=0.02)
        p_arrs = VGroup(p_arr0, p_arr1, p_arr2)
        p_arrs.overlap_ok = True
        s_top = T("480 筆雜訊擋在門外", 0.038, C_GREEN).next_to(sieves, UP, buff=.12)
        rm_ok = bento_card(3.1, 1.18, stroke=C_AMBER, fill=C_AMBER_BG, fill_op=0.92, pos=np.array([3.85, -1.52, 0]), stroke_w=3.0)
        rm_ok_t = B("20 筆 bug 標題\n只進 400 token", 0.040, C_AMBER).move_to(rm_ok)
        arr_d = Arrow(sieves[2].get_right() + RIGHT * .08, rm_ok.get_left() + LEFT * .08, color=C_AMBER, stroke_width=5, buff=0.02)
        dn_g = VGroup(dn_card, br_d, sieves, p_arrs, s_top, rm_ok, rm_ok_t, arr_d)
        dn_g.overlap_ok = True

        self.at(A("m7", 0.0), Succession(FadeOut(hdr1, t_grp, b_grp, run_time=.35), FadeIn(hdr2, up_card, dn_card, shift=DOWN * .15, run_time=.45)), run_time=.85)
        self.at(A("m8", 0.05), FadeIn(br_u, br_ul), run_time=.7)
        self.at(A("m8b", 0.08), FadeIn(br_d), run_time=.7, sfx="pop", gain=.35)
        self.at(A("m9", 0.05), GrowArrow(arr_u), FadeIn(rm_bad, rm_bad_t, scale=1.06), run_time=.8, sfx="thud", gain=.4)
        self.at(A("m9b", 0.08), FadeIn(arr_ut), Indicate(rm_bad_t, scale_factor=1.08), run_time=.8)
        self.at(A("m10", 0.05), LaggedStart(GrowArrow(p_arr0), FadeIn(sieves[0], shift=UP * .15), GrowArrow(p_arr1), FadeIn(sieves[1], shift=UP * .15), GrowArrow(p_arr2), FadeIn(sieves[2], shift=UP * .15), lag_ratio=.14), run_time=1.0, sfx="pop", gain=.4)
        self.at(A("m10b", 0.05), FadeIn(s_top), GrowArrow(arr_d), FadeIn(rm_ok, rm_ok_t, scale=1.05), run_time=.9, sfx="chime", gain=.5)

        # ---- 機制 2B：無狀態每輪重讀 → 9 輪 19× 階梯 ----
        hdr3 = hero_header("無狀態＝每輪整份重讀，9 輪放大成 19 倍", C_AMBER, np.array([0, 1.98, 0]), frac=0.048)
        st_card = bento_card(11.6, 4.10, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.92, pos=np.array([0, -0.35, 0]), stroke_w=2.4)
        cond_t = T("假設：起始 5,000 token｜第 1 輪 → 第 9 輪（累積輸入量）", 0.038, C_SUB).move_to(np.array([0, 1.38, 0]))
        base_y = -1.72
        red_bars = VGroup(*[
            Rectangle(width=.42, height=1.95 * (i + 1) / 9.0).set_fill(C_RED, .88).set_stroke(DARK_BG, 1.5)
            .move_to(np.array([-4.7 + i * .48, base_y + 0.975 * (i + 1) / 9.0, 0]))
            for i in range(9)
        ])
        red_bars.overlap_ok = True
        r_num = B("945,000", 0.052, C_RED).move_to(np.array([-1.55, 0.66, 0]))
        r_sub = T("Tool-only（9 輪）", 0.038, C_RED).move_to(np.array([-2.8, -2.18, 0]))

        grn_bars = VGroup(*[
            Rectangle(width=.42, height=.34 * (i + 1) / 9.0 + .12).set_fill(C_GREEN, .92).set_stroke(DARK_BG, 1.5)
            .move_to(np.array([1.25 + i * .48, base_y + (.34 * (i + 1) / 9.0 + .12) / 2, 0]))
            for i in range(9)
        ])
        grn_bars.overlap_ok = True
        g_num = B("48,600", 0.052, C_GREEN).move_to(np.array([3.2, -0.88, 0]))
        g_sub = T("Bash（9 輪）", 0.038, C_GREEN).move_to(np.array([3.2, -2.18, 0]))
        x19 = B("19×", 0.084, C_AMBER).move_to(np.array([3.2, -0.02, 0]))
        cache_p = pill_badge("快取只降單價・不減 Token 數", C_AMBER, 0.22, 0.038, C_AMBER, np.array([3.1, 0.82, 0]))

        self.at(A("m11", 0.0), Succession(FadeOut(hdr2, up_g, dn_g, run_time=.35), FadeIn(hdr3, st_card, run_time=.45)), run_time=.85)
        self.at(A("m12", 0.05), FadeIn(cond_t, r_sub, g_sub), run_time=.7)
        self.at(A("m12b", 0.05), LaggedStart(*[GrowFromEdge(b, DOWN) for b in red_bars], lag_ratio=.08), Write(r_num), run_time=1.2, sfx="thud", gain=.4)
        self.at(A("m13", 0.05), LaggedStart(*[GrowFromEdge(b, DOWN) for b in grn_bars], lag_ratio=.08), Write(g_num), Write(x19), run_time=1.1, sfx="ding", gain=.45)
        self.at(A("m14", 0.08), FadeIn(cache_p, shift=DOWN * .15), Indicate(red_bars, scale_factor=1.03), run_time=.9, sfx="pop", gain=.35)
        self.tail(Indicate(x19, scale_factor=1.08), run=.5, gap=0.85)
        self.finish()
