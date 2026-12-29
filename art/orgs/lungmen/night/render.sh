#!/bin/sh
# 渲夜街第三版，先排队：render.sh wide|tall 倍数 采样 base,gov,lgd,pl,lee [--crop x0,y0,x1,y1]
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh
case " $* " in *--crop*) take small 6 || exit 3;; *) if [ "$(echo "$2 >= 1.5" | bc)" = 1 ]; then take big 3 || exit 3; else take small 6 || exit 3; fi;; esac
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$HERE/street.py" -- "$@" > "out/orgs/lungmen/night/_$$.log" 2>&1; r=$?      # 渲坏了要报错退出，不能让后面拿着旧图接着合成
grep -E '^(出图|面数)|Error|line [0-9]+, in' "out/orgs/lungmen/night/_$$.log" | cut -c1-200 | tail -12; exit $r
