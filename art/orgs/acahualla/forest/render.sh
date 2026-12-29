#!/bin/sh
# 渲阿卡胡拉俯瞰，先排队：render.sh 输出.exr [--w 宽] [--spp 采样] [--crop …] [--no …]
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; . "$ROOT/art/near/common/queue.sh"
case " $* " in *--crop*) take small 6 || exit 3;; *" --w 2"[0-9][0-9][0-9]" "*|*" --w 3"[0-9][0-9][0-9]" "*) take big 3 || exit 3;; *) take small 6 || exit 3;; esac
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/scene.py" -- "$@" 2>&1 | grep --line-buffered -E '出图|Error|Traceback|File |line [0-9]|Time:.*Saving'
