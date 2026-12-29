// 档案那块金牌：从一块小六角牌展开成扁六角，每一帧按形状重画。铜边按“离边多远”画，始终一样宽；金的料子按屏幕像素铺，不跟着拉。
// 用普通画布，不用显卡画布，所以没有 WebGL 也一样。

import { mix } from '../../js/motion.js'

const PAD = 28                                     // 画布比牌大一圈，留给影子
const LIGHT = [.62, -.78]                          // 光从右上来，和牌、起重机的渲图一致

const shape = (a, b, c) => [[0, -b], [a, -c], [a, c], [0, b], [-a, c], [-a, -c]]

/** 六条边都往里收 by */
function inset(points, by) {
  const lines = points.map((p, i) => {
    const q = points[(i + 1) % points.length]
    const long = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1
    const normal = [-(q[1] - p[1]) / long, (q[0] - p[0]) / long]
    return { p: [p[0] + normal[0] * by, p[1] + normal[1] * by], d: [(q[0] - p[0]) / long, (q[1] - p[1]) / long] }
  })
  return lines.map((line, i) => {
    const before = lines[(i + lines.length - 1) % lines.length]
    const cross = before.d[0] * line.d[1] - before.d[1] * line.d[0]
    if (Math.abs(cross) < 1e-6) return line.p
    const t = ((line.p[0] - before.p[0]) * line.d[1] - (line.p[1] - before.p[1]) * line.d[0]) / cross
    return [before.p[0] + before.d[0] * t, before.p[1] + before.d[1] * t]
  })
}
const trace = (g, points) => {
  g.beginPath()
  points.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)))
  g.closePath()
}
const tone = (dark, light, t) => `rgb(${dark.map((v, i) => Math.round(mix(v, light[i], t))).join()})`

export class Plate {
  constructor(canvas, gold) {
    this.canvas = canvas
    this.g = canvas.getContext('2d')
    this.gold = new Image()
    this.gold.src = gold
    this.gold.decode().then(() => { this.pattern = null; this.redraw() }, () => {})
    this.last = null
  }

  /** 最大画多大：宽、高、几倍清晰 */
  resize(width, height, density) {
    this.density = density
    this.width = width + PAD * 2
    this.height = height + PAD * 2
    this.canvas.width = Math.round(this.width * density)
    this.canvas.height = Math.round(this.height * density)
    Object.assign(this.canvas.style, { width: `${this.width}px`, height: `${this.height}px`, marginLeft: `${-this.width / 2}px`, marginTop: `${-this.height / 2}px` })
    this.pattern = null
    this.last = null
  }

  redraw() {
    if (!this.last) return
    const last = this.last
    this.last = null
    this.draw(...last)
  }

  /** a 半宽，b 尖到中心，c 直边一半多高；rim 铜边多宽；rays 放射底纹露出几成 */
  draw(a, b, c, rim, rays) {
    const now = [a, b, c, rim, rays]
    if (this.last && now.every((v, i) => Math.abs(v - this.last[i]) < .01)) return
    this.last = now
    const { g, density } = this
    g.setTransform(density, 0, 0, density, this.width / 2 * density, this.height / 2 * density)
    g.clearRect(-this.width / 2, -this.height / 2, this.width, this.height)
    const outer = shape(a, b, c)
    for (let by = 20; by > 0; by -= 2) {                                             // 影子：一层层摊开的淡黑，不用模糊
      g.save()
      g.translate(-4, 7)
      trace(g, inset(outer, -by))
      g.fillStyle = `rgb(2 14 22 / ${.02 + (20 - by) * .0022})`
      g.fill()
      g.restore()
    }
    const mid = inset(outer, rim * .52)
    const inner = inset(outer, rim)
    const band = (from, to, flip) => from.forEach((p, i) => {
      const j = (i + 1) % from.length
      const q = from[j]
      const long = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1
      const facing = ((q[1] - p[1]) / long * LIGHT[0] - (q[0] - p[0]) / long * LIGHT[1]) * flip
      g.beginPath()
      g.moveTo(...p); g.lineTo(...q); g.lineTo(...to[j]); g.lineTo(...to[i])
      g.closePath()
      const colour = tone([92, 71, 46], [250, 232, 192], .5 + facing * .46)
      g.fillStyle = g.strokeStyle = colour
      g.lineWidth = .7
      g.fill()
      g.stroke()
    })
    band(outer, mid, 1)
    band(mid, inner, -.8)
    trace(g, inner)
    g.save()
    g.clip()
    if (this.gold.complete && this.gold.naturalWidth) {
      this.pattern ??= g.createPattern(this.gold, 'repeat')
      this.pattern.setTransform(new DOMMatrix().scale(.5))
      g.fillStyle = this.pattern
    } else g.fillStyle = '#bdb399'
    g.fill()
    const sheen = g.createLinearGradient(-a, b, a, -b)                               // 右上受光，左下沉一点
    sheen.addColorStop(0, 'rgb(74 54 24 / .26)')
    sheen.addColorStop(.34, 'rgb(255 246 220 / .02)')
    sheen.addColorStop(.46, 'rgb(255 248 228 / .20)')
    sheen.addColorStop(.60, 'rgb(90 68 32 / .06)')
    sheen.addColorStop(1, 'rgb(255 248 226 / .40)')
    g.fillStyle = sheen
    g.fill()
    if (rays > .003) this.rays(g, a, b, rays)
    g.lineWidth = 5
    trace(g, inset(inner, 1))
    g.strokeStyle = 'rgb(60 44 22 / .20)'                                            // 边沿投在牌面上的一线影
    g.stroke()
    g.restore()
  }

  /** 放射细沟：一道暗、一道亮挨着，看着就是刻下去的 */
  rays(g, a, b, much) {
    const [x, y] = [a * .24, b * .99]
    const far = Math.hypot(a * 2, b * 2)
    for (let i = 1; i < 36; i += 1) {
      const angle = Math.PI * (1 + i / 36)
      const way = [Math.cos(angle), Math.sin(angle)]
      const from = [x + way[0] * b * .16, y + way[1] * b * .16]
      const reach = far * much
      for (const [shift, colour] of [[0, 'rgb(88 66 34 / .16)'], [1.4, 'rgb(255 249 228 / .25)']]) {
        g.beginPath()
        g.moveTo(from[0] - way[1] * shift, from[1] + way[0] * shift)
        g.lineTo(from[0] - way[1] * shift + way[0] * reach, from[1] + way[0] * shift + way[1] * reach)
        g.lineWidth = i % 2 ? 1.6 : 1
        g.strokeStyle = colour
        g.stroke()
      }
    }
  }
}
