#!/bin/sh
# 小车进场要的图从头出一遍：art/orgs/routezero/drive.sh [car|still|smoke|road|web …]，不写就全出。之后都要跑 web 才进网页。
# car 整段序列约 6 分钟（Blender 第一次用磨边那个节点要先编译 4 分钟，之后不用），still 停好的高清图，smoke 烟团，road 沥青，web 收拾成网页图和 json
cd "$(dirname "$0")/../../.." || exit 1; O=art/orgs/routezero/out/drive; D=art/orgs/routezero; mkdir -p "$O"
blender() { l="$O/$1.log"; shift; "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$@" > "$l" 2>&1 || { grep -A9 -E 'Traceback|Error' "$l" | head -14; exit 1; }; }
for k in ${@:-car still smoke road web}; do case $k in
  car) blender car $D/drive.py -- "$O/car" --k 1.7 --samples 48;;
  still) blender still $D/drive.py -- "$O/car" --still "$O/still.png" --k 4.39 --samples 160;;
  smoke) blender smoke $D/smoke.py -- "$O/smoke";;
  road) blender road $D/road.py -- "$O/road.png";;
  web) art/r.sh $D/drive_web.py;;
esac; done
