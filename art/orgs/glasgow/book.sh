#!/bin/sh
# 渲本子：art/orgs/glasgow/book.sh wide|tall [一个单位几个像素，默认 2] [采样，默认 64] [哪几层，如 room,p1，默认全部]
cd "$(dirname "$0")/../../.." || exit 1; M="${1:?写 wide 或 tall}"; mkdir -p out/orgs/glasgow/shot/$M; L=out/orgs/glasgow/shot/$M/book.log
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/glasgow/book.py -- "$M" "${2:-2}" "${3:-64}" "${4:-}" > $L 2>&1 || { grep -A9 -E 'Traceback|Error' $L | head -20; exit 1; }
grep 出图 $L
