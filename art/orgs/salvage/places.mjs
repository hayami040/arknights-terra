// 把 site/orgs/salvage/layout.js 算出来的位置写给 Blender。用法：node art/orgs/salvage/places.mjs
import { writeFileSync } from 'node:fs'
import { plan, STAGES } from '../../../site/orgs/salvage/layout.js'
const out = {}
for (const mode in STAGES) {
  const p = plan(mode)
  const curve = (from, to, n = 90) => Array.from({ length: n + 1 }, (_, i) => p.at(p.angle(from + (to - from) * i / n), p.gap))
  out[mode] = { size: p.size, centre: p.centre, radius: p.radius, gap: p.gap, k: p.k, arms: p.arms, people: p.people, spans: Object.fromEntries(Object.entries(p.spans).map(([key, s]) => [key, curve(s.from, s.to)])) }
}
writeFileSync(new URL('out/places.json', import.meta.url), JSON.stringify(out))
