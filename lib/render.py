"""渲染：每個場景各自渲染（平行、各用自己的 media 資料夾，避免文字快取互搶），再無損串接成 out/<id>/video.mp4。

用法：uv run python lib/render.py <影片 ID> [-q l|h] [--scenes sc03,sc05] [-j 4]

- 場景類別寫在 videos/<id>/scenes*.py，類別名＝場景 ID 首字大寫（sc01 → Sc01）。
- -q l：480p30，檢查用；-q h：1080p30，成片用。只重渲改過的場景：--scenes。
- 渲完印出每場的版面檢查（out/<id>/layout-<場>.txt）。同一場渲染失敗 3 次就停下回報（規格 §4.3）。
- 串接只在所有場景都有 1080p 檔時做（-q h）。格數必須等於 timeline 的 frames。
- Blender 鏡頭（選用，見 .agents/skills/animate/references/3d.md）：script.json 的場景寫 "engine": "blender"，
  並把 Blender 輸出放在 out/<id>/blender/<場景 ID>.mp4（或 .mov）。有檔就用 FFmpeg 縮放成本片解析度、30fps，
  並補尾格／截尾到 timeline 的格數，當成這一場的成片；沒有檔（本機沒有 Blender 或還沒渲）就自動降級，
  照常用 Manim 渲同名的 ThreeDScene 類別。
"""
import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from paths import ROOT, ffmpeg, load_timeline, out_dir, video_dir  # noqa: E402

RES = {"l": "480p30", "h": "1080p30"}
SIZE = {"l": (854, 480), "h": (1920, 1080)}
FPS = 30


def blender_clip(vid, sc):
    """engine=blender 的場景若已有 Blender 輸出就回傳路徑；否則 None（降級為 Manim ThreeDScene）。"""
    if sc.get("engine") != "blender":
        return None
    for ext in ("mp4", "mov"):
        p = out_dir(vid) / "blender" / f"{sc['id']}.{ext}"
        if p.exists():
            return p
    return None


def conform_cmd(src, dst, q, frames):
    """把外部片段轉成和 Manim 場景同規格（解析度、30fps、yuv420p、H.264），格數剛好等於 frames。"""
    w, h = SIZE[q]
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,"
          f"fps={FPS},tpad=stop_mode=clone:stop={frames}")
    return [ffmpeg(), "-v", "error", "-y", "-i", str(src), "-an", "-vf", vf, "-frames:v", str(frames),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), str(dst)]


def conform_one(vid, sc, q, src):
    sid = sc["id"]
    dst = out_dir(vid) / "media" / sid / "videos" / "blender" / RES[q] / f"{sid}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(conform_cmd(src, dst, q, sc["frames"]), capture_output=True, text=True)
    (out_dir(vid) / f"layout-{sid}.txt").write_text(f"OK（Blender 片段 {src.name}，{sc['frames']} 格；版面檢查不適用，改看 filmstrip／frames）\n")
    return (sid, dst, None) if r.returncode == 0 else (sid, None, f"Blender 片段轉檔失敗：{r.stderr.strip()[-400:]}")


def find_file(vid, cls):
    for f in sorted(video_dir(vid).glob("scenes*.py")):
        if re.search(rf"^class {cls}\(", f.read_text(), re.M):
            return f
    raise SystemExit(f"找不到場景類別 {cls}（videos/{vid}/scenes*.py）")


def render_one(vid, sid, q, sc=None):
    if sc is not None and (src := blender_clip(vid, sc)):
        return conform_one(vid, sc, q, src)
    cls = sid[0].upper() + sid[1:]
    f = find_file(vid, cls)
    od = out_dir(vid)
    media = od / "media" / sid
    env = {**os.environ, "YTV_VIDEO": vid, "PYTHONPATH": str(ROOT / "lib")}
    log = od / f"log-{sid}-{q}.txt"
    for k in range(3):
        r = subprocess.run([sys.executable, "-m", "manim", f"-q{q}", "--fps", "30", "--disable_caching",
                            "--media_dir", str(media), "-o", sid, str(f), cls],
                           cwd=ROOT, env=env, capture_output=True, text=True)
        log.write_text(r.stdout + "\n" + r.stderr)
        if r.returncode == 0:
            mp4 = next(media.rglob(f"{RES[q]}/{sid}.mp4"))
            return sid, mp4, None
    tail = "\n".join(r.stderr.strip().splitlines()[-12:])
    return sid, None, f"渲染失敗 3 次：{log}\n{tail}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("-q", default="l", choices=["l", "h"])
    ap.add_argument("--scenes", default="")
    ap.add_argument("-j", type=int, default=4)
    a = ap.parse_args()
    T = load_timeline(a.vid)
    sids = [s for s in a.scenes.split(",") if s] or [s["id"] for s in T["scenes"]]
    with ThreadPoolExecutor(a.j) as ex:
        by_id = {sc["id"]: sc for sc in T["scenes"]}
        for s in sids:
            sc = by_id.get(s, {})
            if sc.get("engine") == "blender":
                src = blender_clip(a.vid, sc)
                print(f"{s}: Blender 片段 {src}" if src else f"{s}: 沒有 Blender 片段，降級用 Manim ThreeDScene 渲染")
        res = list(ex.map(lambda s: render_one(a.vid, s, a.q, by_id.get(s)), sids))
    od = out_dir(a.vid)
    fails = [(s, e) for s, m, e in res if e]
    for s in sids:
        p = od / f"layout-{s}.txt"
        print(f"{s}: {p.read_text().strip() if p.exists() else '(沒有版面紀錄)'}")
    if fails:
        for s, e in fails:
            print(f"\n✗ {s}: {e}")
        sys.exit(1)
    if a.q == "h":
        clips = []
        for s in [x["id"] for x in T["scenes"]]:
            m = sorted((od / "media" / s).rglob(f"1080p30/{s}.mp4"), key=lambda x: x.stat().st_mtime, reverse=True)
            if not m:
                print(f"還沒有 {s} 的 1080p 檔，先不串接")
                return
            clips.append(m[0])
        lst = od / "concat.txt"
        lst.write_text("".join(f"file '{c}'\n" for c in clips))
        r = subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(od / "video.mp4")])
        if r.returncode:
            sys.exit("串接失敗")
        r = subprocess.run([ffmpeg(), "-i", str(od / "video.mp4"), "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True)
        frames = int(re.findall(r"frame=\s*(\d+)", r.stderr)[-1])
        print(f"video.mp4：{frames} 格（timeline {T['frames']}）{'✓' if frames == T['frames'] else '✗ 不一致'}")


if __name__ == "__main__":
    main()
