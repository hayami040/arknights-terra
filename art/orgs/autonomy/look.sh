#!/bin/sh
# 按成品尺寸只渲一块，看细节：look.sh <wide|tall> <名字> <x0,y0,x1,y1（设计稿坐标）> [采样]
cd "$(dirname "$0")/../../.." || exit 1; PX=4400; [ "$1" = tall ] && PX=1760
for p in 火 灯 底; do LOG="look_$2_$p" art/orgs/autonomy/render.sh room --shape "$1" --w "$PX" --samples "${4:-40}" --pass "$p" --crop "$3" --name "look_$2" >/dev/null 2>&1 & done; wait
art/r.sh art/orgs/autonomy/finish.py "$1" --name "look_$2" --crop "$3"
