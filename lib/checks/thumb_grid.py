"""縮圖識別區與「混入 8 張競品」2 秒盲測（YT-P0-5）。規格與模板見 publish-prep 第 2 節。

用法：
  uv run python lib/checks/thumb_grid.py stamp <影片 ID> [--thumbs A,B,C]
      在左上角固定位置蓋上承諾句「一個動畫看懂」（原檔先備份到 out/<id>/thumbgrid/unstamped/；已蓋過的跳過）
  uv run python lib/checks/thumb_grid.py fetch "<主題搜尋詞>"
      用 YouTube Data API 抓同題競品縮圖到 out/_channel/thumb-competitors/<主題>/（唯讀，約 100 單位配額）
  uv run python lib/checks/thumb_grid.py build <影片 ID> --query "<主題搜尋詞>" --topic "Skill|SKILL.md" [--topic "AI|Agent"]
      [--thumbs A,B,C] [--competitors 資料夾] [--seed N]
      每張候選各拼一張 3×3：out/<id>/thumbgrid/blind/<候選>/grid.png（只給審查員這個資料夾）
      真實座標寫在 out/<id>/thumbgrid/key.json（不給審查員看）
  uv run python lib/checks/thumb_grid.py score <影片 ID>
      讀 out/<id>/thumbgrid/answers/<候選>.json（審查員回的 JSON），結果寫 videos/<id>/review/thumbgrid.json

--topic 是「主題算認對」的關鍵詞，看到答案之前就要定：同一個 --topic 內用 | 分隔同義詞（任一個就算），多個 --topic 要全部命中。
競品來源依序：--competitors 資料夾 → 主題快取 → 不足 8 張時用同頻道舊片補滿（沒有網路也能跑，但只算暫定）。

判定：主題認對，而且排進前 3。結束碼 0＝至少一張候選通過；1＝沒有一張通過；3＝有候選達標，但競品不足 8 張、用了同頻道舊片補（暫定，審查包要註明）。
"""
import argparse
import hashlib
import json
import random
import re
import shutil
import sys
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from paths import ROOT  # noqa: E402

CELL = (240, 135)               # 手機推薦列的大小
N_COMP, TOP = 8, 3
GAP, LABEL = 16, 22             # 格子間距；格子上方的編號列（編號不壓在縮圖上）
EXTS = {".png", ".jpg", ".jpeg", ".webp"}

# 固定小識別區（1280×720 座標；左上角。右下角是 YouTube 時長標籤，不能放）
PROMISE = "一個動畫看懂"
BADGE = (32, 28, 372, 100)      # x0, y0, x1, y1
BADGE_BG, BADGE_FG = (250, 204, 21), (10, 14, 26)
BUSY = 15                       # 識別區底下的亮度標準差上限（實測舊縮圖：留白 ≤ 9，有主體或字 ≥ 23）


# ---------- 識別區 ----------
def badge():
    w, h = BADGE[2] - BADGE[0], BADGE[3] - BADGE[1]
    im = Image.new("RGB", (w, h), BADGE_BG)
    ImageDraw.Draw(im).text((w / 2, h / 2), PROMISE, font=ImageFont.truetype(str(ROOT / "assets/fonts/NotoSansCJKtc-Bold.otf"), 50),
                            fill=BADGE_FG, anchor="mm")
    return im


def load16x9(p, size=(1280, 720)):
    """讀圖並置中裁成 16:9。"""
    with Image.open(p) as im:
        return ImageOps.fit(im.convert("RGB"), size, Image.LANCZOS)


def has_badge(im):
    diff = ImageChops.difference(im.crop(BADGE), badge())
    return sum(ImageStat.Stat(diff).mean) / 3 < 12


def stamp(im):
    """蓋上識別區；底下已經有主體或字就拒絕（回 ValueError），不蓋掉內容。"""
    if has_badge(im):
        return im
    sd = ImageStat.Stat(im.crop(BADGE).convert("L")).stddev[0]
    if sd > BUSY:
        raise ValueError(f"左上角識別區 {BADGE} 底下有內容（亮度標準差 {sd:.0f} > {BUSY}），先在 thumb.py 把它移開")
    out = im.copy()
    out.paste(badge(), BADGE[:2])
    return out


# ---------- 競品 ----------
def slug(q):
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "-", q.lower()).strip("-")
    if not s:
        raise ValueError("主題搜尋詞是空的")
    return s


def cache_dir(q, root=ROOT):
    return root / "out/_channel/thumb-competitors" / slug(q)


def images(folder, seen=()):
    """資料夾內能讀的圖，內容相同的只留一張。seen 是要排除的內容雜湊。"""
    out, seen = [], set(seen)
    for p in sorted(Path(folder).iterdir()) if folder and Path(folder).is_dir() else []:
        if p.suffix.lower() not in EXTS:
            continue
        try:
            h = digest(p)
        except OSError:
            print(f"讀不了，跳過：{p.name}", file=sys.stderr)
            continue
        if h not in seen:
            seen.add(h)
            out.append(p)
    return out


def digest(p):
    return hashlib.sha256(load16x9(p, CELL).tobytes()).hexdigest()


def channel_thumbs(vid, root=ROOT):
    """同頻道其他影片採用的縮圖，新的在前。只當沒有網路時的替補。"""
    out = []
    for d in sorted((root / "videos").glob("v*"), reverse=True):
        f = d / "upload.json"
        if d.name == vid or not f.exists():
            continue
        t = json.loads(f.read_text()).get("thumbnail")
        if t and (root / t).exists():
            out.append(root / t)
    return out


def pick(vid, folder, exclude, rng, root=ROOT):
    """回傳 [(路徑, 來源)] 共 8 張。真競品超過 8 張時隨機抽；不足用同頻道舊片補，仍不足就報錯。"""
    comp = images(folder, exclude)
    if len(comp) > N_COMP:
        comp = rng.sample(comp, N_COMP)
    got = [(p, "competitor") for p in comp]
    seen = set(exclude) | {digest(p) for p in comp}
    for p in channel_thumbs(vid, root):
        if len(got) == N_COMP:
            break
        if digest(p) not in seen:
            seen.add(digest(p))
            got.append((p, "channel_fallback"))
    if len(got) < N_COMP:
        raise ValueError(f"對照縮圖只有 {len(got)} 張，要 {N_COMP} 張：用 fetch 抓，或手動存到 {folder}")
    return got


def fetch(yt, query, dst, own_channel, get=None):
    """搜尋同題影片，把縮圖（320×180）存進 dst。唯讀。回傳存了幾張。"""
    get = get or (lambda u: urllib.request.urlopen(u, timeout=15).read())
    r = yt.search().list(part="snippet", q=query, type="video", order="relevance", regionCode="TW",
                         relevanceLanguage="zh-Hant", maxResults=25).execute()
    dst.mkdir(parents=True, exist_ok=True)
    n, src = 0, {}
    for it in r.get("items", []):
        sn, v = it["snippet"], it["id"]["videoId"]
        url = sn.get("thumbnails", {}).get("medium", {}).get("url")
        if sn["channelId"] == own_channel or not url:
            continue
        try:
            Image.open(BytesIO(data := get(url))).verify()
        except Exception as e:                      # 單張抓不到不影響其他張
            print(f"縮圖抓不到 {v}：{e}", file=sys.stderr)
            continue
        (dst / f"{v}.jpg").write_bytes(data)
        src[v] = {"title": sn["title"], "channel": sn["channelTitle"]}
        n += 1
    (dst / "sources.json").write_text(json.dumps({"query": query, "videos": src}, ensure_ascii=False, indent=1))
    return n


# ---------- 九宮格 ----------
def box(cell):
    """第 1～9 格縮圖在 grid.png 上的 [x, y, w, h]。"""
    r, c = divmod(cell - 1, 3)
    return [GAP + c * (CELL[0] + GAP), GAP + LABEL + r * (CELL[1] + LABEL + GAP), *CELL]


def compose(candidate, comps, rng):
    """回傳 (九宮格圖, 格子對照)。對照照格號排，含真實座標與來源。"""
    if len(comps) != N_COMP:
        raise ValueError(f"需要剛好 {N_COMP} 張對照")
    items = [(candidate, "candidate"), *comps]
    rng.shuffle(items)
    sheet = Image.new("RGB", (GAP + 3 * (CELL[0] + GAP), GAP + 3 * (CELL[1] + LABEL + GAP)), (15, 15, 15))
    dr, font = ImageDraw.Draw(sheet), ImageFont.truetype(str(ROOT / "assets/fonts/NotoSansCJKtc-Bold.otf"), 16)
    cells = []
    for i, (p, kind) in enumerate(items, 1):
        x, y, w, h = box(i)
        sheet.paste(load16x9(p, CELL), (x, y))
        dr.text((x, y - LABEL), str(i), font=font, fill=(200, 200, 200))
        cells.append({"cell": i, "row": (i - 1) // 3 + 1, "col": (i - 1) % 3 + 1, "box": [x, y, w, h], "kind": kind, "file": str(p)})
    return sheet, cells


def build(vid, thumbs, folder, topic, seed, root=ROOT):
    V, O = root / "videos" / vid, root / "out" / vid / "thumbgrid"
    if not topic or not all(t for g in topic for t in g):
        raise ValueError("--topic 不能是空的")
    cand = {n: V / "thumbs" / f"{n}.png" for n in thumbs}
    for n, p in cand.items():
        if not p.exists():
            raise ValueError(f"找不到候選縮圖 {p}")
        if not has_badge(load16x9(p)):
            raise ValueError(f"{n} 左上角沒有固定識別區「{PROMISE}」，先跑 stamp")
    rng = random.Random(seed)
    comps = pick(vid, folder, {digest(p) for p in cand.values()}, rng, root)
    for d in ("blind", "answers"):                  # 舊的格子與答案對不上新的座標，一起清掉
        shutil.rmtree(O / d, ignore_errors=True)
    (O / "answers").mkdir(parents=True)
    key = {"video": vid, "seed": seed, "cell_size": list(CELL), "topic": topic,
           "provisional": any(k != "competitor" for _, k in comps), "grids": {}}
    for n, p in cand.items():
        sheet, cells = compose(p, comps, rng)
        d = O / "blind" / n
        d.mkdir(parents=True)
        sheet.save(d / "grid.png")
        key["grids"][n] = {"answer_cell": next(c["cell"] for c in cells if c["kind"] == "candidate"),
                           "grid_sha": hashlib.sha256((d / "grid.png").read_bytes()).hexdigest()[:12], "cells": cells}
    (O / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1))
    return key


# ---------- 計分 ----------
def score_one(grid, ans, topic):
    """ans＝{"cells": {"1": 主題, …, "9": …}, "rank": [格號 ×9]}。格式不對就 ValueError，不猜。"""
    try:
        rank = [int(x) for x in ans["rank"]]
        seen = {int(k): str(v) for k, v in ans["cells"].items()}
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise ValueError(f"答案格式不對：{e!r}") from None
    if sorted(rank) != list(range(1, 10)) or sorted(seen) != list(range(1, 10)):
        raise ValueError("rank 與 cells 都要剛好包含 1～9 格各一次")
    me = grid["answer_cell"]
    told = seen[me].lower()
    ok = all(any(w.lower() in told for w in g) for g in topic)
    pos = rank.index(me) + 1
    return {"cell": me, "rank": pos, "said": seen[me], "topic_ok": ok, "pass": ok and pos <= TOP}


def score(key, answers):
    """answers＝{候選: 審查員 JSON}，每張候選都要有。verdict：pass／provisional／fail。"""
    missing = [n for n in key["grids"] if n not in answers]
    if missing:
        raise ValueError(f"還沒有這些候選的答案：{'、'.join(missing)}")
    res = {n: score_one(g, answers[n], key["topic"]) for n, g in key["grids"].items()}
    good = any(r["pass"] for r in res.values())
    return {"verdict": "fail" if not good else "provisional" if key["provisional"] else "pass",
            "topic": key["topic"], "seed": key["seed"], "results": res}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("stamp", "build", "score"):
        p = sub.add_parser(c)
        p.add_argument("vid")
        if c != "score":
            p.add_argument("--thumbs", default="A,B,C")
        if c == "build":
            p.add_argument("--query", default="", help="主題搜尋詞（決定用哪個快取資料夾）")
            p.add_argument("--competitors", type=Path, help="自己指定競品縮圖資料夾")
            p.add_argument("--topic", action="append", required=True, help="認對主題的關鍵詞，同義詞用 | 分隔；可重複")
            p.add_argument("--seed", type=int, default=None)
    sub.add_parser("fetch").add_argument("query")
    a = ap.parse_args()

    if a.cmd == "fetch":
        from upload import EXPECTED_CHANNEL_ID, service
        d = cache_dir(a.query)
        n = fetch(service(), a.query, d, EXPECTED_CHANNEL_ID)
        print(f"{n} 張 → {d}" + ("" if n >= N_COMP else f"（不足 {N_COMP} 張，換個大一點的詞）"))
        return
    O = ROOT / "out" / a.vid / "thumbgrid"
    if a.cmd == "stamp":
        for n in a.thumbs.split(","):
            p = ROOT / "videos" / a.vid / "thumbs" / f"{n}.png"
            im = load16x9(p)
            if has_badge(im):
                print(f"{n}：已經有識別區")
                continue
            out = stamp(im)
            (O / "unstamped").mkdir(parents=True, exist_ok=True)
            shutil.copy(p, O / "unstamped" / p.name)
            out.save(p)
            print(f"{n}：已蓋上「{PROMISE}」")
        return
    if a.cmd == "build":
        if not (a.query or a.competitors):
            ap.error("build 要給 --query 或 --competitors")
        folder = a.competitors or cache_dir(a.query)
        if a.competitors and not folder.is_dir():
            raise ValueError(f"找不到競品資料夾 {folder}")
        seed = a.seed if a.seed is not None else random.SystemRandom().randrange(2 ** 32)
        key = build(a.vid, a.thumbs.split(","), folder, [[w.strip() for w in t.split("|")] for t in a.topic], seed)
        print(f"→ {O / 'blind'}：{'、'.join(key['grids'])} 各一張；一張派一位全新的 ux-reviewer，不要給 key.json")
        if key["provisional"]:
            print(f"⚠ 同題競品不足 {N_COMP} 張，用同頻道舊片補滿：結果只算暫定")
        return
    key = json.loads((O / "key.json").read_text())
    ans = {f.stem: json.loads(f.read_text()) for f in (O / "answers").glob("*.json")}
    r = score(key, ans)
    dst = ROOT / "videos" / a.vid / "review/thumbgrid.json"
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
    for n, x in r["results"].items():
        print(f"{n}：{'✓' if x['pass'] else '✗'} 第 {x['rank']} 名，主題{'認對' if x['topic_ok'] else '認錯'}（「{x['said']}」）")
    print({"pass": "通過", "provisional": "暫定通過（對照不是 8 張同題競品，審查包要註明）", "fail": "不通過：沒有一張候選同時認對主題又排進前 3"}[r["verdict"]])
    sys.exit({"pass": 0, "fail": 1, "provisional": 3}[r["verdict"]])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError) as e:
        sys.exit(f"✗ {e}")
