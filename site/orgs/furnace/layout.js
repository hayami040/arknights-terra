// 每样东西摆在哪。两圈人围着炉心：里圈是如今还在城里的，外圈是不在了的、在别处的。尺寸和炉口底图（art/orgs/furnace/pit.py）是同一组数。
// 角度从正上方起，顺时针，0 到 1 是一圈（按里圈铁台的弧长量）。返回的都是页面像素。

import { pointOn, route } from '../../js/wires.js'

const GROUPS = ['babel', 'elder', 'city', 'courts', 'council']
export const NAMES = ['babel', 'city', 'courts', 'council']          // 要写出组名的几段
export const CORE = 'souls'

const shapeOf = tall => (tall
  ? { k: 1, core: 64, inner: 252, outer: 346, picture: [1400, 1500], sink: 0, r: 25.5, unit: [820, 1180] }
  : { k: .688, core: 96, inner: 362, outer: 545, picture: [2320, 1300], sink: 33, r: 39.4, unit: [1440, 900] })
const isTall = (width, height) => width / height < 1.12

export function layoutFor(width, height, { seats, places }) {
  const tall = isTall(width, height)
  const shape = shapeOf(tall)
  const u = Math.min(width / shape.unit[0], height / shape.unit[1])
  const { k } = shape
  const c = [width / 2, height / 2]
  const outer = shape.outer * u
  const inner = shape.inner * u
  const r = shape.r * u * (!tall && u < .95 ? .94 : 1)          // 有头像的人不小于莱茵首屏的 68 像素（1440 宽时）；更小的窗口字不能再缩，头像让一点
  const type = Math.max(tall ? 12 : 13, Math.round((tall ? 14 : 16) * u))
  const on = (radius, t) => [c[0] + radius * Math.sin(t * 2 * Math.PI), c[1] - k * radius * Math.cos(t * 2 * Math.PI)]

  const STEPS = 1200
  const arc = [0]
  for (let i = 1; i <= STEPS; i += 1) {
    const [p, q] = [on(inner, i / STEPS), on(inner, (i - 1) / STEPS)]
    arc.push(arc[i - 1] + Math.hypot(p[0] - q[0], p[1] - q[1]))
  }
  const turn = share => {
    const want = ((share % 1) + 1) % 1 * arc[STEPS]
    let [a, b] = [0, STEPS]
    while (a < b) { const m = (a + b) >> 1; if (arc[m] < want) a = m + 1; else b = m }
    return a / STEPS
  }
  const wide = key => Math.max(seats[key].in?.length ?? 0, (seats[key].out?.length ?? 0) * (tall ? .98 : .92), key === 'council' ? 2.1 : 0)
  const gap = tall ? .3 : .36
  const total = GROUPS.reduce((sum, key) => sum + wide(key) + gap, 0)
  const seat = new Map()
  const span = {}
  let s = gap / 2
  for (const key of GROUPS) {
    const w = wide(key)
    for (const ring of ['in', 'out']) {
      (seats[key][ring] ?? []).forEach((name, i, list) => {
        const t = turn((s + (key === 'babel' && ring === 'out' ? .50 : (i + .5) * w / list.length)) / total)
        const [x, y] = on(ring === 'in' ? inner : outer, t)
        seat.set(name, { x, y, r, t, ring })
      })
    }
    span[key] = [turn((s - gap / 2) / total), turn((s + w + gap / 2) / total)]
    s += w + gap
  }
  // 斜着挨在一起的两个头像，框角碰框角：各让开不到半个像素，和铁座对不对得上看不出来
  const ringed = [...seat.values()]
  for (const [i, p] of ringed.entries()) for (const q of ringed.slice(i + 1)) {
    const lap = r * 1.732 + .3 - Math.abs(p.x - q.x)
    if (lap > 0 && lap < 1 && Math.abs(p.y - q.y) < r * 2) for (const [at, way] of [[p, Math.sign(p.x - q.x)], [q, Math.sign(q.x - p.x)]]) at.x += way * lap / 2
  }
  const core = { x: c[0], y: c[1] + shape.sink * u, rx: shape.core * u, ry: shape.core * u * k }
  const [soul] = seats[CORE].fire
  seat.set(soul, { x: core.x, y: core.y - 3 * u, r: r * .68, t: 0, ring: 'fire' })

  // 名字和身后那行小字：在头像下面；火里那位写到炉心下面的暗铁上
  for (const [name, at] of seat) {
    const own = at.ring === 'fire' ? Math.max(12, Math.round(type * .9)) : type
    at.type = own
    at.top = at.ring === 'fire' ? core.y + core.ry + 5 * u : at.y + at.r + 2
    const half = Math.max(name.length * own / 2, (places[name]?.length ?? 0) * 6) + 1
    at.label = [at.x - half, at.top, at.x + half, at.top + own * 1.2 + (places[name] ? 15 : 0)]
    at.hex = [at.x - at.r * .866, at.y - at.r, at.x + at.r * .866, at.y + at.r]
  }

  const layout = { mode: tall ? 'tall' : 'wide', u, width, height, k, c, inner, outer, seat, span, core, type, soul, shape, on }
  layout.brand = tall ? { left: 22 * u, top: 18 * u, height: 50 * u } : { left: 36 * u, top: 24 * u, height: 58 * u }
  layout.groups = placeGroups(layout)
  // 档案：炉口左移放大，纸摆在右边；竖窗里炉口上移，纸在下面。纸多大看里面写多少，这里只给最大能占的地方
  layout.shift = tall ? { x: 0, y: -height / 2 + 6 * u, zoom: 1.6 } : { x: -width / 2 - 24 * u, y: -shape.sink * u * .5, zoom: 1.5 }
  const top = tall ? layout.brand.top + layout.brand.height + 6 : 32 * u
  layout.room = tall ? { left: 20, top, right: width - 20, bottom: height - 64 } : { left: Math.max(196, 236 * u), top, right: width - 20 * u, bottom: height - 32 * u }
  return layout
}

/** 组名写在自己那一段的外圈空处，挑不压人、不压字的地方 */
function placeGroups(layout) {
  const { seat, span, u, outer, width, height, brand, on } = layout
  const size = Math.max(14, Math.round(18 * u))
  const roomy = ([a, b, c, d]) => [a - 16 * u, b - 6 * u, c + 16 * u, d + 6 * u]             // 离人远一点，免得和名字连成一句
  const busy = [...seat.values()].flatMap(at => [roomy(at.hex), roomy(at.label)])
  busy.push([0, 0, brand.left + brand.height * 3.75, brand.top + brand.height + 6], [0, height - 76, 200, height])
  // 左边那段透火的窗缝也让开
  for (let turn = 244; turn <= 308; turn += 4) { const [x, y] = on(outer + (layout.mode === 'tall' ? 72 : 102) * u, turn / 360); busy.push([x - 24 * u, y - 14 * u, x + 24 * u, y + 14 * u]) }
  const text = { babel: 3, city: 3, courts: 2, council: 5 }
  const found = {}
  for (const key of NAMES) {
    const half = text[key] * size / 2
    const [a, end] = span[key]
    const b = end < a ? end + 1 : end
    let best = null
    for (let i = 1; i < 16; i += 1) {
      for (const away of [0, 34, 58, 76, 96, 120, 144, 168]) {
        const [x, y] = on(outer + away * u, a + (b - a) * i / 16)
        const box = [x - half - 6, y - size * .7 - 2, x + half + 6, y + size * .7 + 2]
        if (box[0] < 10 || box[2] > width - 10 || box[1] < 6 || box[3] > height - 6) continue
        const cost = Math.abs(i - 8) * .03 + away * u / outer * .5 + busy.filter(o => box[0] < o[2] && box[2] > o[0] && box[1] < o[3] && box[3] > o[1]).length * 5
        if (!best || cost < best.cost) best = { cost, x, y, box, size }
      }
    }
    if (best) found[key] = best
  }
  return found
}

/**
 * 一个人的线各怎么绕。挨着坐的两位线太短，看不出粗细，改成拱过去；别的用共用的绕法。
 * 返回 Map：关系 → { curve, hits, ends }
 */
export function pathsFor(layout, person, ties, fixed = []) {
  const { seat, core, soul, u, width, height, groups } = layout
  const near = new Set(ties.flatMap(tie => [tie.a, tie.b]))
  const gap = tie => { const [a, b] = [seat.get(tie.a), seat.get(tie.b)]; return Math.hypot(a.x - b.x, a.y - b.y) }
  const done = []
  const paths = new Map()
  for (const tie of [...ties].sort((a, b) => a.strength - b.strength || gap(a) - gap(b))) {
    const other = tie.a === person ? tie.b : tie.a
    const [from, to] = [seat.get(person), seat.get(other)]
    // 哪些东西挡路：亮着的人和名字、变淡的人（从脸上过会像和他也有关系）、变淡的名字、组名
    const things = []
    for (const [name, at] of seat) {
      if (name === soul) continue
      const own = name === person || name === other
      things.push({ box: at.label, kind: own ? 'own' : near.has(name) ? 'lit' : 'name' })
      if (!own) things.push({ box: [at.x, at.y, at.r], kind: near.has(name) ? 'lit' : 'face' })
    }
    for (const group of Object.values(groups)) things.push({ box: group.box, kind: 'group' })
    // 火压暗了以后线也读得清，能绕就绕，绕太远就直接过
    const ember = person !== soul && other !== soul ? [-.62, 0, .62].map(x => ({ box: [core.x + x * core.rx, core.y, core.rx * (x ? .52 : .7)], cost: .1 })) : []
    const [a, z] = [[from.x, from.y], [to.x, to.y]]
    const ends = [[from.x, from.y, from.r * 1.07], [to.x, to.y, to.r]]
    const far = Math.hypot(a[0] - z[0], a[1] - z[1])
    const short = tie.strength === 1 && far - from.r * 1.1 - to.r < 74 * u
    // 一套轻重顾不全所有窗口：几套各算一道弧，挑碰得最少的
    let found = null
    for (const [round, cost] of WEIGHTS.entries()) {
      const blocks = [...things.map(({ box, kind }) => ({ box, cost: cost[kind] })), ...ember, ...fixed]
      const view = [8, 8, width - 8, height - 8]
      const arcs = short ? arches(layout, a, z, far, blocks) : []
      const tries = arcs.length ? arcs : [route(a, z, { blocks, view, others: done, ends }), ...(found?.bad >= 12 ? [route(a, z, { blocks, view, ends }), route(a, z, { blocks, view, ends, straight: .12 })] : [])]
      for (const [rank, { curve }] of tries.entries()) {
        const { lit, face, name, group } = crossed(curve, things)
        const bad = lit * 100 + face * 12 + name * 2 + group * 2 + rank * .1
        if (!found || bad < found.bad) found = { curve, hits: lit, bad }
      }
      if (found.bad < 1 || (round > 0 && found.bad < 12)) break       // 没碰着人，只压到一两个变淡的字，试两套就够
    }
    done.push(found.curve)
    paths.set(tie, { curve: found.curve, hits: found.hits, ends })
  }
  return paths
}

const WEIGHTS = [
  { own: .6, lit: 2, face: 1, name: .45, group: .35 },
  { own: .6, lit: 1, face: .8, name: .3, group: 0 },
  { own: .6, lit: 5, face: 1.2, name: .4, group: .2 },
  { own: .2, lit: 3, face: 1.6, name: .05, group: 0 },
  { own: .05, lit: 9, face: 4, name: 0, group: 0 },
]

/** 一道弧碰到了几样东西，按种类数 */
function crossed(curve, things) {
  const on = ([x, y], box) => (box.length === 3 ? Math.hypot(x - box[0], y - box[1]) < box[2] + 1 : x > box[0] - 1 && x < box[2] + 1 && y > box[1] - 1 && y < box[3] + 1)
  const points = Array.from({ length: 63 }, (_, i) => pointOn(curve, (i + 1) / 64))
  const count = { own: 0, lit: 0, face: 0, name: 0, group: 0 }
  for (const { box, kind } of things) if (points.some(point => on(point, box))) count[kind] += 1
  return count
}

/** 挨着坐的两位之间能怎么拱，从好到差排 */
function arches({ width, height, seat }, a, z, far, blocks) {
  const r = [...seat.values()][0].r
  const found = []
  for (const side of [1, -1]) {
    for (const high of [.5, .65, .8, .95, 1.1, 1.3, 1.6]) {
      const lift = side * high * Math.max(far, r * 2.6) / far
      const curve = [a, [(a[0] + z[0]) / 2 - (z[1] - a[1]) * lift, (a[1] + z[1]) / 2 + (z[0] - a[0]) * lift], z]
      let score = high * .35                                          // 能平就平，拱高了像个多余的钩
      let out = 0
      for (let i = 1; i <= 40; i += 1) {
        const [p, q] = [pointOn(curve, (i - 1) / 40), pointOn(curve, i / 40)]
        if ([a, z].every(end => Math.hypot(q[0] - end[0], q[1] - end[1]) > r * 1.02)) out += Math.hypot(p[0] - q[0], p[1] - q[1])
        if (q[0] < 8 || q[0] > width - 8 || q[1] < 8 || q[1] > height - 8) score += 1
        if (i > 3 && i < 37) for (const { box, cost } of blocks) if (box.length === 3 ? Math.hypot(q[0] - box[0], q[1] - box[1]) < box[2] + 4 : q[0] > box[0] - 3 && q[0] < box[2] + 3 && q[1] > box[1] - 1 && q[1] < box[3] + 1) score += cost * .3
      }
      if (out < 47) continue                                          // 露在两个头像外面的要够长，才看得出是粗线
      found.push({ curve, score: score + Math.max(0, 56 - out) * .04 })
    }
  }
  return found.sort((p, q) => p.score - q.score)
}
