#!/bin/sh
# 渲双塔广场：art/orgs/twintowers/plaza.sh wide|tall|plinth [缩放] [采样] [只渲一块 x0,y0,x1,y1]。先排队，和近景共用一套队伍
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; mkdir -p out/orgs/twintowers
if [ "$1" != plinth ] && [ -z "$4" ] && [ "$(echo "${2:-0.5} >= 1.2" | bc)" = 1 ]; then take big 3 || exit 3; else take small 6 || exit 3; fi
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/twintowers/plaza.py -- "$1" "${2:-0.5}" "${3:-48}" $4 > "out/orgs/twintowers/_plaza_$1${4:+_crop}.log" 2>&1; r=$?
grep -E '^(出图|用处理器|搭好|渲好)|Error|line [0-9]+, in' "out/orgs/twintowers/_plaza_$1${4:+_crop}.log" | tail -12; exit $r
