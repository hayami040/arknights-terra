// 夕照区的界面：夕照厅的舞台，九只谱架九个人，弦绷在人和人之间 → 点一个人，场灯灭、光落在他身上、他的弦响 → 再点，画面从他那里烧开，露出他的人物页。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
//
// 灯、弦、烧开各是一个弹簧或进度（见 motion.js），点到一半改主意，从当前位置接着去新的地方。
// 灯照出来的亮暗、光斑都是渲好的图，只换透明度。纸和火用显卡画（burn.js），光里的尘用画布画（dust.js）；
// 没有显卡画布时，纸是一张图，焦边是另一张图，左右拉开。

import { placeCaption } from '../../js/caption.js'
import { mix, Run, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { pointOn } from '../../js/wires.js'
import { Burn } from './burn.js'
import { Burning } from './closing.js'
import { Dust } from './dust.js'
import { hitsOf, layoutFor, out, pageFor } from './layout.js'
import { MEDAL, REPEAT, WORDMARK } from './logos.js'
import { drawString, stepString, stringParts } from './strings.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const OPENING = 1.4                    // 开场几秒
const BURNING = 1.1                    // 烧开几秒，下面各样东西的先后都按秒写
const CLOSING = 1.25                   // 合上几秒，快慢另排，见 closing.js
// 开场谁先亮：三位乐手，再台前的芙蓉，再其余的人；弦从车尔尼那边起一根根绷直
const LIGHTS = ['车尔尼', '黑键', '白垩', '芙蓉', '格特鲁德', '别格勒', '范妮', '乌尔苏拉', '白垩的爷爷']
// 人物页右下的影子：三位乐手是官方首页上他们在演奏的那一件，其余的人都是谱架
const SHADES = { 车尔尼: 'piano', 黑键: 'flute', 白垩: 'cello' }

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
const chevron = (d, size, className) => draw('svg', { viewBox: `0 0 ${size[0]} ${size[1]}`, width: size[0], height: size[1], class: className, 'aria-hidden': 'true' }, draw('path', { d }))
const back = () => chevron('M10 3 5 8l5 5', [16, 16], '')
const arrow = () => chevron('M1.5 1 6.5 6l-5 5', [8, 12], 'arrow')
const place = (element, { left, top, width, height }) => Object.assign(element.style, { left: `${left}px`, top: `${top}px`, width: `${width}px`, height: `${height}px` })
const show = (element, opacity) => {
  element.style.opacity = opacity.toFixed(3)
  element.style.visibility = opacity > .002 ? 'visible' : 'hidden'
}

const BIOS = await loadBios('afterglow')      // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new Afterglow(options)

class Afterglow {
  /** root 空容器；data 是 site/data/orgs/afterglow.json 加上 placeName；href 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                // 人物页上现在写的是谁
    this.reading = null                // 这个人读到哪了（story.js 记着的那一份）
    this.peek = null                   // 全图里指着谁
    this.frame = 0
    this.lastTime = 0
    this.open = new Run(0, OPENING, .3)
    this.night = new Spring(0, 15)     // 场灯灭了几成
    this.burn = new Burning(BURNING, CLOSING)
    this.read = new Run(0, .5, .12)    // 换人时字出来几成
    this.slit = new Spring(0, 9)       // 从哪一条竖线裂开
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(this.scene = make('div', { className: 'scene' }))
    this.scene.append(
      this.stage = make('div', { className: 'stage', ariaHidden: 'true' }),
      this.motes = make('canvas', { className: 'motes', ariaHidden: 'true' }),
      this.canvas = make('canvas', { className: 'strings' }),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, this.medal('emblem'), draw('svg', { viewBox: WORDMARK.viewBox.join(' '), class: 'wordmark', 'aria-hidden': 'true' }, draw('path', { d: WORDMARK.d, 'fill-rule': 'evenodd' })), make('span', { className: 'spoken', textContent: data.name })),
      this.faces = make('div', { className: 'faces' }),
      this.ties = make('div', { className: 'bonds' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.fire = make('div', { className: 'fire', ariaHidden: 'true' }),
      this.sheet = make('article', { className: 'file' }),
      this.nav = make('nav', { className: 'ways' }),
      this.red = make('div', { className: 'red', ariaHidden: 'true' }),
    )
    this.pen = this.canvas.getContext('2d')
    this.stage.append(this.lit = make('div', { className: 'lit' }), this.dark = make('div', { className: 'dark' }), this.flash = make('div', { className: 'flash' }))
    this.dust = new Dust(this.motes)
    this.shade = make('div', { className: 'shade' })
    const flame = make('canvas', { className: 'flame' })
    this.flame = Burn.on(flame)
    if (this.flame) {
      this.fire.append(flame, this.shade)
      this.flame.load(picture('page'), picture('burn')).catch(() => {})
    } else {
      this.fire.append(
        this.char = make('div', { className: 'char' }),
        this.crack = make('div', { className: 'crack' }, this.page = make('div', { className: 'page' }, this.shade, this.heat = make('div', { className: 'heat' }))),
        this.corner = make('div', { className: 'corner' }),
      )
      this.edges = [make('div', { className: 'edge' }), make('div', { className: 'edge' })]
      this.crack.append(...this.edges)
    }
    this.putBack = make('a', { className: 'leave' }, back(), '合上档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.face = new Map(data.people.map(person => [person.name, this.makeFace(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.listen()
  }

  makeFace(person) {
    const link = make('a', { className: `face${person.face ? '' : ' plain'}`, draggable: false },
      make('i', { className: 'ledge' }), this.hex(person), make('span', { textContent: person.name }), make('em', {}, '档案', arrow()))
    this.faces.append(link)
    const pool = make('div', { className: 'pool' })
    const beam = make('div', { className: 'beam' })
    this.stage.append(pool, beam)
    return { link, pool, beam, name: person.name, hex: link.querySelector('.hex'), ledge: link.querySelector('.ledge'), pale: new Spring(0, 14), lamp: new Spring(0, 12), chosen: new Spring(0, 13) }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button' })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const hit = draw('path', { class: 'hit' })
    button.append(draw('svg', { 'aria-hidden': 'true' }, hit))
    this.ties.append(button)
    return { ...tie, ...stringParts(), button, hit, from: tie.a, curve: null, hits: 0 }
  }

  medal(className, small = false) {
    // 原章的外框正好是一个六边形，按头像那个框摆；里面的图放大一点，小了也认得出
    if (className === 'hex' && !small) {                // 大的用渲好的实物：红珐琅、金竖管，图案和线稿是同一份
      const id = `aft-${Math.random().toString(36).slice(2, 9)}`
      return draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' }, draw('clipPath', { id }, draw('path', { d: hexagon([.4, .5, 99.6, 114.97]) })), draw('path', { d: hexagon([0, 0, 100, 115.47]), class: 'ground' }), draw('image', { href: picture('medal'), x: 0, y: 0, width: 100, height: 115.47, preserveAspectRatio: 'none', 'clip-path': `url(#${id})`, class: 'light' }))
    }
    const fit = 'scale(1.0101 1.0129) translate(-2 0)'
    const grow = small ? 1.6 : 1.24
    const sign = [draw('path', { d: MEDAL.shade, class: 'cast' }), draw('path', { d: MEDAL.light, class: 'light' })]
    return draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' },
      draw('path', { d: hexagon([0, 0, 100, 115.47]), class: 'ground' }),
      draw('g', { transform: fit }, ...(small ? [] : [draw('path', { d: MEDAL.frame + MEDAL.plate, 'fill-rule': 'evenodd', class: 'metal' })]), draw('g', { transform: `translate(51.5 57) scale(${grow}) translate(-51.5 -58)` }, ...sign)))
  }

  /** 六边形：有官方头像的放头像；自己人没有头像的用“光影”章；家外面又没有头像的是空的 */
  hex(person, { small = false, ours = true } = {}) {
    const outer = hexagon([0, 0, 100, 115.47])
    let art
    if (person.face) {
      const id = `aft-${Math.random().toString(36).slice(2, 9)}`
      art = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' },
        draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'back' }),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice', 'clip-path': `url(#${id})` }))
    } else if (ours) art = this.medal('hex', small)
    else return draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' }, draw('path', { d: hexagon([2, 2.3, 98, 113.2]), class: 'unknown' }))
    art.append(draw('path', { d: hexagon([1.5, 1.7, 98.5, 113.8]), class: 'rim' }))
    return art
  }

  // ---------- 换到哪个画面 ----------

  /** 外壳叫的：该看谁、档案打没打开。instant 时不演 */
  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.peek = null
    this.point(null)
    this.retarget(before)
    this.describe()
    const calm = this.reducedMotion.matches
    if (instant || calm) this.jump(calm && !instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.wantFocus()
    this.prepare()
  }

  /** 趁空把选中的人那一页先写好、藏着，再点一次时不用当场写 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    clearTimeout(this.soon)
    if (this.person && !this.file && this.content !== this.person) this.soon = setTimeout(() => idle(() => {
      if (this.root.isConnected && this.person && !this.file && !this.frame && this.burn.value === 0 && this.content !== this.person) this.write(this.person)
    }), 300)
  }

  /** 图先解开，第一次露出来时不卡 */
  unpack(names) {
    this.unpacked ??= new Map()
    for (const name of names) {
      if (this.unpacked.has(name)) continue
      const image = new Image()
      image.src = picture(name)
      this.unpacked.set(name, image)
      image.decode().catch(() => {})
    }
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) this.open.set(1)
    this.stale = true
    this.apply()
    this.wake()
  }

  exit() {
    this.open.to(0)
    this.point(null)
    if (this.reducedMotion.matches) return
    this.wake()
  }

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 每样东西该往哪去 */
  retarget(before) {
    const { person, file } = this
    const mine = person ? this.tiesOf(person) : []
    const near = new Set([person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.night.to(person ? 1 : 0)
    for (const face of this.face.values()) {
      const chosen = face.name === person
      face.pale.to(person && !near.has(face.name) ? 1 : 0)
      face.lamp.to(chosen ? 1 : person && near.has(face.name) ? .22 : 0)
      face.chosen.to(chosen ? 1 : 0)
    }
    for (const tie of this.tie) {
      const on = !person || mine.includes(tie)
      const ring = Boolean(person) && on
      tie.there.to(on ? 1 : 0)
      if (ring) {
        if (tie.ringing.value < .02) tie.from = person
        if (tie.ringing.target === 0 || before.person !== person) tie.swing.set(Math.max(tie.swing.value, tie.ringing.value < .02 ? 1 : 0)).to(0)
        if (before.person !== person && tie.ringing.value > .5 && tie.pluck.still) tie.pluck.set(0).to(1)          // 两人之间那根换一头响，不断
      }
      tie.ringing.to(ring ? 1 : 0)
      tie.ringing.speed = ring ? (tie.strength === 1 ? 8 : 6.4) : 15
    }
    if (file) {
      if (this.burn.value === 0) {
        // 趁空写好的那一份直接用；展开没展开和该有的样子对不上，才重写
        if (this.content === person) this.reading = readingOf('afterglow', person, false)
        if (this.content !== person || this.part.opened !== this.reading.open) this.write(person)
        else this.part.list.scrollTop = this.reading.top
        this.read.set(1)
      }
      this.burn.to(1)
    } else this.burn.to(0)
    if (person && this.layout) {
      const { x } = this.layout.seats[person]
      // 完全合着、完全烧开的时候看不见缝在哪，直接挪过去
      if (this.burn.value === 0 || this.burn.value === 1) this.slit.set(x)
      else this.slit.to(x)
    }
  }

  // ---------- 链接、读屏、焦点 ----------

  describe() {
    const { person, file } = this
    for (const { name, link } of this.face.values()) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })
      link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = !file && tie.there.target === 1
      tie.button.hidden = !on
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    this.putBack.href = this.href({ person })
  }

  wantFocus() {
    this.wanted = this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  /** 焦点跟着画面走：打开档案落在名字上，合上落回他，什么都没选落在标题上 */
  settleFocus() {
    const { wanted } = this
    if (!wanted) return
    if (wanted === 'file') {
      // 还蒙着的时候浏览器不给焦点，等名字露出来再给
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return
      this.wanted = null
      return this.sheet.querySelector('h2').focus({ preventScroll: true })
    }
    // 开场时名字标还没露出来，等它露出来再给
    if (wanted === 'top' && this.brand.style.visibility !== 'visible') return
    this.wanted = null
    const target = wanted === 'top' ? this.brand : this.face.get(wanted).link
    const held = document.activeElement
    if (wanted === 'top' && held && this.faces.contains(held)) return
    if (held !== target) target.focus({ preventScroll: true })
  }

  focus() {
    this.wanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  // ---------- 指到弦、指到人 ----------

  listen() {
    const { root } = this
    let timer = 0
    let near = null
    const faceAt = target => [...this.face.values()].find(({ link }) => link.contains(target))?.name ?? null
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(faceAt(target)) : null)
    const aim = (target, point) => {
      const tie = tieAt(target)
      const face = !this.person && !tie ? faceAt(target) : null
      const what = tie ?? face
      if (what === near) return
      near = what
      clearTimeout(timer)
      timer = setTimeout(() => {
        const tied = tie ?? this.heldTie()
        this.look(face)
        this.point(tied, point)
      }, what ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    root.addEventListener('pointerleave', () => aim(null))
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(timer)
      this.look(!this.person ? faceAt(event.target) : null)
      this.point(tieAt(event.target))
    })
    this.ties.addEventListener('click', event => this.point(tieAt(event.target), event.detail ? [event.clientX, event.clientY] : undefined))      // 触屏没有悬停，点一下出字
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 选了人以后，指着另一个人等于指着两人之间那根弦 */
  tieToward(name) {
    return this.person && !this.file && name && name !== this.person ? this.tiesOf(this.person).find(tie => tie.a === name || tie.b === name) ?? null : null
  }

  heldTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? null : null
  }

  /** 全图里指着一个人：他的谱架亮一点，他的几根弦亮一点 */
  look(name) {
    if (this.peek === name) return
    this.peek = name
    for (const face of this.face.values()) if (!this.person) face.lamp.to(face.name === name ? .22 : 0)
    this.warm(null)
  }

  warm(hot) {
    for (const tie of this.tie) tie.heat.to(tie === hot ? 1 : !hot && this.peek && (tie.a === this.peek || tie.b === this.peek) ? .8 : 0)
    this.wake()
  }

  point(tie, near) {
    if (this.file || tie?.there.target !== 1) tie = null
    if (tie && tie !== this.hot && tie.pluck.still && !this.reducedMotion.matches) tie.pluck.set(0).to(1)
    this.hot = tie
    this.say.classList.toggle('shown', Boolean(tie))
    this.warm(tie)
    if (!tie) return
    const { say, layout } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, (i + 1) / 26))
    const grow = ([left, top, right, bottom], by) => [left - by, top - by, right + by, bottom + by]
    const around = this.person ? this.tiesOf(this.person) : this.tie
    const avoid = [
      ...Object.values(layout.seats).map(seat => ({ box: grow(seat.box, 6), cost: 8 })),
      ...[this.brand, this.nav].map(e => ({ box: [e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight], cost: 6 })),
      // 字也尽量不盖住他别的弦
      ...around.filter(other => other !== tie).flatMap(other => [.25, .4, .55, .7].map(t => pointOn(other.curve, t)).map(([x, y]) => ({ box: [x - 5, y - 5, x + 5, y + 5], cost: .5 }))),
    ]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [12, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 人物页 ----------

  write(name) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    if (this.content !== name) this.reading = readingOf('afterglow', name, false)
    const row = (other, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(other, { small: true, ours: nation === undefined }), make('b', { textContent: other.name }), make('span', { textContent: tie.summary }), ...(nation === undefined ? [] : [make('i', { textContent: nation })]), arrow()))
    const inside = this.tiesOf(name).sort((x, y) => x.strength - y.strength).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const clef = className => draw('svg', { viewBox: REPEAT.viewBox.join(' '), class: `repeat ${className}`, 'aria-hidden': 'true' }, draw('path', { d: REPEAT.d }))
    // 介绍在前，关系接在下面，同一个盒子里滚；关系多的先列最要紧的
    const groups = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const view = this
    const read = { get open() { return view.reading.open }, set open(open) { view.reading.open = open } }
    const fold = foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: () => { this.part.opened = true; this.arrange() } })
    const facts = factsOf(bio)
    const story = bio && storyOf(bio, this.data, BIOS._words)
    for (const title of story?.querySelectorAll('h3') ?? []) title.classList.toggle('named', title.textContent.startsWith('《'))
    const inner = make('div', { className: 'inner' }, ...(facts ? [facts] : []), ...(story ? [story] : []), make('div', { className: 'rows' }, ...groups), ...(fold ? [fold] : []))
    const list = make('div', { className: 'list', tabIndex: bio ? 0 : -1, role: bio ? 'region' : null, ariaLabel: bio ? `${me.full}的档案` : null }, inner)
    const step = (way, d) => {
      const button = make('button', { className: `more ${way < 0 ? 'up' : 'down'}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, chevron(d, [16, 16], ''))
      button.addEventListener('click', () => list.scrollBy({ top: way * list.clientHeight * .6, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    this.sheet.replaceChildren(
      make('div', { className: 'staff', ariaHidden: 'true' }, make('div', { className: 'lines' }), clef('first'), clef('last')),
      make('div', { className: 'who' }, make('div', { className: 'portrait' }, this.hex(me)), this.title(me), make('p', { className: 'why', textContent: me.why }), ...(me.fate ? [make('p', { className: 'fate', textContent: me.fate })] : [])),
      make('div', { className: 'scroll' }, list, step(-1, 'M4 10l4-4 4 4'), step(1, 'M4 6l4 4 4-4')))
    this.part = { list, portrait: this.sheet.querySelector('.portrait'), staff: this.sheet.querySelector('.lines'), first: this.sheet.querySelector('.first'), last: this.sheet.querySelector('.last'), name: this.sheet.querySelector('h2'), why: [...this.sheet.querySelectorAll('.who p')], rows: [...(facts ? [facts] : []), ...(story?.children ?? []), ...list.querySelectorAll('li'), ...(fold ? [fold] : [])], inner, opened: this.reading.open, top: this.reading.top }
    list.addEventListener('scroll', () => { if (this.part.list === list) this.reading.top = list.scrollTop; this.markMore() }, { passive: true })
    this.content = name
    this.shade.style.backgroundImage = `url("${picture(`shade-${SHADES[name] ?? 'stand'}`)}")`
    if (this.layout) this.arrange()
  }

  /** 点的那个名字在前、大；全名在后、小，和名字一样就不写 */
  title(me) {
    const title = make('h2', { tabIndex: -1 }, me.name, ...(me.full === me.name ? [] : [make('small', { textContent: me.full })]))
    title.setAttribute('aria-label', me.full)
    return title
  }

  markMore() {
    const { list } = this.part
    list.toggleAttribute('data-more-above', list.scrollTop > 2)
    list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
  }

  /** 人物页各样东西放哪 */
  arrange() {
    const { layout, sheet, part } = this
    const nav = this.navBox
    // 先定多宽，量出字有多高，再定多高、往下落多少
    let page = pageFor(layout, nav)
    const [left, right] = [page.box.left, page.box.right]
    sheet.style.width = `${right - left}px`
    const set = (name, value) => sheet.style.setProperty(name, `${value}px`)
    set('--read', page.read)
    set('--text', page.list.left - left)
    set('--px', page.portrait.x - left)
    set('--r', page.portrait.r)
    set('--wide', page.list.width)
    const scroll = sheet.querySelector('.scroll')
    scroll.style.width = `${page.list.width}px`
    const [why, fate] = part.why.map(line => line.offsetHeight)
    page = this.paper = pageFor(layout, nav, why + (fate ? fate + 2 : 0), part.inner.offsetHeight)
    const { top } = page.box
    place(sheet, { left, top, width: right - left, height: page.box.bottom - top })
    const { staff, portrait, list } = page
    set('--name', staff.name)
    set('--staff', staff.y - top)
    set('--gauge', staff.name * .27)
    set('--why', page.why - top)
    set('--fate', page.why - top + why + 2)
    set('--py', portrait.y - top)
    Object.assign(scroll.style, { left: `${list.left - left}px`, top: `${list.top - top}px`, width: `${list.width}px`, height: `${list.height}px` })
    part.name.style.maxWidth = `${(layout.mode === 'tall' ? page.box.right : portrait.x - portrait.r - 12 * page.k) - left - 48 * page.k}px`
    if (part.top !== null) part.list.scrollTop = part.top          // 刚写好的：停在上回读到的地方
    part.top = null
    this.markMore()
    // 焦边、左下烧掉的一块、影子
    if (!this.flame) {
      for (const edge of this.edges) Object.assign(edge.style, { width: `${300 * Math.max(.8, page.k)}px`, marginLeft: `${-150 * Math.max(.8, page.k)}px` })
      Object.assign(this.corner.style, { width: `${page.corner.width}px`, height: `${page.corner.height}px` })
    }
    this.shade.hidden = !page.shade
    const aside = SHADES[this.content] === 'piano' ? 236 : 190                     // 钢琴横着长，往里挪，不伸进火边
    if (page.shade) place(this.shade, { left: page.shade.x - aside * page.k, top: page.shade.top, width: 380 * page.k, height: Math.max(0, page.shade.bottom - page.shade.top) })
  }

  // ---------- 摆 ----------

  resize(width, height, density = 1) {
    const layout = this.layout = layoutFor(width, height)
    const { mode, u, font, seats, stage } = layout
    this.root.dataset.mode = mode
    this.root.style.setProperty('--u', u)
    this.root.style.setProperty('--font', `${font}px`)
    place(this.stage, stage)
    this.lit.style.backgroundImage = `url("${picture(`${mode}-lit`)}")`
    this.dark.style.backgroundImage = `url("${picture(`${mode}-dark`)}")`
    for (const face of this.face.values()) {
      const seat = seats[face.name]
      face.link.style.setProperty('--r', `${seat.r}px`)
      face.link.style.setProperty('--half', `${face.name.length * font / 2}px`)
      face.link.style.transform = `translate(${seat.x}px, ${seat.y}px)`
      const { pool } = seat
      place(face.pool, { ...pool, left: pool.left - stage.left, top: pool.top - stage.top })
      face.pool.style.backgroundImage = `url("${picture(`${mode}-pool-${pool.image}`)}")`
      place(face.beam, { left: seat.x - seat.r * 2.1 - stage.left, top: 0, width: seat.r * 4.2, height: seat.foot + seat.r * .32 - stage.top })
    }
    for (const tie of this.tie) {
      const { a, curve } = layout.curves.get([tie.a, tie.b].sort().join())
      tie.curve = a === tie.a ? curve : [...curve].reverse()
      tie.hits = hitsOf(tie.curve, Object.entries(seats).filter(([name]) => name !== tie.a && name !== tie.b).map(([, seat]) => seat.box))
      const [p, q, z] = tie.curve
      tie.hit.setAttribute('d', `M${p}Q${q} ${z}`)
    }
    Object.assign(this.canvas, { width: Math.round(width * density), height: Math.round(height * density) })
    this.density = density
    this.burnt = this.dusted = null
    this.dust.resize(width, height, density)
    this.flame?.resize(width, height, density)
    const hidden = this.putBack.hidden
    this.putBack.hidden = false                      // 两个按钮都在时占多大，人物页给它们让位
    this.navBox = [this.nav.offsetLeft, this.nav.offsetTop, this.nav.offsetLeft + this.nav.offsetWidth, this.nav.offsetTop + this.nav.offsetHeight]
    this.putBack.hidden = hidden
    this.unpack([`${mode}-lit`, `${mode}-dark`, 'beam', ...(this.flame ? [] : ['page', 'edge', 'corner']), ...Object.values(seats).map(seat => `${mode}-pool-${seat.pool.image}`), ...Object.values(SHADES).map(shade => `shade-${shade}`), 'shade-stand'])
    if (this.person) this.slit.set(seats[this.person].x)
    if (this.content) this.arrange()
    this.point(null)
    this.stale = true
    this.apply()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearTimeout(this.soon)
    this.frame = 0
    this.canvas.width = 0
    this.dust.destroy()
    this.flame?.destroy()
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.night, this.slit, ...[...this.face.values()].flatMap(face => [face.pale, face.lamp, face.chosen])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = this.advance(seconds)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  advance(seconds) {
    const parts = [this.open, this.burn, ...this.springs].map(part => part.step(seconds))
    const strings = this.tie.map(tie => stepString(tie, seconds))
    this.stale ||= strings.some(Boolean) || parts[0]
    const turned = this.turn(seconds)
    return parts.some(Boolean) || strings.some(Boolean) || turned
  }

  /** 人物页里换人：旧的字先淡掉，再写新的 */
  turn(seconds) {
    if (this.file && this.content !== this.person) {
      this.read.to(0)
      if (this.read.value === 0) {
        this.write(this.person)
        this.read.to(1)
      }
    } else if (this.file) this.read.to(1)
    return this.read.step(seconds) || (this.file && this.content !== this.person)
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    for (const tie of this.tie) {
      for (const part of ['there', 'ringing', 'swing', 'heat', 'pluck']) tie[part].set(tie[part].target)
      tie.phase = 0
    }
    this.burn.set(this.burn.target)
    if (this.file) {
      if (this.content !== this.person) this.write(this.person)
      this.read.set(1)
    }
    this.stale = true
    if (fade) this.scene.animate([{ opacity: .1 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING
    const burnt = this.burn.value * BURNING
    const calm = this.reducedMotion.matches
    const covered = smooth(0, .3, burnt)                          // 烧开以后底下的舞台不用再画
    // 场灯：红褪掉，厅亮起来（只亮过头一次），再落回平常
    show(this.red, 1 - smooth(.06, .6, opened))
    show(this.flash, calm ? 0 : .5 * smooth(.1, .3, opened) * (1 - smooth(.32, .85, opened)))
    show(this.dark, this.night.value)
    const chrome = smooth(.9, 1.3, opened)
    show(this.brand, chrome * (1 - smooth(0, .2, burnt)))
    show(this.nav, chrome)
    this.applyFaces(opened, burnt)
    this.canvas.style.opacity = (1 - smooth(0, .14, burnt)).toFixed(3)
    if (this.stale) this.drawStrings(opened)
    this.applyDust(opened, covered)
    this.applyFire(burnt, covered)
    this.applySheet(burnt)
    this.settleFocus()
  }

  applyFaces(opened, burnt) {
    const gone = smooth(.02, .14, burnt)
    for (const face of this.face.values()) {
      const late = .3 + LIGHTS.indexOf(face.name) * .04
      const pale = face.pale.value
      const chosen = face.chosen.value
      const { style } = face.link
      face.hex.style.opacity = (smooth(late, late + .2, opened) * mix(1, .3, pale)).toFixed(3)
      style.setProperty('--named', (smooth(late + .55, late + .85, opened) * mix(1, .5, pale)).toFixed(3))
      style.setProperty('--chosen', chosen.toFixed(3))
      // 选中的人：头像已经飞去人物页了，谱架上这一份先收掉
      style.opacity = (1 - (face.name === this.content && burnt > 0 ? Number(burnt > .01) : gone)).toFixed(3)
      style.visibility = style.opacity > .002 ? '' : 'hidden'
      show(face.pool, face.lamp.value)
      show(face.beam, chosen)
    }
  }

  drawStrings(opened) {
    this.stale = false
    const { pen, density, layout } = this
    pen.setTransform(density, 0, 0, density, 0, 0)
    pen.clearRect(0, 0, layout.width, layout.height)
    const order = [...this.tie].sort((x, y) => (x.a === '车尔尼' || x.b === '车尔尼' ? 0 : 1) - (y.a === '车尔尼' || y.b === '车尔尼' ? 0 : 1))
    order.forEach((tie, i) => drawString(pen, tie, out(.55 + i * .03, .85 + i * .03, opened), layout.u))
  }

  /** 尘只在有光的地方：亮灯时在正中那道光柱里，点了人在他那一束里 */
  applyDust(opened, covered) {
    const { layout, night } = this
    const { u, width, seats, stage } = layout
    const on = smooth(.5, 1.1, opened) * (1 - covered)
    const tall = layout.mode === 'tall' ? .8 : 1
    const lamps = [{ which: 'house', x: width / 2, top: stage.top, foot: stage.top + stage.height * .84, wide: [170 * u * tall, 440 * u * tall], glow: on * (1 - night.value) }]
    for (const face of this.face.values()) {
      const { x, r, foot } = seats[face.name]
      lamps.push({ which: 'beam', x, top: Math.max(0, stage.top), foot, wide: [r * .7, r * 1.9], glow: on * face.chosen.value })
    }
    const key = lamps.map(lamp => lamp.glow.toFixed(3)).join() + [u, width, this.reducedMotion.matches]
    if (key === this.dusted) return
    this.dusted = key
    this.dust.light(lamps, { u, calm: this.reducedMotion.matches })
  }

  /** 从那条竖线裂开、往两边烧：两边同时到头 */
  applyFire(burnt, covered) {
    const { style } = this.fire
    style.visibility = burnt > 0 ? 'visible' : 'hidden'
    if (!burnt || !this.paper) {
      this.flame?.rest()
      show(this.shade, 0)                              // 不演、直接合上时也要收掉：它自己写着“看得见”，外层藏起来管不到它
      this.burnt = null
      return
    }
    const { width, height, seats } = this.layout
    const { k, edges: [left, right], corner: burntCorner } = this.paper
    const start = this.slit.value
    const wide = out(.18, .66, burnt)
    const from = mix(start, left, wide)
    const to = mix(start, right, wide)
    const seat = seats[this.person ?? this.content]
    const tall = smooth(.06, .22, burnt)
    const heat = .92 * (1 - smooth(.25, .85, burnt))
    const dark = smooth(.02, .4, burnt)
    const corner = out(.5, .9, burnt)
    show(this.shade, .5 * smooth(.6, .95, burnt) * smooth(0, 1, this.read.value))
    this.stage.style.visibility = this.motes.style.visibility = covered === 1 && wide === 1 ? 'hidden' : ''
    if (this.flame) {
      const state = {
        left: from, right: to, x: start, y: seat.y, k: Math.max(.8, k), heat, dark,
        tall: tall < 1 ? (60 + Math.max(seat.y, height - seat.y) * 1.7) * tall : 1e5,
        bite: mix(.16, this.layout.mode === 'tall' ? .5 : 1, smooth(0, .22, wide)),          // 竖窗两边窄，火咬浅一点，不碰单子
        move: 4 * wide * (1 - wide),
        corner: [burntCorner.width * .60 * corner, burntCorner.height * .60 * corner],
        still: this.burn.value === 1 && this.burn.still, calm: this.reducedMotion.matches,
      }
      const key = JSON.stringify(state) + width + height
      this.flame.canvas.style.opacity = smooth(0, .07, burnt).toFixed(3)
      if (key === this.burnt) return
      this.burnt = key
      this.flame.draw(state)
      return
    }
    const over = 64 * Math.max(.8, k) * smooth(.14, .22, burnt)             // 焦边弯弯曲曲，红底多露一点，藏在焦黑底下
    this.char.style.opacity = dark.toFixed(3)
    this.crack.style.clipPath = tall < 1 ? this.lens(start, seat.y, tall) : 'none'
    this.page.style.clipPath = `inset(0 ${(width - to - over).toFixed(1)}px 0 ${(from - over).toFixed(1)}px)`
    this.edges[0].style.transform = `translateX(${from.toFixed(1)}px)`
    this.edges[1].style.transform = `translateX(${to.toFixed(1)}px) rotate(180deg)`
    show(this.heat, heat)
    this.corner.style.transform = `translate(${((corner - 1) * 100).toFixed(2)}%, ${((1 - corner) * 100).toFixed(2)}%)`
  }

  /** 裂缝刚开时是一道两头尖的口子，从他那里往上下、往两边撑开；撑满就不用裁了 */
  lens(x, y, grown) {
    const { height } = this.layout
    const half = 26 + 1400 * grown ** 3
    const [top, bottom] = [y - (60 + y * 1.7) * grown, y + (60 + (height - y) * 1.7) * grown]
    const side = [[0, 0], [.16, .2], [.34, .5], [.7, .8], [1, 1], [.72, 1.22], [.38, 1.5], [.18, 1.8], [0, 2]]          // [多宽, 从上到下走到哪]
    const at = ([wide, down], way) => `${(x + way * wide * half).toFixed(1)}px ${(down < 1 ? mix(top, y, down) : mix(y, bottom, down - 1)).toFixed(1)}px`
    return `polygon(${[...side.map(p => at(p, 1)), ...side.toReversed().map(p => at(p, -1))].join()})`
  }

  applySheet(burnt) {
    const { part, sheet, paper } = this
    if (!burnt) this.stage.style.visibility = this.motes.style.visibility = ''
    sheet.style.visibility = burnt > .01 && part ? 'visible' : 'hidden'
    if (!burnt || !part) return
    const read = this.read.value * .5                              // 换人时：字从 0 到 .5 秒依次出
    const turning = this.read.value < 1
    const at = (begin, long, own) => Math.min(smooth(begin, begin + long, burnt), turning ? smooth(own, own + .16, read) : 1)
    const seat = this.layout.seats[this.content]
    const fly = smooth(.1, .72, burnt)
    const { portrait } = paper
    const scale = mix(seat.r * .98 / portrait.r, 1, fly)
    part.portrait.style.transform = `translate(${((seat.x - portrait.x) * (1 - fly)).toFixed(2)}px, ${((seat.y - portrait.y) * (1 - fly)).toFixed(2)}px) scale(${scale.toFixed(4)})`
    part.portrait.style.opacity = turning ? smooth(0, .3, read).toFixed(3) : 1
    // 谱线从左往右拉，右端的记号最后落下；名字先是红的，再变银白
    const line = smooth(.42, .76, burnt)
    part.staff.style.clipPath = `inset(-2px ${((1 - line) * 100).toFixed(2)}% -2px 0)`
    part.first.style.opacity = smooth(.42, .5, burnt).toFixed(3)
    part.last.style.opacity = smooth(.72, .8, burnt).toFixed(3)
    const named = at(.52, .16, 0)
    part.name.style.opacity = named.toFixed(3)
    part.name.style.setProperty('--cool', Math.min(smooth(.62, .82, burnt), turning ? smooth(.08, .3, read) : 1).toFixed(3))
    for (const line of part.why) line.style.opacity = at(.62, .16, .06).toFixed(3)
    part.rows.forEach((row, i) => {
      const late = Math.min(i, 13)                               // 一屏以外的不用再排，跟着最后一行一起出
      const seen = at(.62 + late * .024, .16, .08 + late * .018)
      row.style.opacity = seen.toFixed(3)
      row.style.transform = seen < 1 ? `translateY(${((1 - seen) * 8).toFixed(1)}px)` : ''
    })
  }
}
