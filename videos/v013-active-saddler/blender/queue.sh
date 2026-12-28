#!/bin/zsh
# 過夜渲染佇列：一場一場跑（同時開多個 Blender 沒有更快）。每場 build.py 都先跑 Safe-Frame，有違規就不渲、跳下一場。
# 用法：./queue.sh sc03 sc04 …；進度寫在 out/v013-active-saddler/blender/queue.log
cd "$(dirname "$0")/../../.."
L=out/v013-active-saddler/blender/queue.log
while pgrep -f "build.py hook" >/dev/null; do sleep 10; done      # 先等 sc01＋sc02 那一鏡渲完
for s in "$@"; do
  echo "$(date '+%m-%d %H:%M') $s 開始" >> $L
  a=(${s%%:*}); [[ $s == *:* ]] && a+=(--range ${s#*:})          # 「sc04:1990-2135」＝只補渲這幾格
  uv run python videos/v013-active-saddler/blender/build.py $a >> $L 2>&1; rc=$?
  echo "$(date '+%m-%d %H:%M') $s 結束 exit=$rc" >> $L
done
echo "$(date '+%m-%d %H:%M') 佇列跑完" >> $L
