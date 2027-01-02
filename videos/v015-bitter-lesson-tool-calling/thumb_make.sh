#!/bin/zsh
# 三張縮圖 → thumbs/A|B|C.png（1280×720）；在 repo 根目錄執行
set -e
V=v015-bitter-lesson-tool-calling
DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" PYTHONPATH=lib:videos/$V YTV_VIDEO=$V .venv/bin/python -W ignore -m manim -qh -s --media_dir out/$V/thumb videos/$V/thumb.py ThumbA ThumbB ThumbC > out/$V/thumb.log 2>&1
.venv/bin/python -c "
from PIL import Image; import glob
for k in 'ABC':
    f=sorted(glob.glob(f'out/$V/thumb/images/thumb/Thumb{k}*.png'))[-1]
    Image.open(f).convert('RGB').resize((1280,720),Image.LANCZOS).save(f'videos/$V/thumbs/{k}.png')"
