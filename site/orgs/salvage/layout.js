// 每样东西摆在哪。三套版面：普通横窗 1440×900、宽屏 1280×720、竖窗 820×1180，各自等比放大到窗口，多出来的地方由云和海补上。
// 环、吊臂是按这三套版面在 Blender 里渲好的（art/orgs/salvage/ring.py 读同一份位置），所以人的位置不能只在一边改。
// 人站在同一个椭圆上，连线走直线就不会从别人底下过；次序是把排法全算过一遍挑的，见 docs/次级势力/港都打捞/设计卡.md 第 2 节。

const { PI, cos, sin, hypot, min, max, sqrt } = Math

const WIDE = ['德·托莱多', '克莱门莎', '旅骨', '阿奎拉', '斐戴拉', '萨尔瓦多', '流明', '圣徒卡门', '德鲁莎', '艾丽妮']
const LOOSE = ['鲁菲纳', '奥卢斯', '瓦列里奥']             // 不归哪一处的三位，浮在环底下的敞口里
const TALL = [...WIDE.slice(0, 6), '圣徒卡门', '流明', '艾丽妮', '德鲁莎']
const HEADS = new Set(['德·托莱多', '克莱门莎', '斐戴拉', '圣徒卡门'])

// 小牌宽 105 以上，嵌在里面的头像才有 68 宽
export const STAGES = {
  wide: { size: [1440, 900], centre: [720, 443], radius: [497, 315], gap: 90, off: [10, 20], plate: [122, 106], order: WIDE, k: 1, board: { width: 1120, tip: 46 } },
  long: { size: [1280, 720], centre: [640, 354], radius: [442, 248], gap: 81, off: [0, 30], plate: [114, 105], order: WIDE, k: .9, board: { width: 1008, tip: 46 } },
  tall: { size: [820, 1180], centre: [410, 555], radius: [279, 407], gap: 96, off: [10, 18], plate: [108, 105], order: TALL, k: .92, nudge: { 旅骨: -24, 流明: 26 }, board: { tip: 40 } },
}

const STEP = .071                                                  // 桥上两个人隔多远，占一圈的几成
const GROUPS = [['navy', 1], ['dive', 3], ['yard', 2], ['court', 4]]

/** 一套版面里每个人、每段桥、每条吊臂的位置，单位是版面自己的像素 */
export function plan(mode) {
  const stage = STAGES[mode]
  const { centre: [cx, cy], radius: [rx, ry], gap, off, plate, order, k, nudge = {} } = stage
  const at = (angle, out = 0) => [cx + (rx + out) * cos(angle), cy + (ry + out) * sin(angle)]
  const N = 2000
  const length = [0]
  for (let i = 1; i <= N; i++) {
    const [a, b] = [at(PI / 2 + 2 * PI * (i - 1) / N), at(PI / 2 + 2 * PI * i / N)]
    length.push(length[i - 1] + hypot(a[0] - b[0], a[1] - b[1]))
  }
  const angle = share => {
    const want = (((share % 1) + 1) % 1) * length[N]
    let i = length.findIndex(v => v >= want)
    i = max(1, i)
    return PI / 2 + 2 * PI * (i - 1 + (want - length[i - 1]) / (length[i] - length[i - 1])) / N
  }
  const first = .5 - 4.5 * STEP
  const rest = (1 - 9 * STEP) / 4
  const share = new Map([...order.map((name, i) => [name, first + i * STEP]), ...LOOSE.map((name, i) => [name, .5 + 4.5 * STEP + (i + 1) * rest])])
  const people = {}
  const arms = {}
  for (const [name, s] of share) {
    const head = HEADS.has(name)
    const turn = angle(s)
    const [x, y] = at(turn, (head ? -off[0] : off[1]) + (nudge[name] ?? 0))
    people[name] = { x, y, w: head ? plate[0] : plate[1], head, turn }
    if (!order.includes(name)) continue
    const root = at(turn, gap)
    const reach = hypot(cx - root[0], cy - root[1])
    const way = [(cx - root[0]) / reach, (cy - root[1]) / reach]
    arms[name] = { root, way, long: hypot(x - root[0], y - root[1]) + people[name].w * .5 + 34 * k, tail: 104 * k }
  }
  let next = 0
  const spans = {}
  for (const [key, count] of GROUPS) {
    const [a, b] = [next, next + count - 1]
    next += count
    spans[key] = { from: first + (a - (a ? .5 : 1.05)) * STEP, to: first + (b + (b < 9 ? .5 : .6)) * STEP }
  }
  return { ...stage, mode, at, angle, length: length[N], people, arms, spans }
}

const plans = {}

export function layoutFor(width, height) {
  const mode = width / height < 1.12 ? 'tall' : width / height > 1.69 ? 'long' : 'wide'
  const p = plans[mode] ??= plan(mode)
  const u = min(width / p.size[0], height / p.size[1])
  const left = (width - p.size[0] * u) / 2
  const top = (height - p.size[1] * u) / 2
  const put = ([x, y]) => [left + x * u, top + y * u]
  const people = Object.fromEntries(Object.entries(p.people).map(([name, q]) => {
    const [x, y] = put([q.x, q.y])
    const w = q.w * u
    const r = w / sqrt(3)
    return [name, { x, y, w, r, head: q.head, turn: q.turn, box: [x - w / 2, y - r, x + w / 2, y + r] }]
  }))
  return { ...p, u, left, top, put, width, height, people, middle: put(p.centre) }
}
