#!/bin/sh
# 三路光同时渲，再合成：passes.sh <wide|tall> <像素宽> <采样> [finish.py 的参数…]
cd "$(dirname "$0")/../../.." || exit 1; W="$1"; PX="$2"; N="$3"; shift 3
for p in 火 灯 底; do LOG="room_${W}_$p" art/orgs/autonomy/render.sh room --shape "$W" --w "$PX" --samples "$N" --pass "$p" & done; wait
art/r.sh art/orgs/autonomy/finish.py "$W" "$@"
