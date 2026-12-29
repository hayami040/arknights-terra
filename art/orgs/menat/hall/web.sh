#!/bin/sh
# 网页要用的全部渲一遍：web.sh wide|tall [part]。part 不写就全出：big 四张底，small 光柱、遮罩、每个人单独亮着，booth 走到水晶跟前那一屏
# 一批里几张同时渲，由队伍管（同时最多 3 张大的、6 张小的）。渲完跑 art/r.sh art/orgs/menat/hall/pack.py 装进网页
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; cd "$ROOT" || exit 1; v=$1; part=${2:-big small booth}; H=$HERE/hall.sh; ok() { grep -v 排队; }
ALL="佩佩 塞尼德 佩佩的父亲 阿雅吉 缇缇 莎草 阿雅妮 娜仁图亚 缇缇的父亲 贝赫努 衡沙 米奥 沃奥 路加萨尔古斯 祖拜尔的姐姐 祖拜尔"
if [ "$v" = wide ]; then z=1.75; crop=150,300,430,580; zb=1.6; sheet=500,60,1420,860; rod=500,680,1420,720; else z=1.6; crop=290,120,530,350; zb=1.6; sheet=30,410,790,1070; rod=30,680,790,720; fi
for p in $part; do case $p in
  small) { for n in $ALL; do echo "w_${v}_$n night --view $v --zoom .2 --spp 48 --lit $n"; done; echo "w_${v}_none night --view $v --zoom .2 --spp 48"; echo "air_${v}_d day --view $v --zoom .5 --spp 128 --air"; echo "air_${v}_n night --view $v --zoom .5 --spp 128 --air"; echo "mask_$v night --view $v --zoom .5 --spp 24 --mask"; echo "zones_$v night --view $v --zoom .8 --spp 24 --zones"; } | xargs -P 6 -L 1 "$H" 2>&1 | ok;;
  big) { echo "big_${v}_day day"; echo "big_${v}_empty day --empty"; echo "big_${v}_off night"; echo "big_${v}_all night --lit all"; } | sed "s/\$/ --view $v --zoom $z --spp 96/" | xargs -P 2 -L 1 "$H" 2>&1 | ok;;
  booth) { for n in $ALL; do echo "b_${v}_$n night --view $v --booth $n --zoom 2 --spp 72 --crop $crop"; done; echo "b_${v}_空patch night --view $v --booth 空 --zoom 2 --spp 72 --crop $crop"; echo "b_${v}_空 night --view $v --booth 空 --zoom $zb --spp 80"; pg=$([ "$v" = wide ] && echo 838 || echo 1040); echo "p_${v}_paper night --view $v --booth 空 --zoom 2 --spp 64 --crop $sheet --page $pg"; echo "p_${v}_paperonlypaper night --view $v --booth 空 --zoom 2 --spp 32 --crop $sheet --page $pg --only paper"; echo "p_${v}_rod night --view $v --booth 空 --zoom 2 --spp 64 --crop $rod --page 700"; echo "p_${v}_rodonlyrod night --view $v --booth 空 --zoom 2 --spp 32 --crop $rod --page 700 --only rod"; } | xargs -P 5 -L 1 "$H" 2>&1 | ok;;
esac; done
