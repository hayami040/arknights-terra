// 零号公路的界面：桌上的旅途照片 → 点一个人看他真实的关系 → 从信封里抽出他的信。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。

import { placeCaption } from '../../js/caption.js'
import { mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, pointOn, route } from '../../js/wires.js'
import { Drive } from './drive.js'
import { layoutFor, PRINTS, smoothPath } from './layout.js'
import { SLICE, VALLEY, WORD } from './logos.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.5                    // 开场、打开信各几秒；里面谁先谁后都按秒写
const LETTER = 1.1
const ROLL = .12                       // 开场第几秒车开始往里开；车和烟自己走自己的表，见 drive.js
const FRAME = { bundle: [.0279, .0273, .9263, .9169], open: [.0267, .0268, .8931, .8929] }      // 信封那两张图四边多留了一圈装影子：身子在图里的左、上、宽、高
const SOUTH = '南境'                   // 她们要去的地方，照片上没有人
const BIOS = await loadBios('routezero')      // 每个人的介绍，见 docs/人物档案/做法.md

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
const picture = name => new URL(`img/${name}.webp`, import.meta.url).href
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
/** 改样式，没变就不碰：停着的东西不让浏览器白忙 */
const wrote = new WeakMap()
const put = (element, name, value) => {
  const text = typeof value === 'number' ? String(Math.round(value * 1e4) / 1e4) : value
  if (!wrote.has(element)) wrote.set(element, {})
  const known = wrote.get(element)
  if (known[name] !== text) element.style[name] = known[name] = text
}
const at = (from, length, seconds) => settle((seconds - from) / length)          // 从第 from 秒起，用 length 秒落定

/** 一句话按标点切成几截，每截尽量不拆开：换行落在标点后面，标点也不会跑到行首 */
const clauses = text => text.match(/[^，。！？…—]+[，。！？…—]*|[，。！？…—]+/g)

export const mount = options => new RouteZero(options)

class RouteZero {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.frame = 0                     // 不是 0 就是还在动
    this.lastTime = 0
    this.open = new Run(0, OPENING, .45)
    this.filed = new Run(0, LETTER, .6)
    this.turned = new Run(1, .5)       // 信里换人：旧信纸抽走、新的翻上来
    this.paths = new Map()             // 谁 → 他的线怎么绕
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.desk = make('div', { className: 'desk' }),
      this.dusk = make('div', { className: 'dusk' }),
      this.prints = make('div', { className: 'prints' }),
      this.bundle = make('img', { className: 'bundle', src: picture('envelope-bundle'), alt: '', draggable: false }),
      this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.trim = make('canvas', { className: 'lane', ariaHidden: 'true' }),
      this.road = draw('svg', { class: 'way', 'aria-hidden': 'true' }),
      this.floor = make('canvas', { className: 'lane', ariaHidden: 'true' }),
      this.jeep = make('img', { className: 'jeep', src: picture('jeep'), alt: '', draggable: false }),
      this.air = make('canvas', { className: 'lane', ariaHidden: 'true' }),
      this.envelope = make('img', { className: 'envelope', src: picture('envelope-open'), alt: '', draggable: false }),
      this.sheet = make('article', { className: 'sheet file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, draw('svg', { viewBox: `-6 -6 ${WORD.viewBox[2] + 12} ${WORD.viewBox[3] + 12}`, 'aria-hidden': 'true' }, draw('path', { d: WORD.d, class: 'cut' }), draw('path', { d: WORD.d })), make('span', { className: 'spoken', textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '收起信')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.road.append(
      draw('clipPath', { id: 'way-shape' }, this.shape = draw('path')),
      this.shade = draw('path', { class: 'shade' }), this.kerb = draw('path', { class: 'kerb' }),
      this.tar = draw('image', { href: picture('asphalt'), preserveAspectRatio: 'none', 'clip-path': 'url(#way-shape)' }))

    this.print = new Map(PRINTS.map(key => {
      const element = make('div', { className: 'print' }, make('div', { className: 'view' }))
      element.firstChild.style.backgroundImage = `url("${picture(key === 'road' ? 'print-road' : `print-${key}`)}")`
      const name = key === 'south' ? SOUTH : data.sections[key].name
      const tape = name ? make('span', { className: 'tape', textContent: name }) : null
      if (tape) element.append(tape)
      this.prints.append(element)
      return [key, { element, tape, pale: new Spring(0, 13) }]
    }))
    this.face = new Map(data.people.map(person => {
      const link = make('a', { className: `face ${person.face ? '' : 'plain'}`, draggable: false }, this.hex(person), make('span', { className: 'name' }, person.name, make('em', {}, '信', arrow())))
      this.faces.append(link)
      return [person.name, { link, pale: new Spring(0, 13), lift: new Spring(0, 22) }]
    }))
    this.pack = new Spring(0, 13)      // 那捆信封淡下去几成
    this.tie = data.ties.map((tie, i) => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [halo, core, hit] = ['halo', 'core', 'hit'].map(kind => draw('path', { class: kind }))
      button.append(draw('svg', { 'aria-hidden': 'true' }, halo, core, hit))
      this.ties.append(button)
      return { ...tie, button, halo, core, hit, drawn: new Run(0, .3, .12), soft: new Spring(0, 16), wait: 0, hits: 0, seed: i * 1.7 }
    })
    this.drive = new Drive({ trim: this.trim, floor: this.floor, air: this.air, car: this.jeep, wake: () => this.wake() })
    // 信纸的几张图先取好、解好，不然头一回打开信时纸会晚一步出来
    this.early = ['letter', 'sheet-light', 'sheet-shadow', 'sheet-shape', 'rules', 'ink'].map(name => Object.assign(new Image(), { src: picture(name) }))
    for (const image of this.early) image.decode().catch(() => {})
    this.listen()
  }

  /** 贴纸上的六边形：白边、一圈本国橙、头像。没有头像的印一枚酸橙切面，太阳谷的人用太阳谷机械工业的徽记，外面的人留空 */
  hex(person) {
    const outer = hexagon([0, 0, 100, 115.47])
    const svg = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' }, draw('path', { d: outer, class: 'paper' }))
    const id = `hex-${Math.random().toString(36).slice(2, 9)}`
    const inside = draw('g', { 'clip-path': `url(#${id})` })
    svg.append(draw('clipPath', { id }, draw('path', { d: outer })), inside)
    if (person?.face) {
      inside.append(draw('path', { d: outer, class: 'dark' }), draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47 }))
    } else if (person?.section === 'valley') {
      const s = 1.02
      inside.append(draw('path', { d: outer, class: 'ink' }), draw('path', { d: VALLEY.d, class: 'bolts', transform: `translate(${50 - 50 * s} ${57.7 - 50 * s}) scale(${s})` }))
    } else if (person?.section) {
      const [, , w, h] = SLICE.viewBox
      const s = 76 / Math.max(w, h)
      inside.append(draw('path', { d: outer, class: 'card' }), draw('g', { transform: `translate(${50 - w * s / 2} ${57.7 - h * s / 2}) scale(${s})` }, ...['rind', 'pith', 'flesh'].map(part => draw('path', { d: SLICE[part], class: part }))))
    } else inside.append(draw('path', { d: outer, class: 'nobody' }))
    svg.append(draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    return svg
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    const still = instant || this.reducedMotion.matches
    if (this.file && (this.content !== this.person || !before.file)) this.write(before.file && this.filed.value > .5 && !still)
    const mine = this.person ? this.tiesOf(this.person).sort((a, b) => a.strength - b.strength) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    const lit = new Set([...near].filter(Boolean).map(name => this.people.get(name).section))
    this.filed.to(this.file ? 1 : 0)
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      face.pale.to(this.person && !near.has(name) ? 1 : 0)
      face.link.href = this.href({ person: name, file: chosen })
      face.link.setAttribute('aria-label', name + (chosen ? '，打开信' : ''))
      face.link.classList.toggle('chosen', chosen)
    }
    for (const [key, { pale }] of this.print) pale.to(this.person && !lit.has(key) ? 1 : 0)
    this.pack.to(this.person && !this.file ? 1 : 0)
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      if (on && tie.drawn.target !== 1) tie.wait = .08 + mine.indexOf(tie) * .03           // 强的先画
      tie.drawn.to(on ? 1 : 0)
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.ties.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    this.root.classList.toggle('reading', this.file)
    if (this.person && !this.file && this.layout) this.useTies()
    if (still) this.jump(!instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  /** 不演，直接是那个样子；soft 时整层轻轻淡一下 */
  jump(soft) {
    for (const part of this.parts) part.set(part.target)
    for (const tie of this.tie) tie.wait = 0
    this.old?.remove()
    this.old = null
    if (soft) this.root.animate([{ opacity: .2 }, { opacity: 1 }], { duration: 150, easing: 'ease-out' })
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) {
      this.open.set(1)
      this.drive.park()
    }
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
    this.focusLater = this.file && this.sheet.style.visibility !== 'visible'      // 信还没露出来，浏览器不给焦点，等 apply() 里露出来再给
    if (this.focusLater) return
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  resize(width, height, density) {
    const layout = this.layout = layoutFor(width, height)
    const { u, grow, prints, faces, edge, bundle, brand, ways } = layout
    this.root.dataset.mode = layout.mode
    this.root.style.setProperty('--u', u)
    this.root.style.setProperty('--t', layout.text)
    const set = (element, x, y, w, h) => Object.assign(element.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: h ? `${h}px` : '' })
    for (const [key, { element }] of this.print) {
      const p = prints[key]
      set(element, p.x - p.w / 2, p.y - p.h / 2, p.w, p.h)
      element.style.setProperty('--rim', `${Math.round(10 * u * grow)}px`)
    }
    for (const [name, { link }] of this.face) {
      const { x, y, r } = faces[name]
      link.style.setProperty('--r', `${r}px`)
      link.style.left = `${x}px`
      link.style.top = `${y - r}px`
    }
    this.lay(this.bundle, FRAME.bundle, bundle.x, bundle.y, bundle.w, .643)
    this.drive.resize(layout, density)
    this.road.setAttribute('viewBox', `0 0 ${width} ${height}`)
    const line = smoothPath(edge)
    this.kerb.setAttribute('d', line)
    this.shade.setAttribute('d', line)
    this.shape.setAttribute('d', `${line}V${height + 60}H-60Z`)
    this.foot = Math.min(...edge.map(p => p[1]))
    for (const [name, value] of Object.entries({ x: -20, y: this.foot - 6, width: width + 40, height: Math.max(height - this.foot + 6, width * .16) })) this.tar.setAttribute(name, value)
    set(this.brand, brand.x, brand.y, brand.w)
    Object.assign(this.nav.style, { left: `${ways.x}px`, bottom: `${ways.bottom}px` })
    this.tapes = [...this.print].filter(([, { tape }]) => tape).map(([key, { tape }]) => [tape.textContent, this.tapeBox(key, tape)])
    this.paths.clear()
    if (this.content) this.fit(this.sheet)
    if (this.person && !this.file) this.useTies()
    this.apply()
    this.prepare()
  }

  /** 把信封摆到中心 x、y，身子宽 w。图比身子大一圈，转也绕着身子的中心转 */
  lay(element, [left, top, wide, high], x, y, w, ratio) {
    const [width, height] = [w / wide, w * ratio / high]
    Object.assign(element.style, { width: `${width}px`, height: `${height}px`, left: `${x - w / 2 - left * width}px`, top: `${y - w * ratio / 2 - top * height}px`, transformOrigin: `${(left + wide / 2) * 100}% ${(top + high / 2) * 100}%` })
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearTimeout(this.timer)
    this.drive.destroy()
    this.gone = true
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  faceBox(name) {
    const { x, y, r } = this.layout.faces[name]
    const { link } = this.face.get(name)
    const label = link.querySelector('.name')
    const half = Math.max(r * .9, label.offsetWidth / 2)
    return [x - half, y - r, x + half, y - r + link.offsetHeight]
  }

  /** 胶带歪着贴在照片上，取它的外框 */
  tapeBox(key, tape) {
    const { x, y, w, h, turn } = this.layout.prints[key]
    const [c, s] = [Math.cos(turn * Math.PI / 180), Math.sin(turn * Math.PI / 180)]
    const [tw, th] = [tape.offsetWidth, tape.offsetHeight]
    const [dx, dy] = [tape.offsetLeft + tw / 2 - w / 2, tape.offsetTop + th / 2 - h / 2]
    const [cx, cy] = [x + dx * c - dy * s, y + dx * s + dy * c]
    const [hw, hh] = [(tw * Math.abs(c) + th * Math.abs(s)) / 2, (th * Math.abs(c) + tw * Math.abs(s)) / 2]
    return [cx - hw, cy - hh, cx + hw, cy + hh]
  }

  boxOf(element) {
    return [element.offsetLeft, element.offsetTop, element.offsetLeft + element.offsetWidth, element.offsetTop + element.offsetHeight]
  }

  /** 他的每条线怎么绕：别人的头像和名字、胶带、标题都绕开，也不进公路 */
  pathsOf(person) {
    if (this.paths.has(person)) return this.paths.get(person)
    const { width, faces } = this.layout
    const done = []
    const paths = this.tiesOf(person).map(tie => {
      const names = [tie.a, tie.b]
      const blocks = [...[...this.face.keys()].filter(name => !names.includes(name)).map(name => this.faceBox(name)), ...this.tapes.map(([, box]) => box), this.boxOf(this.brand)].map(box => ({ box, cost: 3 }))
      const ends = names.map(name => [faces[name].x, faces[name].y, faces[name].r * .98])
      const { curve, hits } = route(ends[0], ends[1], { blocks, view: [16, 16, width - 16, this.foot - 12], others: done, ends })
      done.push(curve)
      return [tie, { curve, hits, from: edgeOf(curve, ends[0], 'from'), to: edgeOf(curve, ends[1], 'to') }]
    })
    this.paths.set(person, paths)
    return paths
  }

  useTies() {
    for (const [tie, path] of this.pathsOf(this.person)) Object.assign(tie, path)
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    if (this.preparing) return
    const next = [...this.people.keys()].find(name => !this.paths.has(name))
    if (!next) return
    this.preparing = true
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    idle(() => {
      this.preparing = false
      if (this.gone || !this.root.isConnected) return
      this.pathsOf(next)
      this.prepare()
    })
  }

  /** 签字笔的线：照着弧走，手有一点点抖 */
  stroke({ curve, from, to, seed }, done) {
    const points = []
    const [[ax, ay], , [zx, zy]] = curve
    const n = Math.max(6, Math.round(Math.hypot(zx - ax, zy - ay) / 16))
    const end = mix(from, to, done)
    for (let i = 0; i <= n; i += 1) {
      const t = mix(from, end, i / n)
      const [x, y] = pointOn(curve, t)
      const free = Math.min(1, i / 3, (n - i) / 3)
      points.push([x + Math.sin(t * 23 + seed) * .7 * free, y + Math.sin(t * 17 + seed * 2.3) * .9 * free])
    }
    return smoothPath(points)
  }

  // ---------- 指到线 ----------

  listen() {
    const faceAt = target => [...this.face].find(([, { link }]) => link.contains(target))
    const tieAt = target => {
      const line = this.tie.find(tie => tie.button.contains(target))
      if (line || !this.person || this.file) return line ?? null
      const other = faceAt(target)?.[0]
      return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
    }
    const aim = (target, near, wait) => {
      clearTimeout(this.timer)
      const over = faceAt(target)?.[1]
      for (const face of this.face.values()) face.lift.to(face === over ? 1 : 0)
      this.wake()
      this.timer = setTimeout(() => this.point(tieAt(target), near), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    this.root.addEventListener('pointerleave', () => aim(null))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))
  }

  point(tie, near) {
    const on = tie && tie.drawn.target === 1 ? tie : null
    for (const line of this.tie) {
      line.soft.to(on && line !== on ? 1 : 0)
      line.button.classList.toggle('hot', line === on)
    }
    this.wake()
    if (!on) return this.say.classList.remove('shown')
    const { say } = this
    const { width, height } = this.layout
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.from, tie.to, (i + 1) / 26)))
    const avoid = [...[...this.face.keys()].map(name => ({ box: this.faceBox(name), cost: 8 })), ...this.tapes.map(([, box]) => ({ box, cost: 8 })), ...[this.brand, this.nav].map(e => ({ box: this.boxOf(e), cost: 5 }))]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: [width, height], gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 信 ----------

  /** 写一封。turn：信已经开着，旧信纸抽走，新的翻上来 */
  write(turn) {
    if (turn) {
      this.old?.remove()
      this.old = this.sheet.cloneNode(true)
      this.old.className = 'sheet past'
      Object.assign(this.old, { inert: true, ariaHidden: 'true' })
      for (const element of this.old.querySelectorAll('[id]')) element.removeAttribute('id')
      this.sheet.before(this.old)
      this.old.querySelector('.list').scrollTop = this.sheet.querySelector('.list').scrollTop
      this.turned.set(0).to(1)
    } else this.turned.set(1)
    this.content = this.person
    const { sheet, data } = this
    const me = this.people.get(this.person)
    const bio = BIOS[me.name]
    const read = readingOf('routezero', me.name, false)
    const place = me.section === 'road' ? '' : data.sections[me.section].name
    const under = me.alias ? `本名${me.alias}` : me.full !== me.name ? `全名${me.full}` : me.late ? '已去世' : ''          // 点进来的名字在前、大，真名在后、小
    const row = (person, tie, href, nation) => {
      const quote = nation ? null : me.quotes?.[person.name]
      return make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
        this.hex(person), make('b', { textContent: person.name }), ...(nation && me.inferred?.includes(person.name) ? [make('small', { textContent: '推断' })] : []),
        make('span', { textContent: tie.summary }), ...(quote ? [make('q', {}, make('cite', { textContent: quote.who + (quote.to ? `对${quote.to}说` : '') }), ...clauses(quote.text).map(part => make('em', { textContent: part })))] : []), ...(nation ? [make('i', { textContent: nation })] : []), arrow()))
    }
    const inside = this.tiesOf(me.name).map(tie => {
      const other = this.people.get(tie.a === me.name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === me.name).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const groups = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: () => { this.fit(sheet) } })
    const lines = make('div', {}, ...(bio ? [storyOf(bio, data, BIOS._words)] : []), ...groups, ...(rest ? [rest] : []))
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${me.name}的信` }, lines)
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const view = make('div', { className: 'view' })
    view.style.backgroundImage = `url("${picture(`print-${me.section}`)}")`
    sheet.classList.toggle('faceless', !me.face)
    sheet.replaceChildren(
      make('div', { className: 'cast' }), make('div', { className: 'leaf' }),
      make('div', { className: 'who' },
        make('div', { className: 'print' }, view, ...(place ? [make('em', { className: 'tape', textContent: place })] : []), this.hex(me)),
        make('h2', { textContent: me.name, tabIndex: -1 }), ...(under ? [make('small', { textContent: under })] : []), make('p', { textContent: me.why }), ...[factsOf(bio)].filter(Boolean)),
      make('div', { className: 'scroll' }, list, more('up'), more('down')), make('div', { className: 'sheen' }))
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    this.written = { list, lines, read, print: view.parentElement, face: view.parentElement.querySelector('.hex') }
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    sheet.mark = mark
    if (this.layout) this.fit(sheet)
  }

  /** 信纸多大：宽窄照窗口，长短照写了几行 */
  fit(sheet) {
    const { u, mode, width, height, grow } = this.layout
    const tall = mode === 'tall'
    const w = tall ? width - 64 * u : 1060 * u * grow
    const top = tall ? 96 * u : 32 * u
    Object.assign(sheet.style, { width: `${w}px`, height: 'auto', top: '0px', left: '0px' })
    const text = sheet.querySelector('.list')
    const need = text.scrollHeight + (tall ? sheet.querySelector('.who').offsetHeight : 0) + (tall ? 84 : 72) * u
    const h = Math.min(height - top - (tall ? 92 : 32) * u, Math.max((tall ? 640 : 486) * u, sheet.querySelector('.who').offsetHeight + (tall ? 0 : 40 * u), need))
    this.letter = { w, h, left: tall ? 32 * u : (width - w) / 2 + 64 * u, top: tall ? top : (height - h) / 2 }
    Object.assign(sheet.style, { left: `${this.letter.left}px`, top: `${this.letter.top}px`, height: `${h}px` })
    const envelope = (tall ? 360 : 470) * u
    this.letter.envelope = [this.letter.left - (tall ? 40 : 104) * u + envelope / 2, this.letter.top + h - envelope * (.72 - .915 / 2)]
    this.lay(this.envelope, FRAME.open, ...this.letter.envelope, envelope, .915)
    const { list, lines, read } = this.written
    list.scrollTop = read.top                                          // 量高矮时盒子撑开过，滚到哪会丢
    Object.assign(this.written, { long: lines.offsetHeight, seen: Math.min(lines.offsetHeight, list.clientHeight) })
    sheet.mark?.()
  }

  // ---------- 每一帧 ----------

  get parts() {
    return [this.open, this.filed, this.turned, this.pack, ...[...this.print.values()].map(p => p.pale), ...[...this.face.values()].flatMap(f => [f.pale, f.lift]), ...this.tie.flatMap(t => [t.drawn, t.soft])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    if (this.gone) return
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    let busy = false
    const waiting = new Set()
    for (const tie of this.tie) if (tie.drawn.target === 1 && tie.wait > 0) { tie.wait -= seconds; waiting.add(tie.drawn); busy = true }
    for (const part of this.parts) if (!waiting.has(part) && part.step(seconds)) busy = true
    if (this.steer(seconds)) busy = true
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  /** 车什么时候开、什么时候停在半路：路升上来就开；退出去或打开信就停在原地跟着路沉下去，沉到底再摆成停好的样子 */
  steer(seconds) {
    const { drive } = this
    if (this.open.target && !this.file) {
      if (this.open.value * OPENING >= ROLL && !this.filed.value) drive.start()
    } else {
      drive.hold()
      if (this.filed.value === 1) drive.park()
    }
    return drive.step(seconds)
  }

  apply() {
    if (!this.layout) return
    const { layout } = this
    const { u, width, height } = layout
    const opened = this.open.value * OPENING
    const read = this.filed.value * LETTER
    const away = smooth(0, .35, read)
    const moved = (element, x, y, turn = 0, scale = 1) => { put(element, 'transform', `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) rotate(${turn.toFixed(3)}deg) scale(${scale.toFixed(4)})`) }

    // 公路从下沿升上来，沉下去也是整条带着车一起
    const depth = height - this.foot + 40 * u
    const sunk = 1 - at(0, .4, opened) + away
    for (const element of [this.road, this.trim, this.floor, this.jeep, this.air]) put(element, 'transform', `translateY(${(sunk * depth).toFixed(2)}px)`)

    // 照片从左到右一张张贴上；打开信时往四边让开
    let i = 0
    for (const [key, { element, pale }] of this.print) {
      const p = layout.prints[key]
      const start = .2 + i * .09
      i += 1
      const down = at(start, .3, opened)
      const [dx, dy] = [p.x - width / 2, p.y - height * .46]
      const far = Math.hypot(dx, dy) || 1
      moved(element, dx / far * away * width * .32, dy / far * away * height * .30, p.turn + (1 - down) * 5 + away * (dx > 0 ? 7 : -7), mix(1.12, 1, down))
      put(element, 'opacity', smooth(start, start + .08, opened) * mix(1, .3, pale.value) * (1 - smooth(.08, .35, read)))
      put(element, 'visibility', read >= .36 ? 'hidden' : '')
    }
    const seated = {}
    for (const [name, face] of this.face) {
      const { print } = layout.faces[name]
      const order = PRINTS.indexOf(print)
      const n = seated[print] = (seated[print] ?? -1) + 1
      const start = .2 + order * .09 + .24 + n * .05
      const down = at(start, .14, opened)
      const line = face.pale.target ? null : this.tie.find(tie => !tie.button.hidden && tie.drawn.target && (tie.a === name || tie.b === name) && name !== this.person)
      const nod = line ? Math.sin(Math.PI * smooth(.62, 1, line.drawn.value)) * .05 : 0
      const p = layout.prints[print]
      const [dx, dy] = [p.x - width / 2, p.y - height * .46]
      const far = Math.hypot(dx, dy) || 1
      moved(face.link, dx / far * away * width * .32, dy / far * away * height * .30, 0, mix(1.25, 1, down) + nod + face.lift.value * .04)
      put(face.link, 'opacity', smooth(start, start + .06, opened) * mix(1, .3, face.pale.value) * (1 - smooth(.04, .28, read)))
    }
    put(this.faces, 'visibility', read >= .3 ? 'hidden' : '')

    // 看信时俯身凑近桌面：桌子近一点，窗子照不到的那边暗下去
    const lean = smooth(0, .7, read)
    put(this.desk, 'transform', `scale(${(1 + lean * .09).toFixed(4)})`)
    put(this.desk, 'opacity', mix(.88, 1, lean))                       // 底下垫着同一个木色：首屏木纹淡一成多，让照片当主角
    put(this.dusk, 'opacity', lean)

    // 标题、按钮、那捆信
    const there = smooth(1.15, 1.45, opened)
    for (const element of [this.brand, this.nav]) put(element, 'opacity', there)
    const slide = smooth(0, .4, read)
    const corner = [width - layout.bundle.w * .52, height - layout.bundle.w * .28]
    moved(this.bundle, mix(0, corner[0] - layout.bundle.x, slide), mix(0, corner[1] - layout.bundle.y, slide) + (1 - there) * 14 * u, layout.bundle.turn - slide * 3, mix(1, .92, slide))
    put(this.bundle, 'opacity', there * mix(1, .3, this.pack.value))

    // 信封从捆里抽出来，信纸从信封里上来，字一行行露出，最后照片拍上去
    const { letter } = this
    const reading = read > 0 && letter
    for (const element of [this.envelope, this.sheet]) put(element, 'visibility', reading ? 'visible' : 'hidden')
    if (this.focusLater && this.file && reading) this.focus()
    if (reading) {
      const pull = at(.05, .4, read)
      const box = this.envelope
      const [ex, ey] = letter.envelope
      moved(box, mix(layout.bundle.x - ex, 0, pull), mix(layout.bundle.y - ey - 30 * u, 0, pull), mix(4, -9, pull), mix(.45, 1, pull))
      put(box, 'opacity', smooth(.05, .14, read))
      const up = at(.3, .32, read)
      const turn = this.turned.value * .5
      const fresh = this.old ? at(.08, .36, turn) : 1
      const fromEnvelope = [ex - letter.left - letter.w / 2, ey - letter.top - letter.h / 2]
      moved(this.sheet, fromEnvelope[0] * (1 - up) * .9 + (1 - fresh) * width * .5, fromEnvelope[1] * (1 - up) * .9 + (1 - fresh) * height * .55, (1 - up) * 13 + (1 - fresh) * 13, mix(.5, 1, up))
      put(this.sheet, 'opacity', smooth(.28, .36, read) * (this.old ? smooth(.06, .14, turn) : 1))
      const clock = this.old ? turn + .55 : read                       // 换人时字早就写好了，只再拍一次照片
      const shown = this.old ? 1 : smooth(.52, .92, read)
      const { lines, read: { top }, long, seen, print, face } = this.written
      put(lines, 'clipPath', shown < 1 ? `inset(0 0 ${Math.max(0, long - top - shown * seen).toFixed(1)}px 0)` : '')      // 只算露在外面的那一段，信再长也是同样快
      const slap = at(.85, .14, clock)
      put(print, 'transform', `rotate(-3deg) scale(${mix(1.2, 1, slap).toFixed(4)})`)
      put(print, 'opacity', smooth(.84, .88, clock))
      put(face, 'opacity', smooth(.93, .97, clock))
      put(face, 'scale', mix(1.2, 1, at(.93, .14, clock)).toFixed(4))
      if (this.old) {
        const gone = smooth(0, .34, turn)
        moved(this.old, -gone * width * .62, -gone * height * .5, -gone * 14)
        put(this.old, 'visibility', 'visible')
        put(this.old, 'opacity', 1 - smooth(.18, .34, turn))
        if (this.turned.still) { this.old.remove(); this.old = null; this.apply() }
      }
    }

    for (const tie of this.tie) {
      if (tie.button.hidden) continue
      if (!tie.drawn.target && !tie.drawn.value) { tie.button.hidden = true; tie.core.removeAttribute('d'); continue }
      if (!tie.curve) continue
      const toward = tie.a === (this.person ?? tie.a)                  // 总是从选中的人往外画
      const done = settle(tie.drawn.value)
      const path = toward ? this.stroke(tie, done) : this.stroke({ ...tie, from: tie.to, to: tie.from }, done)
      for (const part of [tie.halo, tie.core, tie.hit]) part.setAttribute('d', path)
      put(tie.button, 'opacity', mix(1, .42, tie.soft.value) * (1 - smooth(0, .12, read)))
    }
  }
}
