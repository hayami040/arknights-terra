#!/bin/sh
# 网页用的底图从头渲一遍，都排队：web.sh [wide] [tall] [flags]。渲完跑 layers.sh
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D/../../../.."; O=out/orgs/acahualla/forest
for v in ${*:-wide tall flags}; do case $v in
  flags) for k in senran flint inam gwill durin; do "$D/banner.sh" $O/L_$k.exr $k --only flag --w 1400 --spp 96; done & "$D/banner.sh" $O/L_bg_wide.exr senran --only bg --w 1760 --spp 128 & "$D/banner.sh" $O/L_bg_tall.exr senran --only bg --view tall --w 960 --spp 128 & "$D/banner.sh" $O/L_leaves.exr senran --only leaves --w 1440 --spp 96 &;;
  *) W=3520; M=1760; [ $v = tall ] && W=1920 && M=960
    "$D/render.sh" $O/W_$v.exr --view $v --over --w $W --spp 160 --no 鸟 & "$D/render.sh" $O/W_${v}_fall.exr --view $v --over --w $M --spp 24 --mask fall --no 鸟 & "$D/render.sh" $O/W_${v}_kind.exr --view $v --over --w $M --spp 24 --mask kind --no 鸟 & node "$D/sky.mjs" $O/W_${v}_cloud.png bank day $W $v &;;
esac; done; wait
