#!/bin/sh
# 渲首屏的底：art/orgs/furnace/pit.sh 横|竖 [倍数 2] [采样 96] [哪几遍 火,冷,窗]。先排队，位子由近景那套队伍管。渲完跑 art/r.sh art/orgs/furnace/pit_paint.py
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; mkdir -p out/orgs/furnace
big=$(echo "${2:-2} >= 1.4" | bc); if [ "$big" = 1 ]; then take big 3 || exit 3; else take small 6 || exit 3; fi
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/furnace/pit.py -- "$1" "${2:-2}" "${3:-96}" "${4:-火,冷,窗}" > "out/orgs/furnace/_pit_$1_$$.log" 2>&1; r=$?
grep -E '^(出图|用处理器|外圈高|面)|Error|line [0-9]+, in' "out/orgs/furnace/_pit_$1_$$.log" | tail -12; exit $r
