// 每样东西摆在哪。设计稿 1440×900 一套、竖窗 820×1180 一套；窗口更大就等比放大，多出来的宽度把照片推开。
// 照 PV 0:44.6：桌面立在后面，公路贴着窗口下沿，车往右下那张南境的照片里开。返回的都是页面像素。

export const PRINTS = ['town', 'valley', 'road', 'sand', 'city', 'south']        // 从北到南，也是开场贴上去的次序

const WIDE = {
  size: [1440, 900],
  prints: { town: [212, 256, 336, 244, -3.5], valley: [262, 556, 274, 204, 2.5], road: [676, 308, 520, 366, 1.2], sand: [874, 592, 256, 188, -2.5], city: [1186, 250, 404, 292, 2.5], south: [1284, 576, 350, 240, -2] },
  edge: [[-40, 800], [300, 772], [760, 722], [1080, 694], [1200, 690], [1480, 712]],
  bundle: [552, 622, 232, -5], jeep: [1112, 826, 236], brand: [48, 40, 184],
}
const TALL = {
  size: [820, 1180],
  prints: { town: [204, 226, 340, 246, -3], valley: [642, 232, 276, 204, 3], road: [410, 540, 520, 366, -1.2], sand: [158, 836, 256, 188, -2.5], city: [528, 850, 404, 292, 2.5], south: [676, 1090, 300, 206, -3] },
  edge: [[-40, 1096], [260, 1084], [560, 1070], [860, 1082]],
  bundle: [150, 1006, 186, -5], jeep: [470, 1172, 190], brand: [32, 28, 168],
}
// 人贴在哪张照片上、离照片中心多远、多大（六边形的外接圆半径）
const SEATS = {
  珊比: ['road', -172, 48, 52], 安洁莉娜: ['road', -58, 8, 52], 嘉辛塔: ['road', 62, 48, 52], 时隙: ['road', 174, 8, 52],
  伊娜拉: ['town', -104, 46, 30], 亨特: ['town', 0, 46, 30], 麦迪森: ['town', 104, 46, 30], 太阳谷维修员: ['valley', 62, 24, 30], 乌露露: ['sand', -52, 20, 30],
  '利亚姆·坎贝尔': ['city', -124, 66, 30], '米娅·坎贝尔': ['city', 0, 66, 30], 阿什顿: ['city', 124, 66, 30],
}

export function layoutFor(width, height) {
  const tall = width / height < 1.12
  const plan = tall ? TALL : WIDE
  const [W, H] = plan.size
  const u = Math.min(width / W, height / H)
  const [spareX, spareY] = [width / u - W, height / u - H]
  const place = (x, y) => [(W / 2 + (x - W / 2) * (1 + spareX / W * .7) + spareX / 2) * u, (H / 2 + (y - H / 2) * (1 + spareY / H * .7) + spareY / 2) * u]
  const grow = 1 + Math.min(spareX / W, .12)
  const low = y => height - (H - y) * u                 // 公路上的东西贴着窗口下沿
  const prints = Object.fromEntries(Object.entries(plan.prints).map(([key, [x, y, w, h, turn]]) => {
    const [cx, cy] = place(x, y)
    return [key, { x: cx, y: cy, w: w * u * grow, h: h * u * grow, turn }]
  }))
  const faces = Object.fromEntries(Object.entries(SEATS).map(([name, [key, dx, dy, r]]) => {
    const { x, y, turn } = prints[key]
    const [c, s] = [Math.cos(turn * Math.PI / 180), Math.sin(turn * Math.PI / 180)]
    return [name, { print: key, r: r * u * grow, x: x + (dx * c - dy * s) * u * grow, y: y + (dx * s + dy * c) * u * grow }]
  }))
  const edge = plan.edge.map(([x, y]) => [x / W * width, low(y)])
  const [bx, by] = place(plan.bundle[0], plan.bundle[1])
  return {
    mode: tall ? 'tall' : 'wide', u, grow, width, height, prints, faces, edge,
    bundle: { x: bx, y: by, w: plan.bundle[2] * u, turn: plan.bundle[3] },
    jeep: { x: plan.jeep[0] / W * width, y: low(plan.jeep[1]), w: plan.jeep[2] * u },
    brand: { x: plan.brand[0] * u, y: plan.brand[1] * u, w: Math.max(plan.brand[2] * u, 128) },
    ways: { x: plan.brand[0] * u, bottom: 28 * u },
    text: Math.max(u, .8),
  }
}

/** 路边那条弧，照点连成顺的 */
export function smoothPath(points) {
  let d = `M${points[0].map(v => v.toFixed(1)).join(' ')}`
  for (let i = 0; i < points.length - 1; i += 1) {
    const [a, b, c, e] = [points[Math.max(0, i - 1)], points[i], points[i + 1], points[Math.min(points.length - 1, i + 2)]]
    d += `C${[b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, ...c].map(v => v.toFixed(1)).join(' ')}`
  }
  return d
}
