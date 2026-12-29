#!/bin/sh
# 三种窗口、正反两面，一共六张墙，出完转成网页图。已经有的不重出；要重出先把 out/near/_volcano/wall/ 里那张移走
cd "$(dirname "$0")/../../.." || exit 1; O="$PWD/out/near/_volcano/wall"; mkdir -p "$O"
one() { for side in front back; do [ -s "$O/$2-$side.png" ] || art/orgs/volcano/render.sh "art/orgs/volcano/布局_$1.json" "$O/$2-$side.png" --w "$3" --samples 48 --side $side || exit 1; done; }
one 宽 wide 2880; one 宽_16比9 wide16 2880; one 竖 tall 1640
art/r.sh tools/site/orgs/volcano_textures.py
