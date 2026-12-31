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
 * 人物页。nav 是两个按钮占的框 [左, 上, 右, 下]，said 名字下面那一两行字多高，content 介绍和关系一共多高（还没量就不写）。
 * 字少、一屏放得下还有富余的：谱线往下落，整组不挤在顶上；字多的到底为止，在里面滚。
 * 手机那么窄的窗口：火退到边上，头像收小，字才排得开
 */
export function pageFor({ width, height, mode, u }, nav, said = 24, content = Infinity) {
  const tall = mode === 'tall'
  const small = tall && width < 560
  const k = Math.max(.72, u)
  const read = Math.round(16 * Math.min(1.25, Math.max(1, u)))                 // 正文字号取整数，不然一行会少排一个字
  const bottom = tall ? nav[1] - 84 : height - 32 * k
  const head = (small ? 190 : tall ? 250 : 128) * k + (tall ? 50 : 64) * k * .54 + 14 * k + said + 32 * k          // 名字、谱线、那一行字占的
  const drop = Math.min(height * (tall ? .12 : .17), Math.max(0, bottom - head - content) / 2)
  const left = small ? 40 : tall ? 92 * k : Math.max(236 * k, nav[2] + 60)                    // 单子的左边：让开烧掉的那块
  const [start, end] = [small ? 28 : tall ? 72 * k : left - 60 * k, width - (small ? 28 : (tall ? 54 : 128) * k)]
  const staff = { left: start, right: end, y: (small ? 190 : tall ? 250 : 128) * k + drop, name: (tall ? 50 : 64) * k }
  const portrait = { r: (small ? 68 : tall ? 88 : 112) * k, x: end - (small ? 80 : tall ? 116 : 164) * k, y: (small ? 88 : tall ? 116 : 232) * k + drop }
  const why = staff.y + staff.name * .54 + 14 * k
  const top = why + said + 32 * k
  const wide = small ? width - left * 2 : Math.min(read * 38, tall ? end - left - 8 * k : portrait.x - portrait.r - 40 * k - left)
  return {
    staff, portrait, why, read,
    list: { left, top, width: wide, height: Math.min(bottom - top, content) },
    box: { left: start, top: tall ? 24 * k : staff.y - staff.name, right: end, bottom },
    shade: tall || height < 560 ? null : { x: portrait.x, top: portrait.y + portrait.r + 28 * k, bottom: height - 40 * k },
    edges: small ? [16, width - 16] : [Math.max(width * (tall ? .034 : .055), 40), width - Math.max(width * (tall ? .034 : .055), 40)],
    corner: { width: (nav[2] + 26) / 222 * 360, height: (height - nav[1] + 34) / 152 * 260 },
    k,
  }
}

/** 从 from 到 to 走了几成，先快后慢 */
export const out = (from, to, v) => 1 - (1 - clamp01((v - from) / (to - from))) ** 3
