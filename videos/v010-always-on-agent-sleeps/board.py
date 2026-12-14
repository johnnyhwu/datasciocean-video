"""v010 靜態分鏡：每句一拍，Dark Terminal Bento 獨立章節舞臺（鏡頭 UP*0.95、寬 14）。

渲染與拼圖：
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" YTV_VIDEO=v010-always-on-agent-sleeps \
    PYTHONPATH=lib:videos/v010-always-on-agent-sleeps \
    uv run python -m manim -qm videos/v010-always-on-agent-sleeps/board.py Storyboard
  uv run python lib/checks/board.py v010-always-on-agent-sleeps

每場一個 builder：scNN(k) 回傳第 k 句（0 起算）時畫面上的所有物件；builder 內用句子 ID 判斷（S.on("a7")）。
之後動畫（scenes.py）沿用同一套 builder 當關鍵影格。
"""
from world import *  # noqa: F401,F403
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


def badge(text, col):
    return chapter_badge(text, col, P(-4.7, 3.35))




# ============================ sc01 它其實在睡覺 ============================
def sc01(k):
    S = _Seq("sc01", k)
    out = [dark_canvas(C_SLEEP, P(0, 1.8))]
    if S.only("h1", "h4"):
        mood = "sweat" if S.on("h3") else "awake"
        al = alarm(P(-1.6, 0.4), 1.35, mood)
        srcs = VGroup()
        for kind, y, nm in (("mail", 2.1, "信箱"), ("github", 0.5, "PR"), ("cal", -1.1, "會議")):
            ic = src_badge(kind, P(-5.3, y), C_INBOX)
            srcs.add(ic, lbl(nm, P(-4.45, y), C_SUB), Line(P(-4.0, y), al.get_center() + (P(-5.3, y) - al.get_center()) * 0.0
                                                                 + normalize(P(-5.3, y) - al.get_center()) * 0.95).set_stroke(C_DIM, 2))
        out.append(srcs)
        out.append(al)
        if S.on("h2"):
            loop = VGroup(Arc(radius=0.3, start_angle=0.3, angle=1.75 * PI).set_stroke(C_STALE, 4).move_to(P(-2.4, 2.35)),
                          Text("while True", font=MONO, font_size=22, color=C_STALE).move_to(P(-0.95, 2.35)))
            loop.add(Triangle().scale(0.1).set_fill(C_STALE, 1).set_stroke(width=0).move_to(loop[0].get_end()))
            out.append(loop)
            card = bento_card(4.6, 3.6, pos=P(3.6, 0.5))
            hot = S.on("h3")
            g = VGroup(card, lbl("token", P(2.3, 1.75), C_WHITE, True))
            g.add(prog_bar(3.8, 0.3, 1.0 if hot else 0.55, C_RED if hot else C_STALE, pos=P(3.6, 1.2)))
            g.add(lbl("上下文視窗", P(2.75, 0.35), C_WHITE, True))
            g.add(prog_bar(3.8, 0.3, 1.0 if hot else 0.35, C_RED if hot else C_STALE, pos=P(3.6, -0.2)))
            if hot:
                g.add(big_stamp("失控", C_RED, P(3.6, -0.9), -8, 0.046))
            out.append(g)
        return out
    if S.only("h4", "h8"):
        runs = [(3.0, 3.35), (9.2, 9.5), (15.1, 15.5), (20.4, 20.7)] if S.on("h6") else []
        tl = timeline24(P(0, 1.75), 11.0, 0.55, runs, sleep_on=S.on("h5"))
        out.append(VGroup(tl, lbl("一天 24 小時", P(-4.5, 2.4), C_SUB)))
        mood = "awake" if S.at("h6") else ("sleep" if S.on("h5") else "awake")
        out.append(alarm(P(-3.3, -0.2), 1.15, mood))
        if S.at("h6"):
            out.append(envelope(P(-5.1, 0.1), C_INBOX, 1.2))
            out.append(pill_badge("回合（Run）", C_AMBER, 0.2, 0.040, C_WHITE, P(-1.2, 0.4)))
        if S.on("h5") and not S.on("h7"):
            out.append(VGroup(B("睡著", 0.046, C_SLEEP), B("0 token", 0.060, C_WHITE)).arrange(DOWN, buff=0.15).move_to(P(2.6, -0.1)))
        if S.on("h7"):
            out.append(VGroup(B("Always-on ＝ 體感", 0.052, C_WHITE), B("休眠 ＝ 常態", 0.064, C_AMBER)).arrange(DOWN, buff=0.35)
                       .move_to(P(2.3, -0.1)))
        return out
    # h8～h9
    out.append(fade(timeline24(P(0, 1.75), 11.0, 0.55, [(3.0, 3.35), (9.2, 9.5), (15.1, 15.5), (20.4, 20.7)]), 0.3))
    out.append(alarm(P(-1.8, 0.0), 1.0, "sleep"))
    if S.on("h9"):
        items = [("不重做", C_GREEN), ("等人不出錯", C_STALE), ("記得對", C_MEM), ("不亂講話", C_SLEEP), ("不被駭", C_GUARD)]
        row = VGroup(*[pill_badge(nm, c, 0.2, 0.040, C_WHITE) for nm, c in items]).arrange(RIGHT, buff=0.3)
        row.move_to(P(0, -1.55))
        out.append(row)
    out.append(plumb_at(P(3.0, -0.1), 0.40, curled=True))
    return out


# ============================ sc02 一個收件匣，一次只醒一個 ============================
SCORE = ["重送", "掉單", "競態", "雜訊"]


def scoreboard(checks, y=2.55):
    """事故記分板：四顆小膠囊，被收件匣解掉的打勾（綠）。"""
    g = VGroup()
    for i, nm in enumerate(SCORE):
        ok = i in checks
        pb = pill_badge(f"{i + 1} {nm}", C_GREEN if ok else C_RED, 0.18, 0.038, C_WHITE, P(-4.2 + 2.0 * i, y))
        g.add(pb)
        if ok:
            g.add(check(pb.get_right() + RIGHT * 0.32, C_GREEN, 0.9))
    return g


def sc02(k):
    S = _Seq("sc02", k)
    out = [dark_canvas(C_INBOX, P(-3.5, 1.8)), badge("01・一個收件匣，一次只醒一個", C_INBOX)]
    if S.only("a1", "a10"):
        al_mood = "sweat" if S.on("a9") else "awake"
        al = alarm(P(-1.6, 0.55), 1.15, al_mood)
        g = VGroup()
        for kind, y, nm in (("slack", 2.2, "Slack"), ("github", 0.8, "GitHub"), ("user", -0.6, "使用者")):
            g.add(src_badge(kind, P(-5.4, y), C_WHITE), lbl(nm, P(-5.4, y - 0.75), C_SUB))
            d = normalize(P(-5.4, y) - al.get_center())
            g.add(Line(P(-4.95, y), al.get_center() + d * 0.95).set_stroke(C_RED if S.on("a5") else C_SUB, 2.4))
        body = VGroup(g, al)
        if S.at("a1"):
            out.append(fade(body, 0.3))
            return out
        out.append(g)
        out.append(al)
        if S.at("a6"):
            out.append(VGroup(*[envelope(P(-3.75 + 0.3 * i, 2.45 - 0.1 * i), C_RED, 0.9) for i in range(4)], lbl("又一封、又一封", P(-0.1, 2.35), C_RED, True)))
        if S.at("a7"):
            mem = RoundedRectangle(corner_radius=0.08, width=1.6, height=0.9).set_fill(CARD_BG2, 1).set_stroke(C_SUB, 2).move_to(P(0.9, 1.75))
            crack = VMobject().set_points_as_corners([P(0.55, 2.2), P(0.85, 1.85), P(0.75, 1.6), P(1.1, 1.3)]).set_stroke(C_RED, 4)
            out.append(VGroup(mem, lbl("記憶體", P(0.9, 2.45), C_SUB), crack))
            out.append(VGroup(envelope(P(0.9, 0.6), C_DIM, 0.9), lbl("掉了", P(0.9, 0.05), C_RED, True)))
        if S.at("a8"):
            out.append(alarm(P(0.6, -0.55), 0.8, "ghost", zzz=False))
            out.append(VGroup(envelope(P(-0.3, 1.9), C_RED, 0.9), envelope(P(1.5, 1.9), C_RED, 0.9), lbl("同一封寄兩次", P(0.6, 2.5), C_RED, True)))
        if S.at("a9"):
            out.append(VGroup(note_slip("限時特價！", P(0.9, 2.1), C_SUB, w=2.0), lbl("無關的通知", P(0.9, 1.45), C_SUB)))
            out.append(VGroup(lbl("token", P(-0.1, -0.95), C_WHITE, True), prog_bar(2.2, 0.26, 1.0, C_RED, pos=P(1.6, -0.95))))
        if S.on("a5"):
            out.append(incident_cells(P(4.3, 0.55), min(4, S.i(S.sid) - S.i("a5")), w=3.2, h=0.62))
        return out
    if S.only("a10", "a20"):
        checks = set()
        if S.on("a13"):
            checks |= {0, 1}
        if S.on("a16b"):
            checks.add(3)
        if S.on("a18"):
            checks.add(2)
        out.append(scoreboard(checks))
        rows = []
        if S.on("a11"):
            rows = [("evt_102  新", C_INBOX)]
        if S.on("a16"):
            rows = [("evt_102  完成", C_GREEN), ("evt_103  廣告", C_SUB)]
        if S.on("a19"):
            rows = [("evt_105  待處理", C_AMBER), ("evt_106  待處理", C_AMBER)]
        gt = handler_gate(P(-4.3, 0.35), S.on("a12"))
        out.append(gt if S.on("a11") else fade(gt, 0.3))
        out.append(VGroup(inbox_table(P(-1.2, 0.35), rows, w=3.4, title="收件匣資料表", min_rows=3), lbl("Event Inbox", P(-1.2, -1.15), C_INBOX, True)))
        w_on = not S.at("a19")
        out.append(VGroup(alarm(P(4.3, 0.35), 1.1, "awake" if S.on("a16b") or S.on("a17") else "sleep", zzz=False),
                          lbl("Worker", P(4.3, -1.05), C_INBOX, True)))
        if S.at("a11"):
            out.append(VGroup(envelope(P(-4.4, 1.85), C_INBOX, 1.0), lbl("#102", P(-3.4, 1.85), C_INBOX, True)))
            out.append(VGroup(envelope(P(-5.75, 1.85), C_SUB, 1.0, 0.6), cross(P(-5.75, 1.85), C_RED, 0.9), lbl("重複", P(-5.75, 1.3), C_RED)))
        if S.at("a12"):
            out.append(B("收到了！", 0.046, C_GREEN).move_to(P(-4.4, 1.85)))
        if S.on("a15") and not S.on("a17"):
            out.append(VGroup(sieve(P(1.6, 0.85), C_INBOX, 1.1), lbl("小模型", P(1.6, 1.6), C_INBOX, True)))
            if S.on("a16"):
                out.append(VGroup(basket(P(1.6, -0.6)), envelope(P(1.6, -0.48), C_SUB, 0.7)))
            if S.on("a16b"):
                out.append(Arrow(P(2.3, 0.85), P(3.4, 0.55), buff=0, stroke_width=4).set_color(C_INBOX))
        if S.on("a17") and not S.on("a19"):
            out.append(VGroup(lock_icon(P(4.3, 1.75), C_GUARD, 1.1), lbl("只准一個", P(5.45, 1.75), C_GUARD, True)))
            if S.at("a17"):
                out.append(VGroup(alarm(P(1.6, 0.2), 0.65, "ghost", zzz=False), cross(P(1.6, 0.2), C_RED, 1.0)))
        if S.at("a18"):
            out.append(VGroup(*[chat_bubble(t, P(1.45 + 0.22 * i, 1.4 - 0.66 * i), C_SUB) for i, t in enumerate(("句一", "句二", "句三"))]))
            out.append(VGroup(Arrow(P(2.35, 0.75), P(3.0, 0.5), buff=0, stroke_width=4).set_color(C_AMBER), pill_badge("1 個回合", C_AMBER, 0.2, 0.040, C_WHITE, P(1.5, -0.95))))
        if S.at("a19"):
            out.append(VGroup(alarm(P(1.6, 0.1), 0.6, "ghost", zzz=False), lbl("當機", P(1.6, -0.75), C_RED, True)))
            out.append(Arrow(P(0.55, 0.35), P(3.3, 0.35), buff=0, stroke_width=4).set_color(C_AMBER))
            out.append(lbl("新 Worker 撈出來重試", P(1.6, 1.85), C_AMBER, True))
        return out
    if S.only("a20", "a21"):
        L = VGroup(bento_card(5.4, 4.0, pos=P(-3.1, 0.45)), B("被動觸發的代理", 0.042, C_SUB).move_to(P(-3.1, 1.95)))
        L.add(mini_icon("bot", P(-4.3, 0.45), C_SUB, 1.5), pill_badge("Webhook", C_SUB, 0.18, 0.038, C_WHITE, P(-2.1, 0.95)),
              terminal_window(["cron 寫死"], 2.3, 0.85, P(-2.1, -0.15), C_SUB), lbl("只會等人叫", P(-3.1, -1.05), C_SUB, True))
        R = VGroup(bento_card(5.4, 4.0, pos=P(3.1, 0.45)), B("常駐代理", 0.042, C_SLEEP).move_to(P(3.1, 1.95)))
        R.add(alarm(P(1.9, 0.35), 0.9, "awake", ring=S.on("a20b")), src_badge("timer", P(3.6, 0.9), C_AMBER, 1.2))
        R.add(lbl("自己設鬧鐘", P(3.6, 0.2), C_AMBER, True))
        if S.on("a20b"):
            R.add(VGroup(envelope(P(4.9, 0.9), C_AMBER, 0.9), pill_badge("→ 收件匣", C_INBOX, 0.18, 0.040, C_WHITE, P(3.6, -0.6))))
        else:
            R.add(lbl("不用等人", P(3.1, -1.05), C_SLEEP, True))
        out.append(L)
        out.append(R)
        return out
    # a21 同一個漏斗
    g = VGroup()
    for i, (kind, nm) in enumerate((("slack", "Slack"), ("github", "GitHub"), ("user", "訊息"), ("timer", "鬧鐘"))):
        x = -5.6 + 2.2 * i
        ic = src_badge(kind, P(x, 2.38), C_AMBER if kind == "timer" else C_WHITE)
        g.add(ic, lbl(nm, ORIGIN, C_SUB).next_to(ic, RIGHT, buff=0.22))
        g.add(Line(P(x, 2.0), P(-1.8 + 0.25 * i, 1.55)).set_stroke(C_INBOX, 2))
    g.add(funnel(P(-1.4, 1.05), 2.6, 1.0))
    g.add(lbl("同一個漏斗", P(-1.4, 1.05), C_INBOX, True))
    g.add(inbox_table(P(-1.4, -0.45), [], w=2.6, title="收件匣", min_rows=2))
    out.append(g)
    out.append(VGroup(lock_icon(P(3.0, 1.9), C_GUARD, 1.2), lbl("同一套鎖", P(3.0, 1.25), C_GUARD, True)))
    out.append(VGroup(B("↻", 0.060, C_GUARD).move_to(P(5.2, 1.9)), lbl("同一套重試", P(5.2, 1.25), C_GUARD, True)))
    out.append(VGroup(alarm(P(4.1, -0.35), 0.9, "awake"), lbl("單一 Worker", P(4.1, -1.45), C_INBOX, True)))
    return out


# ============================ sc03 當機不重做，睡著不花錢 ============================
def sc03(k):
    S = _Seq("sc03", k)
    out = [dark_canvas(C_GREEN, P(3.5, 1.8)), badge("02・當機不重做，睡著不花錢", C_GREEN)]
    if S.only("b1", "b7"):
        crushed = S.at("b2")
        labels = ["取消會議", "點雞湯", "回報"]
        if crushed:
            out.append(container_box(P(0.6, 0.95), 9.8, 2.7, "容器", crushed=True))
            out.append(pill_badge("容器被回收", C_RED, 0.18, 0.040, C_WHITE, P(4.4, 2.55)))
        else:
            out.append(container_box(P(0.6, 0.95), 9.8, 2.7, "新的容器" if S.on("b5") else "容器", C_GREEN if S.on("b5") else C_SUB))
        if S.at("b1"):
            ch = step_chain(P(0.6, 0.85), labels, done=0, cur=0)
        elif S.at("b2"):
            ch = fade(step_chain(P(0.6, 0.85), labels, done=1, cur=1), 0.45)
        elif S.on("b5"):
            ch = step_chain(P(0.6, 0.85), labels, done=2, flags_n=2, skip=2, cur=2)
        else:
            ch = step_chain(P(0.6, 0.85), labels, done=2 if S.on("b4") else 0, flags_n=2 if S.on("b4") else 0)
        out.append(ch)
        out.append(alarm(P(-5.1, -0.85), 0.62, "awake" if not crushed else "wide"))
        if S.on("b3") and not S.on("b5"):
            out.append(pill_badge("每一步＝一個 Step", C_GREEN, 0.18, 0.040, C_WHITE, P(0.6, -0.95)))
        if S.on("b4") and not S.on("b5"):
            out.append(VGroup(flag(P(4.0, -1.2), C_GREEN, 0.9), lbl("檢查點", P(4.75, -1.0), C_GREEN, True)))
        if S.at("b2"):
            out.append(VGroup(B("取消 ×2？", 0.044, C_RED), B("雞湯 ×2？", 0.044, C_RED)).arrange(RIGHT, buff=0.8).move_to(P(0.9, -0.95)))
        if S.on("b6"):
            out.append(VGroup(pill_badge("取消會議 × 1", C_GREEN, 0.2, 0.040, C_WHITE), pill_badge("雞湯 × 1", C_GREEN, 0.2, 0.040, C_WHITE))
                       .arrange(RIGHT, buff=0.6).move_to(P(1.6, -1.15)))
        return out
    # b7～b10：Durable Object
    lit = not S.on("b9")
    cube = durable_cube(P(-3.6, 0.45), 1.35, lit=True, inner=alarm(P(-3.6, 0.45), 0.72, "sleep" if S.on("b9") else "awake", zzz=False))
    out.append(VGroup(cube, B("Durable Object", 0.042, C_SLEEP).move_to(P(-3.3, -1.25))))
    if S.on("b8") and not S.on("b10"):
        g = VGroup(bento_card(4.6, 3.6, pos=P(2.9, 0.55)))
        g.add(Line(P(1.2, 1.6), P(4.6, 1.6)).set_stroke(C_SLEEP, 4), lbl("單執行緒", P(2.9, 1.95), C_WHITE, True))
        g.add(db_cyl(P(2.9, 0.45), C_INBOX, 1.0), lbl("SQLite", P(2.9, -0.35), C_INBOX, True))
        if S.on("b9"):
            g.add(VGroup(pill_badge("休眠：計費 0", C_SLEEP, 0.22, 0.040, C_WHITE), pill_badge("喚醒：毫秒級", C_AMBER, 0.22, 0.040, C_WHITE))
                  .arrange(RIGHT, buff=0.25).move_to(P(2.9, -0.95)))
        out.append(g)
    if S.on("b10"):
        out.append(VGroup(grid100(P(1.9, 1.0), lit={56}, cell_=0.19, gap=0.055), lbl("每格＝100 個", P(4.6, 1.0), C_SUB)))
        out.append(VGroup(B("比方說 10,000 個代理", 0.040, C_WHITE), B("同時 1% 在動", 0.046, C_AMBER)).arrange(DOWN, buff=0.12).move_to(P(2.5, -0.85)))
    return out


# ============================ sc04 主管三天後才按同意 ============================
def sc04(k):
    S = _Seq("sc04", k)
    out = [dark_canvas(C_STALE, P(3.5, 1.8)), badge("03・主管三天後才按同意", C_STALE)]
    if S.only("c1", "c6"):
        mood = "sleep" if S.only("c3", "c5b") else "awake"
        out.append(alarm(P(-5.0, 0.5), 0.95, mood, zzz=False))
        if S.on("c2"):
            out.append(VGroup(pill_badge("退款", C_STALE, 0.2, 0.040, C_WHITE, P(-3.4, 1.55)),
                              *[Line(P(-2.75, y - 0.35), P(-2.75, y + 0.35)).set_stroke(C_RED, 4) for y in (0.5,)],
                              lbl("權限 Hook", P(-2.75, -0.15), C_RED, True)))
        if S.on("c3"):
            out.append(VGroup(flag(P(-5.55, 1.25), C_GREEN, 0.9), lbl("存檔後放人", P(-5.0, -0.95), C_GREEN, True)))
        st = "pressed" if S.on("c5") else "open"
        ac = approval_card(P(0.1, 0.55), ("退款", ""), st if S.on("c4") else "dim")
        out.append(ac if S.on("c4") else fade(ac, 0.3))
        if S.on("c4"):
            out.append(VGroup(mini_icon("person", P(2.4, 1.6), C_WHITE, 1.2), lbl("人類", P(2.4, 0.8), C_SUB)))
            out.append(VGroup(inbox_table(P(4.75, 0.35), [("evt  其他事件", C_SUB)] if not S.on("c5") else [("evt  核准", C_GREEN)], w=2.6, title="收件匣")))
        if S.on("c5"):
            out.append(VGroup(envelope(P(3.0, -0.6), C_GREEN, 1.0), Arrow(P(1.55, -0.6), P(3.4, -0.6), buff=0.35, stroke_width=3).set_color(C_GREEN)))
        if S.on("c5b"):
            out.append(VGroup(*[pill_badge(t, C_GUARD, 0.18, 0.038, C_WHITE) for t in ("去重", "重試")]).arrange(RIGHT, buff=0.2).move_to(P(4.75, 2.3)))
        return out
    if S.only("c6", "c15"):
        AX, W = P(0.0, -0.75), 11.4
        lit = [d for d, sid in ((1, "c7"), (2, "c9"), (4, "c11")) if S.on(sid)]
        out.append(day_axis(AX, W, (1, 2, 3, 4), lit))
        x1, x2, x4 = day_x(AX, W, 0), day_x(AX, W, 1), day_x(AX, W, 3)
        if S.on("c7"):
            if S.on("c10"):
                out.append(order_card(P(x2, 1.25), "refunded", "v4"))
            else:
                out.append(order_card(P(x1 if not S.on("c9") else x2, 1.25), "paid", "v3"))
        if S.on("c8") and not S.on("c11"):
            out.append(VGroup(approval_card(P(x4 - 0.2, 1.35), ("退款", "paid・v3"), "open"), lbl("送出，沒人按", P(x4 - 0.2, -0.1), C_SUB)))
            out.append(alarm(P(x1 + 1.45, -0.05), 0.45, "sleep", zzz=False) if not S.on("c9") else alarm(P(x1, 1.25), 0.6, "sleep", zzz=False))
        if S.on("c9") and not S.on("c11"):
            out.append(VGroup(src_badge("phone", P(1.45, 1.6), C_STALE, 1.1), lbl("真人客服", P(1.45, 0.85), C_STALE, True)))
        if S.on("c11"):
            st = "cracked" if S.on("c12") else "pressed"
            out.append(approval_card(P(x4, 1.1), ("退款", "paid・v3"), st))
            out.append(lbl("72 小時後", P(1.5, 2.35), C_STALE, True))
        if S.on("c12") and not S.on("c13"):
            out.append(B("v3 ≠ v4", 0.060, C_RED).move_to(P(1.4, 1.1)))
        if S.on("c13"):
            out.append(VGroup(flag(P(x1 - 0.1, -0.55), C_GREEN, 1.0), lbl("Check", P(x1 - 0.95, 0.05), C_GREEN, True)))
            out.append(VGroup(flag(P(x4 - 1.2, -0.55), C_RED, 1.0), lbl("Use", P(x4 - 1.9, 0.05), C_RED, True)))
            out.append(B("TOCTOU", 0.056, C_AMBER).move_to(P(-1.4, 2.6)))
        if S.on("c14"):
            out.append(check(P(x1, 2.4), C_GREEN, 1.3))
            out.append(cross(P(x4, 2.4), C_RED, 1.3))
        return out
    if S.only("c15", "c23"):
        xs = [-3.3, -0.65, 2.0, 4.65]
        names = ["過期就擋", "版本對不上就拒絕", "醒來先重查", "沒人按就撤卡"]
        need = ["c16", "c17", "c19", "c20"]
        GY = 0.55
        for i, x in enumerate(xs):
            out.append(gate(P(x, GY), f"0{i + 1}", names[i], lit=S.on(need[i])))
        if S.on("c15b"):
            out.append(pill_badge("我們的推論", C_SUB, 0.15, 0.038, C_WHITE, P(5.1, -1.3)))
        # 主角：Day 4 那張過期的同意卡，依序走到每一道關卡前
        stage = {"c15": -1, "c15b": -1, "c16": 0, "c17": 1, "c18": 1, "c19": 2, "c20": 3, "c21": 3, "c22": -1}[S.sid]
        cx = -5.0 if stage < 0 else xs[stage] - 1.4
        void = S.at("c21")
        card = mini_approval(P(cx, GY), void=void)
        card.travel = True
        out.append(card)
        if stage < 0 or S.at("c22"):
            out.append(lbl("Day 4 的同意", P(cx, GY + 0.75), C_STALE, True))
        if S.at("c16"):
            out.append(VGroup(src_badge("timer", P(cx, 1.5), C_RED, 0.9), lbl("過期了", P(cx, 2.25), C_RED, True)))
            out.append(lbl("擋回、更新卡片", P(cx, -1.25), C_RED, True))
        if S.on("c17") and not S.on("c19"):
            if S.at("c17"):
                out.append(pill_badge("後端訂單：v4", C_STALE, 0.18, 0.040, C_WHITE, P(xs[1], -1.3)))
            out.append(VGroup(pill_badge("預期 v3", C_WHITE, 0.15, 0.038, C_WHITE), key_icon(ORIGIN, C_AMBER, 0.9)).arrange(RIGHT, buff=0.2).move_to(P(cx, 2.35)))
        if S.at("c18"):
            out.append(big_stamp("409 Conflict", C_RED, P(xs[1] - 0.6, -1.3), -4, 0.044))
        if S.at("c19"):
            out.append(VGroup(alarm(P(cx, 1.65), 0.5, "awake", zzz=False), note_slip("已經過了 72 小時", P(cx - 0.1, -1.3), C_STALE)))
            out.append(VGroup(pill_badge("重查：refunded", C_STALE, 0.18, 0.040, C_WHITE, P(cx + 2.6, 2.45))))
        if S.on("c20") and not S.on("c22"):
            out.append(VGroup(src_badge("timer", P(cx, 1.55), C_STALE, 1.0), lbl("Day 1 送卡就倒數，沒人按就撤", P(cx - 1.6, 2.35), C_STALE, True)))
        if S.at("c22"):
            out.append(Arrow(P(cx + 0.8, GY), P(xs[0] - 0.55, GY), buff=0, stroke_width=4).set_color(C_RED))
            out.append(cross(P(xs[0] - 0.75, GY + 0.45), C_RED, 0.8))
            out.append(lbl("任何一道單獨生效，就擋得下重複退款", P(0.2, -1.3), C_GUARD, True))
        return out
    # c23～c24：硬副作用 vs 軟語境
    L = VGroup(bento_card(5.6, 4.0, pos=P(-3.0, 0.55)), B("硬副作用", 0.046, C_WHITE).move_to(P(-3.0, 2.05)), lbl("金流・寫入", P(-3.0, 1.45)))
    L.add(VGroup(Circle(radius=0.3).set_fill(C_AMBER, 0.3).set_stroke(C_AMBER, 3), B("$", 0.042, C_AMBER)).move_to(P(-4.2, 0.45)),
          db_cyl(P(-3.0, 0.45), C_INBOX, 0.9), lock_icon(P(-1.8, 0.45), C_GUARD, 1.2))
    L.add(B("時效＋版本鎖", 0.042, C_GUARD).move_to(P(-3.0, -0.75)), lbl("確定性擋死", P(-3.0, -1.2), C_SUB))
    R = VGroup(bento_card(5.6, 4.0, pos=P(3.0, 0.55)), B("軟語境", 0.046, C_WHITE).move_to(P(3.0, 2.05)), lbl("寄信・溝通", P(3.0, 1.45)))
    R.add(envelope(P(1.8, 0.45), C_INBOX, 1.1), src_badge("timer", P(3.0, 0.45), C_STALE, 1.1),
          VGroup(Circle(radius=0.24).set_stroke(C_WHITE, 3), Line(P(0.17, -0.17), P(0.38, -0.38)).set_stroke(C_WHITE, 4)).move_to(P(4.2, 0.45)))
    R.add(B("注入時間＋重查", 0.042, C_STALE).move_to(P(3.0, -0.75)), lbl("不拿過時的認知做事", P(3.0, -1.2), C_SUB))
    out.append(L)
    out.append(R if S.on("c24") else fade(R, 0.25))
    return out


# ============================ sc05 記憶不能放著爛 ============================
def sc05(k):
    S = _Seq("sc05", k)
    out = [dark_canvas(C_MEM, P(-3.5, 1.8)), badge("04・記憶不能放著爛", C_MEM)]
    if S.only("d1", "d4"):
        out.append(alarm(P(-4.6, 0.1), 1.0, "wide" if S.on("d3") else "awake"))
        if S.at("d1"):
            out.append(VGroup(Ellipse(width=1.7, height=0.9).set_stroke(C_SUB, 2.4).move_to(P(-3.6, 1.75)), B("？", 0.050, C_SUB).move_to(P(-3.6, 1.75))))
        if S.on("d2"):
            out.append(VGroup(db_cyl(P(-1.0, 0.55), C_MEM, 1.8), lbl("所有摘要", P(-1.0, -0.6), C_MEM, True)))
            out.append(VGroup(*[note_slip("摘要", P(-2.2 + 1.2 * i, 2.3), C_MEM, w=1.0) for i in range(3)]))
            out.append(Arrow(P(-1.9, 0.2), P(-3.85, 0.2), buff=0, stroke_width=4).set_color(C_MEM))
        if S.on("d3"):
            g = VGroup(bento_card(4.6, 4.0, pos=P(3.75, 0.55)))
            g.add(lbl("開銷爆炸", P(2.65, 1.95), C_RED, True), prog_bar(1.7, 0.24, 1.0, C_RED, pos=P(4.6, 1.95)))
            g.add(lbl("新舊打架", P(2.65, 0.65), C_RED, True), note_slip("舊", P(4.15, 0.65), C_DIM, w=0.7), note_slip("新", P(5.05, 0.65), C_MEM, w=0.7))
            g.add(lbl("重複提醒", P(2.65, -0.65), C_RED, True), *[chat_bubble("提醒", P(4.05 + 1.0 * i, -0.65), C_SUB) for i in range(2)])
            g.add(lbl("不出兩週", P(3.75, -1.25), C_SUB))
            out.append(g)
        return out
    if S.only("d4", "d10"):
        F = VGroup(folder(P(-2.3, 0.35), 5.8, 3.6, "記憶"))
        F.add(pill_badge("只存查不回來的東西", C_MEM, 0.2, 0.040, C_WHITE, P(-2.3, 1.7)))
        if S.on("d5"):
            F.add(file_chip("pointer → PROJ-42", P(-2.3, 0.95)))
        if S.on("d6"):
            F.add(file_chip("instructions.md", P(-3.6, 0.2), C_AMBER if S.on("d6") else C_MEM, pinned=True))
            F.add(lbl("每次載入", P(-3.6, -0.3), C_AMBER))
        if S.on("d8"):
            F.add(file_chip("notes/ index", P(-1.0, 0.2)), file_chip("progress/ index", P(-1.0, -0.45)))
            F.add(lbl("用到才讀", P(-1.0, -0.95), C_MEM))
        if S.on("d9"):
            F.add(VGroup(file_chip("已報告：最近幾則", P(-3.3, -0.95), C_INBOX)))
        out.append(F)
        if S.on("d5"):
            out.append(VGroup(bento_card(2.6, 1.3, pos=P(4.6, 1.75)), B("Jira／CRM", 0.042, C_WHITE).move_to(P(4.6, 1.75))))
            out.append(Arrow(P(-0.2, 0.95), P(3.25, 1.6), buff=0, stroke_width=3).set_color(C_MEM))
        if S.on("d7"):
            al = alarm(P(3.9, -0.5), 0.8, "awake")
            out.append(VGroup(al, file_chip("instructions.md", P(3.9, -1.45), C_AMBER, pinned=True)))
        return out
    if S.only("d10", "d13"):
        old_grey = S.on("d11")
        out.append(VGroup(note_slip("週會：週二", P(-3.2, 1.25), C_MEM, grey=old_grey, stamp="已被覆寫" if old_grey else None, w=2.6)))
        out.append(note_slip("週會：週四", P(3.2, 1.25), C_MEM, w=2.6))
        if S.on("d11"):
            out.append(chain_links(P(-1.75, 1.25), P(1.75, 1.25), 5))
        if S.on("d12"):
            mg = VGroup(Circle(radius=0.32).set_stroke(C_WHITE, 3), Line(P(0.23, -0.23), P(0.5, -0.5)).set_stroke(C_WHITE, 4)).move_to(P(-2.0, -0.6))
            out.append(VGroup(mg, lbl("檢索", P(-2.0, -1.3), C_SUB)))
            out.append(Arrow(P(-1.4, -0.6), P(1.3, -0.6), buff=0, stroke_width=3).set_color(C_MEM))
            out.append(VGroup(pill_badge("只看到週四", C_MEM, 0.22, 0.042, C_WHITE, P(2.75, -0.6)), lbl("稽核軌跡還在", P(2.75, -1.3), C_SUB)))
        else:
            if S.on("d10b"):
                out.append(pill_badge("過時覆寫鏈", C_MEM, 0.2, 0.044, C_WHITE, P(0, -0.5)))
        return out
    if S.only("d13", "d16"):
        out.append(alarm(P(-4.6, -0.55), 1.0, "dream", zzz=True))
        out.append(VGroup(cloud(P(1.0, 0.85), 8.4, 3.6), pill_badge("做夢（Dreaming）", C_SLEEP, 0.2, 0.040, C_WHITE, P(-4.95, 1.6))))
        if S.at("d13") or S.at("d14"):
            for i in range(3):
                c = file_chip(f"Session {i + 1}", P(-0.9 + 2.0 * i, 0.85), C_SLEEP)
                if S.at("d14") and i == 1:
                    c = fade(file_chip(f"Session {i + 1}", P(1.1, 1.75), C_DIM), 0.6)
                out.append(c)
            if S.at("d14"):
                out.append(lbl("過期 → 淘汰", P(1.1, 0.15), C_RED, True))
        if S.on("d15"):
            for i in range(3):
                out.append(VGroup(src_badge("cal", P(-0.6 + 1.7 * i, 1.05), C_SLEEP, 1.2), lbl("週五下午", P(-0.6 + 1.7 * i, 0.35), C_WHITE)))
        if S.on("d15b"):
            out.append(pill_badge("週五下午 → 改期 × 3", C_AMBER, 0.22, 0.044, C_WHITE, P(1.0, -1.35)))
        return out
    # d16～d17：唯讀鎖
    out.append(VGroup(folder(P(-2.8, 0.35), 4.6, 3.2, "記憶"), lock_icon(P(-2.8, 0.25), C_GUARD, 1.8),
                      lbl("唯讀", P(-2.8, -0.75), C_GUARD, True)))
    out.append(VGroup(bento_card(3.2, 3.0, pos=P(4.0, 0.55)), src_badge("web", P(4.0, 1.15), C_STALE, 1.6), VGroup(lbl("陌生網頁", P(4.0, 0.12), C_STALE), lbl("公開 Issue", P(4.0, -0.38), C_STALE))))
    out.append(alarm(P(0.6, 1.9), 0.6, "awake"))
    if S.on("d17"):
        out.append(VGroup(note_slip("惡意指令", P(0.9, -0.45), C_RED, w=1.7), cross(P(-0.45, -0.45), C_RED, 1.0)))
        out.append(lbl("寫不進去", P(0.9, -1.2), C_RED, True))
    return out


# ============================ sc06 最難的是懂得閉嘴 ============================
def sc06(k):
    S = _Seq("sc06", k)
    out = [dark_canvas(C_SLEEP, P(3.5, 1.8)), badge("05・最難的是懂得閉嘴", C_SLEEP)]
    if S.only("e1", "e8"):
        cw = chat_window(P(-1.4, 0.55), 8.6, 4.2, "#engineering")
        if S.on("e4"):
            cw.add(chat_bubble("架構要怎麼切？", P(-4.1, 1.45), C_SUB), chat_bubble("還在想……", P(-1.2, 0.8), C_SUB))
        if S.on("e6"):
            doc = VGroup(RoundedRectangle(corner_radius=0.1, width=3.6, height=1.5).set_fill(PAPER, 0.95).set_stroke(width=0),
                         B("Design Doc", 0.040, INK)).move_to(P(-2.6, -0.55))
            doc[1].move_to(doc[0].get_top() + DOWN * 0.3)
            doc.add(*[Line(P(-4.1, -0.65 - 0.2 * i), P(-1.1 - 0.4 * (i % 2), -0.65 - 0.2 * i)).set_stroke("#9CA3AF", 3) for i in range(3)])
            cw.add(doc)
        if S.on("e7"):
            cw.add(lbl("已讀・沒有回應", P(0.6, -1.05), C_DIM))
        out.append(cw if S.on("e3") else fade(cw, 0.25))
        if S.only("e2", "e3"):
            out.append(B("判斷力", 0.070, C_SLEEP).move_to(P(4.7, 1.0)))
            out.append(lbl("Discernment", P(4.7, 0.25), C_SUB))
        if S.on("e3"):
            mood = "wide" if S.on("e4") and not S.on("e5") else ("sweat" if S.on("e6") else "awake")
            out.append(alarm(P(4.7, -0.45), 0.85, mood, ring=S.at("e4")))
        if S.at("e4"):
            out.append(chat_bubble("我來！", P(4.7, 1.25), C_AMBER))
        if S.at("e5"):
            out.append(VGroup(lock_icon(P(4.0, 1.4), C_RED, 1.0), lbl("沒權限", P(4.0, 0.85), C_RED, True),
                              lock_icon(P(5.45, 1.4), C_RED, 1.0), lbl("沒背景", P(5.45, 0.85), C_RED, True)))
        if S.on("e7"):
            out.append(big_stamp("又沒用，又尷尬", C_STALE, P(4.45, 1.3), -8, 0.042))
        return out
    if S.only("e8", "e10"):
        g = VGroup(bento_card(12.0, 4.0, pos=P(0, 0.55)))
        if not S.on("e9"):
            g.add(Rectangle(width=10.0, height=0.7).set_fill(C_SUB, 0.18).set_stroke(C_SUB, 2).move_to(P(0, 0.35)))
            g.add(*[note_slip(t, P(x, 0.35), C_SUB, w=1.4) for t, x in (("任務", -2.2), ("任務", 0.8), ("任務", 3.8))])
            g.add(roller(P(-4.4, 0.55), C_STALE, 1.4))
            g.add(lbl("RL 環境：把明確的任務輾過去", P(0, 1.95), C_WHITE, True))
        else:
            for a, b in ((P(-4.6, 0.3), P(-1.6, 0.3)), (P(-1.6, 0.3), P(1.2, 1.4)), (P(-1.6, 0.3), P(1.2, -0.8)), (P(1.2, 1.4), P(4.6, 1.6)), (P(1.2, -0.8), P(4.6, -1.0))):
                g.add(Line(a, b).set_stroke(C_SUB, 10, 0.25))
            g.add(roller(P(1.5, 1.45), C_STALE, 1.1), chat_bubble("插嘴", P(3.2, 2.15), C_STALE))
            g.add(VGroup(flag(P(3.9, -1.25), C_RED, 1.0), lbl("求救", P(4.6, -0.95), C_RED, True)), lbl("漏接", P(2.4, -1.25), C_RED, True))
            g.add(lbl("真實環境：雜訊多、職責模糊", P(-2.2, 1.95), C_WHITE, True))
        out.append(g)
        return out
    if S.only("e10", "e14"):
        out.append(alarm(P(-5.1, 0.45), 0.9, "awake"))
        if S.on("e10") and not S.on("e12"):
            out.append(VGroup(pill_badge("send( )", C_SLEEP, 0.25, 0.044, C_WHITE, P(-2.6, 1.4)), lbl("發訊＝工具呼叫", P(-2.6, 0.75), C_SLEEP, True)))
        if S.on("e11") and not S.on("e12"):
            nb = VGroup(RoundedRectangle(corner_radius=0.1, width=2.2, height=1.3).set_fill(PAPER, 0.95).set_stroke(width=0),
                        B("內部筆記", 0.040, INK)).move_to(P(1.6, 0.3))
            out.append(nb)
            out.append(VGroup(Arrow(P(-4.2, -0.2), P(0.4, 0.1), buff=0, stroke_width=3).set_color(C_SUB), lbl("最後的文字", P(-2.0, -0.55), C_SUB)))
            out.append(VGroup(envelope(P(4.5, 0.3), C_DIM, 1.2), cross(P(4.5, 0.3), C_RED, 1.0), lbl("不自動送出", P(4.5, -0.45), C_SUB)))
        if S.on("e12"):
            xs = [-2.2, 0.6, 3.4]
            out.append(door(P(xs[0], 0.55), "保持沉默", zipper_mouth(ORIGIN, C_SLEEP, 1.2), C_SLEEP, lit=True, gold=S.on("e13")))
            out.append(door(P(xs[1], 0.55), "請人類介入", mini_approval(ORIGIN, text="同意？"), C_STALE, lit=True))
            out.append(door(P(xs[2], 0.55), "精簡成果", envelope(ORIGIN, C_INBOX, 1.3), C_INBOX, lit=S.on("e12b")))
            out.append(lbl("三種合法收尾", P(0.6, 2.4), C_WHITE, True))
        if S.on("e13"):
            out.append(B("沉默＝合法結果", 0.046, C_AMBER).move_to(P(-2.2, -1.25)))
        return out
    if S.only("e14", "e16"):
        g = VGroup(Line(P(-5.6, 1.3), P(5.6, 1.3)).set_stroke(C_SLEEP, 4), Line(P(-5.6, -0.4), P(5.6, -0.4)).set_stroke(C_SLEEP, 4))
        g.add(*[Line(P(x, 0.45), P(x + 0.6, 0.45)).set_stroke(C_SLEEP, 3, 0.5) for x in np.arange(-5.2, 5.2, 1.4)])
        g.add(lbl("責任車道（Lane）", P(-4.2, 1.7), C_SLEEP, True))
        out.append(g)
        out.append(alarm(P(-1.5, 0.4), 0.7, "awake"))
        out.append(VGroup(note_slip("別隊的 Bug 單", P(3.6, 2.25), C_STALE, w=2.6)))
        if S.on("e15"):
            out.append(chat_bubble("這歸我嗎？", P(0.4, 0.85), C_SLEEP))
        return out
    if S.only("e16", "e20"):
        L = VGroup(bento_card(5.6, 4.0, pos=P(-3.0, 0.55)), B("人類反應紀錄", 0.042, C_WHITE).move_to(P(-3.0, 2.05)))
        for i, (t, c) in enumerate((("感謝", C_GREEN), ("糾正", C_STALE), ("已讀不回", C_DIM))):
            y = 1.25 - 0.75 * i
            L.add(Dot(P(-5.0, y), radius=0.12, color=c), lbl(t, P(-4.0, y), C_WHITE, True), lbl("+1", P(-1.3, y), c))
        if S.on("e17"):
            L.add(lbl("出手前先翻一翻", P(-3.0, -1.0), C_SLEEP, True))
        out.append(L)
        if S.on("e18"):
            R = VGroup(bento_card(5.6, 4.0, pos=P(3.0, 0.55)), B("評估集", 0.042, C_WHITE).move_to(P(3.0, 2.05)))
            R.add(dial_gauge(P(1.75, 0.65), 0.7, "Recall", C_INBOX))
            R.add(lbl("該通知的沒漏掉", P(1.75, -0.35), C_SUB))
            if True:
                R.add(dial_gauge(P(4.25, 0.65), 0.75, "Precision", C_SLEEP), lbl("不該吵的有閉嘴", P(4.25, -0.35), C_SUB))
            out.append(R)
        else:
            out.append(alarm(P(3.0, 0.4), 0.9, "awake"))
        return out
    # e20 從安靜起步
    out.append(knob(P(-2.2, 0.75), 0.25, C_SLEEP, 1.0, "起點：安靜"))
    out.append(Arrow(P(-0.6, 0.75), P(1.0, 0.75), buff=0, stroke_width=4).set_color(C_SLEEP))
    out.append(knob(P(2.8, 0.75), 0.7, C_SLEEP, 1.0, "慢慢賺到主動權"))
    out.append(VGroup(*[thumb_up(P(1.2 + 0.7 * i, 2.45)) for i in range(4)]))
    return out


# ============================ sc07 要防的是內鬼 ============================
def sc07(k):
    S = _Seq("sc07", k)
    out = [dark_canvas(C_GUARD, P(-3.5, 1.8)), badge("06・要防的是內鬼", C_GUARD)]
    if S.only("f1", "f4"):
        cs = castle(P(-1.4, 0.35), 6.4, 3.3)
        g = VGroup(cs)
        bad = S.on("f3b")
        for i in range(6):
            r, c = divmod(i, 3)
            p_ = P(-3.2 + 1.8 * c, 1.05 - 1.35 * r)
            if i == 4:
                g.add(alarm(p_, 0.45, "red" if bad else ("wide" if S.on("f3") else "awake"), C_RED if bad else C_SLEEP, zzz=False))
            else:
                g.add(alarm(p_, 0.45, "awake", zzz=False))
        out.append(g)
        out.append(pill_badge("500+ 隻常駐代理", C_GUARD, 0.2, 0.040, C_WHITE, P(3.9, 2.4)))
        if S.on("f2"):
            out.append(VGroup(*[Arrow(P(4.9, y), P(2.0, y), buff=0, stroke_width=4).set_color(C_SUB) for y in (1.2, 0.0)],
                              lbl("傳統：防外賊", P(4.2, -0.6), C_SUB, True)))
        if S.at("f3"):
            out.append(lbl("改設定・寫程式", P(4.2, -1.2), C_STALE, True))
        if S.on("f3b"):
            c0 = P(-1.4, -0.3)
            out.append(VGroup(*[Arrow(c0, c0 + 1.3 * np.array([np.cos(a), np.sin(a), 0]), buff=0.45, stroke_width=4).set_color(C_RED)
                                for a in (0.3, 1.2, 2.0, 2.9)]))
            out.append(B("常駐代理：防內鬼", 0.046, C_RED).move_to(P(4.0, -1.2)))
        return out
    if S.only("f4", "f7"):
        out.append(VGroup(note_slip("消滅所有 Bug", P(-4.4, 2.0), C_GREEN, w=3.0), alarm(P(-4.4, 0.0), 0.85, "awake")))
        if not S.on("f5"):
            out.append(VGroup(folder(P(0.3, 0.45), 2.8, 2.0, "codebase", C_INBOX), lbl("程式碼", P(0.3, 0.3), C_WHITE)))
        else:
            out.append(VGroup(shredder(P(0.3, 0.45)), fade(folder(P(0.3, 1.75), 1.6, 0.7, "codebase", C_INBOX), 0.4)))
            out.append(VGroup(kpi_board(P(4.2, 0.75)), lbl("目標達成？", P(4.2, -0.4), C_SUB)))
        if S.on("f6"):
            out.append(big_stamp("獎勵駭客", C_RED, P(4.2, 2.2), -10, 0.048))
        return out
    if S.only("f7", "f16"):
        red = S.on("f7b")
        bot_box = container_box(P(-4.4, 0.2), 2.8, 3.0, "執行殼 Harness", C_SUB) if S.on("f8") else VGroup()
        out.append(VGroup(bot_box, alarm(P(-4.4, 0.05), 0.75, "red" if red else "awake", zzz=False), lbl("Repo-Bot", P(-4.4, -0.95), C_WHITE, True)))
        lit = sum(S.on(x) for x in ("f9", "f11", "f12", "f15"))
        out.append(VGroup(*[shield(P(2.4 + 0.95 * j, 2.5), f"0{j + 1}", C_GUARD, 0.7, lit=j < lit) for j in range(4)]))
        if S.at("f7") or S.at("f7b"):
            iss = VGroup(bento_card(4.6, 1.8, stroke=C_RED if red else CARD_STROKE, pos=P(0.6, 0.6)), B("GitHub Issue", 0.042, C_WHITE).move_to(P(0.6, 1.1)))
            if red:
                iss.add(lbl("藏著 Prompt Injection", P(0.6, 0.45), C_RED, True), *[Arrow(P(-0.6 + 0.8 * j, 0.0), P(-0.6 + 0.8 * j, -0.6), buff=0, stroke_width=3).set_color(C_RED) for j in range(4)])
            out.append(iss)
            return out
        if S.only("f8", "f10"):
            out.append(VGroup(container_box(P(2.6, 0.05), 4.2, 2.7, "控制面 Gateway", C_GUARD), mini_icon("file", P(2.6, 0.35), C_GUARD, 1.6), lbl("安全設定", P(2.6, -0.45), C_GUARD, True)))
            out.append(VGroup(Arrow(P(-3.85, 0.6), P(-3.2, 0.6), buff=0, stroke_width=5).set_color(C_RED), cross(P(-3.0, 0.6), C_RED, 1.0)))
            if S.on("f9"):
                out.append(Text("/workspace", font=MONO, font_size=20, color=C_WHITE).move_to(P(-4.4, 0.95)))
            return out
        if S.only("f10", "f12"):
            out.append(VGroup(Circle(radius=0.32).set_stroke(C_DIM, 2.5).move_to(P(-1.5, 0.9)), lbl("箱子裡沒有金鑰", P(-1.5, 1.6), C_RED, True)))
            if S.on("f11"):
                out.append(VGroup(bento_card(2.4, 1.6, stroke=C_AMBER, pos=P(0.6, 0.2)), B("外部 Proxy", 0.040, C_AMBER).move_to(P(0.6, 0.6)), key_icon(P(0.6, -0.05), C_AMBER, 1.3)))
                out.append(VGroup(Line(P(1.8, 0.2), P(3.9, 0.2)).set_stroke(C_RED, 3), cross(P(2.75, 0.2), C_RED, 1.0),
                                  src_badge("web", P(4.5, 0.2), C_SUB, 1.2), lbl("外傳目標", P(4.5, -0.5), C_SUB)))
                out.append(lbl("網路封死", P(2.8, -0.5), C_RED, True))
            return out
        if S.only("f12", "f14"):
            out.append(VGroup(mini_icon("bot", P(0.2, 0.3), C_GUARD, 1.8), shield(P(0.95, 0.3), "", C_GUARD, 1.0), lbl("守門員模型", P(0.2, -0.7), C_GUARD, True)))
            out.append(VGroup(Arrow(P(-3.6, 0.95), P(-0.5, 0.95), buff=0, stroke_width=4).set_color(C_RED), lbl("刪 main", P(-2.0, 1.35), C_RED, True)))
            out.append(VGroup(Arrow(P(-0.6, 0.15), P(-3.4, -0.4), buff=0, stroke_width=4).set_color(C_GUARD), lbl("退回", P(-2.0, -0.6), C_GUARD, True)))
            if S.on("f13"):
                out.append(VGroup(mini_approval(P(3.6, 1.1)), lbl("只有高風險才送人類", P(3.6, 0.35), C_STALE, True), mini_icon("person", P(3.6, -0.6), C_WHITE, 1.1)))
            return out
        out.append(VGroup(*[RoundedRectangle(corner_radius=0.06, width=0.9, height=0.5).set_fill(CARD_BG2, 1).set_stroke(C_RED, 2).move_to(P(-1.6 + 0.18 * j, 1.4 - 0.18 * j)) for j in range(5)],
                          lbl("垃圾 PR", P(-1.2, 1.95), C_RED, True)))
        out.append(VGroup(id_badge(P(-1.3, -0.35), C_GUARD, grey=S.on("f15")), lbl("代理自己的身分", P(-1.3, -1.0), C_GUARD, True)))
        if S.on("f15"):
            out.append(VGroup(Circle(radius=0.38).set_fill(C_RED, 0.8).set_stroke(C_WHITE, 3).move_to(P(1.5, 0.5)), lbl("急停", P(1.5, -0.2), C_RED, True)))
        out.append(VGroup(mini_icon("person", P(4.2, 0.6), C_WHITE, 1.2), id_badge(P(4.2, -0.35), C_GREEN), lbl("員工帳號照常", P(4.2, -1.0), C_GREEN, True)))
        return out
    # f16～f18
    names = ["OpenAI", "Anthropic", "LangChain"]
    for i, nm in enumerate(names):
        x = -3.6 + 3.6 * i
        g = VGroup(pill_badge(nm, C_SUB, 0.15, 0.042, C_WHITE, P(x, 2.4)))
        if S.on("f18"):
            g.add(T("商業產品", 0.038, C_SUB).move_to(P(x, 1.8)))
        out.append(g)
    if S.on("f17"):
        fr = RoundedRectangle(corner_radius=0.2, width=6.0, height=2.5).set_stroke(C_AMBER, 4).move_to(P(0, -0.25))
        inner = VGroup(fr, alarm(P(0, -0.45), 0.75, "awake"))
        for j, p_ in enumerate((P(-3.75, 0.55), P(3.75, 0.55), P(-3.75, -1.05), P(3.75, -1.05))):
            inner.add(shield(p_, f"0{j + 1}", C_GUARD, 0.8))
        out.append(inner)
        out.append(B("權限：系統外部、確定性地強制", 0.046, C_AMBER).move_to(P(0, -1.75)) if False else lbl("權限：系統外部強制", P(0, 0.6), C_AMBER, True))
    else:
        out.append(fade(alarm(P(0, -0.45), 0.75, "awake"), 0.4))
    return out


# ============================ sc08 三句帶走 ============================
def sc08(k):
    S = _Seq("sc08", k)
    out = [dark_canvas(C_GREEN, P(0, 1.8)), badge("3 句帶走", C_GREEN)]
    txt = [["Always-on 是體感", "休眠才是常態"], ["核准、記憶", "都會過期"], ["沉默是合法選項", "權限靠外部鎖死"]]
    cols = [C_SLEEP, C_STALE, C_GUARD]
    need = ["g2", "g4", "g5"]
    for i, (lines, col) in enumerate(zip(txt, cols)):
        x = -4.1 + 3.7 * i
        on = S.on(need[i])
        g = VGroup(bento_card(3.5, 4.0, stroke=col if on else CARD_STROKE, pos=P(x, 0.55)), num_badge(f"0{i + 1}", col, P(x - 1.35, 2.1)))
        if on:
            g.add(VGroup(*[B(l, 0.038, C_WHITE) for l in lines]).arrange(DOWN, buff=0.14).move_to(P(x, -0.55)))
            if i == 0:
                g.add(alarm(P(x - 0.6, 0.95), 0.45, "awake" if S.at("g3") else "sleep", zzz=False), envelope(P(x + 0.75, 0.95), C_INBOX, 1.0))
            elif i == 1:
                g.add(B("v3 ≠ v4", 0.042, C_STALE).move_to(P(x, 1.25)), chain_links(P(x - 0.8, 0.6), P(x + 0.8, 0.6), 4, C_MEM))
            else:
                g.add(zipper_mouth(P(x - 0.7, 0.95), C_SLEEP, 1.0), lock_icon(P(x + 0.8, 0.95), C_GUARD, 1.1))
        out.append(g)
    if S.on("g6"):
        out.append(plumb_at(P(5.95, -1.2), 0.24, mood="happy"))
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


FIT_BOX = (-6.2, 6.2, -1.62, 2.86)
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
            dy = (2 * CAM[0][1] - tb - bot) if badges else (Y0 + Y1) / 2 - (top + bot) / 2
            dy = max(min(dy, Y1 - top), Y0 - bot)
            for m in body:
                m.shift(UP * dy)
        for m in out:
            if getattr(m, "is_badge", False):
                m.fixed_layout = True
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
