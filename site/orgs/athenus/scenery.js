// 壁画上画了什么：沙底、金色花纹、橙环和月相、红星、弹琴的克瑞斯拉、吹笛人、鸟、猫、山和城、上下两条石饰带。照活动 PV 0:51。
// 同一笔画两遍：一遍是颜色，一遍是高低和反光（给着色器打光）。没有显卡画布时只画颜色。

import { ARCHES, LAND, WINDOWS } from './shapes.js'
import { BIRD, CAT, HERO, LEFT, RIGHT } from './painted.js'

export const PAINT = {
  sand: '#f2d8b5', cream: '#fcf1d6', gold: '#f0d998', orange: '#e0812f', red: '#a62e20', ink: '#231a16', bird: '#2a55c0', cross: '#1f7eb2', sky: '#4cb3de',
  far: '#dfa04d', near: '#b04a1b', deep: '#a8552b', city: '#a5461a', stone: '#e9e6e1', shade: '#d3cfca', dark: '#35302e', dot: '#b2582a',
}
/** 高低图里各种料子：r 高低（128 是墙面），g 反光（0 无光颜料，128 金箔，255 黑釉） */
const FLAT = [128, 0], LINE = [134, 0], GOLD = [150, 128], GLAZE = [186, 255], CUT = [104, 0], RAISED = [146, 0], MARBLE = [142, 60]
const KEY = ([r, g]) => `rgb(${r} ${g} 0)`

/** 一支笔，同时往两张画布上画 */
class Pen {
  constructor(colour, relief, k) {
    this.all = [colour, relief].filter(Boolean)
    this.colour = colour
    this.relief = relief
    this.each(g => { g.setTransform(k, 0, 0, k, 0, 0); g.lineJoin = 'round'; g.lineCap = 'round' })
  }
  each(action) { for (const g of this.all) action(g, g === this.relief) }
  fill(path, colour, stuff = FLAT, rule = 'nonzero') { this.each((g, r) => { g.fillStyle = r ? KEY(stuff) : colour; g.fill(path, rule) }) }
  stroke(path, colour, width, stuff = LINE) { this.each((g, r) => { g.strokeStyle = r ? KEY(stuff) : colour; g.lineWidth = width; g.stroke(path) }) }
  /** 换到一样东西自己的坐标里画 */
  within(x, y, sx, sy, angle, action) { this.each(g => { g.save(); g.translate(x, y); g.rotate(angle); g.scale(sx, sy) }); action(); this.each(g => g.restore()) }
  clip(path, action) { this.each(g => { g.save(); g.clip(path) }); action(); this.each(g => g.restore()) }
  alpha(value, action) { this.each(g => { g.globalAlpha = value }); action(); this.each(g => { g.globalAlpha = 1 }) }
}
const poly = (points, close = true) => { const p = new Path2D(); points.forEach(([x, y], i) => (i ? p.lineTo(x, y) : p.moveTo(x, y))); if (close) p.closePath(); return p }
const circle = (x, y, r) => { const p = new Path2D(); p.arc(x, y, r, 0, Math.PI * 2); return p }
const rect = (x, y, w, h) => { const p = new Path2D(); p.rect(x, y, w, h); return p }

/** 星：六个实心尖，外面一圈空心的细尖。以星心为原点，单位是原片的像素 */
export const SPIKES = [[221, 0], [116, 198], [-116, 198], [-221, 0], [-116, -198], [116, -198]]
export const RAYS = [
  [[-24, -140], [-1, -392], [24, -140]], [[-51, -130], [-160, -276], [-77, -74]], [[51, -130], [160, -276], [77, -74]],
  [[-77, -77], [-280, -160], [-106, -28]], [[77, -77], [280, -160], [106, -28]], [[-150, -21], [-322, 0], [-140, 24]], [[150, -21], [322, 0], [140, 24]],
  [[-112, 37], [-262, 154], [-76, 80]], [[112, 37], [262, 154], [76, 80]], [[-77, 82], [-168, 294], [-27, 107]], [[77, 82], [168, 294], [27, 107]], [[-24, 107], [0, 300], [24, 107]],
]

export function paint(colour, relief, layout, density, clear = []) {
  const { width, height, u, ring, star, hero, moons, pipers, top } = layout
  const pen = new Pen(colour, relief, density)
  pen.fill(rect(0, 0, width, height), PAINT.sand)
  patterns(pen, layout)

  // 环：两圈细边，里侧一圈锯齿
  const oval = (grow, back) => { const p = new Path2D(); p.ellipse(ring.x, ring.y, ring.a + grow, ring.b + grow, 0, 0, Math.PI * 2); if (back !== undefined) p.ellipse(ring.x, ring.y, ring.a + back, ring.b + back, 0, 0, Math.PI * 2, true); return p }
  for (const [far, w] of [[34, 1.5], [74, 1.3], [122, 1.2]]) pen.stroke(oval(ring.half + far * u), '#d9a585', w * u, [104, 0])        // 外面几圈是刻在墙上的细槽
  pen.fill(oval(ring.half + 4.5 * u, -ring.half - 4.5 * u), PAINT.cream, LINE)
  pen.fill(oval(ring.half, -ring.half), PAINT.orange, RAISED)
  for (const side of [1, -1]) pen.stroke(oval(side * (ring.half - 6.5 * u)), PAINT.cream, 1.8 * u, LINE)
  const teeth = new Path2D()
  const n = Math.round(Math.PI * (ring.a + ring.b) / (11 * u) / 2) * 2
  for (let i = 0; i <= n; i += 1) { const t = i / n * Math.PI * 2, g = -ring.half - (i % 2 ? 11 : 18) * u; teeth[i ? 'lineTo' : 'moveTo'](ring.x + Math.cos(t) * (ring.a + g), ring.y + Math.sin(t) * (ring.b + g)) }
  pen.stroke(teeth, '#d8b45e', 1.3 * u, GOLD)
  for (const { at: [x, y], t, full } of moons) moon(pen, x, y, t, full, Math.min(27 * u, ring.half * .62), u)

  // 顶上的蓝色圆盘，压在上饰带底下
  const k = hero.h / 480
  if (top) {
    const disc = circle(star.x, top - 62 * k, 112 * k)
    pen.fill(disc, PAINT.sky, RAISED)
    pen.stroke(disc, PAINT.cream, 3 * u, LINE)
  }
  frieze(pen, layout)

  // 星
  pen.within(star.x, star.y, k, k, 0, () => {
    const body = []
    SPIKES.forEach(([x, y], i) => { const [p, q] = SPIKES[(i + 1) % 6]; const [a, b] = [(x + p) / 2, (y + q) / 2]; const m = 51 / Math.hypot(a, b); body.push([x, y], [a * m, b * m]) })
    const solid = poly(body)
    for (const ray of RAYS) { const shape = poly(ray, false); pen.stroke(shape, PAINT.cream, 13, LINE) }
    for (const ray of RAYS) { const shape = poly(ray, false); pen.fill(shape, PAINT.sand, FLAT); pen.stroke(shape, PAINT.red, 3.6, RAISED) }
    pen.stroke(solid, PAINT.cream, 15, LINE)
    pen.fill(solid, PAINT.red, RAISED)
    // 星旁边两串红色小三角
    for (const side of [-1, 1]) for (let i = 0; i < 6; i += 1) pen.within(side * (98 + i * 16), -150 - i * 8.6, 1, 1, side * .5, () => pen.fill(poly([[-3.6, -3.6], [3.6, -3.6], [0, 4.2]]), PAINT.red, LINE))
    for (const [x, y] of [[-208, -92], [212, -96], [-196, 92], [206, 96], [-62, 206], [66, 204], [-292, 60], [296, 58]]) pen.fill(circle(x, y, 5), PAINT.dot, LINE)
  })
  pen.fill(circle(hero.x + hero.h * .055, hero.y - hero.h * .415, hero.h * .07), PAINT.cream, LINE)          // 角和月桂中间是空的，垫一块底色
  figure(pen, HERO, hero.x, hero.y, hero.h, 0, 15)
  pipers.forEach(({ x, y, h }, i) => figure(pen, i ? RIGHT : LEFT, x, y, h, 0, 6))
  land(pen, layout)
  for (const [x, y, s, turn, flip] of clear) pen.within(x, y, s / 1000 * (flip ? -1 : 1), s / 1000, turn, () => {
    for (const d of BIRD.blue) pen.stroke(new Path2D(d), PAINT.cream, 150, LINE)
    for (const d of BIRD.blue) pen.fill(new Path2D(d), PAINT.bird, RAISED)
    for (const [w, d] of BIRD.cut) pen.stroke(new Path2D(d), PAINT.cream, w * 1.3, LINE)
  })
}

/** 黑像：先一圈奶油色的边，再黑块面，再刻线 */
function figure(pen, { black, light, lines, cut }, x, y, h, turn, halo) {
  pen.within(x, y, h / 1000, h / 1000, turn, () => {
    const all = new Path2D(black)
    const k = 1000 / h
    pen.stroke(all, PAINT.cream, halo * .62 * k, LINE)
    pen.fill(all, PAINT.cream, LINE)
    pen.fill(all, PAINT.ink, GLAZE, 'evenodd')
    pen.each(g => { g.lineCap = 'butt' })
    for (const [w, d] of cut) pen.stroke(new Path2D(d), PAINT.ink, w * 2.4, GLAZE)
    pen.each(g => { g.lineCap = 'round' })
    for (const d of light) pen.fill(new Path2D(d), PAINT.cream, CUT)
    for (const [w, d] of lines) pen.stroke(new Path2D(d), PAINT.ink, Math.max(w, .8 * k), GLAZE)
    for (const [w, d] of cut) pen.stroke(new Path2D(d), PAINT.cream, Math.max(w * .92, .9 * k), CUT)
  })
}

/** 月相：大圆套小圆，亮的一边随位置变。t 是在环上的角度 */
function moon(pen, x, y, t, full, r, u) {
  pen.within(x, y, 1, 1, 0, () => {
    const side = Math.cos(t) > 0 ? 1 : -1
    const face = (cx, cy, q) => {
      const disc = circle(cx, cy, q)
      pen.fill(disc, PAINT.stone, MARBLE)
      if (full < .98) pen.clip(disc, () => pen.fill(circle(cx + side * q * (.22 + full * 1.5), cy + q * .12, q * (1.02 - full * .1)), PAINT.orange, RAISED))
      pen.stroke(disc, PAINT.stone, 1.7 * u, MARBLE)
    }
    face(0, 0, r)
    const out = [-Math.cos(t), Math.sin(t)]
    const small = [out[0] * r * .30 + side * r * .52 * Math.abs(out[1]), out[1] * r * .62]
    pen.stroke(circle(...small, r * .40), PAINT.orange, 3 * u, RAISED)
    face(...small, r * .38)
  })
  for (const s of [-1, 1]) {
    const reach = r + 13 * u
    const [cx, cy] = [x + Math.sin(t) * reach * s, y + Math.cos(t) * reach * s]
    const q = 7.5 * u
    const star = new Path2D(); star.moveTo(cx, cy - q * 1.15)
    for (const [ax, ay] of [[1, 0], [0, 1.15], [-1, 0], [0, -1.15]]) star.quadraticCurveTo(cx, cy, cx + ax * q, cy + ay * q)
    pen.fill(star, PAINT.cross, RAISED)
  }
}

/** 沙底上的花纹：一排排套着的菱形、接成一条的回纹，几块贴了金箔 */
function patterns(pen, { width, height, u, ring, top, ground }) {
  const c = width / 2
  const line = (path, gold, w = 2) => pen.stroke(path, gold ? PAINT.gold : PAINT.cream, w * u, gold ? GOLD : LINE)
  const random = seed => { let a = seed * 9301 + 49297; return () => { a = (a * 9301 + 49297) % 233280; return a / 233280 } }
  // 金箔：竖着的一条条，下面着色器会给它细竖纹
  const next = random(7)
  for (let i = -9; i <= 9; i += 1) if (next() < .62) {
    const w = (22 + next() * 40) * u, x = c + (i * 92 + next() * 40) * u, y0 = top + (60 + next() * 90) * u, h = (90 + next() * 170) * u
    pen.each((g, r) => { g.globalAlpha = r ? .9 : .30 + next() * .22; g.fillStyle = r ? 'rgb(132 128 0)' : PAINT.gold; g.fillRect(x, y0, w, h); g.globalAlpha = 1 })
  }
  const step = 92 * u
  for (const [row, shift] of [[top + 118 * u, 0], [top + 226 * u, .5], [top + 334 * u, 0]]) {
    for (let i = -Math.ceil(c / step) - 1; i <= Math.ceil(c / step) + 1; i += 1) {
      const x = c + (i + shift) * step
      const gold = (i * 7 + row | 0) % 5 === 0
      for (const [rx, ry] of [[40, 48], [30, 36], [13, 15.6]]) line(poly([[x, row - ry * u], [x + rx * u, row], [x, row + ry * u], [x - rx * u, row]]), gold)
      for (const s of [-1, 1]) for (const d of [0, 9]) line(poly([[x + step / 2 - (17 - d * .8) * u, row + s * (50 - d) * u], [x + step / 2, row + s * (30 - d) * u], [x + step / 2 + (17 - d * .8) * u, row + s * (50 - d) * u]], false), gold, 1.7)
    }
  }
  // 回纹：每一格一个 S，粗线套细线描出双边，格与格之间立一道竖线
  const y = ring.y + ring.b * .90
  const g = 15.5 * u
  const cell = 7 * g
  for (let i = -Math.ceil(c / cell) - 1; i <= Math.ceil(c / cell); i += 1) {
    const x = c + i * cell + g * .5
    const s = poly([[5, .8], [1, .8], [1, 3.4], [4, 3.4], [4, 5.9], [0, 5.9]].map(([a, b]) => [x + a * g, y + b * g]), false)
    const inner = poly([[4, 2.1], [2.3, 2.1]].map(([a, b]) => [x + a * g, y + b * g]), false)
    const outer = poly([[1, 4.7], [2.7, 4.7]].map(([a, b]) => [x + a * g, y + b * g]), false)
    const gold = (i + 40) % 6 === 1
    pen.each(q => { q.lineCap = 'butt'; q.lineJoin = 'miter' })
    pen.stroke(s, gold ? PAINT.gold : PAINT.cream, 11 * u, gold ? GOLD : LINE)
    pen.stroke(s, PAINT.sand, 7 * u, FLAT)
    line(inner, gold); line(outer, gold)
    line(poly([[x + 5.75 * g, y - g * .1], [x + 5.75 * g, y + 6.8 * g]], false), gold)
    pen.each(q => { q.lineCap = 'round'; q.lineJoin = 'round' })
  }
  for (const b of [-1.2, -.6, 7.4, 8]) line(poly([[0, y + b * g], [width, y + b * g]], false), false, 1.7)
}

/** 上下两条石饰带：上面锯齿，下面回纹和花 */
function frieze(pen, { width, height, u, top, ground }) {
  const c = width / 2
  const marble = (y, h) => { pen.fill(rect(0, y, width, h), PAINT.stone, MARBLE) }
  if (top) {
    const [dark, body, thin] = [top * .20, top * .60, top * .20]
    marble(dark, body)
    const w = 33 * u
    for (let x = c % (w * 2) - w * 2; x < width + w * 2; x += w * 2) pen.fill(poly([[x - w, dark + body], [x, dark + body * .16], [x + w, dark + body]]), PAINT.shade, CUT)
    pen.fill(rect(0, 0, width, dark), PAINT.dark, RAISED)
    pen.fill(rect(0, dark + body, width, thin), PAINT.dark, RAISED)
    pen.fill(rect(0, dark - .8 * u, width, 1.6 * u), PAINT.orange, LINE)
    pen.fill(rect(0, top - .4 * u, width, 2 * u), PAINT.orange, LINE)
  }
  const h = height - ground
  const [a, b] = [h * .10, h * .53]
  marble(ground + a, b)
  pen.fill(rect(0, ground + a + b, width, h), PAINT.dark, RAISED)
  pen.fill(rect(0, ground + a + b - .4 * u, width, 2 * u), PAINT.orange, LINE)
  // 下饰带：正中两只同心圆，两边花和回纹交替
  const m = ground + a + b / 2
  const q = b * .33
  const carve = (path, w = 2) => pen.stroke(path, PAINT.shade, w * u, CUT)
  for (const s of [-1, 1]) for (const r of [.94, .58, .2]) carve(circle(c + s * b * .56, m, q * r), 2.6)
  let x = b * 1.55
  for (let i = 0; x < c + b * 6; i += 1) {
    for (const s of [-1, 1]) {
      if (i % 2 === 0) {
        const at = c + s * x
        carve(rect(at - q, m - q, q * 2, q * 2), 1.8)
        for (let p = 0; p < 4; p += 1) pen.within(at, m, 1, 1, Math.PI / 4 + p * Math.PI / 2, () => { const petal = new Path2D(); petal.moveTo(0, 0); petal.quadraticCurveTo(q * .42, -q * .52, q * 1.12, 0); petal.quadraticCurveTo(q * .42, q * .52, 0, 0); pen.fill(petal, PAINT.shade, CUT) })
      } else {
        const w = b * .60
        const p = poly([[-1.75, 1], [-1.75, -1], [-.75, -1], [-.75, 1], [.25, 1], [.25, -1], [1.25, -1], [1.25, 1], [1.9, 1]].map(([ax, ay]) => [c + s * x + (ax - .06) * w, m + ay * q * .86]), false)
        pen.each(g => { g.lineCap = 'butt'; g.lineJoin = 'miter' })
        carve(p, 9)
        pen.stroke(p, PAINT.stone, 5.4 * u, MARBLE)
        pen.each(g => { g.lineCap = 'round'; g.lineJoin = 'round' })
      }
    }
    x += i % 2 === 0 ? b * 2.05 : b * 2.05
  }
}

/** 山和城：左右两组山往两边靠，城留在正中；猫坐在引水桥上 */
function land(pen, { mode, width, u, ground, height }) {
  const s = (mode === 'tall' ? .78 : 1) * Math.min(1.25, 1 + Math.max(0, width / u - 1440) / 3000) * u
  const spread = Math.max(0, width / 2 - 720 * s) * .9
  const at = ([x, y], move) => [width / 2 + x * s + move, ground - y * s]
  for (const [colour, ...points] of LAND) {
    const move = colour === 'city' || Math.abs(points[0][0]) < 420 && colour === 'deep' ? 0 : Math.sign(points[0][0]) * spread
    const shape = poly(points.map(point => at(point, move)))
    pen.stroke(shape, PAINT.cream, 5.2 * u, LINE)
    pen.fill(shape, PAINT[colour], RAISED)
    if (colour === 'city' && points[0][0] === 63) for (const [x, y] of ARCHES) {
      const [cx, cy] = at([x, y - 9], 0)
      const arch = new Path2D(); arch.arc(cx, cy, 8.6 * s, Math.PI, 0); arch.lineTo(cx + 8.6 * s, ground); arch.lineTo(cx - 8.6 * s, ground); arch.closePath()
      pen.fill(arch, PAINT.cream, CUT)
    }
  }
  for (const [x, y, w, h] of WINDOWS) { const [cx, cy] = at([x, y + h], 0); pen.fill(rect(cx, cy, w * s, h * s), PAINT.cream, CUT) }
  figure(pen, CAT, width / 2 + 198 * s, ground - 50 * s - 21 * s, 46 * s, 0, 5)
  pen.fill(rect(0, ground - 1 * u, width, 3 * u), PAINT.cream, LINE)
  pen.fill(rect(0, ground + 2 * u, width, (height - ground) * .10 - 2 * u), PAINT.dark, RAISED)
}
