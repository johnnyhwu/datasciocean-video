"""v013 Blender 高光鏡頭與 3D 縮圖的建置腳本（在 repo 根目錄用 uv run 執行，不在 Blender 裡）。

用法：
  uv run python videos/v013-active-saddler/blender/build.py sc03 [--stills 1,200,400]   # 只渲幾格預覽（960×540）
  uv run python videos/v013-active-saddler/blender/build.py sc03                        # 全片段 → out/<id>/blender/sc03.mp4
  uv run python videos/v013-active-saddler/blender/build.py thumb                       # 3D 縮圖 → out/<id>/blender/thumb-a.png
  uv run python videos/v013-active-saddler/blender/build.py hook [--check] [--par 2]            # sc01＋sc02 一鏡到底（全 3D 修理廠）
                                                                                         # → 切成 out/<id>/blender/sc01.mp4、sc02.mp4
- --range 916-1955,2010-2100：只補渲這幾段（前提：這些格以外的鏡頭與道具都沒變；用 BL_POSE 輸出的鏡頭軌跡比對）。
  其餘的格從已壓好的 .mp4 拆回來；含淡入淡出的頭尾格一律重渲。
- 每場壓完、格數驗證無誤，就立刻刪掉 _<場>_frames/ 的逐幀 PNG（lib/cleanup.py）。
- hook：先跑 Safe-Frame 檢查（safeframe.py；報告 out/<id>/blender/safeframe-hook.json），有違規就不渲；--check 只檢查不渲。

- 格數取 timeline.json 該場的 frames（再多渲 10 格，render.py 會截到剛好）。
- PNG 序列 → FFmpeg：H.264、30fps、yuv420p；頭尾各 0.4 秒淡入淡出到底色 #032027（hook 的第一格就是完整構圖，不淡入）。
- .blend、PNG、mp4 都在 out/<id>/blender/，不進 git。
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VID = HERE.parent.name
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "lib"))
from cleanup import drop_frames, restore_frames  # noqa: E402
from paths import ffmpeg  # noqa: E402

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
OUT = ROOT / "out" / VID / "blender"
FADES = {}                                  # {場: (淡入秒, 淡出秒)}；沒列＝(0.4, 0.4)
SCRIPTS = {"thumb": "thumb_towers.py", "hook": "hook3d.py",
           **{f"sc{i:02d}": f"sc{i:02d}.py" for i in range(3, 12)}}
SPLIT = {"hook": ("sc01", "sc02")}


def join_tail(work, n, tail):
    """sc11：3D 內容 n 格 ＋ Manim 片尾 tail 格（從 3D 最後一格長出來）→ sc11.mp4。"""
    shutil.copy(work / f"f_{n:04d}.png", OUT / "sc11-last.png")
    media = OUT / "_tail"
    env = {**os.environ, "YTV_VIDEO": VID, "PYTHONPATH": str(ROOT / "lib"), "DYLD_FALLBACK_LIBRARY_PATH": str(ROOT / ".sysdeps/lib")}
    r = subprocess.run([sys.executable, "-m", "manim", "-qh", "--fps", "30", "--disable_caching", "--media_dir", str(media), "-o", "tail",
                        str(ROOT / "videos" / VID / "scenes.py"), "Sc11Tail"], cwd=ROOT, env=env, capture_output=True, text=True)
    (OUT / "log-tail.txt").write_text(r.stdout + r.stderr)
    if r.returncode:
        sys.exit(f"片尾渲染失敗（{OUT / 'log-tail.txt'}）")
    src = next(media.rglob("1080p30/tail.mp4"))
    dst = OUT / "sc11.mp4"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-framerate", "30", "-start_number", "1", "-t", f"{n / 30:.4f}", "-i", str(work / "f_%04d.png"),
                    "-i", str(src), "-filter_complex",
                    "[0:v]fade=t=in:st=0:d=0.4:color=0x032027,format=yuv420p,setsar=1[a];[1:v]fps=30,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v]",
                    "-map", "[v]", "-frames:v", str(n + tail), "-c:v", "libx264", "-crf", "16", "-r", "30", str(dst)], check=True)
    print(dst)


def main():
    sid = sys.argv[1]
    if sid in ("sc01", "sc02"):
        sys.exit("sc01＋sc02 是一鏡到底，請用 build.py hook（--range 用合併後的格號）")
    stills = sys.argv[sys.argv.index("--stills") + 1] if "--stills" in sys.argv else ""
    tl = json.loads((ROOT / "videos" / VID / "timeline.json").read_text())
    fr = {s["id"]: s["frames"] for s in tl["scenes"]}
    parts = SPLIT.get(sid, (sid,))
    frames = sum(fr.get(p, 1) for p in parts) + 10
    tail = round(tl["end_screen"] * 30) if sid == "sc11" else 0      # sc11 最後 20 秒是頻道片尾動畫（Manim），3D 只渲到它之前
    frames -= tail
    check = "--check" in sys.argv
    work = OUT / (f"_{sid}_stills" if stills else f"_{sid}_frames")
    rng = sys.argv[sys.argv.index("--range") + 1].split(",") if "--range" in sys.argv else []
    if work.exists() and not stills and not check and not rng:
        shutil.rmtree(work)
    work.mkdir(parents=True, exist_ok=True)
    cmd = [BLENDER, "-b", "--factory-startup", "-P", str(HERE / SCRIPTS[sid]), "--", str(work), str(frames)]
    if stills:
        cmd.append(f"stills:{stills}")
    if check:
        cmd.append("--check")
        if "--verify" in sys.argv:
            cmd.append("--verify")
    par = int(sys.argv[sys.argv.index("--par") + 1]) if "--par" in sys.argv else 1
    if par > 1 and not stills and not check and sid not in SPLIT and sid != "thumb":   # 先整場檢查一次，分段渲染就不各跑一遍
        c = subprocess.run(cmd + ["--check"], capture_output=True, text=True)
        if c.returncode or "SAFEFRAME 0\n" not in c.stdout:
            sys.exit(f"{sid}：Safe-Frame 沒過，不渲染\n" + c.stdout[-1500:])
        os.environ["BL_CHECKED"] = "1"
    if rng and not check and not stills:       # 逐幀 PNG 壓完就刪了：先從 .mp4 拆回來，再重渲淡入淡出過的頭尾格
        if sid in SPLIT:
            (a, b), first = SPLIT[sid], 1 + fr[SPLIT[sid][0]]
            restore_frames(OUT / f"{a}.mp4", work, fr[a])
            restore_frames(OUT / f"{b}.mp4", work, fr[b] + 10, first=first)
        else:
            restore_frames(OUT / f"{sid}.mp4", work, frames - 10 + tail if sid == "sc11" else frames, n=frames - 10)
            rng.append("1-13")
        rng.append(f"{frames - 23}-{frames}")
    if rng:                                    # 只補渲改過的格（其餘沿用舊 PNG），再整場重組
        c = subprocess.run(cmd + ["--check"], capture_output=True, text=True)
        if c.returncode or "SAFEFRAME 0\n" not in c.stdout:
            sys.exit(f"{sid}：Safe-Frame 沒過，不渲染\n" + c.stdout[-1500:])
        for x in rng:
            r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "BL_CHECKED": "1", "BL_RANGE": x})
            if r.returncode:
                break
    elif par > 1 and not stills and not check:   # 同一張 GPU 開 N 個 Blender 分段渲（場景同步在 CPU，平行有加速）
        cuts = [1 + round(i * frames / par) for i in range(par + 1)]
        procs = [subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                  env={**os.environ, "BL_RANGE": f"{cuts[i]}-{cuts[i + 1] - 1}"}) for i in range(par)]
        outs = [p.communicate()[0] for p in procs]
        r = subprocess.CompletedProcess(cmd, max(p.returncode for p in procs), "\n".join(outs), "")
    else:
        r = subprocess.run(cmd, capture_output=True, text=True)
    (OUT / f"log-{sid}.txt").write_text(r.stdout[-20000:] + "\n" + r.stderr[-20000:])
    for ln in r.stdout.splitlines():
        if ln.startswith("SAFEFRAME") or ln.startswith("   ") and ("格" in ln):
            print(ln)
    if r.returncode:
        sys.exit(f"Blender 失敗（{OUT / f'log-{sid}.txt'}）")
    if check:
        return
    if stills or sid == "thumb":
        print("\n".join(str(p) for p in sorted(work.glob("*.png"))))
        return
    if sid in SPLIT:
        a, b = SPLIT[sid]
        na, nb = fr[a], fr[b]
        for name, start, n, (fi, fo) in ((a, 1, na, (0, 0)), (b, 1 + na, nb + 10, (0, 0.4))):
            vf = [f"fade=t=out:st={(n - 10 if name == b else n) / 30 - fo:.3f}:d={fo}:color=0x032027"] if fo else []
            dst = OUT / f"{name}.mp4"
            subprocess.run([ffmpeg(), "-v", "error", "-y", "-framerate", "30", "-start_number", str(start), "-i", str(work / "f_%04d.png"),
                            "-frames:v", str(n), "-vf", ",".join(vf + ["format=yuv420p"]), "-c:v", "libx264", "-crf", "16", "-r", "30", str(dst)],
                           check=True)
            print(dst)
        drop_frames(work, {OUT / f"{a}.mp4": na, OUT / f"{b}.mp4": nb + 10})
        return
    got = len(list(work.glob("f_*.png")))
    if got < frames:
        sys.exit(f"{sid}：只渲出 {got}/{frames} 格，不合成")
    if sid == "sc11":
        join_tail(work, frames - 10, tail)
        return drop_frames(work, {OUT / "sc11.mp4": frames - 10 + tail})
    fi, fo = FADES.get(sid, (0.4, 0.4))
    n = frames - 10
    vf = []
    if fi:
        vf.append(f"fade=t=in:st=0:d={fi}:color=0x032027")
    vf.append(f"fade=t=out:st={n / 30 - fo:.3f}:d={fo}:color=0x032027")
    dst = OUT / f"{sid}.mp4"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-framerate", "30", "-start_number", "1", "-i", str(work / "f_%04d.png"),
                    "-vf", ",".join(vf + ["format=yuv420p"]), "-c:v", "libx264", "-crf", "16", "-r", "30", str(dst)], check=True)
    print(dst)
    drop_frames(work, {dst: frames})


if __name__ == "__main__":
    main()
