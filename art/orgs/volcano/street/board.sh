#!/bin/sh
# 渲档案的路牌，先排队：board.sh 输出.png 哪一拨 家里几行 外面几行 [--w 宽] [--spp 采样]
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; . "$ROOT/art/near/common/queue.sh"
case " $* " in *" --part "*) take small 6 || exit 3;; *" --w 2"[0-9][0-9][0-9]" "*|*" --w 3"[0-9][0-9][0-9]" "*) case " $* " in *--crop*) take small 6 || exit 3;; *) take big 3 || exit 3;; esac;; *) take small 6 || exit 3;; esac
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/board.py" -- "$@" 2>&1 | grep --line-buffered -E '出图|面数|Error|Traceback|File|line [0-9]'
