#!/bin/sh
# 渲法庭，排队：hall.sh 输出.png [宽] [采样]。正式的 2400 宽、128 采样，约一分钟
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; . "$ROOT/art/near/common/queue.sh"; take small 6 || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/hall.py" -- "$@" 2>&1 | grep --line-buffered -E '出图|Error|Traceback|File|line [0-9]'
