// 天黑的城褪成一张黑白照片，从左往右撕开，尖头走到右边，上下两半越张越大，最后停成上下两条边。
// 照十字路口 PV 0:41.6–0:42.4：撕的是黑白照片，白毛边，左边张得大、右边小。
// 照片、撕好的两半事先画好存着，每一帧只算这一列张开了多少，一条一条贴上去。

import { clamp01, settle } from '../../js/motion.js'

const STRIP = 4                        // 一条多宽
const REACH = .60                      // 尖头用掉这么多时间走到最右边，剩下的给最右边张开

/** 固定的随机数：每次撕出来的边都一样 */
const random = seed => () => {
  seed = (seed * 16807) % 2147483647
  return seed / 2147483647
}
/** 一条粗细起伏都有的毛边，-1 到 1 */
const rough = (count, seed, steps) => {
  const next = random(seed)
  const out = new Float32Array(count)
  let size = 1
  for (const step of steps) {
    const knots = Array.from({ length: Math.ceil(count / step) + 2 }, () => next() * 2 - 1)
    for (let i = 0; i < count; i += 1) {
      const at = i / step
      const j = Math.floor(at)
      const t = (at - j) ** 2 * (3 - 2 * (at - j))
      out[i] += size * (knots[j] + (knots[j + 1] - knots[j]) * t)
    }
    size *= .56
  }
  return out
}
const canvasOf = (width, height) => Object.assign(document.createElement('canvas'), { width: Math.max(1, Math.round(width)), height: Math.max(1, Math.round(height)) })

export class Photo {
  constructor(canvas, grain) {
    this.canvas = canvas
    this.pen = canvas.getContext('2d')
    this.grain = Object.assign(new Image(), { src: grain })
    this.grain.decode().catch(() => {})
    this.key = null                    // 照片拍的是谁、多大
    this.done = null
  }

  resize({ width, height, strip, density }) {
    cancelAnimationFrame(this.next)
    Object.assign(this, { width, height, strip, density, key: null, done: null, steps: null, halves: null })
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
    this.lift = strip.map(kept => height / 2 - kept)          // 左边、右边最后各张开多少
    this.tearLine()
  }

  /** 撕口：大的起伏加小的毛刺；纸芯是白的，比照片表面多露出十来像素 */
  tearLine() {
    const count = Math.ceil(this.width / 3) + 8
    const [edge, white, second] = [rough(count, 71, [54, 21, 8, 3, 1]), rough(count, 29, [30, 9, 3, 1]), rough(count, 43, [17, 6, 2, 1])]
    this.edge = Array.from(edge, (v, i) => ({ x: i * 3 - 9, y: v * 9, up: 8 + Math.abs(white[i]) * 9, down: 9 + Math.abs(second[i]) * 9, inner: 3 + Math.abs(second[(i * 7) % count]) * 3 }))
  }

  /**
   * 拍一张：paint(画笔) 把天黑的城画上去，这里洗成黑白，再撕好两半。同一个人不重拍。
   * calmly：现在不急着用，一帧只洗一步，画面不卡；洗到一半要用了，就一口气洗完。
   */
  take(key, paint, calmly = false) {
    if (!this.width) return
    if (this.key !== key) {
      this.key = key
      this.steps = this.develop(paint)
    }
    if (!this.steps) return
    cancelAnimationFrame(this.next)
    const step = () => {
      if (this.steps?.next().done) this.steps = null
      else if (this.steps) this.next = requestAnimationFrame(step)
    }
    if (calmly) return step()
    for (const done of this.steps) void done
    this.steps = null
  }

  *develop(paint) {
    const { width, height, density } = this
    const whole = canvasOf(width * density, height * density)
    const pen = whole.getContext('2d')
    pen.fillStyle = '#0a0e16'
    pen.fillRect(0, 0, whole.width, whole.height)
    pen.scale(density, density)
    paint(pen)
    yield
    const wash = (kind, colour, alpha = 1) => {
      pen.globalCompositeOperation = kind
      pen.globalAlpha = alpha
      pen.fillStyle = colour
      pen.fillRect(0, 0, width, height)
    }
    wash('saturation', '#808080')
    yield
    // 提亮暗处再压反差：自己和自己叠两次
    for (const [kind, alpha] of [['screen', 1], ['overlay', .62]]) {
      pen.setTransform(1, 0, 0, 1, 0, 0)
      pen.globalCompositeOperation = kind
      pen.globalAlpha = alpha
      pen.drawImage(whole, 0, 0)
      pen.scale(density, density)
      yield
    }
    wash('multiply', '#f3f0e8')
    if (this.grain.complete && this.grain.naturalWidth) wash('source-over', pen.createPattern(this.grain, 'repeat'))
    pen.globalCompositeOperation = 'source-over'
    pen.globalAlpha = 1
    const corner = pen.createRadialGradient(width / 2, height / 2, Math.min(width, height) * .35, width / 2, height / 2, Math.hypot(width, height) * .56)
    corner.addColorStop(0, 'rgb(0 0 0 / 0)')
    corner.addColorStop(1, 'rgb(0 0 0 / .5)')
    pen.fillStyle = corner
    pen.fillRect(0, 0, width, height)
    yield
    const halves = []
    for (const up of [true, false]) halves.push(yield* this.half(up, whole))
    Object.assign(this, { whole, halves, done: null })
  }

  /** 撕下来的一半。画布只留它自己那一半高，外加毛边和影子的余地 */
  *half(up, whole) {
    const { width, height, density, edge } = this
    const room = 60
    const tall = height / 2 + room
    const canvas = canvasOf(width * density, tall * density)
    const pen = canvas.getContext('2d')
    pen.scale(density, density)
    pen.translate(0, up ? 0 : room - height / 2)
    const side = up ? 1 : -1
    const outline = (reach, back = 0) => {
      const far = back ? height / 2 - side * back : up ? -40 : height + 40
      pen.beginPath()
      pen.moveTo(-20, far)
      for (const point of edge) pen.lineTo(point.x, height / 2 + point.y + side * reach(point))
      pen.lineTo(width + 20, far)
      pen.closePath()
    }
    const white = point => (up ? point.up : point.down)
    // 影子只要毛边底下那一条，不用给整张照片算
    pen.save()
    Object.assign(pen, { shadowColor: 'rgb(0 0 0 / .62)', shadowBlur: 20 * density, shadowOffsetY: (up ? 9 : -3) * density, fillStyle: '#f4f1ea' })
    outline(white, 60)
    pen.fill()
    pen.restore()
    yield
    // 白芯靠照片的那一窄条背光，再撒些纤维
    outline(point => Math.min(white(point) - 2, point.inner + 2), 60)
    pen.fillStyle = '#d5cfc3'
    pen.fill()
    const hair = random(up ? 5 : 9)
    pen.strokeStyle = 'rgb(150 138 118 / .20)'
    pen.lineWidth = .7
    pen.beginPath()
    for (const point of edge) {
      const [x, y] = [point.x + hair() * 3, height / 2 + point.y + side * hair() * white(point)]
      pen.moveTo(x, y)
      pen.lineTo(x + (hair() - .5) * 5, y + side * hair() * 3)
    }
    pen.stroke()
    pen.save()
    outline(() => 0)
    pen.clip()
    pen.setTransform(1, 0, 0, 1, 0, 0)
    pen.drawImage(whole, 0, up ? 0 : (room - height / 2) * density)
    pen.restore()
    yield
    return { canvas, top: up ? 0 : height / 2 - room }
  }

  /** torn 撕到几成；shut 两半又合上几成。都是 0 就是一整张照片 */
  draw(torn, shut = 0) {
    const key = `${torn.toFixed(4)} ${shut.toFixed(4)}`
    if (!this.halves || this.done === key) return
    this.done = key
    const { pen, canvas, width, density, whole } = this
    const [near, far] = this.lift.map(v => v * (1 - shut))
    pen.setTransform(1, 0, 0, 1, 0, 0)
    pen.clearRect(0, 0, canvas.width, canvas.height)
    if (torn <= 0) return pen.drawImage(whole, 0, 0)
    if (torn >= 1) {
      const slope = (far - near) / width
      this.halves.forEach(({ canvas: half, top }, i) => {
        const side = i ? 1 : -1
        pen.setTransform(1, side * slope, 0, 1, 0, (top + side * near) * density)
        pen.drawImage(half, 0, 0)
      })
      return
    }
    const tip = Math.min(width, width * (torn / REACH) ** 1.2)
    const strip = STRIP * density
    for (let x = 0; x < tip; x += STRIP) {
      const passed = REACH * ((x + STRIP / 2) / width) ** (1 / 1.2)          // 尖头什么时候经过这一条
      const lift = (near + (far - near) * x / width) * settle(clamp01((torn - passed) / (1 - REACH)))
      const from = Math.round(x * density)
      const w = Math.min(strip, canvas.width - from)
      if (w <= 0) break
      for (const [i, { canvas: half, top }] of this.halves.entries()) pen.drawImage(half, from, 0, w, half.height, from, (top + (i ? lift : -lift)) * density, w, half.height)
    }
    const from = Math.round(Math.ceil(tip / STRIP) * strip)
    if (from < canvas.width) pen.drawImage(whole, from, 0, canvas.width - from, canvas.height, from, 0, canvas.width - from, canvas.height)
  }
}
