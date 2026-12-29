#!/bin/sh
# 自治团的 Blender 渲染入口，和近景用同一个排队。用法：art/orgs/autonomy/render.sh <脚本名，如 room> [参数]
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../.." && pwd)"; N="$1"; shift
W=1600; P=; for a in "$@"; do [ "$P" = "--w" ] && W="$a"; P="$a"; done
KIND=small MAX=6; [ "$W" -ge 3000 ] && KIND=big MAX=3
. "$ROOT/art/near/common/queue.sh"; take "$KIND" "$MAX" || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/$N.py" -- "$@" > "$ROOT/out/orgs/autonomy/${LOG:-$N}.log" 2>&1; r=$?
grep -E '^出图|用处理器' "$ROOT/out/orgs/autonomy/${LOG:-$N}.log"; [ $r -ne 0 ] && grep -A12 Traceback "$ROOT/out/orgs/autonomy/${LOG:-$N}.log"; exit $r
