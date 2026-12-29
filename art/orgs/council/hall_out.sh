#!/bin/sh
# 上空气和笔触，再转成网页图：art/orgs/council/hall_out.sh 横|竖      产物 site/orgs/council/img/hall-<wide|tall>-<1x|2x>.webp
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; take paint 4 || exit 3
art/r.sh art/orgs/council/hall_paint.py "$1" || exit 1
art/r.sh -c "
from PIL import Image
n={'横':'wide','竖':'tall'}['$1'];a=Image.open('out/orgs/council/hall_$1.png');import pathlib;O=pathlib.Path('site/orgs/council/img');O.mkdir(exist_ok=True)
a.save(O/f'hall-{n}-2x.webp',quality=86,method=6);a.resize((a.width//2,a.height//2),3).save(O/f'hall-{n}-1x.webp',quality=88,method=6);print(n,a.size,[(p.name,p.stat().st_size//1024) for p in O.glob('hall-'+n+'*')])"
