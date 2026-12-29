#!/bin/sh
# 盒墙的渲染入口，先排队：art/orgs/volcano/render.sh 布局.json 输出.png [--side back] [--w 2400] [--samples 64]
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; take small 6 || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/volcano/boxes.py -- "$@" 2>&1 | grep -E '^(出图|用处理器)|Error|Traceback|line ' 
