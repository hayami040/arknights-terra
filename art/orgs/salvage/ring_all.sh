#!/bin/sh
# 起重机环正式出：art/orgs/salvage/ring_all.sh [wide long tall]      每个版面六张：桥、臂、两张影子、两张入水的地方
cd "$(dirname "$0")" || exit 1; node places.mjs
for m in ${@:-wide long tall}; do
  w=3600 s=1800; [ $m = tall ] && w=2300 s=1100
  for c in base arms; do SCRIPT=crane.py ./sky.sh $m $c out/${m}_$c.png --w $w --samples 128 & done
  for c in shade shade-arms; do SCRIPT=crane.py ./sky.sh $m $c out/${m}_$c.png --w $s --samples 64 & done
  for c in water water-arms; do SCRIPT=crane.py ./sky.sh $m $c out/${m}_$c.png --w $s --samples 16 & done
  wait; ../../r.sh water.py $m
done
