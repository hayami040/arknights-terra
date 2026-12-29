#!/bin/sh
# 横竖两张正式底图一起出，再合成网页图：art/orgs/furnace/pit_all.sh [倍数 2]。火那一遍采样多一点，窗缝少一点；四个 Blender 同时开，自己排队
D="$(dirname "$0")"; Z="${1:-2}"
for w in 横 竖; do "$D/pit.sh" $w "$Z" 64 火 & "$D/pit.sh" $w "$Z" 40 冷,窗 & done; wait
"$D/../../r.sh" "$D/pit_paint.py"
