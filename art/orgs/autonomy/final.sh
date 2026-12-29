#!/bin/sh
# 正式出图：宽竖两张各三路光，加炉膛没有火苗的一小块，最后合成、转网页图。约五分钟。日志看末行“全完”
cd "$(dirname "$0")/../../.." || exit 1; R=art/orgs/autonomy/render.sh; N="${1:-110}"
for p in 火 灯 底; do LOG="room_wide_$p" $R room --shape wide --w 4400 --samples "$N" --pass "$p" & done; wait
for p in 火 灯 底; do LOG="room_tall_$p" $R room --shape tall --w 1760 --samples "$N" --pass "$p" & done
LOG=hollow_wide $R room --shape wide --w 4400 --samples "$N" --pass 火 --noflame --crop 424,530,604,656 --name hollow_wide &
LOG=hollow_tall $R room --shape tall --w 1760 --samples "$N" --pass 火 --noflame --crop 282,764,462,890 --name hollow_tall & wait
echo "渲完 $(date +%H:%M:%S)"; art/r.sh art/orgs/autonomy/finish.py wide --web & art/r.sh art/orgs/autonomy/finish.py tall --web & wait
echo "全完 $(date +%H:%M:%S)"
