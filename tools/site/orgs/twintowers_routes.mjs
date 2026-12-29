// 崔林特尔梅：把每个人的线先绕好，存成 site/orgs/twintowers/routes.json，网页不现算（一个人要算几百毫秒）。
// 用法：node tools/site/orgs/twintowers_routes.mjs            出 routes.json，四种窗口都查一遍，应全是 0
//       node tools/site/orgs/twintowers_routes.mjs --nudge tall 人,人 秒     站位撞了时，小步挪这几个人，打印新坐标，抄进 stage.js 的 SEATS
import { readFileSync, writeFileSync } from 'node:fs'
import { SEATS, stageFor, wiresOf, wrongOf } from '../../../site/orgs/twintowers/stage.js'
const read = path => JSON.parse(readFileSync(new URL(`../../../${path}`, import.meta.url)))
const names = Object.keys(read('tools/site/orgs/twintowers.json').members)
const ties = read('research/factions/leithanien.json').ties.filter(t => names.includes(t.a) && names.includes(t.b)).sort((a, b) => a.strength - b.strength)
const of = name => ties.filter(t => t.a === name || t.b === name)
const crowded = stage => { let n = 0; const list = [...stage.places.values()]; const hit = (a, b) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > -3 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > -3
  list.forEach((p, i) => { if (p.box[0] < 8 || p.box[2] > stage.width - 8 || p.y > stage.height - 12 || (p.box[0] < 180 * stage.u && p.y > stage.height - 84 * stage.u)) n += 1; for (const q of list.slice(i + 1)) if ([p.hex, p.base].some(a => [q.hex, q.base].some(b => hit(a, b)))) n += 1 }); return n }
const SIZES = { wide: [1440, 900], small: [1280, 720], tiny: [1024, 768], tall: [820, 1180] }

if (process.argv[2] === '--nudge') {
  const [kind, who, seconds] = [process.argv[3], process.argv[4].split(','), Number(process.argv[5] ?? 100)]
  const seats = SEATS[kind]; const start = structuredClone(seats); const size = SIZES[kind]; let seed = Number(process.argv[6] ?? 7); const random = () => (seed = seed * 16807 % 2147483647) / 2147483647
  const score = list => { const stage = stageFor(...size); let n = crowded(stage) * 5; if (n) return n; for (const name of list) n += wiresOf(stage, name, of(name)).bad; return n }
  const watch = [...new Set([...who, ...who.flatMap(n => of(n).map(t => (t.a === n ? t.b : t.a)))])]
  let best = score(who); let kept = structuredClone(seats); const end = Date.now() + seconds * 1000
  while (Date.now() < end) {
    Object.assign(seats, structuredClone(kept)); const name = who[random() * who.length | 0]; const reach = random() < .3 ? 200 : 70
    seats[name] = seats[name].map(v => Math.round(v + (random() - .5) * reach)); const next = score(who); if (next > best) continue
    best = next; kept = structuredClone(seats); if (!best) { const all = score(watch); if (!all) break; best = all }
  }
  console.log(kind, '还坏', best); for (const name of who) console.log(name, kept[name], '原来', start[name]); process.exit()
}

const out = {}
for (const [key, size] of Object.entries(SIZES)) {
  const stage = stageFor(...size); let bad = crowded(stage); out[key] = {}
  for (const name of names) {
    const laid = wiresOf(stage, name, of(name)); bad += laid.bad; if (laid.bad) console.log('  撞了', key, name)
    out[key][name] = { tag: stage.places.get(name).tags.indexOf(laid.tag), to: Object.fromEntries([...laid.curves].map(([tie, { curve }]) => [tie.a === name ? tie.b : tie.a, curve.map(p => stage.back(p).map(v => Math.round(v * 10) / 10))])) }
  }
  console.log(key, size.join('×'), '人叠人、出界、线压到不该压的：', bad)
}
writeFileSync(new URL('../../../site/orgs/twintowers/routes.json', import.meta.url), JSON.stringify(out))
// 存下来的线放大缩小以后还对不对
for (const size of [[1920, 1080], [1440, 900], [1280, 720], [820, 1180], [1600, 900], [1200, 800], [1024, 768], [2560, 1080]]) {
  const stage = stageFor(...size); const table = out[stage.table]; let bad = 0
  for (const name of names) for (const tie of of(name)) { const other = tie.a === name ? tie.b : tie.a; bad += wrongOf(stage, name, other, table[name].to[other].map(stage.put), table[name].tag, of(name)) }
  console.log('用存好的', size.join('×'), stage.table, '撞', bad)
}
