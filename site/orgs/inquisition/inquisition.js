// 审判庭的界面：灯塔里面，九盏提灯九个人 → 点一盏看他真实的关系 → 灯提到跟前，照亮一本摊开的经卷，写着他全部的关系。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。每样东西都由弹簧和进度推着走，点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { mix, Run, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { LANTERN, LANTERN_SMALL } from './emblem.js'
import { Hall } from './hall.js'
import { Held } from './held.js'
import { layoutFor } from './layout.js'
import { Leaf } from './leaf.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.2                    // 开场、打开档案各多少秒，下面的时刻都按秒写
const LIFTING = 1.1
const LEAVES = [.22, .34, .46]         // 三张纸各从第几秒开始翻，每张翻 .36 秒
const TURNING = .36
const CURB = 11                        // 地上那道石头台沿多高，再往下是水（设计像素）
// 灯的几档亮度：选中、亮着、已故的人平时只留火种、没关系的
const CHOSEN = 1.9
const LIT = 1
const EMBER = .16
const FAINT = .03
// 开场点灯的次序：从地上往上，最后是吊着的
const ORDER = ['达里奥', '安纳斯塔西奥', '西尔弗', '艾丽妮', '斐戴拉', '圣徒卡门', '德鲁莎', '瓦列里奥', '流明']
const SHORT = { 圣徒卡门: '卡门' }      // 灯下面已经写着“圣徒”，名字里就不再重复
const CALLED = { 深巡: '西昆妲' }       // 她那句概括里用的是这个名字（research/factions 里的 aka）

const BIOS = await loadBios('inquisition')          // 每个人的介绍，见 docs/人物档案/做法.md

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
const lantern = ({ viewBox, d }, className) => draw('svg', { viewBox: viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('path', { d, 'fill-rule': 'evenodd' }))
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
const picture = name => new URL(`img/${name}`, import.meta.url).href

export const mount = options => new Inquisition(options)

class Inquisition {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.frame = 0                     // 不是 0 就是还在动
    this.living = 0                    // 停稳以后火光、雾、灰还在慢慢动，不算“还在动”
    this.clock = 0                     // 雾、灰、火走到第几秒
    this.lastTime = 0
    this.content = null                // 经卷上现在写的是谁
    this.paths = new Map()
    this.open = new Run(0, OPENING, .4)
    this.filed = new Run(0, LIFTING, .7)
    this.ink = new Run(0, .28, .12)    // 字显出来几成
    this.turn = new Run(1, .5, .2)     // 档案里换人时翻的那一张
    this.blink = new Run(1, .42)       // 刚点到的那盏先暗一下再亮足
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.canvas = make('canvas', { className: 'hall', ariaHidden: 'true' }),
      this.ties = make('div', { className: 'bonds' }),
      this.seats = make('div', { className: 'seats' }),
      this.book = make('div', { className: 'book', ariaHidden: 'true' }, this.cover = make('img', { alt: '', draggable: false }), this.draught = make('div', { className: 'draught' }), this.shade = make('div', { className: 'shade' })),
      this.leaves = make('canvas', { className: 'leaves', ariaHidden: 'true' }),
      this.held = make('div', { className: 'held', ariaHidden: 'true' }, this.glare = make('div', { className: 'glare' }), this.links = make('div', { className: 'links' }), this.whole = make('img', { src: picture('lamp.webp'), alt: '', width: 560, height: 1050, draggable: false }), this.flame = make('canvas')),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, lantern(LANTERN, 'emblem'), make('span', { textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '合上经卷')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.seat = new Map(data.people.map(person => [person.name, this.makeSeat(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.hall = Hall.create(this.canvas, () => { this.wake() })
    this.leaf = Leaf.create(this.leaves)
    this.lamp = Held.create(this.flame, () => { this.whole.style.visibility = 'hidden'; this.wake() })
    root.classList.toggle('plain', !this.hall)
    this.listen()
  }

  makeSeat(person) {
    const role = (person.dead ? '已故' : '') + person.role
    const tag = make('span', { className: person.face ? 'tag faced' : 'tag' }, ...(person.face ? [this.hex(person)] : []),
      make('span', { className: 'words' }, make('b', {}, SHORT[person.name] ?? person.name, make('em', {}, '档案', arrow())), make('i', { textContent: role })))
    const link = make('a', { className: 'seat', draggable: false }, make('span', { className: 'halo' }), tag)
    this.seats.append(link)
    return { link, tag, role, person: person.name, halo: link.firstChild, light: new Spring(person.dead ? EMBER : LIT, 11), chosen: new Spring(0, 12), pale: new Spring(0, 13), warm: new Spring(0, 14) }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [under, core, end, hit] = [draw('path', { class: 'under' }), draw('path', { class: 'core' }), draw('circle', { class: 'end', r: 0 }), draw('path', { class: 'hit' })]
    button.append(draw('svg', { 'aria-hidden': 'true' }, under, core, end, hit))
    this.ties.append(button)
    return { ...tie, button, under, core, end, hit, drawn: new Spring(0, 8), heat: new Spring(0, 16), from: tie.a, curve: null, middle: [new Spring(0, 10), new Spring(0, 10)], hits: 0 }
  }

  /** 六边形：有干员头像的放头像；自己人没有的，七个人同一枚提灯；外面的人没有的，空着 */
  hex(person) {
    const outer = hexagon([0, 0, 100, 115.47])
    const shape = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (person?.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      shape.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'ground' }),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }),
        draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    } else if (person) {
      const { viewBox: [x, y, w, h], d } = LANTERN_SMALL
      const scale = 74 / h
      shape.append(draw('path', { d: outer, class: 'ground' }), draw('path', { d, 'fill-rule': 'evenodd', class: 'sign', transform: `translate(${50 - (x + w / 2) * scale} ${57.7 - (y + h / 2) * scale}) scale(${scale})` }), draw('path', { d: hexagon([2.2, 2.5, 97.8, 113]), class: 'edge thin' }))
    } else shape.append(draw('path', { d: outer, class: 'unknown' }))
    return shape
  }

  // ---------- 换到哪个画面 ----------

  /** 外壳叫的：现在该看谁、档案打没打开。instant 时不演 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    if (before.person !== this.person || before.file !== this.file) {
      this.focusWanted = this.file ? 'file' : this.person ?? 'top'
      if (!this.file) this.settleFocus()
    }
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
    const ties = person ? this.tiesOf(person) : []
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    if (person && !file && person !== this.blinked && this.blink.value === 1) this.blink.set(0).to(1)
    this.blinked = person
    if (file && !this.filed.target && this.filed.value < .02) {
      this.flipping = true                                       // 从头打开才翻那三张纸；合到一半又打开，接着走就行
      this.fill(person)                                          // 重新打开的从头看；后退回来的停在刚才读到的地方
      this.turn.set(1)
    }
    this.filed.to(file ? 1 : 0)
    for (const [name, seat] of this.seat) {
      const rest = this.people.get(name).dead ? EMBER : LIT
      seat.light.to(!person ? rest : name === person ? CHOSEN : near.has(name) ? LIT : FAINT)
      seat.chosen.to(name === person ? 1 : 0)
      seat.pale.to(person && !near.has(name) ? 1 : 0)
      seat.warm.to(0)
    }
    for (const tie of this.tie) {
      const on = !file && ties.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 9 : 7.6) : 17
    }
    if (person && !file && this.layout) this.routeTies(person)
  }

  describe() {
    const { person, file } = this
    for (const [name, seat] of this.seat) {
      const chosen = name === person
      seat.link.href = this.href({ person: name, file: chosen })
      seat.link.setAttribute('aria-label', `${name}，${seat.role}${chosen ? '，打开档案' : ''}`)
      seat.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.seats.inert = file
    this.ties.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    if (person) this.putBack.href = this.href({ person })
  }

  // ---------- 焦点 ----------

  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    if (wanted === 'file') {                                     // 字还没露出来时浏览器不给焦点，等它露出来，见 applyFile()
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return
      this.focusWanted = null
      return this.sheet.querySelector('h2').focus({ preventScroll: true })
    }
    this.focusWanted = null
    const held = document.activeElement
    if (wanted === 'top' && held && this.seats.contains(held)) return
    const target = wanted === 'top' ? this.brand : this.seat.get(wanted).link
    if (held !== target) target.focus({ preventScroll: true })
  }

  focus() {
    this.focusWanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  // ---------- 线 ----------

  boxOf(element, by = 0) {
    if (!element.offsetWidth) return null
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x - by, y - by, x + w + by, y + h + by]
  }

  /** 这个人的线各怎么绕。算过的记着，窗口变了重算 */
  pathsOf(person) {
    const known = this.paths.get(person)
    if (known) return known
    const { layout } = this
    const names = [...this.seat.keys()]
    const done = []
    const paths = new Map()
    for (const tie of [...this.tiesOf(person)].sort((a, b) => a.strength - b.strength)) {
      const other = tie.a === person ? tie.b : tie.a
      const [own, target] = [layout.seats[person], layout.seats[other]]
      const blocks = [
        ...names.filter(name => name !== person && name !== other).map(name => ({ box: layout.seats[name].lamp, cost: 3 })),
        ...names.map(name => ({ box: this.seat.get(name).box, cost: 3 })),
        { box: this.seat.get(person).more, cost: .9 },
        ...[this.boxOf(this.brand), this.boxOf(this.leave.parentNode)].filter(Boolean).map(box => ({ box, cost: .9 })),
      ]
      const { curve, hits } = route([own.x, own.y], [target.x, target.y], { blocks, view: [16, 16, layout.width - 16, layout.height - 16], others: done, ends: [own.lamp, target.lamp] })
      done.push(curve)
      paths.set(tie, { curve, hits })
    }
    this.paths.set(person, paths)
    return paths
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = [...this.seat.keys()].find(name => !this.paths.has(name))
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
    for (const [tie, { curve: found, hits }] of this.pathsOf(person)) {
      const curve = tie.from === person ? found : [...found].reverse()
      const fresh = tie.drawn.value < .02
      tie.middle.forEach((spring, i) => (fresh ? spring.set(curve[1][i]) : spring.to(curve[1][i])))
      Object.assign(tie, { curve, hits })
    }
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
    root.addEventListener('pointermove', event => {
      if (event.pointerType === 'touch') return
      aim(tieAt(event.target), [event.clientX, event.clientY])
      this.warmUp(event.target.closest?.('.seat'))
    })
    root.addEventListener('pointerleave', () => { aim(null); this.warmUp(null) })
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(this.timer)
      this.heatUp(tieAt(event.target))
    })
    this.ties.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)          // 触屏没有悬停，点一下出字
    })
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指到的那盏亮一成 */
  warmUp(link) {
    if (link === this.warmed) return
    this.warmed = link
    for (const seat of this.seat.values()) seat.warm.to(link && seat.link === link && !this.file ? 1 : 0)
    if (this.reducedMotion.matches) for (const seat of this.seat.values()) seat.warm.set(seat.warm.target)
    this.wake()
  }

  /** 指着另一个人的灯，等于指着他和现在这个人之间的线 */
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
    if (this.file || tie?.drawn.target !== 1) tie = null
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.hot = tie
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie, point)
    this.wake()
  }

  placeSay(tie, near) {
    const { layout, say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const along = (curve, n) => Array.from({ length: n }, (_, i) => pointOn(curve, (i + 1) / (n + 1)))
    const avoid = [
      ...[...this.seat].flatMap(([name, seat]) => [{ box: layout.seats[name].lamp, cost: 8 }, { box: seat.box, cost: 8 }]),
      { box: this.seat.get(this.person).more, cost: 6 },
      ...[this.boxOf(this.brand), this.boxOf(this.nav)].filter(Boolean).map(box => ({ box, cost: 6 })),
      ...this.tiesOf(this.person).filter(other => other !== tie).flatMap(other => along(other.curve, 40).map(([x, y]) => ({ box: [x - 5, y - 5, x + 5, y + 5], cost: .8 }))),       // 别切断别的线
    ]
    const { left, top } = placeCaption({ points: along(tie.curve, 25), avoid, near, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 经卷上写什么 ----------

  /** 左页是这个人，右页是介绍和关系，右页自己往下滚；竖窗只有一页，全接在一起。same：还是刚才写着的那个人（换窗口大小） */
  fill(name, same = false) {
    const { data, sheet } = this
    const person = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('inquisition', name, same)
    this.content = name
    const row = (other, label, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(other), make('strong', {}, make('b', { textContent: label }), ...(CALLED[label] ? [make('small', { textContent: CALLED[label] })] : [])), make('span', { textContent: tie.summary }), make('i', { textContent: nation ?? '' }), arrow()))
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), other, tie, this.href({ person: other, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === name).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie.b, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const groups = [make('ul', {}, ...inside), make('ul', { className: 'beyond' }, ...beyond)].filter(group => group.children.length)
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: () => mark() })
    // 点进来的名字在上，本名小一号跟在下面
    const title = make('h2', { tabIndex: -1, textContent: name })
    const facts = factsOf(bio)
    const own = make('section', { className: 'own' }, make('div', { className: 'who' }, this.hex(person), make('div', {}, title, ...(person.full !== name ? [make('h3', { textContent: person.full })] : []), make('i', { textContent: person.role }), make('p', { textContent: person.why }), ...(person.fate ? [make('p', { className: 'fate', textContent: person.fate })] : []))), ...(facts ? [facts] : []))
    const tall = this.layout?.mode === 'tall'
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${person.full}的档案` },
      ...(tall ? [own] : []), ...(bio ? [storyOf(bio, data, BIOS._words)] : []), make('div', { className: 'ties' }, ...groups), ...(rest ? [rest] : []))
    for (const heading of list.querySelectorAll('.story h3')) heading.classList.toggle('named', heading.textContent.startsWith('《'))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    sheet.replaceChildren(...(tall ? [] : [own]), list, more('up'), more('down'))
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    mark()
  }

  // ---------- 窗口 ----------

  resize(width, height, density) {
    this.layout = layoutFor(width, height)
    const { layout, root } = this
    const { k, file, type, seats } = layout
    root.dataset.mode = layout.mode
    for (const [key, value] of Object.entries({ '--k': k, '--face': `${layout.face}px`, '--name': `${type.name}px`, '--role': `${type.role}px`, '--hex': `${file.hex}px`, '--title': `${file.title}px`, '--read': `${file.read}px`, '--text': `${file.text}px`, '--small': `${file.small}px`, '--row': `${file.row}px`, '--gap': `${file.gap}px`, '--tall': `${file.lamp.tall}px` })) root.style.setProperty(key, value)
    for (const [i, side] of ['top', 'gutter', 'left', 'bottom'].entries()) root.style.setProperty(`--${side}`, `${file.pad[i]}px`)
    root.style.setProperty('--edge', `${layout.mode === 'wide' ? file.width * .0355 : 0}px`)               // 封皮和书口占掉的那一圈
    root.style.setProperty('--right', `${file.right}px`)
    for (const [name, seat] of this.seat) {
      const at = seats[name]
      const [w, h] = [seat.tag.offsetWidth, seat.tag.offsetHeight]
      const half = Math.max(w / 2, 26 * k)
      const top = at.lamp[1]
      Object.assign(seat.link.style, { left: `${at.x - half}px`, top: `${top}px`, width: `${half * 2}px`, height: `${at.top + h - top}px` })
      Object.assign(seat.halo.style, { left: `${half}px`, top: `${at.y - top}px` })
      seat.box = [at.x - w / 2, at.top, at.x + w / 2, at.top + h]
      const words = seat.tag.querySelector('b').getBoundingClientRect()
      const own = seat.tag.getBoundingClientRect()
      const right = seat.box[0] + words.right - own.left
      const y = seat.box[1] + words.top - own.top
      seat.more = [right + 4, y, right + 8 + type.role * 3.4, y + words.height]
      const over = seat.more[2] > width - 6
      seat.link.classList.toggle('leftward', over)              // 贴着右边放不下时，“档案”换到名字左边
      if (over) { const left = seat.box[0] + words.left - own.left; seat.more = [left - 8 - type.role * 3.4, y, left - 4, y + words.height] }
    }
    Object.assign(this.sheet.style, { left: `${file.left}px`, top: `${file.top}px`, width: `${file.width}px`, height: `${file.height}px` })
    const [bw, bh] = layout.mode === 'wide' ? [12, 8.1] : [7.4, 8.84]                    // 图里经卷四周留了 .45，见 things.py
    Object.assign(this.book.style, { left: `${file.left - file.width * .45 / bw}px`, top: `${file.top - file.height * .45 / bh}px`, width: `${file.width * (1 + .9 / bw)}px`, height: `${file.height * (1 + .9 / bh)}px` })
    const cover = picture(layout.mode === 'wide' ? 'book.webp' : 'page.webp')
    if (this.cover.src !== cover) this.cover.src = cover
    this.page = layout.mode === 'wide' ? [file.left + file.width / 2, file.top + file.height * .026, file.width * .466, file.height * .948] : [file.left + file.width * .022, file.top + file.height * .024, file.width * .92, file.height * .952]
    if (!this.hall) this.canvas.style.backgroundImage = `url("${picture(`hall-${layout.mode}-still.webp`)}")`
    if (!this.hall) Object.assign(this.canvas.style, { backgroundPosition: `${layout.shot[0]}px ${layout.shot[1]}px`, backgroundSize: `${layout.shot[2]}px ${layout.shot[3]}px` })
    this.hall?.resize(width, height, Math.min(density, 2), { mode: layout.mode, shot: layout.shot, scale: k, shore: layout.shot[1] + (layout.hall.ground + CURB - layout.hall.shot[1]) * k, seats: Object.keys(layout.hall.seat).map(name => [seats[name].x, seats[name].y]) })
    this.leaf?.resize(width, height, Math.min(density, 2))
    this.lamp?.resize(file.lamp.tall, Math.min(density, 2))
    const above = file.lamp.y - file.lamp.tall / 2                       // 灯上面还有多高：横窗的链子到标题底下就没进暗处，竖窗的一直通到画面外
    root.style.setProperty('--links', `${layout.mode === 'wide' ? Math.max(0, above - 78) + file.lamp.tall * .075 : above + file.lamp.tall * .075 + 8}px`)
    if (this.content) this.fill(this.content, true)
    this.paths.clear()
    this.prepare()
    if (this.person && !this.file) this.routeTies(this.person)
    for (const tie of this.tie) tie.middle.forEach(spring => spring.set(spring.target))
    if (this.hot) this.placeSay(this.hot)
    this.apply()
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [...[...this.seat.values()].flatMap(s => [s.light, s.chosen, s.pale, s.warm]), ...this.tie.flatMap(t => [t.drawn, t.heat, ...t.middle])]
  }

  wake() {
    if (this.gone) return
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  /** 停稳以后接着让火光跳、雾和灰飘、水面晃，一秒画三十次。系统要减少动态、页面看不见时不动 */
  live() {
    if (this.living || this.gone || this.reducedMotion.matches || this.open.target !== 1) return
    let last = 0
    const step = time => {
      this.living = 0
      if (this.gone || this.frame || this.reducedMotion.matches || this.open.target !== 1) return
      if (time - last > 30) {
        this.clock += last ? Math.min(LONGEST_FRAME * 2, (time - last) / 1000) : 1 / 30
        last = time
        this.shine(this.filed.value === 1)
      }
      this.living = requestAnimationFrame(step)
    }
    this.living = requestAnimationFrame(step)
  }

  /** 一盏灯的火这时比平常亮多少、暗多少。每盏的快慢和次序都不一样，偶尔被风压一下 */
  flicker(i) {
    if (this.reducedMotion.matches) return 1
    const t = this.clock + i * 17.3
    const gust = Math.max(0, Math.sin(t * .37 + i) * Math.sin(t * .23 + i * 2.1) - .62) * .9
    return 1 + .035 * Math.sin(t * 2.3) + .03 * Math.sin(t * 5.1 + 1.7 * Math.sin(t * 1.3)) + .018 * Math.sin(t * 11.7 + i) - gust * (.6 + .4 * Math.sin(t * 9))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.turnPages()
    this.clock += seconds
    let busy = false
    for (const thing of [this.open, this.filed, this.ink, this.turn, this.blink, ...this.springs]) busy = thing.step(seconds) || busy
    if (this.filed.value === 1) this.flipping = false
    busy = busy || (this.file && this.ink.value < 1)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.live()
  }

  /** 经卷上换人：旧字淡掉，翻一张纸，写上新的，等纸落平再显出来 */
  turnPages() {
    const wanted = this.file ? this.person : null
    const right = this.content === wanted
    const flat = this.flipping ? this.filed.value * LIFTING >= LEAVES.at(-1) + TURNING - .03 : this.filed.value > .55 && this.turn.value > .8
    this.ink.to(wanted && right && flat ? 1 : 0)
    if (wanted && !right && this.ink.value === 0) {
      this.fill(wanted)
      if (this.turn.value > .8) this.turn.set(0)
      this.turn.to(1)
    }
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    this.filed.set(this.filed.target)
    this.turn.set(1)
    this.blink.set(1)
    this.flipping = false
    if (this.file && this.content !== this.person) this.fill(this.person)
    this.ink.set(this.file ? 1 : 0)
    this.apply()
    if (fade) for (const layer of [this.canvas, this.ties, this.seats, this.book, this.held, this.sheet]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  /** 开场时这盏灯点到几成：先冲过头一点再落回来 */
  kindle(name, opened) {
    const t = Math.min(1, Math.max(0, (opened - .18 - ORDER.indexOf(name) * .07) / .35))
    return smooth(0, .55, t) * (1 + .15 * Math.sin(Math.PI * smooth(.45, 1, t)))
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING
    const lifted = this.filed.value * LIFTING
    const hall = 1 - smooth(0, .45, lifted)                     // 墙和别的灯暗下去
    const dip = 1 - .7 * smooth(0, .2, this.blink.value) * (1 - smooth(.24, .7, this.blink.value))
    this.lamps = Object.keys(this.layout.hall.seat).map(name => {
      const seat = this.seat.get(name)
      const mine = name === this.person ? dip * (1 - smooth(0, .2, lifted)) : 1          // 打开档案时他那盏离开原处，墙上的就灭了
      return seat.light.value * (1 + .1 * seat.warm.value) * this.kindle(name, opened) * mine
    })
    Object.assign(this, { flames: smooth(.1, .5, opened), dark: mix(.10, 1, hall) * smooth(0, .3, opened) })
    this.shine()
    if (!this.hall) this.canvas.style.opacity = mix(.12, 1, hall) * smooth(0, .5, opened)
    for (const [name, seat] of this.seat) this.applySeat(name, seat, opened, hall)
    for (const tie of this.tie) this.applyTie(tie, (1 - smooth(0, .2, lifted)) * smooth(.8, 1.1, opened))
    this.applyFile(lifted)
    this.brand.style.opacity = smooth(.7, 1.05, opened)
    this.nav.style.opacity = smooth(.8, 1.15, opened)
  }

  /** 只画灯光，不碰网页上别的东西。closeUp 时经卷挡着，墙不用重画，只有跟前那盏灯和它照在纸上的光在动 */
  shine(closeUp = false) {
    if (!this.lamps) return
    if (this.filed.value > 0 && this.person) {
      const heat = this.flicker(this.data.people.findIndex(p => p.name === this.person))
      this.lamp?.draw(heat, this.clock)
      this.draught.style.opacity = Math.min(1, Math.max(0, .20 - (heat - 1) * 3.2)).toFixed(3)
      this.glare.style.opacity = Math.min(1, .86 + (heat - 1) * 1.4).toFixed(3)
    }
    if (!closeUp) this.hall?.draw({ lamps: this.lamps.map((light, i) => light * this.flicker(i)), flames: this.flames, dark: this.dark, time: this.clock })
  }

  applySeat(name, seat, opened, hall) {
    const { link, tag, halo } = seat
    const named = smooth(0, .3, opened - .28 - ORDER.indexOf(name) * .07)
    const seen = named * hall
    link.style.visibility = seen > .004 ? 'visible' : 'hidden'
    tag.style.opacity = seen * mix(1, .42, seat.pale.value)
    halo.style.opacity = seen * seat.chosen.value
    tag.style.setProperty('--more', seat.chosen.value.toFixed(3))
  }

  applyTie(tie, graph) {
    const { drawn } = tie
    const shown = drawn.value * graph > .004 && tie.curve
    tie.button.hidden = !shown
    if (!shown) return
    const { seats, k } = this.layout
    const other = tie.a === tie.from ? tie.b : tie.a
    const curve = [tie.curve[0], [tie.middle[0].value, tie.middle[1].value], tie.curve[2]]
    // 从他的火里长出去，到对方的火停住
    const [start, end] = [edgeOf(curve, [...curve[0], 13 * k], 'from'), edgeOf(curve, [...curve[2], 9 * k], 'to')]
    const mine = tie.from === this.person || !this.person || other !== this.person
    const d = mine ? piece(curve, start, mix(start, end, drawn.value)) : piece(curve, mix(end, start, drawn.value), end)
    for (const path of [tie.under, tie.core, tie.hit]) path.setAttribute('d', d)
    const u = Math.max(.85, k)
    const wide = ((tie.strength === 1 ? 4 : 1.8) + Math.max(0, tie.heat.value) * 1.4) * u
    tie.core.style.strokeWidth = `${wide}px`
    tie.under.style.strokeWidth = `${wide + 3 * u}px`
    tie.button.style.opacity = graph * Math.min(1, drawn.value * 4) * (1 + Math.min(0, tie.heat.value) * .58)
    const [x, y] = pointOn(curve, mine ? end : start)
    tie.end.setAttribute('cx', x)
    tie.end.setAttribute('cy', y)
    tie.end.setAttribute('r', ((tie.strength === 1 ? 5.5 : 3.8) * smooth(.86, 1, drawn.value) * u).toFixed(2))
  }

  applyFile(lifted) {
    const { layout, sheet, book, held } = this
    const { file, k, mode } = layout
    const wide = mode === 'wide'
    const ink = this.ink.value
    const shown = lifted > .004
    book.style.visibility = held.style.visibility = shown ? 'visible' : 'hidden'
    sheet.style.visibility = ink > .001 ? 'visible' : 'hidden'
    if (this.focusWanted === 'file' && this.file) this.settleFocus()
    const lit = smooth(.12, .62, lifted)
    if (shown && this.person) {
      book.style.opacity = smooth(.06, .30, lifted)
      this.shade.style.transform = wide ? `translateX(${mix(-46, 0, lit)}%)` : `translateY(${mix(-46, 0, lit)}%)`
      // 灯离开原处，提到跟前；停稳以前晃两下
      const from = layout.seats[this.person]
      const go = smooth(0, .58, lifted)
      const small = 100 * k / file.lamp.tall
      const sway = Math.sin((lifted - .30) * 15) * 3.4 * smooth(.30, .50, lifted) * (1 - smooth(.62, 1.02, lifted))
      held.style.transform = `translate(${mix(from.x, file.lamp.x, go).toFixed(2)}px, ${mix(from.y - 58 * k, file.lamp.y - file.lamp.tall / 2, go).toFixed(2)}px) scale(${mix(small, 1, go).toFixed(4)}) rotate(${sway.toFixed(3)}deg)`
      this.links.style.opacity = smooth(.35, .62, lifted)
      held.style.opacity = smooth(0, .12, lifted) * mix(1, .82, Math.sin(Math.PI * smooth(0, .8, this.turn.value)))
    }
    sheet.style.maskImage = ink < 1 ? `linear-gradient(${wide ? 'to right' : 'to bottom'}, #000 ${(ink * 136 - 32).toFixed(1)}%, transparent ${(ink * 136 - 4).toFixed(1)}%)` : ''
    if (!this.leaf) return
    const turns = this.flipping ? LEAVES.map(at => smooth(0, 1, (lifted - at) / TURNING)) : [smooth(0, .8, this.turn.value)]
    this.leaf.draw(this.page, shown ? turns : [], lit * smooth(.06, .30, lifted))
  }

  destroy() {
    this.gone = true
    clearTimeout(this.timer)
    cancelAnimationFrame(this.frame)
    cancelAnimationFrame(this.living)
    this.frame = this.living = 0
    this.hall?.destroy()
    this.leaf?.destroy()
    this.lamp?.destroy()
    this.root.replaceChildren()
  }
}
