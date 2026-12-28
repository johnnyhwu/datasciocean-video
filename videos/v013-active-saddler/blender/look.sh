#!/bin/zsh
# 用法：look.sh sc05 [格,格,…｜句id:比例,…]；不給格數＝每句 0.5 與 0.93 各一格。拼成 out/<id>/blender/look-<場>.png
cd "${0:A:h}/../../.."
FR=$(uv run python - $1 "${2:-}" <<'P'
import json, sys
s = next(x for x in json.load(open("videos/v013-active-saddler/timeline.json"))["scenes"] if x["id"] == sys.argv[1])
T = {q["id"]: q for q in s["sentences"]}
f = lambda i, r: round((T[i]["start"] + float(r) * (T[i]["end"] - T[i]["start"])) * 30) + 1
a = sys.argv[2]
print(",".join(str(f(*x.split(":"))) if ":" in x else x for x in a.split(",")) if a else ",".join(f"{f(i, .5)},{f(i, .93)}" for i in T))
P
)
uv run python videos/v013-active-saddler/blender/build.py $1 --stills $FR | grep "SAFEFRAME\|失敗"
uv run python - $1 $FR <<'P'
import sys
from PIL import Image, ImageDraw
s, fr = sys.argv[1], sys.argv[2].split(",")
d = "out/v013-active-saddler/blender/"
c, w = (4, 480) if len(fr) > 12 else (3, 640)
h = w * 9 // 16
for k in range(0, len(fr), 24):
    p = fr[k:k + 24]
    S = Image.new("RGB", (w * c, h * -(-len(p) // c)))
    D = ImageDraw.Draw(S)
    for i, f in enumerate(p):
        S.paste(Image.open(f"{d}_{s}_stills/still_{int(f):04d}.png").convert("RGB").resize((w, h)), (i % c * w, i // c * h))
        D.text((i % c * w + 6, i // c * h + 4), f, fill="white")
    S.save(f"{d}look-{s}{'-' + str(k // 24 + 1) if len(fr) > 24 else ''}.png")
P
