// 每样东西摆在哪。宽窗口按 1440×900 排，竖窗按 820×1180 排，整组等比缩放、居中；纸、房间、楼影铺满窗口。
// 位置由 docs/次级势力/乌萨斯学生自治团/线框/src/排位置.mjs 算出来：直线不从别人身上过。

import { FIRE } from './fire.js'

const WIDE = {
  size: [1440, 900], paper: [132, 166], hex: 118, room: { top: 38, bottom: 700, side: 44 },
  picture: { file: 'room-wide', x: -380, y: 20, width: 2200, height: 720 }, light: [504, 504],          // 炉火照到墙上的那盏光在画面上的位置，影子都背着它走
  seats: { 凛冬: [722, 476], 真理: [312, 472], 早露: [507, 160], 古米: [511, 373], 烈夏: [718, 262], 苦艾: [917, 161], 薇卡: [138, 282], 丹尼尔: [1302, 477] },
}
const TALL = {
  size: [820, 1180], paper: [124, 158], hex: 112, room: { top: 38, bottom: 948, side: 22 },
  picture: { file: 'room-tall', x: -30, y: 20, width: 880, height: 960 }, light: [362, 738],
  seats: { 凛冬: [476, 521], 真理: [128, 497], 早露: [308, 180], 古米: [302, 411], 烈夏: [498, 322], 苦艾: [716, 256], 薇卡: [104, 312], 丹尼尔: [651, 570] },
}
const MOST_ROOM = 2140                     // 房间那张图画到多宽；再宽的窗口，房间就不再加宽

export function layOut(width, height) {
  const tall = width < height
  const plan = tall ? TALL : WIDE
  const u = Math.min(width / plan.size[0], height / plan.size[1])
  const X = x => (width - plan.size[0] * u) / 2 + x * u
  const Y = y => (height - plan.size[1] * u) / 2 + y * u
  const [paperWidth, paperHeight] = plan.paper.map(v => v * u)
  const roomWidth = Math.min(width - plan.room.side * 2 * u, (tall ? 850 : MOST_ROOM) * u)
  const { picture } = plan
  return {
    width, height, tall, u, X, Y,
    seats: new Map(Object.entries(plan.seats).map(([name, [x, y]]) => [name, [X(x), Y(y)]])),
    paperWidth, paperHeight, hex: plan.hex * u,
    room: [(width - roomWidth) / 2, Y(plan.room.top), (width + roomWidth) / 2, Y(plan.room.bottom)],
    picture: { file: picture.file, box: [X(picture.x), Y(picture.y), picture.width * u, picture.height * u] },
    light: [X(plan.light[0]), Y(plan.light[1])],
    fire: { cell: FIRE[tall ? 'tall' : 'wide'].cell, box: FIRE[tall ? 'tall' : 'wide'].box.map((v, i) => i % 2 ? Y(v) : X(v)) },
    city: { width: 2200 * u, height: 200 * u * (tall ? .84 : 1), left: X(tall ? -390 : -380) },
    title: tall ? { left: X(404), top: Y(974) } : { right: (width - roomWidth) / 2 + 14 * u, top: Y(724) },
  }
}

/**
 * 档案两张纸各多大、摆在哪。右边那张的宽跟着正文走，一行最多 38 个字；两张的高都是字有多高就多高，长的到顶，在纸里滚。
 * who 是左边（竖窗在上面）的字有多高，want 是右边的字一共多高：先不写量一次，再写进来
 */
export function fileOut({ width, height, tall, u, Y }, { who = 0, want = 0 } = {}) {
  const phone = tall && width < 600                     // 头像旁边放不下基础档案，挪到右边那张纸的最上面
  const text = Math.max(16, Math.round(16 * u))         // 带小数会让一行少排一个字
  const row = phone ? 0 : Math.max(36, 36 * u)
  const pad = Math.max(24, 30 * u)
  const side = phone ? 20 : Math.max(28, 46 * u)
  const edge = phone ? 8 : tall ? 24 * u : 40 * u
  const between = 18 * u
  const most = width - edge * 2 - side * 2 - (tall ? 0 : 330 * u + between)
  const column = Math.min(38, Math.floor(most / text)) * text
  const paper = column + side * 2
  const card = tall ? [paper, Math.max(150 * u + 24, who + 44 * u)] : [330 * u, Math.max(400 * u, 250 * u + who + 30 * u)]
  const left = (width - (tall ? paper : card[0] + between + paper)) / 2
  const highest = tall ? Math.max(12, Math.min(30 * u, height * .04)) : 36 * u
  const top0 = tall ? highest + card[1] + between : highest
  const lowest = tall ? height - Math.max(16, 22 * u) - 52 : height - highest          // 竖窗底下要留给两个退回按钮
  const high = Math.min(want + pad * 2, lowest - top0)
  const top = tall ? highest : Math.max(high, card[1]) > 600 * u ? Math.max(highest, (height - Math.max(high, card[1])) / 2) : Y(150)
  return {
    phone, text, row, pad, side,
    card: { left, top, width: card[0], height: card[1] },
    sheet: { left: tall ? left : left + card[0] + between, top: tall ? top0 : top, width: paper, height: high },
    hex: tall ? { x: left + 96 * u, y: top + card[1] / 2, size: 150 * u } : { x: left + 28 * u + 103 * u * .866, y: top + 131 * u, size: 206 * u },
  }
}
