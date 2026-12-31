// 岁家和司岁台：一座挂满白幅的暗厅，岁家一人一幅，司岁台的人提灯站在前面；点开一幅，把它拨到左边，后面是刚上好墨的拓本。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。大厅怎么摆在 layout.js，线怎么绕在 lines.js，墨怎么铺开在 ink.js。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { Ink } from './ink.js'
import { HUNG, layout } from './layout.js'
import { pointOn, route, upTo } from './lines.js'
import { LOGOS, NAMES, STELE } from './logos.js'
import { EDGE, WRITTEN } from './names.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const SEAL = new Set(['椿', '荣晚晴', '老姜'])          // 司岁台没有头像的三位用炎国徽记；别的没有头像的用岁的兽首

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
const chevron = d => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d }))

/** 一串字竖着写下来。font 是 logos.js 里的字；gap 是每个字占几成高，stop 是句和句之间空几成 */
function column(lines, font, { gap = 1, stop = 0 } = {}) {
  const picture = draw('svg', { 'aria-hidden': 'true', class: 'glyphs' })
  let y = 0
  for (const [i, line] of lines.entries()) {
    if (i) y += stop * 100
    for (const c of line) {
      picture.append(draw('path', { d: font[c], 'fill-rule': 'evenodd', transform: `translate(0 ${y})` }))
      y += gap * 100
    }
  }
  picture.setAttribute('viewBox', `0 0 100 ${y}`)
  return picture
}

const BIOS = await loadBios('sui')      // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new View(options)

class View {
  /** root 空容器；data 是 site/data/orgs/sui.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.hot = null                    // 指着哪条线
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.lastTime = 0
    this.open = new Run(0, 1.4, .5)    // 开场
    this.filed = new Run(0, 1.1, .6)   // 档案打开几成
    this.turn = new Run(1, .9)         // 档案里换人走到几成
    this.all = new Spring(1, 11)       // 整座厅亮着；选了人就暗下去，只留有关系的几幅
    this.sheetOf = null                // 档案里现在写的是谁
    this.hall = null
    this.build()
    fetch(url('hall.json')).then(answer => { if (!answer.ok) throw new Error(answer.status); return answer.json() }).then(hall => {
      if (this.done) return
      this.hall = hall
      if (this.size) this.resize(...this.size, this.density)
    }).catch(error => { if (!this.done) console.error('岁家大厅数据没取到', error) })
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const picture = className => make('img', { className, alt: '', draggable: false, decoding: 'async' })
    root.append(
      this.room = make('div', { className: 'room', ariaHidden: 'true' }, this.dim = picture('whole'), this.lit = picture('whole')),
      this.titles = make('div', { className: 'titles' },
        this.brand = make('h1', { className: 'brand', tabIndex: -1 }, this.logo(LOGOS.sui, 'crest'), make('span', { className: 'family' }, ...[...'岁家'].map(c => column([c], NAMES))), make('span', { className: 'spoken', textContent: data.name })),
        this.bureau = make('p', { className: 'bureau' }, ...[...'司岁台'].map(c => column([c], NAMES)), make('span', { className: 'spoken', textContent: '司岁台' }))),
      this.ties = make('div', { className: 'bonds' }),
      this.crowd = make('div', { className: 'crowd' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.night = make('div', { className: 'night' }),
      this.sheet = make('article', { className: 'file' }),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '放回去')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.cloth = new Map(HUNG.map(name => {
      const [part, bright] = [picture('part'), picture('part bright')]
      this.room.append(part, bright)
      return [name, { part, bright, on: new Spring(1, 12), shine: new Spring(0, 12) }]
    }))
    this.face = new Map(data.people.map(person => [person.name, this.makePerson(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))

    this.canvas = make('canvas', { className: 'ink', ariaHidden: 'true' })
    this.ink = Ink.create(this.canvas, name => url(`img/ink-${name}.webp`))
    this.listen()
  }

  logo({ viewBox, d }, className) {
    return draw('svg', { viewBox: viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('path', { d, 'fill-rule': 'evenodd' }))
  }

  /** 六边形头像。没有官方头像的：岁家用岁的兽首，司岁台用炎国徽记；外面的人空着，“岁”用它自己的兽首 */
  hex(person, own = true) {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (person.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'behind' }),
        draw('image', { href: url(`people/${encodeURIComponent(person.name)}.webp`), x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice', 'clip-path': `url(#${id})` }),
        draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
      return picture
    }
    if (!own && person.name !== '岁') return picture.append(draw('path', { d: outer, class: 'unknown' })), picture
    const kind = SEAL.has(person.name) ? 'yan' : 'sui'
    const { viewBox: [x, y, w, h], d } = LOGOS[kind]
    const scale = (kind === 'yan' ? 56 : 68) / w
    picture.append(draw('path', { d: outer, class: `ground ${kind}` }), draw('path', { d, 'fill-rule': 'evenodd', class: 'sign', transform: `translate(${50 - (x + w / 2) * scale} ${57.7 - (y + h / 2) * scale}) scale(${scale})` }),
      draw('path', { d: outer, class: 'edge' }))
    return picture
  }

  makePerson(person) {
    const hung = HUNG.includes(person.name)
    const link = make('a', { className: `one ${hung ? 'hung' : 'stand'}`, draggable: false })
    const picture = this.hex(person)
    picture.append(draw('path', { d: hexagon([-8, -9.2, 108, 124.7]), class: 'ring' }))
    const words = make('span', { className: 'words' })
    const opens = make('em', { className: 'opens' }, '档案', arrow())
    link.append(picture, words, opens)
    let lamp = null
    if ('lamp' in person) link.prepend(lamp = make('i', { className: person.lamp ? 'lamp' : 'lamp out' }))
    this.crowd.append(link)
    return { person, link, picture, words, opens, lamp, pale: new Spring(0, 12), chosen: new Spring(0, 13) }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [core, hit] = [draw('path', { class: 'core' }), draw('path', { class: 'hit' })]
    button.append(draw('svg', { 'aria-hidden': 'true' }, core, hit))
    this.ties.append(button)
    return { ...tie, button, core, hit, drawn: new Spring(0, 8), heat: new Spring(0, 16), curve: null, from: null, hits: 0 }
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    const still = instant || this.reducedMotion.matches
    const shut = !before.file && this.filed.value === 0                    // 收好了再打开同一个人，也从头看
    if (this.file && (this.sheetOf !== this.person || shut)) {
      const turning = before.file && this.filed.value > .5 && !still
      if (turning) this.keepOld()
      this.fill()
      this.turn.set(turning ? 0 : 1).to(1)
    }
    if (!this.file) this.dropOld()
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.filed.to(this.file ? 1 : 0)
    this.all.to(this.person ? 0 : 1)
    for (const [name, { on, shine }] of this.cloth) {
      on.to(!this.person || near.has(name) ? 1 : 0)
      shine.to(name === this.person ? 1 : 0)
    }
    for (const [name, one] of this.face) {
      const chosen = name === this.person
      one.pale.to(this.person && !near.has(name) ? 1 : 0)
      one.chosen.to(chosen ? 1 : 0)
      one.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开档案
      one.link.classList.toggle('chosen', chosen)
      const about = one.person.at?.replace('\n', '，') ?? one.person.role
      one.link.setAttribute('aria-label', `${name}，${about}${chosen ? '，打开档案' : ''}`)
    }
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      tie.drawn.to(on ? 1 : 0)
      if (on) {
        tie.button.hidden = false
        if (tie.from !== this.person) { tie.drawn.set(0).to(1); tie.from = this.person }
      }
      tie.button.tabIndex = on ? 0 : -1
    }
    this.crowd.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (this.person && this.board) this.lay(mine, near)
    if (still) {
      for (const part of this.moving) part.set(part.target)
      this.dropOld()
    }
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
    this.heatUp(null)
    this.wake()
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他，什么都没选落在标题上 */
  focus() {
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    if (this.file) this.sheet.style.visibility = 'visible'                 // 还蒙着的东西浏览器不给焦点
    target.focus({ preventScroll: true })
  }

  resize(width, height, density = devicePixelRatio) {
    this.size = [width, height]
    this.density = Math.min(2, density || 1)
    const board = this.board = layout(width, height, this.people)
    const { root, room, hall } = this
    root.dataset.shape = board.shape
    root.style.setProperty('--u', board.u)
    root.style.setProperty('--font', `${board.font}px`)
    if (hall) {
      const { box, parts } = hall[board.shape]
      const seat = (image, [x, y, w, h], file) => {
        const src = url(`img/${file}`)
        if (image.src !== src) image.src = src
        Object.assign(image.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px` })
      }
      seat(this.dim, box, `hall-${board.shape}-dim.webp`)
      seat(this.lit, box, `hall-${board.shape}-lit.webp`)
      for (const [i, name] of HUNG.entries()) for (const image of [this.cloth.get(name).part, this.cloth.get(name).bright]) seat(image, parts[name], `${board.shape}-${i}.webp`)
    }
    room.style.transform = `translate(${board.ox}px, ${board.oy}px) scale(${board.u})`
    for (const [name, one] of this.face) this.seatPerson(one, board.spots.get(name))
    const { X, Y, u, plan, tall } = board
    Object.assign(this.brand.style, tall ? { left: `${X(752)}px`, top: `${Y(1116)}px` } : { left: `${X(1396)}px`, top: `${60 * u}px` })
    Object.assign(this.bureau.style, { left: `${X(plan.row.title)}px`, top: `${Y(plan.row.y)}px` })
    this.measured = null
    this.prepared = new Map()
    if (this.sheetOf) this.fit()
    if (this.person) { const mine = this.tiesOf(this.person); this.lay(mine, new Set([this.person, ...mine.flatMap(t => [t.a, t.b])])) }
    this.apply()
    this.prepare()
  }

  destroy() {
    this.done = true
    cancelAnimationFrame(this.frame)
    clearTimeout(this.later)
    clearTimeout(this.aiming)
    this.watcher?.disconnect()
    this.ink?.destroy()
  }

  // ---------- 摆 ----------

  seatPerson(one, spot) {
    const { link, picture, words, opens, lamp, person } = one
    const area = spot.hung ? [Math.min(spot.cloth[0], spot.words[0]), 0, Math.max(spot.cloth[2], spot.words[2]), spot.foot] : [Math.min(spot.x - spot.r, spot.words[0]), spot.y - spot.r * 1.16, Math.max(spot.x + spot.r, spot.words[2]), spot.foot]
    Object.assign(link.style, { left: `${area[0]}px`, top: `${area[1]}px`, width: `${area[2] - area[0]}px`, height: `${area[3] - area[1]}px`, zIndex: Math.round(100 - (spot.z ?? .5) * 20) })
    Object.assign(picture.style, { width: `${spot.w}px`, height: `${spot.w * 1.1547}px`, left: `${spot.x - spot.r - area[0]}px`, top: `${spot.y - spot.r * 1.1547 - area[1]}px` })
    words.replaceChildren(...spot.lines.map(([text, size], i) => make(spot.hung || i ? 'span' : 'b', { textContent: text, style: `font-size:${size}px` })))
    Object.assign(words.style, { left: `${spot.x - area[0]}px`, top: `${spot.text - area[1]}px` })
    if (spot.hung) Object.assign(opens.style, { left: `${spot.x - area[0]}px`, top: `${spot.y - spot.r * 1.1547 - 30 - area[1]}px` })
    else Object.assign(opens.style, { left: `${spot.x - area[0]}px`, top: `${spot.text + spot.lines[0][1] * 1.32 - area[1]}px` })
    if (lamp) Object.assign(lamp.style, { left: `${spot.x - spot.r - 16 - area[0]}px`, top: `${spot.y - 2 - area[1]}px`, height: `${spot.r}px` })
    Object.assign(one, { spot, role: spot.hung ? null : words.lastChild, name: person.name })
  }

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 这个人的每条线怎么走，算过的留着 */
  pathsOf(name, mine = this.tiesOf(name), near = new Set([name, ...mine.flatMap(t => [t.a, t.b])])) {
    if (!this.prepared.has(name)) {
      const spots = [...this.board.spots.values()]
      const [lit, rest] = [spots.filter(s => near.has(s.name)), spots.filter(s => !near.has(s.name))]
      this.prepared.set(name, new Map(mine.map(tie => [tie, route(this.board.spots.get(name), this.board.spots.get(tie.a === name ? tie.b : tie.a), lit, rest, this.board)])))
    }
    return this.prepared.get(name)
  }

  lay(mine, near) {
    const paths = this.pathsOf(this.person, mine, near)
    for (const tie of mine) Object.assign(tie, { curve: paths.get(tie).curve, hits: paths.get(tie).hits })
  }

  /** 趁空把每个人的线都绕好，第一次点就不卡 */
  prepare() {
    clearTimeout(this.later)
    const next = () => {
      const name = [...this.people.keys()].find(n => !this.prepared.has(n))
      if (!name) return
      this.pathsOf(name)
      this.later = setTimeout(next, 12)
    }
    this.later = setTimeout(next, 60)
  }

  // ---------- 指到线 ----------

  listen() {
    let near = null
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(this.aiming)
      this.aiming = setTimeout(() => this.heatUp(tie, point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    this.root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(tieAt(event.target), [event.clientX, event.clientY]))
    this.root.addEventListener('pointerleave', () => aim(null))
    this.root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      clearTimeout(this.aiming)
      near = null
      this.heatUp(tieAt(event.target))
    })
    this.ties.addEventListener('click', event => {                         // 触屏没有悬停，点一下出字
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)
    })
    for (const [name, { link }] of this.face) {
      const cloth = this.cloth.get(name)
      if (!cloth) continue
      const shine = on => { cloth.shine.to(name === this.person ? 1 : on ? .45 : 0); this.wake() }
      link.addEventListener('pointerenter', event => event.pointerType !== 'touch' && shine(true))
      link.addEventListener('pointerleave', () => shine(false))
    }
    this.root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  heatUp(tie, near) {
    if (this.file || !tie || tie.drawn.target !== 1) tie = null
    this.hot = tie
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) {
      const { say } = this
      say.firstChild.textContent = `${tie.a}和${tie.b}`
      say.lastChild.textContent = tie.summary
      const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, (i + 1) / 26))
      const box = element => [element.offsetLeft, element.offsetTop, element.offsetLeft + element.offsetWidth, element.offsetTop + element.offsetHeight]
      const avoid = [...[...this.face.values()].flatMap(({ spot, pale }) => this.boxesOf(spot).map(b => ({ box: b, cost: pale.target ? 3 : 9 }))), { box: box(this.nav), cost: 6 }]
      const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [10, 24, 44, 72, 108, 160, 220] })
      say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    }
    this.wake()
  }

  /** 一个人占的地方：头像一块、字一块 */
  boxesOf({ x, y, r, words }) {
    return [[x - r, y - r * 1.1, x + r, y + r * 1.1], words]
  }

  // ---------- 档案 ----------

  fill() {
    const me = this.people.get(this.person)
    const bio = BIOS[me.name]
    // 后退时外壳先叫 show()，story.js 随后才记下“这是后退”；所以当场看一眼，是后退就接着上次读到的地方
    const read = readingOf('sui', me.name, window.event?.type === 'popstate')
    this.sheetOf = me.name
    const ruled = !HUNG.includes(me.name)                                  // 没有碑的人不给拓本，是朱栏纸写的卷宗
    const row = (person, tie, href, nation) => {
      const link = make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
        this.hex(person, nation === undefined), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), make('i', { textContent: nation ?? '' }), arrow())
      return make('li', {}, link)
    }
    const inside = this.tiesOf(me.name).map(tie => {
      const other = this.people.get(tie.a === me.name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === me.name).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place ?? this.data.place, person: tie.person ? tie.b : null }), tie.nation))
    const where = me.at?.replace('\n', '，') ?? me.role
    const left = /^(曾|已)/.test(where)                                    // 已故、已离任的一定写明；别的，介绍里说过就不再说一遍
    const notes = [...(left || !me.why.includes(where.slice(-2)) ? [where] : []), ...(me.full === me.name ? [] : [`本名${me.full}`])]
    const list = make('div', { className: 'list', tabIndex: bio ? 0 : -1 }, ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : []))
    if (bio) Object.assign(list, { role: 'region', ariaLabel: `${me.full}的档案` })
    const name = make('h2', { tabIndex: -1 }, this.writing(me.name), make('span', { className: 'spoken', textContent: me.name }))
    this.sheet.className = `file${ruled ? ' ruled' : ''}`
    this.sheet.replaceChildren(
      this.strip = make('div', { className: `strip n${me.name.length}${me.late ? ' late' : ''}` }, make('div', { className: 'who' }, name,
        ...(me.stele ? [this.steleOf(me)] : []), this.hex(me), make('p', { textContent: me.why }), ...(notes.length ? [make('p', { className: 'where' }, ...notes.map(text => make('span', { textContent: text })))] : []))),
      this.paper = make('div', { className: 'paper' }, this.canvas, this.mist = make('div', { className: 'mist' }), list,
        ...[['up', 'M3 10l5-5 5 5', -1], ['down', 'M3 6l5 5 5-5', 1]].map(([kind, d, way]) => {
          const button = make('button', { type: 'button', className: `more ${kind}`, tabIndex: -1, ariaHidden: 'true' }, chevron(d))
          button.addEventListener('click', () => list.scrollBy({ top: way * list.clientHeight * .6, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
          return button
        })))
    for (const title of list.querySelectorAll('h3')) title.classList.toggle('named', title.textContent.startsWith('《'))
    this.list = list
    this.basics = factsOf(bio)
    const more = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups: [...list.querySelectorAll('ul')], arrow: arrow(), opened: () => { this.fit(); this.apply() } })
    if (rest) list.append(rest)
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; more() }, { passive: true })
    this.watcher?.disconnect()
    this.watcher = new ResizeObserver(more)
    this.watcher.observe(list)
    if (this.size) this.fit()
    list.scrollTop = read.top
    more()
  }

  /** 布上的大字：上好墨的图，四边比字格多出一圈，由样式里 h2 的负外边距收回来 */
  writing(name) {
    const [i, w, h] = WRITTEN[name]
    return make('img', { className: 'writing', src: url(`img/name-${i}.webp`), width: w * 3, height: Math.round(h * 3), alt: '', draggable: false, style: `--w:${w / (w - EDGE * 2)}` })
  }

  steleOf(me) {
    const picture = column(me.stele, STELE, { gap: 1.12, stop: .36 })
    const [, , , height] = picture.getAttribute('viewBox').split(' ')
    if (me.name === '余') {                                                // 刻了没几个字又刮掉：一道道斜着刮过去
      const cut = draw('g', { class: 'scrape' })
      for (let i = 0; i < 12; i += 1) { const y = height * (i + .4) / 12; cut.append(draw('path', { d: `M-8 ${y + 14 + i * 7 % 11}L108 ${y - 16 - i * 5 % 13}` })) }
      picture.append(cut)
    }
    picture.classList.add('stele')
    return picture
  }

  /** 纸多高跟着内容走，长的到顶就在纸里滚。墨要知道字在哪，字要知道墨什么时候到，都在这里量 */
  fit() {
    const { list, paper, strip, basics, board: { tall } } = this
    this.sheet.style.setProperty('--text', `${this.size[0] < 1400 ? 14 : 15}px`)
    if (basics) {                                                          // 基础档案写在布上介绍底下；布上放不下（矮窗、竖窗）就挪到纸的最上面
      const who = strip.firstChild
      if (!tall) who.append(basics)
      if (tall || who.scrollHeight > who.clientHeight) list.prepend(basics)
    }
    const [left, top] = [list.offsetLeft, list.offsetTop]
    const lines = [...list.querySelectorAll('.basics, .story > *, li, .unfold')].filter(line => !line.hidden)
    this.measured = { width: paper.offsetWidth, height: paper.offsetHeight, left: paper.offsetLeft, strip: [strip.offsetLeft, strip.offsetWidth],
      calm: [[left, top, left + list.offsetWidth, top + list.offsetHeight]],
      rows: lines.map(line => ({ line, order: clamp01(.1 * .56 + (line.offsetTop - list.scrollTop + 30) / Math.max(1, paper.offsetHeight) * .44) })) }
  }

  /** 换人时旧的那幅布带着旧的纸一起往左出去：留一份影子，画完就扔 */
  keepOld() {
    this.dropOld()
    const copy = this.sheet.cloneNode(true)
    const canvas = copy.querySelector('canvas')
    if (this.ink?.ready && canvas) {
      this.ink.last = ''
      this.ink.draw(...this.ink.wanted)
      Object.assign(canvas, { width: this.canvas.width, height: this.canvas.height })
      canvas.getContext('2d').drawImage(this.canvas, 0, 0)
    }
    copy.className = copy.className.replace('file', 'gone')
    copy.inert = true
    copy.setAttribute('aria-hidden', 'true')
    for (const e of copy.querySelectorAll('[id]')) e.id = ''
    this.sheet.before(this.old = copy)
    copy.querySelector('.list').scrollTop = this.list.scrollTop            // 复制出来的单子会回到开头，拨回刚才读到的地方
  }

  dropOld() {
    this.old?.remove()
    this.old = null
  }

  // ---------- 每一帧 ----------

  get moving() {
    return [this.filed, this.turn, this.all, ...[...this.cloth.values()].flatMap(c => [c.on, c.shine]), ...[...this.face.values()].flatMap(f => [f.pale, f.chosen]), ...this.tie.flatMap(tie => [tie.drawn, tie.heat])]
  }

  wake() {
    if (this.done) return
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = [this.open, ...this.moving].map(part => part.step(seconds)).some(Boolean)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  apply() {
    if (!this.board) return
    this.applyHall()
    this.applyPeople()
    this.applyTies()
    this.applyFile()
  }

  /** 从黑里亮起来：远的幅先亮，近的后亮（PV 0:46.5 到 0:47.1）；选了人，厅暗下去，只留有关系的几幅（先导 1:44 到 1:46） */
  applyHall() {
    const open = this.open.value
    this.dim.style.opacity = smooth(.04, .3, open)
    this.lit.style.opacity = this.all.value * smooth(.34, .66, open)
    for (const [i, name] of HUNG.entries()) {
      const { part, bright, on, shine } = this.cloth.get(name)
      const late = .06 + (1.65 - this.board.plan.z[i]) * .42
      const there = smooth(late, late + .3, open)
      part.style.opacity = on.value * there
      bright.style.opacity = shine.value * there
      bright.style.visibility = shine.value > .001 ? 'inherit' : 'hidden'
    }
    this.titles.style.opacity = smooth(.4, .62, open) * (1 - smooth(0, .35, this.filed.value))
  }

  applyPeople() {
    const open = this.open.value
    const gone = 1 - smooth(0, .3, this.filed.value)
    for (const one of this.face.values()) {
      const { link, picture, words, opens, lamp, pale, chosen, spot } = one
      const late = spot.hung ? .4 + (1.65 - spot.z) * .16 : .54
      const there = smooth(late, late + .22, open)
      const faint = mix(1, .3, pale.value)
      picture.style.opacity = there * faint
      words.style.opacity = smooth(late + .06, late + .28, open) * faint
      picture.style.transform = there < 1 ? `translateY(${(1 - settle(there)) * (spot.hung ? -14 : 10)}px)` : ''
      link.style.setProperty('--chosen', chosen.value)
      opens.style.opacity = chosen.value
      if (one.role) one.role.style.opacity = 1 - chosen.value
      if (lamp) {
        lamp.style.setProperty('--seen', there * faint)
        lamp.style.setProperty('--fire', smooth(.72, .92, open) * faint)
      }
    }
    this.crowd.style.opacity = gone
    this.crowd.style.visibility = gone > 0 ? 'inherit' : 'hidden'
  }

  applyTies() {
    const there = smooth(.8, 1, this.open.value) * (1 - smooth(0, .2, this.filed.value))
    this.ties.style.opacity = there
    for (const tie of this.tie) {
      const { button, core, hit, drawn, heat, curve } = tie
      if (button.hidden) continue
      if ((drawn.still && !drawn.value) || !curve) { button.hidden = true; continue }
      const mine = tie.a === this.person || tie.b === this.person
      const d = upTo(curve, clamp01(drawn.value))
      core.setAttribute('d', d)
      hit.setAttribute('d', d)
      core.style.strokeWidth = mix(tie.strength === 1 ? 3.4 : 1.6, tie.strength === 1 ? 5.4 : 3.4, Math.max(0, heat.value))
      core.style.opacity = mix(1, .42, Math.max(0, -heat.value)) * (mine ? 1 : clamp01(drawn.value * 1.6))
    }
  }

  /** 打开档案：他那幅放大、往左拨到边上，布边扫过的地方后面的纸露出来；墨从左上往右下铺开，行跟着墨出来（先导 1:49.6 到 1:53.8，PV 1:22） */
  applyFile() {
    const filed = this.filed.value
    const { sheet, strip, paper, mist, night, measured } = this
    night.style.opacity = smooth(0, .42, filed)
    night.style.visibility = filed > 0 ? 'inherit' : 'hidden'
    sheet.style.visibility = filed > 0 ? 'inherit' : 'hidden'
    if (!measured || !this.sheetOf) return
    const [width] = this.size
    const turning = this.turn.value < 1
    const p = turning ? this.turn.value : filed
    const [left, wide] = measured.strip
    const spot = this.board.spots.get(this.sheetOf)
    const from = turning ? [width + 40, 1] : spot.hung ? [spot.cloth[0], (spot.cloth[2] - spot.cloth[0]) / wide] : [spot.x - spot.r, spot.r * 2 / wide]
    const moved = turning ? smooth(.12, .56, p) : smooth(0, .5, p)
    const x = mix(from[0], left, moved)
    const scale = mix(from[1], 1, moved)
    strip.style.transform = moved < 1 ? `translate(${(x - left).toFixed(2)}px, 0) scale(${scale.toFixed(4)})` : ''
    strip.style.opacity = turning ? 1 : smooth(0, .16, p)
    const swept = Math.max(0, x + wide * scale - measured.left)
    paper.style.clipPath = moved < 1 ? `inset(-8px -8px -8px ${swept.toFixed(1)}px)` : ''
    paper.style.opacity = turning ? smooth(.2, .4, p) : smooth(.14, .4, p)
    mist.style.opacity = 1 - smooth(.3, .62, p)
    const spread = clamp01((p - .35) / .5)
    this.ink?.draw(measured.width, measured.height, this.density, spread, sheet.classList.contains('ruled'), Math.max(.8, this.board.u), measured.calm)
    for (const { line, order } of measured.rows) line.style.opacity = smooth(.43 + order * .42, .55 + order * .42, p)
    strip.style.setProperty('--told', smooth(turning ? .5 : .62, turning ? .75 : .92, p))
    if (this.old) {
      this.old.style.transform = `translate(${-settle(p / .42) * width * 1.05}px, 0)`
      this.old.style.opacity = 1 - smooth(.22, .42, p)
      if (!turning) this.dropOld()
    }
  }
}
