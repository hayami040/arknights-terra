#!/bin/sh
# 渲电视墙，先排队：art/orgs/kinseki/wall.sh wide|tall|file|fileTall off|on [缩放] [采样] [只渲哪一块：左,上,右,下，另存 _试.png]
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; mkdir -p out/orgs/kinseki
[ "$(echo "${3:-1} >= 1.8" | bc)" = 1 ] && { take big 3 || exit 3; } || { take small 6 || exit 3; }
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/kinseki/wall.py -- "$@" > "out/orgs/kinseki/_$1_$2.log" 2>&1; r=$?
grep -E '^(出图|用处理器)|Error|line [0-9]+, in|Time:' "out/orgs/kinseki/_$1_$2.log" | tail -6; exit $r
