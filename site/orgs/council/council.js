// 三族议会：正在开会的大殿 → 点一个人看他真实的关系 → 风雪盖过来，雪地里压着他家的徽记，旁边是他的档案。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js；大殿和雪怎么画在 scene.js；谁站在哪在 layout.js。
//
// 进殿（open）、开档案（filed）各是一个进度，画面只由它算出来：半路改主意就原路走回去。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { CRESTS } from './crests.js'
import { Dust } from './dust.js'
import { layoutFor } from './layout.js'
import { Scene } from './scene.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const ENTER = 1.3                      // 进殿几秒
const FILE = 1.1                       // 开档案几秒
const HEX = [0, 0, 100, 115.47]
// 太长的名字折成两行
const BREAKS = { 佩尔罗契家老家主: ['佩尔罗契家', '老家主'], '奥拉维尔·希瓦艾什': ['奥拉维尔·', '希瓦艾什'], '伊丽莎白·希瓦艾什': ['伊丽莎白·', '希瓦艾什'] }
const STAGGER = 12                     // 档案里头几行一行接一行地出，后面的跟着第 12 行

const BIOS = await loadBios('council')      // 每个人的介绍，见 docs/人物档案/做法.md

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
const chevron = (d, className) => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, class: className, 'aria-hidden': 'true' }, draw('path', { d }))
const back = () => chevron('M10 3 5 8l5 5', 'home')
const forward = () => chevron('M6 3l5 5-5 5', 'arrow')
const crestOf = key => {
  const { paths, at, scale } = CRESTS[key]
  return draw('g', { transform: `translate(${at}) scale(${scale})` }, ...paths.map(d => draw('path', { d })))
}
const img = name => new URL(`img/${name}.webp`, import.meta.url).href

export const mount = options => new View(options)

class View {
  /** root 空容器；data 是 site/data/orgs/council.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                // 档案里现在写的是谁
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.lastTime = 0
    this.paths = new Map()             // 谁 → 他的线怎么绕

    this.open = new Run(0, ENTER, .5)
    this.filed = new Run(0, FILE, .75)
    this.leaf = new Run(1, .22, .14)   // 档案里换人：字和头像先淡掉，换好再出来
    this.stamp = new Run(1, .36, .2)   // 换了家：旧家徽浮平，新的压下去
    this.titled = new Spring(1, 13)
    this.dim = new Spring(0, 11)
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.canvas = make('canvas', { className: 'scene' }),
      this.motes = make('canvas', { className: 'motes', ariaHidden: 'true' }),
      this.titles = make('div', { className: 'titles', ariaHidden: 'true' }),
      this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.scene = Scene.create(this.canvas, this.reducedMotion)
    this.dust = new Dust(this.motes)
    if (!this.scene) {                 // 没有显卡画布：大殿、雪地、家徽都是普通图片
      this.canvas.replaceWith(this.canvas = make('div', { className: 'scene plain' }, this.photo = make('img', { alt: '' }), this.snow = make('div', { className: 'snow' }, this.field = make('img', { alt: '' }), this.seal = make('img', { alt: '' }))))
    }
    this.putBack = make('a', { className: 'leave' }, back(), '回到大殿')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.title = new Map(Object.entries(data.sections).map(([key, section]) => {
      const element = make('p', { className: 'title' }, ...(key === 'temple' ? [] : [this.crest(key, section.ink)]), make('span', { textContent: section.name }))
      this.titles.append(element)
      return [key, element]
    }))
    // 谁先出来：高座最先，后排、前排依次，每排从中间往两边
    const middle = layoutFor(1440, 900).faces
    const order = [...data.people].sort((a, b) => this.rank(a, middle) - this.rank(b, middle)).map(p => p.name)
    this.face = new Map(data.people.map(person => {
      const name = make('span', {}, ...(BREAKS[person.name] ?? [person.name]).flatMap((part, i) => (i ? [make('br'), part] : [part])), make('em', {}, '档案', forward()))
      const hex = this.hex(person)
      const link = make('a', { className: `face${person.head ? ' head' : ''}`, draggable: false }, hex, name)
      hex.append(draw('path', { d: hexagon([-9, -10.4, 109, 125.87]), class: 'halo' }))
      this.faces.append(link)
      return [person.name, { link, hex, name, turn: order.indexOf(person.name), late: Boolean(person.late), here: new Spring(person.late ? 0 : 1, 13), pale: new Spring(0, 13), chosen: new Spring(0, 14) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [under, core, hit, end] = [draw('path', { class: 'under' }), draw('path', { class: 'core' }), draw('path', { class: 'hit' }), draw('circle', { class: 'end' })]
      button.append(draw('svg', { 'aria-hidden': 'true' }, under, core, end, hit))
      this.ties.append(button)
      return { ...tie, button, under, core, hit, end, start: tie.a, drawn: new Spring(0, 8), heat: new Spring(0, 16), hits: 0 }
    })
    this.listen()
  }

  rank(person, faces) {
    const { x, y } = faces[person.name]
    return (y > 560 ? 2000 : person.section === 'temple' ? 0 : 1000) + Math.abs(x - 720)
  }

  crest(key, ink) {
    const picture = draw('svg', { viewBox: '0 0 100 100', class: `crest ${key}`, 'aria-hidden': 'true' }, crestOf(key))
    picture.style.color = ink
    return picture
  }

  /** 六边形头像；没有官方头像的用自家的家徽牌（small 是名单里那种小的，木牌缩到那么小看不清，直接用平的家徽）；议会以外又没有头像的是一枚空的 */
  hex(person, small = false) {
    const outer = hexagon(HEX)
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (!person) return picture.append(draw('path', { d: outer, class: 'unknown' })), picture
    const id = `council-${Math.random().toString(36).slice(2, 9)}`
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'ground' }))
    if (person.face) picture.append(draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    else if (small) {
      const sign = draw('g', { transform: 'translate(13 20.7) scale(.74)', class: `sign ${person.section}` }, crestOf(person.section))
      sign.style.color = this.data.sections[person.section].ink
      picture.append(sign)
    } else {
      picture.append(draw('image', { href: img(`plaque-${person.section}`), x: 0, y: 0, width: 100, height: 115.47, class: 'plaque', 'clip-path': `url(#${id})` }))          // 木牌嵌珐琅，渲好的（art/orgs/council/plaque.py）
    }
    picture.append(draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    return picture
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    if (this.file && !before.file && this.filed.value === 0 && this.content === this.person && this.layout) this.fill(this.person, false)          // 合上以后再打开同一个人，也从头看
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.moveFocus()
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) this.open.set(1)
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
    const mine = person ? this.tiesOf(person) : []
    const near = new Set([person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.titled.to(person ? 0 : 1)
    this.dim.to(person ? 1 : 0)
    this.filed.to(file ? 1 : 0)
    for (const [name, face] of this.face) {
      face.here.to(face.late && !near.has(name) ? 0 : 1)
      face.pale.to(person && !near.has(name) ? 1 : 0)
      face.chosen.to(name === person && !file ? 1 : 0)
    }
    const paths = person && this.layout ? this.pathsOf(person) : null
    for (const tie of this.tie) {
      const on = !file && mine.includes(tie)
      if (on && tie.start !== person && tie.drawn.value < .02) tie.start = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? 10.5 - 3 * clamp01((paths?.get(tie).length ?? 0) / 900) : 17       // 近的先到
    }
    if (paths) this.takePaths(paths)
  }

  /** 每个人的线怎么绕，算过的记着；窗口变了重算 */
  pathsOf(person) {
    const known = this.paths.get(person)
    if (known) return known
    const { width, height, u } = this.layout
    const ties = this.tiesOf(person)
    const near = new Set(ties.flatMap(tie => [tie.a, tie.b]))
    const fixed = [this.boxOf(this.brand), this.boxOf(this.leave)].filter(Boolean)
    const done = []
    const paths = new Map()
    for (const tie of [...ties].sort((a, b) => a.strength - b.strength)) {
      const other = tie.a === person ? tie.b : tie.a
      const blocks = [...[...this.face].filter(([name, face]) => name !== person && name !== other && (near.has(name) || !face.late)).map(([name]) => ({ box: this.faceBox(name), cost: near.has(name) ? 3 : .35 })), ...fixed.map(box => ({ box, cost: 1 }))]
      const [from, to] = [person, other].map(name => [this.layout.faces[name].x, this.layout.faces[name].y])
      const ends = [this.faceBox(person, true), this.faceBox(other)]
      const { curve, hits } = route(from, to, { blocks, view: [24 * u, 24 * u, width - 24 * u, height - 24 * u], others: done, ends })
      done.push(curve)
      const length = Math.hypot(to[0] - from[0], to[1] - from[1]) / u
      let [start, stop] = [this.edge(curve, person, 'from'), this.edge(curve, other, 'to')]
      if ((stop - start) * length < 14) [start, stop] = [this.edge(curve, person, 'from', false), this.edge(curve, other, 'to', false)]      // 两个人上下挨着，让开名字就没地方画了
      paths.set(tie, { curve, hits, from: start, to: stop, length })
    }
    this.paths.set(person, paths)
    return paths
  }

  /** 线从六边形的边上出来；会穿过名字的，等过了名字再出来 */
  edge(curve, name, end, clear = true) {
    const { x, y, r } = this.layout.faces[name]
    const { u } = this.layout
    const from = end === 'from'
    let at = edgeOf(curve, [x, y, r + (from ? 12 : 7) * u], end)
    if (!clear) return at
    const [left, , right, bottom] = this.faceBox(name, from)
    for (let i = 0; i <= 60; i += 1) {
      const t = from ? i / 100 : 1 - i / 100
      const [px, py] = pointOn(curve, t)
      if (px > left - 5 && px < right + 5 && py > y + r * .8 && py < bottom + 5) at = from ? Math.max(at, t + .01) : Math.min(at, t - .01)
    }
    return at
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = [...this.face.keys()].find(name => !this.paths.has(name))
    if (!next || this.preparing) return
    this.preparing = true
    idle(() => {
      this.preparing = false
      if (!this.root.isConnected) return
      this.pathsOf(next)
      this.prepare()
    })
  }

  takePaths(paths) {
    for (const [tie, path] of paths) {
      const forward = tie.start === this.person
      Object.assign(tie, { hits: path.hits, curve: forward ? path.curve : [...path.curve].reverse(), from: forward ? path.from : 1 - path.to, to: forward ? path.to : 1 - path.from })
    }
  }

  /** 一个人占多大：六边形加名字。chosen 时名字后面多出“档案” */
  faceBox(name, chosen = false) {
    const { x, y, r } = this.layout.faces[name]
    const { u } = this.layout
    const face = this.face.get(name)
    const half = Math.max(r * .866 + (chosen ? 8 * u : 0), face.half + (chosen ? face.more : 0))
    return [x - half, y - r - (chosen ? 8 * u : 0), x + half, y + r + face.tall + (chosen ? 6 * u : 0)]
  }

  boxOf(element) {
    if (!element.offsetWidth) return null
    let [x, y] = [element.offsetLeft, element.offsetTop]
    if (element.offsetParent && element.offsetParent !== this.root) {
      x += element.offsetParent.offsetLeft
      y += element.offsetParent.offsetTop
    }
    return [x, y, x + element.offsetWidth, y + element.offsetHeight]
  }

  // ---------- 链接、读屏、焦点 ----------

  describe() {
    const { person, file } = this
    for (const [name, face] of this.face) {
      const chosen = name === person
      const there = !file && face.here.target === 1
      face.link.href = this.href({ person: name, file: chosen })
      face.link.tabIndex = there ? 0 : -1
      face.link.ariaHidden = String(!there)
      face.link.setAttribute('aria-label', `${name}，${this.data.sections[this.people.get(name).section].name}${chosen ? '，打开档案' : ''}`)
      face.link.classList.toggle('chosen', chosen && !file)
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    if (person) this.putBack.href = this.href({ person })
    this.root.classList.toggle('filing', file)
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他，什么都没选落在标题上 */
  moveFocus() {
    this.focusWanted = true
    this.settleFocus()
  }

  settleFocus() {
    if (!this.focusWanted) return
    if (this.file && (this.content !== this.person || this.filed.value < .5)) return        // 名字还没写上、还看不见
    this.focusWanted = false
    const held = document.activeElement
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    if (target === this.brand && held && this.faces.contains(held) && held.tabIndex === 0) return
    if (target !== held) target?.focus({ preventScroll: true })
  }

  focus() {
    this.moveFocus()
  }

  // ---------- 指到线 ----------

  listen() {
    const { root } = this
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    let near = null
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(this.aiming)
      this.aiming = setTimeout(() => this.heatUp(tie, point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(tieAt(event.target), [event.clientX, event.clientY]))
    root.addEventListener('pointerleave', () => aim(null))
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(this.aiming)
      this.heatUp(tieAt(event.target))
    })
    this.ties.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)          // 触屏没有悬停，点一下出字
    })
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  heatUp(tie, point) {
    if (this.file || tie?.drawn.target !== 1) tie = null
    this.hot = tie
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie, point)
    this.wake()
  }

  placeSay(tie, near) {
    const { say, layout } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.from, tie.to, (i + 1) / 26)))
    const lit = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const avoid = [
      ...[...this.face].filter(([, face]) => face.here.target).map(([name]) => ({ box: this.faceBox(name, name === this.person), cost: lit.has(name) ? 8 : 3 })),
      ...[this.boxOf(this.brand), this.boxOf(this.leave)].filter(Boolean).map(box => ({ box, cost: 6 })),
    ]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 档案 ----------

  /** same：现在写着的就是他，只是窗口变了要重排 */
  fill(name, same = this.content === name) {
    const { data, sheet, layout } = this
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('council', name, same)
    this.content = name
    const row = (other, label, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(other, true), make('b', { textContent: label }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), forward()))
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), other, tie, this.href({ person: other, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === name).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie.b, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const groups = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${name}的档案` }, ...(bio ? [storyOf(bio, data, BIOS._words)] : []), make('div', { className: 'rows' }, ...groups))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, chevron(side === 'down' ? 'M3 6l5 5 5-5' : 'M3 10l5-5 5 5', ''))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    // 点的是哪个名字就把哪个写在前面，全名（real）、已故写在下面一行；别的下落写在介绍后面
    const gone = me.fate === '已故'
    const known = [me.real, gone ? me.fate : ''].filter(Boolean).map(textContent => make('span', { textContent }))
    const who = make('div', { className: 'who' }, make('h2', { textContent: name, tabIndex: -1 }), ...(known.length ? [make('div', { className: 'known' }, ...known)] : []), make('p', { className: 'why', textContent: me.why }), ...(me.fate && !gone ? [make('p', { className: 'fate', textContent: me.fate })] : []))
    const scroll = make('div', { className: 'scroll' }, list, more('up'), more('down'))
    sheet.replaceChildren(who, scroll)
    const put = (element, box) => Object.entries(box).forEach(([side, value]) => { element.style[side] = `${value}px` })
    put(who, layout.who(me.face))
    const basics = factsOf(bio)
    if (basics) {                                                          // 基础档案写在名字底下；底下放不下（矮窗、手机）就挪到单子的最上面
      who.append(basics)
      if (who.offsetTop + who.offsetHeight > layout.floor) list.prepend(basics)
    }
    const fit = () => {
      put(scroll, layout.list(0, 0))
      put(scroll, layout.list(list.scrollHeight, who.offsetTop + who.offsetHeight))
      this.rows = [...list.querySelectorAll('.basics, .story > *, li, .unfold')].filter(line => !line.hidden)
    }
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const rest = foldRows({ rows: [...inside, ...beyond], read, groups, arrow: forward(), opened: () => { const { top } = read; fit(); list.scrollTop = top; mark(); this.apply() } })
    if (rest) list.append(rest)
    fit()
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    mark()
  }

  // ---------- 窗口 ----------

  resize(width, height, density) {
    this.layout = layoutFor(width, height)
    const { layout, root } = this
    root.style.setProperty('--u', layout.u)
    root.style.setProperty('--read', `${layout.read}px`)
    root.style.setProperty('--small', `${layout.small}px`)
    root.dataset.mode = layout.mode
    const sharp = layout.hall[2] * density > (layout.mode === 'wide' ? 2160 : 1332) * 1.15 ? '2x' : '1x'
    const { mode } = layout
    if (this.scene) {
      this.scene.resize(width, height, density)
      this.scene.use({ room: [`hall-${mode}-${sharp}`, `hall-${mode}-cold-${sharp}`, `hall-${mode}-live`].map(img), snow: img(`snow-${mode}-${sharp}`), crests: Object.fromEntries(Object.keys(CRESTS).map(key => [key, img(`crest-${mode}-${key}-${sharp}`)])) }, () => { this.apply(); this.wake() }, () => { this.bare = true; root.classList.add('bare'); this.wake() })
    } else {
      this.photo.src = img(`hall-${mode}-${sharp}`)
      this.field.src = img(`snow-${mode}-${sharp}`)
      for (const [picture, [left, top, w, h]] of [[this.photo, layout.hall], [this.field, layout.page], [this.seal, layout.seal]]) Object.assign(picture.style, { left: `${left}px`, top: `${top}px`, width: `${w}px`, height: `${h}px` })
    }
    this.dust.resize(width, height, density)
    this.dusted = null
    for (const [name, face] of this.face) {
      face.link.style.setProperty('--r', `${layout.faces[name].r}px`)
      const extra = face.name.querySelector('em')
      face.more = extra.offsetWidth / 2 + 3
      face.half = face.name.offsetWidth / 2
      face.tall = face.name.offsetHeight + 4
    }
    for (const [key, element] of this.title) {
      const { x, y, side } = layout.titles[key]
      element.dataset.side = side
      element.style.transform = `translate(${x}px, ${y}px) translate(${{ left: 0, middle: -50, right: -100 }[side]}%, -50%)`
    }
    this.paths.clear()
    if (this.content) this.fill(this.content)
    if (this.person) this.takePaths(this.pathsOf(this.person))
    this.prepare()
    if (this.hot) this.placeSay(this.hot)
    this.apply()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearTimeout(this.aiming)
    this.scene?.destroy()
    this.dust.destroy()
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.titled, this.dim, ...[...this.face.values()].flatMap(face => [face.here, face.pale, face.chosen]), ...this.tie.flatMap(tie => [tie.drawn, tie.heat])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.turnPage()
    let busy = false
    const waiting = this.scene && !this.scene.ready && !this.bare && this.open.target === 1        // 大殿的图还没取到：先停在一片雪白，别让字先出来
    for (const part of [...(waiting ? [] : [this.open]), this.filed, this.leaf, this.stamp, ...this.springs]) busy = part.step(seconds) || busy
    this.apply()
    this.settleFocus()
    busy ||= waiting || (this.file && this.content !== this.person)
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  /** 档案里换人：字先淡掉，换了家的家徽先浮平；都收好了再写新的 */
  turnPage() {
    if (!this.file || this.content === this.person) {
      this.leaf.to(1)
      this.stamp.to(1)
      return
    }
    const same = this.content && this.people.get(this.content).section === this.people.get(this.person).section
    if (this.filed.value > .04 && this.content) {
      this.leaf.to(0)
      this.stamp.to(same ? 1 : 0)
      if (this.leaf.value > 0 || (!same && this.stamp.value > 0)) return
    }
    this.fill(this.person)
    this.leaf.to(1)
    this.stamp.to(1)
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    this.filed.set(this.filed.target)
    if (this.file && this.content !== this.person && this.layout) this.fill(this.person)
    if (this.content === this.person || !this.file) {
      this.leaf.set(1)
      this.stamp.set(1)
    }
    this.apply()
    if (fade) for (const layer of [this.canvas, this.titles, this.ties, this.faces, this.sheet]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * ENTER                      // 换成秒，下面都按秒写
    const filed = this.filed.value
    const paged = this.leaf.value
    const writing = this.content && filed > 0 ? this.people.get(this.content) : null
    const gust = smooth(0, .27, filed)
    const settled = smooth(.31, .60, filed)
    const press = settle((filed - .33) / .40) * smooth(0, 1, this.stamp.value)
    const { layout } = this
    if (this.scene) this.scene.render({ open: smooth(0, .7, opened), dim: this.dim.value, gust, press, settled, crest: writing?.section, hall: layout.hall, page: layout.page, seal: layout.seal, unit: layout.u })
    else {
      this.photo.style.opacity = smooth(0, .7, opened)
      this.photo.style.filter = `brightness(${mix(1, .46, this.dim.value).toFixed(3)})`
      this.snow.style.opacity = gust
      if (writing) this.seal.src = img(`crest-${layout.mode}-${writing.section}-1x`)
      this.seal.style.opacity = press
    }
    this.float(smooth(.5, 1.3, opened) * (1 - gust) * mix(1, .30, this.dim.value))
    const there = smooth(.95, 1.25, opened)
    this.titles.style.opacity = there * this.titled.value * (1 - gust)
    this.brand.style.opacity = smooth(.5, .9, opened) * (1 - smooth(.02, .2, filed))
    this.nav.style.opacity = smooth(.8, 1.2, opened)
    for (const [name, face] of this.face) this.applyFace(name, face, opened, filed, writing, paged)
    for (const tie of this.tie) this.applyTie(tie, 1 - smooth(0, .14, filed))
    this.applySheet(filed, paged)
  }

  /** 光里的浮尘：多亮变了才告诉它一声 */
  float(glow) {
    const key = glow.toFixed(2)
    if (key === this.dusted) return
    this.dusted = key
    this.dust.light([{ ...this.layout.shaft, glow: Number(key) }], { u: this.layout.u, calm: this.reducedMotion.matches })
  }

  applyFace(name, face, opened, filed, writing, paged) {
    const { layout } = this
    const { x, y, r } = layout.faces[name]
    const start = .34 + face.turn * .030
    const mine = writing?.name === name
    const fly = mine ? smooth(.03, .56, filed) : 0
    const target = writing?.face ? layout.portrait : { x: layout.crest.x, y: layout.crest.y, r: layout.crest.size * .5 }
    const grow = mix(1, .94, face.pale.value)
    const scale = mix(grow, target.r / r, fly) * mix(1.10, 1, smooth(start, start + .26, opened))
    const seen = smooth(start, start + .16, opened) * face.here.value * mix(1, .30, face.pale.value * (1 - fly))
    const cover = mine ? (writing.face ? mix(1, paged, smooth(.5, .7, filed)) : 1 - smooth(.34, .56, filed)) : 1 - smooth(-.10, .05, x / layout.width - mix(1.3, -.3, smooth(0, .27, filed)))       // 没头像的人，六边形落到雪里变成家徽；别人被风雪从右往左盖掉
    const opacity = seen * cover
    face.link.style.transform = `translate(${mix(x, target.x, fly).toFixed(2)}px, ${mix(y, target.y, fly).toFixed(2)}px)`
    face.link.style.opacity = opacity.toFixed(3)
    face.link.style.visibility = opacity < .004 ? 'hidden' : ''
    face.link.style.zIndex = mine ? 3 : face.chosen.value > .5 ? 2 : ''
    face.hex.style.transform = `scale(${scale.toFixed(4)})`
    face.hex.style.setProperty('--inside', smooth(start + .10, start + .28, opened).toFixed(3))
    face.hex.style.setProperty('--lit', face.chosen.value.toFixed(3))
    face.name.style.opacity = (smooth(start + .14, start + .3, opened) * (1 - smooth(0, .16, fly))).toFixed(3)
  }

  applyTie(tie, shown) {
    if (tie.button.hidden) return
    if (tie.drawn.still && !tie.drawn.value) {
      tie.button.hidden = true
      return
    }
    if (!tie.curve) return
    const { u } = this.layout
    const reach = mix(tie.from, tie.to, tie.drawn.value)
    const d = piece(tie.curve, tie.from, reach)
    for (const path of [tie.under, tie.core, tie.hit]) path.setAttribute('d', d)
    const [x, y] = pointOn(tie.curve, reach)
    const strong = tie.strength === 1
    const hot = Math.max(0, tie.heat.value)
    const thick = Math.max(strong ? 2.8 : 1.4, (strong ? 3.4 : 1.6) * u) + hot * 1.8 * u
    tie.core.style.strokeWidth = thick
    tie.under.style.strokeWidth = thick + 2.4
    tie.end.setAttribute('cx', x)
    tie.end.setAttribute('cy', y)
    tie.end.setAttribute('r', (strong ? 4.6 : 3.2) * Math.max(.8, u) + hot * u)
    tie.button.style.opacity = (Math.min(1, tie.drawn.value * 8) * shown * mix(1, .42, Math.max(0, -tie.heat.value))).toFixed(3)
  }

  applySheet(filed, paged) {
    this.sheet.style.visibility = filed > .5 ? 'visible' : 'hidden'
    if (filed <= .5 || !this.content) return
    const [who, scroll] = this.sheet.children
    who.style.opacity = (smooth(.54, .74, filed) * paged).toFixed(3)
    this.rows.forEach((row, i) => {
      const t = smooth(0, .22, filed - .56 - Math.min(i, STAGGER) * .018)
      row.style.opacity = t === 1 ? '' : t.toFixed(3)
    })
    scroll.style.opacity = paged.toFixed(3)
    for (const button of scroll.querySelectorAll('.more')) button.style.scale = smooth(.8, 1, filed)
  }
}
