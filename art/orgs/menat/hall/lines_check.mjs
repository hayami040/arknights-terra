// 两套镜头里，每个人点一遍，看线有没有压到别人的头像、名字、组名，座位之间有没有叠住。绕法和网页里的 layout.js 是同一份。
//   node art/orgs/menat/hall/lines_check.mjs [wide|tall]        预期“压到 0，叠住 0”。TRY='{"阿雅妮":[1336,468]}' 放在前面是试别的位置，不改文件
import { readFileSync } from 'node:fs'
import { pointOn } from '../../../../site/js/wires.js'
import { bondsOf, layoutFor, hexBox, nameBox } from '../../../../site/orgs/menat/layout.js'
import { SEATS } from '../../../../site/orgs/menat/seats.js'
const data = JSON.parse(readFileSync(new URL('../../../../site/data/orgs/menat.json', import.meta.url))), tryout = JSON.parse(process.env.TRY ?? '{}'), hit = (a, b, by = 0) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > by && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > by
const WINDOWS = [[1440, 900], [1920, 1080], [1280, 720], [1200, 800], [2560, 1080], [820, 1180], [768, 1024]].filter(([w, h]) => !process.argv[2] || (w / h > 1.12) === (process.argv[2] === 'wide'))
for (const which of ['wide', 'tall']) for (const [n, [x, y]] of Object.entries(tryout)) { const q = SEATS[which].people[n]; q.name = [x, q.past ? q.name[1] + y - q.at[1] : q.name[1]]; q.at = [x, y, q.at[2]] }
let bad = 0, over = 0, total = 0
for (const [w, h] of WINDOWS) {
  const layout = layoutFor(w, h), { u } = layout, names = Object.keys(layout.people), size = `${w}×${h}`
  // 标题和退回按钮在哪，照 menat.css 算
  const title = Math.min(36, Math.max(22, u * 28)), extra = [[40, 20 + u * 10, 52 + title * 7.2, 20 + u * 10 + title * 1.3], [40, h - 24 - 24, 40 + Math.max(14, layout.s * 15) * 6.6, h - 24]]
  for (const [i, n] of names.entries()) for (const m of names.slice(i + 1)) { const a = layout.people[n], b = layout.people[m]; if (hit(hexBox(a), hexBox(b)) || hit(nameBox(layout, n), nameBox(layout, m)) || hit(nameBox(layout, n), hexBox(b)) || hit(nameBox(layout, m), hexBox(a))) { over++; if (!process.env.TRY) console.log(size, n, m, '叠住') } }
  for (const { id, at: [x, y], font } of layout.groups) { const half = data.sections[id].name.length * font * .53, box = [x - half, y - font * .65, x + half, y + font * .65]; for (const n of names) if (hit(box, hexBox(layout.people[n])) || hit(box, nameBox(layout, n))) { over++; if (!process.env.TRY) console.log(size, n, '和组名', data.sections[id].name, '叠住') } }
  for (const who of names) for (const { tie, curve, hits: near } of bondsOf(layout, data.ties, who, extra)) {
    const to = tie.a === who ? tie.b : tie.a, hits = new Set(near ? ['（绕线自己报的）'] : []); total++
    for (let i = 0; i <= 300; i++) { const [x, y] = pointOn(curve, i / 300); for (const n of names) { const q = layout.people[n], [l, t, r, b] = nameBox(layout, n); if (n !== who && n !== to && Math.hypot(x - q.x, y - q.y) < q.r * .97) hits.add(n + '的头像'); if (x > l + 2 && x < r - 2 && y > t + 3 && y < b - 3) hits.add(n + '的名字') } }
    if (hits.size) { bad++; if (!process.env.TRY) console.log(size, who, '→', to, '压到', [...hits].join('、')) }
  }
}
console.log('窗口', WINDOWS.length, '种，线', total, '条（两头各算一次），压到', bad, '，叠住', over)
