"""中繼檔清理：避免逐幀 PNG 與可重建的中繼檔塞滿硬碟（使用者 2026-12-28 鐵律；規則見 docs/setup.md「硬碟與中繼檔」）。

1. 逐幀 PNG：渲染腳本把一場壓成 .mp4 後呼叫 drop_frames()，格數對了就立刻刪掉那一場的 PNG 資料夾，不對就中止、保留 PNG。
   之後只補渲幾格時，用 restore_frames() 從 .mp4 拆回其餘的格。
2. 完片收尾：只留成片、字幕與 metadata。
     uv run python lib/cleanup.py <影片 ID>         # 預演：列出會刪什麼、留什麼
     uv run python lib/cleanup.py <影片 ID> --go    # 真的刪（影片定版排程之後、合併收尾時才做：旁白音檔也會刪，重做要重新合成）
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ROOT, SHORT_DIRS, ffmpeg  # noqa: E402

FRAME_DIR = re.compile(r"_.+_frames|_f_.+")     # 長片每場 _<場>_frames/；Short 每段 _f_<段>/
META = {".srt", ".ass", ".vtt", ".txt", ".json"}


def count_frames(clip: Path) -> int:
    """實際解碼一遍數格數；檔案缺、壞、解碼有錯都回 0。"""
    if not Path(clip).is_file():
        return 0
    r = subprocess.run([ffmpeg(), "-xerror", "-i", str(clip), "-map", "0:v:0", "-fps_mode", "passthrough", "-f", "null", "-"], capture_output=True, text=True)
    n = re.findall(r"frame=\s*(\d+)", r.stderr)
    return int(n[-1]) if r.returncode == 0 and n else 0


def drop_frames(work: Path, clips: dict) -> None:
    """clips＝{mp4 路徑: 應有格數}。全部相符才刪 work；有一個不符就中止並保留 PNG。"""
    work = Path(work)
    if not FRAME_DIR.fullmatch(work.name) or work.is_symlink():
        raise ValueError(f"{work} 不是逐幀資料夾，不刪")
    if not clips:
        raise ValueError("沒有指定要驗證的 .mp4，不刪")
    for clip, want in clips.items():
        got = count_frames(clip)
        if got != want:
            sys.exit(f"{clip}：{got} 格，應為 {want} 格。PNG 保留在 {work}")
    shutil.rmtree(work)
    print(f"已驗證 {'、'.join(Path(c).name for c in clips)} 格數，刪除 {work.name}/")


def restore_frames(clip: Path, work: Path, want: int, first: int = 1, n: int | None = None) -> None:
    """把 .mp4 拆回 work/f_%04d.png（從 first 開始編號，取前 n 格）。want＝clip 應有格數，不符就中止（時間軸變了要整場重渲）。"""
    got = count_frames(clip)
    if got != want:
        sys.exit(f"{clip}：{got} 格，應為 {want} 格，不能只補渲；請整場重渲")
    Path(work).mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(clip), "-frames:v", str(n or want), "-start_number", str(first),
                    str(Path(work) / "f_%04d.png")], check=True)


def plan(od: Path, vid: str, extra_keep=()):
    """回傳 (留, 刪)：只留 deliver/ 的最終成片、Short 兩支成片，以及最上層、deliver/、short/ 的字幕與 metadata。"""
    finals = {od / "deliver" / f"{vid}{s}.mp4" for s in ("", "-nomusic")} | {Path(p) for p in extra_keep}
    finals |= {od / d / f for d in SHORT_DIRS.values() for f in ("short-yt.mp4", "short-social.mp4")}
    meta_dirs = {od, od / "deliver", *(od / d for d in SHORT_DIRS.values())}
    keep, drop = [], []
    for p in sorted(od.rglob("*")):
        if p.is_dir() and not p.is_symlink():
            continue
        ok = p in finals or (p.parent in meta_dirs and p.suffix in META and not p.name.startswith(("log-", "layout-")))
        (keep if ok else drop).append(p)
    return keep, drop


def clean(od: Path, vid: str, go=False, extra_keep=()):
    keep, drop = plan(od, vid, extra_keep)
    if not any(p.parent == od / "deliver" and p.suffix == ".mp4" for p in keep):
        sys.exit(f"{od}/deliver/ 沒有最終成片，不清理")
    size = lambda ps: sum(p.lstat().st_size for p in ps) / 1e6
    print(f"留 {len(keep)} 個檔（{size(keep):.0f} MB）：")
    print("\n".join(f"  {p.relative_to(od)}" for p in keep))
    tops = sorted({p.relative_to(od).parts[0] for p in drop})
    print(f"{'刪' if go else '會刪'} {len(drop)} 個檔（{size(drop):.0f} MB），分布在：{'、'.join(tops) or '（無）'}")
    if go:
        for p in drop:
            p.unlink()
        for d in sorted((d for d in od.rglob("*") if d.is_dir() and not d.is_symlink()), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()


def main():
    import json
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--go", action="store_true", help="真的刪（沒加就只預演）")
    a = ap.parse_args()
    od = ROOT / "out" / a.vid
    if not re.fullmatch(r"v\d{3}-[a-z0-9-]+", a.vid) or not od.is_dir():
        sys.exit(f"找不到 out/{a.vid}/")
    up = ROOT / "videos" / a.vid / "upload.json"          # 上傳用的成片可能另外指定（例如無音樂版）
    v = json.loads(up.read_text()).get("video") if up.exists() else None
    clean(od, a.vid, a.go, [ROOT / v] if v else [])


if __name__ == "__main__":
    main()
