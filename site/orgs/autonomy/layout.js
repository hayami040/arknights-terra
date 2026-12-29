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

/** 档案两张纸各多大、摆在哪。rows 是 [自己人几行, 外面的人几行] */
export function fileOut({ width, height, tall, u, X, Y }, [near, far]) {
  const row = Math.max(26, 31 * u)
  const gap = near && far ? 20 * u : 0
  const pad = 22 * u
  const left = X(tall ? 24 : 48)
  const card = tall ? [772 * u, 196 * u] : [330 * u, 448 * u]
  const start = tall ? left : left + card[0] + 18 * u
  const most = (tall ? 864 : 828) * u
  const wide = tall ? 772 * u : Math.max(996 * u, Math.min(width - X(0) - 48 * u - start, 1100 * u))
  const sheet = [near + far > 6 ? wide : Math.min(wide, 760 * u), Math.min((near + far) * row + gap + pad * 2, most)]
  const top = tall ? Y(30) : sheet[1] > 600 * u ? (height - sheet[1]) / 2 : Y(150)
  return {
    row, gap, pad,
    card: { left, top, width: card[0], height: card[1] },
    sheet: { left: start, top: tall ? top + card[1] + 18 * u : top, width: sheet[0], height: sheet[1] },
    hex: tall ? { x: left + 96 * u, y: top + card[1] / 2, size: 150 * u } : { x: left + 28 * u + 103 * u * .866, y: top + 131 * u, size: 206 * u },
  }
}
