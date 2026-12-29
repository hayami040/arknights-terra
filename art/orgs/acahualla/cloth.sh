#!/bin/sh
# 拍一块布：art/orgs/acahualla/cloth.sh <代号> [种子]      轮廓、上色都在 cloth_paint.py
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; O="$ROOT/out/orgs/acahualla/$1"
art/r.sh art/orgs/acahualla/cloth_paint.py outline "$1" || exit 1
take small 6 || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/acahualla/cloth.py -- "${O}_mask.png" "$O" "${2:-3}" > "${O}.log" 2>&1 || { grep -A12 -E 'Traceback|Error' "${O}.log"; exit 1; }
give; art/r.sh art/orgs/acahualla/cloth_paint.py paint "$1"
