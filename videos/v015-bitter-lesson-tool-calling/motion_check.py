"""動作表檢查：MOTIONS 的關鍵字在該句畫面上找不找得到；沒有動作的句子也列出來。
  PYTHONPATH=lib:videos/v015-bitter-lesson-tool-calling YTV_VIDEO=v015-bitter-lesson-tool-calling .venv/bin/python -W ignore videos/v015-bitter-lesson-tool-calling/motion_check.py
"""
import json
from pathlib import Path

import scenes as S
from board import BUILDERS
from manim import Text, VGroup


def words(f):
    out = []
    for c in (f.__closure__ or ()):
        v = c.cell_contents
        for g in (v if isinstance(v, (tuple, list)) else (v,)):
            if callable(g) and getattr(g, "__closure__", None):
                out += words(g)
            elif isinstance(g, str) and f.__qualname__.split(".")[0] in ("m_pulse", "m_flash", "m_wiggle", "m_nudge"):
                out.append(g)
    return out


spec = json.loads((Path(__file__).parent / "script.json").read_text())
for sc in spec["scenes"]:
    for k, s in enumerate(sc["sentences"]):
        r = BUILDERS[sc["id"]](k)
        r = r[0] if isinstance(r, tuple) else r
        mobs = [m for m in (r if isinstance(r, list) else [r])]
        txt = [t.text.replace(" ", "") for m in mobs for t in m.get_family() if isinstance(t, Text)]
        m = S.MOTIONS.get(s["id"])
        miss = [w for w in words(m) if not S._hits(mobs, w)] if m else None
        if m is None or miss:
            print(s["id"], "沒有動作" if m is None else f"找不到 {miss}", "｜畫面", txt, "｜", s["display"][:24])
