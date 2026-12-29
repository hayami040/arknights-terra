// 把大厅的摆法导出给 Blender；顺便查四种窗口里人和字压没压、每个人的线过没过别人。用法：node art/orgs/sui/plan.mjs
import { readFileSync, writeFileSync } from 'node:fs'
import { cloths, layout, PLANS, touching } from '../../../site/orgs/sui/layout.js'
import { route } from '../../../site/orgs/sui/lines.js'
const at = path => new URL(`../../../${path}`, import.meta.url)
const plan = JSON.parse(readFileSync(at('tools/site/orgs/sui.json'))), source = JSON.parse(readFileSync(at('research/factions/yan.json')))
const names = plan.guestOrder, people = new Map(names.map(name => [name, { ...plan.extra[name], face: Boolean(source.people.find(p => p.name === name).avatar) }]))
const ties = source.ties.filter(t => people.has(t.a) && people.has(t.b))
writeFileSync(at('art/orgs/sui/plan.json'), JSON.stringify(Object.fromEntries(Object.entries(PLANS).map(([k, p]) => [k, { ...p, cloths: cloths(p).map(c => ({ ...c, stele: plan.extra[c.name].stele ?? null, late: Boolean(plan.extra[c.name].late) })) }])), null, 1))
const sizes = process.argv.length > 2 ? process.argv.slice(2).map(s => s.split('x').map(Number)) : [[1440, 900], [1920, 1080], [1280, 720], [820, 1180], [1024, 768], [1680, 1050], [2560, 1440], [1180, 820]]
for (const [w, h] of sizes) {
  const board = layout(w, h, people), spots = [...board.spots.values()], bad = []
  for (const [i, a] of spots.entries()) for (const b of spots.slice(i + 1)) if (touching(a, b)) bad.push(a.name + b.name)
  const over = []
  for (const me of names) {
    const mine = ties.filter(t => t.a === me || t.b === me), near = new Set([me, ...mine.flatMap(t => [t.a, t.b])])
    for (const t of mine) { const other = t.a === me ? t.b : t.a, r = route(board.spots.get(me), board.spots.get(other), spots.filter(s => near.has(s.name)), spots.filter(s => !near.has(s.name)), board); if (r.hits) over.push(`${me}→${other}`) }
  }
  console.log(`${w}x${h} 头像最窄 ${Math.min(...spots.filter(s => people.get(s.name).face).map(s => s.w)).toFixed(0)}，字 ${board.font.toFixed(1)}，压在一起：${bad.join(' ') || '没有'}；线从别人那里过：${over.join(' ') || '没有'}`)
}
