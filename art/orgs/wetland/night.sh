#!/bin/sh
# 排队渲夜景：art/orgs/wetland/night.sh 输出文件夹 [--w 1920] …
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; W=1920; P=; for a in "$@"; do [ "$P" = "--w" ] && W="$a"; P="$a"; done
. "$ROOT/art/near/common/queue.sh"; if [ "$W" -ge 3000 ]; then take big 3; else take small 6; fi || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$ROOT/art/orgs/wetland/night.py" -- "$@"
