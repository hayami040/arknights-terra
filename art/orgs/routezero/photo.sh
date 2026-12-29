#!/bin/sh
# 一张照片从头出：art/orgs/routezero/photo.sh 公路 [--w 2400] [--samples 96]。天没有就先算（太阳谷借大铁屯的天）；改了 sky.mjs 要自己重跑那两句
# 出完跑 art/r.sh art/orgs/routezero/assets_photos.py 公路 才进网页
cd "$(dirname "$0")/../../.." || exit 1; O=${OUT:-art/orgs/routezero/out}; mkdir -p "$O"; n=$1; shift; K=$n; [ "$n" = 太阳谷 ] && K=大铁屯
[ -f "art/orgs/routezero/out/sky/$K.hdr" ] || { node art/orgs/routezero/sky.mjs "$K" && art/r.sh art/orgs/routezero/sky_hdr.py "$K"; } || exit 1
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/routezero/photos.py -- "$n" "$O/$n.npz" "$@" > "$O/$n.log" 2>&1 || { grep -A9 -E 'Traceback|Error' "$O/$n.log" | head -20; exit 1; }
art/r.sh art/orgs/routezero/photo_finish.py "$n" --in "$O/$n.npz" --out "$O/$n.jpg" $PLAIN
