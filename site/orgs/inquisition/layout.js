// 每样东西摆在哪。横窗一套、竖窗一套，都先按“设计坐标”写（横窗 1440×900，竖窗 820×1180），再按窗口放大缩小。
// 坐标是灯的火焰所在。art/orgs/inquisition/hall.py 渲底图读的也是这一份（经 seats.mjs 写成 json），所以灯在图里和在这里是同一个地方。

export const HALLS = {
  wide: {
    w: 1440, h: 900,
    shot: [-200, -170, 1840, 1120],                      // 底图拍到的范围：左、上、宽、高。比画面多拍一圈，窗口再宽再方也有墙
    stairs: { at: 500, y: [195, 385, 575], slope: .12 }, // 三段楼梯：在 x = at 处高 y，往右每走 1 低 .12
    post: 985, ground: 800,
    seat: {
      圣徒卡门: ['stair', 430, 0], 斐戴拉: ['stair', 800, 1], 艾丽妮: ['stair', 400, 2],
      流明: ['chain', 1130, 325], 瓦列里奥: ['chain', 1345, 430], 德鲁莎: ['chain', 1240, 640],
      达里奥: ['floor', 260], 安纳斯塔西奥: ['floor', 570], 西尔弗: ['floor', 820],
    },
  },
  tall: {
    w: 820, h: 1180,
    shot: [-180, -220, 1180, 1500],
    stairs: { at: 260, y: [285, 500, 715], slope: .12 },
    post: 520, ground: 985,
    seat: {
      圣徒卡门: ['stair', 230, 0], 斐戴拉: ['stair', 400, 1], 艾丽妮: ['stair', 200, 2],
      德鲁莎: ['chain', 711, 250], 瓦列里奥: ['chain', 603, 420], 流明: ['chain', 660, 715],
      达里奥: ['floor', 150], 安纳斯塔西奥: ['floor', 400], 西尔弗: ['floor', 650],
    },
  },
}

/** 灯的火焰在哪（设计坐标） */
export function flameOf(hall, name) {
  const [kind, x, at] = hall.seat[name]
  if (kind === 'stair') return [x, hall.stairs.y[at] + hall.stairs.slope * (x - hall.stairs.at) - 14]
  return [x, kind === 'chain' ? at : hall.ground - 36]
}

/** 名字从哪开始：楼梯上的在楼梯底下，吊着的在灯底下，地上的在地面那一截 */
const wordsTop = (hall, name) => {
  const [kind, x, at] = hall.seat[name]
  if (kind === 'stair') return hall.stairs.y[at] + hall.stairs.slope * (x - hall.stairs.at) + 28
  return kind === 'chain' ? at + 42 : hall.ground + 12
}

// 档案：三种横窗各一套数，中间的窗口取最近的一套再微调；竖窗并成一页
const BOOKS = [
  { from: 1680, lamp: [.099, .48, 400], book: [340, 64, 80, 64], hex: 176, title: 34, read: 18, text: 17, small: 14, row: 54, gap: 10, pad: [60, 50, 40, 48], right: 32 },
  { from: 1360, lamp: [.093, .48, 310], book: [232, 44, 24, 44], hex: 150, title: 28, read: 16, text: 15, small: 12, row: 46, gap: 6, pad: [48, 34, 24, 32], right: 14 },
  { from: 0, lamp: [.080, .49, 230], book: [186, 24, 10, 24], hex: 112, title: 24, read: 16, text: 14, small: 12, row: 38, gap: 5, pad: [36, 26, 16, 22], right: 14 },
]

export function layoutFor(width, height) {
  const mode = width / height >= 1.25 ? 'wide' : 'tall'
  const hall = HALLS[mode]
  const k = mode === 'wide' ? Math.min(width / 1400, height / hall.h) : Math.min(width / hall.w, height / hall.h)
  const left = (width - hall.w * k) / 2
  const top = (height - hall.h * k) / 2
  const place = ([x, y]) => [left + x * k, top + y * k]
  const face = Math.max(68, 68 * k)                      // 两张脸不小于莱茵首屏的头像
  const type = { name: Math.max(15, 19 * k), role: Math.max(12, 13 * k) }
  const seats = {}
  for (const name of Object.keys(hall.seat)) {
    const [x, y] = place(flameOf(hall, name))
    seats[name] = { kind: hall.seat[name][0], x, y, top: top + wordsTop(hall, name) * k, lamp: [x - 24 * k, y - 52 * k, x + 24 * k, y + 34 * k] }
  }
  let file
  if (mode === 'wide') {
    const b = BOOKS.find(({ from }) => width >= from && height >= from * .56) ?? BOOKS.at(-1)
    const [l, t, r, d] = b.book
    file = { ...b, left: l, top: t, width: Math.min(width - l - r, 1640), height: Math.min(height - t - d, 1040), lamp: { x: width * b.lamp[0], y: height * b.lamp[1], tall: b.lamp[2] } }
    file.top = (height - file.height) / 2
  } else {
    const small = width < 560                               // 手机上书占满宽，页边收窄，一行才放得下二十来个字
    const w = Math.min(width - (small ? 12 : 48), 900)
    file = { hex: small ? 80 : 112, title: 26, read: 16, text: 15, small: small ? 12 : 13, row: small ? 44 : 46, gap: 8, pad: small ? [24, Math.round(w * .058) + 14, Math.round(w * .022) + 18, 24] : [32, 76, 58, 20], right: 0, left: (width - w) / 2, top: 168, width: w, height: height - 168 - (small ? 72 : 104), lamp: { x: (width + w) / 2 - 90, y: 100, tall: 168 } }
  }
  return { width, height, mode, hall, k, face, type, seats, file, shot: [left + hall.shot[0] * k, top + hall.shot[1] * k, hall.shot[2] * k, hall.shot[3] * k] }
}
