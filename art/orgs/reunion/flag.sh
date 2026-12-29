#!/bin/sh
# 拍旗（排队）：art/orgs/reunion/flag.sh wide|tall [--test --w 1530 …]      贴图先跑 art/r.sh art/orgs/reunion/maps.py wide|tall
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; K="$1"; shift; N="$K"; case " $* " in *" --test "*) N="${K}_test";; esac
take small 6 || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/reunion/flag.py -- "$K" "$ROOT/out/orgs/reunion/$N" "$@" > "out/orgs/reunion/$N.log" 2>&1; r=$?; grep -E '^(布停|出图|用处)' "out/orgs/reunion/$N.log"; [ $r = 0 ] || grep -B2 -A14 -E 'Traceback|Error' "out/orgs/reunion/$N.log"; exit $r
