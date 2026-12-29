#!/bin/sh
# 渲广场：art/orgs/dublinn/render.sh <输出文件夹> [square.py 的参数…]。和近景共用排队，不抢别人的位子
cd "$(dirname "$0")/../../.." || exit 1; ROOT="$PWD"; . art/near/common/queue.sh; take small 6 || exit 3
O="$1"; shift; case "$O" in /*) ;; *) O="$ROOT/$O";; esac; mkdir -p "$O"; L="$O/_log_$$.txt"
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/dublinn/square/square.py -- "$O" "$@" > "$L" 2>&1; r=$?; grep -E "Error|square.py" "$L"; grep -c Saved "$L"; exit $r
