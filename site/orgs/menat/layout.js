// 每样东西摆在哪。大厅是渲好的图，人、名字、组名的位置和渲图用的是同一份数（seats.js，脚本写的），这里只管窗口怎么套上去、线怎么绕。
// 宽窗口的设计稿是 1440×900，竖窄窗是 820×1180；窗口更大就等比放大，多出来的地方由图自己往外接。

import { route } from '../../js/wires.js'
import { EYE, FOCUS, SEATS } from './seats.js'

const clamp = (v, low, high) => Math.min(high, Math.max(low, v))

export function layoutFor(width, height) {
  const mode = width / height < 1.12 ? 'tall' : 'wide'
  const plan = SEATS[mode]
  const [w, h] = plan.size
  const [left, top, right, bottom] = plan.pad
  // 图不够宽、不够高时宁可放大一点，不露边
  const u = Math.max(Math.min(width / w, height / h), width / (w + left + right), height / (h + top + bottom))
  const x0 = (width - w * u) / 2
  const y0 = clamp((height - h * u) / 2, height - (h + bottom) * u, top * u)
  const place = (x, y) => [x0 + x * u, y0 + y * u]
  const [big, small, title] = plan.font
  const people = Object.fromEntries(Object.entries(plan.people).map(([name, seat]) => {
    const [x, y] = place(seat.at[0], seat.at[1])
    const label = place(...seat.name)
    const r = seat.at[2] * u
    const font = Math.max(12, (seat.big ? big : small) * u)
    const lift = seat.past ? 0 : clamp(label[1] - (y + r * 1.1) - font * .62, 0, font * .58)      // 点中以后名字往上让一点，给“导览页”腾地方；不碰到玻璃座
    return [name, { x, y, r, name: label, font, lift, big: seat.big, past: Boolean(seat.past), depth: seat.depth }]
  }))
  const groups = plan.groups.map(({ id, at }) => ({ id, at: place(...at), font: Math.max(12, title * u) }))
  const { crystal, name, posts, bar, paper, most } = plan.file
  const booth = {
    crystal: [...place(crystal[0], crystal[1]), crystal[2] * u], name: place(...name),
    paper: [x0 + paper[0] * u, y0 + (bar + 12) * u, (paper[1] - paper[0]) * u], most: mode === 'tall' ? height - (width <= 640 ? 64 : 116) : Math.min(y0 + most * u, height - 16), posts: posts.map(x => x0 + x * u),
  }
  return { mode, u, s: clamp(mode === 'tall' ? Math.max(u, .95) : u, .86, 1.45), width, height, x0, y0, plan, people, groups, booth, era: { at: place(...plan.era), font: Math.max(12, title * u) }, tip: place(...plan.tip) }
}

export const hexBox = ({ x, y, r }) => [x - r * .87, y - r, x + r * .87, y + r]
export function nameBox({ people }, name) {
  const { name: [x, y], font } = people[name]
  const half = name.length * font / 2 + 2
  return [x - half, y - font * .68, x + half, y + font * .68]
}

/** 这个人的线各怎么绕：绕开别人的水晶、所有的名字、组名和标题。extra 是另外要绕开的框 */
export function bondsOf(layout, ties, person, extra = []) {
  const { people, width, height } = layout
  const mine = ties.filter(tie => tie.a === person || tie.b === person)
  const near = new Set(mine.flatMap(tie => [tie.a, tie.b]))
  const spot = name => { const { x, y, r } = people[name]; return { at: [x, y], box: [x, y, r * .98] } }
  const own = spot(person)
  const done = []
  return [...mine].sort((a, b) => a.strength - b.strength).map(tie => {
    const other = tie.a === person ? tie.b : tie.a
    const blocks = [
      ...Object.entries(people).filter(([name]) => name !== person && name !== other).flatMap(([name, { x, y, r }]) => [{ box: [x, y, r + 4], cost: near.has(name) ? 3 : 2.5 }, { box: nameBox(layout, name), cost: 2 }]),
      ...[person, other].map(name => ({ box: nameBox(layout, name), cost: 2 })),
      { box: [layout.era.at[0] - layout.era.font * 1.7, layout.era.at[1] - 12, layout.era.at[0] + layout.era.font * 1.7, layout.era.at[1] + 12], cost: .8 },
      ...extra.map(box => ({ box, cost: 1 })),
      ...(people[person].past ? [{ box: (([l, , r, b], f) => [l, b, r, b + f * 1.1])(nameBox(layout, person), people[person].font), cost: 1.5 }] : []),      // 古人名字底下还有一行“导览页”
    ]
    const target = spot(other)
    const { curve, hits } = route(own.at, target.at, { blocks, view: [16, 16, width - 16, height - 16], others: done, ends: [own.box, target.box] })
    done.push(curve)
    return { tie, curve, hits, boxes: [own.box, target.box] }
  })
}

/** 线在空中的一点，落在地上的倒影在哪。t 是走到几成，两头离镜头的远近不一样 */
export function mirrored(layout, [x, y], t, from, to) {
  const { u, y0, plan } = layout
  const depth = 1 / ((1 - t) / from.depth + t / to.depth)
  const high = EYE - ((y - y0) / u - plan.horizon) * depth / FOCUS
  return [x, y0 + (plan.horizon + (EYE + high) * FOCUS / depth) * u]
}
