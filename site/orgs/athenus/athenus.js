// 雅赛努斯的界面：一张剧场壁画，环上是观众席、环里是台上 → 点一片陶片看他的关系 → 再点，陶片翻到背面，刻着他全部的关系。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
//
// 画面上每样东西都由几个弹簧和进度推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { Disc } from './disc.js'
import { drawFigure } from './emblems.js'
import { layoutFor, listBox, SEATS, STAGE } from './layout.js'
import { groundToView, invert, multiply, transformPoint } from '../../js/camera.js'
import { lifted } from '../../js/inner.js'
import { Mural } from './mural.js'
import { lay, POINTS } from './rivers.js'
import { paint } from './scenery.js'
import { LETTERS, line, title, TITLE_BOX } from './shapes.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const REST = 1000 / 30                    // 停稳以后光还在慢慢走、水还在流，一秒画三十次
// 壁画平铺在剧场的圆台面上：设计像素 (720, 450) 落在地图的 at 这一点，一个像素是 s。和 art/orgs/athenus/mural/floor.json 一样
const FLOOR = { at: [386.66, 480.619], s: .000729904, star: [719.75, 112.9], hero: 300 }
const OPENING = 2.1                      // 开场多长（秒）
const FLIGHT = 1.1                        // 翻开一片多长（秒）
const TURNS = 1                           // 翻几个半圈
const RINGS = { minos: '#86bd97', sargon: '#a9608c' }
// 十片陶片的图按这个次序编号，每片的缺口各不相同。和 art/orgs/athenus/clay/ 里拍的次序一致
const SHARDS = ['佩里安德洛斯', '调香师', '里底娅', '行铃', '卡珊卓拉', '吕刻伊昂', '赫卡德墨', '帕拉斯', '缇缇', '摆渡人']
const EVERYONE = [...SEATS, ...STAGE]
// 开场谁先落：从正下方往两边一对一对，台上三位最后，照片子 0:50.3 到 0:50.7
const LANDING = Object.fromEntries(EVERYONE.map((name, i) => [name, i < 7 ? Math.abs(i - 3) + (i > 3 ? .4 : 0) : 4.4 + (i - 7) * .5]))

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
const file = path => new URL(path, import.meta.url).href
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
const picture = async path => { const image = new Image(); image.src = file(path); await image.decode(); return image }

/** 陶片的正面，当徽记用：黑釉一圈字，中间一个孔 */
const emblem = className => draw('svg', { viewBox: '-1 -1 2 2', class: className, 'aria-hidden': 'true' },
  draw('path', { class: 'clay', 'fill-rule': 'evenodd', d: 'M-1 0A1 1 0 1 1 .98 .2L.80 .24 .74 .52 .84 .60A1 1 0 0 1-1 0ZM.24 0A.24 .24 0 1 0-.24 0 .24 .24 0 1 0 .24 0Z' }),
  draw('path', { class: 'glaze', 'fill-rule': 'evenodd', d: 'M.8 0A.8 .8 0 1 0-.8 0 .8 .8 0 1 0 .8 0ZM.36 0A.36 .36 0 1 1-.36 0 .36 .36 0 1 1 .36 0Z' }),
  draw('path', { class: 'cut', d: LETTERS.map(line).join('') }))

/** 宽 w 高 h 的一张画，四个角（左上、右上、右下、左下）挪到这四点，是怎么变的 */
function fit(w, h, [a, b, c, d]) {
  const [dx1, dy1, dx2, dy2] = [b[0] - c[0], b[1] - c[1], d[0] - c[0], d[1] - c[1]]
  const [sx, sy] = [a[0] - b[0] + c[0] - d[0], a[1] - b[1] + c[1] - d[1]]
  const under = dx1 * dy2 - dx2 * dy1
  const g = (sx * dy2 - dx2 * sy) / under, k = (dx1 * sy - sx * dy1) / under
  return [(b[0] - a[0] + g * b[0]) / w, (d[0] - a[0] + k * d[0]) / h, a[0], (b[1] - a[1] + g * b[1]) / w, (d[1] - a[1] + k * d[1]) / h, a[1], g / w, k / h, 1]
}

const BIOS = await loadBios('athenus')      // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new Athenus(options)

class Athenus {
  /** root 是外壳给的空容器；href(地址) 把 { person, file } 或 { place, person } 变成链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.roles = Object.fromEntries(data.people.map(p => [p.name, p.role]))
    this.person = null
    this.file = false
    this.content = null                      // 陶片背面现在刻的是谁
    this.hot = null
    this.frame = 0
    this.lastTime = 0
    this.time = 0                            // 光和水走到几秒
    this.pool = { x: new Spring(0, 6), y: new Spring(0, 6), r: new Spring(1, 6), by: new Spring(0, 6) }          // 点了人，光拢到他那一带
    this.open = new Run(0, OPENING, .5)
    this.filed = new Run(0, FLIGHT, .8)
    this.ink = new Run(0, .34, .12)          // 字显出来几成
    this.rock = new Run(1, .6)               // 在背面换人时晃的那一下
    this.seat = { x: new Spring(0, 9), y: new Spring(0, 9), r: new Spring(0, 9) }
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.wall = make('canvas', { className: 'wall' }),
      this.ties = make('div', { className: 'bonds' }),
      this.shards = make('div', { className: 'shards' }),
      this.wash = make('span', { className: 'wash' }),
      this.air = make('canvas', { className: 'air' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, emblem('emblem'),
        draw('svg', { viewBox: TITLE_BOX.join(' '), class: 'wordmark', 'aria-hidden': 'true' }, ...title.map(({ w, d }) => draw('path', { d, 'stroke-width': w }))), make('span', { className: 'spoken', textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '放回陶片')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.shard = new Map(EVERYONE.map(name => [name, this.makeShard(this.people.get(name))]))
    this.tie = [...data.ties].sort((a, b) => b.strength - a.strength).map(tie => this.makeTie(tie))          // 粗的后画，盖在细的上面
    this.mural = Mural.create(this.wall, Object.fromEntries(['wall', 'wear', 'stone', 'inlay'].map(name => [name, picture(`img/${name}.webp`)])))
    root.classList.toggle('painted', Boolean(this.mural))
    this.mural?.loading.then(() => this.wake()).catch(() => {})
    this.disc = Disc.create(this.air, { names: SHARDS, file: name => file(`img/clay/${name}`) })
    // 头像也先装好，不然第一次揭下来的那一下没有脸
    const faces = data.people.filter(p => p.face).map(({ name }) => picture(`people/${encodeURIComponent(name)}.webp`).then(image => this.disc?.setFace(name, image)).catch(() => {}))
    this.disc && Promise.all([this.disc.loading, ...faces]).then(() => { this.sheet.classList.remove('bare'); this.wake() }).catch(() => { this.disc = null; this.wake() })
    this.sheet.classList.add('bare')          // 显卡那片的图还没到，或者没有显卡画布：先用一张图垫着
    this.listen()
  }

  hex(person, className = 'hex') {
    const outer = hexagon([0, 0, 100, 115.47])
    const image = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' })
    if (!person) return image.append(draw('path', { d: hexagon([3, 3.5, 97, 112]), class: 'unknown' })), image
    if (!person.face) return image.append(draw('circle', { cx: 50, cy: 57.7, r: 49, class: 'glaze' }), draw('circle', { cx: 50, cy: 57.7, r: 17, class: 'hole' })), image
    const id = `hex-${Math.random().toString(36).slice(2, 9)}`
    image.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'under' }),
      draw('image', { href: file(`people/${encodeURIComponent(person.name)}.webp`), x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice', 'clip-path': `url(#${id})` }),
      draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})`, stroke: RINGS[person.ring] ?? (this.people.has(person.name) ? RINGS.minos : '#8b7452') }))
    return image
  }

  makeShard(person) {
    const label = make('span', { className: 'label' }, make('b', { textContent: person.name }), make('i', { textContent: person.role }), make('em', {}, '档案', arrow()))
    const i = SHARDS.indexOf(person.name)
    const plate = (name, className) => make('img', { className, src: file(`img/clay/${name}.webp`), alt: '', draggable: false })
    const link = make('a', { className: 'shard', draggable: false },
      plate(`cast-${i}`, 'cast'), make('span', { className: 'body' }, plate(`face-${i}`, 'plate'), ...(person.face ? [this.hex(person), plate('well', 'well')] : [])), make('span', { className: 'ring' }), label)
    this.shards.append(link)
    return { person: person.name, link, label, body: link.children[1], cast: link.children[0], ring: link.children[2], pale: new Spring(0, 13), chosen: new Spring(0, 14) }
  }

  makeTie(tie) {
    const strong = tie.strength === 1
    const button = make('button', { className: `bond ${strong ? 's1' : 's2'}`, type: 'button', tabIndex: -1 })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    // 一条河：强的三股，别的一股；两侧留一道沙色的边，从橙环上过也看得清
    const river = name => draw('g', { class: name }, ...(strong ? ['bank', 'water', 'foam', 'middle'] : ['bank', 'water']).map(part => draw('path', { class: part })))
    // 有显卡画布时河画在壁画上，这里只留看不见的一条，给鼠标指
    const [base, hit] = [river('base'), draw('path', { class: 'hit' })]
    button.append(draw('svg', { 'aria-hidden': 'true' }, base, hit))
    this.ties.append(button)
    return { ...tie, button, base, hit, strong, drawn: new Spring(1, 13), grown: new Spring(0, strong ? 8.5 : 7.5), heat: new Spring(0, 16), from: tie.a, hits: 0, order: 0 }
  }

  // ---------- 换到哪个画面 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    this.moveFocus(before)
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
    this.filed.to(file ? 1 : 0)
    for (const [name, shard] of this.shard) {
      shard.pale.to(person && !near.has(name) ? 1 : 0)
      shard.chosen.to(name === person && !file ? 1 : 0)
    }
    for (const tie of this.tie) {
      const own = mine.includes(tie)
      if (own && tie.grown.value < .02) tie.from = person
      tie.drawn.to(!person || (own && !file) ? 1 : 0)
      tie.drawn.speed = tie.drawn.target ? 11 : 17
      tie.grown.to(own && !file ? 1 : 0)
    }
    if (file && this.filed.value < .02) this.take(person)
    if (person) this.disc?.prepare(person)
    this.gather(near)
  }

  /** 点了人：把他和有关的人圈进光里，别处暗一档 */
  gather(near) {
    const { layout, person, pool } = this
    if (!layout) return
    pool.by.to(person ? 1 : 0)
    if (!person) return
    const spots = [...near].map(name => layout.people[name])
    const own = layout.people[person]
    const x = mix(own.x, spots.reduce((sum, p) => sum + p.x, 0) / spots.length, .55), y = mix(own.y, spots.reduce((sum, p) => sum + p.y, 0) / spots.length, .55)
    const goal = { x, y, r: Math.max(260 * layout.u, ...spots.map(p => Math.hypot(p.x - x, p.y - y) + p.r * 1.3)) }
    for (const key of ['x', 'y', 'r']) pool.by.value < .02 ? pool[key].set(goal[key]) : pool[key].to(goal[key])
  }

  /** 从墙上揭谁的那片 */
  take(name) {
    const spot = this.layout?.people[name]
    if (!spot) return
    const goal = { x: spot.x, y: spot.y, r: spot.r }
    for (const [key, spring] of Object.entries(this.seat)) this.filed.value < .02 ? spring.set(goal[key]) : spring.to(goal[key])
  }

  // ---------- 链接、读屏、焦点 ----------

  describe() {
    const { person, file } = this
    for (const [name, { link }] of this.shard) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })
      link.setAttribute('aria-label', `${name}，${this.roles[name]}${chosen ? '，翻开档案' : ''}`)
      link.classList.toggle('chosen', chosen && !file)
    }
    for (const tie of this.tie) tie.button.tabIndex = person && !file && tie.drawn.target ? 0 : -1
    this.shards.inert = this.ties.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    if (file) this.putBack.href = this.href({ person })
  }

  moveFocus(before) {
    if (before.person === this.person && before.file === this.file) return
    this.focusWanted = this.file ? 'file' : this.person ?? 'top'
    if (!this.file) this.settleFocus()
  }

  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    if (wanted === 'file') {
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return          // 还蒙着的时候浏览器不给焦点
      this.focusWanted = null
      return this.sheet.querySelector('h2').focus({ preventScroll: true })
    }
    this.focusWanted = null
    const target = wanted === 'top' ? this.brand : this.shard.get(wanted).link
    if (document.activeElement !== target) target.focus({ preventScroll: true })
  }

  focus() {
    this.focusWanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  // ---------- 指到线 ----------

  listen() {
    const { root } = this
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    let timer = 0
    let near = null
    this.forget = () => clearTimeout(timer)
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(timer)
      timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(tieAt(event.target), [event.clientX, event.clientY]))
    root.addEventListener('pointerleave', () => aim(null))
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(timer)
      this.heatUp(tieAt(event.target))
    })
    this.ties.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)
    })
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人的陶片，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.shard.values()].find(({ link }) => link.contains(target))?.person
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') && this.root.contains(held) ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file || (tie && tie.drawn.target !== 1)) tie = null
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
    const points = Array.from({ length: 25 }, (_, i) => this.along(tie, (i + 1) / 26))
    const near = new Set(this.person ? this.tiesOf(this.person).flatMap(t => [t.a, t.b]) : EVERYONE)
    const pad = (b, by) => [b[0] - by, b[1] - by, b[2] + by, b[3] + by]
    const avoid = [
      ...Object.entries(layout.people).flatMap(([name, p]) => [this.box(p), p.name].map(b => ({ box: pad(b, 6), cost: near.has(name) ? 9 : 6 }))),
      { box: layout.hero.box, cost: 3 }, ...layout.pipers.map(p => ({ box: [p.x - p.h * .5, p.y - p.h * .5, p.x + p.h * .5, p.y + p.h * .5], cost: 1.5 })),
      ...[this.brand, this.nav].map(e => ({ box: [e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight], cost: 6 })),
    ]
    const spot = placeCaption({ points, avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  box({ x, y, r }) {
    return [x - r, y - r, x + r, y + r]
  }

  // ---------- 背面写什么 ----------

  fill(name) {
    const { data, sheet, layout } = this
    const person = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('athenus', name, this.content === name)
    this.content = name
    this.take(name)
    const row = (other, tie, href, more) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(other), make('b', { textContent: other?.name ?? tie.b }), make('span', { textContent: tie.summary }), ...(more ? [make('i', { textContent: more })] : []), arrow()))
    const inside = this.tiesOf(name).sort((a, b) => a.strength - b.strength).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), tie, this.href({ person: other, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === name).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    this.placeList()
    this.drawBehind(name)
    const lists = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${person.full}的档案` }, ...(bio ? [storyOf(bio, data, BIOS._words)] : []), ...lists)
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const heading = make('h2', { textContent: person.name, tabIndex: -1 })
    heading.setAttribute('aria-label', person.full)
    const who = make('div', { className: 'who' }, person.face ? this.hex(person, 'hex large') : make('img', { className: 'large', src: file(`img/clay/face-${SHARDS.indexOf(name)}.webp`), alt: '', draggable: false }), heading,
        make('div', { className: 'facts' }, ...(person.full !== name ? [make('span', { textContent: person.full })] : []), make('span', { textContent: person.fate ?? person.role })), make('p', { textContent: person.why }))
    sheet.replaceChildren(who, make('div', { className: 'scroll' }, list, more('up'), more('down')))
    // 基础档案写在中孔里，人往上让一点；孔太小写不下（手机）就排在介绍前面
    const facts = factsOf(bio)
    if (facts) {
      who.append(facts)
      who.classList.add('full')
      if (layout?.phone || !this.within(facts)) { who.classList.remove('full'); list.prepend(facts) }
    }
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    // 展开以后字变高，盒子跟着长
    const fit = () => { this.placeList(); this.placeList(list.scrollHeight); mark() }
    const rest = foldRows({ rows: [...inside, ...beyond], read, groups: lists, arrow: arrow(), opened: fit })
    if (rest) list.append(rest)
    fit()
    list.scrollTop = read.top
    mark()
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
  }

  /** 这一块字的四个角都在中孔里 */
  within(element) {
    const { file } = this.layout ?? {}
    if (!file) return true
    const [half, low] = [element.offsetWidth / 2, element.offsetParent.offsetTop + element.offsetTop + element.offsetHeight - file.y]
    return Math.hypot(half, low) < file.r * .217
  }

  /** 右边那一列字从哪到哪；want 是字有多高，不给就占满 */
  placeList(want) {
    if (!this.layout) return
    const { width, height } = this.layout
    const [left, top, right, bottom] = listBox(this.layout, want)
    for (const [name, value] of Object.entries({ '--left': left, '--right': width - right, '--top': top, '--bottom': height - bottom })) this.root.style.setProperty(name, `${value}px`)
  }

  /** 陶背左下那幅黑像画。竖窗里画在列表底下，列表到它的上沿为止 */
  drawBehind(name) {
    const { disc, layout } = this
    if (!disc || !layout) return
    drawFigure(name, this.drawing ??= document.createElement('canvas'))
    disc.setArt(this.drawing, layout.art)
  }

  // ---------- 窗口 ----------

  resize(width, height, density) {
    const layout = this.layout = layoutFor(width, height, this.roles)
    const { root } = this
    const { u } = layout
    root.dataset.mode = layout.mode
    root.toggleAttribute('data-phone', layout.phone)
    root.style.setProperty('--u', u)
    root.style.setProperty('--big', `${layout.fonts[0]}px`)
    root.style.setProperty('--small', `${layout.fonts[1]}px`)
    for (const [name, shard] of this.shard) {
      const { x, y, r, name: box, side } = layout.people[name]
      Object.assign(shard.link.style, { left: `${x - r}px`, top: `${y - r}px`, width: `${r * 2}px`, height: `${r * 2}px` })
      Object.assign(shard.label.style, { left: `${box[0] - x + r}px`, top: `${box[1] - y + r}px`, width: `${box[2] - box[0]}px` })
      shard.link.dataset.side = side
    }
    this.routeAll()
    const birds = this.findRoom()
    if (this.mural) {
      this.mural.resize(layout, density, birds)
      this.mural.setRivers(this.tie.map(tie => tie.points))
    } else {
      this.wall.width = width * density
      this.wall.height = height * density
      paint(this.wall.getContext('2d'), null, layout, density, birds)
    }
    if (this.person) this.gather(new Set([this.person, ...this.tiesOf(this.person).flatMap(tie => [tie.a, tie.b])]))
    const { file } = layout
    for (const [name, value] of Object.entries({ '--fx': file.x, '--fy': file.y, '--fr': file.r, '--row': file.row, '--text': layout.text, '--note': layout.small })) root.style.setProperty(name, `${value}px`)
    this.disc?.resize(width, height, density)
    if (this.content) this.fill(this.content)
    if (this.person) this.take(this.person)
    for (const spring of [...Object.values(this.seat), ...Object.values(this.pool)]) spring.set(spring.target)
    if (this.hot) this.placeSay(this.hot)
    this.dirty = true
    this.stamp = ''
    this.apply()
    this.dirty = false
  }

  /** 二十一条线怎么绕：一次全定下来，首屏和点人用同一条，点人时别的缩回去、他的不动 */
  routeAll() {
    lay(this.layout, this.tie).forEach((path, i) => {
      Object.assign(this.tie[i], path)
      this.tie[i].button.dataset.hits = path.hits
    })
    ;[...this.tie].reverse().forEach((tie, i) => { tie.order = i })
  }

  /** 走到 t 的那一点，t 是几成 */
  along({ points }, t) {
    const at = clamp01(t) * (POINTS - 1), i = Math.min(POINTS - 2, Math.floor(at)), f = at - i
    return [mix(points[i][0], points[i + 1][0], f), mix(points[i][1], points[i + 1][1], f)]
  }

  /** 鸟停在空的地方：不碰人、字、线和画里的人像 */
  findRoom() {
    const { layout } = this
    const { u, people, hero, ring, top, width, mode } = layout
    if (mode === 'tall') return []
    const busy = [...Object.values(people).flatMap(p => [[p.x - p.r, p.y - p.r, p.x + p.r, p.y + p.r], p.name]), hero.box, [0, 0, 220 * u, top + 70 * u]]
    const onRing = (x, y, r) => Math.abs(Math.hypot((x - ring.x) / ring.a, (y - ring.y) / ring.b) - 1) * ring.b < ring.half + r + 20 * u
    const lines = this.tie.flatMap(tie => tie.points.filter((_, j) => j % 4 === 0))
    const free = (x, y, r) => !onRing(x, y, r) && y > top + r && busy.every(b => x > b[2] + r || x < b[0] - r || y > b[3] + r || y < b[1] - r) && lines.every(p => Math.hypot(p[0] - x, p[1] - y) > r + 6 * u)
    const found = []
    // 原片里鸟在环里绕着琴声飞，左边的朝右，右边的朝左
    for (const [ax, ay, size, turn] of [[.18, .16, 40, -.1], [-.18, .15, 40, .1], [.30, .52, 38, .15], [-.27, .58, 38, -.12], [.12, .62, 34, -.2], [-.10, .66, 34, .2], [.36, .22, 36, 0], [-.37, .24, 36, .1], [.02, .80, 34, .1]]) {
      const from = [ring.x - ax * 2 * ring.a, ring.y + ay * ring.b]
      let best = null
      for (let i = 0; i < 40; i += 1) {
        const [x, y] = [from[0] + Math.cos(i * 2.4) * i * 3.4 * u, from[1] + Math.sin(i * 2.4) * i * 3.4 * u]
        if (found.length < 5 && free(x, y, size * .95 * u) && found.every(f => Math.hypot(f[0] - x, f[1] - y) > 150 * u)) { best = [x, y]; break }
      }
      if (best) found.push([...best, size * u, turn, ax < 0])
    }
    return found
  }

  // ---------- 每一帧 ----------

  wake() {
    if (this.gone) return
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.turnPages()
    const parts = [this.open, this.filed, this.ink, this.rock, ...this.springs]
    const busy = parts.map(part => part.step(seconds)).some(Boolean) || this.waiting || this.landing
    this.time += seconds
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.linger()
  }

  /** 光慢慢摆到哪了，−1 到 1 上下 */
  get sway() {
    return this.reducedMotion.matches ? 0 : Math.sin(this.time * .42) * .8 + Math.sin(this.time * .19 + 1) * .2
  }

  /** 停下来以后光和水接着走；一有别的动画就由 tick() 接手 */
  linger() {
    if (this.living || this.gone || !this.mural) return
    let last = performance.now()
    const step = now => {
      this.living = 0
      if (this.gone || document.hidden || this.reducedMotion.matches || this.open.value === 0) return
      if (!this.frame && now - last >= REST - 4) {
        this.time += Math.min(.1, (now - last) / 1000)
        last = now
        this.showWall()
        if (this.filed.value === 1) this.applyFile(1)
      } else if (this.frame) last = now
      this.living = requestAnimationFrame(step)
    }
    this.living = requestAnimationFrame(step)
  }

  get springs() {
    return [...Object.values(this.seat), ...Object.values(this.pool), ...[...this.shard.values()].flatMap(s => [s.pale, s.chosen]), ...this.tie.flatMap(t => [t.drawn, t.grown, t.heat])]
  }

  /** 换人：旧字先隐，陶片晃一下，新的字再从中孔往外显 */
  turnPages() {
    const wanted = this.file ? this.person : null
    if (wanted && this.content !== wanted) {
      if (this.filed.value < .02) {
        this.fill(wanted)
      } else if (this.ink.value === 0) {
        this.fill(wanted)
        this.rock.set(0)
        this.rock.to(1)
      }
    }
    const right = wanted && this.content === wanted
    this.ink.to(right && this.filed.value > .72 && this.rock.value > .35 ? 1 : 0)
    this.waiting = Boolean(wanted) && this.ink.target === 0
  }

  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    this.filed.set(this.filed.target)
    this.rock.set(1)
    if (this.file && this.content !== this.person) this.fill(this.person)
    for (const spring of Object.values(this.seat)) spring.set(spring.target)
    this.ink.set(this.file ? 1 : 0)
    this.apply()
    if (fade) for (const layer of [this.ties, this.shards, this.air, this.sheet]) layer.animate([{ opacity: .1 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING          // 换成秒，下面都按秒写
    const filed = this.filed.value
    const graph = 1 - smooth(.03, .30, filed)
    if (!this.mural) this.wall.style.opacity = smooth(0, .4, opened)
    for (const [name, shard] of this.shard) this.applyShard(name, shard, opened, graph)
    for (const tie of this.tie) this.applyTie(tie, opened, graph)
    this.showWall()
    this.applyFile(filed)
    this.brand.style.opacity = smooth(1.0, 1.35, opened)
    this.nav.style.opacity = smooth(1.1, 1.5, opened)
    this.root.classList.toggle('covered', filed > .52)          // 陶片盖到左下角了，那两行字跟着换颜色
    this.putBack.style.opacity = smooth(.50, .60, filed)
  }

  applyShard(name, shard, opened, graph) {
    const { link, body, cast, label, ring } = shard
    const late = .92 + LANDING[name] * .064
    const landed = settle((opened - late) / .26)
    const flying = this.filed.value > .002 && this.content === name && this.disc?.ready
    const seen = clamp01((opened - late) / .09) * (flying ? 0 : graph)
    link.style.visibility = seen > .004 ? 'visible' : 'hidden'
    if (seen <= .004) return
    const lift = shard.chosen.value
    const pale = shard.pale.value
    const scale = mix(1.34, 1, landed) * (1 + .04 * lift)
    body.style.transform = scale === 1 ? '' : `scale(${scale.toFixed(4)}) rotate(${(9 * (1 - landed)).toFixed(2)}deg)`
    // 没关系的退到暗处：颜色褪掉、影子变浅，还看得出是谁
    body.style.opacity = seen * mix(1, .50, pale)
    body.style.filter = pale > .01 ? `saturate(${mix(1, .12, pale).toFixed(2)}) contrast(${mix(1, .62, pale).toFixed(2)}) brightness(${mix(1, 1.16, pale).toFixed(2)})` : ''
    cast.style.opacity = seen * mix(.55, 1, landed) * (1 - pale * .7)
    cast.style.transform = `translate(${(mix(.12, .012 * lift, landed) * 100).toFixed(2)}%, ${(mix(.17, .016 * lift, landed) * 100).toFixed(2)}%)`
    label.style.opacity = smooth(late + .16, late + .42, opened) * graph * mix(1, .46, pale)
    ring.style.opacity = lift
    ring.style.transform = `scale(${mix(.9, 1, lift).toFixed(3)})`
    link.style.zIndex = pale > .5 ? 1 : 3
  }

  applyTie(tie, opened, graph) {
    const come = smooth(1.34 + tie.order * .013, 1.78 + tie.order * .013, opened)
    const drawn = tie.drawn.value * come
    const grown = tie.grown.value
    const shown = drawn * graph > .004 || grown * graph > .004
    tie.button.hidden = !shown
    tie.river = null
    if (!shown) return
    const heat = tie.heat.value
    const seen = graph * (1 + Math.min(0, heat) * .74)
    // 首屏的河从正中往两头长，缩回去也往正中缩；点了人，从他这头长出去、变宽
    const base = [.5 - drawn / 2, .5 + drawn / 2]
    const full = tie.from === tie.a ? [0, grown] : [1 - grown, 1]
    const warm = Math.max(0, heat)
    const spans = grown > .004 ? [[...base, 1 + warm * .22, seen], [...full, 1.30 + warm * .22, seen]] : [[...base, 1 + warm * .22, seen]]
    tie.river = { strong: tie.strong, spans: grown > .996 ? spans.slice(1) : spans, heat: warm, flow: Math.max(grown, warm), way: grown > .5 ? (tie.from === tie.a ? 1 : -1) : 1 }
    const key = `${drawn.toFixed(4)}`
    if (tie.key !== key || this.dirty) {
      tie.key = key
      const d = tie.points.filter((_, j) => { const t = j / (POINTS - 1); return t >= base[0] - .006 && t <= base[1] + .006 }).map(([x, y], j) => `${j ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join('')
      if (d) for (const path of [tie.hit, ...tie.base.children]) path.setAttribute('d', d)
    }
    if (!this.mural) {
      tie.button.style.opacity = seen
      tie.button.style.setProperty('--hot', warm.toFixed(3))
      tie.button.classList.toggle('wide', grown > .5)
    }
  }

  /** 镜头还在路上，或者刚落下还没转成正俯视 */
  get landing() {
    const stage = window.terra?.stage
    return this.open.value < 1 && Boolean(stage?.flight) && stage.diving?.id === this.data.id
  }

  /**
   * 开场时画还平铺在剧场的台面上，跟着推进的镜头走；down 从 0 到 1，镜头转到正上方，画就正对着人。
   * 返回屏幕像素到画上像素的变换，正对着时返回 null
   */
  lookDown(down) {
    const stage = window.terra?.stage
    const inner = stage?.diving
    if (down >= 1 || inner?.id !== this.data.id) return null
    const { star, hero, width, height } = this.layout
    const s = FLOOR.s * FLOOR.hero / hero.h
    const onMap = [s, 0, FLOOR.at[0] + (FLOOR.star[0] - 720) * FLOOR.s - star.x * s, 0, s, FLOOR.at[1] + (FLOOR.star[1] - 450) * FLOOR.s - star.y * s, 0, 0, 1]
    const seen = multiply(groundToView(lifted(stage.camera, inner.roof)), onMap)
    const corners = [[0, 0], [width, 0], [width, height], [0, height]]
    const now = corners.map(([x, y]) => transformPoint(seen, x, y))
    if (now.some(p => !p)) return null
    return invert(fit(width, height, corners.map(([x, y], i) => [mix(now[i][0], x, down), mix(now[i][1], y, down)])))
  }

  /** 墙和墙上的河 */
  showWall() {
    const { mural, pool, open, filed } = this
    if (!mural?.ready || !this.layout) return
    if (filed.value === 1 && this.disc?.ready && this.layout.mode === 'wide' && !mural.dirty && this.shownFile) return          // 档案盖着，墙只露一条边，不用一直画
    const opened = open.value * OPENING
    const calm = this.reducedMotion.matches
    mural.draw({
      spread: opened >= 1.17 ? 1 : opened <= .30 ? 0 : mix(.10, 1, ((opened - .30) / .87) ** .95),
      turn: this.lookDown(smooth(.24, 1.10, opened)),
      pool: { x: pool.x.value, y: pool.y.value, r: pool.r.value, by: pool.by.value * (1 - smooth(0, .3, filed.value)) },
      rivers: this.tie.map(tie => tie.river),
      sway: this.sway, time: calm ? 0 : this.time,
    })
    this.shownFile = filed.value === 1
  }

  /** 飞到几成时陶片在哪、多大、翻了多少 */
  pose(filed) {
    const { file } = this.layout
    const t = filed * FLIGHT
    const grow = smooth(.06, .74, t) ** 1.1
    const swing = smooth(.05, .76, t)
    const after = clamp01((t - .74) / .36)
    const settled = after > 0 ? .10 * Math.sin(after * Math.PI * 2.6) * (1 - after) ** 2 : 0          // 停稳前轻轻晃两下
    const rock = this.rock.value < 1 ? .15 * Math.sin(this.rock.value * Math.PI * 2) * (1 - this.rock.value) : 0
    const { x, y, r } = this.seat
    return {
      x: mix(x.value, file.x, grow), y: mix(y.value, file.y, grow), r: Math.exp(mix(Math.log(r.value || 1), Math.log(file.r), grow)),
      turn: Math.PI * TURNS * swing + settled + rock, tilt: settled + rock, lean: .42 * Math.sin(Math.PI * swing),
      lift: Math.max(smooth(0, .12, t) * (1 - smooth(.6, .95, t)), .30 * smooth(.6, .95, t)),
    }
  }

  applyFile(filed) {
    const { sheet, disc, air, layout } = this
    const ink = this.ink.value * smooth(.70, .78, filed)
    const bare = !disc?.ready
    const visible = ink > .001 || (bare && filed > .01)
    sheet.style.visibility = visible ? 'visible' : 'hidden'
    this.wash.style.visibility = visible && !bare ? 'visible' : 'hidden'
    this.wash.style.opacity = ink
    if (this.focusWanted === 'file' && this.file) this.settleFocus()
    if (disc) air.style.visibility = filed > .002 ? 'visible' : 'hidden'
    if (filed <= .002) return
    const pose = this.pose(filed)
    if (visible) {
      sheet.style.opacity = bare ? filed : 1
      const reach = ink * Math.hypot(layout.width, layout.height) * 1.02
      sheet.style.maskImage = ink < 1 && !bare ? `radial-gradient(circle at ${layout.file.x}px ${layout.file.y}px, #000 ${(reach - 40).toFixed(0)}px, transparent ${(reach + 60).toFixed(0)}px)` : ''
      sheet.style.transform = Math.abs(pose.tilt) > 1e-4 ? `perspective(2600px) rotateY(${pose.tilt.toFixed(5)}rad)` : ''
    }
    if (!disc) return
    const person = this.people.get(this.content)
    const stamp = `${filed} ${this.rock.value} ${this.content} ${disc.ready} ${disc.faces.has(this.content)} ${disc.sides.get(this.content)?.sharp} ${pose.x} ${pose.y} ${layout.width} ${layout.height} ${this.sway.toFixed(3)}`
    if (stamp === this.stamp) return
    this.stamp = stamp
    disc.draw({ ...pose, name: this.content, face: person?.face ? this.content : null, sway: this.sway * smooth(.9, 1, filed) })
  }

  destroy() {
    this.gone = true
    this.forget()
    cancelAnimationFrame(this.frame)
    cancelAnimationFrame(this.living)
    this.mural?.destroy()
    this.disc?.destroy()
    this.root.replaceChildren()
  }
}
