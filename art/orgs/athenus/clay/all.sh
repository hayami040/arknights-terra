#!/bin/sh
# 从头出一遍陶片：art/orgs/athenus/clay/all.sh   地形图放临时文件夹（约 1 GB，用完可删），照片进 out/orgs/athenus/clay/，网页图进 art/orgs/athenus/clay/web/
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"; cd "$ROOT" || exit 1
C=art/orgs/athenus/clay; F="${1:-$(mktemp -d)}"; O=out/orgs/athenus/clay; mkdir -p "$O"
art/r.sh $C/bake.py "$F" 2048 front 0 1 2 3 4 5 6 7 8 9 && art/r.sh $C/bake.py "$F" 3072 back || exit 1
python3 - "$F" "$ROOT/$O" <<'P'
import json, sys
f, o = sys.argv[1:]
jobs = [{'npz': f'{f}/back.npz', 'out': f'{o}/back.png', 'px': 3072, 'samples': 160, 'mesh': 1536}]
for i in range(10): jobs += [{'npz': f'{f}/front-{i}.npz', 'out': f'{o}/face-{i}.png', 'px': 1536, 'samples': 128}, {'npz': f'{f}/front-{i}.npz', 'out': f'{o}/cast-{i}.png', 'px': 512, 'samples': 128, 'only': 'shadow'}]
json.dump({'jobs': jobs}, open(f'{f}/plan.json', 'w'))
P
$C/shoot.sh "$F/plan.json" && art/r.sh $C/export.py "$F" "$O"; echo "地形图在 $F"
