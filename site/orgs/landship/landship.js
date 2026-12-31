// 罗德岛本舰的界面：拆成四层的船 → 点一个人看他的关系 → 打开他的档案夹。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
// 每样东西都由几个弹簧和进度推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { CROPS } from './crops.js'
import { BEACONS, layoutFor, nameWidth, project } from './layout.js'
import { LOGOS } from './logos.js'
import { SEATS } from './seats.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
// 每段多少秒，见设计卡第 10 节
const OPENING = 1.4
const FILING = 1.1
const ONE_SHEET = 18                                   // 关系不超过这么多条，一张纸放完
const STORY = '介绍'                                    // 介绍自成一张，排在最前；一张纸放完的人，介绍接在关系前面
const FELLOWS = '其他同僚'                              // 国籍是罗德岛、又不在这 26 人里的
const UNKNOWN = '来处不明'                              // 关系文件里没写国籍的
const SEAL = { elite: 'eoSolid', medical: 'medical', sweep: 'sweep' }          // 白纸右下的淡印：自己部门的标志，没有的用塔楼
const LAYERS = ['ground', 'tracks', 'deck-3', 'deck-2', 'deck-1', 'hull']          // 从下往上叠
const DECK = { hull: 0, 'deck-1': 1, 'deck-2': 2, 'deck-3': 3, tracks: 4, ground: 4 }
// 每层几张图叠着：关灯的垫底，开灯的盖上，选中的那间舱亮的在最上面。会动的小块（炉火、焊花、履带的热光）是另外裁的
const LIGHTS = { hull: ['lead', 'sweep'], 'deck-1': ['elite'], 'deck-2': ['medical'], 'deck-3': ['engineering'] }
const LIVE = { 'deck-3': ['deck-3-fire', 'deck-3-weld'], tracks: ['tracks-hot'] }
const SWITCHED = { 'deck-1': .54, 'deck-2': .66, 'deck-3': .78 }          // 开场第几秒开灯；船身的灯一直亮着
/** 灯管通电：先闪一下，暗回去，再亮稳 */
const strike = t => (t <= 0 ? 0 : t < .05 ? t / .05 * .6 : t < .11 ? mix(.6, .18, (t - .05) / .06) : mix(.18, 1, smooth(.11, .26, t)))
const HEIGHTS = [.345, .27, .19, .11, .06]             // 合着的时候每层在船里多高，照模型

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
const icon = (d, className) => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, class: className, 'aria-hidden': 'true' }, draw('path', { d }))
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => icon('M6 3.5 10.5 8 6 12.5', 'arrow')
const logo = (name, className) => draw('svg', { viewBox: LOGOS[name].viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('path', { d: LOGOS[name].d, 'fill-rule': 'evenodd' }))
const image = name => new URL(`img/${name}.webp`, import.meta.url).href

const BIOS = await loadBios('landship')

export const mount = options => new Landship(options)

class Landship {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.hot = null
    this.frame = 0
    this.lastTime = 0
    this.open = new Run(0, OPENING, .5)
    this.filed = new Run(0, FILING, .7)
    this.turn = new Run(1, .3, .2)                     // 夹子里的纸和照片：1 是放好了，0 是抽走了
    this.flip = new Run(1, .25, .25)                   // 翻签：新的一张滑到位
    this.named = new Spring(1, 22)                     // 部门名和引线
    this.quiet = new Spring(0, 14)                     // 选了人，船暗下去
    this.content = null                                // 夹子里现在写的是谁
    this.sheet = null                                  // 翻到哪一张
    this.paths = new Map()
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    this.layer = new Map(LAYERS.map(name => {
      const picture = image => ({ image, canvas: make('canvas') })
      const lit = new Map((LIGHTS[name] ?? []).map(room => [room, picture(`${name}-lit-${room}`)]))
      const [off, on] = [LIGHTS[name] ? picture(`${name}-off`) : null, picture(name)]
      const live = (LIVE[name] ?? []).map(picture)
      for (const { image, canvas } of live) canvas.className = image
      const glow = make('div', { className: 'glow' }, ...live.map(p => p.canvas))
      if (name === 'hull') glow.append(...BEACONS.map(() => make('i', { className: 'beacon' })))
      const rooms = draw('svg', { class: 'rooms', 'aria-hidden': 'true' })
      const small = make('canvas', { className: 'small' })
      const large = make('div', {}, ...[off, on, ...lit.values()].filter(Boolean).map(p => p.canvas), glow)
      const element = make('div', { className: `layer ${name}` }, large, small, rooms)
      return [name, { name, deck: DECK[name], element, large, small, off, on, lit, live, glow, rooms, dark: new Spring(0, 11) }]
    }))
    this.whole = make('div', { className: 'whole' }, make('canvas'))
    this.room = new Map(Object.keys(data.sections).map(key => [key, { key, shape: draw('polygon'), lit: new Spring(0, 12) }]))
    this.label = new Map(Object.entries(data.sections).map(([key, section]) => {
      const text = make('span', { textContent: section.name })
      return [key, { key, text, line: draw('path') }]
    }))
    root.append(
      make('div', { className: 'ship', ariaHidden: 'true' }, ...LAYERS.map(name => this.layer.get(name).element), this.whole),
      this.leads = draw('svg', { class: 'leads', 'aria-hidden': 'true' }, ...[...this.label.values()].map(l => l.line)),
      this.names = make('div', { className: 'names' }, ...[...this.label.values()].map(l => l.text)),
      this.bonds = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.berth = make('p', { className: 'berth' }),
      this.folder = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, logo('emblem', 'emblem'), make('span', { textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '放回档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.buildFolder()
    // Tab 的次序照画面：从最上一层往下，每层从船头到船尾
    const order = data.people.map(p => p.name).sort((a, b) => SEATS.wide[a][0] - SEATS.wide[b][0] || SEATS.wide[a][1] - SEATS.wide[b][1])
    this.face = new Map(order.map((name, i) => [name, this.makeFace(this.people.get(name), i)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.listen()
  }

  /** 夹子：底板、垫在下面的几张纸、右边的签、正在看的纸；封面分两面，合着时盖在纸上的外面，翻过去露出来的内侧 */
  buildFolder() {
    this.cover = make('div', { className: 'cover', ariaHidden: 'true' }, logo('emblem', 'print'), make('i', { className: 'worn' }))
    this.inside = make('div', { className: 'who' })
    this.pages = make('div', { className: 'pages' })
    this.tabs = make('div', { className: 'tabs', role: 'tablist', ariaLabel: '这份档案的几张', ariaOrientation: 'vertical' })
    const stack = make('div', { className: 'stack', ariaHidden: 'true' }, make('i'), make('i'), make('i'))
    // 名字在封面内侧，排在签和纸前面：打开时焦点落在名字上，往下一步就是介绍
    this.folder.append(make('div', { className: 'board' }), stack, this.inside, this.tabs, this.pages, this.cover)
  }

  hex(person, large = false) {
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: large ? 'hex large' : 'hex', 'aria-hidden': 'true' })
    const outer = hexagon([0, 0, 100, 115.47])
    const id = `ls-${Math.random().toString(36).slice(2, 9)}`
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })))
    if (person.face) {
      picture.append(draw('path', { d: outer, class: 'base' }),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    } else {
      // 没有干员头像：精英干员用 E.O. 徽记，其余用总徽记里的塔楼。小的时候网点并成一片灰
      const elite = person.section === 'elite'
      const [x, y, w, h] = LOGOS[elite ? 'eo' : 'tower'].viewBox
      const scale = (elite ? 88 : 58) / w
      const placed = `translate(${50 - (x + w / 2) * scale} ${(elite ? 57 : 55) - (y + h / 2) * scale}) scale(${scale})`
      picture.append(draw('path', { d: outer, class: 'ink' }), draw('g', { transform: placed, 'fill-rule': 'evenodd', class: 'sign' },
        ...(elite ? (large ? [draw('path', { d: LOGOS.eo.d })] : [draw('path', { d: LOGOS.eoTint.d, class: 'tint' }), draw('path', { d: LOGOS.eoSolid.d })]) : [draw('path', { d: LOGOS.tower.d })])))
    }
    picture.append(draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    return picture
  }

  makeFace(person, order) {
    const picture = this.hex(person)
    picture.append(draw('path', { d: hexagon([-8, -9.24, 108, 124.7]), class: 'focus' }))
    const link = make('a', { className: 'face', draggable: false }, picture, make('span', { textContent: person.name }), make('em', {}, '档案', arrow()))
    this.faces.append(link)
    return { link, order, person: person.name, pale: new Spring(0, 13), chosen: new Spring(0, 14) }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [under, core, hit] = ['under', 'core', 'hit'].map(name => draw('path', { class: name }))
    button.append(draw('svg', { 'aria-hidden': 'true' }, under, core, hit))
    this.bonds.append(button)
    return { ...tie, button, under, core, hit, drawn: new Spring(0, 8), heat: new Spring(0, 16), from: tie.a, curve: null, boxes: null, hits: 0 }
  }

  // ---------- 换到哪个画面 ----------

  show({ person = null, file = false, sheet = null }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.wantedSheet = sheet
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.wantFocus()
    else if (this.file && this.content === this.person) this.turnTo(this.sheetNow(), instant)
    // 收起来又打开同一份：地址里要哪张就是哪张；重新点开的从头看，后退、前进回来的停在刚才读到的地方
    if (!before.file && this.file && this.content === this.person) {
      this.turnTo(this.sheetNow(), true)
      this.resume(readingOf('landship', this.person, false))
    }
  }

  /** 地址里要的那一张；没写、不认识，都算第一张 */
  sheetNow() {
    const titles = [...this.pages.children].map(sheet => sheet.dataset.sheet)
    return titles.includes(this.wantedSheet) ? this.wantedSheet : titles[0]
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

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  retarget() {
    const { person, file } = this
    const ties = person ? this.tiesOf(person) : []
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    const decks = new Set([...near].filter(Boolean).map(name => SEATS.wide[name][0]))
    this.filed.to(file ? 1 : 0)
    this.named.to(person ? 0 : 1)
    this.quiet.to(person ? 1 : 0)
    // 选了人，别处关灯：有他认识的人的那几层留一点，没有的几乎全关
    for (const layer of this.layer.values()) layer.dark.to(!person ? 0 : file ? .8 : decks.has(layer.deck) ? .55 : .9)
    for (const room of this.room.values()) room.lit.to(person && this.people.get(person).section === room.key ? 1 : 0)
    for (const face of this.face.values()) {
      face.pale.to(person && !near.has(face.person) ? 1 : 0)
      face.chosen.to(face.person === person ? 1 : 0)
    }
    for (const tie of this.tie) {
      const on = !file && ties.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 8.5 : 7) : 18
    }
    if (person && !file) this.routeTies(person)
    // 档案里换人：旧的纸先抽走，写好新的再放上来，见 turnPages()
    if (file && this.content !== person && this.filed.value < .45) this.fill(person)
  }

  describe() {
    const { person, file } = this
    for (const face of this.face.values()) {
      const chosen = face.person === person
      face.link.href = this.href({ person: face.person, file: chosen })
      face.link.setAttribute('aria-label', face.person + (chosen ? '，打开档案' : `，${this.data.sections[this.people.get(face.person).section].name}`))
      face.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.bonds.inert = file
    this.folder.inert = !file
    this.putBack.hidden = !file
    if (person) this.putBack.href = this.href({ person })
  }

  wantFocus() {
    this.focusWanted = this.file ? 'file' : this.person ?? 'top'
    if (!this.file) this.focus()
  }

  /** 焦点跟着画面走：打开档案落在名字上，放回去落回他，什么都没选落在标题上 */
  focus() {
    const wanted = this.focusWanted ?? (this.file ? 'file' : this.person ?? 'top')
    if (wanted === 'file') {
      // 封面还没翻开时浏览器不给焦点，等名字露出来再给，见 applyFolder()
      this.focusWanted = 'file'
      if (this.content !== this.person || this.inside.style.visibility !== 'visible') return
      this.focusWanted = null
      return this.inside.querySelector('h2').focus({ preventScroll: true })
    }
    this.focusWanted = null
    const target = wanted === 'top' ? this.brand : this.face.get(wanted).link
    const held = document.activeElement
    if (wanted === 'top' && held && this.faces.contains(held)) return            // 退回全图时，焦点留在刚才那个人身上
    if (held !== target) target.focus({ preventScroll: true })
  }

  // ---------- 线 ----------

  /** 这个人的线各怎么绕，算过的记着，窗口变了重算 */
  pathsOf(person) {
    if (!this.paths.has(person)) for (const _ of this.trace(person));
    return this.paths.get(person)
  }

  /** 一条一条地算，每算完一条停一下：趁空先算的时候一次只算一条，线多的人整个算要七十毫秒，会卡 */
  *trace(person) {
    const { layout } = this
    const { people, u } = layout
    const ties = this.tiesOf(person)
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    const spot = name => [people[name].x, people[name].y, people[name].r]
    const fixed = [this.brand, this.nav].map(e => this.boxOf(e)).filter(Boolean)
    const done = []
    const paths = new Map()
    for (const tie of [...ties].sort((a, b) => a.strength - b.strength)) {
      const other = tie.a === person ? tie.b : tie.a
      const blocks = [
        ...Object.entries(people).filter(([name]) => name !== person && name !== other).map(([name, { box }]) => ({ box, cost: near.has(name) ? 3 : .5 })),
        ...fixed.map(box => ({ box, cost: 1 })),
      ]
      const { curve, hits } = route(spot(person).slice(0, 2), spot(other).slice(0, 2), {
        blocks, view: [layout.left + 16 * u, layout.top + 8 * u, layout.width - layout.left - 16 * u, layout.height - layout.top - 8 * u], others: done, ends: [spot(person), spot(other)],
      })
      done.push(curve)
      paths.set(tie, { curve, hits, boxes: [spot(person), spot(other)] })
      yield
    }
    if (layout === this.layout) this.paths.set(person, paths)          // 算到一半窗口变了，这份作废
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    if (this.preparing) return
    this.preparing = true
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    let work = null
    const step = () => {
      if (!this.root.isConnected) { this.preparing = false; return }
      if (!work || work.layout !== this.layout || this.paths.has(work.name)) {
        const name = [...this.face.keys()].find(name => !this.paths.has(name))
        if (!name) { this.preparing = false; return }
        work = { name, layout: this.layout, lines: this.trace(name) }
      }
      if (work.lines.next().done) work = null
      idle(step)
    }
    idle(step)
  }

  routeTies(person) {
    for (const [tie, { curve, hits, boxes }] of this.pathsOf(person)) {
      const forward = tie.from === person
      Object.assign(tie, { hits, curve: forward ? curve : [...curve].reverse(), boxes: forward ? boxes : [...boxes].reverse() })
    }
  }

  boxOf(element) {
    if (!element.offsetWidth) return null
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  // ---------- 指到线 ----------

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
    root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(tieAt(event.target), [event.clientX, event.clientY]))
    root.addEventListener('pointerleave', () => aim(null))
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(this.timer)
      this.heatUp(tieAt(event.target))
    })
    this.bonds.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)          // 触屏没有悬停，点一下出字
    })
    root.addEventListener('dragstart', event => event.preventDefault())
    this.tabs.addEventListener('keydown', event => {
      const tabs = [...this.tabs.children]
      const now = tabs.findIndex(tab => tab.dataset.sheet === this.sheet)
      const next = { ArrowDown: now + 1, ArrowUp: now - 1, Home: 0, End: tabs.length - 1 }[event.key]
      if (next === undefined) return
      event.preventDefault()
      const tab = tabs[(next + tabs.length) % tabs.length]
      tab.click()
      tab.focus()
    })
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const link = target.closest?.('.face')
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

  placeSay(tie, point) {
    const { layout, say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const [from, to] = [edgeOf(tie.curve, tie.boxes[0], 'from'), edgeOf(tie.curve, tie.boxes[1], 'to')]
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(from, to, (i + 1) / 26)))
    const near = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const avoid = [
      ...[...this.face.keys()].map(name => ({ box: this.faceBox(name).map((v, i) => v + (i < 2 ? -4 : 4)), cost: near.has(name) ? 8 : 1.5 })),
      ...[this.brand, this.nav].map(e => this.boxOf(e)).filter(Boolean).map(box => ({ box, cost: 6 })),
    ]
    const spot = placeCaption({ points, avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  faceBox(name) {
    return this.layout.people[name].box
  }

  // ---------- 档案 ----------

  /** 几张纸各停在上次读到的地方 */
  resume(read) {
    read.tops ??= {}
    this.read = read
    for (const sheet of this.pages.children) sheet.querySelector('.list').scrollTop = read.tops[sheet.dataset.sheet] ?? 0
  }

  /** 现在每张纸最上面是哪一段、那一段过了几成。改窗口大小以后照着放回去，字重新折行也还在那一段 */
  placesOf() {
    return [...this.pages.children].flatMap(sheet => {
      const list = sheet.querySelector('.list')
      const part = list.scrollTop > 2 && [...list.querySelectorAll('.story > *, li')].find(e => e.offsetTop + e.offsetHeight > list.scrollTop)
      return part ? [[list, part, (list.scrollTop - part.offsetTop) / part.offsetHeight]] : []
    })
  }

  /** 舰外的人分成几张：一国一张，照条数从多到少；不是国家的两张放最后 */
  sheetsOf(name) {
    const inside = this.tiesOf(name)
    const beyond = this.data.outside.filter(tie => tie.a === name)
    if (inside.length + beyond.length <= ONE_SHEET) return null
    const groups = new Map()
    for (const tie of beyond) {
      const title = tie.nation === this.data.placeName ? FELLOWS : tie.place ? tie.nation : UNKNOWN
      groups.set(title, [...(groups.get(title) ?? []), tie])
    }
    const last = title => [FELLOWS, UNKNOWN].indexOf(title)
    const sorted = [...groups].sort(([a, x], [b, y]) => last(a) - last(b) || y.length - x.length || a.localeCompare(b, 'zh-CN'))
    return [['舰上', inside, true], ...sorted]
  }

  fill(name) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('landship', name, this.content === name)
    this.content = name
    this.read = null
    const row = (other, tie, href, more) => {
      const inner = [make('b', { textContent: other }), make('span', { textContent: tie.summary }), ...(more && href ? [make('i', { textContent: more })] : []), ...(href ? [arrow()] : [])]
      const line = href ? make('a', { href, draggable: false }, ...inner) : make('div', {}, ...inner)
      line.classList.add('row')
      line.classList.toggle('strong', tie.strength === 1)
      return make('li', {}, line)
    }
    const ours = tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(other, tie, this.href({ person: other, file: true }))
    }
    // 没写国籍的没有地方去；罗德岛的同僚，近景上站着的才去得了
    const theirs = (tie, more) => {
      const goes = tie.place && (tie.place !== this.data.place || tie.person)
      const item = row(tie.b, tie, goes ? this.href({ place: tie.place, person: tie.person ? tie.b : null }) : null, more && tie.nation)
      item.firstChild.dataset.nation = tie.nation
      return item
    }
    const page = (title, ...lists) => {
      const list = make('div', { className: 'list', tabIndex: -1 }, ...lists)
      const mark = () => {
        list.toggleAttribute('data-more-above', list.scrollTop > 2)
        list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
      }
      list.addEventListener('scroll', () => {
        mark()
        if (this.read && list.isConnected) this.read.tops[title] = list.scrollTop
      }, { passive: true })
      const seal = logo(SEAL[me.section] ?? 'tower', 'seal')
      if (me.section === 'elite') seal.append(draw('path', { d: LOGOS.eoTint.d, class: 'tint' }))          // 网点那一片淡一档，不然 E.O. 两个字读不出来
      const sheet = make('section', { className: 'sheet' }, seal, list, this.more(list, 'up'), this.more(list, 'down'))
      Object.assign(sheet.dataset, { sheet: title })
      sheet.mark = mark
      return sheet
    }
    const story = bio ? storyOf(bio, this.data, BIOS._words) : null
    /** 有介绍的那张要能用键盘翻 */
    const readable = sheet => {
      if (story) Object.assign(sheet.querySelector('.list'), { tabIndex: 0, role: 'region', ariaLabel: `${name}的介绍` })
      return sheet
    }
    const sheets = this.sheetsOf(name)
    const beyond = this.data.outside.filter(tie => tie.a === name)
    this.folder.classList.toggle('split', Boolean(sheets))
    if (sheets) {
      const papers = [...(story ? [[STORY, readable(page(STORY, story))]] : []), ...sheets.map(([title, ties, aboard]) => [title, page(title, make('ul', { className: aboard ? '' : 'beyond' }, ...ties.map(tie => (aboard ? ours(tie) : theirs(tie))))), ties.length])]
      for (const [title, sheet] of papers) {
        Object.assign(sheet, { id: `sheet-${title}`, role: 'tabpanel' })
        sheet.setAttribute('aria-label', title)
      }
      this.pages.replaceChildren(...papers.map(([, sheet]) => sheet))
      this.tabs.replaceChildren(...papers.map(([title, , count], i) => {
        const tab = make('a', { className: 'tab', role: 'tab', draggable: false, href: this.href({ person: name, file: true, sheet: i ? title : null }) }, make('span', { textContent: title }), ...(count ? [make('i', { textContent: count })] : []))
        tab.dataset.sheet = title
        tab.setAttribute('aria-controls', `sheet-${title}`)
        tab.setAttribute('aria-label', count ? `${title}，${count} 条` : title)
        return tab
      }))
    } else {
      this.tabs.replaceChildren()
      this.pages.replaceChildren(readable(page(STORY, ...(story ? [story] : []), make('ul', {}, ...this.tiesOf(name).map(ours)), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond.map(tie => theirs(tie, true)))] : []))))
    }
    this.tabs.hidden = !sheets
    // 名字那一栏按这一张里最长的名字留宽（几个字宽，至少 6.7 个），长名字不压后面的概括
    for (const sheet of this.pages.children) sheet.style.setProperty('--names', Math.max(6.7, .2 + Math.max(0, ...[...sheet.querySelectorAll('.row b')].map(b => nameWidth(b.textContent, 1)))).toFixed(2))
    this.inside.replaceChildren(
      make('i', { className: 'worn' }), make('i', { className: 'pen' }),
      make('div', { className: 'photo' }, make('i', { className: 'lift' }), make('i', { className: 'card' }), this.hex(me, true), make('h2', { textContent: me.full, tabIndex: -1 }), ...(me.real ? [make('small', { textContent: me.real })] : []), make('i', { className: 'gloss' }), make('i', { className: 'clip' })),
      make('p', { textContent: me.why }), ...(me.fate ? [make('small', { className: 'fate', textContent: me.fate })] : []), ...[factsOf(bio)].filter(Boolean))
    this.berth.textContent = this.data.sections[me.section].name
    this.turnTo(this.sheetNow(), true)
    this.setRows()
    this.resume(read)
  }

  more(list, side) {
    const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, icon(side === 'down' ? 'M3 5.5 8 10.5l5-5' : 'M3 10.5 8 5.5l5 5'))
    button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
    return button
  }

  /** 翻到哪一张。instant 时不演 */
  turnTo(title, instant = false) {
    const before = this.sheet
    this.sheet = title
    for (const tab of this.tabs.children) {
      const on = tab.dataset.sheet === title
      tab.setAttribute('aria-selected', on)
      tab.tabIndex = on ? 0 : -1
    }
    for (const sheet of this.pages.children) {
      const on = sheet.dataset.sheet === title
      sheet.classList.toggle('front', on)
      sheet.classList.toggle('under', !on && sheet.dataset.sheet === before && !instant)
      sheet.inert = !on
      if (on) sheet.mark()
    }
    if (instant) this.flip.set(1)
    else if (before !== title) this.flip.set(this.reducedMotion.matches ? 1 : 0).to(1)
    this.apply()
    this.wake()
  }

  /** 行高：照关系最多的那一张定，几张都一样高，翻的时候不跳。有介绍的那张本来就要往下滚，不算它 */
  setRows() {
    const { file, u, mode } = this.layout
    const counts = [...this.pages.children].filter(sheet => !sheet.querySelector('.story')).map(sheet => sheet.querySelectorAll('li').length)
    const room = file.bottom - file.top - (mode === 'tall' ? 44 : 44 * u)
    this.pages.style.setProperty('--row', `${Math.max(30, Math.min(mode === 'tall' ? 44 : 44 * u, room / Math.max(...counts, 12))).toFixed(2)}px`)
    const tabs = this.tabs.children.length
    if (this.layout.narrow) this.pages.style.setProperty('--row', '56px')          // 手机：名字一行、概括一行
    if (tabs) this.tabs.style.setProperty('--tab', `${Math.min(46, (file.bottom - file.top - 28) / tabs).toFixed(2)}px`)
    for (const sheet of this.pages.children) sheet.mark()
  }

  // ---------- 窗口 ----------

  resize(width, height, density = 1) {
    const places = this.content ? this.placesOf() : []
    this.layout = layoutFor(width, height)
    const { layout, root } = this
    const { u, view, file } = layout
    root.style.setProperty('--u', u)
    root.style.setProperty('--name', `${layout.size}px`)
    root.style.setProperty('--r', `${view.r * u}px`)
    root.dataset.mode = layout.mode
    root.toggleAttribute('data-narrow', layout.narrow)
    const [w, h] = view.picture
    this.density = density
    const grain = `${view.code}-${u * density > 1.15 ? 2 : 1}`          // 用大图还是小图
    const crops = CROPS[view.code]
    /** 图是裁过边的，照记下的位置放回整幅里 */
    const place = ({ image, canvas }) => {
      const [x, y, wide, high] = crops[image] ?? [0, 0, 0, 0]
      Object.assign(canvas.style, { left: `${x * u}px`, top: `${y * u}px`, width: `${wide * u}px`, height: `${high * u}px` })
      return crops[image] ? [canvas, image] : null
    }
    const [first, later] = [[], []]
    for (const { element, small, rooms, deck, off, on, lit, live, glow } of this.layer.values()) {
      first.push(...[off, on].filter(Boolean).map(place))
      later.push(...[...lit.values(), ...live].map(place))
      Object.assign(element.style, { width: `${w * u}px`, height: `${h * u}px` })
      Object.assign(small, { width: Math.round(w * layout.mini.scale * density), height: Math.round(h * layout.mini.scale * density) })
      rooms.setAttribute('viewBox', `0 0 ${w * u} ${h * u}`)
      const [left, top] = this.homeOf(deck)
      const mine = [...this.room.values()].filter(room => layout.rooms[room.key].deck === deck)
      for (const room of mine) room.shape.setAttribute('points', layout.rooms[room.key].shape.map(([x, y]) => `${(x - left).toFixed(1)},${(y - top).toFixed(1)}`).join(' '))
      rooms.replaceChildren(...mine.map(room => room.shape))
      glow.querySelectorAll('.beacon').forEach((dot, i) => {
        const [X, Y, Z] = BEACONS[i]
        const [x, y] = project(view, h / 2, X, Y, Z - HEIGHTS[0])
        dot.style.transform = `translate(${(x * u).toFixed(1)}px, ${(y * u).toFixed(1)}px)`
      })
    }
    first.push(place({ image: 'whole', canvas: this.whole.firstChild }))
    Object.assign(this.whole.style, { width: `${w * u}px`, height: `${h * u}px` })
    this.fetchAll(first.filter(Boolean), later.filter(Boolean), grain)
    this.leads.setAttribute('viewBox', `0 0 ${width} ${height}`)
    for (const { key, text } of this.label.values()) {
      const { at: [x, y], side } = layout.labels[key]
      text.style.transform = `translate(${x}px, ${y}px) ${side === 'over' ? 'translate(-50%, -100%)' : 'translate(6px, -50%)'}`
    }
    Object.assign(this.folder.style, { left: `${file.left}px`, top: `${file.top}px`, width: `${file.right - file.left}px`, height: `${file.bottom - file.top}px` })
    this.folder.style.setProperty('--cover', `${file.cover}px`)
    this.folder.style.setProperty('--tabs', `${file.tabs}px`)
    this.paths.clear()
    this.prepare()
    if (this.person && !this.file) this.routeTies(this.person)
    if (this.content) this.setRows()
    for (const [list, part, share] of places) list.scrollTop = part.offsetTop + share * part.offsetHeight
    if (this.hot) this.placeSay(this.hot)
    this.apply()
  }

  /** 先取一打开就要看的，再取选了人才用得上的 */
  async fetchAll(first, later, grain) {
    await Promise.all([
      ...first.map(([canvas, name]) => this.ready(canvas, image(`${name}-${grain}`), 'high')),
      ...later.map(([canvas, name]) => this.ready(canvas, image(`${name}-${grain}`), 'low')),
    ])
    if (this.filed.value) this.apply()                         // 直接打开档案时，左边缩小的船等图到了再画
  }

  /** 二十多张图按每帧 6 毫秒预算分批画：既不挤在一帧里卡住，也不硬拖二十多帧。页面在后台时直接放行 */
  nextTurn() {
    return (this.queue = (this.queue ?? Promise.resolve()).then(() => {
      if (this.frameStart && performance.now() - this.frameStart < 6) return
      return new Promise(done => {
        let called = false
        const go = () => { if (called) return; called = true; this.frameStart = performance.now(); done() }
        if (document.hidden) setTimeout(go, 0)
        else { requestAnimationFrame(go); setTimeout(go, 80) }
      })
    }))
  }

  /** 图先解开、画到画布上：用 <img> 的话，浏览器要到开场那一帧才解，会卡一下 */
  async ready(picture, src, priority = 'auto') {
    if (picture.dataset.src === src) return
    picture.dataset.src = src
    try {
      const answer = await fetch(src, { priority })
      if (!answer.ok) throw new Error(`${answer.status} ${src}`)
      const drawing = await createImageBitmap(await answer.blob())
      await this.nextTurn()
      if (picture.dataset.src === src) {                       // 等的时候窗口又变了，就让给后来的
        Object.assign(picture, { width: drawing.width, height: drawing.height })
        picture.getContext('2d').drawImage(drawing, 0, 0)
      }
      drawing.close()
    } catch { delete picture.dataset.src }                     // 没取到，下次改窗口再取
  }

  /** 拆开以后，这一层的图左上角在哪（页面像素） */
  homeOf(deck) {
    const { left, top, u, view } = this.layout
    const floor = deck === 4 ? view.y[3] + view.tracks : view.y[deck]
    return [left, top + (floor - view.picture[1] / 2) * u]
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.named, this.quiet, ...[...this.layer.values()].map(l => l.dark), ...[...this.room.values()].map(r => r.lit), ...[...this.face.values()].flatMap(f => [f.pale, f.chosen]), ...this.tie.flatMap(t => [t.drawn, t.heat])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.turnPages()
    let busy = false
    for (const part of [this.open, this.filed, this.turn, this.flip, ...this.springs]) busy = part.step(seconds) || busy
    busy ||= this.file && this.content !== this.person
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  /** 夹子里换人：旧的抽走，写好新的，再放上来 */
  turnPages() {
    if (!this.file) return
    const right = this.content === this.person
    if (!right && this.turn.value === 0) this.fill(this.person)
    this.turn.to(this.content === this.person ? 1 : 0)
  }

  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    this.filed.set(this.filed.target)
    if (this.file && this.content !== this.person) this.fill(this.person)
    this.turn.set(1)
    this.flip.set(1)
    this.apply()
    if (fade) for (const layer of [this.root.firstChild, this.bonds, this.faces, this.names, this.leads, this.folder, this.berth]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 150, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING                       // 换成秒，下面都按秒写
    const filed = this.filed.value * FILING
    const shrunk = smooth(0, .45, filed)
    this.applyShip(opened, shrunk)
    this.applyLabels(opened)
    const graph = 1 - smooth(0, .2, filed)
    for (const face of this.face.values()) this.applyFace(face, opened, graph)
    for (const tie of this.tie) this.applyTie(tie, graph)
    this.applyFolder(filed)
    this.faces.style.visibility = graph > .004 ? '' : 'hidden'
    this.brand.style.opacity = smooth(0, .4, opened)
    this.nav.style.opacity = smooth(.7, 1.2, opened)
  }

  applyShip(opened, shrunk) {
    const { layout } = this
    const { u, view, mini } = layout
    const [w, h] = view.picture
    const quiet = this.quiet.value * (1 - shrunk)
    const foot = this.homeOf(4)[1]
    for (const layer of this.layer.values()) {
      const [left, top] = this.homeOf(layer.deck)
      // 合着时这一层在船里的高度；从最上面一层开始抬
      const shut = foot - (HEIGHTS[layer.deck] - .06) * view.s * Math.cos(view.e) * u
      const spread = settle((opened - .28 - layer.deck * .05) / .56)
      const y = mix(shut, top, spread)
      const floor = layer.deck === 4 ? view.y[3] + view.tracks : view.y[layer.deck]
      const small = mini.scale
      const goal = [mini.x - w * small / 2, mini.y + (floor - view.y[0]) * small * mini.gap - (h / 2 - 120) * small]
      const scale = mix(1, small / u, shrunk)
      layer.element.style.transform = `translate3d(${mix(left, goal[0], shrunk).toFixed(2)}px, ${mix(y, goal[1], shrunk).toFixed(2)}px, 0) scale(${scale.toFixed(4)})`
      layer.element.style.opacity = (layer.name === 'ground' ? smooth(0, .16, opened) : smooth(.10, .24, opened)).toFixed(3)          // 沙地跟着合着的整艘一起出来，那时履带就要踩在地上
      this.applyLights(layer, opened, shrunk)
    }
    this.whole.style.transform = `translate3d(${layout.left}px, ${foot}px, 0)`
    const whole = smooth(0, .16, opened) * (1 - smooth(.22, .40, opened))
    this.whole.style.opacity = whole
    this.whole.style.visibility = whole > .003 ? 'visible' : 'hidden'
    for (const room of this.room.values()) {
      // 舱里真的开了灯，看得出是哪间；缩到一边太小了，才描一圈
      room.shape.style.strokeOpacity = room.lit.value * shrunk
      room.shape.style.strokeWidth = 4.4
    }
    this.berth.style.opacity = shrunk * this.turn.value
    const last = mini.y + (view.y[3] + view.tracks - view.y[0]) * mini.scale * mini.gap + 330 * mini.scale          // 履带底下
    this.berth.style.transform = layout.narrow ? `translate(24px, ${mini.y + 90}px)` : layout.mode === 'tall' ? `translate(${mini.x + w * mini.scale / 2 + 8}px, ${mini.y + 90}px)` : `translate(${(36 * u).toFixed(1)}px, ${last.toFixed(1)}px)`
  }

  /** 一层的灯：开多少，哪间舱亮着。缩到一边以后换成照小尺寸画好的一张，大图直接缩会满是锯齿 */
  applyLights(layer, opened, shrunk) {
    const { on, off, lit, glow, large, small } = layer
    const power = (layer.name in SWITCHED ? strike(opened - SWITCHED[layer.name]) : 1) * (1 - layer.dark.value * (off ? 1 : .6))
    const shares = [...lit].map(([key, { canvas }]) => [canvas, this.room.get(key).lit.value])
    const brightest = Math.max(0, ...shares.map(([, share]) => share))
    on.canvas.style.opacity = power.toFixed(3)
    for (const [canvas, share] of shares) {
      canvas.style.opacity = share.toFixed(3)
      canvas.style.visibility = share > .003 ? '' : 'hidden'
    }
    glow.style.opacity = (power * (1 - brightest) * smooth(1.0, 1.3, opened)).toFixed(3)
    const swap = smooth(.72, 1, shrunk)
    large.style.visibility = swap === 1 ? 'hidden' : ''
    small.style.visibility = swap > 0 ? '' : 'hidden'
    if (!swap) return
    small.style.opacity = swap
    const pen = small.getContext('2d')
    pen.clearRect(0, 0, small.width, small.height)
    pen.imageSmoothingQuality = 'high'
    const [w, h] = this.layout.view.picture
    const crops = CROPS[this.layout.view.code]
    for (const [picture, share] of [[off, 1], [on, power], ...[...lit.values()].map((p, i) => [p, shares[i][1]])]) {
      if (!picture || share < .004 || !crops[picture.image] || !picture.canvas.dataset.src) continue
      const [x, y, wide, high] = crops[picture.image]
      pen.globalAlpha = share
      pen.drawImage(picture.canvas, x / w * small.width, y / h * small.height, wide / w * small.width, high / h * small.height)
    }
  }

  applyLabels(opened) {
    const { labels } = this.layout
    const line = settle((opened - 1.0) / .22) * this.named.value
    const seen = smooth(1.12, 1.36, opened) * this.named.value
    this.leads.style.visibility = this.names.style.visibility = Math.max(line, seen) > .003 ? 'visible' : 'hidden'
    this.names.style.opacity = seen
    for (const { key, line: path } of this.label.values()) {
      const { from, at } = labels[key]
      path.setAttribute('d', from && line > .003 ? `M${from}L${mix(from[0], at[0], line).toFixed(1)} ${mix(from[1], at[1], line).toFixed(1)}` : '')
    }
  }

  applyFace(face, opened, graph) {
    const { x, y } = this.layout.people[face.person]
    const come = settle((opened - .60 - face.order * .018) / .30)
    const seen = clamp01((opened - .60 - face.order * .018) / .14) * graph
    face.link.style.visibility = seen > .004 ? '' : 'hidden'
    if (seen <= .004) return
    const big = 1 + .22 * face.chosen.value
    face.link.style.transform = `translate3d(${x.toFixed(2)}px, ${(y - 12 * (1 - come)).toFixed(2)}px, 0)`
    face.link.style.setProperty('--big', big.toFixed(4))
    face.link.style.opacity = (seen * mix(1, .2, face.pale.value)).toFixed(3)
    face.link.style.zIndex = face.chosen.value > .5 ? 3 : face.pale.value > .5 ? 1 : 2
  }

  applyTie(tie, graph) {
    const { drawn } = tie
    const shown = drawn.value * graph > .004 && tie.curve
    tie.button.hidden = !shown
    if (!shown) return
    const [start, end] = [edgeOf(tie.curve, tie.boxes[0], 'from', 2), edgeOf(tie.curve, tie.boxes[1], 'to', 2)]
    const outward = tie.from === this.person || !this.person
    const d = outward ? piece(tie.curve, start, mix(start, end, drawn.value)) : piece(tie.curve, mix(end, start, drawn.value), end)
    for (const path of [tie.under, tie.core, tie.hit]) path.setAttribute('d', d)
    const u = Math.max(.85, this.layout.u)
    const width = ((tie.strength === 1 ? 3.8 : 1.8) + Math.max(0, tie.heat.value) * 1.8) * u
    tie.core.style.strokeWidth = `${width.toFixed(2)}px`
    tie.under.style.strokeWidth = `${(width + 3).toFixed(2)}px`
    tie.button.style.opacity = (graph * Math.min(1, drawn.value * 4) * (1 + Math.min(0, tie.heat.value) * .66)).toFixed(3)
  }

  applyFolder(filed) {
    const { folder, layout } = this
    const come = settle((filed - .12) / .43)
    const seen = clamp01((filed - .12) / .14)
    folder.style.visibility = seen > .004 ? 'visible' : 'hidden'
    folder.style.opacity = seen > .004 ? seen : 0          // 封面自己写着 visible，光藏外层藏不住它，会留一层淡影
    if (seen <= .004) return
    folder.style.transform = come < 1 ? `translate3d(${((1 - come) * layout.width * .22).toFixed(1)}px, ${((1 - come) * layout.height * .34).toFixed(1)}px, 0) rotate(${((1 - come) * 6).toFixed(3)}deg) scale(${mix(.72, 1, come).toFixed(4)})` : ''
    // 封面绕书脊翻：前一半看得到外面，立起来的那一刻换成内侧。手机上夹子竖着放，书脊横在中间，往上翻
    const angle = smooth(.50, .85, filed) * 180
    this.cover.style.visibility = angle < 90 ? 'visible' : 'hidden'
    this.cover.style.transform = `perspective(2200px) ${layout.narrow ? `rotateX(${angle.toFixed(2)}deg)` : `rotateY(${-angle.toFixed(2)}deg)`}`
    this.inside.style.visibility = angle > 90 ? 'visible' : 'hidden'
    this.inside.style.transform = angle < 180 ? `perspective(2200px) ${layout.narrow ? `rotateX(${(angle - 180).toFixed(2)}deg)` : `rotateY(${(180 - angle).toFixed(2)}deg)`}` : ''
    folder.style.setProperty('--shade', (Math.sin(angle * Math.PI / 180) * .3).toFixed(3))
    // 换人：纸和照片往下抽走，新的放上来
    const { turn, flip } = this
    const away = 1 - turn.value
    const slide = turn.target === 1 ? -18 * away ** 2 : 60 * away
    const written = smooth(.76, 1.06, filed)
    this.pages.style.transform = away ? `translateY(${slide.toFixed(1)}px)` : ''
    this.pages.style.opacity = turn.value
    for (const part of this.inside.children) {
      if (part.tagName === 'I') continue                          // 磨白的边和笔是夹子自己的，换人时不动
      if (part.className === 'photo') part.style.transform = away ? `translateY(${slide.toFixed(1)}px)` : ''
      part.style.opacity = turn.value
    }
    const front = this.pages.querySelector('.front')
    if (front) {
      front.style.setProperty('--written', `${(written * 130 - 30).toFixed(1)}%`)
      front.classList.toggle('writing', written < 1)
      const late = 1 - settle(flip.value)
      front.style.transform = late > 0 ? `translateX(${(24 * late).toFixed(1)}px)` : ''
      front.style.opacity = late > 0 ? smooth(0, .5, flip.value) : 1
      if (flip.value === 1) for (const sheet of this.pages.children) sheet.classList.remove('under')
    }
    const tucked = 1 - smooth(.84, 1.08, filed)
    this.tabs.style.transform = layout.narrow ? `translateY(${(tucked * 24).toFixed(1)}px)` : `translateX(${(tucked * -Math.min(40, layout.file.tabs)).toFixed(1)}px)`
    this.tabs.style.opacity = smooth(.84, 1.0, filed) * turn.value
    if (this.focusWanted === 'file' && this.file) this.focus()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearTimeout(this.timer)
    this.root.replaceChildren()
  }
}
