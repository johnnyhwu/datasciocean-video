"""把分鏡寫回 script.json：screen＝畫面上真的有的字（從 builder 抽），visual＝NOTE。改了 board.py 就跑一次。
  YTV_VIDEO=v015-bitter-lesson-tool-calling DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" .venv/bin/python -W ignore videos/v015-bitter-lesson-tool-calling/sync.py
"""
import json
import re
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D.parents[1] / "lib"), str(D)]
import kit  # noqa: E402
from board import BUILDERS, NOTE  # noqa: E402

_T = kit.Text.__init__


def init(self, text, *a, **k):          # Text.text 會去掉空格，另外記原文
    _T(self, text, *a, **k)
    self.raw = text


kit.Text.__init__ = init
f = D / "script.json"
d = json.loads(f.read_text())
for sc in d["scenes"]:
    for i, s in enumerate(sc["sentences"]):
        out = []
        for m in BUILDERS[sc["id"]](i):
            for x in m.get_family():
                r = getattr(x, "raw", "").strip()
                if r and r not in (">_", "{", "}", "＝") and x.get_fill_opacity() > .05 and r not in out:
                    out.append(r)
        s["screen"], s["visual"] = out, NOTE[s["id"]]
f.write_text(json.dumps(d, ensure_ascii=False, indent=1))
ks = [t for sc in d["scenes"] for s in sc["sentences"] for t in s["screen"]]
print(len(set(ks)), "種畫面字"); print([s["id"] for sc in d["scenes"] for s in sc["sentences"] if len(s["screen"]) > 6])
