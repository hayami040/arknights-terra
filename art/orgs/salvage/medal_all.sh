#!/bin/sh
# 牌正式出：art/orgs/salvage/medal_all.sh
cd "$(dirname "$0")" || exit 1; export SCRIPT=medal.py
for k in small head; do for i in mark frame; do for t in black gold; do ./sky.sh $k $t out/medal_$k-$i-$t.png --in $i --w 440; done; done; done
./sky.sh city black out/medal_city.png --w 1000
