#!/bin/sh
# 渲小羊，先排队：sheep.sh
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; . "$ROOT/art/near/common/queue.sh"
case " $* " in *" --w 2"[0-9][0-9][0-9]" "*|*" --w 3"[0-9][0-9][0-9]" "*) case " $* " in *--crop*) take small 6 || exit 3;; *) take big 3 || exit 3;; esac;; *) take small 6 || exit 3;; esac
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/sheep.py" -- "$@" 2>&1 | grep --line-buffered -E '出图|面数|Error|Traceback|File|line [0-9]'
