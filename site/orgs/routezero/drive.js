// 小车进场：一段渲好的序列（侧面开进来、甩尾转过去、刹停），加上轮胎烟、胎印和车身的白边。
// 图和数都在 img/drive.bin，由 art/orgs/routezero/drive_web.py 写；轨迹在 drive_path.py。这里只管什么时候放到哪一帧、画在哪。
// 坐标分两套：页面坐标是 1440×900 设计稿那一套，地面坐标 (U, V) 是米，原点在车停好的地方，U 往右、V 往画面里。

import { clamp01, mix, smooth } from '../../js/motion.js'

const PARK = { x: 1112, y: 826, w: 236 }              // 和 layout.js 里宽窗那套的 jeep 是同一处
const CEILING = 540                                   // 烟最高飘到页面上哪里，画布从这里开始
const BRAKED = 560                                    // 踩刹车时车在页面上的位置：比这更左的那段路可以拉长
const MARKS = { x: 440, y: 780, w: 800, h: 120 }      // marks.webp 摆在哪
const SHEET = { size: 256, shapes: 6, stages: 4 }     // smoke.webp 怎么排
const MOST = 150                                      // 同时最多几团烟
const CAR = [1018.73, 671.58, 232.35, 185.65]             // 停好的那张图在页面上的框，序列还没取好时先用它；drive_web.py 会报这四个数
const WAIT = 1.6                                      // 序列还没取好时最多等几秒，再等不到就直接停好

const load = async url => {
  const image = new Image()
  image.src = url.href
  await image.decode()
  return image
}

export class Drive {
  /** layers：白边、胎印和后面的烟和车、前面的烟，三张画布；car：停好的那张图；wake：叫外面开始一帧一帧地走 */
  constructor({ trim, floor, air, car, wake }) {
    Object.assign(this, { trim, floor, air, car, wake })
    this.time = 0                      // 序列放到第几秒
    this.state = 'away'                // away 还没来 → moving 开着 → parked 停好了；held 是半路被叫停，停在原地
    this.puffs = []
    this.fog = 1                       // 整片烟还剩几成，叫停时很快淡掉
    this.waited = 0
    this.random = 7
    this.ready = this.fetch().catch(error => { console.error('小车的序列没取到', error); this.broken = true; this.wake() })
  }

  async fetch() {
    const [pack, smoke, marks] = await Promise.all([
      fetch(new URL('img/drive.bin', import.meta.url)).then(answer => { if (!answer.ok) throw new Error(answer.status); return answer.arrayBuffer() }),
      load(new URL('img/smoke.webp', import.meta.url)), load(new URL('img/marks.webp', import.meta.url)),
    ])
    const long = new DataView(pack).getUint32(0, true)
    const table = JSON.parse(new TextDecoder().decode(new Uint8Array(pack, 4, long)))
    Object.assign(this, { table, smoke, marks, length: (table.frames.length - 1) / table.fps })
    for (const frame of [...table.frames, table.still]) frame.shape = this.trace(frame.line)
    if (this.layout) { this.seat(); this.draw() }
    if (this.state === 'parked' || this.gone) return
    const images = Array(table.frames.length)
    let next = 0
    const work = async () => {
      while (next < images.length && !this.gone && this.state !== 'parked') {
        const i = next++
        const { at, size } = table.frames[i]
        images[i] = await createImageBitmap(new Blob([new Uint8Array(pack, 4 + long + at, size)], { type: 'image/webp' }))
      }
    }
    await Promise.all(Array.from({ length: 6 }, work))
    if (this.gone || this.state === 'parked') return images.forEach(image => image?.close())
    this.images = images
    this.wake()
  }

  trace(line) {
    const shape = new Path2D()
    for (let i = 0; i < line.length; i += 2) shape[i ? 'lineTo' : 'moveTo'](line[i], line[i + 1])
    shape.closePath()
    return shape
  }

  /** 页面坐标怎么落到窗口里：和 layout.js 里车的位置、大小对齐。窗口特别宽时，把刹车以前的那段路拉长，车还是从窗口外面进来 */
  resize(layout, density) {
    const { width, height, jeep } = layout
    this.layout = layout
    this.density = Math.min(2, density || window.devicePixelRatio || 1)
    this.scale = jeep.w / PARK.w
    this.left = jeep.x - PARK.x * this.scale
    this.top = jeep.y - PARK.y * this.scale
    this.flat = layout.mode === 'tall' ? .3 : 1        // 竖窗里路只露一条，车进来时别往下掉太多
    const start = jeep.x - (PARK.x - BRAKED) * this.scale
    this.stretch = Math.max(1, (start + 230 * this.scale) / ((BRAKED + 212) * this.scale))
    this.from = Math.max(0, Math.floor(this.top + CEILING * this.scale))
    for (const canvas of [this.trim, this.floor, this.air]) {
      canvas.width = Math.round(width * this.density)
      canvas.height = Math.round((height - this.from + 4) * this.density)
      Object.assign(canvas.style, { top: `${this.from}px`, width: `${width}px`, height: `${height - this.from + 4}px` })
    }
    this.seat()
    this.draw()
  }

  /** 停好的那张图摆在哪 */
  seat() {
    const [x, y, w, h] = this.table?.still.box ?? CAR
    Object.assign(this.car.style, { left: `${this.left + x * this.scale}px`, top: `${this.top + y * this.scale}px`, width: `${w * this.scale}px`, height: `${h * this.scale}px` })
  }

  // ---------- 外面叫的 ----------

  /** 开过来。半路被叫停的接着走 */
  start() {
    if (this.state === 'parked') return
    this.leaving = false
    if (this.state !== 'moving') this.state = this.time > 0 && this.images ? 'moving' : 'coming'
  }

  /** 停在当时的位置，不倒着放；烟很快淡掉 */
  hold() {
    if (this.state === 'moving' || this.state === 'coming') this.state = 'held'
    if (this.puffs.length) this.leaving = true
  }

  /** 直接是停好的样子 */
  park() {
    if (this.state === 'parked') return
    this.state = 'parked'
    this.puffs = []
    this.drop()
    this.draw()
  }

  drop() {
    this.images?.forEach(image => image.close())
    this.images = null
  }

  destroy() {
    this.gone = true
    this.drop()
  }

  /** 走一格。还有东西在动就返回真 */
  step(seconds) {
    if (!this.layout || this.calm === this.layout) return false          // 停好了、烟散完了、画过了，就不再碰画布
    if (this.leaving) {
      this.fog = Math.max(0, this.fog - seconds / .28)
      if (!this.fog) { this.puffs = []; this.leaving = false }
    } else this.fog = Math.min(1, this.fog + seconds / .28)
    if (this.state === 'coming') {
      this.waited += seconds
      if (this.broken || (!this.images && this.waited > WAIT)) { this.park(); return false }
      if (!this.images) return true
      this.state = 'moving'
    }
    if (this.state === 'moving') {
      const before = this.time
      this.time = Math.min(this.length, this.time + seconds)
      this.spray(before, this.time)
      if (this.time >= this.length) { this.state = 'parked'; this.drop() }
    }
    this.drift(seconds)
    this.draw()
    return this.state === 'moving' || this.puffs.length > 0 || Boolean(this.leaving)
  }

  // ---------- 烟 ----------

  dice() {
    this.random = (this.random * 16807) % 2147483647
    return this.random / 2147483647
  }

  /** 从 from 到 to 这一小段里，轮子滑得多厉害就冒多少 */
  spray(from, to) {
    const { frames, fps } = this.table
    const at = to * fps
    const i = Math.min(frames.length - 2, Math.floor(at))
    const [a, b, t] = [frames[i], frames[i + 1], at - i]
    const speed = [(b.pos[0] - a.pos[0]) * fps, (b.pos[1] - a.pos[1]) * fps]
    a.wheels.forEach((wheel, n) => {
      const rear = n < 2
      const slip = mix(wheel[2], b.wheels[n][2], t)
      const bite = clamp01((slip - 2) / 9)
      const rate = bite * (rear ? 46 : 13) + (rear && a.v > 8 ? 7 : 0)       // 没打滑时只带起一点土
      this.owed ??= [0, 0, 0, 0]
      this.owed[n] += rate * (to - from)
      for (; this.owed[n] >= 1; this.owed[n] -= 1) {
        if (this.puffs.length >= MOST) continue
        const [q, r, s] = [this.dice(), this.dice(), this.dice()]
        const thick = bite > .05 ? .24 + .50 * bite ** .7 : .14
        this.puffs.push({
          u: mix(wheel[0], b.wheels[n][0], t) + (q - .5) * .34, v: mix(wheel[1], b.wheels[n][1], t) + (r - .5) * .30, z: .10 + s * .12,
          du: speed[0] * (.16 + .20 * q) + (r - .5) * 1.5, dv: speed[1] * .2 + (s - .5) * 1.1, dz: .35 + .75 * q * (.4 + bite),
          age: 0, life: (bite > .05 ? .95 + 1.05 * r : .55 + .3 * r), size: .20 + .12 * s, grown: (.62 + .62 * q) * (bite > .05 ? .75 + .45 * bite : .6),
          thick, shape: Math.floor(this.dice() * SHEET.shapes), turn: (this.dice() - .5) * .9, spin: (this.dice() - .5) * .7, wave: this.dice() * 6.3,
        })
      }
    })
  }

  drift(seconds) {
    const calm = Math.exp(-2.5 * seconds)
    for (const puff of this.puffs) {
      puff.age += seconds
      puff.du = puff.du * calm + (.22 + .25 * Math.sin(puff.age * 2.3 + puff.wave)) * seconds
      puff.dv *= calm
      puff.dz = puff.dz * Math.exp(-1.7 * seconds) + .22 * seconds
      puff.u += puff.du * seconds
      puff.v += puff.dv * seconds
      puff.z += puff.dz * seconds
      puff.turn += puff.spin * seconds
    }
    this.puffs = this.puffs.filter(puff => puff.age < puff.life)
  }

  /** 地面上的点在页面哪里、那里一米多大。和 drive_path.py 的 page() 同一条式子 */
  spot(u, v, z) {
    const { F, PX, PY, PITCH, RHO, OFF, H } = this.table.view
    const [c, s, near] = [Math.cos(PITCH), Math.sin(PITCH), Math.cos(OFF)]
    const d = (RHO + v) * near
    const h = H - z
    const deep = d * c + h * s
    return [PX + F * RHO * Math.sin(OFF) / (RHO * near * c + H * s) + F * u / deep, PY + F * (h * c - d * s) / deep, F / deep]
  }

  // ---------- 画 ----------

  /** 现在是第几帧、两帧之间走到几成：图用近的那一帧，位置接着往前挪，刷新快的屏幕上也顺 */
  now() {
    const { frames, fps } = this.table
    const at = this.time * fps
    const i = Math.min(frames.length - 1, Math.round(at))
    const other = frames[Math.max(0, Math.min(frames.length - 1, i + Math.sign(at - i)))]
    const t = Math.abs(at - i)
    const x = mix(frames[i].x, other.x, t)
    const last = frames.at(-1)
    const push = Math.min(0, x - BRAKED) * (this.stretch - 1)
    return { i, frame: frames[i], x, dx: x - frames[i].x + push, dy: mix(frames[i].y, other.y, t) - frames[i].y - (frames[i].y - last.y) * (1 - this.flat) }
  }

  /** 把画布的坐标换成页面坐标 */
  aim(canvas) {
    const pen = canvas.getContext('2d')
    pen.setTransform(1, 0, 0, 1, 0, 0)
    pen.clearRect(0, 0, canvas.width, canvas.height)
    const k = this.scale * this.density
    pen.setTransform(k, 0, 0, k, this.left * this.density, (this.top - this.from) * this.density)
    return pen
  }

  draw() {
    if (!this.layout) return
    const parked = this.state === 'parked'
    const car = this.car.style
    const seen = parked ? '' : 'hidden'
    if (car.visibility !== seen) car.visibility = seen
    if (!this.table) return
    const shown = parked ? { frame: this.table.still, dx: 0, dy: 0 } : this.state !== 'away' && this.state !== 'coming' && this.images && this.time > 0 ? this.now() : null
    if (!parked || this.trimmed !== this.layout) {
      const pen = this.aim(this.trim)
      if (shown) {
        pen.translate(shown.dx, shown.dy)
        Object.assign(pen, { fillStyle: '#fbfaf7', strokeStyle: '#fbfaf7', lineWidth: 11, lineJoin: 'round' })
        pen.fill(shown.frame.shape)
        pen.stroke(shown.frame.shape)
      }
      this.trimmed = parked ? this.layout : null
    }
    const pen = this.aim(this.floor)
    this.print(pen, parked)
    const line = shown ? (parked ? this.table.frames.at(-1).pos[1] : shown.frame.pos[1]) : 0
    const far = this.puffs.filter(puff => puff.v > line).sort((a, b) => b.v - a.v)
    const near = this.puffs.filter(puff => puff.v <= line).sort((a, b) => b.v - a.v)
    this.shade(pen)
    this.paint(pen, far)
    if (shown && !parked) {
      const [x, y, w, h] = shown.frame.box
      pen.globalAlpha = 1
      pen.imageSmoothingQuality = 'high'
      pen.drawImage(this.images[shown.i], x + shown.dx, y + shown.dy, w, h)
    }
    if (near.length || !this.clear) this.paint(this.aim(this.air), near)
    this.clear = !near.length
    this.calm = parked && !this.puffs.length ? this.layout : null
  }

  /** 胎印：车滑到哪，露到哪 */
  print(pen, parked) {
    if (this.time <= 0 && !parked) return
    const { x, y, w, h } = MARKS
    let part = 1
    if (!parked) {
      const { wheels } = this.table.frames[Math.min(this.table.frames.length - 1, Math.floor(this.time * this.table.fps))]
      part = clamp01((Math.max(...wheels.slice(0, 2).map(([u, v]) => this.spot(u, v, 0)[0])) - x) / w)
    }
    if (part <= 0) return
    pen.globalAlpha = 1
    pen.globalCompositeOperation = 'source-over'
    pen.drawImage(this.marks, 0, 0, this.marks.naturalWidth * part, this.marks.naturalHeight, x, y, w * part, h)
  }

  /** 烟在地上的影子：很淡的一片，往右后方落，烟才像贴着地 */
  shade(pen) {
    if (!this.puffs.length) return
    if (!this.blur) {
      this.blur = Object.assign(document.createElement('canvas'), { width: 64, height: 64 })
      const ink = this.blur.getContext('2d')
      const fade = ink.createRadialGradient(32, 32, 0, 32, 32, 32)
      for (const [at, alpha] of [[0, 1], [.4, .62], [.75, .16], [1, 0]]) fade.addColorStop(at, `rgb(38 32 30 / ${alpha})`)
      ink.fillStyle = fade
      ink.fillRect(0, 0, 64, 64)
    }
    for (const puff of this.puffs) {
      const [x, y, metre] = this.spot(puff.u + puff.z + .25, puff.v + puff.z * .5, 0)
      const radius = (puff.size + puff.grown * (1 - Math.exp(-2.6 * puff.age))) * metre * 1.2
      pen.globalAlpha = puff.thick * smooth(0, .12, puff.age) * (1 - puff.age / puff.life) ** 1.3 * this.fog * .20
      pen.drawImage(this.blur, x - radius, y - radius * .32, radius * 2, radius * .64)
    }
    pen.globalAlpha = 1
  }

  paint(pen, puffs) {
    const { size, stages } = SHEET
    const { a, b, c, d, e, f } = pen.getTransform()
    for (const puff of puffs) {
      const part = puff.age / puff.life
      const [x, y, metre] = this.spot(puff.u, puff.v, puff.z)
      const radius = (puff.size + puff.grown * (1 - Math.exp(-2.6 * puff.age))) * metre * 1.25
      const strength = puff.thick * smooth(0, .07, puff.age) * (1 - part) ** 1.15 * this.fog
      if (strength < .004) continue
      const [cos, sin] = [Math.cos(puff.turn), Math.sin(puff.turn)]
      pen.setTransform(a * cos, a * sin, -a * sin, a * cos, a * x + e, d * y + f)
      const stage = Math.min(stages - 1.001, .5 + part * 2.7)
      const step = Math.floor(stage)
      const blend = stage - step
      const row = puff.shape * size
      pen.globalAlpha = strength * (1 - blend)
      pen.drawImage(this.smoke, step * size, row, size, size, -radius, -radius, radius * 2, radius * 2)
      pen.globalAlpha = strength * blend
      if (blend > .02) pen.drawImage(this.smoke, (step + 1) * size, row, size, size, -radius, -radius, radius * 2, radius * 2)
    }
    pen.setTransform(a, b, c, d, e, f)
    pen.globalAlpha = 1
  }
}
