// 把网页里的位置抄给 Blender 和 Python 用：lines.json 是十三根线的两头（真的绕线函数绕出来的），seats.json 是八个人钉在哪。改了 layout.js 就重跑：node art/orgs/autonomy/lines.mjs
import { readFileSync, writeFileSync } from 'node:fs'
const root = decodeURIComponent(new URL('../../../', import.meta.url).pathname)
const { layOut } = await import(root + 'site/orgs/autonomy/layout.js')
const { edgeOf, route, pointOn } = await import(root + 'site/js/wires.js')
const data = JSON.parse(readFileSync(root + 'site/data/orgs/autonomy.json'))
const ORDER = ['凛冬', '真理', '早露', '古米', '烈夏', '苦艾', '丹尼尔', '薇卡']          // 和 autonomy.js 里钉上去的先后一样
const out = {}
const seats = {}
for (const [shape, w, h] of [['wide', 1440, 900], ['tall', 820, 1180]]) {
  const l = layOut(w, h), box = n => { const [x, y] = l.seats.get(n); return [x - l.paperWidth / 2, y - l.paperHeight / 2, x + l.paperWidth / 2, y + l.paperHeight / 2] }
  seats[shape] = ORDER.map(n => [n, ...l.seats.get(n)])
  const done = []
  out[shape] = data.ties.map(t => { const blocks = [...l.seats.keys()].filter(n => n !== t.a && n !== t.b).map(n => ({ box: box(n), cost: 3 })); const { curve } = route(l.seats.get(t.a), l.seats.get(t.b), { blocks, view: l.room, others: done, ends: [box(t.a), box(t.b)] }); done.push(curve); return [t.a, t.b, pointOn(curve, edgeOf(curve, box(t.a), 'from')).map(Math.round), pointOn(curve, edgeOf(curve, box(t.b), 'to')).map(Math.round)] })
}
writeFileSync(root + 'art/orgs/autonomy/lines.json', JSON.stringify(out))
writeFileSync(root + 'art/orgs/autonomy/seats.json', JSON.stringify(seats))
console.log('线', out.wide.length, '人', seats.wide.length)
