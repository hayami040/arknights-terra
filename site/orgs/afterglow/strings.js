// 弦：静的时候是一根浅色的线；响的时候主弦仍是一根清楚的线，两边各带一根细的，中间鼓开、两头收拢，光尘沿着走。
// 停下来以后两边的细弦停在微微张开的样子，主弦不动，看得出从谁到谁；强度 1 粗，其余细。
import { mix, Run, Spring } from '../../js/motion.js'
import { pointOn } from '../../js/wires.js'

const STILL = [240, 220, 180]
const RINGING = [243, 154, 78]
const DUST = [255, 220, 174]
const STEPS = 56
const rgba = (c, a) => `rgb(${c.map(Math.round).join(' ')} / ${a})`

/** 一根弦会动的那几样 */
export const stringParts = () => ({
  there: new Spring(1, 14),            // 看得见几成：和选中的人没关系的收掉
  ringing: new Spring(0, 6.5),         // 从选中的人那头响过去，走到几成
  swing: new Spring(0, 3.3),           // 还摆多大
  heat: new Spring(0, 16),             // 指着它
  pluck: new Run(1, .7),               // 指到时再响一下
  phase: 0,
})

/** 往前走一步。返回还在不在动 */
export function stepString(string, seconds) {
  const moving = ['there', 'ringing', 'swing', 'heat', 'pluck'].map(part => string[part].step(seconds))
  if (moving[2] || moving[4]) string.phase += seconds * 34
  return moving.some(Boolean)
}

/** taut 是开场时绷到几成；u 是缩放 */
export function drawString(pen, string, taut, u) {
  const { curve, strength, from, a } = string
  const alpha = string.there.value
  if (!curve || alpha < .01 || taut <= 0) return
  const strong = strength === 1
  const size = Math.max(.8, u)
  const front = string.ringing.value
  const heat = string.heat.value
  const flip = from !== a                                     // 从 b 那头响起
  const swing = string.swing.value
  const pluck = Math.sin(Math.PI * string.pluck.value) * .55
  const open = (strong ? 10 : 6) * size * (.36 + (swing * .64 + pluck) * Math.cos(string.phase))
  const [p, q, z] = curve
  const points = Array.from({ length: STEPS + 1 }, (_, i) => {
    const t = i / STEPS
    const [x, y] = pointOn(curve, t)
    const [dx, dy] = [2 * (1 - t) * (q[0] - p[0]) + 2 * t * (z[0] - q[0]), 2 * (1 - t) * (q[1] - p[1]) + 2 * t * (z[1] - q[1])]
    const long = Math.hypot(dx, dy) || 1
    return { x, y, nx: -dy / long, ny: dx / long, side: Math.sin(t * Math.PI * 2) }
  })
  const line = (begin, end, bend, style, width) => {
    const [first, last] = [Math.ceil(begin * STEPS), Math.floor(end * STEPS)]
    if (last <= first) return
    pen.beginPath()
    for (let i = first; i <= last; i += 1) {
      const { x, y, nx, ny, side } = points[i]
      pen.lineTo(x + nx * side * bend, y + ny * side * bend)
    }
    pen.strokeStyle = style
    pen.lineWidth = width * size
    pen.stroke()
  }
  const lit = flip ? [1 - front, 1] : [0, front]              // 已经响起来的那一截
  const rest = flip ? [0, 1 - front] : [front, 1]
  const cut = ([begin, end]) => [begin, Math.min(end, taut)]
  pen.lineCap = 'round'
  pen.lineJoin = 'round'
  // 底下垫一道深的，过台面亮处也看得清
  line(0, taut, 0, rgba([20, 8, 8], .5 * alpha), strong ? 5.4 : 4.2)
  line(...cut(rest), 0, rgba(STILL, (.92 + .08 * heat) * alpha), mix(strong ? 2.2 : 1.3, strong ? 3 : 2, heat))
  if (front > .01) {
    const bright = RINGING.map((v, i) => mix(v, [255, 206, 150][i], heat))
    for (const bend of [-open, open]) line(...cut(lit), bend, rgba(bright, (strong ? .78 : .62) * alpha), strong ? 1.1 : .8)
    line(...cut(lit), 0, rgba(bright, alpha), mix(strong ? 3 : 1.6, strong ? 4 : 2.4, heat))
    const count = strong ? 26 : 12
    for (let i = 0; i < count; i += 1) {
      const t = (i * .618 + string.phase * .0045 * (1 + i % 3 * .4)) % 1
      if (t > front) continue
      const { x, y, nx, ny, side } = points[Math.round((flip ? 1 - t : t) * STEPS)]
      const off = (((i * 7919) % 19) / 9 - 1) * (Math.abs(side) * Math.abs(open) * 1.5 + 2 * size)
      pen.fillStyle = rgba(DUST, Math.sin(Math.PI * t) * .9 * alpha)
      pen.beginPath()
      pen.arc(x + nx * off, y + ny * off, (.7 + i % 3 * .45) * size, 0, 7)
      pen.fill()
    }
  }
  const knob = (point, hot) => {
    pen.fillStyle = rgba(hot > .5 ? RINGING : STILL, alpha)
    pen.beginPath()
    pen.arc(point[0], point[1], (strong ? 3.2 : 2.4) * size, 0, 7)
    pen.fill()
  }
  knob(p, flip ? Number(front > .97) : front)
  if (taut > .99) knob(z, flip ? front : Number(front > .97))
}
