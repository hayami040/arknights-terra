// 新汐斯塔：白天的风情街，一人一块路牌。点一个人，火山喷起来，天从火山那边漫成傍晚，灯串从他的牌子牵到有关系的人；再点，走到他的路牌跟前，牌子就是档案。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js。街是 street.js 用显卡画的，头像、字、链接是网页元素，跟着同一个镜头走。
import { clamp01, mix, Run, smooth, Spring } from '../../js/motion.js'
import { arrow, draw, hex, logo } from './hex.js'
import { boxesOf, hitsOf, layoutFor, ropeAt, toWindow } from './layout.js'
import { SCENE } from './scene.js'
import { Sheet } from './sheet.js'
import { Street } from './street.js'

const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const IDLE = 1000 / 30                 // 停稳以后水和灯一秒走三十格就够，省电
const PATIENCE = 2500                  // 直接打开时图还没到，最多等这么久再开场
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENS = 1.7                      // 从池面抬起头来几秒
const LEAVES = .62                     // 扎回池里几秒
const EVENING = 1.15                   // 天色漫过整条街几秒，回到白天快一点
const MORNING = .75
const ERUPTS = 1.7

const make = (tag, props = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), props)
  element.append(...children)
  return element
}
/** 天色从火山口往外漫：dusk 走到几成时，设计稿上这一点变了几成。和 street.js 里的 d 是同一个算式 */
const FRONT = [1.36, .36]
const farFrom = (mode, [x, y]) => {
  const { lens: [f, high, horizon, cx], frame: [, , w, h] } = SCENE[mode]
  const [X, Y, Z] = SCENE.crater
  return Math.hypot(x - cx - f * X / Y, (y - horizon - f * (high - Z) / Y) * 1.2) / (Math.max(w, h) * .86)
}
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const ease = t => t * t * t * (t * (t * 6 - 15) + 10)

export const mount = options => new Town(options)

class Town {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(person => [person.name, person]))
    this.person = null
    this.file = false
    this.near = new Set()
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.breath = 0                    // 停稳以后水和灯的那一轮。它转着不算还在动
    this.lastTime = 0
    this.time = 0                      // 水、烟、灯走到第几秒
    this.calm = 0                      // 它们动得几成
    this.open = new Run(0, OPENS, LEAVES)
    this.dusk = new Run(0, EVENING, MORNING)
    this.erupt = new Run(0, ERUPTS, MORNING)
    this.aim = [new Spring(0, 9), new Spring(0, 9)]       // 走近时对着街上哪一处
    this.sheets = []                   // 正看着的那块大路牌，加上还没收完的
    this.sheet = null
    this.slid = 0                      // 手机上打开档案时，街往左滑开了多少
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const names = data.people.map(person => person.name)
    root.append(this.stage = make('div', { className: 'stage' },
      this.still = make('div', { className: 'still', hidden: true }, make('i'), make('i'), make('i')),
      this.canvas = make('canvas', { className: 'street', ariaHidden: 'true' }),
      this.faces = make('div', { className: 'faces' }),
      this.bonds = make('div', { className: 'bonds' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('i'), make('i'), make('b'), make('span')),
      this.pile = make('div', { className: 'pile' }),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, logo('city'), data.name),
      this.nav = make('nav', { className: 'ways' })))
    this.putBack = make('a', { className: 'leave' }, back(), '回到街上')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.lamps = new Map(names.map(name => [name, Object.assign(new Spring(1, 15), { wait: 0 })]))
    this.glow = new Float32Array(names.length)
    this.seat = new Map(data.people.map(person => [person.name, this.sign(person)]))
    this.faces.append(...[...this.seat.values()].map(seat => seat.link))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [line, hit] = [draw('path', { class: 'line' }), draw('path', { class: 'hit' })]
      button.append(draw('svg', { 'aria-hidden': 'true' }, line, hit))
      this.bonds.append(button)
      return { ...tie, button, line, hit, strong: tie.strength === 1, drawn: new Spring(0, 7), lit: new Spring(0, 18), alpha: 0, wait: 0, hits: 0, seed: Math.random() * 6.28 }
    })
    this.asked = performance.now()
    this.street = Street.create(this.canvas, names, () => { this.apply(); this.wake() })
    if (this.street) this.street.onLost = () => this.plain()
    else this.plain()
    this.seen = () => (document.hidden ? this.rest() : this.stir())
    document.addEventListener('visibilitychange', this.seen)
    this.listen()
  }

  markOf(person) {
    return this.data.sections[person.section]?.mark
  }

  /** 街上一块牌：框和杆子是渲好的，这里只有六边形里的头像和字板上的字 */
  sign(person) {
    const link = make('a', { className: 'token', draggable: false })
    const role = make('span', { textContent: person.role })
    const words = make('div', { className: 'words' }, make('b', { textContent: person.name }), role)
    link.append(hex(person, this.markOf(person), 100), words)
    return { link, role, words }
  }

  /** 没有显卡画布：两张现成图换着用，灯串改成网页里的线，别的照旧 */
  plain() {
    this.street = null
    this.canvas.hidden = true
    this.still.hidden = false
    this.root.dataset.plain = ''
    if (this.layout) { this.placeStill(); this.apply() }
  }

  placeStill() {
    const { mode, s, view } = this.layout
    const { frame: [x, y, w, h] } = SCENE[mode]
    ;['day', 'dusk', 'far'].forEach((when, i) => { this.still.children[i].style.backgroundImage = `url(${new URL(`img/${mode}-still-${when}.webp`, import.meta.url).href})` })
    Object.assign(this.still.style, { left: `${(x - view[0]) * s}px`, top: `${(y - view[1]) * s}px`, width: `${w * s}px`, height: `${h * s}px`, transformOrigin: `${(view[0] - x) * s}px ${(view[1] - y) * s}px` })
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    const calm = instant || this.reducedMotion.matches
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    const mine = this.person ? this.tiesOf(this.person) : []
    this.near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    const evening = this.dusk.value > .5
    this.dusk.to(this.person ? 1 : 0)
    this.erupt.to(this.person ? 1 : 0)
    this.pin()
    if (this.file) this.turnOver(before.file && before.person !== this.person)
    for (const sheet of this.sheets) {
      const on = this.file && sheet.person === this.person
      sheet.run.to(on ? 1 : 0)
      sheet.root.classList.toggle('file', on)
      sheet.root.inert = !on
      if (!on) sheet.wait = 0
    }
    if (this.person) {
      const mode = this.layout?.mode ?? 'wide'
      const { seats } = SCENE[mode]
      const [x, y] = seats[this.person].at
      const daylight = this.dusk.value === 0
      for (const [name, lamp] of this.lamps) {
        const target = this.near.has(name) ? 1 : 0
        // 白天点的：灯本来看不出亮没亮，先全灭；天色漫到哪块，哪块该亮的闪两下亮起来。已经是傍晚：从他那块往外传
        if (daylight && !calm) lamp.set(0)
        if (target === lamp.target) continue
        lamp.wait = calm ? 0 : daylight ? (farFrom(mode, seats[name].at) + FRONT[1] * .55) / FRONT[0] * EVENING : Math.min(.3, Math.hypot(seats[name].at[0] - x, seats[name].at[1] - y) / 3200)
        lamp.to(target)
      }
    }
    for (const [name, { link, role }] of this.seat) {
      const chosen = name === this.person
      link.href = this.href({ person: name, file: chosen })                      // 再点一次就是走到跟前
      link.setAttribute('aria-label', `${name}，${chosen ? '看档案' : this.people.get(name).role}`)
      link.classList.toggle('chosen', chosen)
      role.replaceChildren(...(chosen ? ['档案', arrow()] : [this.people.get(name).role]))
    }
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      if (on) {
        if (tie.drawn.target !== 1) { tie.wait = calm ? 0 : evening ? .10 : .62; if (tie.alpha === 0) tie.drawn.set(0); tie.from = this.person }
        tie.alpha = 1
      }
      tie.on = on
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? 7 : 16                                              // 亮过去慢，灭得快
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
      tie.button.classList.toggle('on', on)
    }
    this.faces.inert = this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (calm) this.jump()
    if (calm && !instant) this.stage.animate([{ opacity: .2 }, { opacity: 1 }], 150)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  /** 不演，直接到最后的样子 */
  jump() {
    for (const run of [this.dusk, this.erupt]) run.set(run.target)
    for (const sheet of this.sheets) {
      sheet.wait = 0
      sheet.run.set(sheet.run.target)
    }
    for (const spring of this.aim) spring.set(spring.target)
    for (const lamp of this.lamps.values()) { lamp.wait = 0; lamp.set(lamp.target) }
    for (const tie of this.tie) { tie.wait = 0; tie.drawn.set(tie.drawn.target) }
    this.clear()
  }

  /** 打开一块大路牌。swap：已经有一块开着，等它先走一步 */
  turnOver(swap) {
    this.sheet = this.sheets.find(sheet => sheet.person === this.person)
    if (!this.sheet) {
      const me = this.people.get(this.person)
      const inside = this.tiesOf(me.name).map(tie => {
        const person = this.people.get(tie.a === me.name ? tie.b : tie.a)
        return { person, mark: this.markOf(person), tie, href: this.href({ person: person.name, file: true }) }
      })
      const beyond = this.data.outside.filter(tie => tie.a === me.name).map(tie => ({ person: { name: tie.b, face: tie.face }, tie, href: this.href({ place: tie.place, person: tie.person ? tie.b : null }), nation: tie.nation }))
      this.sheet = new Sheet({ person: me, mark: this.markOf(me), group: me.section, role: me.role, rows: [...inside, ...beyond], ours: inside.length, data: this.data })
      if (swap) this.sheet.wait = .22
      this.sheets.push(this.sheet)
      this.pile.append(this.sheet.root)
      if (this.layout) this.sheet.resize(this.layout, this.fromOf(me.name))
    }
    const { at } = SCENE[this.layout?.mode ?? 'wide'].seats[this.person]
    const fresh = !this.sheets.some(sheet => sheet !== this.sheet && sheet.run.value > 0)
    this.aim.forEach((spring, i) => (fresh && this.sheet.run.value === 0 ? spring.set(at[i]) : spring.to(at[i])))
  }

  clear() {
    for (const sheet of this.sheets.filter(s => s.run.value === 0 && s.run.target === 0)) {
      sheet.root.remove()
      if (this.sheet === sheet) this.sheet = null
    }
    this.sheets = this.sheets.filter(sheet => sheet.root.isConnected)
    for (const tie of this.tie) if (!tie.on && tie.drawn.still && !tie.button.hidden) { tie.button.hidden = true; tie.alpha = 0 }
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) this.open.set(1)
    this.apply()
    this.wake()
  }

  /** 从哪儿退都是低头扎回池里 */
  exit() {
    this.open.to(0)
    this.point(null)
    this.rest()
    if (this.reducedMotion.matches) this.open.set(1)
    this.wake()
  }

  focus() {
    const target = this.file ? this.sheet.root.querySelector('h2') : this.person ? this.seat.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  resize(width, height, density = 1) {
    const { mode: before } = this.layout ?? {}
    const layout = this.layout = layoutFor(width, height)
    const { mode, s } = layout
    Object.assign(this.stage.style, { width: `${layout.width}px`, height: `${layout.height}px` })
    this.root.classList.toggle('tall', layout.tall)
    this.nav.style.bottom = `${layout.low}px`
    for (const [name, value] of Object.entries({ '--name': layout.name, '--role': layout.role })) this.stage.style.setProperty(name, `${value}px`)
    const { seats, ropes } = SCENE[mode]
    for (const [name, { link, words }] of this.seat) {
      const { at, r, w, h } = seats[name]
      const [x, y] = toWindow(at, layout)
      Object.assign(link.style, { left: `${x}px`, top: `${y}px`, width: `${r * s * 1.739}px`, height: `${r * s * 2}px`, marginLeft: `${-r * s * .8696}px`, marginTop: `${-r * s}px` })
      Object.assign(words.style, { width: `${w * s}px`, height: `${(h - 2) * s}px`, marginLeft: `${-w * s / 2}px`, top: `${(2 * r + 6.5) * s}px` })
    }
    for (const tie of this.tie) {
      const rope = ropes.find(q => (q.a === tie.a && q.b === tie.b) || (q.a === tie.b && q.b === tie.a))
      if (before !== mode) {
        if (tie.string) this.street?.drop(tie.string)
        Object.assign(tie, { rope, hits: hitsOf(rope, mode), depth: [seats[rope.a].y, seats[rope.b].y], string: this.street?.string({ ...rope, strong: tie.strong }) })
      }
      const points = Array.from({ length: 33 }, (_, i) => toWindow(ropeAt(rope, i / 32), layout))
      const d = points.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${(y + 3 * s).toFixed(1)}`).join('')
      tie.line.setAttribute('d', d)
      tie.hit.setAttribute('d', d)
    }
    this.street?.resize(layout.width, layout.height, density, mode)
    if (!this.street) this.placeStill()
    this.pin()
    for (const sheet of this.sheets) sheet.resize(layout, this.fromOf(sheet.person))
    if (this.sheet) this.aim.forEach((spring, i) => spring.set(seats[this.sheet.person].at[i]))
    this.pointed && this.placeSay(this.pointed)
    this.ready ??= Promise.all([...new Set(this.data.people.map(person => person.section))].map(group => Sheet.fetch(group, layout.tall)))
    this.apply()
    this.wake()
  }

  /** 他在街上那块牌，窗口里的圆心和半径 */
  spotOf(name) {
    const { at, r } = SCENE[this.layout.mode].seats[name]
    return [...toWindow(at, this.layout), r * this.layout.s]
  }

  /** 大路牌从哪里长出来：手机上街可能滑开了一截，大路牌是照窗口摆的，扣掉这一截 */
  fromOf(name) {
    const [x, y, r] = this.spotOf(name)
    return [x - this.slid, y, r]
  }

  /** 手机上看档案：街停在滑到的地方不再动，大路牌、标题和按钮都挪到窗口里来 */
  pin() {
    const { root, layout } = this
    const held = Boolean(this.file && layout?.phone)
    if (held || !this.sheets.length) this.slid = held ? root.scrollLeft : 0
    root.classList.toggle('held', held)
    this.pile.style.left = `${this.slid}px`
    for (const part of [this.nav, this.brand]) part.style.translate = held ? `${this.slid}px` : ''
  }

  /** 他的牌连框占的地方，窗口像素 */
  boxesOf(name) {
    return boxesOf(name, this.layout)
  }

  destroy() {
    this.ended = true
    cancelAnimationFrame(this.frame)
    this.rest()
    clearTimeout(this.timer)
    document.removeEventListener('visibilitychange', this.seen)
    this.street?.destroy()
  }

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  linkOf(name) {
    return this.seat.get(name)?.link ?? null
  }

  // ---------- 指到灯串 ----------

  listen() {
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, wait) => {
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.point(tieAt(target)), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target))
    this.root.addEventListener('pointerleave', event => event.pointerType !== 'touch' && aim(null))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, 0))
    this.bonds.addEventListener('click', event => aim(event.target, 0))          // 触屏没有悬停，点一下出字
  }

  /** 指着另一个人，等于指着他和现在这个人之间的那串灯 */
  tieToward(target) {
    const other = [...this.seat].find(([, { link }]) => target && link.contains(target))?.[0]
    return this.person && !this.file && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie) {
    const on = tie && tie.on ? tie : null
    if (on === (this.pointed ?? null)) return
    this.pointed = on
    for (const each of this.tie) each.lit.to(on ? (each === on ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(on))
    if (on) {
      this.say.querySelector('b').textContent = `${on.a}和${on.b}`
      this.say.querySelector('span').textContent = on.summary
      this.placeSay(on)
    }
    this.wake()
  }

  /** 一句概括写在一块小牌上，挂在这串灯底下；底下没空，就用两根细杆夹在灯串上面。不压人，尽量也不压别的灯串。宽的一行放不下就换窄的两行 */
  placeSay(tie) {
    const { layout, say } = this
    const { s, width, height } = layout
    const rope = Array.from({ length: 121 }, (_, i) => toWindow(ropeAt(tie.rope, i / 120), layout))
    const boxes = [...this.seat.keys()].flatMap(name => boxesOf(name, layout))
    const others = this.tiesOf(this.person).filter(each => each !== tie).flatMap(each => Array.from({ length: 31 }, (_, i) => toWindow(ropeAt(each.rope, i / 30), layout)))
    const corners = [[0, 0, 240, 92], [0, height - 64, 190, height]]
    const area = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]))
    const under = (x, left, right) => (x < left - 2 || x > right + 2 ? null : rope.reduce((a, b) => (Math.abs(b[0] - x) < Math.abs(a[0] - x) ? b : a)))
    const [left, right] = [Math.min(...rope.map(p => p[0])), Math.max(...rope.map(p => p[0]))]
    let best = null
    for (const narrow of [false, true]) {
      say.classList.toggle('narrow', narrow)
      const [w, h] = [say.offsetWidth, say.offsetHeight]
      for (let i = 6; i <= 114; i += 6) {
        for (const shift of [0, -.24, .24, -.42, .42]) {
          const x = Math.min(width - w / 2 - 12, Math.max(w / 2 + 12, rope[i][0] + shift * w))
          const pair = [-.36, .36].map(part => under(x + part * w, left, right))
          const wires = pair.every(Boolean) ? pair : Math.abs(rope[i][0] - x) < w / 2 - 8 ? [rope[i]] : null
          if (!wires) continue
          const span = rope.filter(p => Math.abs(p[0] - x) < w / 2 + 4).map(p => p[1])
          for (const below of [true, false]) {
            for (const gap of [14, 26, 42, 62, 86, 114, 146]) {
              const top = below ? Math.max(...span, rope[i][1]) + gap * s : Math.min(...span, rope[i][1]) - gap * s - h
              if (top < 12 || top + h > height - 12) break
              const box = [x - w / 2 - 6, top - 6, x + w / 2 + 6, top + h + 6]
              // 挂绳也别从别人脸上、名字上过
              const cords = wires.reduce((sum, [a, b]) => sum + boxes.reduce((n, q) => n + (a > q[0] && a < q[2] && Math.min(b, top) < q[3] - 3 && Math.max(b, top + h) > q[1] + 3 && (below ? top > q[1] && b < q[3] : top + h < q[3] && b > q[1]) ? 1 : 0), 0), 0)
              const score = boxes.reduce((sum, q) => sum + area(box, q), 0) * 4 + corners.reduce((sum, q) => sum + area(box, q), 0) * 2 + cords * 400 + others.filter(p => p[0] > box[0] && p[0] < box[2] && p[1] > box[1] && p[1] < box[3]).length * 26 + gap * .9 + Math.abs(i - 60) * .4 + Math.abs(shift) * 30 + narrow * 24 + !below * 40
              if (!best || score < best.score) best = { score, x, top, wires, narrow, below, w, h, cords }
            }
          }
        }
      }
    }
    // 正上正下都挤（竖窗左下那几块牌）：挪到旁边空处，斜着牵一根绳到灯串上；中间隔着一块牌，绳就系在那块牌的边上，不从字上过
    const covered = box => boxes.reduce((sum, q) => sum + area(box, q), 0)
    if (!best || best.cords || covered([best.x - best.w / 2, best.top, best.x + best.w / 2, best.top + best.h]) > 4) {
      let aside = null
      for (const narrow of [true, false]) {
        say.classList.toggle('narrow', narrow)
        const [w, h] = [say.offsetWidth, say.offsetHeight]
        for (const i of [60, 40, 80, 24, 96]) {
          const [px, py] = rope[i]
          for (let r = 30; r <= 460; r += 18) {
            for (let k = 0; k < 24; k += 1) {
              const [x, y] = [px + Math.cos(k * .2618) * (r + w / 2), py + Math.sin(k * .2618) * (r + h / 2)]
              const box = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
              if (box[0] < 12 || box[1] < 12 || box[2] > width - 12 || box[3] > height - 12 || covered([box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4]) || corners.some(q => area(box, q))) continue
              const end = [Math.min(box[2] - 10, Math.max(box[0] + 10, px)), Math.min(box[3], Math.max(box[1], py))]
              const long = Math.hypot(end[0] - px, end[1] - py)
              const way = Array.from({ length: 25 }, (_, n) => [mix(px, end[0], n / 24), mix(py, end[1], n / 24)])
              const last = way.findLastIndex(([a, b]) => boxes.some(q => a > q[0] && a < q[2] && b > q[1] && b < q[3]))
              const tied = way[last < 0 ? 0 : Math.min(24, last + 1)]
              const score = long + (last + 1) / 24 * long * .5 + Math.abs(i - 60) * .3 + !narrow * 20 + others.filter(p => p[0] > box[0] && p[0] < box[2] && p[1] > box[1] && p[1] < box[3]).length * 12
              if (!aside || score < aside.score) aside = { score, x, top: box[1], w, h, narrow, from: tied, end }
            }
          }
        }
      }
      if (aside) best = aside
    }
    say.classList.toggle('narrow', best.narrow)
    Object.assign(say.style, { left: `${best.x - best.w / 2}px`, top: `${best.top}px` })
    const [cx, cy] = [best.x - best.w / 2, best.top]
    const cords = best.from ? [[best.from, best.end]] : best.wires.map(([x, y]) => (best.below ? [[x, y + 3 * s], [x, best.top]] : [[x, best.top + best.h], [x, y + 3 * s]]))
    say.querySelectorAll('i').forEach((line, k) => {
      line.hidden = !cords[k]
      if (!cords[k]) return
      const [[ax, ay], [bx, by]] = cords[k]
      Object.assign(line.style, { left: `${ax - cx - .75}px`, top: `${ay - cy}px`, height: `${Math.hypot(bx - ax, by - ay)}px`, transform: `rotate(${-Math.atan2(bx - ax, by - ay)}rad)` })
    })
  }

  // ---------- 每一帧 ----------

  wake() {
    if (this.ended) return
    this.rest()
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    // 图齐了才开场：直接打开、刷新的时候，不对着一片青绿把开场演完
    const waiting = Boolean(this.street && !this.street.loaded && this.open.target && this.open.value < 1 && performance.now() - this.asked < PATIENCE)
    let busy = waiting
    const wait = part => {
      const spring = part.drawn ?? part
      if (part.wait > 0) {
        part.wait -= seconds
        busy = true
      } else if (spring.step(seconds)) busy = true
    }
    for (const run of [...(waiting ? [] : [this.open]), this.dusk, this.erupt, ...this.sheets, ...this.aim]) if (run.step(seconds)) busy = true
    for (const lamp of this.lamps.values()) wait(lamp)
    for (const tie of this.tie) { wait(tie); if (tie.lit.step(seconds)) busy = true }
    this.clear()
    this.flow(seconds)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.stir()
  }

  /** 水、烟、灯往前走一点 */
  flow(seconds) {
    if (this.reducedMotion.matches) return
    this.calm = Math.min(1, this.calm + seconds / 1.2)
    this.time += seconds
  }

  /** 停稳以后，水、喷泉、烟、羊、灯接着动。窗口看不见时停下 */
  stir() {
    if (this.breath || this.frame || this.ended || document.hidden || this.reducedMotion.matches || !this.street?.loaded || this.open.value < 1) return
    let last = 0
    const beat = now => {
      this.breath = requestAnimationFrame(beat)
      if (last && now - last < IDLE - 3) return
      this.flow(last ? Math.min(.1, (now - last) / 1000) : 0)
      last = now
      this.paint()
    }
    this.breath = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.breath)
    this.breath = 0
  }

  /** 现在镜头看得见设计稿的哪一块：开场从池面抬起来，看档案时走近那块牌 */
  lookAt() {
    const { layout } = this
    const { view: full, pool } = layout
    const lift = ease(this.open.value)
    // 池面那一块按窗口的宽高比收，不拉变形
    const w = Math.max(pool[2], pool[3] * full[2] / full[3]) * .8
    const start = [pool[0] + pool[2] / 2 - w / 2, pool[1] + pool[3] / 2 - w * full[3] / full[2] / 2, w]
    const zoom = Math.exp(mix(Math.log(start[2]), Math.log(full[2]), lift))
    const slid = (full[2] - zoom) / (full[2] - start[2])
    let view = [mix(full[0], start[0], slid), mix(full[1], start[1], slid), zoom, zoom * full[3] / full[2]]
    const near = Math.max(0, ...this.sheets.map(sheet => sheet.near))
    if (near > 0) {
      const { frame } = SCENE[layout.mode]
      const { hub: [hx, hy] } = layout.sign
      const big = mix(1, .5, near)
      const [w2, h2] = [view[2] * big, view[3] * big]
      const goal = [this.aim[0].value - (hx + this.slid) / layout.width * w2, this.aim[1].value - hy / layout.height * h2].map((v, i) => Math.min(frame[i] + frame[i + 2] - [w2, h2][i], Math.max(frame[i], v)))
      // 一边走近一边把那块牌移到头牌的位置：缩放是匀的，看着才像走过去
      const part = (1 - big) / .5
      view = [mix(view[0], goal[0], part), mix(view[1], goal[1], part), w2, h2]
    }
    return { view, near, lift }
  }

  apply() {
    if (!this.layout) return
    const { layout, faces, bonds } = this
    const { view, near, lift } = this.lookAt()
    this.view = view
    this.closeness = near
    // 头像和字跟着同一个镜头走
    const k = layout.view[2] / view[2]
    const move = k === 1 && view[0] === layout.view[0] && view[1] === layout.view[1] ? 'none' : `translate3d(${(layout.view[0] - view[0]) * layout.s * k}px, ${(layout.view[1] - view[1]) * layout.s * k}px, 0) scale(${k})`
    const arrive = smooth(.45, .85, this.open.value)
    faces.style.transform = move
    bonds.style.transform = move
    faces.style.opacity = arrive * (1 - smooth(0, .34, near))
    faces.style.visibility = near < .34 ? 'visible' : 'hidden'
    bonds.style.visibility = near < .34 && lift === 1 ? 'visible' : 'hidden'
    this.say.style.opacity = 1 - smooth(0, .2, near)
    const words = smooth(.62, 1, this.open.value)
    this.brand.style.opacity = words
    this.nav.style.opacity = words
    // 牌面暗下来，字才换成浅的：看天色漫到没有、灯亮没亮
    const reached = at => smooth(0, 1, (this.dusk.value * FRONT[0] - farFrom(layout.mode, at)) / FRONT[1])
    for (const [name, { link }] of this.seat) link.classList.toggle('off', reached(SCENE[layout.mode].seats[name].at) * (1 - this.lamps.get(name).value) > .5)
    this.root.classList.toggle('dusk', reached([layout.view[0] + 60, layout.view[1] + layout.view[3] - 30]) > .5)
    for (const sheet of this.sheets) sheet.apply(smooth(.3, .9, this.open.value))
    if (!this.street) {
      this.still.style.transform = move
      this.still.children[1].style.opacity = this.dusk.value
      this.still.lastChild.style.opacity = near
      for (const tie of this.tie) tie.line.style.opacity = tie.on || tie.alpha ? smooth(0, .6, tie.drawn.value) : 0
    }
    this.paint()
  }

  paint() {
    if (!this.street?.loaded) return
    const { open, dusk, erupt } = this
    let i = 0
    // 灯管刚亮那一下会闪两下
    for (const { value, target } of this.lamps.values()) this.glow[i++] = clamp01(target && value < .97 ? value * (.72 + .28 * Math.cos(value * 26)) : value)
    this.street.draw({
      view: this.view, dusk: dusk.value, erupt: erupt.value, lamps: this.glow, time: this.time, stir: this.reducedMotion.matches ? 0 : 1,
      ropes: this.tie.filter(tie => tie.alpha > 0).map(tie => {
        const { drawn: { value }, lit, rope } = tie
        const reach = tie.on ? (tie.from === rope.a ? [0, value] : [1 - value, 1]) : [0, 1]
        return { ...rope, string: tie.string, strong: tie.strong, depth: tie.depth, reach, seed: tie.seed, lit: Math.max(0, lit.value), alpha: (tie.on ? 1 : value) * (lit.value < 0 ? 1 + lit.value * .58 : 1) * (1 - smooth(0, .4, this.closeness)) }
      }),
      veil: 1 - smooth(.02, .42, open.value), blur: this.closeness, deep: [.2, .612, .604],
    })
  }
}
