#!/bin/sh
# 渲染入口，先排队再开 Blender：art/near/common/render.sh <国> [--w 1600|3200] [--samples 24|64] [--draft] [--tag 代号] [--only 城]
# 宽 3000 以上的全机同时最多 3 个，小图同时最多 6 个。占位的程序已经不在了，位子自动收回；绝不结束别人的程序。
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../.." && pwd)"
W=1600; P=; for a in "$@"; do [ "$P" = "--w" ] && W="$a"; P="$a"; done
KIND=small MAX=6; [ "$W" -ge 3000 ] && KIND=big MAX=3
. "$HERE/queue.sh"; take "$KIND" "$MAX" || exit 3
SCENE="$HERE/scene.py"; [ -f "$HERE/../$1/scene.py" ] && SCENE="$HERE/../$1/scene.py"
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$SCENE" -- "$@"
