#!/bin/sh
# 网页用的底图从头渲一遍：web.sh [wide] [tall]。都要排队；渲完跑 art/r.sh art/orgs/volcano/street/layers.py
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D/../../../.."; O=out/orgs/volcano/street
for v in ${*:-wide tall}; do
  case $v in wide) W=2880; S=seats.json;; *) W=1640; S=seats_tall.json;; esac
  "$D/render.sh" $O/W_${v}_day.png day --view $v --over --w $W --spp 64 --signs "$D/$S" &
  "$D/render.sh" $O/W_${v}_on.png dusk --view $v --over --w $W --spp 64 --signs "$D/$S" --lit all &
  "$D/render.sh" $O/W_${v}_off.png dusk --view $v --over --w $W --spp 64 --signs "$D/$S" --lit none &
  "$D/render.sh" $O/W_${v}_mask.png mask --view $v --over --w $W --spp 24 --signs "$D/$S" &
done; wait
