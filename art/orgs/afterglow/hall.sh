#!/bin/sh
# 渲夕照厅：art/orgs/afterglow/hall.sh wide|tall [缩放] [采样] [只渲一块 x0,y0,x1,y1 或 -] [只渲哪几组]。先排队，和近景共用一套队伍
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; mkdir -p out/orgs/afterglow
if [ "$(echo "${2:-0.5} >= 1.56" | bc)" = 1 ]; then take big 3 || exit 3; else take small 6 || exit 3; fi
L="out/orgs/afterglow/_hall_$1$(echo "${4:-}" | tr -dc 0-9)_${5:-}.log"
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/afterglow/hall.py -- "$1" "${2:-0.5}" "${3:-48}" "${4:--}" ${5:+"$5"} > "$L" 2>&1; r=$?
grep -E '^(出图|渲好|搭好|用处理器)|Error|line [0-9]+, in|Warning: .*node' "$L" | tail -30; exit $r
