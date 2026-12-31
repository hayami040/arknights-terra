// 米纳特哈玛仪的界面：城底下倒悬水晶的大厅 → 点一个人，天黑，光收到水晶尖上，再连到和他有关的人 → 走到他的水晶跟前，铜架上放下一张导览页。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
// 大厅是 hall.js 用渲好的图合的，每样东西摆在哪、线怎么绕在 layout.js，位置的数在 seats.js（脚本写的）。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn } from '../../js/wires.js'
import { Hall } from './hall.js'
import { bondsOf, hexBox, layoutFor, mirrored, nameBox } from './layout.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.9                    // 开场几秒
const WAIT = 1.6                       // 图还没到时，开场最多等几秒
const WALK = 1.0                       // 走到水晶跟前几秒
const UNROLL = .62                     // 纸放下来几秒
const THERE = .74                      // 走到几成就开始放纸
const BREATH = 1000 / 34               // 停稳以后画面自己动，一秒三十帧就够
const UNKNOWN = '没写'                  // 关系文件里没写是哪国人的，不写国名，也没有地方可去
const FLAT = [253 / 255, 245 / 255, 225 / 255]                // 推进到最后那块屋顶的颜色，和名单里的 colour 一样
const PAPER = 660                       // 竖窗那张纸的图有多高（设计稿的单位）
const LINE = 38                         // 介绍一行几个字，纸上的字都收在这么宽的一栏里
const STROKES = [['haze', 20], ['halo', 9], ['core', 4.2], ['heart', 2.1], ['spark', .9]]          // 一条光线五层，从外到里，各多粗

const BIOS = await loadBios('menat')     // 每个人的介绍，见 docs/人物档案/做法.md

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
const file = name => new URL(name, import.meta.url).href
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
// decoding 用 sync：和旁边的字在同一帧里出来，不会字先到、纸后到；费时的解码在点人时先做掉，见 fetchStand()
const picture = (src, className) => make('img', { src: file(`img/${src}`), className, alt: '', draggable: false, decoding: 'sync' })
const ease = t => { const v = clamp01(t); return v * v * v * (v * (v * 6 - 15) + 10) }

export const mount = options => new Menat(options)

class Menat {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.hot = null                                              // 指着哪条线
    this.frame = 0
    this.lastTime = 0
    this.clock = 0                                               // 会动的东西用的时间
    this.breath = 0                                              // 停稳以后自己动的那一轮
    this.open = new Run(0, OPENING, .5)
    this.night = new Spring(0, 8)
    this.pulse = new Run(1, .9)                                  // 点一个人，水晶尖闪一下
    this.filed = new Run(0, WALK, .8)
    this.paste = new Run(0, UNROLL, .26)                         // 纸放下来几成
    this.long = new Spring(0, 14)                                // 纸多长
    this.content = null                                          // 纸上现在写的是谁
    this.paths = new Map()                                       // 谁 → 他的线怎么绕
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const redraw = () => { this.drawn = null; this.wake() }
    root.append(
      draw('svg', { width: 0, height: 0, class: 'inks', 'aria-hidden': 'true' }, draw('radialGradient', { id: 'menat-head' }, draw('stop', { offset: 0, 'stop-color': '#f1f4ff', 'stop-opacity': .95 }), draw('stop', { offset: .2, 'stop-color': '#8ca0ff', 'stop-opacity': .55 }), draw('stop', { offset: 1, 'stop-color': '#2840ff', 'stop-opacity': 0 }))),
      this.canvas = make('canvas', { className: 'hall' }),
      this.plain = make('div', { className: 'plain', hidden: true }),
      this.mirror = make('canvas', { className: 'mirror' }),
      this.groups = make('div', { className: 'groups' }),
      this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.booth = make('article', { className: 'booth' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, make('img', { src: file('img/cat.svg'), alt: '', draggable: false }), make('span', { textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.booth.append(
      this.stage = make('div', { className: 'stage', ariaHidden: 'true' }),
      this.title = make('h2', { tabIndex: -1 }),
      this.sheet = make('div', { className: 'file' }, this.roll = make('div', { className: 'roll' }, this.print = make('div', { className: 'print' }))),
      this.curl = make('div', { className: 'curl', ariaHidden: 'true' }),
      this.rod = make('div', { className: 'rod', ariaHidden: 'true' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '放回导览页')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.face = new Map(data.people.map(person => [person.name, this.makeFace(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.hall = Hall.create(this.canvas, redraw)
    if (!this.hall) this.withoutCard()
    this.canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); if (!this.gone) { this.hall = null; this.withoutCard(); redraw() } })
    this.seen = () => (document.hidden ? this.rest() : this.stir())
    document.addEventListener('visibilitychange', this.seen)
    this.listen()
  }

  /** 没有显卡画布：垫两张渲好的图，白天和夜里靠透明度换 */
  withoutCard() {
    this.canvas.hidden = true
    this.plain.hidden = false
    this.root.classList.add('bare')
  }

  /** 列表里的小六角：头像，或者他水晶里刻的那件东西。person 是 null 时是外面没有头像的人 */
  hex(person) {
    const outer = hexagon([0, 0, 100, 115.47])
    const image = draw('svg', { viewBox: '0 0 100 115.47', class: 'gem hex', 'aria-hidden': 'true' }, draw('path', { d: outer, class: person ? 'edge' : 'unknown' }))
    if (!person) return image
    const id = `gem-${Math.random().toString(36).slice(2, 9)}`
    const src = person.face ? `people/${encodeURIComponent(person.name)}.webp` : `img/gem-${this.numbers.get(person.name)}.webp`
    const inner = hexagon([6, 6.93, 94, 108.54])
    image.append(draw('clipPath', { id }, draw('path', { d: inner })), draw('path', { d: inner, class: person.era === 'past' ? 'ground past' : 'ground' }), draw('image', { href: file(src), x: 0, y: 7.7, width: 100, height: 100, 'clip-path': `url(#${id})` }))
    return image
  }

  makeFace(person) {
    // 水晶已经在大厅的图里，这里只有名字和一个看不见的六角：点得到，键盘走到时描一圈
    const ring = draw('svg', { viewBox: '0 0 100 115.47', class: 'ring', 'aria-hidden': 'true' }, draw('path', { d: hexagon([-3, -3.5, 103, 118.97]) }))
    const name = make('span', { textContent: person.name })
    const more = make('em', {}, '导览页', arrow())
    const link = make('a', { className: 'face', draggable: false }, ring, name, more)
    this.faces.append(link)
    return { person, link, name, more, pale: new Spring(0, 9), chosen: new Spring(0, 12), warm: new Spring(0, 14) }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const strokes = STROKES.map(([name, width]) => ({ path: draw('path', { class: name }), width }))
    const hit = draw('path', { class: 'hit' })
    const heads = [0, 1].map(() => draw('circle', { r: 1, class: 'head' }))
    button.append(draw('svg', { 'aria-hidden': 'true' }, ...strokes.map(s => s.path), ...heads, hit))
    this.ties.append(button)
    return { ...tie, button, strokes, heads, hit, drawn: new Spring(0, 8), heat: new Spring(0, 16), curve: null, from: tie.a, hits: 0 }
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file: filed = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(filed && this.person)
    this.heatUp(null)
    this.retarget(before)
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focusWanted = this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  enter(instant = false) {
    this.open.to(1)
    this.waited = 0
    if (instant || this.reducedMotion.matches) this.open.set(1)
    this.wake()
  }

  exit() {
    this.open.to(0)
    if (this.reducedMotion.matches) this.open.set(0)
    this.heatUp(null)
    this.wake()
  }

  focus() {
    this.focusWanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    this.rest()
    clearTimeout(this.timer)
    document.removeEventListener('visibilitychange', this.seen)
    this.gone = true
    this.hall?.destroy()
    this.root.replaceChildren()
  }

  resize(width, height, density) {
    const layout = this.layout = layoutFor(width, height)
    const { root } = this
    this.numbers = new Map(Object.keys(layout.plan.people).map((name, i) => [name, i]))
    root.style.setProperty('--u', layout.u)
    root.style.setProperty('--s', layout.s)
    root.dataset.mode = layout.mode
    const size = Math.max(16, Math.round(layout.s * 16)), [, , wide] = layout.booth.paper                                  // 字号取整数，一行才排得下整数个字
    root.style.setProperty('--read', `${size}px`)
    root.style.setProperty('--edge', `${Math.max(width <= 640 ? 16 : layout.s * (layout.mode === 'tall' ? 28 : 40), (wide - LINE * size) / 2).toFixed(2)}px`)
    for (const [name, { link }] of this.face) {
      const { x, y, r, name: [nx, ny], font, lift, big, past } = layout.people[name]
      for (const [key, value] of Object.entries({ r, font, lift, nx: nx - x, ny: ny - y })) link.style.setProperty(`--${key}`, `${value.toFixed(2)}px`)
      link.classList.toggle('big', big)
      link.classList.toggle('past', past)
      link.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`
    }
    this.groups.replaceChildren(...layout.groups.map(({ id, at: [x, y], font }) => {
      const label = make('p', { textContent: this.data.sections[id].name })
      Object.assign(label.style, { left: `${x}px`, top: `${y}px`, fontSize: `${font}px` })
      return label
    }), Object.assign(make('p', { className: 'era', textContent: '千年前' })))
    Object.assign(this.groups.lastChild.style, { left: `${layout.era.at[0]}px`, top: `${layout.era.at[1]}px`, fontSize: `${layout.era.font}px` })
    this.drawn = null
    this.hall?.resize(layout, density)
    this.dressBooth()
    this.readyMirror()
    this.paths.clear()
    if (this.person && !this.file) this.routeTies(this.person)
    if (this.content) { this.fill(this.content, true); this.long.set(this.long.target) }
    if (this.hot) this.placeSay(this.hot)
    this.apply()
    this.prepare()
  }

  // ---------- 每样东西该往哪去 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  retarget(before) {
    const { person, file: filed } = this
    const ties = person ? this.tiesOf(person) : []
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    this.night.to(person ? 1 : 0)
    if (person && person !== before.person && !filed) this.pulse.set(0).to(1)
    for (const [name, face] of this.face) {
      face.pale.to(person && !near.has(name) ? 1 : 0)
      face.chosen.to(!filed && name === person ? 1 : 0)
      face.warm.to(0)
    }
    for (const tie of this.tie) {
      const on = !filed && ties.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 5.8 : 5) : 17
    }
    if (person && !filed && this.layout) this.routeTies(person)
    if (person && this.layout) this.fetchStand(person)
    if (filed && !before.file) this.near = person                 // 从大厅走过去，镜头对着谁
    if (filed && !before.file) this.fresh = true                  // 放回去以后再打开同一个人，从头看
    this.filed.to(filed ? 1 : 0)
  }

  // ---------- 线 ----------

  faceBox(name) {
    return hexBox(this.layout.people[name])
  }

  /** 这个人的线各怎么绕。算过的记着，窗口变了重算 */
  pathsOf(person) {
    const known = this.paths.get(person)
    if (known) return known
    const paths = new Map(bondsOf(this.layout, this.tie, person, [this.boxOf(this.brand), this.boxOf(this.leave)].filter(Boolean)).map(({ tie, ...path }) => [tie, path]))
    this.paths.set(person, paths)
    return paths
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = [...this.people.keys()].find(name => !this.paths.has(name))
    if (this.preparing || !next) return
    this.preparing = true
    idle(() => {
      this.preparing = false
      if (this.gone) return
      this.pathsOf(next)
      this.prepare()
    })
  }

  routeTies(person) {
    for (const [tie, { curve, hits, boxes }] of this.pathsOf(person)) {
      const forward = tie.from === person
      Object.assign(tie, { curve: forward ? curve : [...curve].reverse(), boxes: forward ? boxes : [...boxes].reverse(), hits })
      tie.start = edgeOf(tie.curve, tie.boxes[0], 'from', 1)
      tie.end = edgeOf(tie.curve, tie.boxes[1], 'to', 1)
    }
  }

  boxOf(element) {
    if (!element.offsetWidth) return null
    let [x, y] = [element.offsetLeft, element.offsetTop]
    if (element.parentElement === this.nav) { x += this.nav.offsetLeft; y += this.nav.offsetTop }
    return [x, y, x + element.offsetWidth, y + element.offsetHeight]
  }

  // ---------- 链接、读屏、焦点 ----------

  describe() {
    const { person, file: filed } = this
    for (const [name, { link }] of this.face) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })
      link.setAttribute('aria-label', name + (chosen ? '，走近看导览页' : ''))
      link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.ties.inert = filed
    this.putBack.hidden = !filed
    if (filed) this.putBack.href = this.href({ person })
    this.booth.inert = !filed
  }

  /** 键盘焦点跟着画面走：打开导览页落在名字上，放回去落回他 */
  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    if (wanted === 'file') {
      // 字还没露出来时浏览器不给焦点，等它露出来再给，见 applyBooth()
      if (this.content !== this.person || this.booth.style.visibility !== 'visible') return
      this.focusWanted = null
      return this.title.focus({ preventScroll: true })
    }
    this.focusWanted = null
    const target = wanted === 'top' ? this.brand : this.face.get(wanted).link
    if (document.activeElement !== target) target.focus({ preventScroll: true })
  }

  // ---------- 指到线、指到人 ----------

  listen() {
    const { root } = this
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    let near = null
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    const warm = target => {                                       // 指着谁，谁的水晶亮一点
      const link = target instanceof Element ? target.closest('.face') : null
      if (link === this.warmed) return
      this.warmed = link
      for (const face of this.face.values()) face.warm.to(face.link === link ? 1 : 0)
      this.wake()
    }
    root.addEventListener('pointermove', event => {
      if (event.pointerType === 'touch') return
      aim(tieAt(event.target), [event.clientX, event.clientY])
      warm(event.target)
    })
    root.addEventListener('pointerleave', () => { aim(null); warm(null) })
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(this.timer)
      this.heatUp(tieAt(event.target))
    })
    this.ties.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)      // 触屏没有悬停，点一下出字
    })
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.face.values()].find(({ link }) => link.contains(target))?.person.name
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file || tie?.drawn.target !== 1) tie = null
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
    const near = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.start, tie.end, (i + 1) / 26)))
    const avoid = [
      ...[...this.face.keys()].flatMap(name => { const cost = near.has(name) ? 8 : 5, [a, b, c, d] = this.faceBox(name), [e, f, g, h] = nameBox(layout, name); return [{ box: [a - 6, b - 6, c + 6, d + 6], cost }, { box: [e - 4, f - 2, g + 4, h + (name === this.person ? 20 : 2)], cost: cost * .8 }] }),
      ...[this.boxOf(this.brand), this.boxOf(this.leave)].filter(Boolean).map(box => ({ box, cost: 6 })),
    ]
    const { left, top } = placeCaption({ points, avoid, near: point, size: [say.offsetWidth + 8, say.offsetHeight + 8], view: [layout.width, layout.height], gaps: [12, 26, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 水晶跟前：铜架、石墩、导览页 ----------

  /** 换了镜头才重新摆：底图、纸、铜杆各放在哪 */
  dressBooth() {
    const { layout, stage } = this
    const { mode, u, x0, y0, plan: { size: [w, h], pad: [left, top, right, bottom] }, booth } = layout
    const spot = (element, x, y, width, height) => Object.assign(element.style, { left: `${x0 + x * u}px`, top: `${y0 + y * u}px`, width: `${width * u}px`, height: `${height * u}px` })
    if (stage.dataset.mode !== mode) {
      stage.dataset.mode = mode
      stage.replaceChildren(this.ground = picture(`${mode}-booth.webp`, 'ground'), this.stands = make('div', { className: 'stands' }))
      this.paperImage = picture(`${mode}-paper.webp`, 'paper')
      this.paperMore = picture(`${mode}-paper.webp`, 'paper longer')           // 竖窗的纸放得比图长，下面接一张
      this.roll.replaceChildren(this.paperImage, this.paperMore, this.print)
      this.rod.replaceChildren(picture(`${mode}-rod.webp`, ''))
      this.shown = null
      this.plain.replaceChildren(...(this.hall ? [] : [picture(`${mode}-day.webp`, 'noon'), picture(`${mode}-lit.webp`, 'dusk')]))
    }
    const crop = mode === 'tall' ? { stand: [290, 120, 240, 230], paper: [30, 410, 760, Math.max(PAPER, (booth.most + 20 - y0) / u - 410)], rod: [30, 760] } : { stand: [150, 300, 280, 280], paper: [500, 60, 920, 800], rod: [500, 920] }
    this.crop = crop
    this.paperMore.hidden = crop.paper[3] <= PAPER
    for (const image of [this.paperImage, this.paperMore]) image.style.height = mode === 'tall' ? `${PAPER * u}px` : ''
    this.paperMore.style.top = `${PAPER * .62 * u}px`
    for (const element of [this.ground, ...this.plain.children]) spot(element, -left, -top, w + left + right, h + top + bottom)
    spot(this.stands, ...crop.stand)
    spot(this.sheet, crop.paper[0], crop.paper[1], crop.paper[2], crop.paper[3])
    Object.assign(this.rod.style, { left: `${x0 + crop.rod[0] * u}px`, width: `${crop.rod[1] * u}px` })
    Object.assign(this.title.style, { left: `${booth.name[0]}px`, top: `${booth.name[1]}px` })
    const [px, , wide] = booth.paper
    this.sheetTop = y0 + crop.paper[1] * u
    this.hang = y0 + plan1(layout) * u                              // 纸从哪一行开始往下放
    Object.assign(this.curl.style, { left: `${px + 2 * u}px`, width: `${wide - 4 * u}px` })
    Object.assign(this.print.style, { left: `${px - (x0 + crop.paper[0] * u)}px`, width: `${wide}px`, top: `${booth.paper[1] - this.sheetTop}px` })
    this.booth.style.transformOrigin = `${booth.crystal[0]}px ${booth.crystal[1]}px`
  }

  /** 点了谁，就先把他跟前那块水晶取来、解好，连同底图和纸，走过去时已经在了 */
  fetchStand(name) {
    const src = `${this.layout.mode}-stand-${this.numbers.get(name)}.webp`
    this.kept ??= new Map()
    if (!this.kept.has(src)) this.kept.set(src, picture(src, 'stand'))
    for (const image of [this.kept.get(src), this.ground, this.paperImage, this.rod.firstChild]) image.decode().catch(() => {})
    return this.kept.get(src)
  }

  /** 石墩上换成谁的水晶。旧的留着淡掉 */
  stand(name) {
    if (this.shown === name) return
    this.shown = name
    const image = this.fetchStand(name)
    const old = [...this.stands.children].filter(e => e !== image)
    this.stands.append(image)
    const done = () => { if (this.shown === name) old.forEach(e => e.remove()) }
    if (!old.length || this.reducedMotion.matches || this.filed.value < .05) return done()
    image.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, easing: 'ease-out' }).finished.then(done, done)
  }

  /** 纸上写谁。same：还是他，只是窗口变了要重排 */
  fill(name, same = false) {
    const { data, layout, print } = this
    const person = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('menat', name, same)
    this.content = name
    this.stand(name)
    const row = (other, tie, href, nation) => {
      const known = nation !== UNKNOWN
      const line = make(known ? 'a' : 'div', { className: `row${tie.strength === 1 ? ' strong' : ''}`, ...(known ? { href, draggable: false } : {}) },
        this.hex(other), make('b', { textContent: other?.name ?? tie.b }), make('span', { textContent: tie.summary }), ...(nation && known ? [make('i', { textContent: nation })] : []), ...(known ? [arrow()] : []))
      if (nation) line.dataset.nation = nation
      return make('li', {}, line)
    }
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), tie, this.href({ person: other, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === name).map(tie => row(tie.face ? { name: tie.b, face: true } : null, tie, tie.place && this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const side = [person.era === 'past' ? '千年前' : data.sections[person.section]?.name, person.fate].filter(Boolean).join('，')          // 归哪一方，后来怎样
    const groups = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    // 基础档案、介绍、关系在同一栏里，一起滚
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${name}的导览页` }, ...[factsOf(bio), bio && storyOf(bio, data, BIOS._words)].filter(Boolean), make('div', { className: 'rows' }, ...groups))
    const more = which => {
      const button = make('button', { className: `more ${which}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: which === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (which === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    this.title.replaceChildren(make('span', { textContent: name }))
    this.title.ariaLabel = person.full
    const facts = [person.full !== name ? person.full : null, side || null].filter(Boolean)
    print.replaceChildren(
      make('div', { className: 'who' }, make('p', { className: 'why', textContent: person.why }), ...(facts.length ? [make('p', { className: 'facts' }, ...(person.full !== name ? [make('span', { className: 'full', textContent: person.full })] : []), ...(side ? [make('span', { className: 'side', textContent: side })] : []))] : [])),
      make('div', { className: 'scroll' }, list, more('up'), more('down')),
    )
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const rest = foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: () => { const { scrollTop } = list; this.cut(); list.scrollTop = scrollTop; mark(); this.wake() } })
    if (rest) list.append(rest)
    this.cut()
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    mark()
  }

  /** 先放开量一量字要多高，再定纸放多长：短的收矮，长的放到底再滚 */
  cut() {
    const { layout, print } = this
    print.style.height = 'auto'
    const height = Math.min(layout.booth.most - layout.booth.paper[1], Math.ceil(print.offsetHeight))
    print.style.height = `${height}px`
    this.bottom = layout.booth.paper[1] + height
    const long = this.bottom - this.hang
    this.paste.value < .02 ? this.long.set(long) : this.long.to(long)
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.night, this.long, ...[...this.face.values()].flatMap(face => [face.pale, face.chosen, face.warm]), ...this.tie.flatMap(tie => [tie.drawn, tie.heat])]
  }

  wake() {
    if (this.gone) return
    this.rest()
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.clock += seconds
    this.turnPages()
    // 开场要用的图还没到，先等一等；等太久就不等了
    const holding = this.open.target === 1 && this.open.value === 0 && this.hall && !this.hall.ready && (this.waited += seconds) < WAIT
    let busy = holding
    for (const part of [...(holding ? [] : [this.open]), this.filed, this.paste, this.pulse, ...this.springs]) busy = part.step(seconds) || busy
    busy ||= this.file && this.paste.value < 1
    this.apply()
    this.lastTime = busy ? time : 0
    busy ? this.wake() : this.stir()
  }

  /** 停稳了：水光、灯火、碎光自己接着动。走到水晶跟前、切到别的标签页、系统要求少动时都不动 */
  stir() {
    if (this.breath || this.frame || this.gone || document.hidden || this.reducedMotion.matches || !this.hall?.ready || this.open.value < 1 || this.filed.value === 1) return
    let last = 0
    const beat = now => {
      this.breath = requestAnimationFrame(beat)
      if (now - last < BREATH) return
      if (last) this.clock += Math.min(.1, (now - last) / 1000)
      last = now
      this.applyHall()
    }
    this.breath = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.breath)
    this.breath = 0
  }

  /** 纸上换内容：旧的先卷上去，再写新的，走到跟前了往下放 */
  turnPages() {
    const wanted = this.file ? this.person : null
    if (wanted && (this.content !== wanted || this.fresh) && this.paste.value === 0) this.fill(wanted)
    this.fresh = false
    this.paste.to(wanted && this.content === wanted && this.filed.value >= THERE ? 1 : 0)
  }

  /** 不演，直接到位；fade 时画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    if (this.file && this.layout && (this.content !== this.person || this.fresh)) this.fill(this.person)
    this.fresh = false
    for (const spring of this.springs) spring.set(spring.target)
    this.pulse.set(1)
    this.filed.set(this.file ? 1 : 0)
    this.paste.set(this.file ? 1 : 0)
    this.apply()
    if (fade) for (const layer of [this.canvas, this.groups, this.ties, this.faces, this.booth]) layer.animate([{ opacity: .2 }, { opacity: 1 }], { duration: 180, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING                      // 换成秒，下面按秒写
    const near = 1 - smooth(.04, .30, this.filed.value)            // 走过去时，大厅里的字先退掉
    this.applyHall()
    this.brand.style.opacity = smooth(1.35, 1.75, opened)
    this.nav.style.opacity = smooth(1.45, 1.9, opened)
    this.groups.style.opacity = smooth(1.35, 1.8, opened) * mix(1, .4, this.night.value) * near
    for (const face of this.face.values()) this.applyFace(face, opened, near)
    let wires = false
    for (const tie of this.tie) wires = this.applyTie(tie) || wires
    this.applyMirror(wires)
    this.applyBooth()
  }

  /** 第几个人什么时候浮出来：离水晶近的先，远的后 */
  comes(name, opened) {
    const { people, tip, u } = this.layout
    const { x, y } = people[name]
    const late = .62 + Math.min(1, Math.hypot(x - tip[0], y - tip[1]) / (820 * u)) * .62
    return smooth(late, late + .42, opened)
  }

  applyHall() {
    const { hall, layout } = this
    if (!layout) return
    const opened = this.open.value * OPENING
    const night = this.night.value
    if (!hall) { this.root.style.setProperty('--dusk', night); return }
    const inside = this.filed.value < 1
    this.canvas.style.visibility = inside ? 'visible' : 'hidden'
    if (!inside) return
    const still = this.reducedMotion.matches
    const who = new Float32Array(48)
    for (const [name, i] of this.numbers) {
      const { pale, warm } = this.face.get(name)
      who[i * 3] = 1 - pale.value
      who[i * 3 + 1] = this.comes(name, opened)
      who[i * 3 + 2] = Math.max(0, warm.value)
    }
    const beat = this.pulse.value
    const going = this.filed.value > 0 && this.near ? this.walk() : null              // 走过去：大厅朝他那块水晶放大
    const goal = going?.from ?? { x: 0, y: 0 }
    hall.draw({
      focus: [goal.x, goal.y, smooth(.08, .72, this.filed.value)], nearer: going ? [goal.x, goal.y, ...going.at] : [0, 0, 0, 0], zoom: going ? going.size / goal.r : 1, open: opened, sink: 1 - settle(opened / 1.5), warm: 1 - smooth(.05, .95, opened), night, flat: FLAT, who, time: this.clock % 3600, alive: still ? 0 : smooth(.3, 1.2, opened),
      flash: .72 + 1.1 * smooth(0, .22, beat) * (1 - smooth(.22, 1, beat)),
    })
  }

  /** 走到一半时，那块水晶在哪、多大 */
  walk() {
    const from = this.layout.people[this.near]
    const [x, y, r] = this.layout.booth.crystal
    const e = ease(this.filed.value)
    return { from, at: [mix(from.x, x, e), mix(from.y, y, e)], size: Math.exp(mix(Math.log(from.r), Math.log(r), e)), full: r }
  }

  applyFace(face, opened, near) {
    const { link, name, more, chosen, pale } = face
    const seen = smooth(1.3, 1.75, opened) * near
    link.style.visibility = seen > .004 ? 'visible' : 'hidden'
    if (seen <= .004) return
    link.style.opacity = seen
    link.style.zIndex = pale.value > .5 ? 1 : 2
    name.style.opacity = mix(1, .36, pale.value)
    link.style.setProperty('--on', chosen.value.toFixed(3))
    more.style.visibility = chosen.value > .02 ? 'inherit' : 'hidden'
  }

  applyTie(tie) {
    const shown = tie.drawn.value > .004 && tie.curve
    tie.button.hidden = !shown && tie.drawn.target === 0
    if (!shown) return false
    const outward = tie.from === this.person || !this.person         // 从现在看着的这个人出发，往对方长过去
    const [t0, t1] = outward ? [tie.start, mix(tie.start, tie.end, tie.drawn.value)] : [mix(tie.end, tie.start, tie.drawn.value), tie.end]
    const d = piece(tie.curve, t0, t1)
    const u = Math.max(.8, this.layout.u)
    const heat = Math.max(0, tie.heat.value)
    const thick = (tie.strength === 1 ? 1 : .62) * (1 + heat * .35) * u
    for (const { path, width } of tie.strokes) {
      path.setAttribute('d', d)
      path.style.strokeWidth = `${(width * thick).toFixed(2)}px`
    }
    tie.hit.setAttribute('d', d)
    for (const [i, t] of [t0, t1].entries()) {
      const [x, y] = pointOn(tie.curve, t)
      const moving = 1 + (outward === Boolean(i) ? 1.1 * (1 - tie.drawn.value) : 0)          // 长着的那一头亮一点
      for (const [key, value] of Object.entries({ cx: x, cy: y, r: 15 * thick * moving })) tie.heads[i].setAttribute(key, value.toFixed(2))
    }
    tie.button.style.opacity = Math.min(1, tie.drawn.value * 4) * (1 + Math.min(0, tie.heat.value) * .6)
    Object.assign(tie, { t0, t1 })
    return true
  }

  // ---------- 光线在地上的倒影 ----------

  readyMirror() {
    const { layout, mirror } = this
    mirror.width = Math.round(layout.width / 4)                    // 画得小，铺开自然就虚了
    mirror.height = Math.round(layout.height / 4)
    if (this.floorMode === layout.mode) return
    this.floorMode = layout.mode
    this.floor = null
    const image = new Image()
    image.onload = () => { if (this.floorMode === layout.mode) { this.floor = image; this.wake() } }
    image.src = file(`img/${layout.mode}-floor.webp`)
  }

  applyMirror(wires) {
    const { mirror, layout, floor } = this
    if (!wires || !floor) { if (this.mirrored) { this.mirrored = false; mirror.style.visibility = 'hidden' } return }
    this.mirrored = true
    mirror.style.visibility = 'visible'
    const brush = mirror.getContext('2d')
    brush.setTransform(1, 0, 0, 1, 0, 0)
    brush.globalCompositeOperation = 'source-over'
    brush.clearRect(0, 0, mirror.width, mirror.height)
    brush.setTransform(.25, 0, 0, .25, 0, 0)
    brush.globalCompositeOperation = 'lighter'
    brush.lineCap = brush.lineJoin = 'round'
    for (const tie of this.tie) {
      if (tie.button.hidden || !(tie.drawn.value > .004) || !tie.curve) continue
      const [from, to] = [tie.from, tie.from === tie.a ? tie.b : tie.a].map(name => layout.people[name])
      brush.beginPath()
      for (let i = 0; i <= 28; i += 1) { const t = mix(tie.t0, tie.t1, i / 28); brush.lineTo(...mirrored(layout, pointOn(tie.curve, t), t, from, to)) }
      brush.globalAlpha = Number(tie.button.style.opacity) * (tie.strength === 1 ? .085 : .05)
      for (const [colour, width] of [['#2d4bff', 18], ['#8398ff', 7]]) { brush.strokeStyle = colour; brush.lineWidth = width * layout.u; brush.stroke() }
    }
    const { u, x0, y0, plan: { size: [w, h], pad: [left, top, right, bottom] } } = layout
    brush.globalAlpha = 1
    brush.globalCompositeOperation = 'destination-in'
    brush.drawImage(floor, x0 - left * u, y0 - top * u, (w + left + right) * u, (h + top + bottom) * u)
  }

  // ---------- 走到跟前、放下纸 ----------

  applyBooth() {
    const { booth, filed, paste, layout } = this
    const going = filed.value > 0 && this.content
    booth.style.visibility = going ? 'visible' : 'hidden'
    if (this.focusWanted === 'file' && this.file && going) this.settleFocus()
    if (!going) return
    const { at: [px, py], size, full } = this.walk()
    const k = size / full
    booth.style.opacity = smooth(.84, .985, k)                      // 大厅放大到差不多了，才换成跟前这张
    booth.style.transform = k < 1 ? `translate(${(px - layout.booth.crystal[0]).toFixed(2)}px, ${(py - layout.booth.crystal[1]).toFixed(2)}px) scale(${k.toFixed(4)})` : ''
    // 纸从横杆上放下来：外框往上收、里面往下补，只动位置，不动大小
    const down = settle(paste.value)
    const bottom = this.hang + this.long.value * down
    const { u } = layout
    const hidden = layout.y0 + (this.crop.paper[1] + this.crop.paper[3]) * u - bottom
    this.sheet.style.transform = `translateY(${(-hidden).toFixed(2)}px)`
    this.roll.style.transform = `translateY(${hidden.toFixed(2)}px)`
    this.sheet.style.visibility = paste.value > 0 ? 'inherit' : 'hidden'
    this.rod.style.transform = `translateY(${bottom.toFixed(2)}px) translateY(-50%)`
    const rolled = 1 - paste.value
    this.curl.style.opacity = smooth(0, .12, rolled)
    this.curl.style.transform = `translateY(${bottom.toFixed(2)}px) translateY(-100%) scaleY(${(.25 + .75 * Math.sqrt(rolled)).toFixed(3)})`
  }
}

/** 横杆底下，纸露出来的第一行 */
const plan1 = ({ plan: { file: { bar } } }) => bar + 10
