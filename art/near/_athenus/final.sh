#!/bin/sh
# 正式七档，3200 宽，约 4 分钟，自动排队；只写 out/near/_athenus/，不碰 site/。只出几档：T="7 6" art/near/_athenus/final.sh
# 出完装进网页：tools/site/org_push.sh athenus && art/r.sh tools/site/build_depth.py athenus && art/r.sh tools/site/build_org.py athenus
cd "$(dirname "$0")/../../.."; L=out/near/_athenus
for t in ${T:-7 6 5 4 3 2 1}; do ( for s in render paint; do art/near/common/go.sh _athenus $s --tag $t --w 3200 || { echo "第 $t 档 $s 没成"; exit 1; }; done; echo "第 $t 档好了 $(date +%H:%M:%S)" ) > $L/final_$t.log 2>&1 & sleep 1; done; wait; tail -qn1 $L/final_*.log
