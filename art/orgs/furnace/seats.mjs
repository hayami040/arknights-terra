// 每个人坐在底图的哪一点，给 pit.py 摆铁座用。改了座位就重跑：node art/orgs/furnace/seats.mjs（在项目文件夹里）
// 单位是设计稿的 100 像素，原点是画面正中，横轴向右、纵轴向上；gaps 是段与段之间的空当在哪几个角度（一圈 0～1）
import fs from 'node:fs'
import { layoutFor } from '../../../site/orgs/furnace/layout.js'
const o = JSON.parse(fs.readFileSync('tools/site/orgs/furnace.json')), places = Object.fromEntries(Object.entries(o.extra).filter(([, e]) => e.where).map(([n, e]) => [n, e.where]))
const way = (w, h) => {
  const l = layoutFor(w, h, { seats: o.seats, places }), put = (x, y) => [+((x - l.c[0]) / l.u / 100).toFixed(4), +((l.c[1] - y) / l.u / 100).toFixed(4)]
  return { gaps: ['babel', 'elder', 'city', 'courts', 'council'].map(k => l.span[k][0]), core: [...put(l.core.x, l.core.y), l.core.rx / l.u / 100],
    seats: [...l.seat].filter(([, at]) => at.ring !== 'fire').map(([name, at]) => ({ name, at: put(at.x, at.y), r: +(at.r / l.u / 100).toFixed(4), ring: at.ring, state: o.extra[name].state ?? 'here' })),
    labels: [...l.seat].map(([, at]) => [...put(at.label[0], at.label[3]), ...put(at.label[2], at.label[1])]), groups: Object.values(l.groups).map(g => [...put(g.box[0], g.box[3]), ...put(g.box[2], g.box[1])]) }
}
fs.writeFileSync('art/orgs/furnace/seats.json', JSON.stringify({ 横: way(1440, 900), 竖: way(820, 1180) }))
