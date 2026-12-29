#!/bin/sh
# 渲好的图转成网页用的，位置写成网页读的模块：art/orgs/kinseki/site.sh
cd "$(dirname "$0")/../../.." || exit 1; O=site/orgs/kinseki/img; mkdir -p $O
art/r.sh art/orgs/kinseki/webp.py || exit 1
node - <<'N'
const fs = require('fs'), d = JSON.parse(fs.readFileSync('art/orgs/kinseki/scene.json')), r = v => Math.round(v * 10) / 10
const one = m => ({ size: [m.W, m.H], pad: m.pad, k: m.k, bays: m.bays.map(({ s, x0, x1, top, floor }) => ({ s, x0, x1, top, floor })), sets: Object.fromEntries(m.tvs.map(t => [t.name, { box: t.box.map(r), screen: t.screen.map(r), pale: t.body === 'beige' }])) })
fs.writeFileSync('site/orgs/kinseki/places.js', '// 每台电视和它的屏幕在哪，art/orgs/kinseki/site.sh 从 scene.json 出的，和渲的那张墙是同一份数；不手改。\n// size 是一倍时的画面，pad 是图比画面四周多渲了多少，k 是字和边按几倍算，pale 是浅色的壳\nexport const PLACES = ' + JSON.stringify({ wide: one(d.wide), tall: one(d.tall) }) + '\nexport const CASES = ' + JSON.stringify({ wide: { size: [d.file.W, d.file.H], screen: d.file.tvs[0].screen, knobs: [[1011.2, 88, 38], [1011.2, 192, 28]] }, tall: { size: [d.fileTall.W, d.fileTall.H], screen: d.fileTall.tvs[0].screen, knobs: [[60, 796, 25]] } }) + '\n')
N
