#!/bin/sh
# 整合运动的推进图从头出一遍（十二档，3200 宽）：art/near/_reunion/run_all.sh [从第几档接着]      镜头先跑 art/r.sh art/near/_reunion/levels.py
cd "$(dirname "$0")/../../.." || exit 1; export QUEUE_WAIT=20000
one() { for s in ground render paint; do art/near/common/go.sh _reunion $s --tag $1 --w 3200 || { echo "第 $1 档的 $s 没成"; return 1; }; done; echo "第 $1 档好了"; }
l=${1:-1}; while [ $l -le 12 ]; do one $l & [ $((l % 3)) = 0 ] && wait; l=$((l + 1)); done; wait
tools/site/org_push.sh reunion && art/r.sh art/near/_push/data.py reunion --w 3200 --sheet docs/次级势力/整合运动/检查; echo 全完
