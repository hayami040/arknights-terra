#!/bin/sh
# 渲中控室：room.sh high|tall|low [盘的半径渲多少像素] [采样]，排队和近景渲染共用。产物 out/orgs/milliarium/<镜头>.exr、_wet.png、.json
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh
if [ "${2:-300}" -ge 700 ] 2>/dev/null; then take big 3; else take small 6; fi || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/milliarium/room.py -- "$@" 2>&1 | grep -E "出图|Error|error|line|Traceback|处理器"
