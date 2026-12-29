#!/bin/sh
# 渲风情街，先排队：render.sh 输出.png day|dusk [--w 宽] [--spp 采样] [--crop …] [--signs seats.json] [--lit …]
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; . "$ROOT/art/near/common/queue.sh"
case " $* " in *" --w 1640 "*) take big 3 || exit 3;; *" --w 2"[0-9][0-9][0-9]" "*|*" --w 3"[0-9][0-9][0-9]" "*) case " $* " in *--crop*) take small 6 || exit 3;; *) take big 3 || exit 3;; esac;; *) take small 6 || exit 3;; esac
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/street.py" -- "$@" 2>&1 | grep --line-buffered -E '出图|面数|Error|Traceback|File|line [0-9]'
