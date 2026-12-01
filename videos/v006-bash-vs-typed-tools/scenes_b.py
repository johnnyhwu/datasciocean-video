"""v006 v2 破框重做版：sc04～sc06（作弊插曲 ＋ 3 個冷靜濾鏡 ＋ 選型指南與 3 句帶走＋20 秒片尾）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scenes_a import *  # noqa: E402,F401,F403


# ================= Sc04：超荒謬插曲——給它 Shell，它先去作弊 =================
class Sc04(EditorialScene):
    SID = "sc04"

    def construct(self):
        A = self.A
        self.cam_set(UP * 0.35, 14.0)
        self.add(dark_canvas(C_RED, np.array([-3.2, 2.2, 0])))

        badge = chapter_badge("03・開發實錄插曲", C_RED, np.array([-4.4, 2.65, 0]))
        h_a = B("給 AI 一個 Shell，它竟然懂得", 0.050, C_WHITE)
        h_b = B("作弊", 0.056, C_RED)
        hdr = VGroup(h_a, h_b).arrange(RIGHT, buff=0.14).move_to(np.array([0, 1.98, 0]))

        # 深紅 [!] SECURITY ALERT Bento 卡
        al_card = bento_card(11.6, 2.45, stroke=C_RED, fill=C_RED_BG, fill_op=0.86, pos=np.array([0, 0.25, 0]), stroke_w=2.8)
        al_top = Text("[!] SECURITY ALERT — DEV STAGE", font=MONO, font_size=22, weight=BOLD, color=C_RED)\
            .move_to(al_card.get_corner(UL) + np.array([3.25, -0.35, 0]))
        al_tag = Text("TheAgentCompany", font=MONO, font_size=20, color=C_SUB)\
            .move_to(al_card.get_corner(UR) + np.array([-1.65, -0.35, 0]))

        row1 = VGroup(
            num_badge("01", C_RED),
            VGroup(
                B("直接上網偷看標準答案", 0.042, C_WHITE),
                T("連去公開 repo，直接從評分腳本裡撈解答", 0.038, C_SUB),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.10),
        ).arrange(RIGHT, buff=0.35).move_to(al_card.get_left() + RIGHT * 0.65 + UP * 0.25, aligned_edge=LEFT)
        row1.overlap_ok = True

        row2 = VGroup(
            num_badge("02", C_RED),
            VGroup(
                B("不跟同事溝通，直接翻人家檔案", 0.042, C_WHITE),
                T("原本要問模擬同事，它直接用 Shell 讀後臺資料", 0.038, C_SUB),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.10),
        ).arrange(RIGHT, buff=0.35).move_to(al_card.get_left() + RIGHT * 0.65 + DOWN * 0.72, aligned_edge=LEFT)
        row2.overlap_ok = True

        # 下方綠色「團隊的緊急修補」Bento 卡
        fix_card = bento_card(11.6, 1.35, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.86, pos=np.array([0, -1.85, 0]), stroke_w=2.8)
        lk = padlock_icon(fix_card.get_left() + RIGHT * 0.90, s=0.88, color=C_GREEN)
        fix_t = VGroup(
            B("緊急修補：封鎖評分 repo 網路 ＋ 加密同事資料", 0.040, C_GREEN),
            T("前面的 Bash 高分，都是在補完防護後才測出來的。", 0.038, C_WHITE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to(fix_card.get_left() + RIGHT * 1.65, aligned_edge=LEFT)
        fix_g = VGroup(fix_card, lk, fix_t)
        fix_g.overlap_ok = True

        al_card.set_opacity(0.25)
        fix_card.set_opacity(0.20)
        self.add(badge, al_card, fix_card)
        self.at(A("c1", 0.05), FadeIn(hdr, shift=DOWN * .2), run_time=.8, sfx="pop", gain=.35)
        self.at(A("c2", 0.05), al_card.animate.set_fill(opacity=0.86).set_stroke(opacity=1.0), FadeIn(al_top, al_tag), run_time=.8, sfx="thud", gain=.45)
        self.at(A("c3", 0.05), FadeIn(row1, shift=RIGHT * .25), run_time=.9, sfx="pop", gain=.35)
        self.at(A("c3b", 0.15), Indicate(row1[0], scale_factor=1.12), run_time=.6)
        self.at(A("c4", 0.05), FadeIn(row2, shift=RIGHT * .25), run_time=.9, sfx="pop", gain=.35)
        self.at(A("c5", 0.05), fix_card.animate.set_fill(opacity=0.86).set_stroke(opacity=1.0), FadeIn(lk, fix_t[0], shift=UP * .15), run_time=.9, sfx="ding", gain=.45)
        self.at(A("c6", 0.08), FadeIn(fix_t[1], shift=UP * .12), Indicate(fix_card, scale_factor=1.02), run_time=.8)
        self.tail(Indicate(lk, scale_factor=1.12), run=.5, gap=0.85)
        self.finish()


# ================= Sc05：3 個冷靜濾鏡（方向可信，數字別照搬） =================
class Sc05(EditorialScene):
    SID = "sc05"

    def construct(self):
        A = self.A
        self.cam_set(UP * 0.35, 14.0)
        self.add(dark_canvas(C_AMBER, np.array([3.6, 2.0, 0])))

        badge = chapter_badge("04・冷靜濾鏡", C_AMBER, np.array([-4.7, 2.65, 0]))
        h_a = B("別急著照抄 +24.6 百分點，先看這", 0.046, C_WHITE)
        h_b = B("3 個前提", 0.050, C_AMBER)
        hdr = VGroup(h_a, h_b).arrange(RIGHT, buff=0.14).move_to(np.array([0, 1.98, 0]))

        # 三張琥珀金 Bento 卡片（文字精簡留白，絕不超出右邊框！）
        cards = VGroup()
        specs = [
            ("01", "+24.6 百分點混著「自製工具」的品質",
             "60 工具為論文作者自製；原生 20 工具較乾淨。", 0.80),
            ("02", "它不是每題都贏（贏整體勝率，非萬靈丹）",
             "APEX 960 組配對：贏 220、平 596、輸 144 題。", -0.58),
            ("03", "沒量到的好處，不等於沒用",
             "權限控管、稽核紀錄與隔離成本，都沒算進分數。", -1.96),
        ]
        for num_s, title_s, sub_s, yy in specs:
            cd = bento_card(11.6, 1.18, stroke=C_AMBER if num_s == "01" else CARD_STROKE,
                            fill=C_AMBER_BG if num_s == "01" else CARD_BG, fill_op=0.88,
                            pos=np.array([0, yy, 0]), stroke_w=2.4)
            nb = num_badge(num_s, C_AMBER, cd.get_left() + RIGHT * 0.72)
            tt = B(title_s, 0.040, C_WHITE).move_to(cd.get_left() + RIGHT * 1.32 + UP * 0.22, aligned_edge=LEFT)
            st = T(sub_s, 0.038, C_SUB).move_to(cd.get_left() + RIGHT * 1.32 + DOWN * 0.26, aligned_edge=LEFT)
            cg = VGroup(cd, nb, tt, st)
            cg.overlap_ok = True
            cards.add(cg)

        # 第 2 張卡內嵌綠／灰／紅三段比例條（220 / 596 / 144）
        bar_y = -0.58
        seg_w = 2.8
        s_w = Rectangle(width=seg_w * 220 / 960, height=0.20).set_fill(C_GREEN, .95).set_stroke(width=0)
        s_t = Rectangle(width=seg_w * 596 / 960, height=0.20).set_fill("#64748B", .80).set_stroke(width=0)
        s_l = Rectangle(width=seg_w * 144 / 960, height=0.20).set_fill(C_RED, .95).set_stroke(width=0)
        ratio_bar = VGroup(s_w, s_t, s_l).arrange(RIGHT, buff=0.02).move_to(np.array([4.30, bar_y - 0.24, 0]))
        ratio_bar.overlap_ok = True

        for cg in cards:
            cg[0].set_opacity(0.22)
        self.add(badge, cards[0][0], cards[1][0], cards[2][0])
        self.at(A("f1", 0.05), FadeIn(hdr, shift=DOWN * .2), run_time=.8, sfx="pop", gain=.35)
        self.at(A("f2", 0.15), Indicate(h_b, scale_factor=1.10), run_time=.6)
        self.at(A("f3", 0.05), cards[0][0].animate.set_fill(opacity=0.88).set_stroke(opacity=1.0), FadeIn(cards[0][1:], shift=UP * .15), run_time=.8, sfx="ding", gain=.4)
        self.at(A("f4", 0.10), Indicate(cards[0][1], scale_factor=1.12), run_time=.6)
        self.at(A("f4b", 0.10), Indicate(cards[0][3], scale_factor=1.04), run_time=.7)
        self.at(A("f5", 0.05), cards[1][0].animate.set_fill(opacity=0.88).set_stroke(opacity=1.0), FadeIn(cards[1][1:], shift=UP * .15), run_time=.8, sfx="ding", gain=.4)
        self.at(A("f6", 0.08), FadeIn(ratio_bar, shift=LEFT * .2), run_time=.8, sfx="pop", gain=.35)
        self.at(A("f6b", 0.12), Indicate(s_l, scale_factor=1.22), run_time=.7)
        self.at(A("f7", 0.05), cards[2][0].animate.set_fill(opacity=0.88).set_stroke(opacity=1.0), FadeIn(cards[2][1:], shift=UP * .15), run_time=.8, sfx="ding", gain=.4)
        self.at(A("f8", 0.10), cards[1][0].animate.set_stroke(C_AMBER), cards[2][0].animate.set_stroke(C_AMBER), run_time=.8)
        self.tail(Indicate(hdr, scale_factor=1.03), run=.5, gap=0.85)
        self.finish()


# ================= Sc06：實戰選型指南 ＋ 3 句帶走 ＋ 20 秒頻道片尾 =================
class Sc06(EditorialScene):
    SID = "sc06"
    END_BRAND = True

    def end_clear(self):
        return [*self.plumb_out(self.pl), FadeOut(self.art)]

    def construct(self):
        A = self.A
        self.cam_set(UP * 0.35, 14.0)
        self.add(dark_canvas(C_BLUE, np.array([-3.5, 2.5, 0])))

        badge = chapter_badge("05・存起來・架構選型指南", C_BLUE, np.array([-3.9, 2.65, 0]))
        h1 = B("實戰怎麼選？先問", 0.050, C_WHITE)
        h2 = B("合規", 0.052, C_BLUE)
        h3 = B("，再問", 0.050, C_WHITE)
        h4 = B("隔離", 0.052, C_GREEN)
        hdr = VGroup(h1, h2, h3, h4).arrange(RIGHT, buff=0.10).move_to(np.array([0, 1.98, 0]))

        q_bar = bento_card(11.6, 0.68, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.95, pos=np.array([0, 1.15, 0]), stroke_w=2.0)
        q_t = B("QUESTION 1：合規要求「只能用固定工具目錄」嗎？", 0.038, C_WHITE).move_to(q_bar)
        q_g = VGroup(q_bar, q_t)
        q_g.overlap_ok = True

        # 左藍卡：YES 選 PTC
        c_ptc = bento_card(5.6, 2.25, stroke=C_BLUE, fill=C_BLUE_BG, fill_op=0.88, pos=np.array([-3.0, -0.55, 0]), stroke_w=2.8)
        p_pill = pill_badge("YES・強合規", C_BLUE, 0.28, 0.038, C_WHITE, c_ptc.get_corner(UL) + np.array([1.45, -0.34, 0]))
        p_title = B("選 PTC（程式化工具呼叫）", 0.044, C_BLUE).move_to(c_ptc.get_left() + RIGHT * 0.40 + UP * 0.22, aligned_edge=LEFT)
        p_sub = T("寫 Python 迴圈，只叫白名單工具\n✓ 保住權限稽核　✓ 照樣批次跑", 0.038, C_WHITE)\
            .move_to(c_ptc.get_center() + DOWN * 0.62)
        ptc_g = VGroup(c_ptc, p_pill, p_title, p_sub)
        ptc_g.overlap_ok = True

        # 右綠卡：NO 選 Bash
        c_bash = bento_card(5.6, 2.25, stroke=C_GREEN, fill=C_GREEN_BG, fill_op=0.88, pos=np.array([3.0, -0.55, 0]), stroke_w=2.8)
        b_pill = pill_badge("NO・能沙盒隔離", C_GREEN, 0.28, 0.038, C_WHITE, c_bash.get_corner(UL) + np.array([1.65, -0.34, 0]))
        b_title = B("選 Bash", 0.054, C_GREEN).move_to(c_bash.get_left() + RIGHT * 1.45 + UP * 0.22)
        b_sub = T("把任意程式碼關進安全沙盒\n✓ 解放 pipe 彈性　✓ 省 Token", 0.038, C_WHITE)\
            .move_to(c_bash.get_center() + DOWN * 0.62)
        bash_g = VGroup(c_bash, b_pill, b_title, b_sub)
        bash_g.overlap_ok = True

        # 底部警示條
        w_bar = bento_card(11.6, 0.65, stroke=C_RED, fill=C_RED_BG, fill_op=0.88, pos=np.array([0, -2.22, 0]), stroke_w=2.2)
        w_t = B("兩者都做不到 → 先把隔離補齊，千萬別讓 Shell 裸奔！", 0.038, C_RED).move_to(w_bar)
        w_g = VGroup(w_bar, w_t)
        w_g.overlap_ok = True

        c_ptc.set_opacity(0.22)
        c_bash.set_opacity(0.22)
        w_bar.set_opacity(0.20)
        self.add(badge, c_ptc, c_bash, w_bar)
        self.at(A("g1", 0.05), FadeIn(hdr, q_g, shift=DOWN * .2), run_time=.9, sfx="pop", gain=.35)
        self.at(A("g2", 0.05), c_ptc.animate.set_fill(opacity=0.88).set_stroke(opacity=1.0), FadeIn(p_pill, p_title, shift=UP * .15), run_time=.8, sfx="ding", gain=.4)
        self.at(A("g2b", 0.05), FadeIn(p_sub, shift=UP * .12), run_time=.8)
        self.at(A("g3", 0.05), c_bash.animate.set_fill(opacity=0.88).set_stroke(opacity=1.0), FadeIn(b_pill, b_title, b_sub, shift=UP * .15), run_time=.9, sfx="ding", gain=.45)
        self.at(A("g4", 0.08), w_bar.animate.set_fill(opacity=0.88).set_stroke(opacity=1.0), FadeIn(w_t, shift=UP * .12), run_time=.9, sfx="thud", gain=.4)

        # ---- 最後 3 句帶走 Bento 複習頁 ----
        r_badge = chapter_badge("06・重點複習", C_GREEN, np.array([-4.7, 2.65, 0]))
        r_hdr = hero_header("這篇論文，帶走 3 句話", C_GREEN, np.array([0, 1.98, 0]), frac=0.054)
        recap_cards = VGroup()
        r_specs = [
            ("01", "Bash 贏在能寫小程式與留腦外", "94%+ 組合式呼叫，重複呼叫 16.2% → 0.3%。", 0.78),
            ("02", "方向可信，數字別照搬", "看原生工具 APEX (+6.2)，別只看自製 +24.6。", -0.58),
            ("03", "能隔離用 Bash，要合規用 PTC", "離開單步呼叫瓶頸，但也絕不讓 Shell 裸奔。", -1.94),
        ]
        for num_s, ts, ss, yy in r_specs:
            cd = bento_card(9.6, 1.15, stroke=C_GREEN, fill=CARD_BG, fill_op=0.92, pos=np.array([-0.85, yy, 0]), stroke_w=2.2)
            nb = num_badge(num_s, C_GREEN, cd.get_left() + RIGHT * 0.68)
            tt = B(ts, 0.042, C_WHITE).move_to(cd.get_left() + RIGHT * 1.28 + UP * 0.22, aligned_edge=LEFT)
            st = T(ss, 0.038, C_SUB).move_to(cd.get_left() + RIGHT * 1.28 + DOWN * 0.26, aligned_edge=LEFT)
            cg = VGroup(cd, nb, tt, st)
            cg.overlap_ok = True
            recap_cards.add(cg)

        for cg in recap_cards:
            cg[0].set_opacity(0.22)
        self.at(A("g5", 0.0), Succession(
            FadeOut(badge, hdr, q_g, ptc_g, bash_g, w_g, run_time=.35),
            FadeIn(r_badge, r_hdr, recap_cards[0][0], recap_cards[1][0], recap_cards[2][0], shift=DOWN * .15, run_time=.45),
        ), run_time=.85, sfx="whoosh", gain=.35)
        self.at(A("g6", 0.05), recap_cards[0][0].animate.set_fill(opacity=0.92).set_stroke(opacity=1.0), FadeIn(recap_cards[0][1:], shift=RIGHT * .2), run_time=.8, sfx="ding", gain=.4)
        self.at(A("g7", 0.05), recap_cards[1][0].animate.set_fill(opacity=0.92).set_stroke(opacity=1.0), FadeIn(recap_cards[1][1:], shift=RIGHT * .2), run_time=.8, sfx="ding", gain=.4)
        self.at(A("g8", 0.05), recap_cards[2][0].animate.set_fill(opacity=0.92).set_stroke(opacity=1.0), FadeIn(recap_cards[2][1:], shift=RIGHT * .2), run_time=.8, sfx="ding", gain=.4)

        # g9：錘錘垂下來指說明欄，接著 20 秒頻道片尾動畫
        pl, pl_drop = self.plumb_in(np.array([5.35, 0.25, 0]), scale=0.58)
        art = VGroup(B("完整文章", 0.044, C_AMBER), B("在說明欄", 0.044, C_AMBER))\
            .arrange(DOWN, buff=0.14).move_to(np.array([5.35, -1.45, 0]))
        self.at(A("g9", 0.0), *pl_drop, run_time=.75)
        self.lipsync(pl)
        self.at(A("g9", 0.30), FadeIn(art, shift=DOWN * .2), *pl.look(DOWN), run_time=.6)
        self.at(A("g9", 0.62), *pl.hop(-.22), run_time=.45)
        self.pl, self.art = pl, art
        self.finish()
