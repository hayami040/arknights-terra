#!/bin/sh
# 三张静帧从头出一遍，约三分钟：地形 → 俯瞰 → 云 → 旗 → 合成 → 叠人和字。在项目文件夹里跑：art/orgs/acahualla/forest/still_all.sh [land] [banner]
#   不带参数只渲俯瞰和合成；带 land 先重算地形；带 banner 连档案的旗一起重渲
set -e; F=art/orgs/acahualla/forest; O=out/orgs/acahualla/forest; S=docs/次级势力/阿卡胡拉诸部族和际崖城/静帧; mkdir -p "$S" $O
case " $* " in *" land "*) $F/land.sh | tail -1;; esac
[ -f $O/sky2.png ] || { art/r.sh $F/clouds.py; node $F/sky.mjs $O/sky2.png bank day 2880; }
[ -f $O/flag_senran.png ] || art/r.sh $F/flag.py
$F/render.sh $O/F.exr --w 2880 --spp 160
($F/comp.sh $O/F.exr $O/F1.png --sky $O/sky2.png && node $F/still.mjs $O/F1.png "$S/1_首屏.png") &
($F/comp.sh $O/F.exr $O/F2.png --sky $O/sky2.png --who 森蚺 && node $F/still.mjs $O/F2.png "$S/2_点森蚺.png" 森蚺 依娜姆) &
($F/comp.sh $O/F.exr $O/F3.png --sky $O/sky2.png --who 燧石 && node $F/still.mjs $O/F3.png "$S/2_点燧石.png" 燧石) & wait
case " $* " in *" banner "*) art/r.sh $F/card.py; for q in senran:森蚺 durin:至简; do k=${q%%:*}; n=${q##*:}; $F/banner.sh $O/B_$k.exr $k --w 2880 --spp 96; $F/bcomp.sh $O/B_$k.exr $O/B_$k.png; node $F/file_still.mjs $O/B_$k.png "$S/3_档案_$n.png" $n; done;; esac
node $F/lines_check.mjs; art/r.sh docs/次级势力/阿卡胡拉诸部族和际崖城/检查/拼新旧对照.py
