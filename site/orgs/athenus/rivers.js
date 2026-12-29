// 二十一条关系线怎么走：先绕开人、字、画里的人像和月亮，再加一点水的弯。只有算式，网页和搜站位的脚本共用。

import { edgeOf, pointOn, route } from '../../js/wires.js'
import { LEAN } from './layout.js'

export const POINTS = 97
const mix = (a, b, t) => a + (b - a) * t
const ease = (width, t) => { const k = Math.min(1, t / width); return k * k * (3 - 2 * k) }

/** ties：[{ a, b, strength }]，返回同样次序的 { curve, hits, start, end, points }。points 从 a 走到 b，第 j 个是走了 j / (POINTS − 1) */
export function lay(layout, ties) {
  const { u, people, hero, moons, pipers, ring, top } = layout
  const done = []
  const order = Object.keys(people)
  const found = new Map()
  const brand = [0, 0, 170 * u, top + 54 * u]
  for (const tie of [...ties].sort((a, b) => a.strength - b.strength || order.indexOf(a.a) - order.indexOf(b.a))) {
    const [a, b] = [people[tie.a], people[tie.b]]
    const blocks = Object.entries(people).flatMap(([name, p]) => [...(name === tie.a || name === tie.b ? [] : [{ box: [p.x, p.y, p.r * 1.06], cost: 3 }]), { box: p.name, cost: 2 }])
    blocks.push({ box: hero.box, cost: 2 }, { box: brand, cost: 1 }, ...pipers.map(p => ({ box: [p.x - p.h * .5, p.y - p.h * .5, p.x + p.h * .5, p.y + p.h * .5], cost: 1.5 })), ...moons.map(({ at: [x, y] }) => ({ box: [x, y, ring.half * .62], cost: .7 })))
    const ends = [[a.x, a.y, a.r], [b.x, b.y, b.r]]
    const lean = LEAN[layout.mode][`${tie.a}-${tie.b}`] ?? [[0, 0], [0, 0]]
    const [from, to] = [a, b].map((p, i) => [p.x + lean[i][0] * p.r, p.y + lean[i][1] * p.r])
    const { curve, hits } = route(from, to, { blocks, view: [16, top + 12, layout.width - 16, layout.ground - 40 * u], others: done, ends, apart: 30 * u })
    done.push(curve)
    const [start, end] = [edgeOf(curve, ends[0], 'from', -2), edgeOf(curve, ends[1], 'to', -2)]
    found.set(tie, { curve, hits, start, end, points: wave(curve, start, end, u, tie.strength === 1 ? 5.2 : 4, tie.a.length % 2 ? 1 : -1) })
  }
  return ties.map(tie => found.get(tie))
}

/** 弧上一起一伏：两头平，中间弯 */
function wave(curve, start, end, u, high, way) {
  const plain = Array.from({ length: POINTS }, (_, j) => pointOn(curve, mix(start, end, j / (POINTS - 1))))
  const long = plain.reduce((sum, p, j) => (j ? sum + Math.hypot(p[0] - plain[j - 1][0], p[1] - plain[j - 1][1]) : 0), 0)
  const humps = Math.max(1, Math.round(long / (118 * u)))
  const size = high * u * Math.min(1, long / (190 * u))
  return plain.map(([x, y], j) => {
    const t = j / (POINTS - 1)
    const [px, py] = plain[Math.max(0, j - 1)], [nx, ny] = plain[Math.min(POINTS - 1, j + 1)]
    const step = Math.hypot(nx - px, ny - py) || 1
    const off = way * size * Math.sin(Math.PI * humps * t) * ease(.12, t) * ease(.12, 1 - t)
    return [x - (ny - py) / step * off, y + (nx - px) / step * off]
  })
}
