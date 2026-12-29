// 关系线在这座厅里怎么走。幅和幅之间，线从脚下落到地上、兜一道弧再上去；幅和地上的人之间一道缓弯。
// 共用的 wires.js 是一道直来直去的弧，这里各幅高低不同，走直线会从别人的幅前穿过去，所以自己绕。曲线是三次贝塞尔：[起点, 控制点, 控制点, 终点]。

import { inBox, inHex } from './layout.js'

const mix = (a, b, t) => a + (b - a) * t
const between = (p, q, t) => [mix(p[0], q[0], t), mix(p[1], q[1], t)]

export function pointOn([a, b, c, d], t) {
  const s = 1 - t
  const [i, j, k, l] = [s ** 3, 3 * s * s * t, 3 * s * t * t, t ** 3]
  return [i * a[0] + j * b[0] + k * c[0] + l * d[0], i * a[1] + j * b[1] + k * c[1] + l * d[1]]
}

/** 只要 0 到 t 这一截，返回 path 的 d */
export function upTo([a, b, c, d], t) {
  const [ab, bc, cd] = [between(a, b, t), between(b, c, t), between(c, d, t)]
  const [abc, bcd] = [between(ab, bc, t), between(bc, cd, t)]
  const text = p => p.map(v => v.toFixed(1)).join(' ')
  return `M${text(a)}C${text(ab)} ${text(abc)} ${text(between(abc, bcd, t))}`
}

/** 从 from 到 to；near 是现在亮着的人，不许从他们的头像、字、幅前过；rest 是变淡的人，尽量绕开 */
export function route(from, to, near, rest, { u, size }) {
  const lit = near.filter(s => s !== from && s !== to)
  const start = s => [s.x, s.hung ? s.foot : s.y - s.r * 1.2 - 2]
  const [a, d] = [start(from), start(to)]
  const dx = d[0] - a[0]
  const tries = []
  if (from.hung && to.hung) {
    for (const deep of [30, 52, 75, 98, 120, 150, 180, 218]) for (const s of [-.1, .05, .2, .35]) for (const e of [-.1, .05, .2, .35]) {
      const low = Math.max(a[1], d[1]) + deep * u
      tries.push([a, [a[0] + dx * s, mix(a[1], low, 1.33)], [d[0] - dx * e, mix(d[1], low, 1.33)], d])
    }
  } else if (!from.hung && !to.hung) {
    for (const rise of [30, 50, 75, 110]) tries.push([a, [a[0] + dx * .1, a[1] - rise * u], [d[0] - dx * .1, d[1] - rise * u], d])
  } else {
    const far = Math.abs(d[1] - a[1]) + 20 * u
    const [up, down] = [from.hung ? 1 : -1, to.hung ? 1 : -1]
    for (const p of [.3, .5, .7, .9, 1.1]) for (const q of [.3, .5, .7, .9, 1.1]) for (const s of [-.25, 0, .15, .35, .6]) {
      tries.push([a, [a[0] + (dx || 1) * s, a[1] + up * far * p], [d[0] - dx * Math.max(0, s), d[1] + down * far * q], d])
    }
  }
  let best = null
  for (const curve of tries) {
    let [cost, last] = [0, a]
    const crossed = new Set()
    for (let i = 1; i <= 60; i += 1) {
      const p = pointOn(curve, i / 60)
      cost += Math.hypot(p[0] - last[0], p[1] - last[1]) / u
      last = p
      if (i < 3 || i > 57) continue
      for (const s of lit) if (inHex(s, ...p, 3) || inBox(s.words, ...p, 2) || (s.cloth && inBox(s.cloth, ...p, 1))) crossed.add(s.name)
      for (const s of rest) if (inHex(s, ...p) || inBox(s.words, ...p)) cost += 14
      for (const s of [from, to]) if (i > 4 && i < 56 && (inHex(s, ...p, -2) || inBox(s.words, ...p, -2))) cost += 40
      if (p[1] > size[1] - 20 * u) cost += 60
    }
    cost += crossed.size * 900
    if (!best || cost < best.cost) best = { cost, curve, hits: crossed.size }
  }
  return best
}
