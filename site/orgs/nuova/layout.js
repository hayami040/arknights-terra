// 城的图怎么摆进窗口、牌子和字落在哪、档案的纸多大。位置都从渲染写出来的 town.js 里取，这里只换算，没有手填的坐标。

import { TOWN } from './town.js'

/** “卡尔（威尼斯家族）”显示成“卡尔” */
export const shortOf = name => name.replace(/（.*/, '')

/** 横窗用一座城，竖窗用另一座重排过的。图比定稿的那一框四周多一圈：先保证那一框完整，多的一圈拿来填满别的比例 */
export function layoutFor(width, height, names) {
  const tall = height > width * 1.1
  const town = TOWN[tall ? 'tall' : 'wide']
  const [w, h] = town.size
  const scale = Math.min(width, height * w / h) * town.over / w
  const [left, top] = [(width - w * scale) / 2, (height - h * scale) / 2]
  const at = ([x, y]) => [left + x * w * scale, top + y * h * scale]
  const unit = scale * 2                                     // 1440×900 时是 1
  const seats = Object.fromEntries(names.map(name => {
    const [x, y, r] = town.seats[shortOf(name)]
    const [px, py] = at([x, y])
    return [name, { x: px, y: py, r: r * w * scale * .965 }]
  }))
  const places = Object.fromEntries(Object.entries(town.names).map(([name, spot]) => [name, at(spot)]))
  if (!tall) places['新沃尔西尼法院'] = at([.33382, .43790])          // 法院门口那块空地偏西一点，定稿时挪过
  const lights = Object.fromEntries(Object.entries(town.lights).map(([key, [x, y, lw, lh]]) => [key, [...at([x, y]), lw * w * scale, lh * h * scale]]))
  return {
    width, height, tall, scale, left, top, unit, seats, places, lights,
    picture: [w * scale, h * scale],
    signs: { ...town.signs, cell: town.signs.cell.map(v => v * scale), top: town.signs.top * scale },
    text: Math.min(20, Math.max(13, 15 * unit)),
    title: Math.min(21, Math.max(13, 16 * unit)),
  }
}

/** 撕开以后上下各留多宽的照片（左边、右边），和文件那张纸占哪儿。纸的上下边都压在照片底下，inset 是字要从纸边让开多少才不被撕口压住 */
export function fileBox({ width, height, tall }) {
  const low = !tall && height < 800
  const strip = tall ? [98, 112] : low ? [58, 70] : [78, 94]
  const tight = !tall && width < 1200                        // 窄的横窗：法庭少露一点，纸宽一点，单子里的话才不用折三行
  const phone = tall && width < 600                         // 照片旁边放不下基础档案，挪到单子最上面；纸占满宽
  const text = (tall ? width >= 800 : width >= 1800 && height >= 1000) ? 18 : 16
  const side = low ? [12, 28] : [20, 34]                     // 右边那一栏左右各空多少
  const left = tall ? (phone ? 12 : 36) : tight ? 176 : Math.max(low ? 262 : 312, (width - 1180) / 2)
  const most = tall ? width - left * 2 : Math.min(width - left - (tight ? 40 : 104), 1180)
  // 正文一行最多 38 个字，纸的宽跟着这一栏走，右边不空出一块
  const who = tall ? 0 : Math.max(low ? 262 : 322, most * .31)
  const wide = tall ? most : Math.min(most, Math.ceil(who) + 38 * text + side[0] + side[1])
  return { strip, left, width: wide, who, side, text, phone, top: strip[0] - 8, height: height - 2 * strip[0] + 16, inset: strip[1] - strip[0] + 38 }
}
