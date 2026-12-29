#!/bin/sh
# 一家的推进图从头出一遍：算镜头 → 每一档造地形、渲染、上色 → 转成网页图、写镜头数据 → 量接不接得上。
# 用法：art/near/_push/run.sh <代号> [--w 1600|3200] [--only 2] [--sheet 文件夹]
#   --w      默认 3200（正式，每档约半分钟，渲染和上色会自动排队）；试的时候用 1600，快三倍，不转网页图
#   --only   只重出这一档（只改了颜色、模型时用；改了 end、levels 就全部重出）
#   --sheet  出 推进_对位.jpg、推进_定格.jpg 到这个文件夹，一般是 docs/次级势力/<中文名>/检查
# 先要有 art/near/_<代号>/push.json，里面 end 填好，见 art/near/_push/说明.md。
set -eu
cd "$(dirname "$0")/../../.."
[ $# -ge 1 ] || { sed -n '2,8p' "$0"; exit 2; }
CODE="$1"; shift
WIDTH=3200 ONLY= SHEET=
while [ $# -gt 0 ]; do case "$1" in
  --w) WIDTH="$2"; shift 2;; --only) ONLY="$2"; shift 2;; --sheet) SHEET="$2"; shift 2;; *) echo "不认识 $1" >&2; exit 2;;
esac; done
HOME_DIR="art/near/_$CODE"
[ -f "$HOME_DIR/push.json" ] || { echo "没有 $HOME_DIR/push.json，先跑 art/r.sh art/near/_push/new.py" >&2; exit 1; }
[ -n "$ONLY" ] || art/r.sh art/near/_push/levels.py "$CODE"
for level in ${ONLY:-$(ls "$HOME_DIR" | sed -n 's/^view_\([0-9]*\)\.json$/\1/p' | sort -n)}; do
  echo "—— 第 $level 档"
  for step in ground render paint; do art/near/common/go.sh "_$CODE" "$step" --tag "$level" --w "$WIDTH" || { echo "第 $level 档的 $step 没成" >&2; exit 1; }; done
  [ -s "out/near/_$CODE/view_$level/$WIDTH/base.png" ] || { echo "第 $level 档没有出图" >&2; exit 1; }
done
[ "$WIDTH" = 3200 ] && tools/site/org_push.sh "$CODE"
[ "$WIDTH" = 3200 ] && [ -z "$SHEET" ] || art/r.sh art/near/_push/data.py "$CODE" --w "$WIDTH" ${SHEET:+--sheet "$SHEET"}          # 3200 时上一步已经写过数据
