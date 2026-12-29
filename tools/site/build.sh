#!/bin/sh
# 重出网页用的图和数据，一条命令：tools/site/build.sh
# 平常只要转图、整理数据，十几秒。远景地形改过时加 --far（忘了加，最后会有一句提醒），会先用 Blender 重出一张没有人和字的远景底图，再多半分钟。
# 只写 site/img、site/data、site/orgs/<代号>/people、tools/site/far、tools/site/_tmp；定稿和原始数据只读。
set -eu
cd "$(dirname "$0")/../.."
mkdir -p tools/site/_tmp tools/site/far

if [ "${1:-}" = "--far" ]; then
  art/render.sh "$PWD/tools/site/_tmp/far.npz" --w 3200 --samples 80 \
    --layout art/d/terra_d.json --world out/terra_world_d.npz --nopeople > tools/site/_tmp/far_render.log
  art/r.sh tools/site/far_base.py tools/site/_tmp/far.npz tools/site/far/base.png
  trash tools/site/_tmp/far.npz                # 七百多兆，用完就清
fi

tools/site/build_images.sh
art/r.sh tools/site/build_data.py
for plan in tools/site/orgs/*.json; do              # 建筑里面的界面：人、线、哪座建筑能点
  code="$(basename "$plan" .json)"
  [ -f "site/data/orgs/${code}_push.json" ] || continue                 # 还在做、没登记的不管
  art/r.sh tools/site/build_org.py "$code" || echo "提醒：$code 没出成，网页上还是它原来的样子" >&2
done
art/r.sh tools/site/build_org.py --gather
