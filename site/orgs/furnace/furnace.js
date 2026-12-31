// 卡兹戴尔城的界面：从上往下看一座烧着的熔炉，属于这座城的人围着它 → 点一个人，火压下去，火星从他长到有关系的人 → 再点，从火里还出写着他的那一页纸。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
// 每样东西都由几个弹簧和进度推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn } from '../../js/wires.js'
import { CORE, layoutFor, NAMES, pathsFor } from './layout.js'
import { Fire, REACH } from './fire.js'
import { Paper } from './paper.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const GROW = .12               // 选中的人放大多少；再大会碰到旁边人的名字
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const OPENING = 1.5                 // 开场几秒，下面 apply 里都按秒写
const FLAKES = 11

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
const url = path => new URL(path, import.meta.url).href
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
const picture = (name, className = '') => make('img', { className, src: url(`img/${name}.webp`), alt: '', draggable: false, decoding: 'async' })
const chance = seed => { const v = Math.sin(seed * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v) }

const BIOS = await loadBios('furnace')          // 每个人的介绍，见 docs/人物档案/做法.md

export function mount(options) {
  return new Furnace(options)
}

class Furnace {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.places = Object.fromEntries(data.people.filter(p => p.where).map(p => [p.name, p.where]))
    this.person = null
    this.file = false
    this.hot = null                                    // 指着哪条线
    this.lastTime = 0
    this.frame = 0
    this.clock = 0

    this.open = new Run(0, OPENING, .65)
    this.rush = new Run(0, .24, .3)                    // 退出时火从炉心涨满几成：外壳很快就淡出，要赶在它前面
    this.press = new Spring(0, 13)                     // 火压下去几成
    this.filed = new Spring(0, 9)                      // 炉口让到一边几成
    this.page = new Run(0, .62, .44)                   // 纸还原了几成
    this.turn = new Run(0, .5, .3)                     // 换人时旧页烧掉几成
    this.ink = new Run(0, .4, .11)                     // 字
    this.fly = new Run(0, .42, .5)                     // 纸灰从炉心飞到纸那里几成
    this.way = 'grow'
    this.content = null                                // 字写的是谁
    this.sheetOf = null                                // 最上面那页纸是谁的
    this.turning = null                                // 正在换成谁
    this.paths = new Map()                             // 谁 → 他的线怎么绕

    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.stage = make('div', { className: 'pit', ariaHidden: 'true' }),
      this.gloom = make('div', { className: 'gloom', ariaHidden: 'true' }),
      this.world = make('div', { className: 'world' },
        this.groups = make('div', { className: 'groups' }),
        this.bonds = make('div', { className: 'bonds' }),
        this.seats = make('div', { className: 'seats' })),
      this.canvas = make('canvas', { className: 'paper' }),
      this.sheet = make('article', { className: 'file' }),
      this.draft = make('div', { className: 'file draft', ariaHidden: 'true', inert: true }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, make('img', { className: 'soft', src: url('img/title-soft.webp'), alt: '', draggable: false }), make('img', { className: 'sharp', src: url('title.svg'), alt: '', draggable: false }), make('span', { className: 'spoken', textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
      this.blaze = make('div', { className: 'blaze', ariaHidden: 'true' }, make('canvas', { width: 900, height: 900 }), make('div', { className: 'flat' })),
    )
    this.fire = make('canvas', { className: 'fire' })
    this.flame = Fire.create(this.fire)
    this.putBack = make('a', { className: 'leave' }, back(), '收起这一页')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.group = new Map(NAMES.map(key => {
      const label = make('span', { textContent: data.sections[key].name })
      this.groups.append(label)
      return [key, label]
    }))
    this.seat = new Map(data.people.map(person => [person.name, this.makeSeat(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.paper = Paper.create(this.canvas)
    this.sheet.classList.toggle('bare', !this.paper)
    this.draft.classList.toggle('bare', !this.paper)
    this.listen()
  }

  hex(person, className = 'hex') {
    const art = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' })
    const outer = hexagon([0, 0, 100, 115.47])
    if (!person) {
      art.append(draw('path', { d: outer, class: 'unknown' }))
      return art
    }
    const id = `coal-${Math.random().toString(36).slice(2, 9)}`
    art.append(draw('clipPath', { id }, draw('path', { d: outer })))
    if (person.face) {
      art.append(draw('path', { d: outer, class: 'back' }),
        draw('image', { href: url(`people/${encodeURIComponent(person.name)}.webp`), x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice', 'clip-path': `url(#${id})` }))
    } else {
      art.classList.add('plate')
      const kind = person.state === 'dead' ? 'dead' : person.state === 'away' ? 'cold' : 'warm'
      art.append(draw('image', { href: url(`img/plate-${kind}.webp`), x: 0, y: 0, width: 100, height: 115.47, preserveAspectRatio: 'none', 'clip-path': `url(#${id})` }))
    }
    art.append(draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    return art
  }

  makeSeat(person) {
    const art = this.hex(person)
    art.append(draw('path', { d: hexagon([-9, -10.4, 109, 125.9]), class: 'focus' }))
    const label = make('span', { className: 'label' }, make('b', { textContent: person.name }), ...(person.where ? [make('i', { textContent: person.where })] : []), make('em', {}, '看这一页', arrow()))
    const link = make('a', { className: `seat ${person.state ?? 'here'}`, draggable: false }, art, label)
    this.seats.append(link)
    return { link, art, label, where: label.querySelector('i'), person: person.name, pale: new Spring(0, 13), chosen: new Spring(0, 14), touched: new Spring(0, 9), late: 0 }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const lines = ['under', 'core', 'beads', 'more', 'hit'].map(name => draw('path', { class: name }))
    const head = draw('circle', { class: 'head', r: 0 })
    button.append(draw('svg', { 'aria-hidden': 'true' }, ...lines, head))
    this.bonds.append(button)
    return { ...tie, button, lines, head, hit: lines[4], drawn: new Spring(0, 8), heat: new Spring(0, 16), curve: null, from: tie.a, hits: 0 }
  }

  // ---------- 换到哪个画面 ----------

  /** 外壳叫的：现在该看谁、档案打没打开。instant 时不演 */
  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    this.moveFocus(before)
  }

  enter(instant = false) {
    this.inside = true
    if (instant || this.reducedMotion.matches || this.ready) return this.unfold(instant)
    // 炉口的底图还没解好：先停在满屏的火上等一下，不然火缩回去露出来的是一片黑
    Promise.race([this.stage.querySelector('.lit').decode().catch(() => {}), new Promise(done => setTimeout(done, 600))]).then(() => { if (this.inside) this.unfold() })
  }

  unfold(instant = false) {
    this.open.to(1)
    this.rush.to(0)
    if (instant || this.reducedMotion.matches) {
      this.open.set(1)
      this.rush.set(0)
    }
    this.wake()
    this.flicker()
  }

  exit() {
    this.inside = false
    this.open.to(0)
    if (this.reducedMotion.matches) this.open.set(0)
    else this.rush.to(1)
    this.heatUp(null)
    this.wake()
  }

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 每样东西该往哪去 */
  retarget() {
    const { person, file } = this
    const ties = person ? this.tiesOf(person) : []
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    this.press.to(person && !file ? 1 : 0)
    this.filed.to(file ? 1 : 0)
    this.fly.to(file ? 1 : 0)
    for (const seat of this.seat.values()) {
      seat.pale.to(!file && person && !near.has(seat.person) ? 1 : 0)
      seat.chosen.to(!file && seat.person === person ? 1 : 0)
    }
    for (const tie of this.tie) {
      const on = !file && ties.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 10.5 : 9.5) : 15
    }
    if (person && !file) this.routeTies(person)
  }

  /** 这个人的线各怎么绕。算过的记着，窗口变了重算 */
  pathsOf(person) {
    let known = this.paths.get(person)
    if (!known) {
      const fixed = [[this.boxOf(this.brand), 1], [this.boxOf(this.nav), 1], [this.openBox(person), .6]].filter(([box]) => box).map(([box, cost]) => ({ box, cost }))
      known = pathsFor(this.layout, person, this.tiesOf(person), fixed)
      this.paths.set(person, known)
    }
    return known
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    const next = [...this.people.keys()].find(name => !this.paths.has(name))
    if (!next || this.preparing) return
    this.preparing = true
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    idle(() => {
      this.preparing = false
      if (!this.root.isConnected || this.gone) return
      if (this.frame) return setTimeout(() => this.prepare(), 150)          // 画面正在动，别抢这一帧
      this.pathsOf(next)
      this.prepare()
    })
  }

  routeTies(person) {
    for (const [tie, { curve, hits, ends }] of this.pathsOf(person)) {
      const forward = tie.from === person
      tie.curve = forward ? curve : [...curve].reverse()
      tie.ends = forward ? ends : [...ends].reverse()
      tie.hits = hits                                  // 自测要看：有没有从别人底下过
    }
  }

  boxOf(element) {
    if (!element.offsetWidth) return null
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  /** 选中的人名字底下那句“看这一页”占的地方 */
  openBox(name) {
    if (this.places[name]) return null                 // 有去处那行小字的，这句就写在那一行上
    const { label } = this.layout.seat.get(name)
    const middle = (label[0] + label[2]) / 2
    return [middle - 40, label[3], middle + 40, label[3] + 20]
  }

  // ---------- 链接、读屏、焦点 ----------

  describe() {
    const { person, file } = this
    for (const seat of this.seat.values()) {
      const chosen = seat.person === person
      const who = this.people.get(seat.person)
      seat.link.href = this.href({ person: seat.person, file: chosen && !file })
      seat.link.tabIndex = file ? -1 : 0
      seat.link.setAttribute('aria-label', `${seat.person}，${this.data.sections[who.section].name}${who.where ? `，${who.where}` : ''}${chosen ? '，看这一页' : ''}`)
      seat.link.classList.toggle('chosen', chosen && !file)
    }
    this.world.inert = file
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.putBack.hidden = !file
    if (file) this.putBack.href = this.href({ person })
    this.sheet.inert = !file
  }

  /** 键盘焦点跟着画面走：打开档案落在名字上，收起来落回他身上 */
  moveFocus(before) {
    if (before.person === this.person && before.file === this.file) return
    this.focusWanted = this.file ? 'file' : this.person ?? 'top'
    if (!this.file) this.settleFocus()
  }

  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    const held = document.activeElement
    if (wanted === 'file') {
      // 字还没露出来的时候浏览器不给焦点，等它露出来再给，见 applyFile()
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return
      this.focusWanted = null
      return this.sheet.querySelector('h2').focus({ preventScroll: true })
    }
    this.focusWanted = null
    if (wanted === 'top') {
      if (held && this.root.contains(held) && held.offsetParent && held.tabIndex >= 0 && !this.nav.contains(held)) return
      return this.brand.focus({ preventScroll: true })
    }
    const { link } = this.seat.get(wanted)
    if (held !== link) link.focus({ preventScroll: true })
  }

  focus() {
    this.focusWanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  // ---------- 指到线 ----------

  listen() {
    const { root } = this
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    let timer = 0
    let near = null
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(timer)
      timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => {
      if (event.pointerType !== 'touch') aim(tieAt(event.target), [event.clientX, event.clientY])
    })
    root.addEventListener('pointerleave', () => aim(null))
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(timer)
      this.heatUp(tieAt(event.target))
    })
    this.bonds.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)      // 触屏没有悬停，点一下出字
    })
    // 换人时从点中的那一行烧起
    this.sheet.addEventListener('click', event => {
      const row = event.target.closest?.('.list a')
      if (row) this.struck = row.getBoundingClientRect()
    })
    root.addEventListener('dragstart', event => event.preventDefault())
    this.seen = () => this.flicker()
    document.addEventListener('visibilitychange', this.seen)
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const link = target.closest?.('.seat')
    const other = link && [...this.seat.values()].find(seat => seat.link === link)?.person
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file || (tie && tie.drawn.target !== 1)) tie = null
    this.hot = tie
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie, point)
    this.wake()
  }

  placeSay(tie, point) {
    const { layout, say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const [from, to] = [edgeOf(tie.curve, tie.ends[0], 'from'), edgeOf(tie.curve, tie.ends[1], 'to')]
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(from, to, (i + 1) / 26)))
    const near = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const pad = (box, by) => [box[0] - by, box[1] - by, box[2] + by, box[3] + by]
    const avoid = []
    for (const [name, at] of layout.seat) {
      const cost = near.has(name) ? 8 : 2.4
      avoid.push({ box: pad(at.hex, name === this.person ? at.r * .2 + 4 : 4), cost }, { box: pad(at.label, 3), cost })
    }
    if (this.openBox(this.person)) avoid.push({ box: this.openBox(this.person), cost: 6 })
    for (const group of Object.values(layout.groups)) avoid.push({ box: group.box, cost: 3 })
    for (const box of [this.boxOf(this.brand), this.boxOf(this.nav)]) if (box) avoid.push({ box, cost: 6 })
    const spot = placeCaption({ points, avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  // ---------- 纸上写什么 ----------

  /** 把一个人的那一页写进 into，返回这页纸该摆在哪、多大。same：现在开着的就是他（换窗口大小） */
  write(name, into, same = false) {
    const { data, layout } = this
    const person = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('furnace', name, same)
    const row = (other, tie, href, beyond) => {
      const link = make('a', { className: tie.strength === 1 ? 'strong' : '', draggable: false },
        this.hex(other), make('b', { textContent: other?.name ?? tie.b }), make('span', { textContent: tie.summary }))
      if (beyond) link.dataset.nation = tie.nation ?? ''
      if (href) {
        link.href = href
        if (beyond) link.append(make('i', { textContent: tie.nation }))
        link.append(arrow())
      }
      return make('li', {}, link)
    }
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), tie, this.href({ person: other, file: true }))
    })
    // 没写是哪国人的没有地方可去：不画箭头，也不是链接
    const beyond = data.outside.filter(tie => tie.a === name).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie, tie.place ? this.href({ place: tie.place, person: tie.person ? tie.b : null }) : null, true))
    const ties = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups: ties, arrow: arrow(), opened: () => { this.resettle(); mark() } })
    // 基础档案写在左栏；竖窗的左栏横在最上面，放进去就把正文挤没了，改放在单子开头，跟着一起滚
    const facts = [factsOf(bio)].filter(Boolean)
    const tall = layout.mode === 'tall'
    const list = make('div', { className: 'list', tabIndex: bio ? 0 : -1 }, ...(tall ? facts : []), ...(bio ? [storyOf(bio, data, BIOS._words)] : []), ...ties, ...(rest ? [rest] : []))
    if (bio) Object.assign(list, { role: 'region', ariaLabel: `${person.real ?? name}的档案` })
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    into.replaceChildren(
      make('div', { className: 'who' }, make('div', { className: 'portrait' }, this.hex(person, 'hex large')), make('h2', { textContent: name, tabIndex: -1 }),
        ...(person.real ? [make('b', { textContent: person.real })] : []), ...(person.where ? [make('i', { textContent: person.where })] : []), make('p', { textContent: person.why }), ...(tall ? [] : facts)),
      make('div', { className: 'scroll' }, list, more('up'), more('down')),
    )
    const box = this.boxFor(into)
    list.scrollTop = read.top
    mark()
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    return box
  }

  /** 纸多大：宽是定好的，高跟着字走，长的到顶就在纸里滚 */
  boxFor(into) {
    const { room, mode } = this.layout
    into.style.maxHeight = `${room.bottom - room.top}px`
    into.style.maxWidth = `${room.right - room.left}px`
    into.style.width = mode === 'tall' ? `${room.right - room.left}px` : ''
    const [w, h] = [into.offsetWidth, into.offsetHeight]
    const x = room.left + (room.right - room.left - w) / 2
    const y = mode === 'tall' ? room.top : room.top + (room.bottom - room.top - h) / 2
    return [Math.round(x), Math.round(y), w, h]
  }

  fill(name) {
    const same = this.content === name
    this.content = name
    this.contentBox = this.write(name, this.sheet, same)
    Object.assign(this.sheet.style, { left: `${this.contentBox[0]}px`, top: `${this.contentBox[1]}px` })
  }

  /** 点开“另外几人”以后字变多了，纸没到顶就跟着长高 */
  resettle() {
    if (this.turning) return
    this.sheetBox = this.contentBox = this.boxFor(this.sheet)
    Object.assign(this.sheet.style, { left: `${this.contentBox[0]}px`, top: `${this.contentBox[1]}px` })
    this.apply()
  }

  measure(name) {
    const box = this.write(name, this.draft)
    this.draft.replaceChildren()
    return box
  }

  seedOf(name) {
    return 3 + [...this.people.keys()].indexOf(name) * 1.7
  }

  // ---------- 窗口 ----------

  resize(width, height, density) {
    this.layout = layoutFor(width, height, { seats: this.data.people.reduce((all, p) => {
      const key = p.seat ?? p.section
      ;((all[key] ??= {})[p.ring] ??= [])[p.place] = p.name
      return all
    }, {}), places: this.places })
    const { layout, root, brand, stage } = this
    const { u, core, shape, mode } = layout
    root.style.setProperty('--u', u)
    root.dataset.mode = mode
    if (stage.dataset.mode !== mode) {
      stage.dataset.mode = mode
      this.finer = false
    }
    const [w, h] = shape.picture.map(v => v * u)
    // 底图有两种大小：画面上用不着那么细的窗口拿小的，省显存；窗口变大了再换大的，不换回来
    const finer = this.finer || w * density > shape.picture[0] * 1.35
    if (!stage.firstChild || stage.firstChild.dataset.mode !== mode || finer !== this.finer) {
      this.finer = finer
      const lit = picture(`pit-${mode}-lit${finer ? '' : '-m'}`, 'lit')
      lit.dataset.mode = mode
      this.low = picture(`pit-${mode}-low${finer ? '' : '-m'}`, 'low')
      this.ready = false
      lit.decode().catch(() => {}).then(() => { this.ready = true })
      stage.replaceChildren(lit, this.low, this.fire)
    }
    Object.assign(stage.style, { width: `${w}px`, height: `${h}px`, left: `${(width - w) / 2}px`, top: `${(height - h) / 2}px` })
    // 火的画布比火盘大一圈，火舌和火星才有地方去
    const [fw, fh] = [core.rx * REACH.side * 2, core.ry * (REACH.up + REACH.down)]
    Object.assign(this.fire.style, { left: `${core.x - fw / 2 - (width - w) / 2}px`, top: `${core.y - core.ry * REACH.up - (height - h) / 2}px`, width: `${fw}px`, height: `${fh}px` })
    this.flame?.resize(fw, fh, density)
    this.flame?.still(this.blaze.firstChild, 3)
    Object.assign(brand.style, { left: `${layout.brand.left}px`, top: `${layout.brand.top}px`, height: `${layout.brand.height}px` })
    Object.assign(this.blaze.style, { left: `${core.x - core.rx}px`, top: `${core.y - core.ry}px`, width: `${core.rx * 2}px`, height: `${core.ry * 2}px` })
    this.blazeCover = 1.06 * Math.hypot(Math.max(core.x, width - core.x) / core.rx, Math.max(core.y, height - core.y) / core.ry)          // 放到多大，火盘盖得住窗口的四个角
    for (const [key, label] of this.group) {
      const at = layout.groups[key]
      label.hidden = !at
      if (at) Object.assign(label.style, { left: `${at.x}px`, top: `${at.y}px`, fontSize: `${at.size}px` })
    }
    for (const [name, seat] of this.seat) {
      const at = layout.seat.get(name)
      Object.assign(seat.link.style, { left: `${at.x}px`, top: `${at.y}px` })
      seat.link.style.setProperty('--r', `${at.r}px`)
      seat.link.style.setProperty('--type', `${at.type}px`)
      seat.label.style.top = `${at.top - at.y}px`
      const fromTop = Math.min(at.t, 1 - at.t) * 2                 // 从正上方往两边，依次亮起来
      seat.late = at.ring === 'fire' ? .62 : (at.ring === 'in' ? .62 : .88) + fromTop * .32
    }
    if (this.paper) this.paper.resize(width, height, density)
    if (this.content) {
      this.turning = null
      this.turn.set(0)
      this.fill(this.file ? this.person : this.content)
      this.sheetOf = this.content
      this.sheetBox = this.contentBox
    }
    this.paths.clear()
    if (this.person && !this.file) this.routeTies(this.person)
    this.prepare()
    if (this.hot) this.placeSay(this.hot)
    this.apply()
  }

  // ---------- 每一帧 ----------

  wake() {
    if (this.frame || this.gone) return
    this.frame = requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.clock += seconds
    const busy = this.advance(seconds)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  get springs() {
    return [this.press, this.filed, this.fly, ...[...this.seat.values()].flatMap(s => [s.pale, s.chosen, s.touched]), ...this.tie.flatMap(t => [t.drawn, t.heat])]
  }

  advance(seconds) {
    this.turnPages()
    for (const seat of this.seat.values()) if (seat.touched.value > .98) seat.touched.to(0)
    let busy = false
    for (const thing of [this.open, this.rush, this.page, this.turn, this.ink, ...this.springs]) busy = thing.step(seconds) || busy
    return busy || this.waiting
  }

  /** 纸和字现在该往哪走。画面上永远最多两页：上面一页在烧，底下一页等着 */
  turnPages() {
    const wanted = this.file ? this.person : null
    if (wanted) {
      if (!this.sheetOf || (this.sheetOf !== wanted && !this.turning && this.page.value < .3)) {
        this.fill(wanted)
        this.sheetOf = wanted
        this.sheetBox = this.contentBox
        if (this.page.value === 0) this.way = 'grow'
      } else if (!this.turning && this.sheetOf !== wanted) {
        this.turning = { to: wanted, box: this.measure(wanted), from: this.strikeAt() }
        this.turn.there = .5
        this.turn.set(0).to(1)
      } else if (this.turning && this.turning.to !== wanted) {
        // 烧到一半又点了别人：洞还小就直接换掉底下那页，不然先快快烧完这一次
        if (this.turn.value < .3 && this.content !== this.turning.to) {
          if (wanted === this.sheetOf) this.turn.to(0)
          else Object.assign(this.turning, { to: wanted, box: this.measure(wanted) })
        } else this.turn.there = .2
      } else if (this.turning) this.turn.to(1)
      if (this.filed.value > .66) this.page.to(1)
    } else {
      if (this.page.value === 1) this.way = 'edge'
      if (this.turning) this.turn.there = .2
      this.page.to(0)
      if (this.page.value === 0 && this.sheetOf && !this.turning) this.sheetOf = this.content = null
    }
    if (this.turning) {
      if (this.turn.value === 0 && this.turn.target === 0) this.turning = null
      else if (this.ink.value === 0 && this.content !== this.turning.to && this.turn.value > .42) this.fill(this.turning.to)
      if (this.turning && this.turn.value === 1) {
        if (this.content !== this.turning.to) this.fill(this.turning.to)
        this.sheetOf = this.turning.to
        this.sheetBox = this.contentBox
        this.turning = null
        this.turn.set(0)
      }
    }
    const written = wanted && this.content === wanted && (!this.turning || this.turning.to === wanted)
    this.ink.to(written && this.page.value > .34 ? 1 : 0)
    this.waiting = Boolean(wanted) && (this.ink.target === 0 || this.page.target === 0 || Boolean(this.turning)) || (!wanted && Boolean(this.sheetOf))
  }

  /** 从哪里烧起：点中的那一行；不是点来的（键盘、后退）就从左边靠火的地方 */
  strikeAt() {
    const [x, y, w, h] = this.sheetBox
    const hit = this.struck
    this.struck = null
    return hit ? [clamp01((hit.left + Math.min(180, hit.width * .3) - x) / w) - .5, clamp01((hit.top + hit.height / 2 - y) / h) - .5] : [-.5, .05]
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    this.turning = null
    this.turn.set(0)
    if (this.file) {
      if (this.content !== this.person) this.fill(this.person)
      this.sheetOf = this.person
      this.sheetBox = this.contentBox
      this.page.set(1)
      this.ink.set(1)
    } else {
      this.page.set(0)
      this.ink.set(0)
      this.sheetOf = this.content = null
    }
    this.way = 'grow'
    this.waiting = false
    this.apply()
    if (fade) for (const layer of [this.world, this.canvas, this.sheet]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 160, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const { layout } = this
    const opened = this.open.value * OPENING
    const filed = this.filed.value
    const press = this.press.value
    // 开场：镜头从满屏的火里往后退，炉心钉在原处不动，里圈先露、外圈后露；火、炉子、人用同一个倍数，谁也不会错开
    // 打开档案时整座炉子让到一边
    const rush = this.rush.value
    const near = this.blazeCover ** (1 - (1 - (1 - clamp01((opened - .05) / .95)) ** 2.5) * (1 - rush ** 1.4))
    const { x, y, zoom } = layout.shift
    const [kx, ky] = [(layout.core.x - layout.c[0]) * (1 - near), (layout.core.y - layout.c[1]) * (1 - near)]
    const moved = `translate(${(x * filed).toFixed(2)}px, ${(y * filed).toFixed(2)}px) scale(${mix(1, zoom, filed).toFixed(5)})${near > 1.0002 ? ` translate(${kx.toFixed(2)}px, ${ky.toFixed(2)}px) scale(${near.toFixed(5)})` : ''}`
    this.stage.style.transform = moved
    this.dim()
    if (this.burnt !== press) this.burn()
    // 满屏时是一种平的火色（和推进的最后一屏一样），退开以后看得见一团团的火，再换成炉心里那团活的
    const lit = Math.max(1 - smooth(.40, .64, opened), smooth(.2, .7, rush))
    this.blaze.style.visibility = lit > .001 ? 'visible' : 'hidden'
    this.blaze.style.opacity = lit.toFixed(3)
    this.blaze.style.transform = `scale(${near.toFixed(4)})`
    this.blaze.lastChild.style.opacity = Math.max(1 - smooth(.05, .28, opened), smooth(.6, 1, rush)).toFixed(3)

    this.gloom.style.opacity = filed.toFixed(3)
    const people = (1 - smooth(.02, .5, filed)) * (1 - smooth(0, .55, rush))
    this.world.style.visibility = people > .002 ? 'visible' : 'hidden'
    this.world.style.transform = filed > 0 || near > 1.0002 ? moved : ''
    this.world.style.opacity = people.toFixed(3)
    for (const seat of this.seat.values()) this.applySeat(seat, opened)
    if (this.named !== opened) for (const label of this.group.values()) label.style.opacity = smooth(1.0, 1.3, opened).toFixed(3)
    this.named = opened
    for (const tie of this.tie) this.applyTie(tie, 1 - smooth(0, .22, filed))
    this.applyFile()
    const named = smooth(1.1, 1.5, opened)
    this.brand.firstChild.style.opacity = (smooth(1.0, 1.2, opened) * (1 - smooth(.35, 1, named))).toFixed(3)
    this.brand.children[1].style.opacity = smooth(.2, 1, named).toFixed(3)
    this.nav.style.opacity = (smooth(1.0, 1.4, opened) * (1 - smooth(0, .4, rush))).toFixed(3)
  }

  applySeat(seat, opened) {
    const come = settle((opened - seat.late) / .24)
    const pale = seat.pale.value
    const { chosen, touched } = seat
    // 没变的不写：一次只动几个人，二十六个人每帧都写一遍，样式就要全部重算
    const now = `${come} ${pale} ${chosen.value} ${touched.value}`
    if (seat.now === now && seat.laid === this.layout) return
    Object.assign(seat, { now, laid: this.layout })
    const away = this.layout.seat.get(seat.person).ring === 'out'
    seat.link.style.visibility = come > .004 ? 'visible' : 'hidden'
    seat.link.style.opacity = come.toFixed(3)
    seat.link.style.zIndex = pale > .5 ? 1 : 3                     // 线走在变淡的人上面、亮着的人下面
    seat.art.style.transform = `scale(${((away ? 1 : mix(1.15, 1, come)) * (1 + GROW * chosen.value)).toFixed(4)})`
    seat.art.style.opacity = mix(1, .35, pale).toFixed(3)
    seat.label.style.opacity = mix(1, .66, pale).toFixed(3)
    seat.label.style.transform = `translate(-50%, ${(chosen.value * GROW * this.layout.seat.get(seat.person).r * (seat.person === this.layout.soul ? 0 : 1)).toFixed(2)}px)`
    const heat = Math.max(chosen.value, touched.value).toFixed(3)
    if (seat.heated !== heat) seat.link.style.setProperty('--heat', seat.heated = heat)
    seat.label.lastChild.style.opacity = smooth(.4, 1, chosen.value).toFixed(3)
    if (seat.where) seat.where.style.opacity = (1 - smooth(0, .6, chosen.value)).toFixed(3)
  }

  applyTie(tie, graph) {
    const { drawn, curve } = tie
    const shown = Boolean(drawn.value * graph > .004 && curve)
    if (tie.button.hidden === shown) tie.button.hidden = !shown
    if (!shown) return
    const now = `${drawn.value} ${drawn.target} ${tie.heat.value} ${graph} ${this.person}`
    if (tie.now === now && tie.laid === curve) return
    if (tie.laid !== curve) tie.edges = [edgeOf(curve, tie.ends[0], 'from', 2), edgeOf(curve, tie.ends[1], 'to', 2)]
    Object.assign(tie, { now, laid: curve })
    const [start, end] = tie.edges
    const outward = tie.from === this.person || !this.person
    // 从现在看着的这个人出发，往对方长过去；换人时从旧人那头熄掉
    const d = outward ? piece(curve, start, mix(start, end, drawn.value)) : piece(curve, mix(end, start, drawn.value), end)
    for (const line of tie.lines) line.setAttribute('d', d)
    const heat = tie.heat.value
    const lift = (1 + Math.max(0, heat) * .45).toFixed(3)
    if (tie.lift !== lift) tie.button.style.setProperty('--lift', tie.lift = lift)
    tie.button.style.opacity = (graph * Math.min(1, drawn.value * 5) * (1 + Math.min(0, heat) * .68)).toFixed(3)
    // 头上那颗最亮，到了就融进对方的边里，对方的边亮一下
    const running = drawn.target === 1 ? smooth(.02, .12, drawn.value) * (1 - smooth(.95, .998, drawn.value)) : 0
    const [x, y] = pointOn(curve, outward ? mix(start, end, drawn.value) : mix(end, start, drawn.value))
    tie.head.setAttribute('cx', x.toFixed(1))
    tie.head.setAttribute('cy', y.toFixed(1))
    tie.head.setAttribute('r', (running * (tie.strength === 1 ? 5.5 : 3.6)).toFixed(2))
    if (drawn.target === 1 && drawn.value > .955 && !tie.landed && this.person) {
      tie.landed = true
      if (drawn.velocity > .05) this.seat.get(tie.a === this.person ? tie.b : tie.a).touched.to(1)
    } else if (drawn.target === 0) tie.landed = false
  }

  applyFile() {
    const { layout, sheet, paper } = this
    const [page, ink] = [this.page.value, this.ink.value]
    sheet.style.visibility = ink > .001 ? 'visible' : 'hidden'
    sheet.style.opacity = ink > .001 ? Math.min(1, paper ? ink * 1.6 : ink).toFixed(3) : 0
    // 火过了哪里，哪里的字才露出来：从上往下
    const reach = ink * 142 - 30
    sheet.style.maskImage = ink < 1 && this.ink.target === 1 ? `linear-gradient(to bottom, #000 ${reach.toFixed(1)}%, transparent ${(reach + 28).toFixed(1)}%)` : ''
    if (this.focusWanted === 'file' && this.file) this.settleFocus()
    if (!paper) return
    const flying = this.fly.value > .01 && this.fly.value < .99
    const any = page > 0 || flying
    this.canvas.style.visibility = any ? 'visible' : 'hidden'
    if (!any || !(this.sheetBox)) return
    const pages = []
    if (this.turning && this.turn.value > 0) {
      pages.push({ box: this.turning.box, at: page, way: this.way, seed: this.seedOf(this.turning.to) })
      pages.push({ box: this.sheetBox, at: Math.max(.0001, 1 - this.turn.value), way: 'from', from: this.turning.from, seed: this.seedOf(this.sheetOf), burning: true })
    } else pages.push({ box: this.sheetBox, at: page, way: this.way, seed: this.seedOf(this.sheetOf) })
    paper.draw({ pages, flakes: flying ? this.flakes() : [], unit: layout.u, time: this.clock })
  }

  /** 纸灰：打开时从炉心飞到纸的位置，收起时飞回去 */
  flakes() {
    const { layout, sheetBox: [x, y, w, h] } = this
    const { core, shift, c, u } = layout
    const from = [c[0] + shift.x + (core.x - c[0]) * shift.zoom, c[1] + shift.y + (core.y - c[1]) * shift.zoom]
    const v = this.fly.value
    return Array.from({ length: FLAKES }, (_, i) => {
      const [a, b, d, e] = [1, 2, 3, 4].map(n => chance(i * 7 + n))
      const t = smooth(a * .28, .72 + b * .28, v)
      const to = [x + w * (.12 + .76 * d), y + h * (.14 + .72 * e)]
      const arc = Math.sin(t * Math.PI) * (60 + 120 * b) * u
      return { x: mix(from[0], to[0], t), y: mix(from[1], to[1], t) - arc, size: (i ? 9 + 15 * a : 34) * u, turn: b * 6 + t * (2 + 4 * d), alpha: smooth(0, .12, t) * (1 - smooth(.86, 1, t)), seed: 20 + i }
    })
  }

  /** 炉心里的火。停着时画面上只有它在动，不占着“还在动”那个记号 */
  flicker() {
    clearTimeout(this.ember)
    if (this.gone || document.hidden || !this.layout) return
    this.burn()
    this.dim()
    if (!this.reducedMotion.matches && this.open.target === 1) this.ember = setTimeout(() => this.flicker(), 33)
  }

  burn() {
    this.burnt = this.press.value
    this.flame?.draw(this.reducedMotion.matches ? 3 : performance.now() / 1000, this.burnt)
  }

  /** 火压下去几成，铁就暗几成；平时也跟着火一明一暗，很轻 */
  dim() {
    const t = performance.now() / 1000
    const breath = this.reducedMotion.matches ? 0 : .07 + .045 * Math.sin(t * 1.9) + .03 * Math.sin(t * 5.3 + 1.2) * Math.sin(t * .7)
    this.low.style.opacity = mix(breath, 1, this.press.value).toFixed(3)
  }

  destroy() {
    this.gone = true
    cancelAnimationFrame(this.frame)
    clearTimeout(this.ember)
    document.removeEventListener('visibilitychange', this.seen)
    this.paper?.destroy()
    this.flame?.destroy()
  }
}
