#!/bin/sh
# 靶场、钢牌、顶梁、射击台的正式图全部出一遍，再转成网页图。渲染原图放 out/orgs/blacksteel/（约 200 MB，重出要用）。机器空时约 6 分钟
# art/orgs/blacksteel/final2.sh [只出哪几样，如 "wide-lit tall-lit"]
cd "$(dirname "$0")/../../.." || exit 1; O="$PWD/out/orgs/blacksteel"; mkdir -p "$O/plates" "$O/small"; A=art/orgs/blacksteel; B="$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"
for j in ${1:-wide-lit wide-dim tall-lit tall-dim wide-plates tall-plates wide-girder tall-girder wide-bench small}; do k=${j%%-*}; w=${j#*-}
  case $w in small) for p in end clip ring; do "$B" -b --factory-startup --python $A/small2.py -- "$O/small" $p 2>&1 | grep -E "Error|line [0-9]"; done;;
    lit|dim) $A/r2.sh $k $w "$O/$j.png" --k 2 --s 110;; plates) $A/r2.sh $k $w "$O/plates" --k 2.4 --s 128;; *) $A/r2.sh $k $w "$O/$j.png" --k 2 --s 128;; esac; done
