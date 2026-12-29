// 给 26 个人在船上排位置，写 site/orgs/landship/seats.js。用法：node tools/site/orgs/landship_seats.mjs [wide] [tall] [--seeds 60] [--polish]
// 查：头像名字不压别人；整个头像的宽度在自己舱里；不顶到上一层；名字不出自己这层；每个人点开，线用网页的 wires.js 绕，都不从亮着的人身上过。
import { readFileSync, writeFileSync } from 'node:fs'
import { pointOn, route } from '../../../site/js/wires.js'
import { figure, project, ROOMS, VIEWS } from '../../../site/orgs/landship/layout.js'

const root = new URL('../../../', import.meta.url)
const read = path => JSON.parse(readFileSync(new URL(path, root)))
const plan = read('tools/site/orgs/landship.json')
const sectionOf = { ...plan.members }
for (const [key, section] of Object.entries(plan.sections)) if (section.head) sectionOf[section.head] = key
const names = Object.keys(sectionOf)
const ties = read('research/factions/rhodes.json').ties.filter(t => sectionOf[t.a] && sectionOf[t.b])
const near = Object.fromEntries(names.map(n => [n, ties.filter(t => t.a === n || t.b === n).map(t => (t.a === n ? t.b : t.a))]))
const FRONT = [[-.67, -.35], [.60, -.35], [.60, -.41], [.93, -.41], [.93, .37]]
const limit = Number(process.argv[process.argv.indexOf('--limit') + 1]) || 60          // --polish 每一号最多挪几秒
const first = process.argv.includes('--from') ? Number(process.argv[process.argv.indexOf('--from') + 1]) : 0          // 从第几号开始试，几个进程同时跑时各写各的
const seeds = first + (Number(process.argv[process.argv.indexOf('--seeds') + 1]) || 60)

const generator = seed => () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296 }
const overlap = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]))

function solve(mode, seed, start) {
  const view = VIEWS[mode]
  const random = generator(seed * 7919 + 17)
  const normal = () => Math.sqrt(-2 * Math.log(random() + 1e-9)) * Math.cos(6.2832 * random())
  const edge = (k, x, low) => {
    const line = FRONT.map(p => project(view, view.y[k], ...p))
    for (let i = 1; i < line.length; i += 1) if (x >= line[i - 1][0] && x <= line[i][0]) return line[i - 1][1] + (line[i][1] - line[i - 1][1]) * (x - line[i - 1][0]) / (line[i][0] - line[i - 1][0] || 1) + low
    return x > line.at(-1)[0] ? -999 : line[0][1] + low
  }
  const margin = (view.r + 2) / view.s / Math.cos(view.a)
  const cos = Math.cos(view.e)
  const figureOf = (n, p) => figure(view, [ROOMS[sectionOf[n]][0], p[0], p[1], ROOMS[sectionOf[n]][5]], n)
  const fits = (n, p) => {
    const [k, x0, x1, y0, y1] = ROOMS[sectionOf[n]]
    if (p[0] < x0 + margin || p[0] > x1 - margin || p[1] < y0 - .010 || p[1] > y1 - .018) return false
    const { x, foot, box } = figureOf(n, p)
    if (box[1] < 8) return false
    if (k && [-.6, 0, .6].some(d => box[1] - edge(k - 1, x + d * view.r, k === 1 ? .06 * view.s * cos : .024 * view.s * cos) < 1)) return false
    return [box[0] + 4, box[2] - 4].every(at => foot + 19 <= edge(k, at, 8))
  }
  const seat = {}
  if (start) for (const n of names) seat[n] = start[n].slice(1, 3)
  else for (const n of names) {
    const [, x0, x1, y0, y1] = ROOMS[sectionOf[n]]
    let tries = 0
    do { seat[n] = [x0 + random() * (x1 - x0), y0 + random() * (y1 - y0)]; tries += 1 } while (!fits(n, seat[n]) && tries < 20000)
    if (tries >= 20000) throw new Error(`${mode}：${n} 没有站得下的地方`)
  }
  const boxes = Object.fromEntries(names.map(n => [n, figureOf(n, seat[n])]))
  const pad = b => [b[0] - 4, b[1] - 3, b[2] + 4, b[3] + 2]
  const through = (a, z, b) => { if (Math.max(a.x, z.x) < b[0] || Math.min(a.x, z.x) > b[2] || Math.max(a.middle, z.middle) < b[1] || Math.min(a.middle, z.middle) > b[3]) return 0; let c = 0; for (let i = 3; i < 18; i += 1) { const x = a.x + (z.x - a.x) * i / 20, y = a.middle + (z.middle - a.middle) * i / 20; if (x > b[0] && x < b[2] && y > b[1] && y < b[3]) c += 1 } return c }
  const linked = new Set(ties.map(t => t.a + t.b))
  const cost = (n, me) => {
    let c = 0
    for (const m of names) if (m !== n) c += overlap(pad(me.box), pad(boxes[m].box)) * 6
    for (const m of near[n]) {
      const away = Math.hypot(me.x - boxes[m].x, me.middle - boxes[m].middle)
      c += away * .1 + Math.max(0, view.r * 2 + 24 - away) * 12
      let open = 0
      if (away < 190) { const q = boxes[m]; for (let i = 1; i < 24; i += 1) { const x = me.x + (q.x - me.x) * i / 24, y = me.middle + (q.middle - me.middle) * i / 24; if (![me.box, q.box].some(b => x > b[0] - 2 && x < b[2] + 2 && y > b[1] - 2 && y < b[3] + 2)) open += 1 } if (open < 2) c += 260 }
      for (const o of new Set([...near[n], ...near[m]])) if (o !== n && o !== m) c += through(me, boxes[m], boxes[o].box) * 12
    }
    for (const { a, b } of ties) if (a !== n && b !== n && (near[a].includes(n) || near[b].includes(n))) c += through(boxes[a], boxes[b], me.box) * 12
    return c
  }
  let heat = 500
  const steps = start ? 0 : 45000
  for (let i = 0; i < steps; i += 1) {
    const n = names[Math.floor(random() * names.length)]
    const reach = .22 * (1 - i / steps) + .015
    const p = [seat[n][0] + normal() * reach * 1.4, seat[n][1] + normal() * reach]
    heat = Math.max(1.5, heat * .99975)
    if (!fits(n, p)) continue
    const next = figureOf(n, p)
    const change = cost(n, next) - cost(n, boxes[n])
    if (change < 0 || random() < Math.exp(-change / heat)) { seat[n] = p; boxes[n] = next }
  }
  // 1280×720 缩到八成，字却不小于 12，名字相对更宽，照那个窗口的宽度算才稳
  const wider = n => (mode === 'wide' ? figure(view, [ROOMS[sectionOf[n]][0], ...seat[n], ROOMS[sectionOf[n]][5]], n, 15) : boxes[n]).box
  const crowded = () => { let c = 0; const all = names.map(wider); all.forEach((box, i) => { for (const other of all.slice(i + 1)) c += overlap(box.map((v, i) => v + (i > 1 ? .5 : -.5)), other) }); return c }
  /** 和网页里一模一样地绕一遍 */
  const blocked = () => [...tooNear(), ...blockedAt(1), ...(mode === 'wide' ? [...blockedAt(.8), ...blockedAt(1.2)] : [])]          // 1280×720 缩到八成，字却不缩，要另查；1920×1080 放大到一倍二
  /** 有关系的两个人挨得太近，中间就看不见线、也指不到 */
  const tooNear = () => ties.filter(t => Math.hypot(boxes[t.a].x - boxes[t.b].x, boxes[t.a].middle - boxes[t.b].middle) < view.r * 2 + 22).map(t => [t.a, t.b])
  const blockedAt = u => {
    const bad = []
    const small = u < 1 ? Object.fromEntries(names.map(n => { const f = figure(view, [ROOMS[sectionOf[n]][0], ...seat[n], ROOMS[sectionOf[n]][5]], n, 12 / u); return [n, { x: f.x * u, middle: f.middle * u, box: f.box.map(v => v * u) }] })) : boxes
    for (const me of names) {
      const done = []
      // 选中的人放大到 1.22 倍，名字下面多一枚“档案”，都会盖住线
      const [half, big] = [view.r * u * 1.22, small[me]]
      const grown = [Math.min(big.box[0], big.x - half), big.middle - half * 1.1547, Math.max(big.box[2], big.x + half), big.box[3] + 30 * u]
      const list = ties.filter(t => t.a === me || t.b === me).sort((a, b) => a.strength - b.strength)
      for (const tie of list) {
        const other = tie.a === me ? tie.b : tie.a
        const lit = new Set([me, ...near[me]])
        const blocks = names.filter(n => n !== me && n !== other).map(n => ({ box: small[n].box, cost: lit.has(n) ? 3 : .5 }))
        const spot = n => [small[n].x, small[n].middle, view.r * u]
        const { curve, hits } = route(spot(me).slice(0, 2), spot(other).slice(0, 2), { blocks, view: [16 * u, 8 * u, (view.width - 16) * u, (view.height - 8) * u], others: done, ends: [spot(me), spot(other)] })
        done.push(curve)
        // 线上总要露出一小段，不在任何人的头像和名字底下，鼠标才指得到
        let open = 0
        for (let i = 1; i < 90; i += 1) { const [x, y] = pointOn(curve, i / 90); if (!names.some(n => { const b = n === me ? grown : small[n].box; return x > b[0] - 1 && x < b[2] + 1 && y > b[1] - 1 && y < b[3] + 1 })) open += 1 }
        if (hits || open < 3) bad.push([me, other])
      }
    }
    return bad
  }
  let bad = crowded() < (start ? 2000 : 400) ? blocked() : Array(99).fill(['', ''])
  let press = crowded()
  const until = Date.now() + limit * 1000
  if ((start || bad.length < 7) && press < (start ? 2000 : 60) && bad.length + press > 0) {
    for (let i = 0; i < (start ? 1e6 : 420) && bad.length + press > 0 && Date.now() < until; i += 1) {
      const who = [...new Set([...bad.flat(), ...bad.flatMap(([a]) => near[a]), ...names.filter(n => names.some(m => m !== n && overlap(wider(n), wider(m)) > 0))])]
      const n = who[Math.floor(random() * who.length)]
      if (start && random() < .35) {                         // 同一间舱里两个人换位：挨得太近的一对，小步挪不开
        const mates = names.filter(m => m !== n && sectionOf[m] === sectionOf[n])
        const m = mates[Math.floor(random() * mates.length)]
        const jitter = q => [q[0] + normal() * .012, q[1] + normal() * .008]
        const [mine, theirs] = [jitter(seat[m]), jitter(seat[n])]
        if (!fits(n, mine) || !fits(m, theirs)) continue
        const before = [seat[n], boxes[n], seat[m], boxes[m]]
        seat[n] = mine; seat[m] = theirs; boxes[n] = figureOf(n, mine); boxes[m] = figureOf(m, theirs)
        const nowPress = crowded()
        const nowBad = nowPress > press + 6 ? null : blocked()
        if (nowBad && nowBad.length <= bad.length) { bad = nowBad; press = nowPress } else [seat[n], boxes[n], seat[m], boxes[m]] = before
        continue
      }
      const reach = (start ? [.012, .04, .12] : [.03, .1, .3])[Math.floor(random() * 3)]
      const p = [seat[n][0] + normal() * reach, seat[n][1] + normal() * reach * .7]
      if (!fits(n, p)) continue
      const before = [seat[n], boxes[n]]
      seat[n] = p; boxes[n] = figureOf(n, p)
      const nowPress = crowded()
      if (nowPress > press) { [seat[n], boxes[n]] = before; continue }
      const nowBad = blocked()
      if (nowBad.length <= bad.length) { bad = nowBad; press = nowPress } else [seat[n], boxes[n]] = before
    }
  }
  const total = names.reduce((sum, n) => sum + cost(n, boxes[n]), 0)
  return { bad, press, total, seats: Object.fromEntries(names.map(n => [n, [ROOMS[sectionOf[n]][0], +seat[n][0].toFixed(3), +seat[n][1].toFixed(3), ROOMS[sectionOf[n]][5]]])) }
}

const result = {}
const polish = process.argv.includes('--polish')          // 从现有的座位再挪一挪，不从头排
const load = async () => (await import(`../../../site/orgs/landship/seats.js?${Date.now()}`)).SEATS
const kept = process.argv.includes('--start') ? JSON.parse(readFileSync(process.argv[process.argv.indexOf('--start') + 1], 'utf8').trim().split('\n').at(-1)) : await load()          // --start 接着一份 --dry 的结果往下挪
for (const mode of ['wide', 'tall'].filter(m => !process.argv.some(a => a === 'wide' || a === 'tall') || process.argv.includes(m))) {
  let best = null
  const from = Date.now()
  for (let seed = first; seed < seeds && Date.now() - from < 420000 && !(best && best.press + best.bad.length === 0 && (polish || seed > 6)); seed += 1) {
    const now = solve(mode, seed, polish && kept[mode])
    const score = now.press * 3 + now.bad.length * 900 + now.total
    if (!best || score < best.score) { best = { ...now, score, seed } }
  }
  console.log(mode, '第', best.seed, '号；头像名字重叠', Math.round(best.press), '；绕不开的线', best.bad.length, best.bad.map(b => b.join('和')).join('、'), '；代价', Math.round(best.total))
  result[mode] = best.seats
}
// --dry 只把排好的打出来，不写文件：几个进程同时试，挑好的再写
if (process.argv.includes('--dry')) { console.log(JSON.stringify(result)); process.exit() }
const latest = await load()          // 宽窗竖窗可以分两个进程同时排
for (const mode of ['wide', 'tall']) result[mode] ??= latest[mode]
writeFileSync(new URL('site/orgs/landship/seats.js', root), `// 谁站在哪：第几层、X、Y、比地面高多少。由 tools/site/orgs/landship_seats.mjs 排，不手改\nexport const SEATS = ${JSON.stringify(result, null, 1).replace(/\[\s+([^\]]+?)\s+\]/g, (_, inner) => `[${inner.replace(/\s+/g, ' ')}]`)}\n`)
