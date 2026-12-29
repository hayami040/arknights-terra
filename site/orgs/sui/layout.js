// 大厅怎么摆。十二幅布各有远近，宽窄、幅底高低都从远近算出来；Blender 渲大厅时读的也是这一份（art/orgs/sui/plan.mjs 导出），所以图和人对得上。
// 单位：横窗以 1440×900、竖窗以 820×1180 为底稿，整体等比缩放；多出来的地方归柱子和幅的上半截。

export const HUNG = ['重岳', '望', '令', '均', '颉', '黍', '绩', '易', '年', '方', '夕', '余']      // 从左到右，次序照碑文，见名单的 note
export const ROW = ['椿', '荣晚晴', '左乐', '老姜', '录武官']                                     // 司岁台那一排
export const BESIDE = { 梁: '易', 风絮: '方' }                                                   // 站在谁那幅前面

/** z 是各幅离人多远：两头近、中间远，挨着的错开。hy 地平线，K 幅底离地平线多远（z = 1 时），lap 近的压住远的多少 */
export const PLANS = {
  wide: {
    base: [1440, 900], left: 84, right: 1244, hy: 214, K: 356, lap: 13,
    z: [1, 1.17, 1.3, 1.5, 1.36, 1.21, 1.48, 1.62, 1.3, 1.5, 1.19, 1.05],
    row: { y: 790, x: 500, gap: 128, title: 380 }, name: 112, big: .62, column: 14.5,
    beside: { 梁: [34, 104], 风絮: [-2, 138] },
  },
  tall: {
    base: [820, 1180], left: 24, right: 762, hy: 250, K: 430, lap: 7,
    z: [1, 1.19, 1.4, 1.84, 1.44, 1.2, 1.52, 1.7, 1.32, 1.86, 1.24, 1],
    row: { y: 968, x: 196, gap: 122, title: 82 }, name: 84, big: .6, column: 12,
    beside: { 梁: [8, 150], 风絮: [8, 200] },
  },
}
const FACE = 68               // 有头像的人，头像最窄多宽（屏幕像素），和莱茵首屏一样
const LINE = 1.32             // 行高

/** 十二幅在底稿里的位置：中线 x、宽 w、幅底 y、两边各被近的幅盖住多少 */
export function cloths(plan) {
  const { z, left, right, lap, hy, K } = plan
  const unit = (right - left + lap * 11) / z.reduce((sum, v) => sum + 1 / v, 0)
  let edge = left
  return HUNG.map((name, i) => {
    const w = unit / z[i]
    const x = edge + w / 2
    edge += w - lap
    return { name, z: z[i], x, w, y: hy + K / z[i], hidden: [i && z[i - 1] < z[i] ? lap : 0, i < 11 && z[i + 1] < z[i] ? lap : 0] }
  })
}

/** 地点那一行，竖窗里每幅只有几十像素宽，长的折开 */
const NARROW = { '已从玉门卸任': ['已从玉门', '卸任'], '在百灶城下岁陵': ['在百灶', '城下岁陵'], '生前在天镜阁': ['生前在', '天镜阁'], '在百灶余味居': ['在百灶', '余味居'] }

export function layout(width, height, people) {
  const shape = width / height < 1.05 ? 'tall' : 'wide'
  const plan = PLANS[shape]
  const [bw, bh] = plan.base
  const u = Math.min(width / bw, height / bh)
  const [ox, oy] = [(width - bw * u) / 2, height - bh * u]
  const X = v => ox + v * u
  const Y = v => oy + v * u
  const tall = shape === 'tall'
  const font = Math.max(12, (tall ? 12 : 14) * u)
  const spots = new Map()
  const place = (name, spot) => {
    const longest = Math.max(...spot.lines.map(([text, size]) => text.length * size))
    const bottom = spot.text + spot.lines.reduce((sum, [, size]) => sum + size * LINE, 0)
    spots.set(name, { ...spot, name, r: spot.w / 2, words: [spot.x - longest / 2, spot.text, spot.x + longest / 2, bottom], foot: bottom + 4 })
  }
  for (const cloth of cloths(plan)) {
    const { name, z, x, w, y } = cloth
    const { face, at } = people.get(name)
    const size = face ? Math.max(FACE, (tall ? 0 : 90 / z ** .55) * u) : Math.max(tall ? 42 : 46, (tall ? 58 : 74) / z ** .7 * u)
    const lines = at.split('\n').flatMap(text => (tall && NARROW[text]) || [text]).map(text => [text, font])
    place(name, { x: X(x), y: Y(y), w: size, hung: true, cloth: [X(x - w / 2), 0, X(x + w / 2), Y(y)], z, lines, text: Y(y) + size * .6 + 4 })
  }
  const stand = (name, x, y, size) => place(name, { x, y, w: size, hung: false, lines: [[name, font], [people.get(name).role, 12]], text: y + size * .6 + 2 })
  for (const [i, name] of ROW.entries()) stand(name, X(plan.row.x + i * plan.row.gap), Y(plan.row.y), people.get(name).face ? Math.max(FACE, 72 * u) : 62 * u)
  for (const [name, by] of Object.entries(BESIDE)) {
    const near = spots.get(by)
    const [dx, dy] = plan.beside[name]
    stand(name, near.x + dx * u, near.text + font * 1.35 + dy * u, people.get(name).face ? FACE : (tall ? 42 : 50) * u)
  }
  return { shape, plan, tall, u, ox, oy, X, Y, font, spots, size: [width, height] }
}

// ---------- 谁碰到谁：头像按真的六边形算，字按框算 ----------

export const inHex = ({ x, y, r }, px, py, grow = 0) => {
  const [dx, dy] = [Math.abs(px - x), Math.abs(py - y)]
  return dx <= r + grow && dy <= (r + grow) * 1.1547 - dx * .5774
}
export const inBox = ([left, top, right, bottom], px, py, grow = 0) => px > left - grow && px < right + grow && py > top - grow && py < bottom + grow

const rim = ({ x, y, r }) => Array.from({ length: 60 }, (_, i) => {
  const side = Math.floor(i / 10)
  const along = i % 10 / 10
  const corner = k => [x + r * 1.1547 * Math.sin(k * Math.PI / 3), y - r * 1.1547 * Math.cos(k * Math.PI / 3)]
  const [a, b] = [corner(side), corner(side + 1)]
  return [a[0] + (b[0] - a[0]) * along, a[1] + (b[1] - a[1]) * along]
})
const grid = ([left, top, right, bottom]) => Array.from({ length: 45 }, (_, i) => [left + (right - left) * (i % 9) / 8, top + (bottom - top) * Math.floor(i / 9) / 4])

/** 两个人的头像、字有没有压在一起 */
export const touching = (a, b) => rim(a).some(p => inHex(b, ...p)) || grid(a.words).some(p => inHex(b, ...p) || inBox(b.words, ...p)) || grid(b.words).some(p => inHex(a, ...p))
