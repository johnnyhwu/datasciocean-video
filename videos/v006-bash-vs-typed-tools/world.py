"""v006 v2 破框重做版：Dark Terminal Editorial × Bento 高對比視覺系統。

徹底打破舊版深海平面與 6 站大圖限制，借鏡 post-agy 視覺語言：
- 深炭黑細網格底（#090D16）＋微光氛圍光暈
- 高對比 Bento 圓角玻璃卡片（#111827）
- 珊瑚紅（Tool-only／警示）× 霓虹綠（Bash）× 電光藍（PTC）× 琥珀金（冷靜濾鏡／重點）
- 真實終端機紅黃綠三圓點視窗與等寬程式碼視覺
"""
from kit import *  # noqa: F401,F403

# ---------------- Dark Terminal Editorial 配色 ----------------
DARK_BG = "#090D16"        # 深炭黑底
CARD_BG = "#111827"        # Bento 卡片深藍黑底
CARD_BG2 = "#0D1321"       # 內嵌終端機極深底
CARD_STROKE = "#253147"    # 中性卡片微亮邊框
GRID_LINE = "#162033"      # 背景細網格

C_RED = "#FF6B7B"          # 珊瑚紅：Tool-only / 警示 / 作弊
C_RED_BG = "#2A121B"
C_GREEN = "#34D399"        # 霓虹綠：Bash / 勝利 / 修補
C_GREEN_BG = "#0C2923"
C_BLUE = "#38BDF8"         # 電光藍：PTC / 合規
C_BLUE_BG = "#0E2235"
C_AMBER = "#FBBF24"        # 琥珀金：冷靜濾鏡 / 19× 重點
C_AMBER_BG = "#2B210E"
C_WHITE = "#F8FAFC"        # 高對比亮白大標題
C_SUB = "#94A3B8"          # 次要說明灰藍

MONO = "Menlo"             # macOS 內建高質感等寬字體（程式碼／終端機用）

# 每個獨立章節的畫面中心（各章自成獨立潔淨舞臺，絕不露鄰站殘線！）
C0 = ORIGIN


def dark_canvas(accent=C_GREEN, accent_pos=UR * 3.5):
    """Dark Terminal Editorial 深炭黑細網格背景＋柔和主題光暈（nocheck）。"""
    bg = Rectangle(width=18, height=11).set_fill(DARK_BG, 1).set_stroke(width=0)
    grid = VGroup()
    for x in np.linspace(-7.5, 7.5, 16):
        grid.add(Line(np.array([x, -4.5, 0]), np.array([x, 4.5, 0])).set_stroke(GRID_LINE, 1.0, opacity=0.45))
    for y in np.linspace(-4.2, 4.2, 10):
        grid.add(Line(np.array([-7.8, y, 0]), np.array([7.8, y, 0])).set_stroke(GRID_LINE, 1.0, opacity=0.45))
    glow = Circle(radius=4.8).set_fill(accent, 0.08).set_stroke(width=0).move_to(accent_pos)
    glow2 = Circle(radius=2.6).set_fill(accent, 0.06).set_stroke(width=0).move_to(accent_pos)
    g = VGroup(bg, grid, glow, glow2)
    g.nocheck = True
    g.set_z_index(-10)
    return g


def chapter_badge(text, color=C_GREEN, pos=np.array([-4.55, 3.30, 0])):
    """左上角章節編號微光膠囊（如 01・受控實驗成績單）。"""
    t = B(text, 0.038, color)
    box = RoundedRectangle(corner_radius=0.18, width=t.width + 0.48, height=0.46)\
        .set_fill(color, 0.14).set_stroke(color, 2.0)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos)
    g.overlap_ok = True
    return g


def hero_header(text, color=C_WHITE, pos=np.array([0, 2.55, 0]), frac=0.058):
    """高對比粗體主標題（打破舊版禁止粗體大字的限制）。"""
    t = B(text, frac, color).move_to(pos)
    return t


def bento_card(w, h, stroke=CARD_STROKE, fill=CARD_BG, fill_op=0.95, pos=ORIGIN, stroke_w=2.4):
    """高質感 Bento 圓角卡片底板。"""
    box = RoundedRectangle(corner_radius=0.22, width=w, height=h)\
        .set_fill(fill, fill_op).set_stroke(stroke, stroke_w).move_to(pos)
    box.overlap_ok = True
    return box


def pill_badge(text, color, fill_op=0.22, frac=0.038, txt_col=None, pos=ORIGIN):
    """小型高對比狀態膠囊（如 只給 1 個 Shell、重複呼叫 16.2%）。"""
    t = B(text, max(0.038, frac), txt_col or color)
    box = RoundedRectangle(corner_radius=0.14, width=t.width + 0.42, height=t.height + 0.22)\
        .set_fill(color, fill_op).set_stroke(color, 2.0)
    t.move_to(box)
    g = VGroup(box, t).move_to(pos)
    g.overlap_ok = True
    return g


def terminal_window(lines, w=5.1, h=2.0, pos=ORIGIN, accent=C_GREEN):
    """帶紅黃綠三圓點的真實 macOS 終端機視窗。"""
    box = RoundedRectangle(corner_radius=0.16, width=w, height=h)\
        .set_fill(CARD_BG2, 1).set_stroke(accent, 2.0).move_to(pos)
    dots = VGroup(
        Dot(radius=0.065, color="#FF5F56"),
        Dot(radius=0.065, color="#FFBD2E"),
        Dot(radius=0.065, color="#27C93F"),
    ).arrange(RIGHT, buff=0.12).move_to(box.get_corner(UL) + np.array([0.48, -0.24, 0]))
    code = VGroup(*[
        Text(ln, font=MONO, font_size=22, color=accent if i == 0 else C_WHITE)
        for i, ln in enumerate(lines)
    ]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    code.move_to(box.get_center() + DOWN * 0.14)
    if code.width > w - 0.55:
        code.scale((w - 0.55) / code.width)
    g = VGroup(box, dots, code)
    g.overlap_ok = True
    return g


def num_badge(num_str, color=C_AMBER, pos=ORIGIN):
    """卡片左側編號小方塊（01 / 02 / 03）。"""
    box = RoundedRectangle(corner_radius=0.10, width=0.62, height=0.46)\
        .set_fill(color, 0.22).set_stroke(color, 2.0).move_to(pos)
    t = B(num_str, 0.038, color).move_to(box)
    g = VGroup(box, t)
    g.overlap_ok = True
    return g


def prog_bar(w, h, ratio, fill_col, bg_col="#1E293B", pos=ORIGIN):
    """圓角進度長條（對比成績與比例用）。"""
    bg = RoundedRectangle(corner_radius=h / 2, width=w, height=h)\
        .set_fill(bg_col, 1).set_stroke(width=0).move_to(pos)
    fw = max(h, w * ratio)
    fg = RoundedRectangle(corner_radius=h / 2, width=fw, height=h)\
        .set_fill(fill_col, 0.95).set_stroke(width=0)\
        .move_to(np.array([bg.get_left()[0] + fw / 2, bg.get_y(), 0]))
    g = VGroup(bg, fg)
    g.overlap_ok = True
    return g


def gray_bricks(center, rows=4, cols=7, cw=0.22, ch=0.15, gap=0.05, color="#64748B", op=0.82):
    """密集資料磚陣列。"""
    c = np.array(center, dtype=float)
    g = VGroup()
    wt = cols * cw + (cols - 1) * gap
    ht = rows * ch + (rows - 1) * gap
    for r in range(rows):
        for col in range(cols):
            b = Rectangle(width=cw, height=ch).set_fill(color, op).set_stroke(DARK_BG, 0.8)\
                .move_to(c + np.array([-wt / 2 + cw / 2 + col * (cw + gap),
                                       ht / 2 - ch / 2 - r * (ch + gap), 0]))
            g.add(b)
    g.overlap_ok = True
    return g


def padlock_icon(pos, s=1.0, color=C_GREEN):
    """實體安全鎖頭圖示。"""
    p = np.array(pos, dtype=float)
    sh = Arc(radius=.26 * s, start_angle=0, angle=PI, color=color, stroke_width=5 * s).move_to(p + UP * .30 * s)
    bd = RoundedRectangle(corner_radius=.08 * s, width=.72 * s, height=.56 * s)\
        .set_fill(color, .88).set_stroke(C_WHITE, 2).move_to(p - UP * .06 * s)
    hl = Dot(p - UP * .06 * s, radius=.07 * s, color=DARK_BG)
    g = VGroup(sh, bd, hl)
    g.overlap_ok = True
    return g
