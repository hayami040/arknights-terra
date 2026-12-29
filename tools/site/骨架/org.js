// 骨架：一家界面最少要有的东西，三层都走得通、自测都过得了，但没有任何设计。拿它接通框架，再把画面换成这一家自己的。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。

import { placeCaption } from '../../js/caption.js'
import { mix, Run, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const RADIUS = 40                      // 头像半径

const make = (tag, props = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), props)
  element.append(...children)
  return element
}
const draw = (tag, attributes = {}, ...children) => {
  const element = document.createElementNS(SVG, tag)
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value)
  element.append(...children)
  return element
}
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))

export const mount = options => new View(options)

class View {
  /** root 空容器；data 是 site/data/orgs/<代号>.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.lastTime = 0
    this.open = new Run(0, 1.2, .4)    // 开场
    this.filed = new Spring(0, 9)      // 档案打开几成
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '收起档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.face = new Map(data.people.map(person => {
      const link = make('a', { className: 'face', draggable: false }, this.hex(person), make('span', { textContent: person.name }))
      this.faces.append(link)
      return [person.name, { link, pale: new Spring(0, 13) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [core, hit] = [draw('path', { class: 'core' }), draw('path', { class: 'hit' })]
      button.append(draw('svg', { 'aria-hidden': 'true' }, core, hit))
      this.ties.append(button)
      return { ...tie, button, core, hit, drawn: new Spring(0, 8), hits: 0 }
    })
    this.listen()
  }

  /** 六边形头像；没有官方头像的用这一家自己的徽记底，这里先空着 */
  hex(person) {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (!person?.face) return picture.append(draw('path', { d: outer, class: 'blank' })), picture
    const id = `hex-${Math.random().toString(36).slice(2, 9)}`
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })),
      draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }),
      draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    return picture
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    if (this.file) this.fill()
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.filed.to(this.file ? 1 : 0)
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      face.pale.to(this.person && !near.has(name) ? 1 : 0)
      face.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开档案
      face.link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      face.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      tie.drawn.to(on ? 1 : 0)
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (this.person && !this.file) this.routeTies()
    if (instant || this.reducedMotion.matches) for (const spring of this.springs) spring.set(spring.target)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) this.open.set(1)
    this.apply()
    this.wake()
  }

  exit() {
    this.open.to(0)
    this.point(null)
    this.wake()
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他，什么都没选落在标题上 */
  focus() {
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  resize(width, height) {
    this.size = [width, height]
    const count = this.face.size
    let i = 0
    this.spots = new Map([...this.face.keys()].map(name => {
      const angle = (i++ / count - .25) * Math.PI * 2
      return [name, [width / 2 + Math.cos(angle) * width * .34, height * .52 + Math.sin(angle) * height * .3]]
    }))
    for (const [name, { link }] of this.face) {
      const [x, y] = this.spots.get(name)
      link.style.transform = `translate(${x}px, ${y}px) translate(-50%, -${RADIUS * 1.15}px)`
    }
    if (this.person && !this.file) this.routeTies()
    this.apply()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  faceBox(name) {
    const [x, y] = this.spots.get(name)
    return [x - RADIUS, y - RADIUS * 1.15, x + RADIUS, y + RADIUS * 1.15 + 28]
  }

  routeTies() {
    const [width, height] = this.size
    const done = []
    for (const tie of this.tiesOf(this.person)) {
      const blocks = [...this.face.keys()].filter(name => name !== tie.a && name !== tie.b).map(name => ({ box: this.faceBox(name), cost: 3 }))
      const ends = [tie.a, tie.b].map(name => [...this.spots.get(name), RADIUS])
      const { curve, hits } = route(this.spots.get(tie.a), this.spots.get(tie.b), { blocks, view: [20, 20, width - 20, height - 20], others: done, ends })
      done.push(curve)
      Object.assign(tie, { curve, hits, from: edgeOf(curve, ends[0], 'from'), to: edgeOf(curve, ends[1], 'to') })
    }
  }

  // ---------- 指到线 ----------

  listen() {
    let timer = 0
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, point, wait) => {
      clearTimeout(timer)
      timer = setTimeout(() => this.point(tieAt(target), point), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))          // 触屏没有悬停，点一下出字
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return this.person && !this.file && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie, near) {
    if (!tie || tie.drawn.target !== 1) return this.say.classList.remove('shown')
    const { say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.from, tie.to, (i + 1) / 26)))
    const avoid = [...[...this.face.keys()].map(name => ({ box: this.faceBox(name), cost: 8 })), ...[this.brand, this.nav].map(e => ({ box: [e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight], cost: 5 }))]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 档案 ----------

  fill() {
    const me = this.people.get(this.person)
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : [])))
    const inside = this.tiesOf(me.name).map(tie => {
      const other = this.people.get(tie.a === me.name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === me.name).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    this.sheet.replaceChildren(
      make('div', { className: 'who' }, this.hex(me), make('h2', { textContent: me.full, tabIndex: -1 }), make('p', { textContent: me.why })),
      make('div', { className: 'list', tabIndex: -1 }, make('ul', {}, ...inside), make('ul', { className: 'beyond' }, ...beyond)))
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.filed, ...[...this.face.values()].map(face => face.pale), ...this.tie.map(tie => tie.drawn)]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = [this.open, ...this.springs].map(part => part.step(seconds)).some(Boolean)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  apply() {
    if (!this.size) return
    const filed = this.filed.value
    const there = smooth(0, .7, this.open.value)
    this.brand.style.opacity = this.nav.style.opacity = there
    this.faces.style.opacity = there * (1 - smooth(0, .5, filed))
    this.sheet.style.opacity = smooth(.3, 1, filed)
    this.sheet.style.transform = `translateY(${(1 - filed) * 40}px)`
    for (const { link, pale } of this.face.values()) link.style.opacity = mix(1, .3, pale.value)
    for (const tie of this.tie) {
      if (tie.button.hidden) continue
      if (tie.drawn.still && !tie.drawn.value) { tie.button.hidden = true; continue }
      const d = piece(tie.curve, tie.from, mix(tie.from, tie.to, tie.drawn.value))
      tie.core.setAttribute('d', d)
      tie.hit.setAttribute('d', d)
    }
  }
}
