#!/bin/sh
# 木桌、信纸、照片边、信封从头出一遍：art/orgs/routezero/stationery.sh [desk sheet print bundle open 里的哪几样]，一样一样渲，约 3 分钟
cd "$(dirname "$0")/../../.." || exit 1; O=art/orgs/routezero/out; T=$O/tex2; mkdir -p $O/desk
[ -f $T/desk_colour.png ] && [ $T/desk_colour.png -nt art/orgs/routezero/wood.py ] || art/r.sh art/orgs/routezero/wood.py $T || exit 1
[ -f $T/kraft.png ] && [ $T/kraft.png -nt art/orgs/routezero/paper.py ] || art/r.sh art/orgs/routezero/paper.py $T || exit 1
for k in ${@:-desk sheet print bundle open}; do
  case $k in desk) w=3200;; print) w=1600;; *) w=2400;; esac
  "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/routezero/stationery.py -- $T $k $O/desk --w ${WIDE:-$w} --samples ${SAMPLES:-128} > $O/desk/$k.log 2>&1 || { grep -A9 -E 'Traceback|Error' $O/desk/$k.log | head -14; exit 1; }
  echo "$k 好了"
done
