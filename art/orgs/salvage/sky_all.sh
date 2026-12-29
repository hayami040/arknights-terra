#!/bin/sh
# 云正式出：art/orgs/salvage/sky_all.sh      高低图、立体的团、两层云各两种版面
cd "$(dirname "$0")" || exit 1
[ -f out/puffs.bin ] || ../../r.sh puffs.py
for m in wide tall; do [ -f out/${m}_cloud_a.npy ] || ../../r.sh fields.py $m; w=4320; [ $m = tall ] && w=2640; for c in cloud_a cloud_b; do node clouds.mjs $m $c out/${m}_$c.png $w; done; done
