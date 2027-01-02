"""各場分鏡平行渲染（同時 4 場），合併成一份 out/<id>/board/ 與 layout-board.txt，再拼圖。
用法：python videos/v015-bitter-lesson-tool-calling/board_par.py [sc03 sc05…]   # 不給就全部；只重畫有改的場"""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VID = "v015-bitter-lesson-tool-calling"
ROOT = Path(__file__).resolve().parents[2]
O = ROOT / "out" / VID
ALL = [s["id"] for s in json.loads((ROOT / "videos" / VID / "script.json").read_text())["scenes"]]
todo = sys.argv[1:] or ALL


def run(sid):
    env = dict(os.environ, BOARD_ONLY=sid, BOARD_PART="1", YTV_VIDEO=VID, PYTHONPATH=f"lib:videos/{VID}",
               DYLD_FALLBACK_LIBRARY_PATH=str(ROOT / ".sysdeps/lib"))
    shutil.rmtree(O / "board-parts" / sid, ignore_errors=True)
    r = subprocess.run([sys.executable, "-m", "manim", "-qm", "--media_dir", f"out/{VID}/media/board-{sid}", f"videos/{VID}/board.py", "Storyboard"],
                       cwd=ROOT, env=env, capture_output=True, text=True)
    return sid, r.returncode, (r.stdout + r.stderr)[-700:]


with ThreadPoolExecutor(4) as ex:
    bad = [x for x in ex.map(run, todo) if x[1]]
for sid, _, log in bad:
    print(f"✗ {sid}\n{log}")
if bad:
    sys.exit(1)
shutil.rmtree(O / "board", ignore_errors=True)
(O / "board").mkdir(parents=True)
beats, probs = [], []
for sid in ALL:
    d = O / "board-parts" / sid
    for b in json.loads((d / "board/beats.json").read_text()):
        n = len(beats) + 1
        shutil.copy(d / "board" / f"{b['n']:02d}-{b['name']}.png", O / "board" / f"{n:02d}-{b['name']}.png")
        beats.append({**b, "n": n})
        probs += [f"{b['name']}：{p}" for p in b["problems"]]
(O / "board/beats.json").write_text(json.dumps(beats, ensure_ascii=False, indent=1))
(O / "layout-board.txt").write_text("\n".join(dict.fromkeys(probs)) or "OK")
subprocess.run([sys.executable, "lib/checks/board.py", VID], cwd=ROOT, check=True)
