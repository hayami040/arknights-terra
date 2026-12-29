#!/bin/sh
# 五块家徽木牌：渲染、转成网页图。art/orgs/council/plaque.sh [家 ...]
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; take small 6 || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/council/plaque.py -- "$@" > out/orgs/council/_plaque.log 2>&1 || { grep -E 'Error|line [0-9]+, in' out/orgs/council/_plaque.log | tail; exit 1; }
for f in out/orgs/council/plaque/*.png; do cwebp -quiet -q 90 -alpha_q 100 -resize 260 300 "$f" -o "site/orgs/council/img/plaque-$(basename "$f" .png).webp"; done; ls -la site/orgs/council/img/plaque-*
