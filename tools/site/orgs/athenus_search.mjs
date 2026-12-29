// 搜台上三人站哪：21 条线不压人、字、画里的人像，也少几条贴着走。环上的座次在 layout.js 的 SEATS，是先把 7! 种排法都数过一遍交叉再挑的。
//   node tools/site/orgs/athenus_search.mjs wide|tall 秒数 [种子]    几个种子同时跑，挑第一个数最小的抄进 layout.js 的 stage；这个数是压到的条数乘 40，加上贴着走的多少
//   node tools/site/orgs/athenus_search.mjs why                      不搜，只查现在的站位在六种窗口里压没压到
globalThis.window = {}
const HERE = new URL('../../../site/orgs/athenus/', import.meta.url)
const { layoutFor, WIDE, TALL } = await import(new URL('layout.js', HERE)); const { lay, POINTS } = await import(new URL('rivers.js', HERE))
import fs from 'node:fs'
const data = JSON.parse(fs.readFileSync(new URL('../../../site/data/orgs/athenus.json', import.meta.url))); const roles = Object.fromEntries(data.people.map(p => [p.name, p.role]))
const [mode, seconds, seed] = [process.argv[2], Number(process.argv[3] ?? 20), Number(process.argv[4] ?? 1)]
let state = seed * 7919; const random = () => { state = (state * 16807) % 2147483647; return state / 2147483647 }; const R = (a, b) => a + random() * (b - a)
const sizes = mode === 'tall' ? [[820, 1180]] : [[1440, 900], [1920, 1080], [1280, 720]]
const GAP = mode === 'tall' ? 3 : 8
const boxes = L => Object.values(L.people).flatMap(p => [[p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r], p.name])
export function judge(L) {
  let bad = 0; const B = boxes(L); const hero = L.hero.box
  B.forEach((b, i) => { if (b[0] < 10 || b[2] > L.width - 10) bad += 1; if (b[0] < hero[2] + 8 && b[2] > hero[0] - 8 && b[1] < hero[3] + 8 && b[3] > hero[1]) bad += 1; for (let j = 0; j < i; j += 1) if (i >> 1 !== j >> 1) { const c = B[j]; if (b[0] < c[2] + GAP && c[0] < b[2] + GAP && b[1] < c[3] + GAP && c[1] < b[3] + GAP) bad += 1 } })
  if (bad) { if (process.env.SAY) console.log(bad, Object.entries(L.people).map(([n, p]) => n + ' ' + p.name.map(Math.round)).join(' / '), hero.map(Math.round)); return 1000 * bad }
  const made = lay(L, data.ties); let score = made.reduce((s, r) => s + r.hits * 40, 0); const u = L.u
  // 真画出来的点再查一遍压没压字和人
  made.forEach((r, i) => { const t = data.ties[i]; for (const [name, p] of Object.entries(L.people)) { const n = p.name; if (r.points.some(([x, y]) => x > n[0] - 3 && x < n[2] + 3 && y > n[1] - 2 && y < n[3] + 2)) score += 30; if (name !== t.a && name !== t.b && r.points.some(([x, y]) => Math.hypot(x - p.x, y - p.y) < p.r + 6 * u)) score += 40 } })
  made.forEach(r => { const run = r.points.reduce((s, p, j) => j ? s + Math.hypot(p[0] - r.points[j - 1][0], p[1] - r.points[j - 1][1]) : 0, 0); if (run < 46 * u) score += 60 })
  made.forEach(r => { if (r.points.some(([x, y]) => y < L.top + 6 || x < 8 || x > L.width - 8 || y > L.ground - 8)) score += 70; for (const p of L.pipers) if (r.points.some(([x, y]) => Math.abs(x - p.x) < p.h * .55 && Math.abs(y - p.y) < p.h * .5)) score += 25; score += Math.max(0, Math.abs(r.curve[1][0] - (r.curve[0][0] + r.curve[2][0]) / 2) + Math.abs(r.curve[1][1] - (r.curve[0][1] + r.curve[2][1]) / 2) - 140 * u) / (22 * u) })
  for (let i = 0; i < made.length; i += 1) for (let j = 0; j < i; j += 1) { let near = 0; for (let a = 10; a < POINTS - 10; a += 4) { const [x, y] = made[i].points[a]; if (made[j].points.some((q, k) => k % 2 === 0 && Math.abs(q[0] - x) < 17 * u && Math.abs(q[1] - y) < 17 * u)) near += 1 } if (near > 2) score += (near - 2) * (data.ties[i].strength === 1 || data.ties[j].strength === 1 ? 1.4 : 1) }
  score += L.moons.reduce((s, m) => s + made.filter(r => r.points.some(([x, y]) => Math.hypot(x - m.at[0], y - m.at[1]) < L.ring.half * .62)).length * 3, 0)
  return score
}
if (mode === 'why') {
  for (const [w, h] of [[1440, 900], [1920, 1080], [1280, 720], [2560, 1300], [1512, 860], [820, 1180]]) {
    const L = layoutFor(w, h, roles), out = [], hero = L.hero.box
    lay(L, data.ties).forEach((r, i) => {
      const t = data.ties[i], who = `${t.a}和${t.b}`
      for (const [name, p] of Object.entries(L.people)) {
        if (r.points.some(([x, y]) => x > p.name[0] && x < p.name[2] && y > p.name[1] && y < p.name[3])) out.push(`${who}压着${name}的名字`)
        if (name !== t.a && name !== t.b && r.points.some(([x, y]) => Math.hypot(x - p.x, y - p.y) < p.r + 3 * L.u)) out.push(`${who}擦着${name}`)
      }
      if (r.points.some(([x, y]) => x > hero[0] && x < hero[2] && y < hero[3])) out.push(`${who}压着人像`)
      if (r.hits) out.push(`${who}绕不开`)
    })
    console.log(w, h, out.join('；') || '都没压')
  }
  process.exit(0)
}
const base = mode === 'tall' ? TALL : WIDE; let tried = 0; let best = null; const since = Date.now(), log = []
while (Date.now() - since < seconds * 1000) {
  tried += 1; const p = structuredClone(best && random() < .8 ? best[1] : base)
  if (best && best[0] >= 1000) p.stage = [[R(250, 330), R(380, 660)], [R(460, 570), R(380, 660)], [R(360, 470), R(520, 740)]].map(a => a.map(Math.round))
  else if (best) p.stage = p.stage.map(([x, y]) => { const far = random() < .4 ? 110 : 18; return [Math.round(x + R(-far, far)), Math.round(y + R(-far, far))] })
  let score = 0; for (const [w, h] of sizes) { score += judge(mode === 'tall' ? layoutFor(w, h, roles, WIDE, p) : layoutFor(w, h, roles, p, TALL)); if (best && score >= best[0]) break }
  if (!best || score < best[0]) { best = [score, p]; log.push(`${score.toFixed(1)} ${JSON.stringify(p.stage)}`) }
}
console.log(mode, seed, log.at(-1), '起点', log[0], '试了', tried)
