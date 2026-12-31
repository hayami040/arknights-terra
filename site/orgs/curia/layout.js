// 每样东西摆在哪。横的一块舞台 1440×900，竖的一块 820×1180，整块等比缩放居中；像和人共用一个倍数，谁也不单独拉宽。
// 标题、按钮、档案页不跟着缩。数是照线框定的，见 docs/次级势力/教皇厅和公证所/线框/src/线框.html。

// 像的坐标照《众生行记》0:19.6 那一格（1920×824）：每片羽板的四个角
const WING = {
  11: [[666, 296], [688, 282], [792, 283], [712, 301]],
  9: [[603, 366], [636, 333], [834, 294], [662, 368]],
  7: [[711, 386], [737, 352], [790, 334], [745, 379]],
  5: [[717, 480], [737, 412], [836, 333], [750, 467]],
  3: [[765, 614], [759, 530], [803, 440], [805, 574]],
}
const centre = points => [0, 1].map(i => points.reduce((sum, p) => sum + p[i], 0) / 4)
/** 引线从像的哪一点出来 */
export const PARTS = { halo: { at: [960, 134] }, gunLeft: { at: [842, 409] }, gunRight: { at: [1078, 407] } }
for (const [key, points] of Object.entries(WING)) {
  const [x, y] = centre(points)
  PARTS[`plate${key}`] = { at: [x, y] }
  PARTS[`plate${Number(key) + 1}`] = { at: [1920 - x, y] }
}

/** 片子里给每件东西的编号，写在板上引线那一点的旁边。5、6 往下挪，免得被铳挡住 */
export const NUMBERS = [['13', 978, 124, 'halo']]
for (const [key, points] of Object.entries(WING)) {
  const [x, y] = centre(points)
  const [tx, ty] = [points[2][0] - x, points[2][1] - y]
  const [nx, ny] = key === '5' ? [x - 5, y + 23] : [x + tx / Math.hypot(tx, ty) * 17, y + ty / Math.hypot(tx, ty) * 17]
  NUMBERS.push([key, nx, ny, `plate${key}`], [String(Number(key) + 1), 1920 - nx, ny, `plate${Number(key) + 1}`])
}

/** 像的头连光环占的一块 [左上, 右下]，关系线从旁边绕 */
export const HEAD = [[902, 134], [1018, 264]]

const WIDE = {
  size: [1440, 900], figure: { x: 720, y: 190, scale: 1.02 },
  seats: {
    教宗: [720, 82, 'right'], 薇尔丽芙: [402, 132, 'left'], 蕾缪安: [258, 262, 'left'], 空构: [196, 400, 'left'], 阿摩斯: [258, 560, 'left'], 奥伦: [402, 710, 'left'],
    菲亚梅塔: [1038, 132, 'right'], 送葬人: [1182, 262, 'right'], 见行者: [1244, 400, 'right'], 隐现: [1182, 560, 'right'], 莫斯提马: [1038, 710, 'right'],
    信仰搅拌机: [632, 712, 'below'], 安多恩: [808, 712, 'below'], 吉亚洛夫妇: [1292, 690, 'right'], 贝托尼: [1292, 810, 'right'],
  },
}
const TALL = {
  size: [820, 1180], figure: { x: 410, y: 250, scale: .72 },
  seats: {
    教宗: [410, 120, 'right'], 薇尔丽芙: [150, 240, 'above'], 蕾缪安: [84, 392, 'below'], 空构: [84, 552, 'below'], 阿摩斯: [84, 712, 'below'], 奥伦: [172, 872, 'below'],
    菲亚梅塔: [670, 240, 'above'], 送葬人: [736, 392, 'below'], 见行者: [736, 572, 'below'], 隐现: [736, 732, 'below'], 莫斯提马: [648, 892, 'below'],
    信仰搅拌机: [326, 872, 'below'], 安多恩: [494, 872, 'below'], 吉亚洛夫妇: [590, 1050, 'below'], 贝托尼: [436, 1050, 'below'],
  },
}

export function layoutFor(width, height) {
  const tall = width / height < 1.1
  const stage = tall ? TALL : WIDE
  const u = Math.min(width / stage.size[0], height / stage.size[1])
  const [left, top] = [(width - stage.size[0] * u) / 2, (height - stage.size[1] * u) / 2]
  const place = ([x, y]) => [left + x * u, top + y * u]
  const { x, y, scale } = stage.figure
  const [fx, fy] = place([x, y])
  const k = scale * u                                             // 片子里一个像素，在窗口里多大
  const low = height < 800
  const narrow = width < 560                                      // 手机：旁边没有空地画东西
  const start = width < 1400 ? 292 : 336
  const read = 16 * Math.min(38, Math.max(26, Math.floor((width - start - 92) * .575 / 16)))          // 写字的一栏多宽：整数个字，剩下的留给他那件东西
  const from = low ? 100 : 108
  const page = narrow
    ? { who: { left: 20, top: 92, width: width - 40 }, list: { left: 20, top: 300, width: width - 40, height: height - 390 } }
    : tall
    ? { who: { left: 44, top: 112, width: 348 }, list: { left: 44, top: 324, width: width - 88, height: height - 324 - 92 } }
    : { who: { left: 44, top: from, width: start - 44 - 32 }, list: { left: start, top: from, width: read, height: height - from - 40 } }
  return {
    width, height, u, tall, low, narrow, page,
    name: Math.max(16 * u, 14), post: Math.max(12.5 * u, 12), radius: [Math.max(36 * u, 34), Math.max(41 * u, 39)],          // 头像不窄于 68，和莱茵首屏一样
    figure: { x: fx, y: fy, k },
    /** 像上的一点（片子坐标）在窗口里的位置 */
    point: ([px, py]) => [fx + (px - 960) * k, fy + (py - 142) * k],
    seats: Object.fromEntries(Object.entries(stage.seats).map(([name, [sx, sy, side]]) => { const [px, py] = place([sx, sy]); return [name, { x: px, y: py, side }] })),
  }
}

// 窄的地方有几件可以往右边出去一点，出去的那一截不要紧
const BLEED = { lemuen: .16, spuria: .10 }
/**
 * 他那件东西放哪、多大。text 是写字的那一栏占的 [左, 上, 右, 下]；picture 是整张图多大、东西本身占哪一块（四周还有辅助线）。
 * 横窗试字的右边和下面，竖窗试名字右边和字的下面，哪块能放得最大就放哪。返回整张图的 [左, 上, 宽, 高]
 */
export function fitThing({ width, height, tall, page }, text, thing, { size: [w, h], core: [l, t, r, b] }) {
  const [cw, ch] = [w * (r - l), h * (b - t)]
  const [gap, edge] = [tall ? 44 : 52, 40]                          // 辅助线比东西本身往外伸出去一截，横窗里也不许碰到字
  const floor = height - (tall ? 100 : edge)
  const spots = tall
    ? [[page.who.left + page.who.width + 28, 44, width - 32, page.list.top - 24], [44, text[3] + gap, width - 44, floor]]
    : [[text[2] + gap, edge, width - edge, floor], [page.list.left, text[3] + gap, width - edge, floor]]
  let best = null
  spots.forEach(([x0, y0, x1, y1], i) => {
    const spill = i || tall ? 0 : BLEED[thing] ?? 0
    const k = Math.min((x1 - x0 + (spill ? edge : 0)) / (cw * (1 - spill)), (y1 - y0) / ch, .86 * floor / ch)
    if (k > 0 && (!best || k > best.k * 1.02)) best = { k, x: spill ? x0 : (x0 + x1 - cw * k) / 2, y: y0 + (y1 - y0 - ch * k) * (i || tall ? .5 : .62) }
  })
  const { k, x, y } = best
  return [x - l * w * k, y - t * h * k, w * k, h * k].map(v => Math.round(v * 10) / 10)
}
