// 天窗光柱里浮着的尘。做法抄自 site/orgs/afterglow/dust.js（那边是定稿，两边各改各的）。
// 每一颗自己慢慢地飘、转到迎光的一面才亮一下；近的大而虚，远的小而实。一秒画三十遍，系统要求少动时只画一遍、不飘。
import { clamp01, mix, smooth } from '../../js/motion.js'

const BEAT = 1000 / 30
const COUNT = { shaft: 130 }
const seeded = seed => () => {                      // 每次打开都一样
  seed = (seed * 16807) % 2147483647
  return seed / 2147483647
}

/** 一颗软边的小圆点，画的时候直接盖上去 */
const dot = soft => {
  const size = 32
  const canvas = Object.assign(document.createElement('canvas'), { width: size, height: size })
  const pen = canvas.getContext('2d')
  const light = pen.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2)
  light.addColorStop(0, 'rgb(255 236 208)')
  light.addColorStop(soft ? .35 : .55, `rgb(255 226 188 / ${soft ? .55 : .8})`)
  light.addColorStop(1, 'rgb(255 214 170 / 0)')
  pen.fillStyle = light
  pen.fillRect(0, 0, size, size)
  return canvas
}

export class Dust {
  constructor(canvas) {
    Object.assign(this, { canvas, pen: canvas.getContext('2d'), frame: 0, since: performance.now(), dots: [dot(false), dot(true)], lamps: [], calm: false })
    const next = seeded(7)
    this.motes = Object.fromEntries(Object.entries(COUNT).map(([where, count]) => [where, Array.from({ length: count }, () => {
      const near = next() < .16
      return { across: next() * 2 - 1, along: next(), near, size: near ? 2.4 + next() * 2.6 : .55 + next() * .75, bright: near ? .10 + next() * .10 : .30 + next() ** 2 * .60, fall: (.004 + next() * .010) * (next() < .3 ? -1 : 1), sway: [8 + next() * 20, .10 + next() * .22, next() * 6.3], turn: [.35 + next() * 1.1, next() * 6.3] }
    })]))
  }

  resize(width, height, density) {
    this.density = Math.min(1.5, density)
    Object.assign(this, { width, height })
    Object.assign(this.canvas, { width: Math.round(width * this.density), height: Math.round(height * this.density) })
  }

  /** lamps：现在亮着的几道光，{ which 用哪一组尘, x, top, foot, wide 上下各多宽, glow 多亮 }。一道都没有就停下 */
  light(lamps, { u, calm }) {
    Object.assign(this, { lamps: lamps.filter(lamp => lamp.glow > .01), u, calm })
    if (!this.lamps.length || calm) {
      this.rest()
      this.draw(this.since)
    } else this.run()
  }

  run() {
    if (this.frame) return
    let last = 0
    const beat = now => {
      this.frame = requestAnimationFrame(beat)
      if (now - last < BEAT - 4) return
      last = now
      this.draw(now)
    }
    this.frame = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.frame)
    this.frame = 0
  }

  draw(now) {
    const { pen, density, width, height, dots } = this
    if (!width) return
    const time = (now - this.since) / 1000
    pen.setTransform(density, 0, 0, density, 0, 0)
    pen.clearRect(0, 0, width, height)
    for (const { which, x, top, foot, wide, glow } of this.lamps) {
      for (const mote of this.motes[which]) {
        const v = (((mote.along + time * mote.fall) % 1) + 1) % 1
        const [far, pace, phase] = mote.sway
        const left = x + mote.across * mix(wide[0], wide[1], v) + Math.sin(time * pace + phase) * far * this.u
        const inside = smooth(1, .72, Math.abs(left - x) / mix(wide[0], wide[1], v)) * smooth(0, .06, v) * smooth(1, .90, v)
        const seen = clamp01(.34 + .66 * Math.sin(time * mote.turn[0] + mote.turn[1]) ** 3)
        const alpha = mote.bright * glow * inside * seen
        if (alpha < .012) continue
        const size = mote.size * Math.max(.8, this.u) * 2
        pen.globalAlpha = alpha
        pen.drawImage(dots[Number(mote.near)], left - size, mix(top, foot, v) - size, size * 2, size * 2)
      }
    }
    pen.globalAlpha = 1
  }

  destroy() {
    this.rest()
    this.canvas.width = 0
  }
}
