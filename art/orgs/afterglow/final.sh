#!/bin/sh
# 正式出一遍：宽、竖各渲两倍大，再合光、转网页图。在项目文件夹里跑：art/orgs/afterglow/final.sh [wide] [tall]
cd "$(dirname "$0")/../../.." || exit 1
for w in ${@:-wide tall}; do art/orgs/afterglow/hall.sh "$w" 2 128 && art/r.sh art/orgs/afterglow/hall_paint.py "$w" && art/r.sh art/orgs/afterglow/export.py "$w" || exit 1; done; echo 全好
