// 关系线怎么绕：从几百种弯法里挑一条不碰别人的头像、名字、部族名的，先试直的。都是窗口像素。
// one、two 是两个拐点各往旁边让多少（占全长的几成），lean 是两个拐点一起往前往后挪多少
const SIDES = [0, .06, -.06, .12, -.12, .19, -.19, .27, -.27, .36, -.36, .47, -.47, .6, -.6, .78, -.78]
const WAYS = SIDES.flatMap(one => SIDES.flatMap(two => [0, .13, -.13].map(lean => ({ one, two, lean, least: (Math.abs(one) + Math.abs(two)) * 30 + Math.abs(one - two) * 22 + Math.abs(lean) * 14 }))))
  .sort((p, q) => p.least - q.least)
const STEPS = 140
const SHORT = 1.6                     // 露出来的那一段至少要有头像半径的几倍长：挨着的两个人之间不走直线，拱过去
const long = points => points.reduce((sum, p, i) => (i ? sum + Math.hypot(p[0] - points[i - 1][0], p[1] - points[i - 1][1]) : 0), 0)
const inside = (x, y, b) => x > b[0] && x < b[2] && y > b[1] && y < b[3]

/** from、to：两头各 { at: 头像中心, r, box: 名字那一块 }；blocks 不能碰的框；soft 尽量别碰的；view 窗口 [左, 上, 右, 下]。返回 { points, hits } */
export function wander(from, to, { blocks, soft = [], view }) {
  const [a, b] = [from.at, to.at]
  const [dx, dy] = [b[0] - a[0], b[1] - a[1]]
  const free = ([x, y], { at, r, box }) => Math.hypot(x - at[0], y - at[1]) > r + 7 && !inside(x, y, [box[0] - 3, box[1], box[2] + 3, box[3] + 2])
  const close = Math.hypot(dx, dy) < from.r * 4                              // 挨着的两个人：从上面拱过去，底下是名字
  const low = (a[1] + b[1]) / 2
  let best = null
  for (const { one, two, lean, least } of WAYS) {
    if (best && least >= best.cost) break
    const p1 = [a[0] + dx * (.33 + lean) - dy * one, a[1] + dy * (.33 + lean) + dx * one]
    const p2 = [a[0] + dx * (.67 + lean) - dy * two, a[1] + dy * (.67 + lean) + dx * two]
    const points = []
    for (let i = 0; i <= STEPS; i += 1) {
      const [t, u] = [i / STEPS, 1 - i / STEPS]
      const k = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t]
      const p = [k[0] * a[0] + k[1] * p1[0] + k[2] * p2[0] + k[3] * b[0], k[0] * a[1] + k[1] * p1[1] + k[2] * p2[1] + k[3] * b[1]]
      if (free(p, from) && free(p, to)) points.push(p)
    }
    let [hits, rubs] = [0, 0]
    const least_ = best ? (best.cost - least) / 40 : Infinity                  // 碰到这么多下就不会比手里的好了
    for (const [x, y] of points) {
      if (hits > least_) break
      for (const box of blocks) if (inside(x, y, box)) hits += 1
      for (const box of soft) if (inside(x, y, box)) rubs += 1
      if (!inside(x, y, view)) rubs += 1
    }
    const cost = least + hits * 40 + rubs * 12 + (points.length < 8 ? 500 : 0) + Math.max(0, SHORT * from.r - long(points)) * 5 + (close && points.length && points[points.length >> 1][1] > low ? 40 : 0)
    if (!best || cost < best.cost) best = { cost, points, hits }
  }
  return best
}
