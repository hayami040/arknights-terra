#!/bin/sh
# 渲双塔正面图：art/orgs/twintowers/plate.sh [塔身宽合多少像素] [采样]
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; mkdir -p out/orgs/twintowers; take small 6 || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/twintowers/plate.py -- "${1:-120}" "${2:-24}" > out/orgs/twintowers/_plate.log 2>&1; r=$?
grep -E '^出图|Error|line [0-9]+, in' out/orgs/twintowers/_plate.log | tail -8; exit $r
