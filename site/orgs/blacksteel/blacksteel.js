// 黑钢国际：巴伦基地里的训练靶场。梁上吊着八块红边钢牌，一块一个人，红缆是他们之间全部的关系；再点一次，他的工牌从上面放下来。
// 三层怎么换、每样东西往哪走、键盘焦点在这里；摆在哪看 layout.js，缆看 cables.js，网点看 dots.js，标志看 logos.js。设计卡在 docs/次级势力/黑钢国际/设计卡.md

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { piece, pointOn } from '../../js/wires.js'
import { Cables } from './cables.js'
import { Dots } from './dots.js'
import { HALF, layoutOf, POINT } from './layout.js'
import { MARK, WORD } from './logos.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const FROM = '杰西卡'                   // 开场时红线从她往外长：八个人里线最多
const SEATS = ['香草', '芙兰卡', '雷蛇', '杏仁', '杰西卡', '克里夫', '卡尔（黑钢）', '寻澜']          // 牌子的图按 plan.json 里的次序编号
const FEW = 6                          // 关系不超过这么多行，工牌用松的一档

const img = name => new URL(`img/${name}`, import.meta.url).href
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
const logo = ({ viewBox, d }, name) => draw('svg', { viewBox: viewBox.join(' '), class: name, 'aria-hidden': 'true' }, draw('path', { d, 'fill-rule': 'evenodd' }))
const arrow = d => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d }))
const LEFT = 'M10 3 5 8l5 5'
const RIGHT = 'M6 4l4 4-4 4'
const HEX = hexagon([0, 0, 100, 115.47])
const INNER = hexagon([3, 3.46, 97, 112.01])

export const mount = options => new View(options)

class View {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.lastTime = 0
    this.open = new Run(0, 1.1, .45)   // 开场：全黑、亮灯、名字、红线
    this.filed = new Run(0, 1.1, .45)  // 工牌放下来
    this.spark = new Run(1, .46)       // 打开那一下的网点，走完就是 1
    this.keep = new Spring(1, 22)      // 网点没走完就反悔：往回缩
    this.slide = new Run(1, .30)       // 工牌里换人
    this.dim = new Spring(0, 11)       // 灯调暗
    this.tilt = new Spring(0, 7)       // 工牌朝鼠标那边偏一点：套子上的倒影、防伪贴的颜色跟着走
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const layer = (name, ...children) => make('div', { className: name, ariaHidden: 'true' }, ...children)
    root.append(
      this.room = layer('room', this.lit = make('img', { alt: '' }), this.low = make('img', { alt: '' }), make('i', { className: 'dust far' }), make('i', { className: 'dust near' })),
      this.rods = layer('rods'),
      this.girder = layer('girder'), this.bench = layer('bench'),
      this.wire = make('canvas', { className: 'cables', ariaHidden: 'true' }),
      this.ties = make('div', { className: 'bonds' }),
      this.plates = make('div', { className: 'plates' }),
      this.night = layer('night'),
      this.veil = layer('veil'),
      this.canvas = make('canvas', { className: 'dots', ariaHidden: 'true' }),
      this.desk = make('div', { className: 'desk' }, this.sheet = make('article', { className: 'hang file' })),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, arrow(LEFT), '收起工牌')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, arrow(LEFT), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.cables = new Cables(this.wire, img('end.webp'))
    this.cables.ready.then(() => { if (!this.gone) { this.drawnAs = ''; this.wake() } })
    this.plate = new Map(data.people.map(person => {
      const name = person.name
      const rod = make('div', { className: 'rod' })
      const link = make('a', { className: 'plate', draggable: false },
        make('span', { className: 'steel' }), this.hex(person, true),
        draw('svg', { viewBox: '0 0 100 115.47', class: 'over', 'aria-hidden': 'true' }, draw('image', { href: img('glass.webp'), x: 10.94, y: 12.63, width: 78.12, height: 90.21, class: 'glass' }), draw('path', { d: HEX, class: 'shade' }), draw('g', { class: 'ring' }, draw('path', { d: HEX, class: 'halo' }), draw('path', { d: HEX }))),
        make('span', { className: 'words' }, make('b', { textContent: person.short ?? name }), make('i', { textContent: person.under }), make('em', {}, '工牌', arrow(RIGHT))))
      this.rods.append(rod)
      this.plates.append(link)
      return [name, { name, link, rod, shade: link.querySelector('.shade'), ring: link.querySelector('.ring'), words: link.querySelector('.words'), more: link.querySelector('em'), pale: new Spring(0, 12), chosen: new Spring(0, 24) }]
    }))
    // 离她几步远：开场时近的线先长，名字也先出
    const steps = new Map([[FROM, 0]])
    for (const [name, step] of steps) for (const tie of data.ties) { const other = tie.a === name ? tie.b : tie.b === name ? tie.a : null; if (other && !steps.has(other)) steps.set(other, step + 1) }
    this.order = [...steps.keys(), ...[...this.plate.keys()].filter(name => !steps.has(name))]
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', tabIndex: -1 })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const hit = draw('path', { class: 'hit' })
      button.append(draw('svg', { 'aria-hidden': 'true' }, hit))
      this.ties.append(button)
      const step = Math.min(steps.get(tie.a) ?? 9, steps.get(tie.b) ?? 9)
      const forward = (steps.get(tie.a) ?? 9) <= (steps.get(tie.b) ?? 9)
      return { ...tie, button, hit, step: Math.min(2, step), forward, mine: false, shown: [0, 0], lit: new Spring(0, 9), pale: new Spring(0, 12), hot: new Spring(1, 18), aimed: new Spring(0, 18), hum: new Run(1, .95) }
    })
    this.dots = null
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    idle(() => this.prepare(), { timeout: 1500 })
    this.listen()
  }

  /** 网点那段要编译，费时：趁空做，不挡着进来。没做好就打开工牌，这一下省掉 */
  prepare() {
    if (this.gone || this.reducedMotion.matches) return
    try { this.dots = Dots.on(this.canvas) } catch (error) { console.warn('网点画不了，打开工牌时省掉', error) }
    if (this.size) this.dots?.resize(...this.size, this.sharp)
  }

  /** 六边形头像；没有官方头像的自己人用黑钢的徽记，外面的人用一枚空的六边形 */
  hex(person, big = false) {
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    const ours = this.people.has(person?.name)
    if (!person?.face && !ours) return picture.append(draw('path', { d: HEX, class: 'unknown' })), picture
    picture.append(draw('path', { d: HEX, class: 'edge' }), draw('path', { d: INNER, class: person.face ? 'bed' : 'ink' }))
    if (person.face) {
      const id = `bs-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: INNER })), draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    } else if (big) {
      const id = `bs-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: INNER })), draw('image', { href: img('face.webp'), x: 0, y: 0, width: 100, height: 115.47, 'clip-path': `url(#${id})` }))
    } else picture.append(draw('path', { d: MARK.d, class: 'sign', 'fill-rule': 'evenodd', transform: `translate(23 ${57.73 - 27 * MARK.viewBox[3] / MARK.viewBox[2]}) scale(${54 / MARK.viewBox[2]})` }))
    return picture
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    const still = instant || this.reducedMotion.matches
    if (this.file) this.fill(before.file && before.person !== this.person && !still)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    if (this.file && !before.file && !still) {
      if (this.filed.value < .05) this.spark.set(0)
      this.spark.to(1)
      this.keep.set(1)
    } else if (!this.file && !this.spark.still) this.keep.to(0)
    this.filed.to(this.file ? 1 : 0)
    this.dim.to(this.person ? 1 : 0)
    for (const [name, plate] of this.plate) {
      const chosen = name === this.person
      plate.pale.to(this.person && !near.has(name) ? 1 : 0)
      plate.chosen.to(chosen ? 1 : 0)
      plate.link.href = this.href({ person: name, file: chosen })          // 再点一次就是打开工牌
      plate.link.setAttribute('aria-label', `${name}，${this.people.get(name).under}${chosen ? '，打开工牌' : ''}`)
      plate.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const was = tie.mine
      tie.mine = mine.includes(tie)
      tie.lit.to(tie.mine ? 1 : 0)
      if (tie.mine && !was) {
        tie.towards = tie.a === this.person          // 从他那头亮过去
        if (!still) tie.hum.set(0).to(1)             // 绷紧，颤一下
      }
      tie.pale.to(this.person && !tie.mine ? 1 : 0)
      tie.hot.to(1)
      tie.aimed.to(0)
      tie.button.tabIndex = tie.mine && !this.file ? 0 : -1
      tie.button.classList.toggle('mine', tie.mine)
    }
    this.plates.inert = this.ties.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    if (this.person) this.putBack.href = this.href({ person: this.person })
    if (still) this.finish()
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  /** 不演，直接到头 */
  finish() {
    for (const part of [this.filed, this.slide, ...this.springs]) part.set(part.target)
    this.spark.set(1)
    this.keep.set(1)
    for (const tie of this.tie) tie.hum.set(1)
    this.dropGhost()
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

  focus() {
    this.waiting = this.file && !this.fileOn          // 工牌还没露出来，浏览器不给焦点：等它进画面再给
    if (this.waiting) return
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.plate.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  resize(width, height, sharp = 1) {
    this.size = [width, height]
    this.sharp = sharp
    this.layout = layoutOf(width, height, this.data.ties)
    const { tall, u, at, bonds } = this.layout
    const { root } = this
    root.style.setProperty('--u', u)
    root.classList.toggle('tall', tall)
    const kind = tall ? 'tall' : 'wide'
    const [left, top, wide, high] = this.layout.room
    const fits = tall ? [1300, 2000] : [2100, 3000, 4200]
    const fit = fits.find(w => w >= wide * sharp * .88) ?? fits.at(-1)
    for (const [picture, file] of [[this.lit, `room-${kind}-${fit}.webp`], [this.low, `room-${kind}-dim-${fit}.webp`]]) {
      if (!picture.src.endsWith(`/${file}`)) picture.src = img(file)
      Object.assign(picture.style, { left: `${left}px`, top: `${top}px`, width: `${wide}px`, height: `${high}px` })
    }
    this.cables.resize(width, height, sharp, u)
    ;[...this.plate].forEach(([who, { link, rod }]) => {
      const [x, y, s] = at.get(who)
      link.style.transform = `translate(${x}px, ${y}px)`
      link.style.setProperty('--s', `${s}px`)
      link.firstChild.style.backgroundImage = `url(${img(`plate-${kind}-${SEATS.indexOf(who)}.webp`)})`
      rod.style.transform = `translate(${x}px, 0)`
      rod.style.backgroundImage = `url(${img(`rod-${kind}-${SEATS.indexOf(who)}.webp`)})`
      rod.style.height = `${y - s * 1.30}px`
    })
    for (const tie of this.tie) {
      Object.assign(tie, bonds.get(`${tie.a}|${tie.b}`))
      const d = piece(tie.curve, tie.from, tie.to)
      tie.hit.setAttribute('d', d)
      tie.thick = (tie.strength === 1 ? Math.max(4.4, 5.4 * u) : Math.max(2.4, 2.9 * u))
    }
    this.drawnAs = ''                    // 尺寸变了，缆要重画
    this.dots?.resize(width, height, sharp)
    if (this.file || this.sheet.childElementCount) this.settleSheet()
    this.apply()
  }

  destroy() {
    this.gone = true
    cancelAnimationFrame(this.frame)
    clearTimeout(this.timer)
    this.dots?.destroy()
  }

  // ---------- 量 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 牌子连同底下两行字 */
  plateBox(name) {
    const [x, y, s] = this.layout.at.get(name)
    const { offsetWidth: w, offsetTop: top, offsetHeight: h } = this.plate.get(name).words
    return [Math.min(x - s * HALF, x - w / 2), y - s * POINT, Math.max(x + s * HALF, x + w / 2), y + top + h]
  }

  // ---------- 指到线 ----------

  listen() {
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, point, wait) => {
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.point(tieAt(target), point), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    for (const kind of ['focusin', 'focusout']) this.ties.addEventListener(kind, () => this.wake())
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.desk.addEventListener('pointermove', event => { if (event.pointerType !== 'touch' && !this.reducedMotion.matches) { this.tilt.to(event.clientX / innerWidth * 2 - 1); this.wake() } })
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))          // 触屏没有悬停，点一下出字
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    const other = [...this.plate.values()].find(({ link }) => link.contains(target))?.name
    return this.person && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  /** 选了人以后只能指他的线；还没选人时每一条都能指 */
  point(tie, near) {
    const on = tie && !this.file && this.open.target === 1 && (!this.person || tie.mine) ? tie : null
    for (const each of this.tie) each.button.classList.toggle('hot', each === on)
    for (const each of this.tie) { each.hot.to(!on || each === on ? 1 : 0); each.aimed.to(each === on ? 1 : 0) }
    this.wake()
    if (!on) return this.say.classList.remove('shown')
    const { say } = this
    const short = name => this.people.get(name).short ?? name
    say.firstChild.textContent = `${short(tie.a)}和${short(tie.b)}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.from, tie.to, (i + 1) / 26)))
    const box = e => [e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight]
    const avoid = [...[...this.plate.keys()].map(name => ({ box: this.plateBox(name), cost: 8 })), ...[this.brand, this.nav].map(e => ({ box: box(e), cost: 5 }))]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 工牌 ----------

  /** swap：工牌正开着、换成另一个人。旧的那张往右出去，新的从左边进来 */
  fill(swap) {
    const me = this.people.get(this.person)
    if (this.content === me.name && !swap) return
    if (swap) this.leaveGhost()
    this.content = me.name
    const row = (person, tie, href, nation) => {
      const link = make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
        this.hex(person), make('b', { textContent: person.short ?? person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), arrow(RIGHT))
      link.dataset.name = person.name
      return make('li', {}, link)
    }
    const byStrength = (a, b) => a.strength - b.strength
    const inside = this.tiesOf(me.name).sort(byStrength).map(tie => {
      const other = this.people.get(tie.a === me.name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === me.name).sort(byStrength).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const name = make('h2', { tabIndex: -1 }, make('span', { textContent: me.short ?? me.name }))
    name.setAttribute('aria-label', me.full)
    if (me.full !== me.name) name.append(make('small', { textContent: me.full }))
    const list = make('div', { className: 'list', tabIndex: -1 }, make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : []))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, arrow(side === 'down' ? 'M3 6l5 5 5-5' : 'M3 10l5-5 5 5'))
      button.addEventListener('click', () => list.scrollBy({ top: list.clientHeight * (side === 'down' ? .6 : -.6), behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const part = (name_, ...children) => make('div', { className: name_ }, ...children)
    const deco = (name_, ...children) => make('div', { className: name_, ariaHidden: 'true' }, ...children)
    this.list = list
    this.sheet.classList.toggle('few', inside.length + beyond.length <= FEW)
    this.sheet.classList.toggle('long', beyond.some(li => li.querySelector('b').textContent.length > 4))
    this.sheet.replaceChildren(
      deco('strap'), deco('webbing'),
      this.card = part('card', deco('bar', logo(WORD, 'word')),
        part('who', this.hex(me, true), part('text', name, make('p', { className: 'unit', textContent: me.unit }), make('p', { className: 'why', textContent: me.why }))),
        part('scroll', list, more('up'), more('down')), deco('foil'), deco('shade_')),
      deco('pouch'), deco('sheen'), deco('hole'), deco('clip'))
    // 自测和读屏找介绍都认 .who p 的第一句：把部门那行放成别的标签
    const unit = this.sheet.querySelector('.unit')
    unit.replaceWith(make('div', { className: 'unit', textContent: me.unit }))
    this.name = name
    this.rows = [this.sheet.querySelector('.hex'), ...this.sheet.querySelectorAll('.unit, .why, .list li, .more')]
    list.addEventListener('scroll', () => this.edges(), { passive: true })
    if (this.size) this.settleSheet()
  }

  edges() {
    const { list } = this
    list.parentElement.toggleAttribute('data-more-above', list.scrollTop > 2)
    list.parentElement.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
  }

  /** 牌子跟着内容长短变：量出多高，再定吊多低 */
  settleSheet() {
    const [, height] = this.size
    const { tall, u } = this.layout
    const m = tall ? 1 : Math.min(u, 1.2)
    const [head, tail] = [Math.round(84 * m), Math.round(130 * m)]
    this.sheet.style.setProperty('--m', m)
    this.sheet.style.setProperty('--most', `${height - head - tail}px`)
    this.sheet.style.setProperty('--top', '0px')
    const top = Math.max(head, Math.round((height - this.card.offsetHeight) * .3))
    this.sheet.style.setProperty('--top', `${top}px`)
    this.sheet.style.setProperty('--high', `${this.card.offsetHeight}px`)
    this.sheet.style.setProperty('--hang', `${height - top - this.card.offsetHeight + 100}px`)          // 黄带多长：刚好垂出窗口
    this.edges()
  }

  leaveGhost() {
    const from = this.slideX()
    this.dropGhost()
    const ghost = this.ghost = this.sheet.cloneNode(true)
    ghost.classList.remove('file')
    ghost.ariaHidden = 'true'
    ghost.inert = true
    ghost.from = from
    this.desk.append(ghost)
    const list = ghost.querySelector('.list')
    if (list) list.scrollTop = this.list.scrollTop
    this.slide.set(0).to(1)
  }

  dropGhost() {
    this.ghost?.remove()
    this.ghost = null
  }

  slideX() {
    return this.size ? -(this.size[0] * .5 + 420) * (1 - settle(clamp01((this.slide.value - .27) / .73))) : 0
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.dim, this.keep, this.tilt, ...[...this.plate.values()].flatMap(plate => [plate.pale, plate.chosen]), ...this.tie.flatMap(tie => [tie.lit, tie.pale, tie.hot, tie.aimed])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = [this.open, this.filed, this.spark, this.slide, ...this.tie.map(tie => tie.hum), ...this.springs].map(part => part.step(seconds)).some(Boolean)
    if (this.spark.still && this.keep.target === 0) this.keep.set(1)
    if (this.slide.still) this.dropGhost()
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  apply() {
    if (!this.size) return
    const open = this.open.value
    const filed = this.filed.value
    // 亮灯：先慢后快，整张一起亮，牌子和人跟着显出来（PV 1:16.28–1:16.78）
    const light = clamp01((open - .11) / .45) ** 1.7
    this.night.style.opacity = 1 - light
    this.night.style.visibility = light === 1 ? 'hidden' : 'visible'
    this.low.style.opacity = this.dim.value
    this.nav.style.opacity = smooth(.3, .6, open)
    this.brand.style.opacity = smooth(.4, .7, open) * (1 - smooth(.2, .45, filed))
    this.order.forEach((name, i) => {
      const { words, shade, ring, more, pale, chosen } = this.plate.get(name)
      const shown = smooth(.50 + i * .02, .68 + i * .02, open)
      words.style.clipPath = shown === 1 ? '' : `inset(${50 - shown * 50}% -40px)`
      words.style.opacity = shown * mix(1, .4, pale.value)
      shade.style.opacity = pale.value * .66
      ring.style.opacity = chosen.value
      more.style.opacity = chosen.value
    })
    this.applyTies(open)
    this.applyFile(filed)
  }

  /** 缆画在一张画布上：没选中的在下，亮着的在上。样子没变就不重画 */
  applyTies(open) {
    for (const tie of this.tie) {
      const grown = smooth(.54 + tie.step * .13, .74 + tie.step * .13, open)
      const lit = tie.lit.value > .004 ? tie.lit.value : 0
      tie.shown = tie.forward ? [tie.from, mix(tie.from, tie.to, grown)] : [mix(tie.to, tie.from, grown), tie.to]
      tie.shone = !lit ? [0, 0] : tie.towards ? [tie.from, mix(tie.from, tie.to, lit)] : [mix(tie.to, tie.from, lit), tie.to]
      tie.dark = Math.max(tie.pale.value, (1 - tie.hot.value) * .62)
    }
    const looks = this.tie.map(tie => [...tie.shown, ...tie.shone, tie.dark, tie.aimed.value, tie.hum.value, tie.button.matches(':focus-visible')].join()).join('|')
    if (looks === this.drawnAs) return
    this.drawnAs = looks
    this.cables.draw([...this.tie].sort((a, b) => a.lit.value - b.lit.value).map(tie => ({ curve: tie.curve, from: tie.from, to: tie.to, thick: tie.thick, shown: tie.shown, lit: tie.shone, pale: tie.dark, hot: tie.aimed.value, hum: tie.hum.value, focus: tie.button.matches(':focus-visible') })))
  }

  applyFile(filed) {
    const [, height] = this.size
    const on = filed > .398             // 前面那一段只有网点
    if (on !== this.fileOn) {
      this.fileOn = on
      this.desk.style.visibility = on ? 'visible' : 'hidden'
      if (on && this.waiting) this.focus()
    }
    this.veil.style.opacity = smooth(.08, .36, filed) * .6
    if (this.dots) this.dots.draw(this.spark.value, this.person ? this.layout.at.get(this.person) : [0, 0], this.keep.value)
    if (!on) return
    // 落下来，先快后慢，绕着夹子晃一下
    const down = settle((filed - .40) / .34)
    const w = clamp01((filed - .56) / .44)
    const swing = Math.sin(w * Math.PI * 2.3) * (1 - w) ** 2 * 1.9
    const far = -(height + 64)            // 黄带的末端先进来，工牌在后
    const x = this.slideX()
    this.sheet.style.transform = `translate(${x}px, ${mix(far, 0, down)}px) rotate(${swing}deg)`
    this.sheet.style.setProperty('--tilt', (this.tilt.value + swing * .8 + this.slideX() / 900).toFixed(3))
    if (this.ghost) this.ghost.style.transform = `translate(${mix(this.ghost.from, this.size[0] * .5 + 420, clamp01(this.slide.value / .73) ** 1.6)}px, ${mix(far, 0, down)}px)`
    const count = this.rows.length
    this.rows.forEach((row, i) => { row.style.opacity = smooth(.60 + i / count * .24, .72 + i / count * .24, filed) })
    const said = smooth(.80, .97, filed)
    this.name.style.clipPath = said === 1 ? '' : `inset(${50 - said * 50}% 0)`
  }
}
