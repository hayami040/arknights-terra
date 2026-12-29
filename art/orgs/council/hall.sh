#!/bin/sh
# 渲大殿：art/orgs/council/hall.sh 横|竖 [缩放] [采样] [--only 组,组] [--crop 左,上,右,下]。先排队，同时最多几个由近景那套队伍管
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh
w="$1"; z="${2:-0.5}"; n="${3:-48}"; [ $# -ge 3 ] && shift 3 || shift $#
big=$(echo "$z >= 1.4" | bc); case " $* " in *" --crop "*) big=0;; esac; [ "$big" = 1 ] && { take big 3 || exit 3; } || { take small 6 || exit 3; }
L="out/orgs/council/_hall_$w$HALL_TAG.log"; "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/council/hall.py -- "$w" "$z" "$n" "$@" > "$L" 2>&1; r=$?
grep -E '^(搭好|渲好|出图|用处理器)|Error|line [0-9]+, in' "$L" | tail -14; exit $r
