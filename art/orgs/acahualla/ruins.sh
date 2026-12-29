#!/bin/sh
# 拍旧址：art/orgs/acahualla/ruins.sh [--small]       出 out/orgs/acahualla/ruins.png
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; take small 6 || exit 3; O="$ROOT/out/orgs/acahualla/ruins"
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/acahualla/ruins.py -- "$O.png" $1 > "$O.log" 2>&1 || { grep -A12 -E 'Traceback|Error' "$O.log"; exit 1; }; echo "看 $O.png"
