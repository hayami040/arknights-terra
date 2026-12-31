// 每样东西摆在哪。画是两张：横的 1600×900，竖的 940×1180，都用设计卡里的单位；这里把单位换成窗口里的像素。

/**
 * x、foot 是他脚下那一点：头像的下尖就落在这里，坐在船舱里、站在冰上，名字写在下面的船身上、冰沿上；
 * lamp 是他那处光的中心，水纹从那里散开。least 是六个人都露得出来至少要多宽，middle 是窗口正中对着哪
 */
const WIDE = {
  size: [1600, 900], left: -80, least: 1200, middle: 720,
  people: {
    远山: { x: 287, foot: 597, lamp: [225, 583], width: 104 },
    提丰: { x: 482, foot: 603, lamp: [420, 583], width: 104 },
    麦哲伦: { x: 677, foot: 590, lamp: [615, 583], width: 104 },
    拉瑟: { x: 1098, foot: 507, lamp: [1100, 520], width: 92 },
    寒檀: { x: 850, foot: 345, lamp: [850, 350], width: 92 },
    埃克提尔尼尔: { x: 1235, foot: 312, lamp: [1235, 312], width: 92 },
  },
}
const TALL = {
  size: [940, 1180], left: -60, least: 690, middle: 416,
  people: {
    远山: { x: 242, foot: 900, lamp: [180, 896], width: 104 },
    提丰: { x: 452, foot: 905, lamp: [390, 896], width: 104 },
    麦哲伦: { x: 662, foot: 892, lamp: [600, 896], width: 104 },
    拉瑟: { x: 684, foot: 620, lamp: [684, 630], width: 92 },
    寒檀: { x: 250, foot: 428, lamp: [250, 432], width: 92 },
    埃克提尔尼尔: { x: 600, foot: 388, lamp: [600, 390], width: 92 },
  },
}
const LABEL = 44          // 名字加所属那两行多高
const TALLER = .57735     // 六边形半高和宽的比

export function layoutOf(width, height) {
  const tall = width / height < .85
  const plan = tall ? TALL : WIDE
  const [w, h] = plan.size
  // 先按高度铺满；太窄就缩到六个人都在；太宽就按宽度铺满，上下裁掉一点
  let scale = Math.min(height / h, width / plan.least)
  scale = Math.max(scale, width / w)
  const left = Math.min(0, Math.max(width - w * scale, width / 2 - (plan.middle - plan.left) * scale))
  const top = Math.min(0, (height - h * scale) * .25)          // 比窗口矮就贴着上沿，下面接着是草的暗色
  const at = ([x, y]) => [left + (x - plan.left) * scale, top + y * scale]
  const people = {}
  for (const [name, { x, foot, lamp, width: wide }] of Object.entries(plan.people)) {
    const size = Math.min(124, Math.max(60, wide * scale))
    const [cx, low] = at([x, foot])
    const cy = low - size * TALLER
    people[name] = { x: cx, y: cy, size, lamp: at(lamp), box: [cx - size / 2, cy - size * TALLER, cx + size / 2, low], label: [cx - 58, low, cx + 58, low + LABEL] }
  }
  return { tall, scale, picture: { left, top, width: w * scale, height: h * scale }, people, file: fileOf(width, height) }
}

/** 档案：冰上那个洞，和洞里两栏怎么摆 */
function fileOf(width, height) {
  if (width / height < .95 || width < 900) {
    const small = width < 560
    const hole = { x: width / 2, y: (84 + height - 92) / 2, rx: width / 2 - (small ? 8 : 36), ry: (height - 92 - 84) / 2 }
    const pad = small ? 30 : 74
    return { stacked: true, small, read: 16, hole, box: [hole.x - hole.rx, hole.y - hole.ry, hole.x + hole.rx, hole.y + hole.ry], face: small ? 84 : 140, inner: [hole.x - hole.rx + pad, hole.y - hole.ry + (small ? 40 : 100), hole.x + hole.rx - pad, hole.y + hole.ry - (small ? 40 : 90)] }
  }
  const k = Math.min(1.25, Math.max(.83, Math.min(width / 1440, height / 900)))
  const rx = Math.min(660, Math.max(430, 528 * Math.max(k, .9)))
  const ry = Math.min(height / 2 - 54, 366 * k)
  const x = Math.min(width - rx - 26, width / 2 + 160 * k)
  const hole = { x, y: height / 2, rx, ry }
  const inner = [x - rx + 88 * Math.max(k, .9), height / 2 - ry + 40, x + rx - 98 * Math.max(k, .9), height / 2 + ry - 40]
  return { stacked: false, small: false, read: Math.round(16 * Math.max(1, k)), hole, box: [x - rx, hole.y - ry, x + rx, hole.y + ry], face: Math.round(176 * Math.min(1.1, k)), inner }
}
