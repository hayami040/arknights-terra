#!/bin/sh
# 首屏的画从头出一遍：料子的贴图 → 渲染 → 冲洗 → 转网页图。art/orgs/wetland/make.sh wide|tall
# 树皮、刻字、船板的贴图要先有：art/r.sh art/orgs/wetland/bark.py（3 秒）。只改雾和颜色时单跑后两步
cd "$(dirname "$0")/../../.." || exit 1
case "$1" in wide) W=3200 T=;; tall) W=1880 T=--tall;; *) sed -n 2,3p "$0"; exit 2;; esac
D=out/near/_wetland/night/v2_$1; art/orgs/wetland/night.sh $D --view $1 --w $W --samples 80 && art/r.sh art/orgs/wetland/develop.py $D $T && art/r.sh art/orgs/wetland/export.py $D $T
