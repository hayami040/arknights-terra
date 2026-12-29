#!/bin/sh
# 排队用 Blender 渲一张：SCRIPT=crane.py art/orgs/salvage/sky.sh <wide|long|tall> <哪一层> 输出.png [--w 3600] …（crane.py 是桥和起重机，medal.py 是牌；云不走这里，见 sky_all.sh）
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; W=2600; P=; for a in "$@"; do [ "$P" = "--w" ] && W="$a"; P="$a"; done
. "$ROOT/art/near/common/queue.sh"; if [ "$W" -ge 3000 ]; then take big 3; else take small 6; fi || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$ROOT/art/orgs/salvage/${SCRIPT:-crane.py}" -- "$@" 2>&1 | grep -vE '^Fra:|^$|Saved|Time:'
