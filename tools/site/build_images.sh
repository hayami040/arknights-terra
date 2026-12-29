#!/bin/sh
# 把二十一张成品图和对应的无字底图转成网页用的 webp，每张三档宽度。原图只读不改。
# 用法：tools/site/build_images.sh        （原图没换过的跳过；改了质量要全部重出，先把 site/img 移走）
# 产物：site/img/<地方>/final-3200.webp、base-1600.webp ……；泰拉远景的地方叫 terra
# 每张 webp 的日期都设成和它的原图一样，日期不同就是原图换过：换回一张更旧的图也认得出来。
# 先写到临时文件夹，转成了再挪过去，所以中途打断不会留下坏图，再跑一次就接着转。
set -eu
cd "$(dirname "$0")/../.."

QUALITY=86
WIDTHS="1600 2400 3200"                      # 和 site/js/pictures.js 里的 WIDTHS 是同一份，要改两边一起改
EXPECTED=126                                 # 21 个地方 × 成品和底图 × 三档
mkdir -p tools/site/_tmp
SCRATCH=$(mktemp -d tools/site/_tmp/webp.XXXXXX)          # 每次用自己的文件夹，两份同时跑也不会互相写坏
trap 'rmdir "$SCRATCH" 2>/dev/null || trash "$SCRATCH"' EXIT      # 平常是空的；中途打断时里面有转到一半的，移到废纸篓
trap 'exit 130' INT TERM

same_date() { [ -e "$2" ] && [ "$(stat -f %m "$1")" = "$(stat -f %m "$2")" ]; }

encode() {                                   # encode 原图 地方 名字
  [ -s "$1" ] || { echo "缺原图：$1" >&2; return 1; }
  for width in $WIDTHS; do
    target="site/img/$2/$3-$width.webp"
    same_date "$1" "$target" && continue
    mkdir -p "site/img/$2"
    printf '%s\n%s\n%s\n%s\n' "$1" "$width" "$SCRATCH/$2-$3-$width.webp" "$target"
  done
}

list_work() {
  encode "定稿/泰拉_远景.png" terra final
  encode "tools/site/far/base.png" terra base
  for folder in out/near/*/; do
    place=$(basename "$folder")
    case "$place" in _*) continue ;; esac    # 下划线开头的是试跑，不是国家
    final="${folder}final.png"
    [ "$place" = yan ] && final="定稿/炎国_近景.png"        # 炎国用用户定稿的那张（和 out/ 里重出的差 199 个像素、各 1 级）
    encode "$final" "$place" final
    encode "${folder}base.png" "$place" base
  done
}

work=$(list_work)                            # 缺原图时在这里就停，不会转到一半
[ -z "$work" ] || printf '%s\n' "$work" | tr '\n' '\0' | xargs -0 -n 4 -P 12 sh -c \
  'cwebp -quiet -q '"$QUALITY"' -m 6 -sharp_yuv -resize "$2" 0 "$1" -o "$3" && touch -r "$1" "$3" && mv -f "$3" "$4"' _

# 逐张解开核对：打不开的、尺寸不对的、张数不对的，都算失败
bad=$(find site/img -name '*.webp' -print0 | xargs -0 -n 1 -P 12 sh -c '
  width=${1##*-}; width=${width%.webp}
  dwebp "$1" -pgm -o /dev/null 2>&1 | grep -q "Dimensions: $width x $((width * 5 / 8)) " || echo "$1"' _)
count=$(find site/img -name '*.webp' | wc -l | tr -d ' ')
if [ -n "$bad" ]; then
  printf '这几张是坏的，移到废纸篓以后再跑一次：\n%s\n' "$bad" >&2
  exit 1
fi
if [ "$count" != "$EXPECTED" ]; then
  echo "图有 $count 张，应该是 $EXPECTED 张：site/img 里多了或少了文件" >&2
  exit 1
fi
echo "图：$count 张，逐张打开核对过，共 $(du -sh site/img | cut -f1 | tr -d ' ')"
