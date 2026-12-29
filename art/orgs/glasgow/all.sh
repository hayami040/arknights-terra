#!/bin/sh
# 本子的正式图从头出一遍：art/orgs/glasgow/all.sh [wide] [tall]。贴图几秒，渲染一种窗口约 5 分钟（机器闲时），先要跑过 dusk.sh
# 中途停下的，前面加 RESUME=1 接着渲。和近景共用一条渲染的队（art/near/common/queue.sh），别的会话也在渲的时候会等
set -e; cd "$(dirname "$0")/../../.."; ROOT="$(pwd)"; . art/near/common/queue.sh
for m in ${@:-wide tall}; do
  take big 3 || exit 3
  art/orgs/glasgow/book.sh "$m" 2 "${SAMPLES:-32}" || { give; exit 1; }
  give; art/r.sh art/orgs/glasgow/pack.py "$m"
done
art/r.sh art/orgs/glasgow/pack.py plan
