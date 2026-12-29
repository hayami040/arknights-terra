#!/bin/sh
# 拍灯塔内壁。art/orgs/inquisition/hall.sh wide|tall [宽] [只拍哪几张] [每点几次]。成品 3600 / 2300，每点 48 次，每套 13 张；图在 out/orgs/inquisition/hall_<宽>/。贴图没有就先跑 surfaces.py
cd "$(dirname "$0")/../../.." || exit 1; ROOT="$PWD"; node art/orgs/inquisition/seats.mjs; W="${2:-3600}"; [ -f "out/orgs/inquisition/tex/$1_高.npy" ] || art/r.sh art/orgs/inquisition/surfaces.py "$1" || exit 1
KIND=small MAX=6; [ "$W" -ge 3000 ] && KIND=big MAX=3; . art/near/common/queue.sh; take "$KIND" "$MAX" || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/inquisition/hall.py -- "$1" "$W" "$PWD/out/orgs/inquisition/hall_$W" "${3:-all}" "${4:-48}" 2>&1 | grep -E "拍好|Error|Traceback|line [0-9]|没有显卡"
