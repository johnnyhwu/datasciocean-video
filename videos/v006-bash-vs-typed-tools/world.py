"""v006 Is Bash All You Need?：大圖元件（AI 工具工廠地圖）。設計在 design.md。

世界座標：2 列 × 3 站，站距 17 × 10，每站內容收在 ±6.2 × [-2.0, +3.3] 以內（寬 14 鏡頭絕不壓進字幕區）
  S1 工具競技場 (-17, 5)   → S2 500 筆資料車間 (0, 5)  → S3 帳單放大機 (17, 5)
  S6 決策指南針 (-17,-5)   ← S5 基準線偵探室 (0,-5)     ← S4 體重計與圍欄 (17,-5)
"""
from kit import *  # noqa: F401,F403

SINE = rate_functions.ease_in_out_sine
POP = rate_functions.ease_out_back
INK = TXT_STRONG
label = T
num = M

# 概念色（對應 style.json concept_pool）
C_TOOL = S["concept_pool"][1]   # 天藍 #7EC8F2：Typed Tools / Tool-only
C_BASH = S["concept_pool"][5]   # 青綠 #5FE0C8：Bash
C_PTC = S["concept_pool"][2]    # 淺紫 #C9A7FF：PTC
C_BASE = S["concept_pool"][0]   # 暖橘 #FF9F5A：基準線拆解（B 被做得多弱）
C_GRAY = "#8FA3A8"              # 灰：雜訊／未過濾資料

# 6 站中心（世界座標）
S1 = np.array([-17., 5., 0.])
S2 = np.array([0., 5., 0.])
S3 = np.array([17., 5., 0.])
S4 = np.array([17., -5., 0.])
S5 = np.array([0., -5., 0.])
S6 = np.array([-17., -5., 0.])
PANO_C, PANO_W = np.array([0., -1.0, 0.]), 56.0


def shot(st, w=14.0):
    """回傳 (中心, 寬) 給 cam / cam_set。"""
    return (np.array(st, dtype=float), w)


def tag_pill(text, stroke_col, fill_op=0.18, frac=0.038, txt_col=None):
    """圓角膠囊標籤（容器自動 overlap_ok）。"""
    t = T(text, frac, txt_col or stroke_col)
    box = RoundedRectangle(
        corner_radius=0.12, width=t.width + 0.44, height=t.height + 0.26
    ).set_fill(stroke_col, fill_op).set_stroke(stroke_col, 2.2)
    t.move_to(box)
    g = VGroup(box, t)
    g.overlap_ok = True
    return g


def gold_cards(p, s=1.0, with_label=True):
    """主角：20 筆金色 bug 標題小卡疊。"""
    p = np.array(p, dtype=float)
    cards = VGroup()
    for i in range(4):
        c = RoundedRectangle(
            corner_radius=0.07 * s, width=1.15 * s, height=0.68 * s
        ).set_fill(GOLD, 0.24 + i * 0.08).set_stroke(GOLD, 2.4).move_to(
            p + np.array([i * 0.07 * s, i * 0.06 * s, 0])
        )
        cards.add(c)
    if with_label:
        lbl = B("20 bug", max(0.038, 0.038 * s), GOLD).move_to(cards[-1])
        cards.add(lbl)
    cards.overlap_ok = True
    return cards


# ---------------- 連接路 ----------------
def road():
    pts = [
        (S1 + RIGHT * 7.3, S2 + LEFT * 7.3),
        (S2 + RIGHT * 7.3, S3 + LEFT * 7.3),
        (S3 + DOWN * 4.2, S4 + UP * 4.2),
        (S4 + LEFT * 7.3, S5 + RIGHT * 7.3),
        (S5 + LEFT * 7.3, S6 + RIGHT * 7.3),
    ]
    g = VGroup()
    for a, b in pts:
        ln = DashedLine(a, b, dash_length=.25, dashed_ratio=.55).set_stroke(LINE, 5)
        d = normalize(b - a)
        tip = Triangle().set_fill(LINE, 1).set_stroke(width=0).scale(.18)
        tip.rotate(np.arctan2(d[1], d[0]) - PI / 2).move_to((a + b) / 2)
        g.add(VGroup(ln, tip))
    g.nocheck = True
    return g


# ---------------- 機制角色 ----------------
def char_window(p, s=1.0, mood="calm"):
    """小窗：60 鈕辦事窗口櫃檯員。mood: calm | sweat"""
    p = np.array(p, dtype=float)
    body = RoundedRectangle(corner_radius=.18 * s, width=1.55 * s, height=1.45 * s)\
        .set_fill(PANEL, 1).set_stroke(C_TOOL, 3.2).move_to(p)
    top = RoundedRectangle(corner_radius=.08 * s, width=1.08 * s, height=.26 * s)\
        .set_fill(C_TOOL, .22).set_stroke(C_TOOL, 2).next_to(body, UP, buff=.05 * s)
    eyes = VGroup(
        Dot(p + np.array([-.30 * s, .20 * s, 0]), radius=.08 * s, color=INK),
        Dot(p + np.array([.30 * s, .20 * s, 0]), radius=.08 * s, color=INK),
    )
    if mood == "sweat":
        mouth = Arc(radius=.16 * s, start_angle=0.15 * PI, angle=0.7 * PI, color=BAD, stroke_width=3)\
            .move_to(p + DOWN * .16 * s)
        drop = Ellipse(width=.12 * s, height=.22 * s).set_fill(C_TOOL, .95).set_stroke(width=0)\
            .move_to(p + np.array([.58 * s, .42 * s, 0]))
        face = VGroup(eyes, mouth, drop)
    else:
        mouth = Line(p + np.array([-.20 * s, -.14 * s, 0]), p + np.array([.20 * s, -.14 * s, 0]))\
            .set_stroke(INK, 3)
        face = VGroup(eyes, mouth)
    btns = VGroup()
    for r in range(2):
        for c in range(3):
            b = RoundedRectangle(corner_radius=.03 * s, width=.22 * s, height=.13 * s)\
                .set_fill(C_TOOL, .45).set_stroke(C_TOOL, 1.2)\
                .move_to(p + np.array([(-.32 + c * .32) * s, (-.42 - r * .20) * s, 0]))
            btns.add(b)
    g = VGroup(body, top, face, btns)
    g.overlap_ok = True
    return g


def char_pipe(p, s=1.0, mood="cool"):
    """小管：Bash 終端機水管工。mood: cool | cheeky"""
    p = np.array(p, dtype=float)
    body = RoundedRectangle(corner_radius=.18 * s, width=1.65 * s, height=1.25 * s)\
        .set_fill(SCREEN, 1).set_stroke(C_BASH, 3.2).move_to(p)
    gt = Line(p + np.array([-.42 * s, .18 * s, 0]), p + np.array([-.18 * s, .03 * s, 0])).set_stroke(C_BASH, 3.8)
    gt2 = Line(p + np.array([-.18 * s, .03 * s, 0]), p + np.array([-.42 * s, -.12 * s, 0])).set_stroke(C_BASH, 3.8)
    cur = Rectangle(width=.30 * s, height=.08 * s).set_fill(GOLD if mood == "cheeky" else C_BASH, 1)\
        .set_stroke(width=0).move_to(p + np.array([.10 * s, -.12 * s, 0]))
    if mood == "cheeky":
        eye = Arc(radius=.12 * s, start_angle=0, angle=PI, color=GOLD, stroke_width=3.5)\
            .move_to(p + np.array([.42 * s, .22 * s, 0]))
        face = VGroup(gt, gt2, cur, eye)
    else:
        dot = Dot(p + np.array([.44 * s, .20 * s, 0]), radius=.08 * s, color=C_BASH)
        face = VGroup(gt, gt2, cur, dot)
    lp = Rectangle(width=.20 * s, height=.30 * s).set_fill(PANEL, 1).set_stroke(C_BASH, 2.2).next_to(body, LEFT, buff=0)
    rp = Rectangle(width=.20 * s, height=.30 * s).set_fill(PANEL, 1).set_stroke(C_BASH, 2.2).next_to(body, RIGHT, buff=0)
    g = VGroup(lp, rp, body, face)
    g.overlap_ok = True
    return g


# ---------------- S1：工具競技場 ----------------
def s1_tool_wall(c=S1, dim=False):
    wall_box = RoundedRectangle(corner_radius=.2, width=4.4, height=2.35)\
        .set_fill(PANEL, .75).set_stroke(C_TOOL, 2.5).move_to(c + np.array([-3.5, 0.55, 0]))
    grid = VGroup()
    for r in range(6):
        for col in range(10):
            cell = RoundedRectangle(corner_radius=.04, width=.30, height=.22)\
                .set_fill(C_TOOL, .35).set_stroke(C_TOOL, 1.1)\
                .move_to(wall_box.get_center() + np.array([(-1.80 + col * .40), (.78 - r * .31), 0]))
            grid.add(cell)
    w_lbl = label("Tool-only（60 工具）", .04, color=C_TOOL).next_to(wall_box, UP, buff=.20)
    g = VGroup(wall_box, grid, w_lbl)
    if dim:
        g.set_opacity(.35)
    g.overlap_ok = True
    return g


def s1_bash_term(c=S1):
    term_box = RoundedRectangle(corner_radius=.22, width=4.2, height=2.35)\
        .set_fill(SCREEN, 1).set_stroke(C_BASH, 3.2).move_to(c + np.array([3.5, 0.55, 0]))
    prompt_txt = B(">_  bash", .068, C_BASH).move_to(term_box.get_center())
    b_lbl = label("Bash（1 個終端機）", .04, color=C_BASH).next_to(term_box, UP, buff=.20)
    g = VGroup(term_box, prompt_txt, b_lbl)
    g.overlap_ok = True
    return g


def build_s1():
    """S1 最終定格（全景用）。"""
    c = S1
    wall = s1_tool_wall(c, dim=True)
    term = s1_bash_term(c)
    w_score = num("44.9%", .062, color=C_TOOL).move_to(c + np.array([-3.5, -1.25, 0]))
    b_score = num("69.4%", .068, color=GOLD).move_to(c + np.array([3.5, -1.25, 0]))
    vs = num("VS", .052, color=MUTED).move_to(c + np.array([0, 0.55, 0]))
    arrow = Arrow(w_score.get_right() + RIGHT * .35, b_score.get_left() + LEFT * .35,
                  color=GOLD, stroke_width=4.5, max_tip_length_to_length_ratio=.12)
    delta = num("+24.5 百分點", .044, color=GOLD).next_to(arrow, UP, buff=.16)
    return VGroup(wall, term, w_score, b_score, vs, arrow, delta)


# ---------------- S2：500 筆資料車間 ----------------
def build_s2():
    """S2 最終定格（全景用）。"""
    c = S2
    top_y = c[1] + 1.55
    src_t = RoundedRectangle(corner_radius=.15, width=2.3, height=1.25)\
        .set_fill(C_GRAY, .35).set_stroke(C_GRAY, 2.5).move_to(np.array([c[0] - 4.7, top_y, 0]))
    src_t_lbl = label("500 筆 issue", .038, color=INK).move_to(src_t)
    room_t = RoundedRectangle(corner_radius=.18, width=3.1, height=1.35)\
        .set_fill(BAD, .18).set_stroke(BAD, 3).move_to(np.array([c[0] + 4.1, top_y, 0]))
    room_t_lbl = label("Context 爆倉\n100,000 tok", .038, color=BAD).move_to(room_t)
    arr_t = Arrow(src_t.get_right() + RIGHT * .2, room_t.get_left() + LEFT * .2, color=BAD, stroke_width=5.5)
    t_tag = label("Tool-only：全進腦", .038, color=C_TOOL).next_to(arr_t, UP, buff=.2)

    bot_y = c[1] - 0.85
    src_b = RoundedRectangle(corner_radius=.15, width=2.3, height=1.25)\
        .set_fill(C_GRAY, .35).set_stroke(C_GRAY, 2.5).move_to(np.array([c[0] - 4.7, bot_y, 0]))
    src_b_lbl = label("500 筆 issue", .038, color=INK).move_to(src_b)

    filters = VGroup()
    for i, fn in enumerate(["curl", "jq", "grep"]):
        fx = c[0] - 1.55 + i * 1.35
        fb = RoundedRectangle(corner_radius=.1, width=1.1, height=1.15)\
            .set_fill(SCREEN, 1).set_stroke(C_BASH, 2.6).move_to(np.array([fx, bot_y, 0]))
        fl = B(fn, .042, C_BASH).move_to(fb)
        fg = VGroup(fb, fl)
        fg.overlap_ok = True
        filters.add(fg)

    gold_pkt = RoundedRectangle(corner_radius=.12, width=3.1, height=1.2)\
        .set_fill(GOLD, .25).set_stroke(GOLD, 3.5).move_to(np.array([c[0] + 4.1, bot_y, 0]))
    gold_lbl = label("20 筆 bug 標題\n400 tok", .038, color=GOLD).move_to(gold_pkt)
    arr_b = Arrow(filters.get_right() + RIGHT * .18, gold_pkt.get_left() + LEFT * .18, color=GOLD, stroke_width=4.5)
    b_tag = label("Bash pipe：門外篩完", .038, color=C_BASH).next_to(filters, UP, buff=.22)

    g_top = VGroup(src_t, src_t_lbl)
    g_top.overlap_ok = True
    g_rm = VGroup(room_t, room_t_lbl)
    g_rm.overlap_ok = True
    g_bot = VGroup(src_b, src_b_lbl)
    g_bot.overlap_ok = True
    g_gp = VGroup(gold_pkt, gold_lbl)
    g_gp.overlap_ok = True
    return VGroup(g_top, g_rm, arr_t, t_tag, g_bot, filters, g_gp, arr_b, b_tag)


# ---------------- S3：帳單放大機 ----------------
def build_s3():
    """S3 最終定格（全景用）。"""
    c = S3
    base_y = c[1] - 1.65
    red_bars = VGroup()
    for i in range(9):
        h = 2.35 * (i + 1) / 9.0
        b = Rectangle(width=.40, height=h).set_fill(BAD, .75).set_stroke(BG, 1.5)\
            .move_to(np.array([c[0] - 5.1 + i * .46, base_y + h / 2, 0]))
        red_bars.add(b)
    red_bars.overlap_ok = True
    r_num = num("945,000", .054, color=BAD).next_to(red_bars, UP, buff=.22)
    r_sub = label("Tool-only（9 輪）", .038, color=C_TOOL).next_to(red_bars, DOWN, buff=.22)

    grn_bars = VGroup()
    for i in range(9):
        h = .36 * (i + 1) / 9.0 + .12
        b = Rectangle(width=.40, height=h).set_fill(C_BASH, .85).set_stroke(BG, 1.5)\
            .move_to(np.array([c[0] + 1.0 + i * .46, base_y + h / 2, 0]))
        grn_bars.add(b)
    grn_bars.overlap_ok = True
    g_num = num("48,600", .054, color=C_BASH).next_to(grn_bars, UP, buff=.22)
    g_sub = label("Bash / PTC（9 輪）", .038, color=C_BASH).next_to(grn_bars, DOWN, buff=.22)

    mult = num("19×", .076, color=GOLD).move_to(c + np.array([2.9, 1.05, 0]))
    return VGroup(red_bars, r_num, r_sub, grn_bars, g_num, g_sub, mult)


# ---------------- S4：體重計與圍欄 ----------------
def s4_scale_prop(center, s=1.0):
    """±2 kg 抖動體重計道具。"""
    center = np.array(center, dtype=float)
    body = RoundedRectangle(corner_radius=.22 * s, width=3.5 * s, height=2.25 * s)\
        .set_fill(PANEL, .9).set_stroke(C_GRAY, 2.8).move_to(center)
    arc = Arc(radius=.88 * s, start_angle=.18 * PI, angle=.64 * PI, color=INK, stroke_width=3.2)\
        .move_to(center + DOWN * .08 * s)
    # 抖動區間扇形
    jitter = Sector(radius=.85 * s, start_angle=.35 * PI, angle=.30 * PI)\
        .set_fill(BAD, .22).set_stroke(width=0).move_arc_center_to(center + DOWN * .48 * s)
    needle = Line(center + DOWN * .48 * s, center + UP * .48 * s + RIGHT * .18 * s)\
        .set_stroke(GOLD, 4.5)
    piv = Dot(center + DOWN * .48 * s, radius=.09 * s, color=GOLD)
    t_l = T("-2kg", max(0.038, 0.038 * s), BAD).move_to(center + np.array([-1.15 * s, .25 * s, 0]))
    t_r = T("+2kg", max(0.038, 0.038 * s), BAD).move_to(center + np.array([1.15 * s, .25 * s, 0]))
    g = VGroup(body, jitter, arc, needle, piv, t_l, t_r)
    g.overlap_ok = True
    return g


def build_s4():
    """S4 最終定格（全景用）。"""
    c = S4
    lx = c[0] - 3.3
    sc = s4_scale_prop(np.array([lx, c[1] + .85, 0]), s=.95)
    sc_lbl = label("±2 kg 抖動體重計", .038, color=INK).next_to(sc, UP, buff=.25)
    ci_lbl = label("跨過 0 線 ≠ 沒有差", .038, color=C_GRAY).next_to(sc, DOWN, buff=.28)

    rx = c[0] + 2.9
    fence = DashedVMobject(
        RoundedRectangle(corner_radius=.18, width=2.7, height=2.25).set_stroke(C_PTC, 3),
        num_dashes=24
    ).move_to(np.array([rx - .9, c[1] + .85, 0]))
    ptc_lbl = label("PTC\n圍欄內目錄", .038, color=C_PTC).move_to(fence)
    fg = VGroup(fence, ptc_lbl)
    fg.overlap_ok = True

    bash_out = RoundedRectangle(corner_radius=.14, width=1.8, height=1.35)\
        .set_fill(SCREEN, 1).set_stroke(C_BASH, 3).move_to(np.array([rx + 1.95, c[1] + .85, 0]))
    bo_lbl = label("Bash\n圍欄外", .038, color=C_BASH).move_to(bash_out)
    bg = VGroup(bash_out, bo_lbl)
    bg.overlap_ok = True

    r_sub = label("觸及範圍決定勝負", .038, color=INK).next_to(VGroup(fg, bg), DOWN, buff=.28)
    div = DashedLine(c + UP * 2.5, c + DOWN * 1.6).set_stroke(LINE, 2)
    div.nocheck = True
    return VGroup(sc, sc_lbl, ci_lbl, fg, bg, r_sub, div)


# ---------------- S5：基準線偵探室 ----------------
def build_s5():
    """S5 最終定格（全景用）。"""
    c = S5
    b1 = Rectangle(width=6.0, height=.60).set_fill(C_BASE, .75).set_stroke(C_BASE, 2)\
        .move_to(c + np.array([-.9, 1.25, 0]))
    b1_t = label("TheAgentCompany（自製 60 工具）", .038, color=INK).next_to(b1, UP, buff=.16).align_to(b1, LEFT)
    b1_n = num("+24.6 pp", .050, color=C_BASE).next_to(b1, RIGHT, buff=.3)

    b2 = Rectangle(width=1.55, height=.60).set_fill(C_BASH, .85).set_stroke(C_BASH, 2)\
        .move_to(np.array([b1.get_left()[0] + .775, c[1] - .05, 0]))
    b2_t = label("APEX-Agents（原有 20 工具）", .038, color=INK).next_to(b2, UP, buff=.16).align_to(b2, LEFT)
    b2_n = num("+6.2 pp", .050, color=C_BASH).next_to(b2, RIGHT, buff=.3)

    pA = Rectangle(width=2.3, height=.65).set_fill(C_BASH, .6).set_stroke(C_BASH, 2)
    pB = Rectangle(width=3.5, height=.65).set_fill(C_BASE, .7).set_stroke(C_BASE, 2)
    pN = Rectangle(width=1.4, height=.65).set_fill(C_GRAY, .55).set_stroke(C_GRAY, 2)
    blocks = VGroup(pA, pB, pN).arrange(RIGHT, buff=.16).move_to(c + np.array([1.0, -1.35, 0]))
    tA = label("A 功勞", .038, color=INK).move_to(pA)
    tB = label("B 做多弱？", .038, color=INK).move_to(pB)
    tN = label("雜訊", .038, color=INK).move_to(pN)
    bg = VGroup(blocks, tA, tB, tN)
    bg.overlap_ok = True
    eq_lbl = label("觀察差距 ＝", .040, color=GOLD).next_to(blocks, LEFT, buff=.28)

    return VGroup(b1, b1_t, b1_n, b2, b2_t, b2_n, bg, eq_lbl)


# ---------------- S6：決策指南針 ----------------
def build_s6():
    """S6 最終定格（全景用）。"""
    c = S6
    g1 = RoundedRectangle(corner_radius=.18, width=3.5, height=1.10)\
        .set_fill(PANEL, .9).set_stroke(C_PTC, 2.8).move_to(c + np.array([-3.8, 1.15, 0]))
    g1_t = label("合規限固定目錄？", .038, color=INK).move_to(g1)
    g1g = VGroup(g1, g1_t)
    g1g.overlap_ok = True

    out_ptc = RoundedRectangle(corner_radius=.14, width=2.4, height=.85)\
        .set_fill(C_PTC, .28).set_stroke(C_PTC, 3).move_to(c + np.array([-3.8, -1.0, 0]))
    out_ptc_t = label("選 PTC", .044, color=C_PTC).move_to(out_ptc)
    opg = VGroup(out_ptc, out_ptc_t)
    opg.overlap_ok = True
    a1 = Arrow(g1.get_bottom() + DOWN * .06, out_ptc.get_top() + UP * .06, color=C_PTC, stroke_width=3.5)

    g2 = RoundedRectangle(corner_radius=.18, width=3.6, height=1.10)\
        .set_fill(PANEL, .9).set_stroke(C_BASH, 2.8).move_to(c + np.array([2.2, 1.15, 0]))
    g2_t = label("能隔離任意執行？", .038, color=INK).move_to(g2)
    g2g = VGroup(g2, g2_t)
    g2g.overlap_ok = True

    out_bash = RoundedRectangle(corner_radius=.14, width=2.3, height=.85)\
        .set_fill(C_BASH, .28).set_stroke(C_BASH, 3).move_to(c + np.array([.6, -1.0, 0]))
    out_bash_t = label("選 Bash", .044, color=C_BASH).move_to(out_bash)
    obg = VGroup(out_bash, out_bash_t)
    obg.overlap_ok = True

    out_tool = RoundedRectangle(corner_radius=.14, width=2.9, height=.85)\
        .set_fill(C_TOOL, .22).set_stroke(C_TOOL, 2.5).move_to(c + np.array([4.1, -1.0, 0]))
    out_tool_t = label("整理輸出的 Tool", .038, color=C_TOOL).move_to(out_tool)
    otg = VGroup(out_tool, out_tool_t)
    otg.overlap_ok = True

    a_mid = Arrow(g1.get_right() + RIGHT * .1, g2.get_left() + LEFT * .1, color=MUTED, stroke_width=3)
    a2 = Arrow(g2.get_bottom() + LEFT * .6 + DOWN * .06, out_bash.get_top() + UP * .06, color=C_BASH, stroke_width=3.5)
    a3 = Arrow(g2.get_bottom() + RIGHT * .7 + DOWN * .06, out_tool.get_top() + UP * .06, color=C_TOOL, stroke_width=3)

    return VGroup(g1g, opg, a1, g2g, obg, otg, a_mid, a2, a3)


def build_all():
    return VGroup(road(), build_s1(), build_s2(), build_s3(), build_s4(), build_s5(), build_s6())


class Panorama(MovingCameraScene):
    def construct(self):
        self.camera.background_color = BG
        world = build_all()
        titles = VGroup()
        for pos, name in [
            (S1, "S1 工具競技場"), (S2, "S2 500 筆資料車間"), (S3, "S3 帳單放大機"),
            (S4, "S4 體重計與圍欄"), (S5, "S5 基準線偵探室"), (S6, "S6 決策指南針"),
        ]:
            box = RoundedRectangle(corner_radius=.35, width=13.2, height=6.4)\
                .set_stroke(LINE, 2.2, opacity=.55).move_to(pos)
            t = label(name, .052, color=GOLD).next_to(box, UP, buff=.22)
            titles.add(VGroup(box, t))
        self.add(world, titles)
        self.camera.frame.set(width=PANO_W).move_to(PANO_C + UP * .9)
