#!/bin/sh
# 拍档案里的实物，几样同时拍。art/orgs/inquisition/things.sh [宽的倍数，默认 1] [每点几次] ；只拍哪几样写在前面，如 WANT="lamp book"。图在 out/orgs/inquisition/things/。拍完跑 things_web.py 转成网页图。纸和皮的贴图没有就先跑 surfaces.py book page skin
cd "$(dirname "$0")/../../.." || exit 1; ROOT="$PWD"; O="$PWD/out/orgs/inquisition/things"; mkdir -p "$O"; B="$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"; K="${1:-1}"; N="${2:-128}"
. art/near/common/queue.sh; take small 6 || exit 3
for q in "lamp 960" "chain 240" "book 2880" "page 1800"; do set -- $q; case " ${WANT:-lamp chain book page} " in *" $1 "*) W=$(python3 -c "print(round($2*$K))"); "$B" -b --factory-startup --python-exit-code 1 --python art/orgs/inquisition/things.py -- "$1" "$W" "$O" "$N" 2>&1 | grep -E "拍好|Error|line [0-9]" & ;; esac; done; wait
