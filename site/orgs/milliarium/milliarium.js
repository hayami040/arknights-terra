// 弥利亚留姆的界面：信标塔中控室里的全息海图 → 点一个人看他的关系 → 海图放倒，浮出他的那一页。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
// 每样东西都由几个弹簧和进度推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { Chart } from './chart.js'
import { layoutFor, onChart } from './layout.js'
import { LOGOS } from './logos.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.8                    // 开场多少秒，下面按秒写
const GROUND = [11 / 255, 21 / 255, 26 / 255]      // 底色 #0b151a
const REST = 1000 / 30                 // 停着的时候水面隔多久画一次（毫秒）
const PLAZA = [.42, .40]               // 推进停在城东南这块圆广场，开场从它四周亮起
const asset = file => new URL(`img/${file}`, import.meta.url).href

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
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 6, height: 9, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))

const BIOS = await loadBios('milliarium')

export const mount = options => new View(options)

class View {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.order = data.people.map(p => p.name)
    this.person = null
    this.file = false
    this.hot = null
    this.frame = 0                      // 不是 0 就是还在动
    this.lastTime = 0
    this.open = new Run(0, OPENING, .55)
    this.focusing = new Spring(0, 12)   // 选了人，海图暗下去几成
    this.filed = new Spring(0, 5.6)     // 海图放倒几成
    this.page = new Run(0, .42, .16)    // 那一页露出几成
    this.content = null                 // 那一页上写的是谁
    this.paths = new Map()
    this.drawn = ''                     // 海图上一次是拿什么数画的，没变就不重画
    this.rings = []                     // 水上正在荡开的圈
    this.flowed = 0
    this.time = performance.now()       // 最近一帧是什么时候，水纹照它走
    this.lingering = 0
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.still = make('div', { className: 'still', hidden: true }, make('img', { alt: '', className: 'up' }), make('img', { alt: '', className: 'down' })),
      this.canvas = make('canvas', { className: 'chart', ariaHidden: 'true' }),
      this.crest = this.logo(LOGOS.hunter, 'crest'),
            this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.rays = draw('svg', { class: 'rays', 'aria-hidden': 'true' }, ...[0, 1, 2, 3, 4].map(() => draw('path'))),
      this.portrait = make('div', { className: 'portrait', ariaHidden: 'true' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '收起档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.face = new Map(data.people.map(person => [person.name, this.makeFace(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.chart = Chart.create(this.canvas)
    if (this.chart) this.chart.onLost = () => this.useStill()
    if (this.chart) this.fetchChart().catch(error => { console.warn('海图没取到，改用静止图', error); this.useStill() })
    else this.useStill()
    this.listen()
  }

  async fetchChart() {
    const base = new URL('img/', import.meta.url)
    const [rooms] = await Promise.all([fetch(new URL('rooms.json', base)).then(answer => { if (!answer.ok) throw new Error(answer.status); return answer.json() }), this.chart.load(base)])
    this.rooms = rooms
    await this.dressRoom()
  }

  /** 屋子：首屏用俯视的（竖窗另有一张），档案用平视的，都跟着海图的盘心和半径走 */
  async dressRoom() {
    if (!this.rooms || !this.layout || !this.chart) return
    await this.chart.dress({ high: this.rooms[this.layout.mode === 'tall' ? 'tall' : 'high'], low: this.rooms.low }, new URL('img/', import.meta.url))
    this.drawn = ''
    this.apply()
    this.wake()
  }

  /** 没有显卡画布：海图换成预先出好的两张图 */
  useStill() {
    if (this.destroyed) return
    this.chart = null
    this.still.hidden = false
    this.canvas.hidden = true
    if (this.layout) { this.dressStill(); this.apply() }
  }

  logo({ viewBox, d }, className) {
    return draw('svg', { viewBox: viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('path', { d, 'fill-rule': 'evenodd' }))
  }

  /** 六边形头像；自己人没有官方头像的用阿戈尔国徽，外面的人空着 */
  hex(person, className = 'hex') {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: `${className}${person?.state === '已故' ? ' gone' : ''}`, 'aria-hidden': 'true' })
    if (person?.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'base' }),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice', 'clip-path': `url(#${id})` }),
        draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    } else if (person) {
      const { viewBox: [x, y, w, h], d } = LOGOS.aegir
      const scale = 74 / w
      picture.append(draw('path', { d: outer, class: 'base' }), draw('path', { d, 'fill-rule': 'evenodd', class: 'sign', transform: `translate(${50 - (x + w / 2) * scale} ${57.7 - (y + h * .47) * scale}) scale(${scale})` }), draw('path', { d: hexagon([1.6, 1.8, 98.4, 113.6]), class: 'edge plain' }))
    } else picture.append(draw('path', { d: hexagon([2, 2.3, 98, 113.2]), class: 'unknown' }))
    return picture
  }

  standing({ unit = '', state = '' }) {
    return unit && state ? `${unit}（${state}）` : unit || state
  }

  makeFace(person) {
    const frame = draw('svg', { viewBox: '-60 -60 120 120', class: 'frame', 'aria-hidden': 'true' }, draw('path', { d: 'M-57-41V-57H-41M41-57H57V-41M57 41V57H41M-41 57H-57V41' }))
    const link = make('a', { className: 'seat', draggable: false }, make('span', { className: 'head' }, this.hex(person), frame),
      make('b', {}, person.name, make('em', {}, '档案', arrow())), make('i', { textContent: this.standing(person) }))
    this.faces.append(link)
    return { link, person: person.name, head: link.firstChild, words: [...link.children].slice(1), pale: new Spring(0, 13), chosen: new Spring(0, 14), late: 0 }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [core, near, far, area] = [draw('path', { class: 'core' }), draw('circle', { class: 'end' }), draw('circle', { class: 'end' }), draw('path', { class: 'hit' })]
    button.append(draw('svg', { 'aria-hidden': 'true' }, core, near, far, area))
    this.ties.append(button)
    return { ...tie, button, core, near, far, hit: area, drawn: new Spring(0, 8), heat: new Spring(0, 16), curve: null, from: tie.a, middle: [new Spring(0, 10), new Spring(0, 10)], hits: 0 }
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    if (this.person && this.person !== before.person && this.layout && !instant) this.ripple(this.layout.seats[this.person])
    if (before.person !== this.person || before.file !== this.file) {
      this.focusWanted = this.file ? 'file' : this.person ?? 'top'
      if (!this.file) this.settleFocus()
    }
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) this.open.set(1)
    else if (this.layout) this.ripple(onChart(this.layout.chart, ...PLAZA), 1.5, 3400)          // 推进停在圆广场那口静水上，水圈从那里荡开
    this.apply()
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

  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    if (wanted === 'file') {
      // 还蒙着的东西浏览器不给焦点，等那一页露出来再给，见 applyPage()
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return
      this.focusWanted = null
      return this.sheet.querySelector('h2').focus({ preventScroll: true })
    }
    // 收起档案时他的头像还没露出来，也给不了焦点，等 applyFace() 露出来
    if (wanted !== 'top' && this.face.get(wanted).link.style.visibility !== 'visible') return
    this.focusWanted = null
    const held = document.activeElement
    if (wanted === 'top') {
      if (held && this.faces.contains(held)) return
      return this.brand.focus({ preventScroll: true })
    }
    const { link } = this.face.get(wanted)
    if (held !== link) link.focus({ preventScroll: true })
  }

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  retarget() {
    const { person, file } = this
    const ties = person ? this.tiesOf(person) : []
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    this.focusing.to(person && !file ? 1 : 0)
    this.filed.to(file ? 1 : 0)
    for (const face of this.face.values()) {
      face.pale.to(!file && person && !near.has(face.person) ? 1 : 0)
      face.chosen.to(!file && face.person === person ? 1 : 0)
    }
    for (const tie of this.tie) {
      const on = !file && ties.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 8.4 : 6.8) : 15
    }
    if (person && !file && this.layout) this.routeTies(person)
  }

  describe() {
    const { person, file } = this
    for (const { link, person: name } of this.face.values()) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })               // 再点一次就是打开档案
      link.setAttribute('aria-label', [name, this.standing(this.people.get(name))].filter(Boolean).join('，') + (chosen ? '，打开档案' : ''))
      link.classList.toggle('chosen', chosen && !file)
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.ties.inert = file
    this.putBack.hidden = !file
    if (file) this.putBack.href = this.href({ person })
    this.sheet.inert = !file
  }

  // ---------- 线 ----------

  faceBox(name) {
    const [x, y] = this.layout.seats[name]
    const r = this.layout.radius
    return [x - r * .87, y - r, x + r * .87, y + r]
  }

  /** 名字和身份那两行。选中的人名字后面多出“档案” */
  nameBox(name, chosen = name === this.person) {
    const [x, y] = this.layout.seats[name]
    const { half, tall } = this.face.get(name)
    const wide = chosen ? Math.max(half, half0(name) + 26) : half
    return [x - wide - 3, y + this.layout.radius + 9, x + wide + 3, y + this.layout.radius + 11 + tall]
  }

  frameBox(name) {
    const [x, y] = this.layout.seats[name]
    const r = this.layout.radius + 13
    return [x - r, y - r, x + r, y + r - 2]
  }

  /** 这个人的线各怎么绕，算过的记着；窗口变了重算 */
  pathsOf(person) {
    const known = this.paths.get(person)
    if (known) return known
    const { layout } = this
    const { width, height, radius, seats } = layout
    const ties = this.tiesOf(person)
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    const round = name => [...seats[name], radius * 1.02]
    const done = []
    const paths = new Map()
    for (const tie of [...ties].sort((a, b) => a.strength - b.strength)) {
      const other = tie.a === person ? tie.b : tie.a
      const blocks = [
        ...[...near].filter(name => name !== person && name !== other).map(name => ({ box: round(name), cost: 1.2 })),
        ...[...near].map(name => ({ box: this.nameBox(name, name === person), cost: 1.05 })),
        { box: layout.tower, cost: .5 },
      ]
      const { curve, hits } = route(seats[person], seats[other], { blocks, view: [24, 24, width - 24, height - 24], others: done, ends: [round(person), round(other)] })
      done.push(curve)
      paths.set(tie, { curve, hits, boxes: [this.frameBox(person), round(other)] })
    }
    this.paths.set(person, paths)
    return paths
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = this.order.find(name => !this.paths.has(name))
    if (!next || this.preparing) return
    this.preparing = true
    idle(() => {
      this.preparing = false
      if (!this.root.isConnected) return
      this.pathsOf(next)
      this.prepare()
    })
  }

  routeTies(person) {
    for (const [tie, { curve: found, hits, boxes }] of this.pathsOf(person)) {
      const forward = tie.from === person
      const curve = forward ? found : [...found].reverse()
      const fresh = tie.drawn.value < .02
      tie.middle.forEach((spring, i) => (fresh ? spring.set(curve[1][i]) : spring.to(curve[1][i])))
      Object.assign(tie, { curve, hits, boxes: forward ? boxes : [...boxes].reverse() })
    }
  }

  // ---------- 指到线 ----------

  listen() {
    const { root } = this
    this.seen = () => { if (!document.hidden) this.linger() }
    document.addEventListener('visibilitychange', this.seen)
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    let near = null
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(tieAt(event.target), [event.clientX, event.clientY]))
    root.addEventListener('pointerleave', () => aim(null))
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
    const link = target.closest?.('.seat')
    const other = link && [...this.face.values()].find(face => face.link === link)?.person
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

  boxOf(element) {
    if (!element.offsetWidth) return [0, 0, 0, 0]
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  placeSay(tie, point) {
    const { layout, say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const [from, to] = [edgeOf(tie.curve, tie.boxes[0], 'from'), edgeOf(tie.curve, tie.boxes[1], 'to')]
    const along = (t, i, n) => pointOn(t.curve, mix(edgeOf(t.curve, t.boxes[0], 'from'), edgeOf(t.curve, t.boxes[1], 'to'), (i + 1) / (n + 1)))
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(from, to, (i + 1) / 26)))
    const mine = this.tiesOf(this.person)
    const near = new Set(mine.flatMap(t => [t.a, t.b]))
    const avoid = [
      ...this.order.flatMap(name => [this.faceBox(name), this.nameBox(name)].map(box => ({ box, cost: near.has(name) ? 9 : 4 }))),
      { box: this.frameBox(this.person), cost: 9 },
      ...[this.brand, this.nav].map(element => ({ box: this.boxOf(element), cost: 9 })),
      ...mine.filter(t => t !== tie).flatMap(t => Array.from({ length: 14 }, (_, i) => along(t, i, 14)).map(([x, y]) => ({ box: [x - 8, y - 8, x + 8, y + 8], cost: 1 }))),
    ]
    const spot = placeCaption({ points, avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  // ---------- 档案 ----------

  fill(name) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('milliarium', name, this.content === name)
    this.content = name
    const row = (other, tie, href, place) => {
      const nation = place === '没写' ? '' : place                      // 原文没写哪一国的，不写国名，也没处去
      const inside = [this.hex(other), make('b', { textContent: other?.name ?? tie.b }), make('span', { textContent: tie.summary }), ...(nation === undefined ? [] : [make('i', { textContent: nation })]), arrow()]
      const link = make('a', { className: tie.strength === 1 ? 'strong' : '', draggable: false }, ...inside)
      if (href) link.href = href
      if (place !== undefined) link.dataset.nation = place
      return make('li', {}, link)
    }
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), tie, this.href({ person: other, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).map(tie => row(tie.face ? { name: tie.b, face: true } : null, tie, tie.place ? this.href({ place: tie.place, person: tie.person ? tie.b : null }) : null, tie.nation ?? ''))
    const groups = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const fold = bio && foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: mark })
    const facts = factsOf(bio)
    const list = make('div', { className: 'list', role: 'region', tabIndex: 0, ariaLabel: `${me.full}的档案` },
      ...(facts ? [facts] : []), ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), ...groups, ...(fold ? [fold] : []))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    this.sheet.replaceChildren(
      make('div', { className: 'who' }, make('h2', { textContent: me.full, tabIndex: -1 }), make('i', { textContent: this.standing(me) }), make('p', { textContent: me.why })),
      make('div', { className: 'scroll' }, list, more('up'), more('down')),
    )
    const old = this.portrait.lastChild
    this.portrait.replaceChildren(...(old && this.filed.value > .4 && !this.reducedMotion.matches ? [old] : []), this.hex(me, 'hex large'))
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { read.top = list.scrollTop; mark() }, { passive: true })
    mark()
  }

  // ---------- 窗口 ----------

  resize(width, height, density = 1) {
    const layout = this.layout = layoutFor(width, height)
    const { root } = this
    const { file } = layout
    root.dataset.mode = layout.mode
    root.style.setProperty('--r', `${layout.radius}px`)
    root.style.setProperty('--row', `${file.row}px`)
    root.style.setProperty('--text', `${file.text}px`)
    root.style.setProperty('--story', `${file.story}px`)
    let i = 0
    const ways = this.order.map(name => [name, Math.hypot(layout.seats[name][0] - layout.chart.x - PLAZA[0] * layout.chart.r, layout.seats[name][1] - layout.chart.y - PLAZA[1] * layout.chart.r * layout.chart.flat)]).sort((a, b) => a[1] - b[1])
    for (const [name] of ways) this.face.get(name).late = i++ * .045
    for (const [name, face] of this.face) {
      const [x, y] = layout.seats[name]
      face.link.style.left = `${x.toFixed(1)}px`
      face.link.style.top = `${y.toFixed(1)}px`
      face.half = half0(name)
      const line = face.words[1]
      face.half = Math.max(face.half, line.offsetWidth / 2)
      face.tall = line.offsetHeight ? 40 : 21
      face.hush = [[x, y, layout.radius * 1.5, layout.radius * 1.6], [x, y + layout.radius + 11 + face.tall / 2, face.half + 26, face.tall / 2 + 20]]          // 头像和字底下各有一块，海图在那里退开
    }
    const [cx, cy, cw, flat] = layout.crest
    this.crestSpot = [cx, cy, cw * .60, cw * .36]
    Object.assign(this.crest.style, { left: `${cx - cw / 2}px`, top: `${cy - cw * .445}px`, width: `${cw}px`, transform: `scaleY(${(flat * 1.08).toFixed(3)})` })
    Object.assign(this.sheet.style, { left: `${file.page.left - 20}px`, top: `${file.page.top - 56}px`, width: `${file.page.width + 20}px`, maxHeight: `${file.page.height + 56}px` })
    this.rays.setAttribute('viewBox', `0 0 ${width} ${height}`)
    this.chart?.resize(width, height, density)
    this.dressRoom().catch(error => { console.warn('屋子没取到，改用静止图', error); this.useStill() })
    this.drawn = ''
    if (!this.chart) this.dressStill()
    if (this.content) this.fill(this.content)
    this.paths.clear()
    this.prepare()
    if (this.person && !this.file) this.routeTies(this.person)
    for (const tie of this.tie) tie.middle.forEach(spring => spring.set(spring.target))
    if (this.hot) this.placeSay(this.hot)
    this.apply()
  }

  /** 静止图：铺开和放倒各一张，1440×900 时出的，跟着盘心和半径走 */
  dressStill() {
    const { chart, file } = this.layout
    for (const [image, name, spot, [x, y, r]] of [[this.still.firstChild, 'still-up.webp', chart, [720, 474, 505]], [this.still.lastChild, 'still-down.webp', file.chart, [372, 690, 236]]]) {
      image.src = asset(name)
      const k = spot.r / r
      Object.assign(image.style, { width: `${1440 * k}px`, left: `${spot.x - x * k}px`, top: `${spot.y - y * k}px` })
    }
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.focusing, this.filed, ...[...this.face.values()].flatMap(f => [f.pale, f.chosen]), ...this.tie.flatMap(t => [t.drawn, t.heat, ...t.middle])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    this.time = time
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.turnPage()
    let busy = this.waiting
    for (const thing of [this.open, this.page, ...this.springs]) busy = thing.step(seconds) || busy
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.linger()
  }

  /** 换人：旧的一页先收，写好新的再露出来；第一次要等海图放倒得差不多 */
  turnPage() {
    const wanted = this.file ? this.person : null
    const right = this.content === wanted
    this.page.to(wanted && right && this.filed.value > .42 ? 1 : 0)
    if (wanted && !right && this.page.value === 0) this.fill(wanted)
    this.waiting = Boolean(wanted) && this.page.target === 0
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    if (this.file) {
      if (this.content !== this.person) this.fill(this.person)
      this.page.set(1)
    } else this.page.set(0)
    this.apply()
    if (fade) for (const layer of [this.canvas, this.still, this.ties, this.faces, this.portrait, this.sheet]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING
    const filed = this.filed.value
    const tilt = smooth(.02, .98, filed)
    const map = 1 - smooth(0, .34, filed)                        // 首屏那层的人和线
    for (const face of this.face.values()) face.quiet = (this.open.value === 1 ? 1 : clamp01((opened - .62 - face.late) / .38)) * map * mix(1, .66, face.pale.value)
    this.crestShown = smooth(1.0, 1.5, opened) * map * (1 - this.focusing.value * .8)
    this.applyChart(opened, tilt)
    for (const face of this.face.values()) this.applyFace(face, opened, map)
    this.flow(this.time)
    for (const tie of this.tie) this.applyTie(tie, 1 - smooth(0, .22, filed))
    this.applyFile(filed, tilt)
    this.crest.style.opacity = this.crestShown.toFixed(3)
    this.brand.style.opacity = smooth(.5, 1, opened)
    this.nav.style.opacity = smooth(1.1, 1.6, opened)
  }

  /** 海图：底稿变了才重画，合到屏幕上那一步在 flow() */
  applyChart(opened, tilt) {
    const { chart: a, file: { chart: b } } = this.layout
    const dim = this.focusing.value
    const go = key => mix(a[key], b[key], tilt)
    const whole = this.open.value === 1
    const lit = whole ? 1 : smooth(0, .62, opened)
    const grown = whole ? 1 : settle((opened - .25) / .95)
    if (!this.chart) {
      this.still.style.opacity = lit
      this.still.firstChild.style.opacity = (1 - tilt) * (1 - dim * .5)
      this.still.lastChild.style.opacity = tilt
      return
    }
    const state = {
      place: [go('x'), go('y'), go('r'), go('flat')],
      lens: go('lens'),
      rise: [go('lift') * go('r'), go('up') * go('r'), grown, lit],
      level: [mix(mix(1, .42, dim), 1, tilt), mix(mix(1, .36, dim), 1, tilt), smooth(.45, 1, tilt)],
      hush: [...this.face.values()].flatMap(face => face.hush.map((box, i) => [...box, face.quiet * [.88, 1][i]])).concat([[...this.crestSpot, this.crestShown * .8]]),
    }
    this.room = [smooth(.10, .62, this.filed.value), whole ? 1 : smooth(.15, 1.1, opened), mix(mix(.86, .52, dim), 1, tilt), mix(mix(.62, .36, dim), .80, tilt)]
    const key = [state.place, state.lens, state.rise, state.level, state.hush].flat(2).map(v => v.toFixed(3)).join()
    if (key !== this.drawn) {
      this.drawn = this.chart.loaded ? key : ''
      this.chart.draw(state)
    }
  }

  // ---------- 水 ----------

  /** 水面一直很慢地动。海图不变时只重画这一步，停着的时候一秒 30 次；看不见、要求减少动态时不动 */
  flow(now) {
    if (!this.chart || !this.layout) return
    const calm = this.reducedMotion.matches
    this.rings = this.rings.filter(ring => now - ring.since < ring.life)
    const rings = this.rings.map(({ from, since, life, force }) => {
      const t = (now - since) / life
      return [...from, .05 + 2.6 * t ** .8, force * (1 - t) ** 1.6 * Math.min(1, t * 9)]
    })
    this.flowed = now
    this.chart.flow({ time: calm ? 0 : now / 1000, room: this.room ?? [0, 0, 1, 0], rings: calm ? [] : rings, stir: calm ? .8 : 1, ground: GROUND })
  }

  /** 从海图上某一点荡开一圈水纹。x、y 是屏幕上的点 */
  ripple([x, y], force = 1, life = 2600) {
    if (this.reducedMotion.matches || !this.layout || this.file) return
    const { x: cx, y: cy, r, flat, lens } = this.layout.chart
    const down = (y - cy) / (r * flat)
    const v = down / (1 + lens * down)
    this.rings = [...this.rings.slice(-1), { from: [(x - cx) / r * (1 - lens * v), v], since: this.time, life, force }]
  }

  /** 停下来以后接着让水动；一有别的动画就由 tick() 接手 */
  linger() {
    if (this.lingering || this.destroyed) return
    const step = now => {
      this.lingering = 0
      this.time = now
      if (this.destroyed || document.hidden || this.reducedMotion.matches || !this.chart || this.open.value === 0) return
      if (!this.frame && now - this.flowed >= REST - 4) this.flow(now)
      this.lingering = requestAnimationFrame(step)
    }
    this.lingering = requestAnimationFrame(step)
  }

  applyFace(face, opened, map) {
    const { link, head, words, late } = face
    const come = this.open.value === 1 ? 1 : clamp01((opened - .62 - late) / .38)
    const named = this.open.value === 1 ? 1 : smooth(1.25, 1.65, opened - late * .25)
    const pale = mix(1, .26, face.pale.value)
    const mine = this.file && face.person === this.person ? 1 - smooth(.0, .06, this.filed.value) : map
    const seen = come > 0 ? pale * mine : 0
    link.style.visibility = seen > .004 ? 'visible' : 'hidden'
    if (seen <= .004) return
    link.style.opacity = seen.toFixed(3)
    link.style.zIndex = face.pale.value > .5 ? 0 : 1
    link.style.setProperty('--chosen', face.chosen.value.toFixed(3))
    // 细粒从左往右聚成头像：遮罩是一条带颗粒的渐变，滑过去
    const covered = come < 1
    if (covered !== face.covered) { face.covered = covered; head.classList.toggle('grain', covered) }
    if (covered) head.style.setProperty('--grain', `${(100 - come * 100).toFixed(1)}%`)
    for (const word of words) word.style.opacity = named.toFixed(3)
  }

  applyTie(tie, graph) {
    const { drawn } = tie
    const shown = drawn.value * graph > .004 && tie.curve
    tie.button.hidden = !shown
    if (!shown) return
    const curve = [tie.curve[0], [tie.middle[0].value, tie.middle[1].value], tie.curve[2]]
    const [start, end] = [edgeOf(curve, tie.boxes[0], 'from', 4), edgeOf(curve, tie.boxes[1], 'to', 6)]
    const forward = tie.from === this.person || !this.person
    const reach = drawn.value
    const [t0, t1] = forward ? [start, mix(start, end, reach)] : [mix(end, start, reach), end]
    const d = piece(curve, t0, t1)
    tie.core.setAttribute('d', d)
    tie.hit.setAttribute('d', d)
    const strong = tie.strength === 1
    tie.core.style.strokeWidth = `${(strong ? 3 : 1.5) + Math.max(0, tie.heat.value) * (strong ? 2 : 1.6)}px`
    tie.button.style.opacity = graph * Math.min(1, reach * 4) * (1 + Math.min(0, tie.heat.value) * .62)
    const base = strong ? 4.2 : 2.8
    for (const [dot, t, size] of [[tie.near, forward ? t0 : t1, base], [tie.far, forward ? t1 : t0, base * smooth(.8, 1, reach)]]) {
      const [x, y] = pointOn(curve, t)
      dot.setAttribute('cx', x.toFixed(1))
      dot.setAttribute('cy', y.toFixed(1))
      dot.setAttribute('r', size.toFixed(2))
    }
  }

  applyFile(filed, tilt) {
    const { layout, sheet, portrait } = this
    const { face, tip } = layout.file
    const on = filed > .004 && this.content
    portrait.style.visibility = on ? 'visible' : 'hidden'
    this.rays.style.visibility = on ? 'visible' : 'hidden'
    const page = this.page.value
    if (on) {
      // 从他在图上的位置升到塔尖上方
      const [x0, y0] = layout.seats[this.content]
      const up = smooth(.02, .96, filed)
      const [x, y, r] = [mix(x0, face.x, up), mix(y0, face.y, up) - Math.sin(up * Math.PI) * 14, mix(layout.radius, face.r, up)]
      portrait.style.transform = `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${(r / 100).toFixed(4)})`
      const change = portrait.children.length > 1
      const fresh = change || (this.waiting && this.content !== this.person)
      portrait.lastChild.classList.toggle('grain', change && page < 1)
      if (change) {
        portrait.lastChild.style.setProperty('--grain', `${(100 - page * 100).toFixed(1)}%`)
        portrait.firstChild.style.opacity = (1 - smooth(.0, .7, page)).toFixed(3)
        portrait.firstChild.style.transform = `translateX(${(page * 26).toFixed(1)}px)`
        if (page === 1) portrait.firstChild.remove()
      }
      const ray = smooth(.62, 1, filed) * (fresh ? mix(.5, 1, page) : 1)
      const base = [x, y + r]
      ;[-.34, -.17, 0, .17, .34].forEach((side, i) => {
        const to = [base[0] + side * r, base[1] - Math.abs(side) * r * .5 + 3]
        this.rays.children[i].setAttribute('d', `M${tip[0].toFixed(1)} ${tip[1].toFixed(1)}L${mix(tip[0], to[0], ray).toFixed(1)} ${mix(tip[1], to[1], ray).toFixed(1)}`)
      })
      this.rays.style.opacity = (ray * .6).toFixed(3)
    }
    sheet.style.visibility = page > .001 && filed > .01 ? 'visible' : 'hidden'
    if (page > .001) {
      const away = smooth(.1, .55, filed)
      sheet.style.opacity = away.toFixed(3)
      const whole = page === 1
      if (whole !== this.whole) { this.whole = whole; sheet.classList.toggle('coming', !whole) }
      if (!whole) sheet.style.setProperty('--come', page.toFixed(3))
    }
    if (this.focusWanted && this.focusWanted !== 'top') this.settleFocus()
  }

  destroy() {
    this.destroyed = true
    cancelAnimationFrame(this.frame)
    cancelAnimationFrame(this.lingering)
    document.removeEventListener('visibilitychange', this.seen)
    clearTimeout(this.timer)
    this.chart?.destroy()
    this.root.replaceChildren()
  }
}

/** 名字那一行一半有多宽：14 像素一个字 */
const half0 = name => name.length * 7

