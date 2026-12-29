#!/bin/sh
# 渲大厅，先排队：hall.sh 输出名 day|night [--zoom 倍数] [--spp 采样] [--lit …] [--crop …]
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; . "$ROOT/art/near/common/queue.sh"
case " $* " in *" --crop "*) take small 6 || exit 3;; *" --zoom 2"*|*" --zoom 1.[5-9]"*) take big 3 || exit 3;; *) take small 6 || exit 3;; esac
LOG="$ROOT/out/orgs/menat/hall/_$1.log"; "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/hall.py" -- "$@" > "$LOG" 2>&1; r=$?
grep -E '^(搭好|出图)|Error|line [0-9]+, in' "$LOG" | tail -12; exit $r
