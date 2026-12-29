#!/bin/sh
# 拍一张：art/orgs/blacksteel/r2.sh wide|tall lit|dim|plates 输出 [range2.py 的参数]。整张底图的正式尺寸排 big，别的排 small
cd "$(dirname "$0")/../../.." || exit 1; ROOT="$PWD"; K="$4 $5 $6 $7 $8 $9"; KIND=small; MAX=6; case "$2 $K" in lit*"--k 2"*|dim*"--k 2"*) KIND=big; MAX=3;; esac; . art/near/common/queue.sh; take $KIND $MAX || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/blacksteel/range2.py -- "$@" 2>&1 | grep -E "拍好|Error|Traceback|line [0-9]|没有显卡|Time"
