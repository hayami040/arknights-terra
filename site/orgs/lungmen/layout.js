// 每样东西摆在哪。横窗的设计稿是 1440×900，竖窗是 820×1180；返回的都是页面像素。
// 街的底图把灭点钉在 vp 上等比放大到铺满；人和牌子按自己的比例放大，贴左、贴右或居中。底图上没有画人和牌子的底座，所以怎么放大都不会错开。

import { mix } from '../../js/motion.js'

const WIDE = {
  size: [1440, 900], vp: [.5, .5], slope: .585, hex: 49, head: 55,
  people: {
    魏彦吾: ['c', -90, 300], 文月: ['c', 90, 300],
    诗怀雅: ['l', 292, 116], 星熊: ['l', 292, 264], 九: ['l', 406, 352], 陈: ['c', -208, 434],
    可颂: ['l', 104, 566], 空: ['l', 234, 566], 大帝: ['l', 366, 570], 能天使: ['l', 168, 710], 德克萨斯: ['l', 300, 710],
    老鲤: ['r', 338, 276], 吽: ['r', 212, 276], 阿: ['r', 86, 276], 槐琥: ['r', 212, 416],
    孑: ['c', 96, 536], 林: ['c', 40, 724], 林舸瑞: ['c', 164, 724], 董阿伯: ['c', 288, 724], 张文浩: ['c', 412, 724],
  },
  signs: { gov: ['c', -150, 28, 300, 188], lgd: ['l', 88, 48, 100, 236], pl: ['l', 64, 420, 292, 70], lee: ['r', 372, 44, 318, 146], slum: ['c', 236, 556, 300, 78] },
}
const TALL = {
  size: [820, 1180], vp: [.5, .46], slope: 1.36, hex: 46, head: 51,
  people: {
    魏彦吾: ['c', -70, 270], 文月: ['c', 70, 270],
    诗怀雅: ['l', 178, 104], 星熊: ['l', 178, 246], 九: ['l', 178, 416], 陈: ['c', -110, 470],
    可颂: ['l', 66, 738], 空: ['l', 178, 738], 大帝: ['l', 290, 742], 能天使: ['l', 122, 880], 德克萨斯: ['l', 234, 880],
    老鲤: ['r', 180, 236], 吽: ['r', 66, 236], 阿: ['r', 66, 376], 槐琥: ['r', 180, 376],
    孑: ['c', 40, 636], 林: ['r', 380, 812], 林舸瑞: ['r', 264, 812], 董阿伯: ['r', 322, 952], 张文浩: ['r', 206, 952],
  },
  signs: { gov: ['c', -110, 24, 220, 158], lgd: ['l', 34, 44, 76, 190], pl: ['l', 26, 594, 252, 62], lee: ['r', 264, 40, 244, 112], slum: ['r', 262, 656, 240, 66] },
}
const POSTED = new Set(['孑', '林', '林舸瑞', '董阿伯', '张文浩'])       // 站在路上、下面有立杆的；陈和九也是，竖窗里九贴墙

/** people 是数据里的人（要用 head、was）；返回每个人的圆心和半径、名字占的框、立杆落脚的地方 */
export function layoutFor(width, height, people) {
  const tall = width / height < 1.05
  const plan = tall ? TALL : WIDE
  const [bw, bh] = plan.size
  const u = Math.min(width / bw, height / bh)
  const cover = Math.max(width / bw, height / bh)
  const vp = [width * plan.vp[0], height * plan.vp[1]]
  const across = (side, x) => (side === 'l' ? x * u : side === 'r' ? width - x * u : width / 2 + x * u)
  const down = y => y * height / bh
  const font = Math.max(13, 15 * u)
  const small = Math.max(12, 12 * u)
  const kerb = x => vp[1] + Math.abs(x - vp[0]) * plan.slope
  const spots = {}
  for (const { name, head, was } of people) {
    const [side, x, y] = plan.people[name]
    const spot = { x: across(side, x), y: down(y), r: (head ? plan.head : plan.hex) * u }
    const half = Math.max([...name].length * font, was ? [...was].length * small : 0) / 2 + 2
    spot.face = [spot.x - spot.r * .866, spot.y - spot.r, spot.x + spot.r * .866, spot.y + spot.r]
    spot.label = [spot.x - half, spot.y + spot.r + 2 * u, spot.x + half, spot.y + spot.r + 4 * u + font * 1.4 + (was ? small * 1.4 : 0)]
    if (POSTED.has(name) || name === '陈' || (name === '九' && !tall)) spot.foot = Math.max(spot.label[3] + 32 * u, (name === '陈' && tall ? mix(vp[1], kerb(spot.x), .8) : kerb(spot.x)) + 6 * cover)          // 竖窗里陈站在人行道上，杆子不插到大帝头像后面
    spots[name] = spot
  }
  const signs = Object.fromEntries(Object.entries(plan.signs).map(([key, [side, x, y, w, h]]) => {
    const [left, top] = [across(side, x), down(y)]
    // 这块牌在底图上原来的位置，投到现在的窗口里横着差多少：它照在街上的光跟着挪
    const home = vp[0] + ((side === 'l' ? x : side === 'r' ? bw - x : bw / 2 + x) + w / 2 - bw * plan.vp[0]) * cover
    return [key, { left, top, k: u, box: [left, top, left + w * u, top + h * u], shift: left + w * u / 2 - home }]
  }))
  return { tall, u, cover, width, height, vp, base: plan.size, origin: [bw * plan.vp[0], bh * plan.vp[1]], font, small, spots, signs }
}

/**
 * 铺子多大。正文一行最多 38 个字，铺子的宽跟着这一栏走；facts 是左边基础档案有几行，want 是玻璃板里的字一共多高（先不写量一次，再写进来）：
 * 字少的收矮，字多的到顶，在板里滚
 */
export function shopFor({ width, height, u, tall }, { facts = 0, want = 0 } = {}) {
  const phone = tall && width < 600                     // 头像旁边放不下基础档案，挪到板里最上面
  const text = Math.max(16, 16 * u)
  const font = Math.max(14, 14 * u)
  const row = tall ? 40 : Math.max(36, 36 * u)
  const who = tall ? 0 : 230 * Math.max(.9, u)
  const gap = 18
  const sides = tall ? (phone ? 16 : 32) : who + 60     // 板以外横着占多少
  const full = Math.min(width - (phone ? 32 : 80), 1240 * Math.max(1, u))
  const least = phone ? 16 : 40 * Math.max(.8, u)       // 板里左右至少留多少
  const column = Math.min(38, Math.floor((full - sides - least * 2) / text)) * text
  const w = tall ? full : sides + column + least * 2
  const pad = Math.floor((w - sides - column) / 2 - .5)      // 留一点余量，差零点几像素一行就会少一个字
  const front = Math.max(60, 84 * u)
  const roll = 40 * Math.max(.8, u)
  const step = 14 * u
  const counter = tall ? 0 : 64 * u
  const face = tall ? 62 : 102 * u
  const intro = tall ? 170 : 0
  const bottom = height - 84
  // 左边一列从上到下：一句话介绍（最多三行）、基础档案、头像，矮了会叠上
  const low = tall ? 120 : face * 2 + Math.max(14, 16 * u) * 1.6 * 3 + (facts ? 20 + facts * font * 1.75 : 0) + 44 * u - counter
  const room = bottom - step - counter - (tall ? 28 : height * .04) - front - roll - intro - gap * 2
  const board = Math.min(room, Math.max(want, low))
  const h = front + roll + gap * 2 + intro + board + counter + step
  return { left: (width - w) / 2, top: bottom - h, width: w, height: h, front, roll, step, counter, face, intro, board, who, gap, column, pad, row, font, text, tall, phone }
}
