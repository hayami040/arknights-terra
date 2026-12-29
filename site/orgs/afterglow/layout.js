// 每样东西摆在哪。宽窗口一套、竖窗一套，都按设计坐标等比缩放、居中；人物页另算，要给两个按钮让位。
import { clamp01 } from '../../js/motion.js'
import { POOLS } from './pools.js'
import { SEATS } from './seats.js'

/** 竖窗那套摆出来更大就用竖的 */
export function layoutFor(width, height) {
  const scale = mode => Math.min(width / SEATS[mode].size[0], height / SEATS[mode].size[1])
  const mode = scale('tall') > scale('wide') ? 'tall' : 'wide'
  const u = scale(mode)
  const { size: [across, down], at, lines } = SEATS[mode]
  const { pad: [padX, padY], at: pools } = POOLS[mode]
  const x = v => width / 2 + (v - across / 2) * u
  const y = v => height / 2 + (v - down / 2) * u
  const box = (left, top, w, h) => ({ left: x(left), top: y(top), width: w * u, height: h * u })
  const font = Math.max(14, 16 * u)
  const seats = Object.fromEntries(Object.entries(at).map(([name, [cx, cy, r, foot]]) => {
    const half = Math.max(r * .87 * u, name.length * font / 2 + 2)
    const seat = { x: x(cx), y: y(cy), r: r * u, foot: y(foot), pool: { image: pools[name][0], ...box(...pools[name].slice(1)) } }
    return [name, { ...seat, box: [seat.x - half, seat.y - seat.r, seat.x + half, seat.y + seat.r * 1.12 + font * 1.45] }]
  }))
  return {
    width, height, mode, u, font, seats,
    stage: box(-padX, -padY, across + padX * 2, down + padY * 2),
    curves: new Map(lines.map(({ a, b, c }) => [[a, b].sort().join(), { a, curve: c.map(([px, py]) => [x(px), y(py)]) }])),
  }
}

/** 弦从几个别人底下过。坐标是摆好的，窗口小了字不能再小，所以真的数一遍 */
export function hitsOf(curve, others) {
  const [a, q, z] = curve
  const inside = ([px, py], [left, top, right, bottom]) => px > left && px < right && py > top && py < bottom
  return others.filter(box => Array.from({ length: 49 }, (_, i) => i / 48).some(t => inside([0, 1].map(k => (1 - t) ** 2 * a[k] + 2 * t * (1 - t) * q[k] + t * t * z[k]), box))).length
}

/**
 * 人物页。nav 是两个按钮占的框 [左, 上, 右, 下]，rows 有几行，beyond 有没有以外的人，fate 有没有写结局那一行。
 * 只有三行以内的人：谱线放到官方人物页那个高度（画面三成多），整组往下落，行也松一点，不挤在顶上
 */
export function pageFor({ width, height, mode, u }, nav, rows, beyond, fate) {
  const tall = mode === 'tall'
  const k = Math.max(.72, u)
  const few = rows <= 3
  const drop = few ? height * (tall ? .12 : .17) : 0
  const left = tall ? 92 * k : Math.max(236 * k, nav[2] + 60)                    // 单子的左边：让开烧掉的那块
  const [start, end] = [tall ? 72 * k : left - 60 * k, width - (tall ? 54 : 128) * k]
  const staff = { left: start, right: end, y: (tall ? 250 : 128) * k + drop, name: (tall ? 50 : 64) * k }
  const portrait = { r: (tall ? 88 : 112) * k, x: end - (tall ? 116 : 164) * k, y: (tall ? 116 : 232) * k + drop }
  const why = staff.y + staff.name * .54 + 14 * k
  const top = why + (few ? 64 : 48) * k + (fate ? 26 : 0)
  const bottom = tall ? nav[1] - 84 : height - 32 * k
  const gap = beyond ? 20 : 0
  const row = Math.min(few ? 60 : 46, Math.max(tall ? 40 : 34, (bottom - top - gap - 2) / Math.max(1, rows) - 1))
  const wide = tall ? end - left - 8 * k : Math.min(720 * k, portrait.x - portrait.r - 40 * k - left)
  return {
    staff, portrait, why, row, gap,
    list: { left, top, width: wide, height: Math.min(bottom - top, (row + 1) * rows + gap + 2) },
    box: { left: start, top: tall ? 24 * k : staff.y - staff.name, right: end, bottom },
    shade: tall || height < 560 ? null : { x: portrait.x, top: portrait.y + portrait.r + 28 * k, bottom: height - 40 * k },
    edges: [Math.max(width * (tall ? .034 : .055), 40), width - Math.max(width * (tall ? .034 : .055), 40)],
    corner: { width: (nav[2] + 26) / 222 * 360, height: (height - nav[1] + 34) / 152 * 260 },
    few,
    k,
  }
}

/** 从 from 到 to 走了几成，先快后慢 */
export const out = (from, to, v) => 1 - (1 - clamp01((v - from) / (to - from))) ** 3
