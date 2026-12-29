#!/bin/sh
# 炉膛那一小块：没有火苗的三路光，加前后两层火各自没被挡住的地方。给 fire_web.py 逐格合成活火用。约半分钟
cd "$(dirname "$0")/../../.." || exit 1; R=art/orgs/autonomy/render.sh
one() { S="$1"; W="$2"; C="$3"; for p in 火 灯 底; do LOG="hollow_${S}_$p" $R room --shape "$S" --w "$W" --samples 128 --pass "$p" --noflame --crop "$C" --name "hollow_$S" & done; for m in 0 1; do LOG="mask_${S}_$m" $R room --shape "$S" --w "$W" --samples 24 --pass 罩 --mask "$m" --crop "$C" --name "mask_${S}_$m" & done; wait; }
one wide 4400 424,530,604,656; one tall 1760 282,764,462,890
