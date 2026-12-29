#!/bin/sh
# 一家“推进去”的几张图：转成网页用的 webp，再写位置数据。原图只读。
# 用法：tools/site/org_push.sh <代号>          如 rhine。原图没换过的跳过
# 产物：site/orgs/<代号>/img/push-1-3200.webp ……（几档、每档三种宽度）和 site/data/orgs/<代号>_push.json
# 原图怎么出见 art/near/_push/说明.md（莱茵那套另见 art/near/_rhine/说明.md）。质量、宽度和 build_images.sh 一样，要改一起改。
set -eu
cd "$(dirname "$0")/../.."
[ $# -eq 1 ] || { sed -n '2,4p' "$0"; exit 2; }
CODE="$1"
QUALITY=86
WIDTHS="1600 2400 3200"
HOME_DIR="art/near/_$CODE"
[ -d "$HOME_DIR" ] || { echo "没有 $HOME_DIR" >&2; exit 1; }
LEVELS=$(ls "$HOME_DIR" | sed -n 's/^view_\([0-9]*\)\.json$/\1/p' | sort -n)
[ -n "$LEVELS" ] || { echo "$HOME_DIR 里没有 view_1.json 这样的镜头，先跑 levels.py" >&2; exit 1; }
OUT="site/orgs/$CODE/img"
mkdir -p "$OUT" tools/site/_tmp
SCRATCH=$(mktemp -d tools/site/_tmp/push.XXXXXX)          # 先写这里，转成了再挪过去，中途打断不留坏图
trap 'rmdir "$SCRATCH" 2>/dev/null || trash "$SCRATCH"' EXIT
trap 'exit 130' INT TERM
for level in $LEVELS; do [ -s "out/near/_$CODE/view_$level/3200/base.png" ] || { echo "缺原图：out/near/_$CODE/view_$level/3200/base.png" >&2; exit 1; }; done
for level in $LEVELS; do
  source="out/near/_$CODE/view_$level/3200/base.png"
  for width in $WIDTHS; do
    target="$OUT/push-$level-$width.webp"
    [ -e "$target" ] && [ "$(stat -f %m "$source")" = "$(stat -f %m "$target")" ] && continue
    printf '%s\n%s\n%s\n%s\n' "$source" "$width" "$SCRATCH/push-$level-$width.webp" "$target"
  done
done | tr '\n' '\0' | xargs -0 -n 4 -P 12 sh -c '[ $# -eq 4 ] || exit 0; cwebp -quiet -q '"$QUALITY"' -m 6 -sharp_yuv -resize "$2" 0 "$1" -o "$3" && touch -r "$1" "$3" && mv -f "$3" "$4"' _
COUNT=0
for level in $LEVELS; do for width in $WIDTHS; do
  dwebp "$OUT/push-$level-$width.webp" -pgm -o /dev/null 2>&1 | grep -q "Dimensions: $width x $((width * 5 / 8)) " || { echo "这张是坏的：push-$level-$width.webp" >&2; exit 1; }
  COUNT=$((COUNT + 1))
done; done
echo "图：$COUNT 张，逐张打开核对过，共 $(du -ch "$OUT"/push-* | tail -1 | cut -f1 | tr -d ' ')"
if [ -f "$HOME_DIR/push_data.py" ]; then art/r.sh "$HOME_DIR/push_data.py"; else art/r.sh art/near/_push/data.py "$CODE"; fi          # 自己文件夹里有就用自己的
