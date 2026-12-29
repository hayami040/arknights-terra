#!/bin/sh
# 给网页出底图：白天、天黑没人亮灯、立牌子的、八家的灯，横窗竖窗各一套。web.sh [w|t] [day|night]，不写就全出，约十分钟
# 单子由 web_jobs.py 写。渲完跑 art/r.sh art/orgs/nuova/town/layers.py site/orgs/nuova
HERE="$(cd "$(dirname "$0")" && pwd)"; W="$(cd "$HERE/../../../.." && pwd)/out/orgs/nuova/town/web"
python3 "$HERE/web_jobs.py"
for m in ${1:-w t}; do for t in ${2:-day night}; do
  if [ $m = w ]; then "$HERE/render.sh" "$W/$m""_$t""_at.png" $t --w 3200 --spp 48 --over 1.1111111 --jobs "$W/$m""_$t""_jobs.json"; else "$HERE/render.sh" "$W/$m""_$t""_at.png" $t --w 1772 --spp 48 --over 1.08 --tall --jobs "$W/$m""_$t""_jobs.json"; fi > "$W/$m""_$t.log" 2>&1 &
done; done; wait
