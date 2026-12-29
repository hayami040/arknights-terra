#!/bin/sh
# 渲龙门的夜街：art/orgs/lungmen/street.sh wide|tall [放大几倍] [采样] [只渲哪几遍，如 base,lee]。先排队，和近景共用一套队伍
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; mkdir -p out/orgs/lungmen
if [ "$(echo "${2:-0.6} >= 1.2" | bc)" = 1 ]; then take big 3 || exit 3; else take small 6 || exit 3; fi
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/lungmen/street.py -- "$1" "${2:-0.6}" "${3:-48}" "${4:-}" > "out/orgs/lungmen/_street_$1.log" 2>&1; r=$?
grep -E '^(出图|面数)|Error|line [0-9]+, in' "out/orgs/lungmen/_street_$1.log" | tail -14; exit $r
