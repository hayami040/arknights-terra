#!/bin/sh
# 渲雪：art/orgs/council/snow.sh wide|tall <家徽|-> [每 u 几个像素] [采样] [网格粗细]。先算网格，再排队渲染
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh
art/r.sh art/orgs/council/snow_mesh.py "$1" "$2" "${5:-1}" || exit 1
big=$(echo "${3:-1} >= 1.6" | bc); [ "$big" = 1 ] && { take big 3 || exit 3; } || { take small 6 || exit 3; }
L="out/orgs/council/snow/_$1_$2.log"; "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/council/snow.py -- "$1" "$2" "${3:-1}" "${4:-64}" > "$L" 2>&1; r=$?
grep -E '^(出图|用处理器)|Error|line [0-9]+, in|Time:' "$L" | tail -6; exit $r
