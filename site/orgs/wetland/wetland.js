// 泽地部族：送葬那一夜的水面。六个人在船上、冰上、木篱前，灯亮着就是有关系；再点一次，水面封冻，裂开一个洞，档案在底下的黑水里。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面。摆位在 layout.js，水和冰在 water.js。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { layoutOf } from './layout.js'
import { still, Water } from './water.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const DRIFT = 1000 / 32                // 停稳以后水面还轻轻动，一秒约三十格就够
const SEATS = ['远山', '提丰', '麦哲伦', '拉瑟', '寒檀', '埃克提尔尼尔']          // 灯亮的先后，也是 Tab 的次序：长船左到右、灵舟、冰上、木篱前。和 water.js 里六张灯光一一对应
const COLD = new Set(['寒檀', '埃克提尔尼尔'])          // 他们那里是冰和月光照着的雪，不是灯
/** 开场 1.5 秒里，谁先谁后（秒） */
const OPENING = 1.5
/** 打开档案 1.1 秒里，谁先谁后（秒） */
const FILING = 1.1
// 旧酒壶上的两句祝祷，FD-ST6 终有一日：远山在空村水边看见的那只。它是拉瑟的，是从商队的话推断的，所以只放字，不写是谁的
const FLASK = { of: '拉瑟', lines: ['给予黑森林以神圣的纯净，', '行人啊找回自己天真的视线，洞察命运的眼睛。', '给予我的故乡以长久的宁静，', '族人啊梦野如雪落无声。'] }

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
const stroke = (d, size = 16) => draw('svg', { viewBox: '0 0 16 16', width: size, height: size, class: 'stroke', 'aria-hidden': 'true' }, draw('path', { d }))
const back = () => stroke('M10 3 5 8l5 5')
const file = name => new URL(name, import.meta.url).href
const onward = () => { const arrow = stroke('M6 3l5 5-5 5', 14); arrow.classList.add('arrow'); return arrow }
let ids = 0

const BIOS = await loadBios('wetland')          // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new View(options)

class View {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.order = [...SEATS.filter(name => this.people.has(name)), ...data.people.map(p => p.name).filter(name => !SEATS.includes(name))]
    this.person = null
    this.file = false
    this.frame = 0                     // 不是 0 就是还在动；停稳以后水面自己的轻轻晃不算在内，那是 drift
    this.drift = 0
    this.lastTime = 0
    this.time = 0
    this.open = new Run(0, OPENING, .6)
    this.filed = new Run(0, FILING, .7)
    this.turn = new Run(1, .5)         // 档案里换人：旧的字淡掉，新的从上往下揭开
    this.seen = new Spring(0, 9)       // 夜里那幅画取到了没有
    this.ring = new Run(1, .75)        // 选中的人脚下散开的一圈水纹
    this.ringAt = [0, 0]
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.canvas = make('canvas', { className: 'water', ariaHidden: 'true' }),
      this.faces = make('div', { className: 'faces' }),          // 人在前：Tab 先走到六个人，再走到线；画面上线垫在人下面，见样式
      this.ties = make('div', { className: 'bonds' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, make('span', { className: 'deer', ariaHidden: 'true' }), data.name),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '回到船队')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.face = new Map(this.order.map(name => {
      const person = this.people.get(name)
      const link = make('a', { className: `face${COLD.has(name) ? ' cold' : ''}`, draggable: false }, this.hex(person, true),
        make('span', { className: 'tag' }, make('b', { textContent: name }), make('i', { className: 'from', textContent: person.from ?? '' }), make('i', { className: 'more', ariaHidden: 'true' }, '档案', stroke('M6 3l5 5-5 5', 12))))
      this.faces.append(link)
      return [name, { link, lit: new Spring(1, 11), warm: new Spring(0, 14) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button' })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [shade, core, bright, hit] = ['shade', 'core', 'bright', 'hit'].map(name => draw('path', { class: name }))
      button.append(draw('svg', { 'aria-hidden': 'true' }, shade, core, bright, hit))
      this.ties.append(button)
      return { ...tie, button, shade, core, bright, hit, near: new Spring(1, 12), grown: new Spring(0, 9), hits: 0, forward: true }
    })
    try {
      this.water = Water.on(this.canvas, [.184, .231, .267])          // 推进最后化成的底色，和名单里的 colour 一样
    } catch (error) {
      console.warn('泽地部族：水面画不出来，换成静止的图', error)
      this.water = null
    }
    if (!this.water) {
      root.dataset.plain = ''
      this.canvas.replaceWith(this.picture = make('img', { className: 'water', alt: '', draggable: false }), this.pool = make('div', { className: 'pool' }))
    }
    this.watch = () => (document.hidden ? this.rest() : this.stir())
    document.addEventListener('visibilitychange', this.watch)
    this.listen()
  }

  /** 六边形头像；没有官方头像的自己人用萨米的鹿首，家外面的人是空的六边形 */
  hex(person, large = false) {
    const box = [0, 0, 100, 115.47]
    const outer = hexagon(box)
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    const id = `wetland-${ids += 1}`
    const inside = draw('g', { 'clip-path': `url(#${id})` })
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })), inside)
    if (person?.face) inside.append(draw('path', { d: outer, class: 'back' }), draw('image', { href: file(`people/${encodeURIComponent(person.name)}.webp`), x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    else {
      inside.append(draw('path', { d: outer, class: this.people.has(person.name) ? 'dark' : 'blank' }))
      if (this.people.has(person.name)) inside.append(draw('image', { href: file('badge.svg'), x: 19, y: 26, width: 62, height: 62, 'clip-path': `url(#${id})` }))
    }
    if (large) {
      const glow = `${id}-glow`
      picture.prepend(draw('linearGradient', { id: glow, x1: .75, y1: .2, x2: .1, y2: 1 }, draw('stop', { offset: .45, class: 'none' }), draw('stop', { offset: 1, class: 'lamp' })))
      inside.append(draw('path', { d: outer, fill: `url(#${glow})`, class: 'under' }))          // 灯在他左边脚下，从那一角照暖一点
    }
    inside.append(draw('path', { d: outer, class: 'edge' }))
    return picture
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file: wanted = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(wanted && this.person)
    this.point(null)
    const jump = instant || this.reducedMotion.matches
    const mine = this.person ? this.tiesOf(this.person) : this.tie
    const near = new Set(this.person ? [this.person, ...mine.flatMap(tie => [tie.a, tie.b])] : this.order)
    if (this.file && (this.written !== this.person || !before.file)) this.fill(before.file && this.filed.value > .7 && !jump)
    this.filed.to(this.file ? 1 : 0)
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      face.lit.to(near.has(name) ? 1 : 0)
      face.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开档案
      face.link.setAttribute('aria-label', [name, this.people.get(name).from, chosen && '打开档案'].filter(Boolean).join('，'))
      face.link.classList.toggle('chosen', chosen)
      if (chosen) face.warm.to(0)
    }
    for (const tie of this.tie) {
      const on = mine.includes(tie)
      tie.near.to(on ? 1 : 0)
      if (on) tie.button.hidden = false
      if (this.person && on && tie.grown.value < .02) tie.forward = tie.a === this.person          // 从他那一头长出去
      tie.grown.to(this.person && on ? 1 : 0)
      tie.button.tabIndex = on && !this.file ? 0 : -1
    }
    if (this.person && this.person !== before.person && !this.file && this.place && !COLD.has(this.person)) {
      this.ringAt = this.place.people[this.person].lamp
      this.ring.set(jump ? 1 : 0).to(1)
    }
    this.faces.inert = this.ties.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    if (this.person) this.putBack.href = this.href({ person: this.person })
    this.root.toggleAttribute('data-file', this.file)
    if (jump) for (const part of this.parts) part.set(part.target)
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
    if (this.reducedMotion.matches) this.open.set(0)
    this.point(null)
    this.wake()
  }

  focus() {
    this.waiting = this.file && this.sheet.style.visibility !== 'visible'          // 还蒙着的字浏览器不给焦点，等它露出来
    if (this.waiting) return
    const target = this.file ? this.page.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  resize(width, height, density = 1) {
    this.size = [width, height]
    this.place = layoutOf(width, height)
    const { people, file: box, tall, scale } = this.place
    const { root } = this
    root.dataset.shape = box.stacked ? (box.small ? 'small' : 'stacked') : 'wide'
    root.toggleAttribute('data-large', scale >= 1.15)
    root.toggleAttribute('data-tight', !box.stacked && height < 800)
    for (const [name, { link }] of this.face) {
      const { x, y, size } = people[name]
      link.style.cssText = `--size: ${size.toFixed(1)}px; transform: translate(${x.toFixed(1)}px, ${(y - size * .57735).toFixed(1)}px) translateX(-50%)`
    }
    const [left, top, right, bottom] = box.inner
    this.sheet.style.cssText = `left: ${left}px; top: ${top}px; width: ${right - left}px; height: ${bottom - top}px; --face: ${box.face}px; --read: ${box.read}px; --small: ${box.small ? 14 : Math.max(14, Math.round(box.read * .875))}px`
    this.routeTies()
    if (this.water) {
      this.water.resize(width, height, Math.min(2, density))
      if (this.shape !== tall) {
        this.shape = tall
        this.seen.set(this.water.ready[tall ? 'tall' : 'wide'] ? 1 : 0)
        this.water.fetch(tall).then(() => { if (this.shape === tall) { this.seen.to(1); if (this.reducedMotion.matches) this.seen.set(1); this.wake() } }, () => this.lost())
        this.water.fetchIce().then(() => this.wake(), () => {})
      }
    } else {
      this.picture.src = still(tall)
      const { picture } = this.place
      this.picture.style.cssText = `left: ${picture.left}px; top: ${picture.top}px; width: ${picture.width}px; height: ${picture.height}px`
      const [l, t, r, b] = box.box
      this.pool.style.cssText = `left: ${l}px; top: ${t}px; width: ${r - l}px; height: ${b - t}px`
    }
    this.fit()
    this.apply()
  }

  /** 图没取到：底色留着，人和线照样看得见 */
  lost() {
    console.warn('泽地部族：夜里那幅画没取到')
  }

  destroy() {
    this.gone = true
    cancelAnimationFrame(this.frame)
    this.rest()
    clearTimeout(this.timer)
    document.removeEventListener('visibilitychange', this.watch)
    this.water?.destroy()
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 头像连名字占的框 */
  faceBox(name) {
    const { box, label } = this.place.people[name]
    return [Math.min(box[0], label[0]), box[1], Math.max(box[2], label[2]), label[3]]
  }

  /** 八条线一次都绕好：首屏它们同时都在，选了人也还是走这几道 */
  routeTies() {
    const [width, height] = this.size
    const { people } = this.place
    const round = ({ x, y, size }) => [x, y, size * .62]
    const done = []
    const long = tie => Math.hypot(people[tie.a].x - people[tie.b].x, people[tie.a].y - people[tie.b].y)
    for (const tie of [...this.tie].sort((a, b) => long(a) - long(b))) {
      const blocks = this.order.flatMap(name => {
        const own = name === tie.a || name === tie.b
        return own ? [{ box: people[name].label, cost: .9 }] : [{ box: round(people[name]), cost: 3 }, { box: people[name].label, cost: 3 }]
      })
      const ends = [tie.a, tie.b].map(name => round(people[name]))
      const { curve, hits } = route([people[tie.a].x, people[tie.a].y], [people[tie.b].x, people[tie.b].y], { blocks, view: [12, 12, width - 12, height - 12], others: done, ends, straight: .22 })
      done.push(curve)
      Object.assign(tie, { curve, hits, from: edgeOf(curve, ends[0], 'from'), to: edgeOf(curve, ends[1], 'to') })
      tie.hit.setAttribute('d', piece(curve, tie.from, tie.to))
    }
  }

  // ---------- 指到线 ----------

  listen() {
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, point, wait) => {
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.point(tieAt(target), point), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    const warm = target => {
      for (const { link, warm: heat } of this.face.values()) heat.to(!this.file && link.contains(target) ? 1 : 0)
      this.wake()
    }
    this.root.addEventListener('pointerover', event => {
      if (event.pointerType === 'touch') return
      aim(event.target, [event.clientX, event.clientY])
      warm(event.target)
    })
    this.root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      aim(event.target, undefined, 0)
      warm(event.target)
    })
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))          // 触屏没有悬停，点一下出字
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return this.person && !this.file && other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie, near) {
    const on = tie && !this.file && tie.near.target === 1 ? tie : null
    this.ties.toggleAttribute('data-hot', Boolean(on))
    for (const other of this.tie) other.button.classList.toggle('hot', other === on)
    const { say } = this
    if (!on) return say.classList.remove('shown')
    say.firstChild.textContent = `${on.a}和${on.b}`
    say.lastChild.textContent = on.summary
    const along = (t, n) => Array.from({ length: n }, (_, i) => pointOn(t.curve, mix(t.from, t.to, (i + 1) / (n + 1))))
    const box = element => { const r = element.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] }
    const avoid = [
      ...this.order.map(name => ({ box: this.faceBox(name), cost: 8 })), ...[this.brand, this.nav].map(e => ({ box: box(e), cost: 5 })),
      ...this.tie.filter(t => t !== on && t.near.target === 1).flatMap(t => along(t, 18).map(([x, y]) => ({ box: [x - 5, y - 5, x + 5, y + 5], cost: .3 }))),
    ]
    const { left, top } = placeCaption({ points: along(on, 25), avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 档案 ----------

  /** 写上现在这个人。swap：洞已经开着，旧的那份留一会儿淡掉 */
  fill(swap) {
    const me = this.people.get(this.person)
    const bio = BIOS[me.name]
    const read = readingOf('wetland', me.name)
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), onward()))
    const inside = this.tiesOf(me.name).map(tie => {
      const other = this.people.get(tie.a === me.name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === me.name).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const ties = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups: ties, arrow: onward(), opened: () => this.mark() })
    // 介绍、关系、酒壶在同一个盒子里往下滚，盒子不出黑水
    const list = make('div', { className: 'list', tabIndex: bio ? 0 : -1 }, ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), ...ties, ...(rest ? [rest] : []),
      ...(me.name === FLASK.of ? [make('figure', { className: 'flask' }, make('img', { src: file('img/flask.webp'), alt: '水底一只旧酒壶', width: 300, height: 450, draggable: false }), make('p', {}, ...FLASK.lines.map(line => make('span', { textContent: line }))))] : []))
    if (bio) Object.assign(list, { role: 'region', ariaLabel: `${me.full}的档案` })
    for (const title of list.querySelectorAll('h3')) title.classList.toggle('named', title.textContent.startsWith('《'))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, stroke(side === 'down' ? 'M3 6l5 5 5-5' : 'M3 10l5-5 5 5'))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const page = make('div', { className: 'page' },
      make('div', { className: 'who' }, this.hex(me, true), make('div', {}, make('h2', { textContent: me.full, tabIndex: -1 }), make('i', { className: 'from', textContent: me.from ?? '' }), make('p', { textContent: me.why }))),
      make('div', { className: 'scroll' }, list, more('up'), more('down')))
    this.mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; this.mark() }, { passive: true })
    this.ghost?.remove()
    this.ghost = null
    if (swap && this.page) {
      this.ghost = this.page
      this.ghostFrom = this.shown ?? 1          // 还没揭完又换人：从它现在露出来多少接着淡
      this.ghost.inert = true
      this.ghost.setAttribute('aria-hidden', 'true')
      this.ghost.classList.add('ghost')
      this.turn.set(0).to(1)
    } else {
      this.page?.remove()
      this.turn.set(1)
    }
    this.page = page
    this.list = list
    this.basics = factsOf(bio)
    this.sheet.append(page)
    this.written = this.person
    const { top } = read
    this.fit()
    list.scrollTop = top
    this.mark()
  }

  /** 基础档案写在头像和介绍底下；矮窗里那一栏会碰到左下角的碎冰，竖窗、手机里没有那一栏，就挪到单子的最上面 */
  fit() {
    const { page, list, basics } = this
    if (!page) return
    if (basics) {
      const who = page.querySelector('.who')
      if (this.place.file.stacked || this.root.hasAttribute('data-tight')) list.prepend(basics)
      else who.append(basics)
    }
    this.mark()
  }

  // ---------- 每一帧 ----------

  get parts() {
    return [this.open, this.filed, this.turn, this.seen, this.ring, ...[...this.face.values()].flatMap(face => [face.lit, face.warm]), ...this.tie.flatMap(tie => [tie.near, tie.grown])]
  }

  wake() {
    if (this.gone) return
    this.rest()
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = this.parts.map(part => part.step(seconds)).some(Boolean)
    this.time += seconds
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.stir()
  }

  /** 都停稳了：水面、灯火自己轻轻动。看不见、系统要求少动的时候停 */
  stir() {
    if (this.drift || this.frame || !this.water || !this.size || document.hidden || this.reducedMotion.matches || !this.open.value) return
    let last = 0
    const beat = time => {
      this.drift = requestAnimationFrame(beat)
      if (time - last < DRIFT - 2) return
      this.time += last ? Math.min(.1, (time - last) / 1000) : 0
      last = time
      this.paint()
    }
    this.drift = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.drift)
    this.drift = 0
  }

  apply() {
    if (!this.size) return
    const calm = this.reducedMotion.matches
    const t = this.open.value * OPENING
    const f = this.filed.value * FILING
    const there = smooth(.25, .8, t)
    this.brand.style.opacity = this.nav.style.opacity = there
    const above = 1 - smooth(.06, .30, f)          // 霜盖过来，人和线退掉
    this.faces.style.opacity = this.ties.style.opacity = above
    this.faces.style.visibility = this.ties.style.visibility = above ? '' : 'hidden'
    this.order.forEach((name, i) => {
      const { link, lit } = this.face.get(name)
      const come = smooth(.50 + i * .07, .78 + i * .07, t)
      link.style.opacity = come * mix(.3, 1, lit.value)
      const read = smooth(.58 + i * .07, .94 + i * .07, t)
      link.style.setProperty('--read', calm || read === 1 ? '200%' : `${(read * 130 - 30).toFixed(1)}%`)
    })
    const grow = smooth(.85, OPENING, t)
    for (const tie of this.tie) {
      if (tie.near.still && !tie.near.value) { tie.button.hidden = true; continue }
      const { curve, from, to } = tie
      const middle = (from + to) / 2
      const d = grow === 1 ? piece(curve, from, to) : piece(curve, from, mix(from, middle, grow)) + piece(curve, mix(to, middle, grow), to)          // 开场时从两头往中间长
      tie.core.setAttribute('d', d)
      tie.shade.setAttribute('d', d)
      const g = tie.grown.value
      tie.bright.setAttribute('d', tie.forward ? piece(curve, from, mix(from, to, g)) : piece(curve, mix(to, from, g), to))
      tie.bright.style.opacity = g ? 1 : 0
      tie.button.style.opacity = tie.near.value * (grow ? 1 : 0)
    }
    // 档案：先是头像和名字，再一行行往下。只用遮罩和透明度，字本身不扭
    const shown = smooth(.68, FILING, f) * smooth(.30, 1, this.turn.value)
    this.shown = shown
    this.sheet.style.visibility = f > .5 ? 'visible' : 'hidden'
    if (this.waiting && f > .5) this.focus()
    if (this.page) this.reveal(this.page, calm ? 1 : shown, calm ? shown : 1)
    if (this.ghost) {
      const left = (1 - smooth(0, .36, this.turn.value)) * this.ghostFrom * smooth(.68, FILING, f)
      this.ghost.style.opacity = left
      this.ghost.style.transform = calm ? '' : `translateY(${(1 - left) * 6}px)`
      if (this.turn.value === 1) { this.ghost.remove(); this.ghost = null }
    }
    if (!this.water) {
      this.picture.style.opacity = smooth(0, .5, t)
      this.pool.style.opacity = smooth(.3, .8, f)
      this.root.style.setProperty('--ice', smooth(0, .4, f))
    }
    this.root.toggleAttribute('data-iced', f > .24)
    this.paint()
  }

  reveal(page, down, opacity) {
    page.style.opacity = opacity
    page.style.setProperty('--down', `${(down * 125 - 25).toFixed(1)}%`)
    page.toggleAttribute('data-whole', down === 1)
  }

  paint() {
    const { water, place, time } = this
    if (!water || !place) return
    const calm = this.reducedMotion.matches
    const t = this.open.value * OPENING
    const f = this.filed.value * FILING
    const lights = this.order.slice(0, 6).map((name, i) => {
      const { lit, warm } = this.face.get(name)
      const flicker = calm || COLD.has(name) ? 1 : 1 + .035 * Math.sin(time * (2.1 + i * .37) + i * 2) + .02 * Math.sin(time * (5.3 + i * .9))
      return smooth(.45 + i * .08, .70 + i * .08, t) * (lit.value + warm.value * .35) * flicker
    })
    const seen = this.seen.value
    water.draw({
      tall: place.tall, picture: place.picture, time: calm ? 0 : time,
      show: smooth(0, calm ? 1 : .38, t) * seen,
      wave: calm ? 0 : (1 - smooth(0, .62, t)) + (1 - seen) * .6,
      calm: calm ? 0 : 1,
      rune: calm ? 0 : clamp01((t - .70) / .70),
      lights, ring: [...this.ringAt, this.ring.value, 1 - smooth(.35, 1, this.ring.value)],
      freeze: calm ? Number(f > 0) : smooth(0, .40, f),
      from: this.person ? place.people[this.person].lamp : [this.size[0] / 2, this.size[1] / 2],
      open: calm ? Number(f > 0) : clamp01((f - .38) / .50),
      turn: calm ? 0 : smooth(0, .2, this.turn.value) * (1 - smooth(.45, 1, this.turn.value)),
      hole: place.file.hole, stacked: place.file.stacked,
    })
  }
}
