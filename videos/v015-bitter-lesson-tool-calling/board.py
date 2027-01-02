"""v015 分鏡：每句一拍。每場一個 builder：scNN(k) 回傳第 k 句時畫面上的所有物件（第一個是背景）。
動畫（scenes.py）用同一套 builder 當關鍵影格。NOTE＝每拍的畫面事件（sync.py 寫回 script.json 的 visual；screen 由畫面上的字抽出來）。
  全部重畫：.venv/bin/python videos/v015-bitter-lesson-tool-calling/board_par.py [sc03 …]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from world import *  # noqa: E402,F401,F403
import kit as _k  # noqa: E402


class Seq:
    def __init__(self, scid, k):
        sc = next(s for s in _k._SCRIPT["scenes"] if s["id"] == scid)
        self.ids = [s["id"] for s in sc["sentences"]]
        self.k, self.sid = k, self.ids[k]

    def on(self, a):
        return self.k >= self.ids.index(a)

    def span(self, a, b):
        return self.ids.index(a) <= self.k <= self.ids.index(b)

    def at(self, *s):
        return self.sid in s


CAMS = {"b4": (P(2.9, .1), 11.2), "c5": (P(-1.0, 0), 10.4)}

NOTE = {
    "d1a": "三個步驟連成一條，前一步的答案被送進下一步",
    "h3b": "小端站在中間：左邊是可以換的腳本，右邊地上埋著一顆地雷",
    # sc01
    "h1": "三台模型的 JSON 呼叫單換成藍色 Python 腳本，舉著腳本站在橘色的零線（JSON 的成績）上",
    "h1b": "三台模型一起從零線往下掉，紫色長條一路拖到底，旁邊跳出「低 20～27 個百分點」",
    "h2": "JSON 呼叫單和 Python 腳本往中間對撞，撞出「該換嗎？」",
    "h3": "論文《The Bitter Lesson of Tool Calling》攤在左邊，十四台受測模型的小終端機頭一台一台亮起",
    "h4": "小端舉放大鏡照一根偏矮的藍色長條，照到一隻紫色的蟲正把它往下拉",
    "h5": "先查訂單，拿到單號，箭頭接著指向查物流：後一步要等前一步",
    "h6": "小端填好一張 JSON 呼叫單，送進工具機",
    "h7": "呼叫單和結果在小端與工具機之間來回跑，一趟疊一趟，疊出三輪",
    "h8": "換另一派：小端拿出一支藍色的 Python 腳本",
    "h9": "一份 Python 介面檔先塞進小端腦袋（系統提示詞）",
    "h10": "一支腳本送進工具機，訂單、物流兩張卡一次吐出來，都打了勾",
    "h11": "腳本站上頒獎臺第一名，臺子卻開始裂",
    "h12": "頒獎臺垮了，腳本翻倒摔下來，小端湊過去看",
    # sc02
    "b1": "三個一樣的機器人低著頭站成一排，頭上都壓著紫色的重物",
    "b2": "小端被貼上「天生不適合？」的標籤，一臉冒汗",
    "b3": "兩個廚師比賽切菜：左邊的刀亮晶晶，右邊的刀還套著紫色刀套",
    "b4": "鏡頭推近右邊：紅蘿蔔一刀都沒切開，評分表卻寫「不會切菜」",
    "b5": "三台終端機各自打開，裡面都是同一隻紫色的蟲",
    "b6": "同一段程式：上面那份整段黏成一行，中間夾著字面的 \\n；下面那份真的有斷行",
    "b7": "上一拍那條夾著 \\n 的長條卡在工具機入口，紅燈亮，掉出 0 分",
    "b8": "小端指著一份考卷「BFCL v4」：考會不會叫工具",
    "b8a": "同一份 309 題，JSON 和寫 Code 各考一次，兩份考卷並排",
    "b8b": "三隻蟲各拽著一根長條往零線下掉，GPT-4o 那根最長：−26.9，旁邊 −24.3、−19.8",
    "b9": "十四根長條排開，三根紫色的一路往下掉，旁邊的「平均」箭頭被它們拽著往下",
    "b9a": "三根紫色的拿掉，「平均」箭頭立刻彈回上面",
    "b10": "Anthropic 五台站在 JSON 的零線上，有的剛好踩線，有的浮高一點點",
    "b11": "零線（JSON）上方一條藍色的帶子，三台 GPT-5.6 浮在 +4.2 到 +10.6 之間",
    "b12": "一條世代的路：小端越往右越有精神，中間那台身上黏著紫色的蟲；寫著「廠牌」的路牌被劃掉",
    # sc03
    "c1": "天秤兩邊放 JSON 呼叫單和 Python 腳本，微微偏向腳本",
    "c2": "JSON 呼叫單沿著一條平緩的斜坡慢慢往下溜",
    "c2b": "叫回開場的例子：訂單的單號掉進物流，一個接一個",
    "c2c": "小端一次射出六條線，六張資料卡同時亮起",
    "c3": "一張固定大小的點菜單，十道菜寫得整整齊齊",
    "c4": "菜一直加，字越擠越小，最後好幾行直接寫到紙外面",
    "c5": "鏡頭推近，整張點菜單被蓋上「作廢」",
    "c6": "JSON 呼叫一張接一張排成長長一列",
    "c6b": "隊伍撞上一面牆「回應長度上限」，後面的擠成一團",
    "c7": "一支短短的腳本，迴圈箭頭繞著它轉，外圈一百個呼叫點全亮",
    "c8": "進場前先投一大疊固定代幣：介面檔的入場費",
    "c9": "Claude Sonnet 5 坐在測試臺上，呼叫單一張一張往它面前加",
    "c9b": "測試臺展開成一張圖：橫軸是並行次數，縱軸是發齊率",
    "c10": "橘色的線貼著 100% 走到 70，呼叫單站在崖邊",
    "c10b": "崖邊崩掉，呼叫單翻下去：70 次還是 100%，72 次是 75%，100 次是 0%",
    "c11": "藍色的 PTC 線一路貼著 100% 走到底，腳本站在終點",
    "c12": "聚光燈打在一台模型上，其他十三台都是暗的",
    "c13": "同一道懸崖邊，GPT-5.6-Sol 站在 100 的位置沒掉下去",
    "c14": "JSON 和 PTC 各抱一疊代幣，中間一個問號：從幾次開始省？",
    "c15": "一條次數的路，26 是分界樁：左邊幾張資料卡 JSON 省，右邊一大片資料卡 PTC 省",
    "c16": "並行 48 次的兩疊代幣：JSON 那疊明顯比較高",
    "c17": "兩條跑道：JSON 一格一格來回跑，PTC 一支腳本一路衝向終點",
    "c17b": "兩條計時條：PTC 只要一半；下面十四台裡十三台亮起",
    "c18": "剩下那台 GPT-5 的藍色計時條衝過 JSON 的終點線，長到 2.8 倍",
    # sc04
    "d1": "長長一條步驟鏈，JSON 呼叫單和腳本站在兩邊，中間的比分牌還是問號",
    "d1b": "一張考卷攤開，放大鏡正在上面檢查，小端湊過去看",
    "d2": "面試官小端拿著訂機票的表單，一格一格打勾",
    "d3": "表單全勾了，飛機卻只是虛線，根本沒起飛",
    "d3b": "地上四個坑分成兩組：左邊兩個是考法的限制，右邊兩個已經蓋上綠色的蓋子",
    "d4": "掉進第一個坑：小端看著那份 309 題的考卷",
    "d5": "呼叫單和標準答案一模一樣就打勾；工具機跑出來的結果掉在旁邊沒人看",
    "d5b": "兩張檢查卡：「格式對不對」打勾，「事情做完沒」還是問號",
    "d6": "第二個坑：小端走到一個會回音的山洞前面",
    "d6a": "小端對著山洞喊「12 + 7」",
    "d6b": "山洞沒有回 19，把「12 + 7」原樣彈回來",
    "d7": "小端只好自己心算出 19，再填進下一步",
    "d8": "考卷上的科目「串接工具」被劃掉，改成「心算」",
    "d9": "PTC 跑完的結果沿著箭頭回到小端手上",
    "d9b": "小端看著結果偷偷把答案擦掉重寫，桌上多了一張考卷",
    "d10": "捲門降到底，結果單撞在門上，回不到小端手上",
    "d11": "小端閉著眼睛從記憶裡掏答案，工具機在旁邊沒人用",
    "d12": "答案那個錶打勾，滿分",
    "d12b": "旁邊多出第二個錶「真的叫了工具」，打叉",
    "d13": "論文摘要攤在左邊，四把尺一把一把擺到旁邊",
    "d13b": "這場考試裡的異常值 GPT-4.1 被夾子拎走，剩下 13 台排成一排",
    "d13c": "六塊橘、六塊藍、一塊灰放上天秤，剛好平",
    "d14": "論文摘要那一頁寫著 PTC 領先 18.8%",
    "d14b": "小端翻到正文那一頁，該有的分組表只剩空的虛線框，冒汗",
    "d15": "一把硬幣落下來分成兩堆，正面那堆多幾枚，小端就急著慶祝",
    "d16": "橘藍兩個點本來分出高下，誤差帶一撐開，把兩個點都吞進去",
    # sc05
    "e1": "小端站在岔路口，一邊是 JSON、一邊是 PTC",
    "e2": "自動化產線：一模一樣的箱子在輸送帶上排隊前進",
    "e3": "兩個小端面對面，一來一往地商量",
    "e4": "小端把腳本寫好，結果還躲在布幕後面",
    "e5": "鎖頭扣在 if / else 岔路上，路線不能再改",
    "e6": "方箱子剛好通過方形的洞",
    "e7": "一封信卡在「退」和「不退」兩個洞中間",
    "e7b": "信直接被蓋上「不退」，小端嚇一跳",
    "e8": "資料卡順著輸送帶進到 PTC 的門",
    "e9": "同一封信走進 JSON 的門，門前有討論泡泡",
    "e9b": "PTC 改成繞圈：寫腳本、看結果、再改一版",
    "e10": "一大片獨立的資料卡被 PTC 一次收進去",
    "e11": "小端提著燈沿地面照過去，照到懸崖邊停住",
    # sc06
    "z1": "十四根長條排開：十一根貼著零線或略高，三根紫色的往下掉",
    "z2": "旁邊一個箭頭寫著「平均」，被三根紫色長條往下拉",
    "z3": "點亮第二站：懸崖",
    "z4": "點亮第三站：箱子走產線，信走討論",
    "z5": "錘錘從上面垂下來，往下指說明欄",
}


def letter(pos, s=1.0):
    """一封客人寫來的信。"""
    p = np.array(pos, dtype=float)
    return VGroup(RoundedRectangle(corner_radius=.07, width=1.5 * s, height=1.0 * s).set_fill("#F4EAD5", 1).set_stroke("#CDBB95", 3).move_to(p),
                  quiet(VMobject().set_points_as_corners([p + P(-.72, .46) * s, p + P(0, -.06) * s, p + P(.72, .46) * s]).set_stroke("#A08D68", 4)))


def paper(pos, w, h, title, lines=4, size=.05):
    p = np.array(pos, dtype=float)
    g = VGroup(box(w, h, "#CDBB95", "#F4EAD5", 1, p, .08, 3))
    if title:
        g.add(B(title, size, "#3B3322").move_to(p + P(0, h / 2 - .55)))
    for i in range(lines):
        y = p[1] + h / 2 - 1.25 - .48 * i
        g.add(quiet(Line(P(p[0] - w / 2 + .45, y), P(p[0] + w / 2 - .45 - .3 * (i % 2), y)).set_stroke("#A08D68", 6)))
    return g


def lens(pos, r=.62, d=(-1, -1)):
    """放大鏡；d＝握把方向。"""
    p, d = np.array(pos, dtype=float), np.array([*d, 0.]) / np.linalg.norm(d)
    return quiet(VGroup(Line(p + d * r, p + d * (r + .85)).set_stroke(C_KEY, 11), Circle(radius=r).set_stroke(C_KEY, 8).move_to(p)))


def saying(pos, s, text=None, w=2.6, h=1.05, col=C_KEY, side=1):
    """對話泡泡：尾巴指到小端頭頂。side＝1 泡泡在左、-1 在右。"""
    return bubble2(P(pos[0] - side * w * .46, pos[1] + .72 * s + .38 + h / 2), w, h, col, side, text, dots=text is None)


def chain(y, n=3, x0=-4.4, x1=4.4, lit=C_TRAP, names=None, w=1.7):
    """一步接一步：後一步要等前一步。"""
    g, dx = VGroup(), (x1 - x0) / (n - 1)
    for i in range(n):
        p = P(x0 + dx * i, y)
        g.add(VGroup(box(w, 1.0, lit, CARD_BG2, 1, p, .16, 4), B(names[i] if names else str(i + 1), .055, C_WHITE).move_to(p)))
        if i < n - 1:
            g.add(arrow(p + RIGHT * (w / 2 + .1), p + RIGHT * (dx - w / 2 - .1), lit, 7))
    return g


def pits(n):
    """左上角的小地圖：四個坑，現在演第 n 個；演完的蓋上。"""
    g = VGroup(B(f"陷阱 {n}", .05, C_TRAP).move_to(P(-5.35, 2.5)))
    for i in range(4):
        e = Ellipse(width=.5, height=.24).set_fill(C_TRAP if i + 1 == n else "#020409", 1).set_stroke(C_TRAP if i < n else "#4B5F82", 3).move_to(P(-5.98 + .62 * i, 2.02))
        g.add(quiet(e))
    g.chrome = True
    return g


def zero(y=0.9, x0=-5.4, x1=5.4, t="JSON"):
    return VGroup(quiet(Line(P(x0, y), P(x1, y)).set_stroke(C_JSON, 5)), B(t, .042, C_JSON).move_to(P(x0 + .5, y + .36)))


def drop(x, y, pp, name=None, val=None, w=1.25, k=.095):
    """零線往下掉的紫色長條；長度和百分點成正比。"""
    h = pp * k
    g = VGroup(Rectangle(width=w, height=h).set_fill(C_BUG, .95).set_stroke(width=0).move_to(P(x, y - h / 2 - .04)))
    if name:
        g.add(T(name, .040, C_WHITE).move_to(P(x, y + .36)))
    if val:
        g.add(B(val, .056, C_WHITE).move_to(P(x, y - h - .42)))
    return g


def scale_(pos, l, r, tilt=0.0, w=5.4):
    """天秤；l、r＝放在兩盤上的物件（以盤面中心為原點建好）。tilt＞0 右邊低。"""
    p = np.array(pos, dtype=float)
    a = P(-w / 2, tilt * w / 2)
    b = P(w / 2, -tilt * w / 2)
    g = VGroup(quiet(VGroup(Polygon(p + P(-.55, -2.0), p + P(.55, -2.0), p + P(.12, 0), p + P(-.12, 0)).set_fill("#33435E", 1).set_stroke("#5C6F92", 2.4),
                            Line(p + a, p + b).set_stroke("#D5DEEA", 8), Dot(p, radius=.16, color="#D5DEEA"))))
    for e, it in ((a, l), (b, r)):
        g.add(quiet(RoundedRectangle(corner_radius=.08, width=2.7, height=.16).set_fill("#D5DEEA", 1).set_stroke(width=0).move_to(p + e + UP * .12)))
        if it is not None:
            it.shift(p + e + UP * (.2 - it.get_bottom()[1]) + RIGHT * (0 - it.get_center()[0]))
            g.add(it)
    return g


def bug(pos, s=1.0, col=C_BUG):
    p = np.array(pos, dtype=float)
    legs = VGroup(*[Line(p + P(sx * .2, y) * s, p + P(sx * .58, y + dy) * s) for sx in (-1, 1) for y, dy in ((.16, .16), (0, 0), (-.18, -.16))]).set_stroke(col, 5 * s)
    return VGroup(quiet(legs), Ellipse(width=.66 * s, height=.86 * s).set_fill(col, 1).set_stroke(width=0).move_to(p), quiet(Circle(radius=.2 * s).set_fill("#E4D4FF", 1).set_stroke(width=0).move_to(p + UP * .48 * s)),
                  quiet(Line(p + P(0, .3) * s, p + P(0, -.4) * s).set_stroke(DARK_BG, 3 * s)))


def crate(pos, s=1.0, col="#C9A26B"):
    p = np.array(pos, dtype=float)
    return VGroup(Square(.9 * s).set_fill("#5B4526", 1).set_stroke(col, 4).move_to(p), quiet(VGroup(Line(p + P(-.45, .15) * s, p + P(.45, .15) * s), Line(p + P(0, .45) * s, p + P(0, .15) * s)).set_stroke(col, 3)))


def door(pos, col, text, s=1.0):
    p = np.array(pos, dtype=float)
    return VGroup(box(2.3 * s, 3.2 * s, col, "#0E1727", 1, p, .2, 5), quiet(RoundedRectangle(corner_radius=.12, width=1.5 * s, height=1.9 * s).set_fill("#04070D", 1).set_stroke(col, 2.4).move_to(p + P(0, -.45) * s)),
                  B(text, .058, col).move_to(p + P(0, 1.08) * s))


def chips14(y=0, s=1.15, on=lambda i: True, col=lambda i: C_BOT, dx=1.3, dy=1.25):
    return VGroup(*[chip(P((i % 7 - 3) * dx, y + (dy / 2 if i < 7 else -dy / 2)), s, col(i), on(i)) for i in range(14)])


def tbar(x0, y, w, col, h=.62):
    return RoundedRectangle(corner_radius=.12, width=w, height=h).set_fill(col, .95).set_stroke(width=0).move_to(P(x0 + w / 2, y))


def plumb_at(p, s=.45, curled=False, mood=None):
    m = Plumb(s, top_y=8.0)
    m.place(np.array(p, dtype=float))
    if curled:
        m.set_curled(mood)
    m.nocheck = True
    return m


# ============================ sc01 出餐口 ============================
def sc01(k):
    S = Seq("sc01", k)
    out = [kitchen_bg(C_PTC, P(3, 1))]
    if S.span("h1", "h1b"):
        n = S.at("h1")
        out.append(zero(.45 if n else 1.5))
        for x, v in ((-2.6, 26.9), (.6, 24.3), (3.8, 19.8)):
            h = 0 if n else v * .095
            y = (.5 if n else 1.45) - h
            if not n:
                out.append(quiet(Rectangle(width=1.25, height=h).set_fill(C_BUG, .95).set_stroke(width=0).move_to(P(x, y + h / 2))))
            out.append(trav(VGroup(chip(P(x, y - .55 if not n else y + .42), 1.9, C_BOT))))
            if n:
                out.append(sheet(P(x, y + 1.62), .55))
        if n:
            out.append(lbl("JSON → 寫 Code", P(.6, -.85), C_PTC, .075))
        else:
            out.append(lbl("低 20～27 個百分點", P(.6, 2.3), C_WHITE, .068))
    elif S.at("h2"):
        out += [trav(slip(P(-3.25, -.3), 1.75, rows=3, angle=8)), trav(sheet(P(3.3, -.3), 1.45, angle=-8)),
                quiet(VGroup(*[Line(P(np.cos(a), np.sin(a)) * .75 + P(0, -.3), P(np.cos(a), np.sin(a)) * (1.5 if i % 2 else 1.15) + P(0, -.3)).set_stroke(C_KEY, 7) for i, a in enumerate(np.linspace(PI * .15, PI * .85, 6))])),
                big("該換嗎？", P(0, 2.2), C_KEY, .095)]
    elif S.at("h3"):
        g = paper(P(-3.9, -.1), 3.9, 4.5, None, 0)
        g.add(B("The Bitter Lesson", .042, "#3B3322").move_to(P(-3.9, 1.35)), B("of Tool Calling", .042, "#3B3322").move_to(P(-3.9, .85)), quiet(VGroup(*[Line(P(-5.4, y), P(-2.4 - .4 * (i % 2), y)).set_stroke("#A08D68", 6) for i, y in enumerate((.1, -.4, -.9, -1.4, -1.9))])))
        out += [VGroup(*[chip(P(-.3 + 1.42 * (i % 5), .75 - 1.25 * (i // 5)), 1.4, C_BOT) for i in range(14)]), g, lbl("14 個模型一起考", P(2.55, 2.1), C_WHITE, .064)]
    elif S.at("h3b"):
        mine = VGroup(quiet(VGroup(*[Polygon(P(3.6, -1.35) + P(np.cos(a), np.sin(a)) * 1.3, P(3.6, -1.35) + P(np.cos(a + .2), np.sin(a + .2)) * .85, P(3.6, -1.35) + P(np.cos(a - .2), np.sin(a - .2)) * .85).set_fill("#B53A4A", 1).set_stroke(width=0) for a in np.linspace(.12 * PI, .88 * PI, 5)])),
                      quiet(Arc(radius=.95, start_angle=0, angle=PI, arc_center=P(3.6, -1.35)).set_fill(C_BAD, 1).set_stroke(width=0)), quiet(Dot(P(3.6, -.75), radius=.15, color=C_WHITE)))
        out += [counter(-1.5), VGroup(sheet(P(-3.8, -.35), 1.15)), agent(P(0, -.18), 1.05, "wow", "shrug"), mine, lbl("該換", P(-3.8, 1.65), C_GOOD, .08), lbl("會踩雷", P(3.6, 1.65), C_BAD, .08)]
    elif S.at("h3_old"):
        out += [chips14(-.45, 1.5, dx=1.6, dy=1.7), lbl("14 個模型實測", P(0, 2.15), C_WHITE, .064)]
    elif S.at("h4"):
        base = -1.9
        out += [quiet(Line(P(-1.6, base), P(5.6, base)).set_stroke("#4B5F82", 5)), Rectangle(width=1.4, height=3.3).set_fill(C_JSON, .95).set_stroke(width=0).move_to(P(4.3, base + 1.67)),
                Rectangle(width=1.4, height=1.3).set_fill(C_PTC, .95).set_stroke(width=0).move_to(P(1.2, base + .67)), VGroup(bug(P(1.2, .25), 1.15)), lens(P(1.2, .25), .95, (-1, -.55)),
                agent(P(-3.4, -.62), 1.15, "wow", "point"), lbl("假訊號", P(1.2, 1.95), C_KEY, .075), T("DataSci Ocean", .04, C_SUB).move_to(P(-4.55, 2.45))]
    elif S.at("h5"):
        out += [counter(-2.0), agent(P(-4.6, -.72), 1.0, "neutral", "stand"), VGroup(data_card(P(-1.2, -.35), 2.0), B("訂單", .055, C_WHITE).move_to(P(-1.2, -1.62))), arrow(P(.0, -.35), P(2.7, -.35), C_KEY, 9), lbl("單號", P(1.3, .3), C_KEY, .055),
                VGroup(data_card(P(3.9, -.35), 2.0), B("物流", .055, C_WHITE).move_to(P(3.9, -1.62))), lbl("後一步，要等前一步", P(1.3, 1.75), C_WHITE, .06)]
    elif S.span("h6", "h7"):
        ag, mc = agent(P(-4.7, -.75), 1.05, "neutral" if S.at("h6") else "sweat", "hold"), machine(P(4.4, -.55), 1.15, "idle", "工具")
        out += [counter(-2.0), ag, mc]
        if S.at("h6"):
            out += [arrow(P(-3.2, .0), P(2.5, .0), C_JSON, 7), trav(slip(P(-.5, .85), .95)), lbl("JSON 呼叫", P(-.5, 2.0), C_JSON, .055)]
        else:
            g = VGroup()
            for i, y in enumerate((1.25, .15, -.95)):
                g.add(arrow(P(-3.2, y + .2), P(2.5, y + .2), C_JSON, 6), arrow(P(2.5, y - .2), P(-3.2, y - .2), C_SUB, 6))
            out += [g, lbl("照順序叫，一步一趟", P(-.35, 2.2), C_JSON, .055)]
    elif S.at("h8"):
        out += [counter(-2.0), agent(P(-3.3, -.62), 1.15, "happy", "cheer"), trav(sheet(P(1.0, -.35), 1.35)), lbl("PTC", P(4.4, .45), C_PTC, .12), T("Programmatic", .042, C_SUB).move_to(P(4.4, -.42)), T("Tool Calling", .042, C_SUB).move_to(P(4.4, -1.05))]
    elif S.at("h9"):
        out += [counter(-2.0), agent(P(-3.6, -.72), 1.05, "wow", "stand"),
                VGroup(terminal(P(2.2, -.2), 6.0, 2.9, [("def get_order(user)", C_PTC), ("def get_shipping(no)", C_PTC), ("def send_email(to)", C_PTC)], C_PTC, 27)), arrow(P(-1.35, -.1), P(-2.75, -.1), C_PTC, 8),
                lbl("Python 介面檔", P(2.2, 1.85), C_PTC, .06)]
    elif S.at("h10"):
        out += [counter(-2.0), trav(sheet(P(-4.7, -.4), 1.2)), arrow(P(-3.1, -.4), P(-1.7, -.4), C_PTC, 13), machine(P(.1, -.45), 1.2, "ok"), arrow(P(1.8, -.4), P(3.0, -.4), C_PTC, 13),
                *[VGroup(data_card(P(x, -.15), 1.45, done=True), B(t, .045, C_WHITE).move_to(P(x, -1.2))) for x, t in ((3.95, "訂單"), (5.4, "物流"))], lbl("寫一次，全部跑完", P(0, 1.9), C_PTC, .064)]
    elif S.at("h11"):
        pod = VGroup(Rectangle(width=2.6, height=1.5).set_fill("#26334B", 1).set_stroke("#5C6F92", 3).move_to(P(0, -1.55)), Rectangle(width=2.4, height=.9).set_fill("#1D283C", 1).set_stroke("#5C6F92", 3).move_to(P(-2.5, -1.85)),
                     quiet(VMobject().set_points_as_corners([P(.2, -.8), P(-.1, -1.2), P(.25, -1.6), P(-.05, -2.3)]).set_stroke(C_BAD, 6)))
        out += [pod, trav(sheet(P(0, .3), .95)), trav(slip(P(-2.5, -.85), .85, rows=2)), agent(P(3.8, -.95), 1.0, "wow", "cheer"), lbl("完勝？", P(0, 2.15), C_KEY, .085)]
    elif S.at("h12"):
        out += [VGroup(Rectangle(width=2.4, height=.9).set_fill("#1D283C", 1).set_stroke("#5C6F92", 3).move_to(P(-2.5, -1.85)), Polygon(P(-1.25, -2.3), P(-1.25, -1.0), P(-.5, -1.5), P(-.2, -1.25), P(.1, -2.3)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3), Polygon(P(.3, -2.3), P(.5, -1.7), P(.8, -2.05), P(.9, -2.3)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3)),
                trav(slip(P(-2.5, -.85), .85, rows=2)), trav(sheet(P(1.95, -.1), .95, angle=-38)), agent(P(4.6, -.95), 1.0, "think", "shrug"), lbl("怎麼摔的？", P(-1.7, 1.9), C_KEY, .09)]
    if S.at("h1"):
        VGroup(*out[1:]).shift(DOWN * .6)
    if S.at("h11", "h12"):
        for m in out[1:]:
            m.pass_ok = True            # 腳本從頒獎臺上摔下來，本來就會擦過臺子
    return out


# ============================ sc02 切菜比賽 ============================
def sc02(k):
    S = Seq("sc02", k)
    out = [kitchen_bg(C_BUG, P(-3, 1))]
    NM = ((-2.6, 26.9, "GPT-4o", "−26.9"), (.6, 24.3, "GPT-5.4-mini", "−24.3"), (3.8, 19.8, "GPT-4.1", "−19.8"))
    if S.at("b1"):
        for x in (-3.6, 0, 3.6):
            out += [agent(P(x, -.95), 1.05, "bad", "stand"), quiet(Polygon(P(x - .75, .82), P(x + .75, .82), P(x + .95, -.27), P(x - .95, -.27)).set_fill(C_BUG, .95).set_stroke("#E4D4FF", 3)), quiet(Circle(radius=.2).set_stroke(C_BUG, 8).move_to(P(x, 1.0)))]
        out += [counter(-2.35), lbl("三款都是 OpenAI", P(0, 1.75), C_WHITE, .062)]
    elif S.at("b2"):
        out += [counter(-2.0), agent(P(-2.9, -.45), 1.3, "sweat", "shrug"), stampit("天生不適合？", P(2.4, .1), C_KEY, -9, .11)]
    elif S.at("b3"):
        out += [counter(-1.75, -6.1, -.5), counter(-1.75, .5, 6.1), agent(P(-4.7, -.35), 1.05, "happy", "stand", True), agent(P(4.7, -.35), 1.05, "sweat", "stand", True),
                VGroup(knife(P(-2.1, .15), .95, angle=-12)), carrot(P(-2.0, -1.35), 1.1, 3), VGroup(knife(P(1.9, .15), .95, True, angle=-12)), carrot(P(2.0, -1.35), 1.1, 0), lbl("刀套沒拆", P(1.7, 1.75), C_BUG, .06)]
    elif S.at("b4"):
        out += [counter(-1.75, .5, 6.1), agent(P(4.7, -.35), 1.05, "bad", "shrug", True), VGroup(knife(P(1.9, -.02), .95, True, angle=-12)), carrot(P(2.0, -1.35), 1.1, 0),
                VGroup(box(3.1, .95, "#CDBB95", "#F4EAD5", 1, P(1.55, 1.78), .1, 3), B("不會切菜", .044, "#7A2E2E").move_to(P(1.3, 1.78)), cross(P(2.62, 1.78), "#C23B3B", 1.1))]
    elif S.at("b5"):
        out += [*[VGroup(terminal(P(x, -.45), 3.5, 3.3, (), EDGE), bug(P(x, -.75), 1.45)) for x in (-4.1, 0, 4.1)], lbl("同一個 Bug", P(0, 2.05), C_BUG, .07)]
    elif S.at("b6"):
        a = VGroup(box(11.6, 1.5, C_BUG, CARD_BG2, 1, P(0, .55), .16, 3))
        r = VGroup(mono("a = f1(x)", 34, C_WHITE, True), mono("\\n", 44, C_BUG, True), mono("b = f2(a)", 34, C_WHITE, True), mono("\\n", 44, C_BUG, True), mono("print(b)", 34, C_WHITE, True)).arrange(RIGHT, buff=.16).move_to(P(0, .55))
        a.add(*r)
        b = VGroup(box(4.6, 2.0, C_GOOD, CARD_BG2, 1, P(1.6, -1.6), .16, 3))
        c = VGroup(*[mono(t, 28, C_WHITE, True) for t in ("a = f1(x)", "b = f2(a)", "print(b)")]).arrange(DOWN, aligned_edge=LEFT, buff=.2).move_to(P(1.3, -1.6))
        b.add(*c)
        out += [a, b, lbl("字面的 \\n", P(-3.9, 1.85), C_BUG, .058), lbl("真的斷行", P(-2.7, -1.6), C_GOOD, .058)]
    elif S.at("b7"):
        st = VGroup(box(7.6, 1.25, C_BUG, CARD_BG2, 1, P(-2.2, -.3), .16, 3))
        st.add(*VGroup(mono("a = f1(x)", 25, C_WHITE, True), mono("\\n", 34, C_BUG, True), mono("b = f2(a)", 25, C_WHITE, True), mono("\\n", 34, C_BUG, True), mono("print(b)", 25, C_WHITE, True)).arrange(RIGHT, buff=.12).move_to(P(-2.3, -.3)))
        out += [counter(-2.0), st, machine(P(3.2, -.45), 1.25, "bad"), VGroup(box(3.5, 1.0, C_BAD, "#2A1018", 1, P(-3.6, 1.6), .12, 3), mono("SyntaxError", 32, C_BAD, True).move_to(P(-3.6, 1.6))), big("0 分", P(3.2, 1.95), C_BAD, .13)]
        out[2].pass_ok = out[3].pass_ok = True
    elif S.at("b8"):
        out += [counter(-2.15), agent(P(-3.4, -.85), 1.15, "neutral", "point"), paper(P(1.2, -.05), 3.7, 4.1, "BFCL v4", 5, .06), lbl("考會不會叫工具", P(-3.4, 1.5), C_WHITE, .058)]
    elif S.at("b8a"):
        out += [counter(-2.15), VGroup(paper(P(-2.6, -.35), 3.3, 3.5, "JSON", 4, .065)), VGroup(paper(P(2.6, -.35), 3.3, 3.5, "寫 Code", 4, .065)), lbl("309 題，各考一次", P(0, 2.15), C_WHITE, .062)]
    elif S.at("b8b"):
        out.append(zero(1.55))
        for x, v, n, val in NM:
            h = v * .083
            out.append(VGroup(Rectangle(width=2.3, height=h).set_fill(C_BUG, .95).set_stroke(width=0).move_to(P(x, 1.51 - h / 2)), T(n, .042, C_WHITE).move_to(P(x, 1.92)), VGroup(quiet(Line(P(x, 1.51 - h), P(x, 1.51 - h - .3)).set_stroke(C_SUB, 5)), bug(P(x, 1.51 - h - .84), .85, "#8B5CF6")),
                              B(val, .062, DARK_BG).move_to(P(x, 1.51 - h / 2))))
        out.append(foot("BFCL v4 子集・309 題・PTC 比 JSON（百分點）"))
    elif S.at("b9", "b9a"):
        z = S.at("b9a")
        hs = (.12, .24, .1, .2, .14, .05, -26.9 * .105, -24.3 * .105, -19.8 * .105, .05, .05, 4.2 * .105, 10.6 * .105, .78)      # 同一比例：1 個百分點＝0.105；只有標名的三根是真實數字，其餘高低示意
        xs = [-4.4 + .63 * n for n in range(14)]
        zl = zero(1.0, -4.9)
        zl[1].move_to(P(-5.55, 1.0))
        out.append(zl)
        out.append(VGroup(*[quiet(Rectangle(width=.46, height=abs(v)).set_fill(C_PTC, .95).set_stroke(width=0).move_to(P(x, 1.0 + v / 2))) for x, v in zip(xs, hs) if v > 0]))
        if z:
            out += [VGroup(arrow(P(5.1, -1.3), P(5.1, .7), C_KEY, 13)), lbl("拿掉三個", P(0, -1.0), C_BUG, .075), lbl("平均", P(5.1, -1.75), C_KEY, .06)]
        else:
            out += [VGroup(*[quiet(Rectangle(width=.46, height=-v).set_fill(C_BUG, .95).set_stroke(width=0).move_to(P(x, 1.0 + v / 2))) for x, v in zip(xs, hs) if v < 0]),
                    VGroup(arrow(P(5.1, .7), P(5.1, -1.3), C_KEY, 13)), lbl("平均", P(5.1, -1.75), C_KEY, .06)]
    elif S.at("b10"):
        out += [zero(-.35), *[trav(VGroup(chip(P(-2.7 + 1.75 * i, .15 + dy), 1.75, C_PTC))) for i, dy in enumerate((0, .3, 0, .4, .22))], lbl("Anthropic 五款", P(.8, 1.75), C_PTC, .06), lbl("打平或小贏", P(.8, -1.35), C_WHITE, .07)]
    elif S.at("b11"):
        y0, kk = -1.7, .33
        band = VGroup(Rectangle(width=6.6, height=(10.6 - 4.2) * kk).set_fill(C_PTC, .18).set_stroke(C_PTC, 3).move_to(P(.6, y0 + 7.4 * kk)), *[chip(P(.6 + (i - 1) * 2.0, y0 + 7.4 * kk), 1.75, C_PTC) for i in range(3)])
        out += [zero(y0, -5.4, 5.6), band, big("+10.6", P(-4.1, y0 + 10.6 * kk), C_PTC, .062), big("+4.2", P(-4.0, y0 + 4.2 * kk), C_PTC, .062), lbl("GPT-5.6 三款", P(.6, 2.45), C_WHITE, .055), foot("BFCL v4 子集・309 題・PTC 比 JSON（百分點）")]
    else:
        Y = lambda x: -1.9 + (x + 6) * .1
        road = quiet(Polygon(P(-6.1, Y(-6.1)), P(6.1, Y(6.1)), P(6.1, Y(6.1) - .5), P(-6.1, Y(-6.1) - .5)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3))
        out += [road, *[agent(P(x, Y(x) + 1.35 * s), s, m, p_) for x, s, m, p_ in ((-4.6, .7, "sweat", "shrug"), (-1.4, .85, "neutral", "stand"), (2.2, .95, "happy", "cheer"))], quiet(bug(P(.15, Y(-1.4) + 1.05), 1.0)), lbl("看世代和 Bug", P(1.3, 2.35), C_GOOD, .065),
                VGroup(quiet(Line(P(5.2, Y(5.2)), P(5.2, 1.0)).set_stroke("#8B6B45", 9)), box(1.75, .85, "#8B6B45", "#3A2B18", 1, P(5.15, .75), .1, 3), B("廠牌", .05, C_SUB).move_to(P(5.15, .75)), cross(P(5.15, .75), C_BAD, 3.0))]
    return out


# ============================ sc03 點菜單與懸崖 ============================
def sc03(k):
    S = Seq("sc03", k)
    out = [kitchen_bg(C_JSON, P(3, 1))]
    if S.at("c1"):
        out += [scale_(P(0, .1), slip(ORIGIN, 1.3, rows=2), sheet(ORIGIN, .78), .035, 6.4), lbl("PTC 打平或小贏", P(0, 2.55), C_WHITE, .06)]
    elif S.at("c2"):
        out += [quiet(Polygon(P(-5.8, 1.0), P(5.8, -1.1), P(5.8, -2.2), P(-5.8, -2.2)).set_fill("#22304A", 1).set_stroke("#5C6F92", 3)), trav(slip(P(-1.2, 1.02), 1.15, rows=2, angle=-10.3)), agent(P(4.6, .5), .95, "neutral", "stand"), lbl("慢慢變差？", P(-1.2, 2.45), C_WHITE, .06)]
    elif S.at("c2b"):
        out += [VGroup(data_card(P(-3.0, -.4), 2.0), B("訂單", .055, C_WHITE).move_to(P(-3.0, -1.67))), arrow(P(-1.8, -.4), P(1.8, -.4), C_KEY, 9), lbl("單號", P(0, .25), C_KEY, .055), VGroup(data_card(P(3.0, -.4), 2.0), B("物流", .055, C_WHITE).move_to(P(3.0, -1.67))), lbl("一步接一步", P(0, 1.75), C_WHITE, .075)]
    elif S.at("c2c"):
        g = VGroup(*[arrow(P(-2.6, -.35), P(2.9, 1.35 - .72 * i), C_KEY, 5) for i in range(6)])
        out += [agent(P(-4.2, -.6), 1.2, "happy", "point"), g, VGroup(*[data_card(P(3.6 + (i % 2) * 0, 1.35 - .72 * i), .68) for i in range(6)]), lbl("並行＝一次全發", P(-2.9, 1.9), C_KEY, .07)]
    elif S.span("c3", "c4"):
        n = S.at("c3")
        out += [agent(P(-3.6, -.8), 1.15, "happy" if n else "sweat", "hold", True), order(P(.9, .5), 3.0, 3.7, 10) if n else order(P(.9, .5), 3.0, 3.7, 40, 13), lbl("10 道", P(4.3, .4), C_WHITE, .09) if n else lbl("一直加", P(4.3, .4), C_JSON, .09)]
    elif S.at("c5"):
        g = order(P(-1.0, .3), 3.2, 3.05, 40, 7)
        out += [g, stampit("作廢", P(-1.0, .35), "#D92F45", -14, .12, "#F4EAD5", .92)]
    elif S.span("c6", "c6b"):
        n = S.at("c6")
        xs = np.linspace(-1.9, 4.6, 5) if n else [-1.9, -.4, 1.0, 2.2, 3.2]
        out += [counter(-1.9), agent(P(-4.6, -.6), 1.05, "neutral" if n else "bad", "hold"), *[slip(P(x, -.9 + (0 if n else (.0, .0, .12, .35, .8)[i])), .72, rows=2, angle=0 if n else (0, 0, 5, 14, 26)[i]) for i, x in enumerate(xs)]]
        for i, m in enumerate(out[-5:]):
            m.overlap_ok = False if n else i > 1
            m.pass_ok = True
        if n:
            out.append(lbl("一條一條全列出來", P(1.35, .95), C_JSON, .058))
        else:
            out += [VGroup(Rectangle(width=.75, height=4.0).set_fill("#5B2A33", 1).set_stroke(C_BAD, 4).move_to(P(4.3, .1)), quiet(VGroup(*[Line(P(3.93, y), P(4.67, y)).set_stroke(C_BAD, 2, .6) for y in np.arange(-1.4, 2.0, .5)]))), lbl("回應長度上限", P(1.3, 1.85), C_BAD, .058)]
    elif S.at("c7"):
        dots = VGroup(*[Dot(P(1.7 + r * np.cos(a), -.05 + r * np.sin(a)), radius=.075, color=C_PTC) for r, m in ((1.85, 28), (2.15, 34), (2.45, 38)) for a in np.linspace(0, TAU, m, endpoint=False)])
        e_ = P(1.7 + 1.45 * np.cos(PI * .62 - PI * 1.72), -.05 + 1.45 * np.sin(PI * .62 - PI * 1.72))
        t_ = P(np.sin(PI * .62 - PI * 1.72), -np.cos(PI * .62 - PI * 1.72))
        n_ = P(-t_[1], t_[0])
        loop = quiet(VGroup(Arc(radius=1.45, start_angle=PI * .62, angle=-PI * 1.72, arc_center=P(1.7, -.05)).set_stroke(C_KEY, 8),
                            Polygon(e_ + t_ * .42, e_ + n_ * .24, e_ - n_ * .24).set_fill(C_KEY, 1).set_stroke(width=0)))
        out += [quiet(dots), loop, trav(sheet(P(1.7, -.05), .72, n=4)), agent(P(-4.5, -.6), 1.1, "happy", "point"), lbl("一個迴圈", P(-4.3, 1.75), C_PTC, .065)]
    elif S.at("c8"):
        out += [counter(-2.0), coins(P(-2.2, -1.95), 11, 1.45), trav(sheet(P(1.6, -.6), 1.1)), agent(P(4.6, -.7), 1.0, "flat", "shrug"), lbl("介面檔＝固定入場費", P(0, 2.1), C_KEY, .06)]
    elif S.at("c9"):
        out += [counter(-2.0), agent(P(-3.4, -.55), 1.25, "wow", "hold"), VGroup(*[slip(P(1.0 + .3 * i, -1.45 + .5 * i), .85, rows=1) for i in range(6)]), lbl("Claude Sonnet 5", P(-3.4, 1.75), C_WHITE, .055), lbl("全部發齊了嗎？", P(3.2, 2.35), C_KEY, .058)]
        out[3].pass_ok = True
    elif S.span("c9b", "c11"):
        ns = () if S.at("c9b") else ((70, -.0),) if S.at("c10") else ((70, -.3), (72, .3), (100, 0))
        out += [axes_n(), *[T(str(n), .042, C_SUB).move_to(P(nx(n) + d, AY0 - .38)) for n, d in ns], T("並行次數", .040, C_SUB).move_to(P(-3.55, AY0 + .38))]
        if S.at("c9b"):
            out += [lbl("發齊率", P(-4.4, 2.5), C_WHITE, .048), big("？", P(.6, .1), C_KEY, .2)]
        if S.at("c10"):
            out.append(trav(slip(P(nx(70) + .1, 2.27), .62, rows=2)))
        if S.at("c10b"):
            out.append(trav(slip(P(nx(87) + .35, .75), .62, rows=2, angle=-40)))
        if S.on("c10"):
            out.append(series([(2, 100), (70, 100)], C_JSON, 9))
            out.append(lbl("JSON", P(nx(30), 1.2), C_JSON, .055) if not S.at("c11") else lbl("JSON", P(nx(30), 1.05), C_JSON, .055))
        if S.on("c10b"):
            out.append(series([(70, 100), (72, 75), (100, 0)], C_JSON, 9, True))
            out.append(big("75%", P(nx(72) - .85, ny(75) - .25), C_JSON, .065))
        if S.at("c10b"):
            out.append(big("0%", P(nx(100) + .95, ny(0) + .55), C_JSON, .085))
        if S.at("c11"):
            s2 = series([(2, 100), (100, 100)], C_PTC, 20)
            out.insert(3, s2)
            out += [trav(sheet(P(nx(100), 2.33), .38)), lbl("PTC 100%", P(nx(72), 2.3), C_PTC, .06)]
        out.append(foot("Claude Sonnet 5・有沒有把該發的呼叫發齊"))
    elif S.at("c12"):
        g = chips14(-1.0, 1.15, on=lambda i: i == 3, col=lambda i: C_JSON, dx=1.5, dy=1.45)
        out += [quiet(Polygon(P(-.35, 4.2), P(.35, 4.2), P(.62, -.75), P(-.62, -.75)).set_fill(C_KEY, .16).set_stroke(width=0)), g, lbl("只在 Sonnet 5 量到", P(3.7, 1.7), C_KEY, .056)]
    elif S.at("c13"):
        cliff = lambda x, w: VGroup(Polygon(P(x - w, .3), P(x, .3), P(x - .18, -.8), P(x + .1, -1.4), P(x - .1, -2.35), P(x - w, -2.35)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3.4))
        out += [cliff(-2.9, 3.0), trav(slip(P(-1.75, -1.55), .85, rows=2, angle=-32)), arrow(P(-2.2, .35), P(-1.95, -.65), C_JSON, 5), lbl("Sonnet 5", P(-4.4, .85), C_JSON, .052),
                quiet(Polygon(P(.7, .3), P(6.1, .3), P(6.1, -2.35), P(.7, -2.35)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3.4)), agent(P(4.2, 1.32), .76, "happy", "cheer"), lbl("GPT-5.6-Sol 沒崩", P(3.4, -.55), C_GOOD, .052), T("並行 100 次", .042, C_SUB).move_to(P(3.4, -1.35))]
    elif S.at("c14"):
        out += [counter(-2.0), coins(P(-3.9, -1.95), 8, 1.25), coins(P(3.9, -1.95), 8, 1.25, C_KEY), lbl("JSON", P(-3.9, .75), C_JSON, .065), lbl("PTC", P(3.9, .75), C_PTC, .065), agent(P(0, -.72), 1.0, "think", "shrug"), lbl("幾次開始省？", P(0, 2.0), C_KEY, .075)]
    elif S.at("c15"):
        out += [quiet(Rectangle(width=5.1, height=.7).set_fill(C_JSON, .9).set_stroke(width=0).move_to(P(-3.4, -1.0))), quiet(Rectangle(width=6.8, height=.7).set_fill(C_PTC, .9).set_stroke(width=0).move_to(P(2.6, -1.0))),
                VGroup(quiet(Line(P(-.82, -1.7), P(-.82, .75)).set_stroke(C_KEY, 9)), pill("約 26 次", C_KEY, P(-.82, 1.25), .062, .3)), lbl("JSON 省", P(-3.7, -.1), C_JSON, .065), lbl("PTC 省", P(2.9, -.1), C_PTC, .065),
                VGroup(*[data_card(P(-4.4 + .55 * i, 1.3), .52) for i in range(3)]), VGroup(*[data_card(P(1.15 + .5 * (i % 10), .85 + .6 * (i // 10)), .52) for i in range(40)]), T("並行次數 →", .042, C_SUB).move_to(P(4.7, -1.85))]
    elif S.at("c16"):
        k_ = 3.35 / 5097
        g = VGroup()
        for x, v, c, t, nm in ((-2.4, 5097, C_JSON, "5,097", "JSON"), (2.4, 3535, C_PTC, "3,535", "PTC")):
            n = round(v / 300)
            hh = v * k_ / n
            g.add(VGroup(*[RoundedRectangle(corner_radius=.06, width=1.9, height=hh).set_fill(c, 1 if i % 2 else .8).set_stroke(DARK_BG, 1.5).move_to(P(x, -1.95 + hh * (i + .5))) for i in range(n)],
                         B(t, .075, c).move_to(P(x, -1.95 + v * k_ + .42)), B(nm, .046, C_WHITE).move_to(P(x, -2.32))))
        out += [*g, quiet(Line(P(-4.4, -1.97), P(4.4, -1.97)).set_stroke("#5C6F92", 4)), T("並行 48 次", .044, C_SUB).move_to(P(5.1, 1.95)), T("Token 總用量", .044, C_SUB).move_to(P(5.05, 1.3))]
    elif S.at("c17"):
        zig = VGroup(arrow(P(-3.6, .6), P(-2.2, .6), C_JSON, 13))           # 還在問問題：兩邊都剛起跑，答案留給下一拍
        out += [trav(slip(P(-4.9, .6), .95, rows=2)), zig, trav(sheet(P(-4.9, -1.5), .78)), arrow(P(-3.6, -1.5), P(-2.2, -1.5), C_PTC, 13), quiet(DashedLine(P(3.4, 1.5), P(3.4, -2.3), dash_length=.16).set_stroke(C_WHITE, 6)), lbl("終點", P(4.5, -.4), C_WHITE, .055), lbl("連鎖任務，誰比較快？", P(0, 2.2), C_WHITE, .065)]
    elif S.at("c17b"):
        out += [tbar(-3.6, 1.6, 7.6, C_JSON), tbar(-3.6, .55, 3.8, C_PTC), lbl("JSON", P(-4.9, 1.6), C_JSON, .05), lbl("PTC", P(-4.9, .55), C_PTC, .05), lbl("約一半", P(1.4, .55), C_PTC, .06),
                chips14(-1.45, .95, on=lambda i: i != 13, col=lambda i: C_PTC, dx=1.15, dy=.95), lbl("13／14", P(5.2, -1.2), C_WHITE, .06), foot("連鎖呼叫的完成時間")]
    else:
        out += [tbar(-3.6, 1.35, 3.3, C_JSON, .8), tbar(-3.6, .05, 3.3 * 2.8, C_PTC, .8), lbl("JSON", P(-4.9, 1.35), C_JSON, .05), lbl("PTC", P(-4.9, .05), C_PTC, .05), quiet(DashedLine(P(-.3, 2.1), P(-.3, -.55), dash_length=.14).set_stroke(C_WHITE, 5)), big("2.8 倍", P(4.4, -.95), C_PTC, .095), agent(P(-4.3, -1.65), .72, "sweat", "shrug"), lbl("GPT-5 反而變慢", P(-.6, -1.55), C_WHITE, .06), foot("連鎖呼叫的完成時間")]
    if S.at("c1", "c2"):
        VGroup(*out[1:]).shift(DOWN * (1.0 if S.at("c1") else .75))
    return out


# ============================ sc04 面試考場與四個坑 ============================
def hole(x, n, on, s=1.0, y=-1.65):
    g = VGroup(Ellipse(width=2.3 * s, height=.75 * s).set_fill("#020409", 1).set_stroke(C_TRAP if on else "#4B5F82", 6 if on else 3).move_to(P(x, y)))
    g.add(B(str(n), .075 if on else .05, C_TRAP if on else GREY).move_to(P(x, y + .95 * s)))
    return g


def call(t, pos, col=C_WHITE, stroke=EDGE, w=2.5, h=.95, size=32):
    p = np.array(pos, dtype=float)
    return VGroup(box(w, h, stroke, CARD_BG2, 1, p, .14, 3), mono(t, size, col, True).move_to(p))


def sc04(k):
    S = Seq("sc04", k)
    out = [kitchen_bg(C_TRAP, P(-3, 1))]
    if S.at("d1"):
        out += [chain(-1.35, 5, -4.8, 4.8, C_SUB, w=1.35), trav(slip(P(-3.7, .7), 1.15, rows=2)), trav(sheet(P(3.7, .7), .8)), VGroup(box(3.3, 1.5, C_KEY, "#1A2233", 1, P(0, .55), .18, 4), B("？ : ？", .1, C_KEY).move_to(P(0, .55))), lbl("步驟一多，誰比較準？", P(0, 2.3), C_WHITE, .062)]
    elif S.at("d1a"):
        out += [counter(-1.75)]
        for i, (x, a_) in enumerate(((-4.3, "答案 A"), (0, "答案 B"), (4.3, "？"))):
            out.append(VGroup(box(2.5, 1.7, C_TRAP, CARD_BG2, 1, P(x, -.8), .16, 4), B(f"第 {i + 1} 步", .055, C_WHITE).move_to(P(x, -.8))))
            if i < 2:
                out.append(VGroup(arrow(P(x + 1.4, -.8), P(x + 2.9, -.8), C_KEY, 9), call(a_, P(x + 2.15, .55), C_KEY, C_KEY, 1.75, .85, 24)))
        out.append(lbl("前一步的答案，餵給下一步", P(0, 1.95), C_WHITE, .064))
    elif S.at("d13"):
        out += [counter(-2.2), paper(P(-3.6, -.15), 3.6, 4.0, "論文摘要", 4, .055)]
        for t_, y in (("數據在哪？", .9), ("題數夠嗎？", -1.0)):
            out.append(VGroup(box(5.4, 1.35, C_KEY, CARD_BG2, 1, P(2.4, y), .16, 4), B(t_, .075, C_WHITE).move_to(P(2.4, y))))
    elif S.at("d1b"):
        out += [paper(P(-1.6, -.15), 4.0, 4.1, "考卷", 5, .06), lens(P(-1.0, -.35), .95, (1, -.75)), agent(P(3.2, -.85), 1.15, "wow", "stand", flip=True), lbl("怎麼考的？", P(3.2, 1.5), C_KEY, .08)]
        out[2].pass_ok = True
    elif S.at("d2"):
        out += [counter(-2.2), clipboard(P(.6, -.1), 3.4, 3.9, 4, 3), agent(P(-3.5, -.8), 1.15, "neutral", "point"), plane(P(4.4, .7), .95), lbl("訂機票表單", P(-3.4, 1.75), C_WHITE, .058)]
    elif S.at("d3"):
        out += [counter(-2.2), clipboard(P(-2.9, -.2), 3.1, 3.7, 4, 4), plane(P(2.6, .45), 1.75, ghost=True), lbl("沒真的訂", P(2.6, -1.35), C_BAD, .07)]
    elif S.at("d3b"):
        out += [*[hole(x, i + 1, True) for i, x in enumerate((-4.4, -1.8, 1.8, 4.4))], lbl("考法的限制", P(-3.1, 1.1), C_WHITE, .062), lbl("論文補上的洞", P(3.1, 1.1), C_GOOD, .062), quiet(DashedLine(P(0, 1.5), P(0, -2.2), dash_length=.16).set_stroke("#5C6F92", 4)), lbl("四個陷阱", P(0, 2.3), C_TRAP, .075)]
        for m in out[3:5]:
            m[0].set_fill(C_GOOD, .28).set_stroke(C_GOOD, 6)
            m[1].set_color(C_GOOD)
    elif S.at("d4"):
        out += [pits(1), counter(-2.15), agent(P(-3.4, -.85), 1.15, "wow", "point"), paper(P(1.2, -.05), 3.7, 4.1, "309 題", 5, .065)]
    elif S.at("d5"):
        out += [pits(1), call("f1(x)", P(-3.4, .75), C_JSON, C_JSON, 2.9, 1.0, 38), call("f1(x)", P(-3.4, -1.05), C_WHITE, C_GOOD, 2.9, 1.0, 38), big("＝", P(-3.4, -.15), C_GOOD, .07), check(P(-1.1, -.15), C_GOOD, 2.6), T("標準答案", .042, C_SUB).move_to(P(-3.4, -1.95)),
                machine(P(2.2, -.2), 1.1, "ok"), arrow(P(3.75, -.2), P(4.45, -.2), C_SUB, 7), fade(data_card(P(5.2, -.2), 1.35), .45), lbl("結果沒人看", P(3.6, 1.7), C_TRAP, .062)]
    elif S.at("d5b"):
        out += [pits(1), *[VGroup(box(3.6, 2.6, c, "#121C2E", 1, P(x, -.55), .2, 3.6), B(t, .055, C_WHITE).move_to(P(x, .2)), check(P(x, -1.0), C_GOOD, 2.4) if ok else B("？", .11, C_KEY).move_to(P(x, -1.0))) for x, t, c, ok in ((-2.5, "格式對不對", C_GOOD, True), (2.5, "事情做完沒", C_KEY, False))], lbl("只能說明一半", P(0, 1.65), C_TRAP, .068)]
    elif S.at("d6"):
        out += [pits(2), cave(P(2.6, -.4), 1.2), agent(P(-3.4, -.8), 1.15, "wow", "shrug"), lbl("不做真運算", P(-1.6, 1.5), C_TRAP, .068)]
    elif S.at("d6a", "d6b"):
        z = S.at("d6b")
        out += [pits(2), agent(P(-4.6, -.8), 1.1, "wow" if z else "happy", "point"), cave(P(3.95, -.5), 1.1), call("12 + 7", P(-.4, .85), C_WHITE, C_TRAP), arrow(P(-3.0, .1), P(1.7, .1), C_TRAP, 6)]
        if z:
            out += [arrow(P(1.7, -.45), P(-3.0, -.45), C_SUB, 6), call("12 + 7", P(-.4, -1.2), C_SUB, EDGE), lbl("沒有給答案", P(-.4, 2.0), C_TRAP, .062)]
    elif S.at("d7"):
        q = P(-.4, -1.0)
        out += [pits(2), call("12 + 7", P(-4.5, -1.0), C_WHITE, C_TRAP), arrow(P(-3.1, -1.0), P(-1.7, -1.0), C_TRAP, 6), agent(q, 1.0, "sweat", "shrug"), saying(q, 1.0, "心算…是 19", 3.1), arrow(P(.9, -1.0), P(2.6, -1.0), C_TRAP, 6), VGroup(call("19", P(4.1, -1.0), C_KEY, C_TRAP), T("填進下一步", .042, C_SUB).move_to(P(4.1, -.15)))]
    elif S.at("d8"):
        g = paper(P(0, -.25), 5.4, 3.9, None, 0)
        g.add(B("考試科目", .045, "#7A6A48").move_to(P(0, 1.2)), B("串接工具", .075, "#A08D68").move_to(P(0, .25)), quiet(Line(P(-1.6, .25), P(1.6, .25)).set_stroke("#C23B3B", 9)), B("心算", .11, "#B4531A").move_to(P(0, -1.05)))
        out += [pits(2), g, foot("論文沒明寫 JSON 那組是否用同一套工具")]
    elif S.at("d9"):
        out += [pits(3), counter(-2.0), agent(P(-4.4, -.68), 1.1, "wow", "hold"), machine(P(4.6, -.55), 1.1, "ok"), call("結果", P(1.75, -.55), C_WHITE, C_PTC, 1.7, 1.0, 28), arrow(P(.7, -.55), P(-3.2, -.55), C_PTC, 7), lbl("PTC 偷看到結果", P(-.6, 1.4), C_TRAP, .064)]
    elif S.at("d9b"):
        q = P(-3.2, -.68)
        out += [pits(3), counter(-2.0), agent(q, 1.1, "happy", "point"), saying(q, 1.1, "改一下", 2.2, side=-1), VGroup(paper(P(1.2, -.55), 2.3, 2.7, "第 1 次", 2)), VGroup(paper(P(4.3, -.55), 2.3, 2.7, "第 2 次", 2)), lbl("免費多考一次", P(2.8, 1.65), C_TRAP, .064)]
    elif S.at("d10"):
        out += [pits(3), counter(-2.0), agent(P(-4.4, -.68), 1.1, "flat", "hold"), shutter(-1.7, True), machine(P(4.6, -.55), 1.1, "ok"), call("結果", P(.1, -.55), C_WHITE, C_PTC, 1.7, 1.0, 28), lbl("Stop Middleware", P(2.6, 2.0), C_TRAP, .062), lbl("跑完就關門", P(1.7, 1.25), C_WHITE, .05)]
    elif S.at("d11"):
        q = P(-2.9, -.75)
        out += [pits(4), counter(-2.1), agent(q, 1.1, "flat", "stand"), saying(q, 1.1, "我記得", 2.4, side=-1), machine(P(3.4, -.55), 1.2, "off"), lbl("跳過工具", P(3.4, 1.55), C_TRAP, .065)]
    elif S.at("d12", "d12b"):
        z = S.at("d12b")
        out += [pits(4), agent(P(-4.9, -.95), .95, "flat" if z else "happy", "stand")]
        for x, t, ok in ((-1.0, "答案對不對", True), (3.6, "真的叫了工具", False)):
            if ok or z:
                g = VGroup(box(3.9, 2.9, C_SUB if ok else C_TRAP, "#121C2E", 1, P(x, -.4), .2, 3.6), B(t, .05, C_WHITE).move_to(P(x, .5)))
                g.add(check(P(x, -.75), C_GOOD, 2.8) if ok else cross(P(x, -.75), C_BAD, 2.8))
                out.append(g)
        out.append(lbl("滿分？", P(-1.0, 1.75), C_WHITE, .065) if not z else lbl("另外算一個分數", P(1.3, 1.75), C_TRAP, .065))
        if not z:
            out.append(quiet(DashedVMobject(RoundedRectangle(corner_radius=.2, width=3.9, height=2.9).move_to(P(3.6, -.4)), num_dashes=50).set_stroke("#4B5F82", 3)))
    elif S.at("d13b"):
        g = VGroup(*[chip(P((i - 6) * .86, -.75), .98, C_BOT) for i in range(13)])
        out += [g, VGroup(chip(P(-.0, 1.15), 1.5, C_BUG), quiet(Line(P(0, 1.55), P(0, 4.5)).set_stroke("#8FA0B8", 5))), lbl("GPT-4.1 異常值", P(3.0, 1.15), C_BUG, .058)]
    elif S.at("d13c"):
        bl = lambda c: VGroup(*[RoundedRectangle(corner_radius=.06, width=.68, height=.5).set_fill(c, 1).set_stroke(width=0).move_to(P((i % 3 - 1) * .78, (i // 3) * .6)) for i in range(6)])
        out += [scale_(P(0, .0), bl(C_JSON), bl(C_PTC), 0, 6.2), RoundedRectangle(corner_radius=.06, width=.68, height=.5).set_fill(C_SUB, 1).set_stroke(width=0).move_to(P(0, .55)), lbl("JSON 贏 6", P(-3.1, 1.85), C_JSON, .062), lbl("PTC 贏 6", P(3.1, 1.85), C_PTC, .062), lbl("平 1", P(0, 1.35), C_SUB, .055), foot("連鎖呼叫・排除 GPT-4.1 後的 13 個模型・多數誤差範圍重疊")]
    elif S.at("d14", "d14b"):
        g = paper(P(-3.0, -.2), 4.6, 4.3, None, 0)
        g.add(B("摘要", .046, "#3B3322").move_to(P(-4.2, 1.45)), B("12 步以上領先", .046, "#3B3322").move_to(P(-3.0, .65)), B("18.8%", .1, "#B4531A").move_to(P(-3.0, -.25)), quiet(VGroup(*[Line(P(-4.8, y), P(-1.2, y)).set_stroke("#A08D68", 6) for y in (-1.2, -1.65)])))
        out.append(g)
        if S.at("d14"):
            out += [agent(P(2.9, -.75), 1.15, "wow", "shrug"), lbl("PTC 大勝？", P(2.9, 1.5), C_WHITE, .068)]
        else:
            g = paper(P(2.4, -.2), 4.4, 4.3, None, 0)
            g.add(B("正文", .046, "#3B3322").move_to(P(1.3, 1.45)), quiet(DashedVMobject(Rectangle(width=3.4, height=2.0).move_to(P(2.4, -.55)), num_dashes=44).set_stroke("#A08D68", 5)), B("找不到", .062, "#B4233A").move_to(P(2.4, -.55)))
            out += [g, agent(P(5.45, -1.2), .72, "sweat", "stand", flip=True)]
    elif S.at("d15"):
        def pile(x, n, col):
            return VGroup(*[Circle(radius=.24).set_fill(col, 1).set_stroke("#0B1220", 3).move_to(P(x + ((k_ % 5) - 2) * .56, -1.85 + .5 * (k_ // 5))) for k_ in range(n)])
        out += [counter(-2.15), pile(-3.6, 17, C_KEY), pile(.4, 14, "#8FA0B8"), lbl("正面", P(-3.6, .75), C_KEY, .06), lbl("反面", P(.4, .75), C_SUB, .06),
                agent(P(4.6, -.82), 1.1, "happy", "cheer"), lbl("多幾枚，就算贏？", P(-1.4, 2.0), C_WHITE, .07), lbl("只有 31～52 題", P(4.3, 1.45), C_WHITE, .05)]
    else:
        out += [quiet(VGroup(Rectangle(width=7.4, height=1.15).set_fill(C_JSON, .32).set_stroke(C_JSON, 4).move_to(P(-.5, .35)), Rectangle(width=7.4, height=1.15).set_fill(C_PTC, .32).set_stroke(C_PTC, 4).move_to(P(.5, -1.1)))),
                Circle(radius=.27).set_fill(C_JSON, 1).set_stroke(C_WHITE, 4).move_to(P(-.5, .35)), Circle(radius=.27).set_fill(C_PTC, 1).set_stroke(C_WHITE, 4).move_to(P(.5, -1.1)), lbl("JSON", P(-5.0, .35), C_JSON, .05), lbl("PTC", P(5.0, -1.1), C_PTC, .05), big("最高 ±16.6 個百分點", P(0, 1.95), C_KEY, .075), lbl("範圍重疊，多半分不出", P(0, -2.2), C_WHITE, .05)]
    if S.at("d13b", "d13c"):
        VGroup(*[m for m in out[1:] if not getattr(m, "chrome", False)]).shift(DOWN * (.55 if S.at("d13b") else .4))
        if S.at("d13c"):
            VGroup(*out[1:-1]).scale(.88, about_point=P(0, 1.2)).shift(DOWN * .22)      # 天秤腳不要壓到底部小字
    if S.at("d14b"):
        for m in out[1:]:
            m.pass_ok = True
    return out


# ============================ sc05 岔路口與產線 ============================
def sc05(k):
    S = Seq("sc05", k)
    out = [kitchen_bg(C_GOOD, P(3, 1))]
    if S.at("e1"):
        rd = quiet(VGroup(Polygon(P(-.7, -2.7), P(.7, -2.7), P(.45, -1.0), P(4.6, .5), P(4.1, 1.1), P(0, -.35), P(-4.1, 1.1), P(-4.6, .5), P(-.45, -1.0)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3)))
        out += [rd, agent(P(0, -.45), 1.05, "think", "shrug"), trav(slip(P(-4.85, 1.95), 1.0, rows=2)), trav(sheet(P(4.85, 1.95), .7)), lbl("JSON", P(-4.7, -.4), C_JSON, .065), lbl("PTC", P(4.7, -.4), C_PTC, .065)]
    elif S.at("e2"):
        out += [belt(-1.3, -6.0, 6.0), *[crate(P(x, -.52), 1.2) for x in (-4.6, -2.3, 0)], machine(P(3.4, .38), 1.25, "ok"), lbl("自動化產線", P(-2.3, 1.7), C_PTC, .068)]
    elif S.at("e3"):
        out += [counter(-2.2), agent(P(-3.0, -.9), 1.15, "think", "hold"), agent(P(3.0, -.9), 1.15, "happy", "hold", flip=True), bubble2(P(-1.6, 1.35), 2.6, 1.2, C_JSON, -1, dots=True), bubble2(P(1.7, .85), 2.6, 1.2, C_SUB, 1, dots=True), lbl("邊做邊商量", P(-4.6, 2.2), C_JSON, .06)]
        out[4].pass_ok = True
    elif S.at("e4"):
        cur = VGroup(Rectangle(width=4.0, height=3.9).set_fill("#3A2440", 1).set_stroke("#8A5A96", 4).move_to(P(3.9, -.15)), quiet(VGroup(*[Line(P(x, 1.75), P(x, -2.05)).set_stroke("#8A5A96", 3, .6) for x in np.arange(2.4, 5.7, .55)])), B("結果？", .075, C_WHITE).move_to(P(3.9, -.1)))
        out += [counter(-2.2), cur, agent(P(-4.6, -.9), 1.1, "flat", "hold"), trav(sheet(P(-1.5, -.4), 1.2)), lbl("先寫好", P(-1.5, 1.75), C_PTC, .068)]
    elif S.at("e5"):
        nd = lambda t, p, c: VGroup(box(2.3, .95, c, "#121C2E", 1, p, .14, 4), mono(t, 34, C_WHITE, True).move_to(p))
        out += [quiet(VGroup(Line(P(-4.9, 0), P(-1.2, 0)), Line(P(-1.2, 0), P(1.9, 1.5)), Line(P(-1.2, 0), P(1.9, -1.5))).set_stroke("#7E90AF", 10)), nd("if", P(3.1, 1.5), C_PTC), nd("else", P(3.1, -1.5), C_PTC), padlock(P(-1.2, .1), 1.9, C_KEY), lbl("不能再改", P(-3.6, 1.55), C_WHITE, .06)]
    elif S.at("e6"):
        wall_ = VGroup(Rectangle(width=1.1, height=4.2).set_fill("#26334B", 1).set_stroke("#5C6F92", 4).move_to(P(1.8, .1)), quiet(Rectangle(width=1.16, height=1.5).set_fill("#04070D", 1).set_stroke(C_GOOD, 4).move_to(P(1.8, -.45))))
        out += [belt(-1.5, -6.0, 6.0), wall_, crate(P(-4.0, -.72), 1.2), crate(P(-1.2, -.72), 1.2), crate(P(4.6, -.72), 1.2), check(P(4.6, .75), C_GOOD, 2.2), lbl("規則明確", P(-2.6, 1.6), C_GOOD, .068)]
        out[1].overlap_ok = True
    elif S.at("e7"):
        out += [VGroup(Rectangle(width=4.2, height=4.0).set_fill("#26334B", 1).set_stroke("#5C6F92", 4).move_to(P(3.8, 0)), *[quiet(RoundedRectangle(corner_radius=.1, width=3.0, height=1.15).set_fill("#04070D", 1).set_stroke(C_SUB, 4).move_to(P(3.8, y))) for y in (1.1, -1.1)], B("退", .07, C_WHITE).move_to(P(3.8, 1.1)), B("不退", .07, C_WHITE).move_to(P(3.8, -1.1))), trav(letter(P(.55, 0), 1.25)), agent(P(-3.6, -.75), 1.05, "sweat", "shrug"), lbl("這封要退款嗎？", P(-2.6, 1.75), C_WHITE, .066)]
    elif S.at("e7b"):
        out += [trav(letter(P(1.6, -.4), 2.6)), stampit("不退", P(1.7, -.4), "#D92F45", -12, .12, "#F4EAD5", .94), agent(P(-3.6, -.75), 1.05, "wow", "shrug"), lbl("判得太武斷", P(1.6, 2.0), C_WHITE, .07)]
    elif S.at("e8"):
        out += [belt(-1.4, -6.0, 2.6), *[data_card(P(x, -.62), 1.2) for x in (-4.9, -3.0, -1.1)], door(P(4.3, -.1), C_PTC, "PTC", 1.2), arrow(P(.4, -.6), P(2.4, -.6), C_PTC, 10), lbl("轉資料、串 API", P(-2.4, 1.5), C_WHITE, .068)]
    elif S.at("e9"):
        q = P(1.55, -1.0)
        out += [counter(-2.05, -6.1, 2.6), trav(letter(P(-3.4, -1.35), 1.2)), arrow(P(-2.2, -1.3), P(.4, -1.3), C_JSON, 10), agent(q, .78, "think", "stand"), saying(q, .78, None, 2.0, .9, C_JSON), door(P(4.3, -.1), C_JSON, "JSON", 1.2), lbl("看內容拿捏", P(-3.4, 1.4), C_WHITE, .068)]
    elif S.at("e9b"):
        R = 1.25
        arcs = VGroup()
        for k0 in range(3):
            a0 = PI / 2 - TAU / 3 * k0 - .52
            a1 = a0 - TAU / 3 + 1.04
            e_ = P(R * 1.9 * np.cos(a1), R * np.sin(a1) - .35)
            c_ = [P(R * 1.9 * np.cos(t), R * np.sin(t) - .35) for t in np.linspace(a0, a1, 14)]
            arcs.add(arrow(c_[-2] - (c_[-1] - c_[-2]) * .6, e_, C_PTC, 7), quiet(VMobject().set_points_smoothly(c_[:-1]).set_stroke(C_PTC, 7)))
        out += [quiet(arcs), trav(sheet(P(0, 1.25), .72)), lbl("看結果", P(2.7, -1.05), C_WHITE, .06), lbl("改一版", P(-2.7, -1.05), C_WHITE, .06), lbl("PTC 多來幾輪", P(-4.3, 1.9), C_PTC, .062)] 
    elif S.at("e10"):
        g = VGroup(*[data_card(P(-5.5 + .72 * (i % 8), 1.0 - .85 * (i // 8)), .72) for i in range(32)])
        out += [g, arrow(P(.35, -.2), P(2.2, -.2), C_PTC, 13), door(P(4.3, -.1), C_PTC, "PTC", 1.2), lbl("超過約 26 次", P(-3.0, 2.15), C_KEY, .066)]
    else:
        out += [quiet(Polygon(P(-6.1, -.6), P(1.6, -.6), P(1.4, -1.5), P(1.65, -2.6), P(-6.1, -2.6)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3.4)), quiet(Polygon(P(-2.65, .5), P(1.6, .55), P(1.6, -.6), P(-2.0, -.6)).set_fill(C_KEY, .26).set_stroke(width=0)), quiet(RoundedRectangle(corner_radius=.06, width=.36, height=.5).set_fill(C_KEY, 1).set_stroke("#FFF3C4", 3).move_to(P(-2.8, .5))), agent(P(-3.9, .75), 1.0, "wow", "point"), quiet(Line(P(1.6, -.6), P(1.6, -2.6)).set_stroke(C_KEY, 7)), lbl("先找出斷崖", P(3.7, -.3), C_KEY, .075)]
    return out


# ============================ sc06 回到整間廚房 ============================
def sc06(k):
    S = Seq("sc06", k)
    out = [kitchen_bg(C_KEY, P(0, 1.5))]
    if S.at("z5"):
        out += [plumb_at(P(0, .6), .62), lbl("完整文章在說明欄", P(0, -1.9), C_WHITE, .06)]
        out[-1].chrome = True           # 錘錘不參加重心計算，字就不該單獨被算成偏下
        return out
    st = 0 if S.span("z1", "z2") else (1 if S.at("z3") else 2)
    out.append(counter(-1.75))
    X = (-4.2, 0, 4.2)
    a = VGroup(quiet(Line(P(-5.75, .35), P(-2.65, .35)).set_stroke(C_SUB, 3)))
    hs = (.05, .1, .04, .08, .05, .06, -1.5, -1.35, -1.1, .07, .04, .23, .59, .4)      # 同一比例：26.9 → 1.5；GPT-5.6 三款在 4.2～10.6 之間
    for i, h in enumerate(hs):
        a.add(quiet(Rectangle(width=.16, height=abs(h)).set_fill(C_PTC if h > 0 else C_BUG, .95).set_stroke(width=0).move_to(P(-5.6 + .215 * i, .35 + h / 2))))
    if S.at("z2"):
        a.add(VGroup(arrow(P(-2.65, -.05), P(-2.65, -.85), C_KEY, 9), B("平均", .046, C_KEY).move_to(P(-2.75, -1.15))))
    b = VGroup(Polygon(P(-1.6, .55), P(.15, .55), P(0, -.4), P(.2, -1.7), P(-1.6, -1.7)).set_fill("#26334B", 1).set_stroke("#5C6F92", 3.4), slip(P(1.0, -.85), .6, rows=1, angle=-30), quiet(agent(P(-.75, 1.2), .48, "wow", "shrug")))
    c = VGroup(crate(P(3.4, -.65), 1.0), quiet(RoundedRectangle(corner_radius=.12, width=1.3, height=.26).set_fill("#2A364D", 1).set_stroke("#5C6F92", 3).move_to(P(3.4, -1.3))), letter(P(5.05, -1.05), .85), bubble2(P(5.05, .25), 1.25, .75, C_JSON, -1, dots=True).scale(.95), quiet(arrow(P(3.4, 0), P(3.4, .75), C_PTC, 6)))
    for i, (g, t) in enumerate(((a, "先拆異常值"), (b, "先測斷崖"), (c, "看任務選"))):
        g.travel = False
        if i > st:
            fade(g, .22)
        elif i < st:
            fade(g, .5)
        out.append(g)
        if i <= st:
            out.append(lbl(t, P(X[i], -2.3), C_WHITE if i == st else C_SUB, .054))
            out.append(big(str(i + 1), P(X[i], 2.2), C_KEY if i == st else GREY, .085))
    return out


BUILDERS = {f"sc{i:02d}": f for i, f in enumerate((sc01, sc02, sc03, sc04, sc05, sc06), 1)}


class Storyboard(Board):
    ONLY = os.environ.get("BOARD_ONLY", "")

    def construct(self):
        self.camera.background_color = DARK_BG
        if os.environ.get("BOARD_PART"):
            _k.ODIR = _k.ODIR / "board-parts" / self.ONLY
        for sc in _k._SCRIPT["scenes"]:
            if self.ONLY and sc["id"] not in self.ONLY.split(","):
                continue
            for k, s in enumerate(sc["sentences"]):
                self.clear()
                self.add(*BUILDERS[sc["id"]](k))
                self.beat(f"{s['id']}-{sc['id']}", NOTE[s["id"]], cam=CAMS.get(s["id"], CAM))
