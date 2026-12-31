// 每样东西摆在哪。书页有自己的单位（见 plan.js），整本书等比放进窗口，不拉伸。

import { PLAN } from './plan.js'

const TALL_BELOW = 1.2                 // 窗口宽高比小于它，书就转成上下两页
const PHONE = 560                      // 比它还窄，半页纸放不下几行字，介绍另写在一张搭在书上的纸条上
const DRAWN = { 摩根: 430, 因陀罗: 458, 贝尔德: 500, 卡铎尔: 414 }      // 东西画在右页的四个人：画从哪一行开始（书页的单位，从图上量的），字到它上面为止

export function layoutFor(width, height) {
  const mode = width / height < TALL_BELOW ? 'tall' : 'wide'
  const plan = PLAN[mode]
  const tall = mode === 'tall'
  const w = Math.round(Math.min(width * (tall ? .89 : .848), height * (tall ? .881 : .85) / plan.h * plan.w) / 2) * 2      // 取整：翻页的贴图和网页才能一个像素对一个像素
  const u = w / plan.w
  const h = Math.round(plan.h * u / 2) * 2
  const x = Math.round((width - w) / 2)
  const y = Math.round(Math.min(height * (tall ? .034 : .042), (height - h) * .32))
  const seats = {}
  const cover = ([x0, y0, x1, y1]) => ({ x: x + x0 * u, y: y + y0 * u, w: (x1 - x0) * u, h: (y1 - y0) * u })      // 书页的单位换成窗口上的框
  for (const [name, s] of Object.entries(plan.seats)) {
    const half = plan.hex * u / 2                // 连纸边一起算
    const high = half * 1.1547
    seats[name] = { x: x + s.x * u, y: y + s.y * u, half, tall: high, top: y + s.y * u - high, name: Math.round(y + s.name * u), stand: s.stand }
  }
  const listWide = tall ? w - 64 * u : w * .5 - Math.max(24, 38 * u) * 2
  const folded = listWide < 500                 // 右页窄，一条写成两行：名字和国名一行，句子一行
  const phone = tall && width < PHONE
  const top = tall ? h * .5 + 26 * u : 34 * u
  return {
    folded, phone,
    mode, tall, u, width, height, seats,
    page: { x, y, w, h },
    tilt: plan.tilt,
    dense: plan.dense / u,                       // 窗口上一个像素，在图上是几个
    room: cover(plan.room),
    bits: cover(plan.bits),
    people: cover(plan.people),
    paper: cover(plan.page),
    sky: cover(plan.sky),
    beam: { x: x + w / 2, y: y + ((plan.beam[0] + plan.beam[1]) / 2 + plan.thick / 2) * u, thick: plan.thick * u },      // 梁的正中间：开场时真的钢梁和它叠在同一处
    nameSize: Math.max(u < .6 ? 12 : 15, plan.name * u),
    nameLine: Math.max(u < .6 ? 12 : 15, plan.name * u) * 1.3,
    title: { x: x + (tall ? 134 : 168) * u, y: y + (tall ? 26 : 34) * u, size: Math.max(22, (tall ? 28 : 32) * u) },
    // 档案：先看的那半页是大照片和他是谁，后面那半页写他的关系。照片连着纸一起渲好了，这里只排字
    who: tall ? { x: x + (plan.big.x + plan.big.hex / 2 + 28) * u, y: y + (plan.big.y - plan.big.hex * .5) * u, w: 300 * u } : { x: x + (plan.big.x - plan.big.hex / 2 + 8) * u, y: y + (plan.big.y + plan.big.hex * .5774 + 20) * u, w: 278 * u },
    list: phone ? { x: 16, y: Math.round(y + h * .5 + 8), w: width - 32, h: Math.round(height - 72 - y - h * .5 - 8) } : tall ? { x: x + 32 * u, y: y + top, w: w - 64 * u, h: h * .5 - 62 * u } : { x: x + w * .5 + Math.max(24, 38 * u), y: y + top, w: w * .5 - Math.max(24, 38 * u) * 2, h: h - 72 * u },
    /** 某个人那一页，字最多写到多高：右页下半画着东西的，写到画的上面就停，多的在里面滚 */
    roomFor: name => (tall || !DRAWN[name] ? null : (DRAWN[name] - 10) * u - top),
    floor: y + h - 34 * u,                       // 左页的字最低写到哪
    row: folded ? 56 : Math.max(34, 36 * u),
    text: Math.max(14, Math.min(18, 15 * u)),
    small: Math.max(14, Math.round(14 * u)),
    read: phone ? 16 : tall ? Math.max(15, Math.min(18, Math.floor(listWide / 38))) : Math.max(15, Math.round(16 * u)),      // 正文的字号取整数，一行才排得满
  }
}

/** 从 from 头顶画到 to 头顶的一道弧，去的人越远弧越高，绕开中间的人和左上角的字。返回 { curve, hits }，hits 是没绕开的 */
export function arcOver(layout, from, to, order, count) {
  const { seats, u, page } = layout
  const [a, b] = [seats[from], seats[to]]
  const side = Math.sign(b.x - a.x)
  const roof = (seat, x) => seat.top + Math.abs(x - seat.x) * .577 + 3 * u
  const start = [a.x + side * a.half * (-.12 + (order + .5) / Math.max(3, count)), 0]                  // 从头顶正中往外一条条排开，不挤在一点上
  const end = [b.x - side * b.half * .2, 0]
  start[1] = roof(a, start[0])
  end[1] = roof(b, end[0])
  const far = Math.abs(end[0] - start[0])
  const title = { right: layout.title.x + layout.title.size * 5.2, bottom: layout.title.y + layout.title.size * 1.4 }
  let best = null
  for (let rise = far * (layout.tall ? .5 : .24) + (a.stand !== b.stand && far < a.half * 3.4 ? -14 : 12) * u; rise < page.h; rise += 5 * u) {
    const middle = [start[0] + (end[0] - start[0]) * .4, Math.min(start[1], end[1]) - rise * 1.5]          // 偏向出发的这头：几条线一离开头顶就分得开
    const curve = [start, middle, end]
    let hits = 0
    let high = Infinity
    for (let i = 0; i <= 60; i += 1) {
      const t = i / 60
      const s = 1 - t
      const x = s * s * start[0] + 2 * s * t * middle[0] + t * t * end[0]
      const y = s * s * start[1] + 2 * s * t * middle[1] + t * t * end[1]
      high = Math.min(high, y)
      for (const name in seats) if (name !== from && name !== to && Math.hypot(x - seats[name].x, y - seats[name].y) < seats[name].half * 1.14 + 6 * u) hits += 1
      if (x < title.right && y < title.bottom) hits += 1
    }
    if (high < page.y + 8 * u && best) break
    if (!best || hits < best.hits) best = { curve, hits }
    if (!hits) break
  }
  return best
}
