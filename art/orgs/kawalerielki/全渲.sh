#!/bin/sh
# 首屏和档案用的图全部渲一遍，到 出图/，再转成网页图。可以只写要的：全渲.sh hall crest board
cd "$(dirname "$0")/../../.." || exit 1; A=art/orgs/kawalerielki; O=$PWD/$A/出图; mkdir -p "$O"
B="$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"; run() { "$B" -b -P "$@" 2>&1 | grep -E "Error|line [0-9]|Saved"; }
for w in ${@:-hall crest board}; do case $w in
hall) run $A/石拱.py -- $O/hall-wide.png 2400 1500; run $A/石拱.py -- $O/hall-wide-drum.png 1440 900 drum; run $A/石拱.py -- $O/hall-tall.png 1435 2065 tall; run $A/石拱.py -- $O/hall-tall-drum.png 820 1180 tall drum;;
crest) for k in nearl union pinus armorless; do for m in lit dark sweep; do run $A/队徽.py -- $k $m $O/$k-$m.png 960; done; done;;
board) for k in wide tall; do for m in off on; do run $A/吊屏.py -- $k $m $O/board-$k-$m.png 2; done; done;;
esac; done; art/r.sh $A/进网页.py
