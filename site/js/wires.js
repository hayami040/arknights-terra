// 关系线怎么绕：两点之间一道弧，绕开别人的牌、头像和字。各家界面共用，只有算式。
// 弧是二次贝塞尔曲线：两头固定，中间一个控制点决定往哪边弯、弯多少。

export const pointOn = ([a, q, z], t) => {
  const u = 1 - t
  return [u * u * a[0] + 2 * u * t * q[0] + t * t * z[0], u * u * a[1] + 2 * u * t * q[1] + t * t * z[1]]
}

/** 框是 [左, 上, 右, 下]；头像是六边形，按圆算，写成 [圆心 x, 圆心 y, 半径] */
const inside = ([x, y], shape, pad = 0) => {
  if (shape.length === 3) return Math.hypot(x - shape[0], y - shape[1]) < shape[2] + pad
  const [left, top, right, bottom] = shape
  return x > left - pad && x < right + pad && y > top - pad && y < bottom + pad
}

/**
 * 找一道弧。blocks 是 [{ box, cost }]，压过去有多糟由 cost 定；view 是能画的范围；
 * others 是已经定下的弧，尽量别和它们贴着走。ends 是两头各自的框：正中间连不出干净的弧时，把落点往框的边上挪一点再试。
 * 返回 { curve, hits }，hits 是压到了几个 cost ≥ 1 的框
 */
export function route(from, to, { blocks, view, others: curves = [], ends = [], straight = .3, apart = 20 }) {
  const others = curves.map(curve => Array.from({ length: 40 }, (_, i) => pointOn(curve, i / 39)))
  const shifts = box => {
    if (!box) return []
    const [w, h] = box.length === 3 ? [box[2] * 1.2, box[2] * 1.2] : [box[2] - box[0], box[3] - box[1]]
    return [[0, -.3], [0, .3], [-.3, 0], [.3, 0]].map(([x, y]) => [x * w, y * h])
  }
  const attempt = (a, z, extra) => {
    const [dx, dy] = [z[0] - a[0], z[1] - a[1]]
    const samples = Math.max(24, Math.min(64, Math.round(Math.hypot(dx, dy) / 14)))
    let best = null
    for (let i = 0; i <= 80; i += 1) {
      const bend = (i % 2 ? 1 : -1) * Math.ceil(i / 2) / 20         // 从直的开始，一左一右越试越弯
      let score = extra + Math.abs(bend) * straight + bend * bend * straight * 1.2
      if (best && score >= best.score) break                        // 光是弯就已经不划算，后面的更弯，不用试了
      const curve = [a, [(a[0] + z[0]) / 2 - dy * bend * .5, (a[1] + z[1]) / 2 + dx * bend * .5], z]
      const touched = new Set()
      for (let s = 1; s < samples && !(best && score >= best.score); s += 1) {
        const p = pointOn(curve, s / samples)
        if (!inside(p, view)) score += .6
        for (const block of blocks) {
          if (!inside(p, block.box, 14)) continue
          if (inside(p, block.box, 4)) {
            score += block.cost
            if (block.cost >= 1) touched.add(block)
          } else score += block.cost * .05
        }
      }
      // 离已经定下的那条贴得近、走得长，就算拧在一起
      for (const other of others) {
        if (best && score >= best.score) break
        for (let j = 3; j < 17; j += 1) {
          const p = pointOn(curve, j / 20)
          if (other.some(r => Math.abs(p[0] - r[0]) < apart && Math.hypot(p[0] - r[0], p[1] - r[1]) < apart)) score += .03
        }
      }
      if (!best || score < best.score) best = { score, curve, hits: touched.size }
    }
    return best
  }
  let best = attempt(from, to, 0)
  if (best.hits) {
    const [a, z] = ends.map(shifts)
    for (const [x, y] of z ?? []) {
      const next = attempt(from, [to[0] + x, to[1] + y], .1)
      if (next.score < best.score) best = next
    }
    for (const [x, y] of best.hits ? a ?? [] : []) {
      for (const [u, v] of [[0, 0], ...(z ?? [])]) {
        const next = attempt([from[0] + x, from[1] + y], [to[0] + u, to[1] + v], .2)
        if (next.score < best.score) best = next
      }
    }
  }
  return best
}

/** 弧从框里出来的那一刻（from 端）或进到框里的那一刻（to 端），是第几成 */
export function edgeOf(curve, box, end, pad = 0) {
  const N = 160
  if (end === 'from') {
    for (let i = 0; i <= N; i += 1) if (!inside(pointOn(curve, i / N), box, pad)) return i / N
    return 0
  }
  for (let i = N; i >= 0; i -= 1) if (!inside(pointOn(curve, i / N), box, pad)) return i / N
  return 1
}

/** 只要弧的 t0 到 t1 这一截，返回 path 的 d */
export function piece([a, q, z], t0, t1) {
  const lerp = (p, r, t) => [p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t]
  const cut = (curve, t) => {                             // 切掉 t 以后的
    const [p, m, r] = curve
    const pm = lerp(p, m, t)
    return [p, pm, lerp(pm, lerp(m, r, t), t)]
  }
  let curve = [a, q, z]
  if (t0 > 0) {
    const [r, m, p] = cut([z, q, a], 1 - t0)              // 倒过来切掉 t0 以前的
    curve = [p, m, r]
    t1 = (t1 - t0) / (1 - t0)
  }
  if (t1 < 1) curve = cut(curve, Math.max(0, t1))
  const f = v => v.toFixed(1)
  return `M${f(curve[0][0])} ${f(curve[0][1])}Q${f(curve[1][0])} ${f(curve[1][1])} ${f(curve[2][0])} ${f(curve[2][1])}`
}
