"""影片 vs 分鏡：每句句尾的影格和該句分鏡圖比對，差太多代表有東西被蓋住、殘留或沒到位。
  .venv/bin/python videos/v014-agent-skills/board_diff.py [-q l|h] [--scenes sc05]
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "lib"))
from paths import ffmpeg  # noqa: E402

V = Path(__file__).parent.name
ap = argparse.ArgumentParser()
ap.add_argument("-q", default="l")
ap.add_argument("--scenes", default="")
a = ap.parse_args()
T = json.loads((R / "videos" / V / "timeline.json").read_text())
B = {p.stem.split("-", 1)[1]: p for p in (R / "out" / V / "board").glob("*.png")}
W, H = 480, 270
jobs = []
for sc in T["scenes"]:
    if a.scenes and sc["id"] not in a.scenes.split(","):
        continue
    clip = next((R / "out" / V / "media" / sc["id"]).rglob(f"{'480p30' if a.q == 'l' else '1080p30'}/{sc['id']}.mp4"))
    for s in sc["sentences"]:
        jobs.append((sc["id"], s["id"], clip, max(s["start"], s["end"] - .05)))


def one(j):
    sid, k, clip, t = j
    raw = subprocess.run([ffmpeg(), "-v", "error", "-ss", f"{t:.3f}", "-i", str(clip), "-frames:v", "1", "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    f = Image.frombytes("RGB", (W, H), raw).filter(ImageFilter.GaussianBlur(3))
    b = Image.open(B[f"{k}-{sid}"]).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(3))
    d = np.abs(np.asarray(f, int) - np.asarray(b, int)).max(2)[int(H * .08):int(H * .82)]
    return k, float((d > 28).mean() * 100), t


with ThreadPoolExecutor(6) as ex:
    res = sorted(ex.map(one, jobs), key=lambda r: -r[1])
for k, v, t in res[:25]:
    print(f"{k}\t{v:.2f}%\t@{t:.2f}s")
