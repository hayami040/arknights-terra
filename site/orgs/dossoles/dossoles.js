// 多索雷斯的界面：转播画面里那座白模城市 → 点一个人看他的关系 → 直播排行榜。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。城、路线、落点、海面板由 town.js 用显卡画，牌和字是网页里的。
// 画面以 docs/次级势力/多索雷斯/静帧/ 两张为准，方案在同一个文件夹的 打磨方案.md。
//
// 三层都由几个进度和弹簧推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { layoutFor, MORE, TAG } from './layout.js'
import { ANCHOR, WORD } from './marks.js'
import { SCENE } from './scene.js'
import { along, arc, GROWN, project, Town } from './town.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const PATIENCE = 2500                  // 城的图没到齐，开场最多等多久（毫秒，按真的时间算）
const IDLE = 1000 / 31                 // 停稳以后水、船、布角还在动，一秒画三十张就够
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.7                    // 每段多长，秒。照假日宣传片 0:26 到 0:46，见 官方样子解析.md
const LEAVING = .35
const FILING = 1.1
const GROW = .34                       // 一条线长出去
const LATER = .014                     // 一条比一条晚
const HOP = .12                        // 线到了，对方的牌弹一下
const BUILT = GROWN[0] + GROWN[1] + GROWN[2]          // 楼全长完是开场的第几秒
const WIDTH = { 1: .016, 2: .0085, 3: .0085 }          // 路线的半宽，城里的长度
const ENTRANCE = ['龙舌兰', '坎黛拉', '羽毛笔', '特克诺', '潘乔', '雷内尔', 'U-Official', '塔吉克', '何塞', '迪亚兹', '跃跃', '马特奥', '红毛']          // 开场从中间往外插
const PRINTS = ['slums', 'slums', 'slums', 'gallery', 'mayor', 'trade', 'oldtown', 'liner', 'launch', 'stand', 'parasol', 'parasol']          // 档案表底淡印的那栋楼，次序同 scene.js 里的 place
const NARROW = 560                     // 窗口窄于这么多，关系的概括另起一行
const BLACK = [.043, .043, .043]
const RED = [.851, .082, .184]
const PALE = [.639, .612, .565]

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
const glyph = ({ viewBox, d }, className) => draw('svg', { viewBox: viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('path', { d, 'fill-rule': 'evenodd' }))
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1.5 6 6l-4.5 4.5' }))
const box = element => { const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element; return [x, y, x + w, y + h] }

const BIOS = await loadBios('dossoles')

export const mount = options => new View(options)

class View {
  /** root 空容器；data 是 site/data/orgs/dossoles.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                // 排行榜上现在写的是谁
    this.hot = null                    // 指着哪条线
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.lastTime = 0
    this.time = 0                      // 水、船、布角走到第几秒
    this.calm = 0                      // 它们动得几成：停稳以后慢慢动起来
    this.breath = 0                    // 停稳以后水和船的那一轮。它转着不算还在动
    this.open = new Run(0, OPENING, LEAVING)
    this.gone = new Run(0, LEAVING, LEAVING)       // 退出去走到几成
    this.dusk = new Spring(0, 24)                  // 点一个人时整座城压暗几成
    this.filed = new Run(0, FILING, .6)            // 排行榜打开几成
    this.page = new Run(0, .34, .14)               // 榜上的字写好几成，换人时先收再写
    this.shift = new Spring(0, 18)                 // 换人时表的高低、长短不一样，从旧的样子走到新的
    this.stretch = new Spring(1, 18)
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const canvas = this.canvas = make('canvas', { className: 'town', ariaHidden: 'true' })
    this.still = make('img', { className: 'still', alt: '', draggable: false, hidden: true })
    root.append(
      this.still, canvas,
      this.pins = make('div', { className: 'pins' }), this.ties = make('div', { className: 'bonds' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, glyph(ANCHOR, 'emblem'), glyph(WORD, 'wordmark'), make('span', { className: 'spoken', textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.asked = performance.now()
    this.town = Town.create(canvas, () => { this.apply(); this.wake() })
    if (this.town) this.town.onLost = () => this.plain()
    else this.plain()
    this.seen = () => (document.hidden ? this.rest() : this.stir())
    document.addEventListener('visibilitychange', this.seen)
    this.putBack = make('a', { className: 'leave' }, back(), '收起档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.pin = new Map(data.people.map(person => [person.name, this.makePin(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.makeSheet()
    this.listen()
  }

  /** 没有显卡画布：放一张渲好的，路线改成网页里的线，别的照旧 */
  plain() {
    this.town = null
    this.canvas.hidden = true
    this.still.hidden = false
    this.root.dataset.plain = ''
    if (this.layout) { this.placeStill(); this.apply() }
  }

  placeStill() {
    const { mode, u, view } = this.layout
    const [w, h] = SCENE[mode].size
    this.still.src = new URL(`img/${mode}-still.webp`, import.meta.url).href
    Object.assign(this.still.style, { left: `${-view[0] * u}px`, top: `${-view[1] * u}px`, width: `${w * u}px`, height: `${h * u}px` })
  }

  /** 六边形头像。没有官方头像的用黑底锚；这群人以外又没有头像的，空的六边形 */
  hex(person, className = 'hex') {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' })
    if (person?.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'back' }),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }),
        draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    } else if (person) {
      const [x, y, w, h] = ANCHOR.viewBox
      const scale = 75 / w
      picture.classList.add('anchor')
      picture.append(draw('path', { d: outer, class: 'ink' }), draw('path', { d: hexagon([4.4, 5.1, 95.6, 110.4]), class: 'rim' }),
        draw('path', { d: ANCHOR.d, 'fill-rule': 'evenodd', class: 'sign', transform: `translate(${50 - (x + w / 2) * scale} ${57.7 - (y + h / 2) * scale}) scale(${scale})` }))
    } else picture.append(draw('path', { d: hexagon([4, 4.6, 96, 110.9]), class: 'unknown' }))
    return picture
  }

  /** 一枚牌有三层皮：平时的黑牌、选中的红牌、没关系时的白模样子。换样子只换透明度，不重画 */
  makePin(person) {
    const label = (open = false) => make('span', { className: 'tag' }, make('b', { textContent: person.name }), ...(open ? [make('em', {}, make('u', { textContent: '档案' }), arrow())] : []))
    const skin = (kind, ...inside) => { const tail = draw('path', { class: 'tail' }); return { tail, root: make('span', { className: `skin ${kind}`, ariaHidden: 'true' }, draw('svg', { class: 'foot' }, tail), ...inside), inside } }
    const live = skin('live', this.hex(person), label())
    const pale = skin('pale', this.hex(person), label())
    const red = skin('red', label(true))
    const ring = make('span', { className: 'ring' })              // 键盘焦点的框
    const body = make('span', { className: 'body' }, live.root, red.root, pale.root, ring)
    const link = make('a', { className: 'pin', draggable: false }, body)
    this.pins.append(link)
    return { person, link, body, ring, skins: [live, red, pale], live, red, faded: pale, pictures: [live.inside[0], pale.inside[0]], tags: [live.inside[1], pale.inside[1], red.inside[0]], pale: new Spring(0, 24), chosen: new Spring(0, 24), hop: new Run(0, HOP, .001), late: .92 + ENTRANCE.indexOf(person.name) * .034 }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [road, core, hit] = ['road', 'core', 'hit'].map(name => draw('path', { class: name }))
    button.append(draw('svg', { 'aria-hidden': 'true' }, road, core, hit))
    this.ties.append(button)
    // bend、lift：从 a 走到 b，往旁边弯多少、抬多高。两个人点开时弯法不一样，换人时从旧的走到新的
    return { ...tie, button, road, core, hit, drawn: new Run(0, GROW, .12), heat: new Spring(0, 20), from: tie.a, bend: new Spring(0, 14), lift: new Spring(0, 14), line: [], hits: 0 }
  }

  makeSheet() {
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region' })
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    this.list = list
    this.seas = [make('div', { className: 'sea left' }), make('div', { className: 'sea right' })]          // 平时海面板由 town.js 画，这两块只在没有显卡画布时用
    this.logo = make('div', { className: 'logo', ariaHidden: 'true' })
    this.print = make('div', { className: 'print', ariaHidden: 'true' })
    this.who = make('div', { className: 'who' })
    this.trail = make('span', { className: 'trail', ariaHidden: 'true' })
    this.name = make('h2', { tabIndex: -1 })
    this.real = make('span', { className: 'real' })
    this.title = make('div', { className: 'title' }, this.name, this.real)
    this.bar = make('div', { className: 'bar' }, this.trail, this.title)
    this.board = make('div', { className: 'board' }, this.print, list, more('up'), more('down'))
    this.shade = make('div', { className: 'shade' })
    this.portrait = make('div', { className: 'portrait', ariaHidden: 'true' })
    this.sheet.append(...this.seas, this.logo, this.who, this.portrait, this.shade, this.bar, this.board)
    this.mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
      list.toggleAttribute('data-story', (list.querySelector(':scope > h3')?.offsetTop ?? 0) - list.scrollTop > 40)          // 黑表头还没贴到顶：上沿靠淡出收住
    }
    list.addEventListener('scroll', () => { if (this.read) this.read.top = list.scrollTop; this.mark() }, { passive: true })
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) {
      this.focusWanted = this.file ? 'file' : this.person ?? 'top'
      this.settleFocus()
    }
  }

  enter(instant = false) {
    this.gone.to(0)
    this.asked = performance.now()
    this.open.to(1)
    if (instant || this.reducedMotion.matches) { this.open.set(1); this.gone.set(0) }
    this.apply()
    this.wake()
  }

  /** 三层都直接走：牌先淡掉，楼沉回地里，颜料照刷的次序倒着收，露出布 */
  exit() {
    if (!this.reducedMotion.matches) this.gone.to(1)              // 减少动态效果时外壳整层淡掉就够了
    this.heatUp(null)
    this.wake()
  }

  focus() {
    this.focusWanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    this.ended = true
    this.rest()
    clearTimeout(this.timer)
    document.removeEventListener('visibilitychange', this.seen)
    this.town?.destroy()
    this.root.replaceChildren()
  }

  // ---------- 换到哪个画面 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  retarget() {
    const { person, file } = this
    const mine = person ? this.tiesOf(person) : []
    const near = new Set([person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.dusk.to(person ? 1 : 0)
    this.filed.to(file ? 1 : 0)
    for (const [name, pin] of this.pin) {
      pin.pale.to(person && !near.has(name) ? 1 : 0)
      pin.chosen.to(name === person ? 1 : 0)
    }
    for (const tie of this.tie) {
      const on = !file && mine.includes(tie)
      if (on && tie.drawn.target !== 1) {
        if (tie.drawn.value <= 0) {
          tie.from = person
          tie.drawn.set(-(LATER * mine.indexOf(tie) + .06) / GROW)          // 从负数走到 0 就是等着
        }
        tie.drawn.to(1)
      } else if (!on && tie.drawn.target !== 0) {
        if (tie.drawn.value < 0) tie.drawn.set(0)
        tie.drawn.to(0)
      }
    }
    if (person && !file) this.routeTies(person)
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const part of this.parts) if (part !== this.open && part !== this.gone && part !== this.page) part.set(part.target)
    for (const pin of this.pin.values()) pin.hop.set(0)
    if (this.file) {
      if (this.content !== this.person) this.fill(this.person)
      this.page.set(1)
    } else this.page.set(0)
    if (fade) for (const layer of [this.canvas, this.still, this.pins, this.ties, this.sheet]) layer.animate([{ opacity: .2 }, { opacity: 1 }], { duration: 150, easing: 'ease-out' })
  }

  // ---------- 链接、读屏、焦点 ----------

  describe() {
    const { person, file } = this
    for (const [name, pin] of this.pin) {
      const chosen = name === person
      pin.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开档案
      pin.link.setAttribute('aria-label', `${name}，${this.data.sections[pin.person.section].name}${chosen ? '，打开档案' : ''}`)
      pin.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      if (tie.drawn.target) tie.button.hidden = false
      tie.button.tabIndex = tie.drawn.target ? 0 : -1
    }
    this.pins.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    this.putBack.href = this.href({ person })
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他，什么都没选落在标题上 */
  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    if (wanted === 'file') {
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return          // 还藏着的东西浏览器不给焦点，等它露出来，见 applySheet()
      this.focusWanted = null
      return this.name.focus({ preventScroll: true })
    }
    this.focusWanted = null
    const target = wanted === 'top' ? this.brand : this.pin.get(wanted).link
    if (wanted === 'top') {
      const held = document.activeElement
      if (held && this.pins.contains(held)) return
    }
    target.focus({ preventScroll: true })
  }

  // ---------- 线 ----------

  /** 一枚牌占的两块：名牌、头像。wide 时名牌往一边加宽，露出“档案” */
  pinBoxes(name, wide = name === this.person && !this.file) {
    const { x, y, lean: [dx, dy], grow, r, wide: w } = this.layout.spots[name]
    const { u } = this.layout
    const [middle, bottom] = [x + dx, y + dy]
    const top = bottom - TAG * u
    const more = wide ? MORE * u : 0
    return [[middle - w / 2 - (grow < 0 ? more : 0), top, middle + w / 2 + (grow > 0 ? more : 0), bottom], [middle - r * .87, top - r * 1.76, middle + r * .87, top]]
  }

  pinBox(name, wide) {
    const [a, b] = this.pinBoxes(name, wide)
    return [Math.min(a[0], b[0]), b[1], Math.max(a[2], b[2]), a[3]]
  }

  /** 这个人的线各怎么弯：排位脚本早就排好了，这里只照着走 */
  routeTies(person) {
    const roads = SCENE[this.layout.mode].roads[person]
    for (const tie of this.tiesOf(person)) {
      const [bend, lift] = roads[tie.a === person ? tie.b : tie.a]
      const fresh = tie.drawn.value <= 0
      for (const [spring, value] of [[tie.bend, tie.a === person ? bend : -bend], [tie.lift, lift]]) fresh ? spring.set(value) : spring.to(value)
      tie.line = this.lineOf(tie, tie.bend.target, tie.lift.target)
      const d = tie.line.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join('')
      for (const path of [tie.hit, tie.road, tie.core]) path.setAttribute('d', d)
      tie.hits = [...this.pin.keys()].filter(name => name !== tie.a && name !== tie.b && this.pinBoxes(name).some(box => tie.line.some(([x, y]) => x > box[0] && x < box[2] && y > box[1] && y < box[3]))).length
    }
  }

  /** 一条线在页面上经过的点 */
  lineOf({ a, b }, bend, lift) {
    const { layout } = this
    const curve = arc(layout.spots[a].foot, layout.spots[b].foot, bend, lift)
    return Array.from({ length: 49 }, (_, i) => layout.toPage(project(layout.mode, along(curve, i / 48))))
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
    this.ties.addEventListener('click', event => {                        // 触屏没有悬停，点一下出字
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)
    })
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.pin.values()].find(pin => pin.link.contains(target))?.person.name
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file || (tie && !tie.drawn.target)) tie = null
    this.hot = tie ?? null
    for (const other of this.tie) other.heat.to(tie && other !== tie ? 1 : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie, point)
    this.wake()
  }

  placeSay(tie, point) {
    const { layout, say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const few = (line, n) => Array.from({ length: n }, (_, i) => line[Math.round((i + 1) / (n + 1) * (line.length - 1))])
    const near = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const pad = (b, by) => [b[0] - by, b[1] - by, b[2] + by, b[3] + by]
    const dot = 12 * layout.u
    const avoid = [
      ...[...this.pin.keys()].flatMap(name => [...this.pinBoxes(name).map(b => ({ box: pad(b, 4), cost: near.has(name) ? 8 : 6 })), { box: pad([layout.spots[name].x, layout.spots[name].y, layout.spots[name].x, layout.spots[name].y], dot), cost: 6 }]),
      ...this.tie.filter(other => other !== tie && other.drawn.target).flatMap(other => few(other.line, 40).map(([x, y]) => ({ box: [x - 6, y - 6, x + 6, y + 6], cost: .09 }))),
      ...few(tie.line, 40).map(([x, y]) => ({ box: [x - 5, y - 5, x + 5, y + 5], cost: .05 })),
      ...[this.brand, this.nav].map(element => ({ box: box(element), cost: 6 })),
      ...layout.words.map(b => ({ box: b, cost: 1.5 })),
    ]
    const { left, top } = placeCaption({ points: few(tie.line, 25), avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [12, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 排行榜上写什么 ----------

  fill(name) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = this.read = readingOf('dossoles', name, this.content === name)
    this.content = name
    this.turning = this.filed.value > .9                          // 榜开着时换人，名条后面才拖色条
    const row = (other, label, tie, href, nation) => make('li', { className: tie.strength === 1 ? 'strong' : '' }, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(other), make('b', { textContent: label }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), arrow()))
    const inside = this.tiesOf(name).map(tie => { const other = this.people.get(tie.a === name ? tie.b : tie.a); return row(other, other.name, tie, this.href({ person: other.name, file: true })) })
    const beyond = this.data.outside.filter(tie => tie.a === name).map(tie => row(tie.face ? { name: tie.b, face: true } : null, tie.b, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const groups = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const story = bio ? storyOf(bio, this.data, BIOS._words) : null
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: () => { this.rows = [...this.rows.filter(row => row.isConnected && row.localName !== 'li'), ...this.list.querySelectorAll('li')]; this.sizeSheet(true); this.apply() } })
    this.facts = factsOf(bio)
    this.list.replaceChildren(...(story ? [story] : []), make('h3', { textContent: this.data.name }), groups[0], ...(beyond.length ? [make('h3', { textContent: '其他地方' }), groups[1]] : []), ...(rest ? [rest] : []))
    this.list.ariaLabel = `${name}的档案`
    this.rows = [...(this.facts ? [this.facts] : []), ...(story?.children ?? []), ...this.list.querySelectorAll(':scope > h3, li:not([hidden])'), ...(rest ? [rest] : [])]
    this.name.textContent = name                                  // 点的那个名字在前、大，真名跟在后面
    this.real.textContent = me.real ?? ''
    this.who.replaceChildren(...(me.role ? [make('em', { textContent: me.role })] : []), make('p', { textContent: me.why }))
    this.portrait.replaceChildren(this.hex(me, 'hex large'))
    this.print.style.setProperty('--print', `url(${new URL(`img/print-${PRINTS[SCENE.wide.people[name].place]}.webp`, import.meta.url).href})`)
    this.sizeSheet()
    this.list.scrollTop = read.top
    this.mark()
  }

  /** 表多高、摆在哪：介绍加关系有多长就多高，一屏放不下的在表里滚。数都是设计稿像素，最后乘 u */
  sizeSheet(resized = false) {
    const { layout, sheet } = this
    const { u, width, height, mode, spare } = layout
    const wide = mode === 'wide'
    const [w, h] = [width / u, height / u]
    const left = wide ? 404 + Math.max(0, spare) * .2 : 32
    const board = wide ? 800 + Math.max(0, spare) * .4 : w - 64
    sheet.toggleAttribute('data-narrow', width < NARROW)
    if (this.facts) wide ? this.who.append(this.facts) : this.list.prepend(this.facts)          // 竖窗里介绍那块黑牌放不下基础档案，挪到正文前面
    // 正文一行最多 38 个字，取整数个
    const text = Math.max(16, Math.round(16 * u))
    const pad = Math.max(12, (wide ? 32 : 24) * u)
    for (const [key, value] of Object.entries({ '--text': `${text}px`, '--pad': `${pad}px`, '--column': `${Math.min(38, Math.floor((board * u - pad * 2) / text)) * text}px`, '--left': `${left * u}px`, '--board': `${board * u}px`, '--tall': '0px' })) sheet.style.setProperty(key, value)
    const least = wide ? 72 : Math.max(356, 132 + this.who.offsetHeight / u + 64)
    const room = h - least - (wide ? 36 : 96)
    this.list.removeAttribute('data-tight')
    const over = this.list.scrollHeight - room * u
    this.list.toggleAttribute('data-tight', over > 0 && over < 32)
    const full = Math.min(this.list.scrollHeight / u, room)
    const top = wide ? Math.max(least, (h - Math.max(full + 52, 404)) / 2 + 52) : least
    const was = this.board.was
    const now = { top: top * u, tall: full * u }
    this.board.was = now
    if (was && this.turning && !resized) { this.shift.value += was.top - now.top; this.stretch.value *= was.tall / now.tall; this.shift.to(0); this.stretch.to(1) } else { this.shift.set(0); this.stretch.set(1) }
    for (const [key, value] of Object.entries({ '--top': `${top * u}px`, '--tall': `${full * u}px` })) sheet.style.setProperty(key, value)
    // 两块海面板：高低固定，换人时不跳；右边那块露在表外面的地方正中放锚
    this.band = wide ? { top: h * .125, bottom: h - 116, left: left + 96, right: left + board * .58 } : { top: 92, bottom: h - 128, left: w * .40, right: w * .60 }
    const [free, seat] = wide ? [w - left - board, [left + board + (w - left - board) / 2, h / 2]] : [this.band.bottom - top - full, [w * .80, (top + full + this.band.bottom) / 2]]
    const size = wide ? Math.min(176, free - 72) : 170
    this.logo.hidden = free < (wide ? 150 : 210)
    Object.assign(this.logo.style, { width: `${size * u}px`, height: `${size * .921 * u}px`, left: `${(seat[0] - size / 2) * u}px`, top: `${(seat[1] - size * .46) * u}px` })
    if (!this.town) this.seas.forEach((sea, i) => Object.assign(sea.style, { top: `${this.band.top * u}px`, height: `${(this.band.bottom - this.band.top) * u}px`, width: `${(i ? w - this.band.right : this.band.left) * u}px` }))
    const r = (wide ? 112 : 96) * u
    const face = Math.max(top + 60, 214)                         // 头像和表头对齐，但不顶到左上角的标题
    sheet.style.setProperty('--face', `${face * u}px`)
    sheet.style.setProperty('--first', `${Math.min(full, 420) * u}px`)          // 淡印只印在上半截
    this.seat = wide ? { x: 210 * u + spare * .1 * u, y: face * u, r } : { x: 140 * u, y: 206 * u, r }
    Object.assign(this.portrait.style, { width: `${r * 1.732}px`, height: `${r * 2}px` })
    this.mark()
  }

  // ---------- 窗口 ----------

  resize(width, height, density = devicePixelRatio) {
    this.layout = layoutFor(width, height)
    const { layout, root } = this
    const { u } = layout
    root.style.setProperty('--u', u)
    root.dataset.mode = layout.mode
    this.town?.resize(width, height, density, layout)
    if (!this.town) this.placeStill()
    for (const [name, pin] of this.pin) {
      const { x, y, lean: [dx, dy], side, grow, r, wide } = layout.spots[name]
      const more = MORE * u
      const [bottom, left] = [dy, dx - wide / 2]
      const top = bottom - TAG * u
      Object.assign(pin, { wide, more, left, right: grow > 0 })
      pin.link.style.transform = `translate(${x}px, ${y}px)`
      // 尖角：从名牌伸到落点。牌在旁边的从侧面伸，在上面的从底边伸
      const root_ = Math.max(left + 14 * u, Math.min(left + wide - 14 * u, dx * .55))
      const tail = side ? `M${dx < 0 ? left + wide - 1 : left + 1} ${top + 8 * u}V${top + 25 * u}L0 0Z` : `M${root_ - 8 * u} ${bottom - 1}H${root_ + 8 * u}L0 0Z`
      for (const skin of pin.skins) skin.tail.setAttribute('d', tail)
      for (const picture of pin.pictures) Object.assign(picture.style, { width: `${r * 1.732}px`, height: `${r * 2}px`, left: `${dx - r * .866}px`, top: `${top - r * 1.76}px` })
      for (const tag of pin.tags) Object.assign(tag.style, { left: `${left}px`, top: `${top}px`, width: `${wide}px`, height: `${TAG * u}px` })
      const open = pin.tags[2]
      Object.assign(open.style, { width: `${wide + more}px`, left: `${left - (pin.right ? 0 : more)}px` })
      open.firstChild.style.width = `${wide}px`
      Object.assign(pin.ring.style, { top: `${top}px`, height: `${TAG * u}px` })
    }
    if (this.content) this.sizeSheet(true)
    if (this.person) this.routeTies(this.person)
    for (const tie of this.tie) for (const spring of [tie.bend, tie.lift]) spring.set(spring.target)
    if (this.hot) this.placeSay(this.hot)
    this.apply()
    this.wake()
  }

  // ---------- 每一帧 ----------

  get parts() {
    return [this.open, this.gone, this.dusk, this.filed, this.page, this.shift, this.stretch, ...[...this.pin.values()].flatMap(p => [p.pale, p.chosen, p.hop]), ...this.tie.flatMap(t => [t.drawn, t.heat, t.bend, t.lift])]
  }

  wake() {
    this.rest()
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.turnPage()
    // 图齐了才开场：直接打开、刷新的时候，不对着一块空布把开场演完
    const waiting = Boolean(this.town && !this.town.loaded && this.open.target && performance.now() - this.asked < PATIENCE)
    let busy = waiting
    for (const part of this.parts) if (!(waiting && part === this.open)) busy = part.step(seconds) || busy
    if (this.gone.value === 1 && this.gone.still) this.open.set(1)
    this.flow(seconds)
    this.apply()
    busy ||= this.waiting || this.parts.some(part => !part.still)
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.stir()
  }

  /** 水、船、布角往前走一点。开场演完才慢慢动起来，动起来以后就不停下再起 */
  flow(seconds) {
    if (this.reducedMotion.matches || this.open.value < 1) return
    this.calm = Math.min(1, this.calm + seconds / 1.6)
    this.time += seconds * smooth(0, 1, this.calm)
  }

  /** 停稳以后，水、船、布角接着动。窗口看不见时停下 */
  stir() {
    if (this.breath || this.frame || this.ended || document.hidden || this.reducedMotion.matches || !this.town?.loaded || this.open.value < 1 || this.gone.value) return
    let last = 0
    const beat = now => {
      this.breath = requestAnimationFrame(beat)
      if (last && now - last < IDLE - 3) return
      this.flow(last ? Math.min(.1, (now - last) / 1000) : 0)
      last = now
      this.applyTown()
    }
    this.breath = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.breath)
    this.breath = 0
  }

  /** 榜上换人：旧的字先收，写好新的，再一行行升上来 */
  turnPage() {
    const wanted = this.file ? this.person : null
    if (wanted && this.content !== wanted && this.page.value === 0) this.fill(wanted)
    const right = wanted && this.content === wanted
    this.page.to(right && this.filed.value > .4 ? 1 : wanted && !right ? 0 : this.filed.value > .05 ? this.page.target : 0)
    this.waiting = Boolean(wanted) && this.page.target === 0
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING                      // 换成秒，下面都按秒写
    const filed = this.filed.value * FILING
    const gone = this.gone.value * LEAVING
    const here = 1 - smooth(0, .13, gone)                         // 上面的东西还在几成
    const graph = here * (1 - smooth(0, .18, filed))
    this.brand.style.opacity = this.nav.style.opacity = smooth(1.35, OPENING, opened) * here
    for (const [name, pin] of this.pin) this.applyPin(name, pin, opened, graph, filed)
    for (const tie of this.tie) this.applyTie(tie, graph)
    this.applyTown()
    this.applySheet(filed, here, gone)
  }

  /** 显卡画的那一层：布、颜料、城、路线、落点、海面板 */
  applyTown() {
    const { layout, town, band } = this
    if (!layout) return
    const opened = this.open.value * OPENING
    const filed = this.filed.value * FILING
    const gone = this.gone.value * LEAVING
    const wet = clamp01(settle((opened - .04) / .74)) * (1 - smooth(.10, LEAVING, gone))
    const dusk = clamp01(this.dusk.value)
    if (!town) {
      this.still.style.opacity = wet
      this.still.style.filter = dusk ? `brightness(${1 - dusk * .12})` : ''
      return
    }
    // 楼：开场一栋栋长，退出去、打开档案时沉回地里
    const clock = Math.min(opened >= BUILT ? Infinity : opened, filed > 0 ? BUILT * (1 - smooth(0, .26, filed)) : Infinity, gone > 0 ? BUILT * (1 - smooth(0, .20, gone)) : Infinity)
    const words = smooth(.9, 1.2, opened) * (1 - smooth(0, .14, filed)) * (1 - smooth(0, .12, gone))
    const slide = settle((filed - .16) / .32)
    const [w, away] = [layout.view[2], (1 - slide) + smooth(0, .15, gone)]
    const on = Array(12).fill(0)
    const rings = []
    for (const [name, pin] of this.pin) {
      const { place, foot } = SCENE[layout.mode].people[name]
      const [pale, chosen] = [clamp01(pin.pale.value), clamp01(pin.chosen.value)]
      on[place] = Math.max(on[place], 1 - pale)
      const come = clamp01((opened - pin.late) / .18)
      const reached = Math.max(chosen, pin.reached ?? 0)
      const ink = [0, 1, 2].map(i => mix(mix(BLACK[i], RED[i], reached), PALE[i], pale))
      if (come > 0) rings.push({ foot, size: (come < 1 ? 1 + 2.2 * (come - 1) ** 3 + 1.2 * (come - 1) ** 2 : 1) * mix(1, 1.12, chosen), ink, dot: mix(.0088, .0125, reached) })
    }
    on[2] = 1 - dusk                                              // 社区三栋楼是一处，没选人时一起蓝；选了人只亮他那栋
    const roads = this.tie.filter(tie => tie.drawn.value > .004).sort((a, b) => b.strength - a.strength).map(tie => {
      const t = settle(tie.drawn.value)
      // 从现在看着的这个人出发往对方长；收回时缩回旧的那个人
      const out = tie.from === (this.person ?? tie.from) || !tie.drawn.target ? tie.from : tie.from === tie.a ? tie.b : tie.a
      return { arc: arc(layout.spots[tie.a].foot, layout.spots[tie.b].foot, tie.bend.value, tie.lift.value), wide: WIDTH[tie.strength], span: out === tie.a ? [0, t] : [1 - t, 1], pale: clamp01(tie.heat.value) }
    })
    town.draw({
      wet, clock, words, dusk, on, rings, roads: words > .004 ? roads : [], flood: smooth(.06, .50, filed), time: this.time, stir: smooth(0, 1, this.calm),
      panels: band && slide > 0 && away < 1 ? [band.left - band.left * away, band.right + (w - band.right) * away, band.top, band.bottom] : [-1, 1e5, 1, 0],
    })
  }

  applyPin(name, pin, opened, graph, filed) {
    const { link, body, live, red, faded } = pin
    const late = opened - pin.late
    const seen = graph > .004 && late > 0
    // 线到了，对方的牌弹一下，落点变红
    const tie = name !== this.person && this.person ? this.tie.find(t => (t.a === name || t.b === name) && (t.a === this.person || t.b === this.person)) : null
    pin.reached = tie ? smooth(.80, 1, tie.drawn.value) * tie.drawn.target : 0
    pin.hop.to(tie && tie.drawn.value >= .94 && tie.drawn.target ? 1 : 0)
    if (this.reducedMotion.matches) pin.hop.set(pin.hop.target)
    link.style.visibility = seen ? 'visible' : 'hidden'
    if (!seen) return
    link.style.opacity = graph
    const [pale, chosen] = [clamp01(pin.pale.value), clamp01(pin.chosen.value)]
    link.style.zIndex = pale > .5 ? 1 : chosen > .5 ? 4 : 3
    const hop = Math.sin(clamp01(pin.hop.value) * Math.PI) * 4 * this.layout.u
    body.style.transform = hop ? `translateY(${(-hop).toFixed(2)}px)` : ''
    // 开场：落点（显卡画的）、尖角、空黑牌、名字从左往右、头像。照假日 0:32.2 到 0:32.5
    const come = late < .3
    const all = come ? clamp01((late - .03) / .07) : 1
    live.root.style.visibility = pale < 1 ? 'inherit' : 'hidden'
    faded.root.style.visibility = pale > 0 ? 'inherit' : 'hidden'
    red.root.style.visibility = chosen > 0 ? 'inherit' : 'hidden'
    faded.root.style.opacity = pale * all
    red.root.style.opacity = Math.min(1, chosen * 1.6) * all
    const [tail, picture, tag] = [live.tail, ...live.inside]
    tail.style.opacity = tag.style.opacity = all
    picture.style.opacity = come ? clamp01((late - .12) / .1) : 1
    pin.pictures[1].style.opacity = picture.style.opacity
    const mine = filed > 0 && (name === this.content || name === this.person)          // 他的头像这时正往档案里飞
    pin.pictures[0].style.visibility = mine ? 'hidden' : ''
    const write = come ? smooth(.09, .2, late) : 1
    tag.firstChild.style.clipPath = write < 1 ? `inset(0 ${((1 - write) * 100).toFixed(1)}% 0 0)` : ''
    const cut = pin.more * (1 - chosen)
    red.inside[0].style.clipPath = chosen < 1 ? `inset(0 ${pin.right ? cut.toFixed(1) : 0}px 0 ${pin.right ? 0 : cut.toFixed(1)}px)` : ''
    const extra = pin.more * chosen
    Object.assign(pin.ring.style, { left: `${pin.left - (pin.right ? 0 : extra)}px`, width: `${pin.wide + extra}px` })
  }

  applyTie(tie, alpha) {
    const shown = tie.drawn.value * alpha > .004 && tie.line.length > 0
    tie.button.hidden = !shown && !tie.drawn.target
    tie.button.style.visibility = shown ? 'visible' : 'hidden'
    if (this.town) return
    tie.button.style.opacity = clamp01(tie.drawn.value) * alpha
    tie.road.style.stroke = tie.core.style.stroke = ''
    tie.button.classList.toggle('faint', tie.heat.value > .5)
  }

  applySheet(filed, here, gone) {
    const { sheet, layout } = this
    const shown = filed > .02 && here > .004 && this.content
    sheet.style.visibility = shown ? 'visible' : 'hidden'
    if (this.focusWanted === 'file' && this.file) this.settleFocus()
    if (!shown) return
    sheet.style.opacity = here
    const [aside, down] = [-60 * smooth(0, .13, gone) * layout.u, this.shift.value]
    sheet.style.transform = aside || down ? `translate(${aside.toFixed(1)}px, ${down.toFixed(1)}px)` : ''
    const page = this.page.value
    // 楼沉下去、黄颜料盖过来，海面板和黑横条一起滑进来，黄表从横条底下往下展开，字一行行升上来。照假日 0:44.4 到 0:45.5
    const slide = settle((filed - .16) / .32)
    if (!this.town) this.seas.forEach((sea, i) => { sea.style.transform = `translateX(${((slide - 1) * (i ? -100 : 100)).toFixed(2)}%)` })
    this.logo.style.transform = `translateY(${(-down).toFixed(1)}px) scale(${mix(.86, 1, settle((filed - .52) / .4)).toFixed(4)})`          // 换人时锚不跟着表上下挪
    this.logo.style.opacity = smooth(.52, .74, filed)
    const bar = settle((filed - .20) / .3)
    this.bar.style.transform = `translateX(${((bar - 1) * layout.width).toFixed(1)}px)`
    const unroll = settle((filed - .38) / .42)
    const long = Math.min(1, unroll * this.stretch.value)
    this.board.style.clipPath = long < 1 ? `inset(0 0 ${((1 - long) * 100).toFixed(2)}% 0)` : ''
    this.board.style.visibility = unroll > .001 ? 'inherit' : 'hidden'
    this.shade.style.transform = `scaleY(${(unroll * this.stretch.value).toFixed(4)})`
    this.shade.style.opacity = unroll
    this.print.style.opacity = smooth(.15, .9, page)
    const rows = this.rows.length
    const key = `${page.toFixed(3)} ${filed.toFixed(3)}`
    if (key !== this.rowKey || this.rowsWere !== this.rows) {
      Object.assign(this, { rowKey: key, rowsWere: this.rows })
      const time = Math.min((filed - .47) / .63, page)             // 每行 .22 秒，最后一行刚好在 1.1 秒写完
      this.rows.forEach((row, i) => {
        const at = settle((time - i / Math.max(rows, 6) * .62) / .38)
        row.style.setProperty('--rise', (1 - at).toFixed(3))
      })
    }
    const name = settle(Math.min(page * 1.4, (filed - .32) / .3))
    this.title.style.transform = name < 1 ? `translateX(${((1 - name) * (this.page.target ? 46 : -30)).toFixed(2)}%)` : ''
    this.title.style.opacity = clamp01(name * 1.6)
    this.trail.style.transform = `scaleX(${(this.turning && this.page.target ? 1 - smooth(.1, .9, page) : 0).toFixed(3)})`
    const words = Math.min(smooth(.2, .9, page), smooth(.5, .8, filed))
    this.who.style.opacity = smooth(.35, .6, filed)
    this.who.style.transform = `translateY(${((1 - settle((filed - .35) / .3)) * 24 * layout.u).toFixed(1)}px)`
    this.who.style.setProperty('--words', words)
    // 头像从他那枚牌飞过来，越飞越大
    const fly = smooth(0, .45, filed)
    const from = layout.spots[this.content]
    const start = { x: from.x + from.lean[0], y: from.y + from.lean[1] - TAG * layout.u - from.r * .76, r: from.r }
    const seat = this.seat
    const size = mix(start.r, seat.r, fly) / seat.r
    this.portrait.style.transform = `translate(${(mix(start.x, seat.x, fly) - seat.r * .866).toFixed(2)}px, ${(mix(start.y, seat.y, fly) - seat.r).toFixed(2)}px) scale(${size.toFixed(4)})`
    this.portrait.style.opacity = this.turning && this.page.target ? smooth(0, .5, page) : this.waiting && filed === FILING && this.content !== this.person ? smooth(0, .6, page) : 1
  }
}
