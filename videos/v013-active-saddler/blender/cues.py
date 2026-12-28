"""3D 場景的音效點 → out/<id>/sfx-<場景>.json（Blender 場景沒有 kit.at(sfx=)，所以寫成對照表）。

用法（repo 根目錄）：uv run python videos/v013-active-saddler/blender/cues.py
每點＝(句 id, 句內比例, 種類, 音量)，比例和各場 .py 的 F(句 id, 比例) 對齊；時間軸一變就重跑這支，再跑 lib/mix.py。
原則：只配「觀眾看得出的一下」（東西落定、燈變色、蓋章、數字揭曉），道具升降的過場不配，免得一直響。
sc11 的片尾動畫由 scenes.py 的 Sc11Tail 寫出，這裡保留它的點（t ≥ 片尾起點）、只重寫前面。
"""
import json
import sys
from pathlib import Path

VID = Path(__file__).resolve().parent.parent.name
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))
from paths import out_dir  # noqa: E402

CUES = {
    "sc01": [("h2", .12, "slide", .35), ("h2", .42, "thud", .45), ("h2", .82, "ding", .4)],
    "sc02": [("h3", .2, "thud", .35), ("h4", .3, "pop", .35), ("h4", .76, "click", .4), ("h5", .3, "pop", .35),
             ("h6", .34, "tick", .3), ("h6", .62, "slide", .3), ("h6", .72, "ding", .4)],
    "sc03": [("b3", .12, "pop", .35), ("b4", .45, "thud", .35), ("b5", .3, "click", .4), ("b6", .22, "ding", .38),
             ("b7", .55, "pop", .35), ("b8", .7, "click", .35), ("b9", .62, "thud", .4)],
    "sc04": [("c1", .62, "pop", .32), ("c3", .3, "ding", .35), ("c6", .3, "click", .35),
             ("c7", .5, "thud", .35), ("c10", .3, "scratch", .35), ("b10", .3, "pop", .32),
             ("c12", .18, "tick", .35), ("c13", .58, "thud", .38),
             ("c14", .36, "thud", .45)],
    "sc05": [("d1", .55, "knob", .4), ("d2", .18, "knob", .4), ("d5", .1, "slide", .35),
             ("d8", .12, "tick", .32), ("d8", .66, "ding", .35), ("d9", .9, "scratch", .35),
             ("d12", .24, "click", .35), ("d12", .78, "scratch", .35), ("d14", .5, "thud", .42),
             ("d16", .8, "ding", .35), ("d18", .84, "ding", .4), ],
    "sc06": [("e2", .2, "tick", .32), ("e3", .3, "pop", .35), ("e4", .74, "thud", .38),              ("e5", .74, "thud", .38), ("e8", .1, "tick", .3), ("e13", .24, "click", .38),
             ("e13", .78, "ding", .42), ("e14", .3, "pop", .32), ("s1x", .3, "slide", .3),
             ],
    "sc07": [("s1c", .75, "ding", .4), ("s2", .2, "pop", .32), ("s2", .75, "tick", .35)],
    "sc08": [("e15", .3, "pop", .32), ("e16", .48, "slide", .32), ("e17b", .4, "thud", .4), ("e18b", .2, "thud", .42)],
    "sc09": [("f1", .6, "pop", .32), ("f3", .12, "knob", .4), ("f3", .56, "knob", .4), ("f5", .55, "knob", .38),
             ("f6b", .35, "scratch", .35), ("f7", .1, "tick", .32), ("f8", .05, "tick", .32),              ("f9", .06, "tick", .32), ("f9", .58, "knob", .38), ("f10b", .45, "ding", .38),              ("f12b", .55, "thud", .42), ("f14b", .3, "scratch", .35)],
    "sc10": [("g1", .38, "thud", .35), ("g5", .5, "ding", .42), ("g5b", .26, "thud", .38),
             ("g5b", .8, "thud", .42), ("g6b", .2, "pop", .35), ("g7b", .28, "pop", .35), ("g7b", .63, "ding", .38),
             ("g9", .4, "tick", .32), ("g10", .5, "thud", .38), ("g10b", .35, "click", .38)],
    "sc11": [("r2", .16, "ding", .38), ("r3", .2, "ding", .38), ("r4", .16, "ding", .38), ("r4", .28, "knob", .35), ("r5", .1, "pop", .32)],
}

tl = json.loads((ROOT / "videos" / VID / "timeline.json").read_text())
n = 0
for sc in tl["scenes"]:
    q = {s["id"]: (s["start"], s["end"]) for s in sc["sentences"]}
    f = out_dir(VID) / f"sfx-{sc['id']}.json"
    tail = sc["duration"] - tl["end_screen"] if sc["id"] == tl["scenes"][-1]["id"] else None
    keep = [c for c in json.loads(f.read_text()) if c["t"] >= tail - .1] if tail and f.exists() else []
    out = [{"t": round(q[s][0] + r * (q[s][1] - q[s][0]), 3), "kind": k, "gain": g} for s, r, k, g in CUES[sc["id"]]]
    out.sort(key=lambda c: c["t"])
    assert all(b["t"] - a["t"] >= .4 for a, b in zip(out, out[1:])), sc["id"]
    f.write_text(json.dumps(out + keep))
    n += len(out + keep)
    print(sc["id"], len(out), "＋片尾", len(keep))
print("共", n)
