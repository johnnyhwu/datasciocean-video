"""v006 靜態分鏡（第 2 版：全面升級為物理道具與視覺圖形，消除投影片文字框）。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v006-bash-vs-typed-tools \
    PYTHONPATH=lib:videos/v006-bash-vs-typed-tools \
    uv run python -m manim -qm videos/v006-bash-vs-typed-tools/board.py Storyboard
  uv run python lib/checks/board.py v006-bash-vs-typed-tools
"""
from kit import *  # noqa: F401,F403
from world import *  # noqa: F401,F403


def _box_text(text, w, h, stroke, fill_op=0.18, frac=0.038, txt_col=None, pos=ORIGIN):
    t = T(text, max(0.038, frac), txt_col or stroke)
    bw = max(w, t.width + 0.50)
    bh = max(h, t.height + 0.34)
    box = RoundedRectangle(corner_radius=.14, width=bw, height=bh)\
        .set_fill(stroke, fill_op).set_stroke(stroke, 2.5).move_to(pos)
    t.move_to(box)
    g = VGroup(box, t)
    g.overlap_ok = True
    return g


def _bar_pair(lbl, h_before, h_after, v_text, col_after, pos, base_w=0.62):
    """兩根前後對比直立長條。"""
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


def _padlock(pos, s=1.0, color=BAD):
    """實體紅鎖頭圖示。"""
    p = np.array(pos, dtype=float)
    shackle = Arc(radius=.26 * s, start_angle=0, angle=PI, color=color, stroke_width=5 * s)\
        .move_to(p + UP * .30 * s)
    body = RoundedRectangle(corner_radius=.08 * s, width=.72 * s, height=.56 * s)\
        .set_fill(color, .85).set_stroke(INK, 2).move_to(p - UP * .06 * s)
    hole = Dot(p - UP * .06 * s, radius=.07 * s, color=BG)
    g = VGroup(shackle, body, hole)
    g.overlap_ok = True
    return g


def _magnifier(pos, s=1.0, color=GOLD):
    """實體偵探放大鏡圖示。"""
    p = np.array(pos, dtype=float)
    ring = Circle(radius=.38 * s).set_fill(color, .15).set_stroke(color, 4.5 * s).move_to(p)
    handle = Line(p + np.array([.27 * s, -.27 * s, 0]), p + np.array([.68 * s, -.68 * s, 0]))\
        .set_stroke(color, 6 * s)
    g = VGroup(ring, handle)
    g.overlap_ok = True
    return g


def _gray_bricks(center, rows=5, cols=8, cw=0.19, ch=0.14, gap=0.05, color=C_GRAY, op=0.75):
    """密集灰色小磚塊陣列（呈現 500 筆資料的量感）。"""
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


def _sieve(center, name):
    """帶斜網紋的實體門外篩網道具。"""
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


def _cash_stack(pos, n=3, color=GOLD, lbl=""):
    """美鈔疊（呈現帳單變薄）。"""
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


class Storyboard(Board):
    def construct(self):
        self.add(road())
        V1, V2, V3, V4, V5, V6 = (shot(s) for s in (S1, S2, S3, S4, S5, S6))

        # ================= sc01 工具競技場（Hook） =================
        wall = s1_tool_wall(S1, dim=False).shift(DOWN * .25)
        cw = char_window(S1 + np.array([2.4, 0.70, 0]), s=1.05, mood="calm")
        card = _box_text("查詢工單(編號)", 3.0, 0.85, C_TOOL, 0.16, 0.038, INK, S1 + np.array([2.4, -0.95, 0]))
        self.add(wall, cw, card)
        self.beat("h1-60工具牆", "S1 左側 60 顆工具按鈕牆點亮，小窗舉起固定格式的「查詢工單(編號)」卡片", V1)

        self.remove(wall, cw, card)
        wall_d = s1_tool_wall(S1, dim=True).shift(DOWN * .25)
        term = s1_bash_term(S1).shift(DOWN * .25)
        cp = char_pipe(S1 + np.array([3.5, -1.35, 0]), s=0.78, mood="cool")
        vs = num("VS", .052, color=MUTED).move_to(S1 + np.array([0, 0.30, 0]))
        self.add(wall_d, term, cp, vs)
        self.beat("h2-換成Bash", "左側 60 工具牆壓暗，右側黑底青綠 Bash 終端機亮起，小管彈出來")

        # 拍 03：獨立置頂考場牌 + 實體分數柱狀對決（拉開垂直呼吸空間，數字與 44.9%→69.4% 一致）
        self.remove(wall_d, term, cp, vs)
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
        self.add(hdr, base_s1, bar_w, bar_b, l_w, l_b, n_w, n_b, arr_up, dlt)
        self.beat("h3-分數柱暴衝", "獨立考場牌置頂，兩根實體分數柱拉開落差：44.9% 衝上 69.4%（+24.5 百分點）")

        # 拍 04：實體 token 縮水柱 + 鈔票變薄（絕非純文字框）
        self.remove(base_s1, bar_w, bar_b, l_w, l_b, n_w, n_b, arr_up, dlt)
        tok_pair = _bar_pair("每題總 token", 2.35, 0.68, "945k → 264k", C_BASH, S1 + np.array([-3.0, -1.15, 0]), base_w=0.82)
        c_old = _cash_stack(S1 + np.array([1.7, -0.55, 0]), n=4, color=C_GRAY, lbl="$1.20")
        c_new = _cash_stack(S1 + np.array([4.3, -0.55, 0]), n=1, color=GOLD, lbl="$0.37")
        arr_c = Arrow(c_old.get_right() + RIGHT * .18, c_new.get_left() + LEFT * .18, color=GOLD, stroke_width=4.5)
        c_lbl = T("每題帳單砍七成", .038, GOLD).move_to(S1 + np.array([3.0, -1.45, 0]))
        self.add(tok_pair, c_old, c_new, arr_c, c_lbl)
        self.beat("h4-省錢視覺化", "左邊 token 柱瞬間縮水（945k→264k），右邊四疊鈔票砍成一薄疊（$1.20→$0.37）")

        # 拍 05：錘錘問號（乾淨回到雙主角＋錘錘）
        self.remove(hdr, tok_pair, c_old, c_new, arr_c, c_lbl)
        self.add(wall_d, term)
        pl1 = Plumb(0.56, top_y=S1[1] + 4.3).place(S1 + np.array([0.0, 0.25, 0])).set_curled("think")
        self.add(pl1)
        self.beat("h5-錘錘問號", "錘錘從上方垂下來捲成問號，眼睛盯著右側發光的 Bash 終端機")

        # ================= sc02 五種介面受控對決（物理化，無投影片框） =================
        self.remove(wall_d, term, pl1)
        # 拍 06：中央 AI 晶片插槽 + 鎖頭，左右插上小窗 vs 小管（文字留足內距）
        brain = RoundedRectangle(corner_radius=.22, width=2.85, height=1.55)\
            .set_fill(GOLD, .16).set_stroke(GOLD, 3.2).move_to(S1 + np.array([0, 0.55, 0]))
        br_t = B("同模型晶片\nOpus / GPT", .038, GOLD).move_to(brain)
        br_g = VGroup(brain, br_t)
        br_g.overlap_ok = True
        lk_top = VGroup(_padlock(S1 + np.array([-2.3, 2.35, 0]), s=0.55, color=C_GRAY),
                        T("固定模型・同任務・同基礎 prompt", .038, INK).move_to(S1 + np.array([0.7, 2.35, 0])))
        cw2 = char_window(S1 + np.array([-4.0, 0.55, 0]), s=0.92, mood="calm")
        cp2 = char_pipe(S1 + np.array([4.0, 0.55, 0]), s=0.92, mood="cool")
        p_l = Arrow(cw2.get_right() + RIGHT * .18, brain.get_left() + LEFT * .18, color=C_TOOL, stroke_width=4)
        p_r = Arrow(cp2.get_left() + LEFT * .18, brain.get_right() + RIGHT * .18, color=C_BASH, stroke_width=4)
        t_l = T("Tool-only：一次叫一個函式", .038, C_TOOL).next_to(cw2, DOWN, buff=.35)
        t_r = T("Bash：自己寫指令", .038, C_BASH).next_to(cp2, DOWN, buff=.35)
        self.add(lk_top, br_g, cw2, cp2, p_l, p_r, t_l, t_r)
        self.beat("i2-大腦換插槽", "上方鎖住同模型同任務，中央 AI 大腦左右分別插上小窗（Tool-only）與小管（Bash）")

        # 拍 07：五條實體水平軌道 + 兩個考場題量比例條
        self.remove(lk_top, br_g, cw2, cp2, p_l, p_r, t_l, t_r)
        rails = VGroup()
        r_specs = [
            ("Tool-only", C_TOOL, False),
            ("Bash", C_BASH, False),
            ("Bash+Tool", C_GRAY, False),
            ("Bash+Synthesis", C_GRAY, True),
            ("PTC（Python 叫工具）", C_PTC, True),
        ]
        for i, (nm, col, extra) in enumerate(r_specs):
            yy = S1[1] + 2.30 - i * 0.65
            ln = Line(np.array([S1[0] - 5.5, yy, 0]), np.array([S1[0] - 1.0, yy, 0])).set_stroke(col, 4.5)
            ln.nocheck = True
            ball = Dot(np.array([S1[0] - 1.4, yy, 0]), radius=.13, color=col)
            txt = T(nm, .038, col).move_to(np.array([S1[0] - 3.6, yy + 0.24, 0]))
            tag = T("+專屬 prompt", .038, GOLD).next_to(ball, RIGHT, buff=.22) if extra else VGroup()
            rg = VGroup(ln, ball, txt, tag)
            rg.overlap_ok = True
            rails.add(rg)
        # 右側兩個考場題目量比例條
        bm_hdr = B("兩個考場", .042, INK).move_to(S1 + np.array([3.6, 2.35, 0]))
        bm1 = Rectangle(width=1.45, height=0.58).set_fill(C_BASE, .75).set_stroke(C_BASE, 2)\
            .move_to(S1 + np.array([2.2, 1.45, 0]))
        bm1_t = T("TheAgentCompany\n174 題", .038, C_BASE).next_to(bm1, DOWN, buff=.18).align_to(bm1, LEFT)
        bm2 = Rectangle(width=3.85, height=0.58).set_fill(C_BASH, .75).set_stroke(C_BASH, 2)\
            .move_to(S1 + np.array([3.4, -0.55, 0]))
        bm2_t = T("APEX-Agents｜480 題", .038, C_BASH).next_to(bm2, DOWN, buff=.18).align_to(bm2, LEFT)
        self.add(rails, bm_hdr, bm1, bm1_t, bm2, bm2_t)
        self.beat("i4-五軌道雙考場", "左邊五條實體介面軌道（後兩條標示專屬 prompt），右邊兩根比例條呈現 174 題 vs 480 題")

        # 拍 08：四組同向箭頭 + 管線串三步 vs 重複進度條（完全告別 2×2 純文字框）
        self.remove(rails, bm_hdr, bm1, bm1_t, bm2, bm2_t)
        # 上半：四組同向贏（4 支清楚可見的綠色向上箭頭 + 4 支青綠向下箭頭，最小長度 ≥ 1.05）
        up_g = VGroup()
        for i, h in enumerate([1.05, 1.30, 1.55, 1.80]):
            a = Arrow(S1 + np.array([-4.8 + i * 0.90, 0.72, 0]),
                      S1 + np.array([-4.8 + i * 0.90, 0.72 + h, 0]), color=GOOD, stroke_width=5, buff=0)
            up_g.add(a)
        up_t = B("四組全贏：+4.8 ~ +24.5 百分點", .040, GOOD).move_to(S1 + np.array([-3.3, 0.35, 0]))

        dn_g = VGroup()
        for i, h in enumerate([1.05, 1.30, 1.55, 1.80]):
            a = Arrow(S1 + np.array([1.7 + i * 0.90, 2.52, 0]),
                      S1 + np.array([1.7 + i * 0.90, 2.52 - h, 0]), color=C_BASH, stroke_width=5, buff=0)
            dn_g.add(a)
        dn_t = B("四組全省：token −19% ~ −72%", .040, C_BASH).move_to(S1 + np.array([3.2, 0.35, 0]))

        # 下半：左邊一條 pipe 串三個節點；右邊重複呼叫進度條 16.2% → 0.3%
        nodes = VGroup(*[Circle(radius=.26).set_fill(C_BASH, .35).set_stroke(C_BASH, 3) for _ in range(3)])\
            .arrange(RIGHT, buff=.95).move_to(S1 + np.array([-3.2, -0.75, 0]))
        p12 = Line(nodes[0].get_right(), nodes[1].get_left()).set_stroke(C_BASH, 5)
        p23 = Line(nodes[1].get_right(), nodes[2].get_left()).set_stroke(C_BASH, 5)
        pipe_g = VGroup(nodes, p12, p23)
        pipe_g.overlap_ok = True
        pipe_l = T("94%+ 組合式呼叫（一次串多步）", .038, INK).next_to(nodes, DOWN, buff=.24)

        dup_bg = Rectangle(width=3.6, height=.30).set_fill(BAD, .75).set_stroke(BAD, 2)\
            .move_to(S1 + np.array([3.2, -0.45, 0]))
        dup_sm = Rectangle(width=0.16, height=.30).set_fill(C_BASH, .95).set_stroke(C_BASH, 2)\
            .move_to(np.array([dup_bg.get_left()[0] + 0.08, S1[1] - 0.90, 0]))
        dup_l = T("重複呼叫：16.2% → 0.3%", .038, GOLD).move_to(S1 + np.array([3.2, -1.52, 0]))
        self.add(up_g, up_t, dn_g, dn_t, pipe_g, pipe_l, dup_bg, dup_sm, dup_l)
        self.beat("i6-四組同向與管線", "上半四組全向上贏分、向下省 token；下半左演管線一次串三步、右演重複呼叫驟降條")

        self.remove(up_g, up_t, dn_g, dn_t, pipe_g, pipe_l, dup_bg, dup_sm, dup_l)
        self.add(build_s1())

        # ================= sc03 500 筆資料車間（實體灰磚洪流 vs 門外三篩網） =================
        src_bricks = _gray_bricks(S2 + np.array([-3.6, 0.85, 0]), rows=6, cols=9, cw=0.22, ch=0.16)
        src_lbl = T("GitLab：500 筆 open issue", .040, INK).next_to(src_bricks, DOWN, buff=.30)
        gc_s2 = gold_cards(S2 + np.array([3.0, 0.85, 0]), s=1.35)
        gc_lbl = T("目標：20 筆 bug 標題", .042, GOLD).next_to(gc_s2, DOWN, buff=.35)
        arr_find = Arrow(src_bricks.get_right() + RIGHT * .35, gc_s2.get_left() + LEFT * .35, color=GOLD, stroke_width=4.5)
        self.add(src_bricks, src_lbl, gc_s2, gc_lbl, arr_find)
        self.beat("w1-500找20", "S2 左側密集 500 筆灰磚陣，右側閃出主角 20 張金色 bug 標題卡", V2)

        self.remove(src_bricks, src_lbl, gc_s2, gc_lbl, arr_find)
        top_y = S2[1] + 1.15
        top_hdr = tag_pill("Tool-only：500 × 200 ＝ 100,000 token 全塞進腦", BAD, 0.16, 0.038, BAD).move_to(S2 + np.array([0, 2.48, 0]))
        br_l = _gray_bricks(np.array([S2[0] - 4.4, top_y, 0]), rows=5, cols=7)
        room_box = RoundedRectangle(corner_radius=.18, width=3.4, height=1.55)\
            .set_fill(BAD, .22).set_stroke(BAD, 3.5).move_to(np.array([S2[0] + 3.8, top_y, 0]))
        br_in = _gray_bricks(room_box.get_center() + DOWN * .15, rows=4, cols=8, cw=0.24, ch=0.14, color=BAD, op=0.55)
        rm_t = B("Context 爆倉", .040, INK).move_to(room_box.get_top() + DOWN * .28)
        rm_g = VGroup(room_box, br_in, rm_t)
        rm_g.overlap_ok = True
        arr_t = Arrow(br_l.get_right() + RIGHT * .25, room_box.get_left() + LEFT * .25, color=BAD, stroke_width=7)
        cw_sw = char_window(np.array([S2[0] - 0.3, top_y - 1.75, 0]), s=0.85, mood="sweat")
        self.add(top_hdr, br_l, rm_g, arr_t, cw_sw)
        self.beat("w2-灰磚塞爆腦", "上路 500 筆密集灰磚直接衝進 Context 房塞到撐紅爆倉，小窗冒汗")

        # 拍 11：下路三道實體斜網紋篩網攔下 480 灰磚掉落，20 顆金色亮片輕盈進房
        self.remove(cw_sw)
        bot_y = S2[1] - 0.85
        br_b = _gray_bricks(np.array([S2[0] - 4.4, bot_y, 0]), rows=5, cols=7)
        sieves = VGroup(*[_sieve(np.array([S2[0] - 1.5 + i * 1.35, bot_y, 0]), fn) for i, fn in enumerate(["curl", "jq", "grep"])])
        drop_lbl = T("480 筆雜訊擋在門外", .038, C_BASH).next_to(sieves, UP, buff=.22)
        room_ok = RoundedRectangle(corner_radius=.18, width=3.4, height=1.35)\
            .set_fill(GOLD, .16).set_stroke(GOLD, 3.2).move_to(np.array([S2[0] + 3.8, bot_y, 0]))
        gc_in = gold_cards(room_ok.get_center() + LEFT * .75, s=0.72, with_label=False)
        ok_t = B("20 筆\n400 tok", .038, GOLD).move_to(room_ok.get_center() + RIGHT * .68)
        ok_g = VGroup(room_ok, gc_in, ok_t)
        ok_g.overlap_ok = True
        arr_b = Arrow(sieves.get_right() + RIGHT * .18, room_ok.get_left() + LEFT * .18, color=GOLD, stroke_width=4.5)
        self.add(br_b, sieves, drop_lbl, ok_g, arr_b)
        self.beat("w4-門外三篩網", "下路三道實體網紋篩網 curl | jq | grep 攔下 480 筆灰磚，只放 20 筆金色小卡進乾淨房間")

        # 拍 12：上路清空 → 錘錘在右側空曠處拉直成「！」發光，左側實體 Python 過濾盒（吃灰磚吐金卡）
        self.remove(top_hdr, br_l, rm_g, arr_t)
        pl2 = Plumb(0.54, top_y=S2[1] + 4.3).place(S2 + np.array([4.3, 1.35, 0])).set_mood("wow")
        py_box = RoundedRectangle(corner_radius=.16, width=4.2, height=1.55)\
            .set_fill(C_PTC, .16).set_stroke(C_PTC, 3).move_to(S2 + np.array([-2.2, 1.45, 0]))
        py_in = _gray_bricks(py_box.get_left() + RIGHT * 1.05, rows=3, cols=4, cw=0.18, ch=0.14)
        py_t = B("PTC\nPython 盒", .038, C_PTC).move_to(py_box.get_right() + LEFT * 1.1)
        py_gc = gold_cards(py_box.get_right() + RIGHT * 1.25, s=0.72, with_label=False)
        py_arr = Arrow(py_box.get_right() + RIGHT * .08, py_gc.get_left() + LEFT * .08, color=GOLD, stroke_width=4)
        py_g = VGroup(py_box, py_in, py_t, py_arr, py_gc)
        py_g.overlap_ok = True
        self.add(pl2, py_g)
        self.beat("w6-錘錘驚嘆與PTC", "上路清空，錘錘在右側拉直成驚嘆號；左側實體 PTC Python 過濾盒留灰磚、吐 20 金卡")

        self.remove(br_b, sieves, drop_lbl, ok_g, arr_b, pl2, py_g)
        self.add(build_s2())

        # ================= sc04 帳單放大機 =================
        st_hdr = tag_pill("無狀態：每輪整份重讀｜成本 ＝ 大小 × 剩餘輪數", GOLD, 0.14, 0.038, GOLD).move_to(S3 + np.array([0, 2.45, 0]))
        cond = T("假設：起始 5,000 token｜第 1 輪 → 第 9 輪（累積重讀量）", .038, C_GRAY).move_to(S3 + np.array([0, 1.80, 0]))
        s3_base = build_s3()
        # 把 945,000 移到紅梯右側最高階正上方，騰出紅梯左上大片空白給快取吊牌！
        s3_base[1].move_to(S3 + np.array([-1.8, 1.15, 0]))
        gc_s3 = gold_cards(S3 + np.array([2.9, 0.05, 0]), s=0.68, with_label=False)
        self.add(st_hdr, cond, s3_base, gc_s3)
        self.beat("b4-九輪19倍", "S3 帳單放大機：左 9 層紅色巨梯 945,000 vs 右青綠細梯 48,600（金色小卡在頂端），差 19 倍", V3)

        # 拍 14：掛在紅梯左上方完全空白處的打折吊牌（絕不壓到 945,000 與紅梯！）
        tag_box = _box_text("快取：單價打折\n體積不變", 2.9, 0.95, C_BASE, 0.22, 0.038, C_BASE, S3 + np.array([-4.7, 0.72, 0]))
        str_ln = Line(tag_box.get_right(), S3 + np.array([-2.3, 0.15, 0])).set_stroke(C_BASE, 2.5)
        str_ln.nocheck = True
        self.add(tag_box, str_ln)
        self.beat("b5-快取吊牌", "紅梯左上空白處掛上橘色「快取打折吊牌」，徹底避開數字，呈現單價打折但紅梯體積不變")

        # 拍 15：三組真實前後對比長條圖（標題順序與柱子一致 Tool-only → PTC + 雙色圖例）
        self.remove(st_hdr, cond, s3_base, gc_s3, tag_box, str_ln)
        ptc_h = tag_pill("Tool-only → PTC（TheAgentCompany：平均 2.0 呼叫／次）", C_PTC, 0.16, 0.038, C_PTC).move_to(S3 + np.array([0, 2.48, 0]))
        leg_g = VGroup(
            Rectangle(width=.28, height=.28).set_fill(C_GRAY, .65).set_stroke(C_GRAY, 1.5),
            T("Tool-only", .038, C_GRAY),
            Rectangle(width=.28, height=.28).set_fill(C_BASH, .85).set_stroke(C_BASH, 1.5),
            T("PTC", .038, C_BASH),
        ).arrange(RIGHT, buff=.22).move_to(S3 + np.array([3.6, 1.85, 0]))
        leg_g.overlap_ok = True
        p_unc = _bar_pair("未快取輸入", 1.85, 0.60, "−97.6k", C_BASH, S3 + np.array([-3.8, -0.55, 0]))
        p_cac = _bar_pair("快取讀取", 1.75, 0.66, "−86.8k", C_BASH, S3 + np.array([0.0, -0.55, 0]))
        p_out = _bar_pair("模型輸出", 1.10, 1.13, "+0.2k（持平）", C_GRAY, S3 + np.array([3.8, -0.55, 0]))
        rule_t = B("原則：大資料只用一小塊 → 留腦外", .042, GOLD).move_to(S3 + np.array([0, -1.55, 0]))
        self.add(ptc_h, leg_g, p_unc, p_cac, p_out, rule_t)
        self.beat("b6-PTC三對比長條", "三組前後對比長條圖（附雙色圖例）演出未快取與快取讀取大減、模型輸出持平；底部聚焦原則")

        self.remove(ptc_h, leg_g, p_unc, p_cac, p_out, rule_t)
        self.add(build_s3())

        # ================= sc05 加掛工具與 ±2kg 體重計（S4） =================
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
        # 右側改畫：264k → 569k 暴衝長條 + 7/8 格變貴矩陣
        t_bar = _bar_pair("Opus-4.8 (TAC)", 0.95, 2.05, "264k → 569k", BAD, S4 + np.array([3.6, -0.35, 0]), base_w=0.68)
        cells8 = VGroup()
        for idx in range(8):
            r, col_i = divmod(idx, 4)
            sq = RoundedRectangle(corner_radius=.04, width=.32, height=.24)\
                .set_fill(BAD if idx < 7 else C_BASH, .85).set_stroke(BG, 1)\
                .move_to(S4 + np.array([2.95 + col_i * 0.42, -1.35 - r * 0.30, 0]))
            cells8.add(sq)
        cells8.overlap_ok = True
        c8_t = T("7/8 組變貴", .038, BAD).next_to(cells8, RIGHT, buff=.22)
        self.add(z_line, z_lbl, cis, t_bar, cells8, c8_t)
        self.beat("s2-誤差棒與暴衝條", "左四條誤差棒跨過 0 線；右邊 264k 翻倍暴衝 569k 長條＋8 格矩陣亮 7 格紅", V4)

        # 拍 17：大型 ±2 kg 抖動體重計佔主舞台，秤盤放 +0.5 kg 金色砝碼，右側精簡一句
        self.remove(z_line, z_lbl, cis, t_bar, cells8, c8_t)
        sc_big = s4_scale_prop(S4 + np.array([-1.6, 0.15, 0]), s=1.42)
        wt = RoundedRectangle(corner_radius=.08, width=1.6, height=.58)\
            .set_fill(GOLD, .30).set_stroke(GOLD, 3).next_to(sc_big, UP, buff=.12)
        wt_t = B("+0.5 kg", .038, GOLD).move_to(wt)
        wt_g = VGroup(wt, wt_t)
        wt_g.overlap_ok = True
        stat_t = B("跨過 0 ≠ 證明沒差\n只能排除 > 2~3 pp", .042, INK).move_to(S4 + np.array([3.5, 0.35, 0]))
        self.add(sc_big, wt_g, stat_t)
        self.beat("s5-大型體重計", "大型 ±2 kg 抖動體重計放上 +0.5 kg 金色砝碼，指針被紅區淹沒；右側只留精簡結論")

        # ================= sc06 PTC 圍欄對決（S4） =================
        self.remove(sc_big, wt_g, stat_t)
        ptc_top = tag_pill("Opus-4.8（TheAgentCompany）｜Tool-only → PTC：945k → 406k", C_PTC, 0.16, 0.038, C_PTC).move_to(S4 + np.array([0, 2.50, 0]))
        fence_big = DashedVMobject(
            RoundedRectangle(corner_radius=.22, width=4.5, height=2.55).set_stroke(C_PTC, 3.8), num_dashes=32
        ).move_to(S4 + np.array([-3.3, 0.40, 0]))
        ptc_core = _box_text("PTC", 1.5, 0.72, C_PTC, 0.25, 0.042, C_PTC, fence_big.get_center() + DOWN * .45)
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
        fg_b = VGroup(fence_big, ptc_core, f_btns, hit_ln, hit_x)
        fg_b.overlap_ok = True

        # 圍欄外：小管直連 檔案・網路・指令 三個實體節點
        cp_s4 = char_pipe(S4 + np.array([1.2, 0.40, 0]), s=0.82, mood="cool")
        targets = VGroup(
            _box_text("檔案", 1.55, 0.60, C_BASH, 0.18, 0.038, C_BASH, S4 + np.array([4.3, 1.35, 0])),
            _box_text("網路", 1.55, 0.60, C_BASH, 0.18, 0.038, C_BASH, S4 + np.array([4.3, 0.40, 0])),
            _box_text("指令", 1.55, 0.60, C_BASH, 0.18, 0.038, C_BASH, S4 + np.array([4.3, -0.55, 0])),
        )
        rays = VGroup(*[Line(cp_s4.get_right() + RIGHT * .1, t.get_left() + LEFT * .1).set_stroke(C_BASH, 3.5) for t in targets])
        rays.nocheck = True
        key_d = B("關鍵差別：手伸得到哪（觸及範圍）", .040, GOLD).move_to(S4 + np.array([0, -1.45, 0]))
        self.add(ptc_top, fg_b, cp_s4, targets, rays, key_d)
        self.beat("p3-圍欄伸手事件", "PTC 鎖在紫色圍欄內（f1/f2/f3 固定函式）伸手撞牆打叉；圍欄外小管直連檔案、網路、指令")

        # 拍 19：清空上方舊數字，只聚焦兩條放大後的呼叫成功率進度條（65.2% vs ~92%）
        self.remove(ptc_top, fg_b, cp_s4, targets, rays, key_d)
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
        bars_s = VGroup(bg1, fg1, l1, v1, bg2, fg2, l2, v2)
        bars_s.overlap_ok = True
        self.add(succ_hdr, bars_s)
        self.beat("p4-成功率進度條", "收掉多餘數據，單純聚焦兩條大型進度條：PTC 成功率 65.2% vs 其他介面 ~92%")

        self.remove(succ_hdr, bars_s)
        self.add(build_s4())

        # ================= sc07 基準線偵探室（S5） =================
        # 拍 20：拿掉「自製／原有」保留反轉懸念！
        wait_t = tag_pill("先等等！同樣是 Bash vs Tool-only，為什麼差距差 4 倍？", GOLD, 0.18, 0.038, GOLD).move_to(S5 + np.array([0, 2.45, 0]))
        b1_q = Rectangle(width=6.0, height=.60).set_fill(C_BASE, .75).set_stroke(C_BASE, 2).move_to(S5 + np.array([-.9, 1.25, 0]))
        b1_qt = T("TheAgentCompany", .040, INK).next_to(b1_q, UP, buff=.16).align_to(b1_q, LEFT)
        b1_qn = num("+24.6 pp", .050, C_BASE).next_to(b1_q, RIGHT, buff=.3)
        b2_q = Rectangle(width=1.55, height=.60).set_fill(C_BASH, .85).set_stroke(C_BASH, 2)\
            .move_to(np.array([b1_q.get_left()[0] + .775, S5[1] - .05, 0]))
        b2_qt = T("APEX-Agents", .040, INK).next_to(b2_q, UP, buff=.16).align_to(b2_q, LEFT)
        b2_qn = num("+6.2 pp", .050, C_BASH).next_to(b2_q, RIGHT, buff=.3)
        x4 = B("差 4 倍", .054, BAD).move_to(S5 + np.array([4.3, -0.05, 0]))
        pA = Rectangle(width=2.3, height=.65).set_fill(C_BASH, .6).set_stroke(C_BASH, 2)
        pB = Rectangle(width=3.5, height=.65).set_fill(C_BASE, .7).set_stroke(C_BASE, 2)
        pN = Rectangle(width=1.4, height=.65).set_fill(C_GRAY, .55).set_stroke(C_GRAY, 2)
        blks = VGroup(pA, pB, pN).arrange(RIGHT, buff=.16).move_to(S5 + np.array([1.0, -1.35, 0]))
        bg_q = VGroup(blks, T("A 功勞", .038, INK).move_to(pA), T("B 做多弱？", .038, INK).move_to(pB), T("雜訊", .038, INK).move_to(pN))
        bg_q.overlap_ok = True
        eq_q = T("觀察差距 ＝", .040, GOLD).next_to(blks, LEFT, buff=.28)
        s5_q = VGroup(wait_t, b1_q, b1_qt, b1_qn, b2_q, b2_qt, b2_qn, x4, bg_q, eq_q)
        self.add(s5_q)
        self.beat("d2-差距差四倍", "S5 偵探室反轉（保留懸念）：+24.6 pp vs +6.2 pp 差 4 倍；下方拆解成三塊積木", V5)

        # 拍 21（全新特寫構圖，絕不與拍 20 重複！）：左「B 做多弱？」積木放大蓋紅印章 vs 右 144 格反輸矩陣
        self.remove(s5_q)
        big_B = RoundedRectangle(corner_radius=.18, width=5.2, height=2.6)\
            .set_fill(C_BASE, .22).set_stroke(C_BASE, 3.2).move_to(S5 + np.array([-3.0, 0.45, 0]))
        big_Bt = B("TheAgentCompany 基準線", .038, C_BASE).move_to(big_B.get_top() + DOWN * .45)
        stamp = _box_text("60 工具＝論文作者自製", 4.3, 0.88, BAD, 0.28, 0.040, BAD, big_B.get_center() + DOWN * .25)
        left_rev = VGroup(big_B, big_Bt, stamp)
        left_rev.overlap_ok = True

        r_hdr = B("APEX-Agents（原有 20 工具）", .038, C_BASH).move_to(S5 + np.array([3.2, 1.85, 0]))
        dots_144 = _gray_bricks(S5 + np.array([3.2, 0.35, 0]), rows=6, cols=10, cw=0.24, ch=0.18, gap=0.06, color=BAD, op=0.82)
        d144_t = B("144 個配對 Bash 反而輸", .040, BAD).next_to(dots_144, DOWN, buff=.28)
        self.add(left_rev, r_hdr, dots_144, d144_t)
        self.beat("d5-自製與144反輸", "全新特寫揭曉：左邊 60 工具基準線蓋上「作者自製」紅印章，右邊展開 144 格 Bash 反輸紅陣")

        # 拍 22：偷看評分腳本小劇（小管伸手翻資料夾 → 紅鎖頭剪斷連線）+ 實體放大鏡照三問
        self.remove(left_rev, r_hdr, dots_144, d144_t)
        cp_ch = char_pipe(S5 + np.array([-4.0, 1.45, 0]), s=0.95, mood="cheeky")
        folder = _box_text("評分腳本\n同事檔案", 2.4, 1.15, C_BASE, 0.20, 0.038, C_BASE, S5 + np.array([3.2, 1.45, 0]))
        peek_ln = DashedLine(cp_ch.get_right() + RIGHT * .15, folder.get_left() + LEFT * .15).set_stroke(BAD, 4)
        peek_ln.nocheck = True
        lock_mid = _padlock(S5 + np.array([-0.4, 1.45, 0]), s=0.95, color=BAD)
        lock_t = T("封鎖 repo 存取 ＋ 加密檔案", .038, BAD).next_to(lock_mid, UP, buff=.22)

        q_cards = VGroup(
            _box_text("1. 誰做的？", 3.1, 0.88, GOLD, 0.16, 0.04, GOLD),
            _box_text("2. 同等力氣？", 3.3, 0.88, GOLD, 0.16, 0.04, GOLD),
            _box_text("3. 交叉驗證？", 3.3, 0.88, GOLD, 0.16, 0.04, GOLD),
        ).arrange(RIGHT, buff=.45).move_to(S5 + np.array([0.55, -0.95, 0]))
        mag = _magnifier(S5 + np.array([-5.55, -0.95, 0]), s=0.80, color=GOLD)
        dir_t = T("方向可信，幅度別直接搬", .040, C_BASH).next_to(q_cards, UP, buff=.26)
        self.add(cp_ch, folder, peek_ln, lock_mid, lock_t, mag, dir_t, q_cards)
        self.beat("d7-偷看上鎖小劇", "小劇：調皮小管伸手翻評分腳本被紅鎖頭當場攔截；下方金色放大鏡掃過看論文三問")

        self.remove(cp_ch, folder, peek_ln, lock_mid, lock_t, mag, dir_t, q_cards)
        self.add(build_s5())

        # ================= sc08 決策指南針與安全邊界（S6） =================
        # 拍 23（升級為實體閘門＋醒目「是／否」分支徽章！）
        s6_base = build_s6()
        unmeas = tag_pill("未量測：權限・稽核・隔離成本（不在分數裡）", C_GRAY, 0.16, 0.038, INK).move_to(S6 + np.array([0, 2.42, 0]))
        y1 = tag_pill("是", C_PTC, 0.30, 0.038, INK).move_to(S6 + np.array([-4.45, 0.08, 0]))
        n1 = tag_pill("否", C_GRAY, 0.30, 0.038, INK).move_to(S6 + np.array([-0.85, 1.55, 0]))
        y2 = tag_pill("是", C_BASH, 0.30, 0.038, INK).move_to(S6 + np.array([0.45, 0.08, 0]))
        n2 = tag_pill("否", C_TOOL, 0.30, 0.038, INK).move_to(S6 + np.array([4.05, 0.08, 0]))
        self.add(s6_base, unmeas, y1, n1, y2, n2)
        self.beat("g2-兩道決策閘門", "S6 兩道實體安全閘門（標清「是／否」分流）：合規限目錄→PTC、能隔離→Bash、否則整理輸出 Tool", V6)

        # 拍 24：特寫演出 curl 繞過 Typed Tool 限制牆 → 沙盒隔離牆攔截
        self.remove(s6_base, unmeas, y1, n1, y2, n2)
        warn_hdr = tag_pill("有 exec / shell 就能用 curl 繞過工具限制", BAD, 0.20, 0.038, BAD).move_to(S6 + np.array([0, 2.45, 0]))
        cp_s6 = char_pipe(S6 + np.array([-4.2, -0.10, 0]), s=0.92, mood="cheeky")
        wall_lim = Rectangle(width=0.45, height=1.95).set_fill(C_TOOL, .35).set_stroke(C_TOOL, 3)\
            .move_to(S6 + np.array([-0.8, -0.25, 0]))
        wl_t = T("工具限制牆", .038, C_TOOL).next_to(wall_lim, DOWN, buff=.18)
        db_box = _box_text("外部系統\n與資料庫", 2.4, 1.35, C_GRAY, 0.22, 0.038, INK, S6 + np.array([3.6, -0.10, 0]))
        # 紅色 curl 虛線從限制牆上方高高繞過去！
        curl_arc = CurvedArrow(cp_s6.get_top() + UP * .08, db_box.get_top() + UP * .08, angle=-0.55, color=BAD, stroke_width=5)
        curl_arc.nocheck = True
        curl_t = B("curl 直接繞道！", .040, BAD).move_to(S6 + np.array([-0.3, 1.35, 0]))
        # 隔離外框
        iso_box = DashedVMobject(RoundedRectangle(corner_radius=.22, width=3.2, height=2.3).set_stroke(GOOD, 3.5), num_dashes=26)\
            .move_to(cp_s6.get_center())
        iso_box.nocheck = True
        iso_t = B("安全靠：隔離環境 ＋ 憑證切分", .040, GOOD).move_to(S6 + np.array([3.3, -1.65, 0]))
        self.add(warn_hdr, cp_s6, iso_box, wall_lim, wl_t, db_box, curl_arc, curl_t, iso_t)
        self.beat("g5-curl繞道與隔離", "特寫：小管射出紅色 curl 弧線從「工具限制牆」上方繞過連到資料庫，外層套上綠色沙盒隔離框")

        self.remove(warn_hdr, cp_s6, iso_box, wall_lim, wl_t, db_box, curl_arc, curl_t, iso_t)
        self.add(build_s6())

        # ================= sc09 全景三點回顧 =================
        for m in self.mobjects:
            for x in m.get_family():
                if isinstance(x, Text) and getattr(x, "_frac", 1) < .1:
                    x.set_opacity(0)
        self.beat("r1-全景", "拉到全景（寬 56），小字收掉，六站 AI 工具工廠完整呈現", (PANO_C, PANO_W))

        b_s2 = SurroundingRectangle(RoundedRectangle(width=13.2, height=6.4).move_to(S2), color=GOLD, buff=.35).set_stroke(GOLD, 6)
        b_s2.nocheck = True
        l_r1 = B("1. 資料留腦外", .18, GOLD).move_to(S2 + UP * 4.7)
        self.add(b_s2, l_r1)
        self.beat("r2-第一點", "金色框框住 S2 門外濾網：1. 資料留腦外")

        b_s5 = SurroundingRectangle(RoundedRectangle(width=13.2, height=6.4).move_to(S5), color=GOLD, buff=.35).set_stroke(GOLD, 6)
        b_s5.nocheck = True
        l_r2 = B("2. 先問基準線", .18, GOLD).move_to(S5 + DOWN * 4.7)
        self.add(b_s5, l_r2)
        self.beat("r3-第二點", "金色框框住 S5 偵探室：2. 先問基準線")

        b_s6 = SurroundingRectangle(RoundedRectangle(width=13.2, height=6.4).move_to(S6), color=GOLD, buff=.35).set_stroke(GOLD, 6)
        b_s6.nocheck = True
        l_r3 = B("3. 合規 PTC・隔離 Bash", .16, GOLD).move_to(S6 + DOWN * 4.7)
        self.add(b_s6, l_r3)
        self.beat("r4-第三點", "金色框框住 S6 決策閘門：3. 合規 PTC・隔離 Bash")

        # 拍 29：全景稍左移騰出右側空間，錘錘完全不壓 S4
        pl_end = Plumb(1.5, top_y=PANO_C[1] + 17.5).place(np.array([25.2, -0.5, 0])).set_mood("happy")
        self.add(pl_end)
        self.beat("r5-錘錘收尾", "錘錘從最右側留白處跳出來，身體往下指說明欄方向", (PANO_C + RIGHT * 1.2, 58.0))
