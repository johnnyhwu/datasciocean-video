"""v006 Is Bash All You Need?：動畫 sc06～sc09（含全景三點回顧與 20 秒頻道片尾動畫）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scenes_a import *  # noqa: E402,F401,F403


def magnifier(pos, s=1.0, color=GOLD):
    p = np.array(pos, dtype=float)
    ring = Circle(radius=.38 * s).set_fill(color, .15).set_stroke(color, 4.5 * s).move_to(p)
    handle = Line(p + np.array([.27 * s, -.27 * s, 0]), p + np.array([.68 * s, -.68 * s, 0]))\
        .set_stroke(color, 6 * s)
    g = VGroup(ring, handle)
    g.overlap_ok = True
    return g


def sc05_end():
    """Sc05 結束定格（Sc06 開頭載入）：大型體重計＋+0.5 kg 砝碼＋精簡結論。"""
    sc_big = s4_scale_prop(S4 + np.array([-1.6, 0.15, 0]), s=1.42)
    wt = RoundedRectangle(corner_radius=.08, width=1.6, height=.58)\
        .set_fill(GOLD, .30).set_stroke(GOLD, 3).next_to(sc_big, UP, buff=.12)
    wt_t = B("+0.5 kg", .038, GOLD).move_to(wt)
    wt_g = VGroup(wt, wt_t)
    wt_g.overlap_ok = True
    stat_t = B("跨過 0 ≠ 證明沒差\n只能排除 > 2~3 pp", .042, INK).move_to(S4 + np.array([3.5, 0.35, 0]))
    return VGroup(sc_big, wt_g, stat_t)


# ================= Sc06：PTC 與 Bash 的差別：圍欄內外 =================
class Sc06(Sheet6):
    SID = "sc06"

    def construct(self):
        A = self.A
        self.cam_set(S4 + CAM_Y, 14.0)
        self.add(road(), build_s1(), build_s2(), build_s3())
        prev = sc05_end()
        self.add(prev)

        ptc_top = tag_pill("Opus-4.8（TheAgentCompany）｜Tool-only → PTC：945k → 406k", C_PTC, 0.16, 0.038, C_PTC).move_to(S4 + np.array([0, 2.50, 0]))
        fence_big = DashedVMobject(
            RoundedRectangle(corner_radius=.22, width=4.5, height=2.55).set_stroke(C_PTC, 3.8), num_dashes=32
        ).move_to(S4 + np.array([-3.3, 0.40, 0]))
        ptc_core = box_text("PTC", 1.5, 0.72, C_PTC, 0.25, 0.042, C_PTC, fence_big.get_center() + DOWN * .45)
        f_btns = VGroup()
        for fn in ("f1()", "f2()", "f3()"):
            fb = RoundedRectangle(corner_radius=.06, width=1.05, height=.52).set_fill(C_PTC, .22).set_stroke(C_PTC, 2)
            ft = T(fn, .038, C_PTC).move_to(fb)
            fg_i = VGroup(fb, ft)
            fg_i.overlap_ok = True
            f_btns.add(fg_i)
        f_btns.arrange(RIGHT, buff=.22).move_to(fence_big.get_center() + UP * .55)
        hit_ln = DashedLine(ptc_core.get_right(), fence_big.get_right()).set_stroke(BAD, 3.5)
        hit_x = B("✕", .048, BAD).move_to(fence_big.get_right() + RIGHT * .22)
        fg_b = VGroup(fence_big, ptc_core, f_btns)
        fg_b.overlap_ok = True

        cp_s4 = char_pipe(S4 + np.array([1.2, 0.40, 0]), s=0.82, mood="cool")
        targets = VGroup(
            box_text("檔案", 1.55, 0.60, C_BASH, 0.18, 0.038, C_BASH, S4 + np.array([4.3, 1.35, 0])),
            box_text("網路", 1.55, 0.60, C_BASH, 0.18, 0.038, C_BASH, S4 + np.array([4.3, 0.40, 0])),
            box_text("指令", 1.55, 0.60, C_BASH, 0.18, 0.038, C_BASH, S4 + np.array([4.3, -0.55, 0])),
        )
        rays = VGroup(*[Line(cp_s4.get_right() + RIGHT * .1, t.get_left() + LEFT * .1).set_stroke(C_BASH, 3.5) for t in targets])
        rays.nocheck = True
        key_d = B("關鍵差別：手伸得到哪（觸及範圍）", .040, GOLD).move_to(S4 + np.array([0, -1.45, 0]))
        gap_note = tag_pill("Bash − PTC：+21.2 / +7.7 百分點（未拆目錄完整度）", GOLD, 0.16, 0.038, GOLD).move_to(S4 + np.array([0, -1.45, 0]))

        self.at(A("p1", 0.0), FadeOut(prev), FadeIn(ptc_top, shift=DOWN * .2), Create(fence_big), FadeIn(ptc_core, f_btns), run_time=1.0, sfx="pop", gain=.35)
        self.at(A("p2", 0.08), FadeIn(cp_s4, shift=LEFT * .25), FadeIn(gap_note, shift=UP * .15), run_time=.9)
        self.at(A("p2b", 0.15), Indicate(gap_note, scale_factor=1.05), run_time=.7)
        self.at(A("p3", 0.05),
                Succession(FadeOut(gap_note, run_time=.25), FadeIn(key_d, shift=UP * .12, run_time=.55)),
                Create(hit_ln), FadeIn(hit_x, scale=1.2),
                FadeIn(targets, shift=LEFT * .2), LaggedStart(*[Create(r) for r in rays], lag_ratio=.15),
                run_time=1.1, sfx="thud", gain=.4)

        # p4 / p4b：聚焦兩條大型成功率進度條
        succ_hdr = tag_pill("TheAgentCompany 工具呼叫成功率", C_PTC, 0.16, 0.040, C_PTC).move_to(S4 + np.array([0, 2.35, 0]))
        bg1 = Rectangle(width=7.4, height=.68).set_fill(PANEL, .9).set_stroke(LINE, 2).move_to(S4 + np.array([0.5, 0.70, 0]))
        fg1 = Rectangle(width=7.4 * 0.652, height=.68).set_fill(BAD, .82).set_stroke(BAD, 2)\
            .move_to(np.array([bg1.get_left()[0] + 7.4 * 0.652 / 2, bg1.get_y(), 0]))
        l1 = B("PTC", .042, C_PTC).next_to(bg1, LEFT, buff=.35)
        v1 = B("65.2%", .048, BAD).next_to(bg1, RIGHT, buff=.30)
        bg2 = Rectangle(width=7.4, height=.68).set_fill(PANEL, .9).set_stroke(LINE, 2).move_to(S4 + np.array([0.5, -0.75, 0]))
        fg2 = Rectangle(width=7.4 * 0.92, height=.68).set_fill(C_BASH, .85).set_stroke(C_BASH, 2)\
            .move_to(np.array([bg2.get_left()[0] + 7.4 * 0.92 / 2, bg2.get_y(), 0]))
        l2 = B("其他介面", .042, C_BASH).next_to(bg2, LEFT, buff=.35)
        v2 = B("~92%", .048, C_BASH).next_to(bg2, RIGHT, buff=.30)

        self.at(A("p4", 0.0), FadeOut(ptc_top, fg_b, hit_ln, hit_x, cp_s4, targets, rays, key_d),
                FadeIn(succ_hdr, bg1, l1, bg2, l2), run_time=.8)
        self.at(A("p4b", 0.05), GrowFromEdge(fg1, LEFT), FadeIn(v1), GrowFromEdge(fg2, LEFT), FadeIn(v2), run_time=1.0, sfx="ding", gain=.4)

        s4_final = build_s4()
        self.tail(FadeOut(succ_hdr, bg1, fg1, l1, v1, bg2, fg2, l2, v2), FadeIn(s4_final), run=.65, gap=0.9)
        self.finish()


# ================= Sc07：等一下！基準線是誰做的？ =================
class Sc07(Sheet6):
    SID = "sc07"

    def construct(self):
        A = self.A
        self.cam_set(S4 + CAM_Y, 14.0)
        self.add(road(), build_s1(), build_s2(), build_s3(), build_s4())

        # d1 / d2 / d2b / d4 / d4b：保留懸念的差距對比 + 拆解三塊積木（統一用「百分點」，d4 才出「觀察差距 ＝」）
        wait_t = tag_pill("先等等！同樣是 Bash vs Tool-only，為什麼差了 4 倍？", GOLD, 0.18, 0.038, GOLD).move_to(S5 + np.array([0, 2.35, 0]))
        b1_q = Rectangle(width=6.0, height=.58).set_fill(C_BASE, .75).set_stroke(C_BASE, 2).move_to(S5 + np.array([-.9, 1.05, 0]))
        b1_qt = T("TheAgentCompany（配對平均）", .040, INK).next_to(b1_q, UP, buff=.22).align_to(b1_q, LEFT)
        b1_qn = num("+24.6 百分點", .046, C_BASE).next_to(b1_q, RIGHT, buff=.26)
        b2_q = Rectangle(width=1.55, height=.58).set_fill(C_BASH, .85).set_stroke(C_BASH, 2)\
            .move_to(np.array([b1_q.get_left()[0] + .775, S5[1] - .42, 0]))
        b2_qt = T("APEX-Agents（配對平均）", .040, INK).next_to(b2_q, UP, buff=.22).align_to(b2_q, LEFT)
        b2_qn = num("+6.2 百分點", .046, C_BASH).next_to(b2_q, RIGHT, buff=.26)
        x4 = B("差 4 倍", .054, BAD).move_to(S5 + np.array([4.3, -0.42, 0]))

        pA = Rectangle(width=2.3, height=.62).set_fill(C_BASH, .6).set_stroke(C_BASH, 2)
        pB = Rectangle(width=3.5, height=.62).set_fill(C_BASE, .7).set_stroke(C_BASE, 2)
        pN = Rectangle(width=1.4, height=.62).set_fill(C_GRAY, .55).set_stroke(C_GRAY, 2)
        blks = VGroup(pA, pB, pN).arrange(RIGHT, buff=.16).move_to(S5 + np.array([1.0, -1.55, 0]))
        bg_q = VGroup(blks, T("A 功勞", .038, INK).move_to(pA), T("B 做多弱？", .038, INK).move_to(pB), T("雜訊", .038, INK).move_to(pN))
        bg_q.overlap_ok = True
        eq_q = T("觀察差距 ＝", .040, GOLD).next_to(blks, LEFT, buff=.28)

        self.at(A("d1", 0.0), self.cam(S5 + CAM_Y, 14.0), Succession(Wait(.55), FadeIn(wait_t, shift=DOWN * .15), GrowFromEdge(b1_q, LEFT), FadeIn(b1_qt)), run_time=1.3, sfx="whoosh", gain=.35)
        self.at(A("d2", 0.08), FadeIn(b1_qn), Indicate(b1_q, scale_factor=1.04), run_time=.9)
        self.at(A("d2b", 0.08), GrowFromEdge(b2_q, LEFT), FadeIn(b2_qt, b2_qn), FadeIn(x4, scale=1.2), run_time=.9, sfx="ding", gain=.4)
        self.at(A("d4", 0.08), FadeIn(eq_q, shift=RIGHT * .15), run_time=.7)
        self.at(A("d4b", 0.08), FadeIn(bg_q, shift=UP * .2), run_time=.9, sfx="pop", gain=.4)

        # d5 / d6 / d6b：全新特寫揭曉（左自製紅印章 vs 右 144 反輸紅陣）
        big_B = RoundedRectangle(corner_radius=.18, width=5.2, height=2.6)\
            .set_fill(C_BASE, .22).set_stroke(C_BASE, 3.2).move_to(S5 + np.array([-3.0, 0.45, 0]))
        big_Bt = B("TheAgentCompany 基準線", .038, C_BASE).move_to(big_B.get_top() + DOWN * .45)
        stamp = box_text("60 工具＝論文作者自製", 4.3, 0.88, BAD, 0.28, 0.040, BAD, big_B.get_center() + DOWN * .25)
        left_rev = VGroup(big_B, big_Bt)
        left_rev.overlap_ok = True

        r_hdr = B("APEX-Agents（原有 20 工具）", .038, C_BASH).move_to(S5 + np.array([3.2, 1.85, 0]))
        dots_144 = gray_bricks(S5 + np.array([3.2, 0.35, 0]), rows=6, cols=10, cw=0.24, ch=0.18, gap=0.06, color=BAD, op=0.82)
        d144_t = B("144 個配對 Bash 反而輸", .040, BAD).next_to(dots_144, DOWN, buff=.28)

        self.at(A("d5", 0.0), FadeOut(wait_t, b1_q, b1_qt, b1_qn, b2_q, b2_qt, b2_qn, x4, bg_q, eq_q),
                FadeIn(left_rev, scale=.95), FadeIn(stamp, scale=1.25), run_time=.9, sfx="thud", gain=.45)
        self.at(A("d6", 0.10), FadeIn(r_hdr, shift=DOWN * .15), run_time=.7)
        self.at(A("d6b", 0.08), LaggedStart(*[FadeIn(c, scale=.7) for c in dots_144], lag_ratio=.015), FadeIn(d144_t), run_time=1.0, sfx="pop", gain=.35)

        # d7 / d7b / d8 / d9 / d9b：偷看評分腳本上鎖小劇 + 放大鏡三問（重心居中）
        cp_ch = char_pipe(S5 + np.array([-4.0, 0.70, 0]), s=0.95, mood="cheeky")
        folder = box_text("評分腳本\n同事檔案", 2.4, 1.15, C_BASE, 0.20, 0.038, C_BASE, S5 + np.array([3.2, 0.70, 0]))
        peek_ln = DashedLine(cp_ch.get_right() + RIGHT * .15, folder.get_left() + LEFT * .15).set_stroke(BAD, 4)
        peek_ln.nocheck = True
        lock_mid = padlock(S5 + np.array([-0.4, 0.70, 0]), s=0.95, color=BAD)
        lock_t = T("封鎖 repo 存取 ＋ 加密檔案", .038, BAD).next_to(lock_mid, UP, buff=.22)

        q_cards = VGroup(
            box_text("1. 誰做的？", 3.1, 0.88, GOLD, 0.16, 0.04, GOLD),
            box_text("2. 同等力氣？", 3.3, 0.88, GOLD, 0.16, 0.04, GOLD),
            box_text("3. 交叉驗證？", 3.3, 0.88, GOLD, 0.16, 0.04, GOLD),
        ).arrange(RIGHT, buff=.45).move_to(S5 + np.array([0.55, -1.25, 0]))
        mag = magnifier(S5 + np.array([-5.55, -1.25, 0]), s=0.80, color=GOLD)
        dir_t = T("方向可信，幅度別直接搬", .040, C_BASH).next_to(q_cards, UP, buff=.22)

        self.at(A("d7", 0.0), FadeOut(left_rev, stamp, r_hdr, dots_144, d144_t),
                FadeIn(cp_ch, folder), Create(peek_ln), run_time=.9, sfx="pop", gain=.35)
        self.at(A("d7b", 0.10), FadeIn(lock_mid, scale=1.3), FadeIn(lock_t), run_time=.8, sfx="thud", gain=.45)
        self.at(A("d8", 0.08), FadeIn(dir_t, shift=UP * .15), FadeIn(mag, scale=.9), run_time=.7)
        self.at(A("d9", 0.08), FadeIn(q_cards[0], shift=UP * .15), FadeIn(q_cards[1], shift=UP * .15), run_time=.8, sfx="ding", gain=.35)
        self.at(A("d9b", 0.08), FadeIn(q_cards[2], shift=UP * .15), Indicate(mag, scale_factor=1.15), run_time=.8)

        s5_final = build_s5()
        self.tail(FadeOut(cp_ch, folder, peek_ln, lock_mid, lock_t, mag, dir_t, q_cards), FadeIn(s5_final), run=.65, gap=0.9)
        self.finish()


# ================= Sc08：實務怎麼選：兩道安全閘門 =================
class Sc08(Sheet6):
    SID = "sc08"

    def construct(self):
        A = self.A
        self.cam_set(S5 + CAM_Y, 14.0)
        self.add(road(), build_s1(), build_s2(), build_s3(), build_s4(), build_s5())

        # build_s6(): g1g, opg, a1, g2g, obg, otg, a_mid, a2, a3
        s6 = build_s6()
        g1g, opg, a1, g2g, obg, otg, a_mid, a2, a3 = s6
        unmeas = tag_pill("未量測：權限・稽核・隔離成本（不在分數裡）", C_GRAY, 0.16, 0.038, INK).move_to(S6 + np.array([0, 2.42, 0]))
        y1 = tag_pill("是", C_PTC, 0.30, 0.038, INK).move_to(S6 + np.array([-4.45, 0.08, 0]))
        n1 = tag_pill("否", C_GRAY, 0.30, 0.038, INK).move_to(S6 + np.array([-0.85, 1.55, 0]))
        y2 = tag_pill("是", C_BASH, 0.30, 0.038, INK).move_to(S6 + np.array([0.45, 0.08, 0]))
        n2 = tag_pill("否", C_TOOL, 0.30, 0.038, INK).move_to(S6 + np.array([4.05, 0.08, 0]))

        # 注意：不可對含半透明底色的 VGroup 呼叫 set_opacity(1)，否則底色會變成不透明實心蓋住文字！
        for m in (opg, obg, otg):
            m[0].set_fill(opacity=.08).set_stroke(opacity=.35)
            m[1].set_opacity(.35)
        self.at(A("g1", 0.0), self.cam(S6 + CAM_Y, 14.0), Succession(Wait(.55), FadeIn(g1g, g2g, opg, obg, otg)), run_time=1.3, sfx="whoosh", gain=.35)
        self.at(A("g2", 0.08), GrowArrow(a1), FadeIn(y1),
                opg[0].animate.set_fill(opacity=.26).set_stroke(opacity=1), opg[1].animate.set_opacity(1), run_time=.9, sfx="pop", gain=.35)
        self.at(A("g3", 0.08), GrowArrow(a_mid), FadeIn(n1), GrowArrow(a2), FadeIn(y2),
                obg[0].animate.set_fill(opacity=.26).set_stroke(opacity=1), obg[1].animate.set_opacity(1), run_time=1.0, sfx="ding", gain=.4)
        self.at(A("g4", 0.08), GrowArrow(a3), FadeIn(n2),
                otg[0].animate.set_fill(opacity=.22).set_stroke(opacity=1), otg[1].animate.set_opacity(1), run_time=.9)
        self.at(A("g4b", 0.10), FadeIn(unmeas, shift=DOWN * .15), run_time=.7)

        # g5 / g5b：特寫 curl 繞過工具限制牆 + 沙盒隔離框
        warn_hdr = tag_pill("有 exec / shell 就能用 curl 繞過工具限制", BAD, 0.20, 0.038, BAD).move_to(S6 + np.array([0, 2.45, 0]))
        cp_s6 = char_pipe(S6 + np.array([-4.2, -0.10, 0]), s=0.92, mood="cheeky")
        wall_lim = Rectangle(width=0.45, height=1.95).set_fill(C_TOOL, .35).set_stroke(C_TOOL, 3)\
            .move_to(S6 + np.array([-0.8, -0.25, 0]))
        wl_t = T("工具限制牆", .038, C_TOOL).next_to(wall_lim, DOWN, buff=.18)
        db_box = box_text("外部系統\n與資料庫", 2.4, 1.35, C_GRAY, 0.22, 0.038, INK, S6 + np.array([3.6, -0.10, 0]))
        curl_arc = CurvedArrow(cp_s6.get_top() + UP * .08, db_box.get_top() + UP * .08, angle=-0.55, color=BAD, stroke_width=5)
        curl_arc.nocheck = True
        curl_t = B("curl 直接繞道！", .040, BAD).move_to(S6 + np.array([-0.3, 1.35, 0]))
        iso_box = DashedVMobject(RoundedRectangle(corner_radius=.22, width=3.2, height=2.3).set_stroke(GOOD, 3.5), num_dashes=26)\
            .move_to(cp_s6.get_center())
        iso_box.nocheck = True
        iso_t = B("安全靠：隔離環境 ＋ 憑證切分", .040, GOOD).move_to(S6 + np.array([3.3, -1.65, 0]))

        self.at(A("g5", 0.0), FadeOut(s6, unmeas, y1, n1, y2, n2),
                FadeIn(warn_hdr, cp_s6, wall_lim, wl_t, db_box), Create(curl_arc), FadeIn(curl_t), run_time=1.0, sfx="thud", gain=.45)
        self.at(A("g5b", 0.10), Create(iso_box), FadeIn(iso_t, shift=UP * .15), run_time=.9, sfx="ding", gain=.4)

        s6_final = build_s6()
        self.tail(FadeOut(warn_hdr, cp_s6, wall_lim, wl_t, db_box, curl_arc, curl_t, iso_box, iso_t), FadeIn(s6_final), run=.65, gap=0.9)
        self.finish()


# ================= Sc09：全景三點回顧與 20 秒頻道片尾 =================
class Sc09(Sheet6):
    SID = "sc09"
    END_BRAND = True

    def end_clear(self):
        return [*self.plumb_out(self.pl), FadeOut(self.art)]

    def construct(self):
        A = self.A
        self.cam_set(S6 + CAM_Y, 14.0)
        world = build_all()
        self.add(world)

        # r1：拉到全景（寬 60 讓上下三點標籤都在安全邊界內且重心居中）
        small_txts = [x for m in world for x in m.get_family()
                      if isinstance(x, Text) and getattr(x, "_frac", 1) < .1]
        self.at(A("r1", 0.0), self.cam(np.array([0., -0.9, 0.]), 60.0),
                *[x.animate.set_opacity(0) for x in small_txts], run_time=1.5, sfx="whoosh", gain=.35)

        # r2 / r3 / r4：金色框依序框住 S2、S5、S6（框高縮為 5.4，標題完全在框外絕不壓線！）
        b_s2 = SurroundingRectangle(RoundedRectangle(width=13.2, height=5.4).move_to(S2), color=GOLD, buff=.25).set_stroke(GOLD, 6)
        b_s2.nocheck = True
        l_r1 = B("1. 資料留腦外", .18, GOLD).move_to(S2 + UP * 4.15)

        b_s5 = SurroundingRectangle(RoundedRectangle(width=13.2, height=5.4).move_to(S5), color=GOLD, buff=.25).set_stroke(GOLD, 6)
        b_s5.nocheck = True
        l_r2 = B("2. 先問基準線", .18, GOLD).move_to(S5 + DOWN * 4.15)

        b_s6 = SurroundingRectangle(RoundedRectangle(width=13.2, height=5.4).move_to(S6), color=GOLD, buff=.25).set_stroke(GOLD, 6)
        b_s6.nocheck = True
        l_r3 = B("3. 合規 PTC・隔離 Bash", .16, GOLD).move_to(S6 + DOWN * 4.15)

        self.at(A("r2", 0.05), Create(b_s2), FadeIn(l_r1, shift=UP * .3), run_time=.8, sfx="ding", gain=.4)
        self.at(A("r3", 0.05), b_s2.animate.set_stroke(opacity=.4), l_r1.animate.set_opacity(.45),
                Create(b_s5), FadeIn(l_r2, shift=DOWN * .3), run_time=.8, sfx="ding", gain=.4)
        self.at(A("r4", 0.05), b_s5.animate.set_stroke(opacity=.4), l_r2.animate.set_opacity(.45),
                Create(b_s6), FadeIn(l_r3, shift=DOWN * .3), run_time=.8, sfx="ding", gain=.4)
        self.at(A("r4", 0.72), b_s2.animate.set_stroke(opacity=1), l_r1.animate.set_opacity(1),
                b_s5.animate.set_stroke(opacity=1), l_r2.animate.set_opacity(1), run_time=.6)

        # r5：錘錘跳出來指說明欄（亮金高對比字）
        pc = np.array([24.2, -0.5, 0])
        top = self.camera.frame.get_top()[1] + 2.5
        pl = Plumb(1.4, top_y=top).place(pc + UP * 14)
        pl.set_mood("happy")
        drop = [Transform(pl, pl.copy().place(pc), rate_func=rate_functions.ease_out_back)]
        art = VGroup(B("完整文章", .18, GOLD), B("在說明欄", .18, GOLD))\
            .arrange(DOWN, buff=.35).move_to(np.array([24.0, -5.8, 0]))
        self.at(A("r5", 0.0), self.cam(np.array([1.2, -0.9, 0.]), 60.0), *drop, run_time=.85)
        self.lipsync(pl)
        self.at(A("r5", 0.30), FadeIn(art, shift=DOWN * .3), *pl.look(DOWN), run_time=.6)
        self.at(A("r5", 0.60), *pl.hop(-.6), run_time=.45)
        self.pl, self.art = pl, art
        self.finish()
