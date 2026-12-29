// 每样东西摆在哪。宽窗口按 1440×900 摆，竖窗按 820×1180 摆，再整组缩放、居中。红缆也在这两张底稿上绕一次，跟着缩放，窗口再怎么变走法都一样。
// 底图和牌子是同一个镜头里拍的（art/orgs/blacksteel/plan.json），改了站位要重拍：地上的倒影、牌子上的光都跟着位置走。

import { pointOn, route } from '../../js/wires.js'

// 圆心横、纵，头像多宽。站位照《大地巡旅》6_020 那六块六边形：左 1、上下 2、上下 2、右 1，中间空处放杏仁和杰西卡
const WIDE = { size: [1440, 900], canvas: [2100, 1100], at: { 香草: [352, 430, 104], 芙兰卡: [610, 250, 124], 雷蛇: [446, 656, 128], 杏仁: [770, 470, 108], 杰西卡: [972, 440, 148], 克里夫: [1150, 240, 124], '卡尔（黑钢）': [1244, 660, 104], 寻澜: [1338, 420, 104] } }
const TALL = { size: [820, 1180], canvas: [1000, 1500], at: { 香草: [330, 180, 96], 芙兰卡: [160, 340, 112], 雷蛇: [660, 340, 112], 杏仁: [420, 446, 96], 杰西卡: [490, 686, 128], 克里夫: [580, 920, 112], '卡尔（黑钢）': [250, 880, 96], 寻澜: [740, 985, 96] } }

export const HALF = .64                // 钢牌半宽、半高（到尖），按头像宽算
export const POINT = .739
const NAME = 58                        // 名字那两行：半宽、高（底稿像素）
const NAME_HIGH = 44

const plateBox = ([x, y, s]) => [x - s * HALF, y - s * POINT, x + s * HALF, y + s * POINT]
const nameBox = ([x, y, s]) => [x - NAME, y + s * POINT + 2, x + NAME, y + s * POINT + 2 + NAME_HIGH]

/** 缆从牌子的边上出来：从这一头往外走，第一次走出六边形是第几成。牌子盖在缆上面，往里收一点，焊耳才贴着边 */
const leaves = (curve, [x, y, s], back) => {
  const R = s * (POINT - .022)
  for (let i = 0; i <= 400; i += 1) {
    const t = back ? 1 - i / 400 : i / 400
    const [p, q] = pointOn(curve, t), dx = Math.abs(p - x), dy = Math.abs(q - y)
    if (dx > R * .866 || dy + dx * .57735 > R) return t
  }
  return back ? 0 : 1
}

/** 缆是有分量的，只往下坠：从差不多绷直的试起，压到谁的牌或名字就再松一点。怎么松都躲不开，才让共用的绕线去绕 */
const hang = (a, z, blocks, options) => {
  const long = Math.hypot(z[0] - a[0], z[1] - a[1])
  const hitsOf = curve => blocks.filter(({ box: [left, top, right, bottom] }) => Array.from({ length: 60 }, (_, i) => pointOn(curve, (i + 1) / 61)).some(([x, y]) => x > left - 8 && x < right + 8 && y > top - 8 && y < bottom + 8)).length
  for (let sag = .045; sag < .62; sag += .015) {
    const curve = [a, [(a[0] + z[0]) / 2, (a[1] + z[1]) / 2 + long * sag * 2], z]
    if (!hitsOf(curve)) return { curve, hits: 0 }
  }
  return route(a, z, options)
}

/** 在底稿上绕线：躲开别人的牌和名字 */
const drawn = (sheet, ties) => {
  const { at, size: [width, height] } = sheet
  const names = Object.keys(at)
  const words = names.map(name => ({ name, box: nameBox(at[name]), cost: 2 }))
  const done = []
  return new Map(ties.map(tie => {
    const others = names.filter(name => name !== tie.a && name !== tie.b).map(name => ({ box: plateBox(at[name]), cost: 3 }))
    const blocks = [...others, ...words]
    const { curve, hits } = hang(at[tie.a].slice(0, 2), at[tie.b].slice(0, 2), blocks, { blocks, view: [20, 44, width - 20, height - 80], others: done, straight: .55 })
    done.push(curve)
    return [`${tie.a}|${tie.b}`, { curve, hits, from: leaves(curve, at[tie.a], false), to: leaves(curve, at[tie.b], true) }]
  }))
}

const kept = new Map()
export function layoutOf(width, height, ties) {
  const tall = width < height
  const sheet = tall ? TALL : WIDE
  if (!kept.has(sheet)) kept.set(sheet, drawn(sheet, ties))
  const u = Math.min(width / sheet.size[0], height / sheet.size[1])
  const [left, top] = [(width - sheet.size[0] * u) / 2, (height - sheet.size[1] * u) / 2]
  const place = ([x, y]) => [x * u + left, y * u + top]
  // 底图比底稿大一圈，和牌子用同一个缩放；窗口再扁、再方，露出来的就是多画的那一圈。还不够才整张放大
  const [wide, high] = sheet.canvas
  const cover = Math.max(u, width / wide, height / high)
  return {
    tall, u,
    room: [(width - wide * cover) / 2, (height - high * cover) / 2, wide * cover, high * cover],
    at: new Map(Object.entries(sheet.at).map(([name, spot]) => [name, [...place(spot), spot[2] * u]])),
    bonds: new Map([...kept.get(sheet)].map(([key, bond]) => [key, { ...bond, curve: bond.curve.map(place) }])),
  }
}
