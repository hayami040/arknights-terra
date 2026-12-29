// 铁台上段与段之间的缺口在哪几个角度（一圈 0～1），给 pit.py 用。改了座位就重跑：node art/orgs/furnace/gaps.mjs
import fs from 'node:fs'
import { layoutFor } from '../../../site/orgs/furnace/layout.js'
const o = JSON.parse(fs.readFileSync('tools/site/orgs/furnace.json')), places = Object.fromEntries(Object.entries(o.extra).filter(([, e]) => e.where).map(([n, e]) => [n, e.where]))
const gaps = (w, h) => { const { span } = layoutFor(w, h, { seats: o.seats, places }); return [span.babel[0], span.elder[0], span.city[0], span.courts[0], span.council[0]] }
fs.writeFileSync('art/orgs/furnace/gaps.json', JSON.stringify({ 横: gaps(1440, 900), 竖: gaps(820, 1180) })); console.log(gaps(1440, 900), gaps(820, 1180))
