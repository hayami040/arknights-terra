#!/bin/sh
# 渲大厅：art/orgs/sui/hall.sh 横|竖|单 亮|暗 [缩放 1] [采样 64] [空] [框=左,上,右,下]。先排队，和近景同一套队伍
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; mkdir -p out/orgs/sui; . art/near/common/queue.sh
[ "$(echo "${3:-1} >= 1.5" | bc)" = 1 ] && { take big 3 || exit 3; } || { take small 6 || exit 3; }
L="out/orgs/sui/_hall_$1$2${5:+_试}.log"
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/sui/hall.py -- "$1" "$2" "${3:-1}" "${4:-64}" $5 $6 > "$L" 2>&1; r=$?
grep -E '^(出图|用处理器)|Error|line [0-9]+, in' "$L" | tail -8; exit $r
