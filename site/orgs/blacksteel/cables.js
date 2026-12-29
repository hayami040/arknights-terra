// 关系线是一根根红色的钢缆，两头用卸扣扣在牌子上。这里只管画：绞股、受光的一道亮边、投在后面的影子、缆头，还有选人时绷紧那一下的颤。
// 走到哪、谁亮谁暗由 blacksteel.js 告诉；线在哪由 layout.js 算。

import { mix } from '../../js/motion.js'
import { pointOn } from '../../js/wires.js'

const PAINT = { edge: [26, 7, 6], body: [142, 27, 22], groove: [66, 11, 9], strand: [203, 58, 46], shine: [255, 176, 156] }
const LIT = { edge: [48, 6, 4], body: [226, 44, 32], groove: [128, 16, 11], strand: [255, 104, 82], shine: [255, 226, 210] }
const colour = (a, b, t, dark) => `rgb(${a.map((v, i) => Math.round(mix(v, b[i], t) * dark)).join()})`

export class Cables {
  constructor(canvas, end) {
    Object.assign(this, { canvas, pen: canvas.getContext('2d') })
    this.end = Object.assign(new Image(), { src: end })
    this.ready = this.end.decode().then(() => {
      // 压暗的缆头先备好一枚，画的时候叠上去就行；每帧现调亮度太慢
      const dark = this.dark = Object.assign(document.createElement('canvas'), { width: this.end.naturalWidth, height: this.end.naturalHeight }), pen = dark.getContext('2d')
      pen.drawImage(this.end, 0, 0)
      pen.globalCompositeOperation = 'source-atop'
      pen.fillStyle = 'rgba(8, 8, 7, .68)'
      pen.fillRect(0, 0, dark.width, dark.height)
    }).catch(() => {})
  }

  resize(width, height, sharp, unit) {
    Object.assign(this, { width, height, unit, sharp: Math.min(2, sharp) })
    this.canvas.width = Math.round(width * this.sharp)
    this.canvas.height = Math.round(height * this.sharp)
  }

  /** ties 里每条：curve、from、to 在哪；thick 多粗；shown 从哪长到哪；lit 亮到哪；pale 压多暗；hot 是不是正指着；hum 颤到几成 */
  draw(ties) {
    const { pen, sharp } = this
    pen.setTransform(sharp, 0, 0, sharp, 0, 0)
    pen.clearRect(0, 0, this.width, this.height)
    pen.lineCap = 'butt'
    pen.lineJoin = 'round'
    for (const tie of ties) if (tie.shown[1] > tie.shown[0]) this.one(tie)
  }

  one(tie) {
    const { pen, unit } = this
    const { curve, from, to, thick, shown, lit, pale, hot, focus } = tie
    const w = thick * (1 + hot * .28)
    const long = Math.hypot(curve[2][0] - curve[0][0], curve[2][1] - curve[0][1]) * (to - from)
    // 颤：两头不动、中间最大，越来越小
    const calm = 1 - tie.hum
    const sway = calm > 0 ? Math.sin(tie.hum * 34) * calm * calm * calm * Math.min(7, long * .016) * unit : 0
    // 缆头多大：短的缆，两只缆头也要放得下
    const high = Math.min(Math.max(10 * unit, w * 2.6), long * .17), wide = high * (this.end.naturalWidth || 264) / (this.end.naturalHeight || 99), skip = wide * .58 / Math.max(1, long) * (to - from)
    const at = t => {
      const [x, y] = pointOn(curve, t)
      return [x, y + sway * Math.sin(Math.PI * (t - from) / (to - from))]
    }
    const n = Math.max(8, Math.ceil(long / 7))
    const track = (a, b) => Array.from({ length: n + 1 }, (_, i) => at(mix(a, b, i / n)))
    const path = (points, dx = 0, dy = 0) => {
      pen.beginPath()
      points.forEach(([x, y], i) => i ? pen.lineTo(x + dx, y + dy) : pen.moveTo(x + dx, y + dy))
    }
    const rope = (range, bright) => {
      range = [Math.max(range[0], from + skip), Math.min(range[1], to - skip)]
      if (range[1] <= range[0]) return
      const points = track(...range)
      const dark = mix(1, .30, pale)
      const paint = name => colour(PAINT[name], LIT[name], bright, dark)
      if (bright > .02) {          // 亮起来时四周泛一点红
        pen.strokeStyle = `rgba(255, 52, 30, ${.034 * bright})`
        for (let k = 1; k <= 9; k += 1) { pen.lineWidth = w + k * k * .34 * unit; path(points); pen.stroke() }
      }
      pen.strokeStyle = paint('edge'); pen.lineWidth = w + 1.6; path(points); pen.stroke()
      pen.strokeStyle = paint('body'); pen.lineWidth = w; path(points); pen.stroke()
      // 绞股：一道道斜着的沟，沟边一道受光的棱
      const pitch = Math.max(2.4, w * .92), count = Math.max(1, Math.floor(long * (range[1] - range[0]) / (to - from) / pitch))
      for (const [name, shift, width] of [['groove', 0, .30], ['strand', .40, .26]]) {
        pen.strokeStyle = paint(name)
        pen.lineWidth = Math.max(.6, w * width)
        pen.beginPath()
        for (let i = 0; i < count; i += 1) {
          const t = mix(...range, (i + .5 + shift) / count)
          if (t > range[1]) break
          const [x, y] = at(t), [p, q] = at(t + .002), d = Math.hypot(p - x, q - y) || 1, c = (p - x) / d, s = (q - y) / d
          const along = w * .46, across = w * .46
          pen.moveTo(x - c * along + s * across, y - s * along - c * across)
          pen.lineTo(x + c * along - s * across, y + s * along + c * across)
        }
        pen.stroke()
      }
      // 光从左上来：上沿一道细亮，下沿一道暗
      pen.globalAlpha = .62
      pen.strokeStyle = paint('shine'); pen.lineWidth = Math.max(.5, w * .16); path(points, -w * .10, -w * .24); pen.stroke()
      pen.globalAlpha = .45
      pen.strokeStyle = paint('edge'); pen.lineWidth = w * .26; path(points, w * .06, w * .34); pen.stroke()
      pen.globalAlpha = 1
    }
    const whole = track(...shown)
    pen.strokeStyle = 'rgba(6, 5, 4, .22)'
    for (const k of [w + 7 * unit, w + 3 * unit]) { pen.lineWidth = k; path(whole, 3 * unit, 7 * unit); pen.stroke() }
    if (focus) { pen.strokeStyle = '#fff'; pen.lineWidth = w + 6; path(whole); pen.stroke() }
    rope(shown, 0)
    if (lit[1] > lit[0]) rope(lit, 1)
    if (shown[0] <= from) this.cap(at(from), at(from + skip), wide, high, pale)
    if (shown[1] >= to) this.cap(at(to), at(to - skip), wide, high, pale)
  }

  /** 缆头：耳焊在牌子边上，朝着缆的方向 */
  cap([x, y], [p, q], wide, high, pale) {
    if (!this.dark) return
    const { pen } = this
    pen.save()
    pen.translate(x, y)
    pen.rotate(Math.atan2(q - y, p - x))
    if (Math.cos(Math.atan2(q - y, p - x)) < 0) pen.scale(1, -1)          // 光永远从上面来，不跟着转到底下去
    pen.drawImage(this.end, -wide * .12, -high / 2, wide, high)
    if (pale > .02) { pen.globalAlpha = pale; pen.drawImage(this.dark, -wide * .12, -high / 2, wide, high) }
    pen.restore()
  }
}
