// 阿卡胡拉：俯瞰雨林和大瀑布，五拨人各占一处、各挂一面旗。点一个人，云影盖下来，只有和他有关系的几处还照着太阳；再点，走到他那面旗跟前，旗上写他是谁，旁边是他全部的关系。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js。画面是 forest.js 用显卡画的，头像、字、链接是网页元素，跟着同一个镜头走。
import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { EMBLEMS } from './emblems.js'
import { Forest, TRIBES } from './forest.js'
import { layoutFor, toWindow } from './layout.js'
import { wander } from './path.js'
import { SCENE } from './scene.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const IDLE = 1000 / 30                 // 停稳以后瀑布和云影一秒走三十格就够，省电
const PATIENCE = 2500                  // 直接打开时图还没到，最多等这么久再开场
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENS = 1.9                      // 从树冠里抬起头来几秒
const LEAVES = .62                     // 扎回去几秒
const SHADES = 1.0                     // 云影盖过整片雨林几秒；散开快一点
const CLEARS = .7
const FILES = 1.35                     // 走到旗跟前几秒；退回去
const FILES_BACK = .95
const DEEP = [.286, .318, .224]        // 推进来停住的那片深绿
// 没有官方头像的人：六边形里放他那一拨的记号
const SIGNS = { senran: { ground: '#16120a', body: '#f2c500', head: '#a9a494' }, inam: { ground: '#23252a', squares: '#f6f6f4', gold: '#f2a31f', holes: '#23252a' } }

const BIOS = await loadBios('acahualla')          // 每个人的介绍，见 docs/人物档案/做法.md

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
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
const file = name => new URL(name, import.meta.url).href
const put = (cache, key, value, write) => {
  if (cache[key] === value) return
  cache[key] = value
  write(value)
}
const ease = t => t * t * t * (t * (t * 6 - 15) + 10)
let ids = 0

export const mount = options => new Acahualla(options)

class Acahualla {
  /** root 是外壳给的空容器；href 把 { person, file } 或 { place, person } 变成链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(person => [person.name, person]))
    this.person = null
    this.file = false
    this.hot = null                    // 指着哪条线
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.breath = 0                    // 停稳以后瀑布和云的那一轮。它转着不算还在动
    this.lastTime = 0
    this.time = 40                     // 瀑布、云走到第几秒
    this.paths = new Map()             // 谁 → 他的线怎么绕
    this.open = new Run(0, OPENS, LEAVES)
    this.shade = new Run(0, SHADES, CLEARS)
    this.filed = new Run(0, FILES, FILES_BACK)
    this.page = new Run(1, .36, .18)   // 档案里的字露出几成；换人时先收再出
    this.hoist = new Run(1, .85)       // 换到另一族：旧旗升上去、新旗放下来，走到几成
    this.lit = TRIBES.map(() => new Spring(0, 6))
    this.content = null                // 档案里现在写的是谁
    this.flags = [null, null]          // 现在挂着的旗、刚换下去的旗
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(this.stage = make('div', { className: 'stage' },
      this.still = make('div', { className: 'still', hidden: true }, make('i'), make('i'), make('i'), make('div', { className: 'banner' })),
      this.canvas = make('canvas', { className: 'forest', ariaHidden: 'true' }),
      this.camera = make('div', { className: 'camera' }),
      this.bonds = make('div', { className: 'bonds' }),
      this.sheet = make('article', { className: 'file' }),
      this.mug = make('div', { className: 'mug', ariaHidden: 'true' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.nav = make('nav', { className: 'ways' })))
    this.putBack = make('a', { className: 'leave' }, back(), '回到地图')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.tribe = new Map(SCENE.wide.names.map(({ id, name, note }) => {
      const element = make('h2', { className: 'tribe', textContent: name })
      if (note) element.append(make('span', { textContent: note }))
      this.camera.append(element)
      return [id, { element, last: {} }]
    }))
    this.face = new Map(data.people.map((person, i) => {
      const hex = this.hex(person)
      const ring = draw('path', { d: hexagon([0, 0, 100, 115.47]), class: 'chosen' })
      hex.append(ring, draw('path', { d: hexagon([-8, -9.2, 108, 124.7]), class: 'focus' }))
      const role = make('i', { textContent: person.role ?? '' })
      const link = make('a', { className: 'face', draggable: false }, hex, make('b', { textContent: person.name }), role)
      this.camera.append(link)
      return [person.name, { link, hex, ring, role, late: (i * .37) % 1, pale: new Spring(0, 12), chosen: new Spring(0, 14), last: {} }]
    }))
    this.camera.append(this.bonds)
    this.tie = data.ties.map((tie, i) => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [line, hit] = [draw('path', { class: 'line', pathLength: 1 }), draw('path', { class: 'hit' })]
      button.append(draw('svg', { 'aria-hidden': 'true' }, line, hit))
      this.bonds.append(button)
      return { ...tie, button, line, hit, seed: 1 + i * 3.7, drawn: new Spring(0, 7), heat: new Spring(0, 16), from: tie.a, hits: 0, last: {} }
    })
    this.last = {}
    this.asked = performance.now()
    this.forest = Forest.create(this.canvas, () => { this.apply(); this.wake() })
    if (this.forest) this.forest.onLost = () => this.plain()
    else this.plain()
    this.seen = () => (document.hidden ? this.rest() : this.stir())
    document.addEventListener('visibilitychange', this.seen)
    this.listen()
  }

  /** 六边形：有官方头像的放头像；没有的放他那一拨的徽记，际崖城的人铺满门票上的黄三角；外面又没有头像的留空 */
  hex(person) {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    const id = `acahualla-${ids += 1}`
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })))
    const inside = draw('g', { 'clip-path': `url(#${id})` })
    picture.append(inside)
    const key = person?.section
    if (person?.face) inside.append(draw('image', { href: file(`people/${encodeURIComponent(person.name)}.webp`), x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice' }))
    else if (key === 'durin') {
      let d = ''
      for (let row = 0; row < 5; row += 1) for (let i = -1; i < 5; i += 1) d += `M${i * 26 + (row % 2) * 13 - 3} ${row * 23 + 21}h24l-12 -20Z`
      inside.append(draw('path', { d: outer, fill: '#1c2c7c' }), draw('path', { d, fill: '#ffd21f' }))
    } else if (SIGNS[key]) {
      const { size: [w, h], parts } = EMBLEMS[key]
      const scale = 74 / w
      inside.append(draw('path', { d: outer, fill: SIGNS[key].ground }), draw('g', { transform: `translate(${50 - w * scale / 2} ${57.7 - h * scale / 2}) scale(${scale})` },
        ...parts.map(({ role, d }) => draw('path', { d, 'fill-rule': 'evenodd', fill: SIGNS[key][role] }))))
    } else inside.append(draw('path', { d: outer, class: 'unknown' }))
    inside.append(draw('path', { d: outer, class: 'edge' }))
    return picture
  }

  /** 没有显卡画布：现成的整张图换着用，关系线改成网页里的线，别的照旧 */
  plain() {
    this.forest = null
    this.canvas.hidden = true
    this.still.hidden = false
    this.root.dataset.plain = ''
    if (this.layout) { this.placeStill(); this.apply() }
  }

  placeStill() {
    const { mode, s, view, file: { jungle, flag } } = this.layout
    const { frame: [x, y, w, h] } = SCENE[mode]
    const [day, shade, far, banner] = this.still.children
    for (const [element, name] of [[day, 'still-day'], [shade, 'still-shade']]) Object.assign(element.style, { backgroundImage: `url(${file(`img/${mode}-${name}.webp`)})`, inset: 'auto', left: `${(x - view[0]) * s}px`, top: `${(y - view[1]) * s}px`, width: `${w * s}px`, height: `${h * s}px` })
    Object.assign(far.style, { backgroundImage: `url(${file(`img/jungle-${mode}.webp`)})`, inset: 'auto', left: `${jungle[0]}px`, top: `${jungle[1]}px`, width: `${jungle[2]}px`, height: `${jungle[3]}px` })
    Object.assign(banner.style, { left: `${flag[0]}px`, top: `${flag[1]}px`, width: `${flag[2]}px`, height: `${flag[3]}px` })
  }

  // ---------- 外壳叫的 ----------

  /** 现在该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file: wanted = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    const calm = instant || this.reducedMotion.matches
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(wanted && this.person)
    this.cancelHover()
    this.heatUp(null)
    this.retarget(calm)
    this.describe()
    if (calm) this.jump()
    if (calm && !instant) this.stage.animate([{ opacity: .2 }, { opacity: 1 }], 150)
    this.wake()
    if (before.person === this.person && before.file === this.file) return
    if (this.file) this.hold()
    this.root.toggleAttribute('data-filed', this.file)
    this.focusWanted = this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  /** 手机上整片雨林左右滑着看，档案铺在眼下看得见的那一块上：滑到哪，档案那一层就往右挪多少 */
  hold() {
    const { layout } = this
    const slide = layout?.small ? this.root.scrollLeft : 0
    if (!layout || slide === this.slide) return
    const by = slide - (this.slide ?? 0)
    this.slide = slide
    const { flag, cloth, face } = layout.file
    flag[0] += by; face[0] += by; cloth[0] += by; cloth[2] += by
    this.sheet.style.translate = `${slide}px 0`
    this.nav.style.setProperty('--slide', `${slide}px`)
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) this.open.set(1)
    this.apply()
    this.wake()
  }

  /** 从哪儿退都是扎回树冠里 */
  exit() {
    this.open.to(0)
    this.cancelHover()
    this.heatUp(null)
    this.rest()
    if (this.reducedMotion.matches) this.open.set(1)
    this.wake()
  }

  focus() {
    this.focusWanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  resize(width, height, density = 1) {
    const layout = this.layout = layoutFor(width, height)
    const { mode, s, r, file: plan } = layout
    Object.assign(this.stage.style, { width: `${layout.width}px`, height: `${layout.height}px` })
    this.stage.classList.toggle('tall', layout.tall)
    this.stage.classList.toggle('small', layout.small)
    this.slide = 0
    this.sheet.style.translate = ''
    this.nav.style.removeProperty('--slide')
    if (this.file) this.hold()
    for (const [name, value] of Object.entries({ '--s': s, '--r': `${r}px`, '--u': plan.u, '--read': `${plan.read}px`, '--small': `${plan.small}px` })) this.stage.style.setProperty(name, value)
    this.nav.style.bottom = `${layout.low}px`
    for (const [name, { link }] of this.face) {
      const [x, y] = toWindow(SCENE[mode].seats[name], layout)
      Object.assign(link.style, { left: `${Math.round(x)}px`, top: `${Math.round(y)}px` })
    }
    for (const { id, at } of SCENE[mode].names) {
      const [x, y] = toWindow(at, layout)
      Object.assign(this.tribe.get(id).element.style, { left: `${Math.round(x)}px`, top: `${Math.round(y)}px` })
    }
    this.mug.style.width = `${plan.face[2] * 1.732}px`
    this.forest?.resize(layout.width, layout.height, density, mode)
    if (!this.forest) this.placeStill()
    if (this.content) this.placeFile()
    this.paths.clear()
    for (const tie of this.tie) { this.cutThread(tie); tie.curve = null }
    if (this.person) this.routeTies()
    if (this.hot) this.placeSay(this.hot)
    this.prepare()
    this.apply()
    this.wake()
  }

  destroy() {
    this.ended = true
    clearTimeout(this.timer)
    cancelAnimationFrame(this.frame)
    this.rest()
    document.removeEventListener('visibilitychange', this.seen)
    this.forest?.destroy()
    this.root.replaceChildren()
  }

  // ---------- 换到哪个画面 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  linkOf(name) {
    return this.face.get(name)?.link ?? null
  }

  sectionOf(name) {
    return this.people.get(name).section
  }

  retarget(calm) {
    const { person } = this
    const mine = person ? this.tiesOf(person) : []
    const near = this.near = new Set([person, ...mine.flatMap(tie => [tie.a, tie.b])].filter(Boolean))
    const places = new Set([...near].map(name => this.sectionOf(name)))
    const fresh = this.shade.value === 0
    this.shade.to(person ? 1 : 0)
    this.filed.to(this.file ? 1 : 0)
    if (person) TRIBES.forEach((key, i) => (fresh ? this.lit[i].set(places.has(key) ? 1 : 0) : this.lit[i].to(places.has(key) ? 1 : 0)))
    for (const [name, face] of this.face) {
      face.pale.to(person && !near.has(name) ? 1 : 0)
      face.chosen.to(name === person ? 1 : 0)
    }
    for (const tie of this.tie) {
      const on = mine.includes(tie)
      if (on && !tie.on) {
        tie.wait = calm ? 0 : fresh ? .30 : .06          // 云影先走一步，线再刷出来
        if (tie.drawn.value < .02) tie.from = person
      }
      tie.on = on
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 7.5 : 6.4) : 17
    }
    if (person && this.layout) this.routeTies()
    if (this.file) this.forest?.hang(this.sectionOf(person), this.layout?.mode ?? 'wide')
    else if (person && this.layout) this.forest?.hang(this.sectionOf(person), this.layout.mode)          // 点了人就先把他那面旗取好
  }

  /** 链接、读屏、键盘走得到哪 */
  describe() {
    const { person, file: filed } = this
    for (const [name, { link, role }] of this.face) {
      const chosen = name === person
      const { role: text = '' } = this.people.get(name)
      link.href = this.href({ person: name, file: chosen })                      // 再点一次就是走到旗跟前
      link.setAttribute('aria-label', [name, text, chosen && '打开档案'].filter(Boolean).join('，'))
      link.classList.toggle('chosen', chosen)
      role.replaceChildren(...(chosen ? ['档案', arrow()] : [text]))
    }
    for (const tie of this.tie) {
      const on = tie.on && !filed
      if (tie.on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
      tie.button.classList.toggle('on', on)
    }
    this.camera.inert = filed
    this.sheet.inert = !filed
    this.putBack.hidden = !filed
    if (person) this.putBack.href = this.href({ person })
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他。字还没露出来时浏览器不给焦点，等一等 */
  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    if (wanted === 'file') {
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return
      this.focusWanted = null
      return this.sheet.querySelector('h2').focus({ preventScroll: true })
    }
    this.focusWanted = null
    const target = wanted === 'top' ? this.brand : this.face.get(wanted).link
    if (document.activeElement !== target) target.focus({ preventScroll: true })
  }

  // ---------- 线 ----------

  /** 名字、头衔占的框，窗口像素 */
  labelBox(name) {
    const [x, y] = toWindow(SCENE[this.layout.mode].seats[name], this.layout)
    const { r } = this.layout
    const { link } = this.face.get(name)
    const words = [...link.children].slice(1)
    const wide = Math.max(...words.map(word => word.offsetWidth)) / 2 + 1
    const low = words.reduce((sum, word) => sum + word.offsetHeight, 0)
    return [x - wide, y + r, x + wide, y + low]
  }

  faceBox(name) {
    const [x, y] = toWindow(SCENE[this.layout.mode].seats[name], this.layout)
    const { r } = this.layout
    const label = this.labelBox(name)
    return [Math.min(x - r * .866, label[0]), y - r, Math.max(x + r * .866, label[2]), label[3]]
  }

  tribeBox(id) {
    const { element } = this.tribe.get(id)
    const [x, y] = toWindow(SCENE[this.layout.mode].names.find(name => name.id === id).at, this.layout)
    return [x - element.offsetWidth / 2, y, x + element.offsetWidth / 2, y + element.offsetHeight]
  }

  boxOf(element) {
    if (!element.offsetWidth) return null
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  /** 这个人的线各怎么绕，算过的记着，窗口变了重算。few：这次最多算几条，没算完返回 null，下次接着算 */
  pathsOf(person, few = Infinity) {
    const mine = this.tiesOf(person).sort((a, b) => a.strength - b.strength)
    if (!this.paths.has(person)) this.paths.set(person, new Map())
    const paths = this.paths.get(person)
    if (paths.size === mine.length) return paths
    const { layout } = this
    const { r, width, height } = layout
    const spot = name => ({ at: toWindow(SCENE[layout.mode].seats[name], layout), r, box: this.labelBox(name) })
    const grow = ([a, b, c, d], by) => [a - by, b - by, c + by, d + by]
    const heads = new Map([...this.face.keys()].map(name => { const { at: [x, y], box } = spot(name); return [name, [grow([x - r * .866, y - r, x + r * .866, y + r], 5), grow(box, 3)]] }))
    const tags = [...this.tribe.keys()].map(id => grow(this.tribeBox(id), 4))
    const corners = [this.boxOf(this.brand), this.boxOf(this.nav)].filter(Boolean)
    for (const tie of mine) {
      if (paths.has(tie)) continue
      if (few-- <= 0) return null
      const other = tie.a === person ? tie.b : tie.a
      const blocks = [...[...heads].filter(([name]) => name !== person && name !== other).flatMap(([, boxes]) => boxes), ...tags]
      paths.set(tie, wander(spot(person), spot(other), { blocks, soft: corners, view: [22, 22, width - 22, height - 22] }))
    }
    return paths
  }

  /** 趁空把每个人的线先算好，点下去就不用等；动效正在跑时让开 */
  prepare() {
    const next = [...this.people.keys()].find(name => (this.paths.get(name)?.size ?? 0) < this.tiesOf(name).length)
    if (!next || this.preparing) return
    this.preparing = true
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    idle(() => {
      this.preparing = false
      if (!this.root.isConnected) return
      if (this.frame) return setTimeout(() => this.prepare(), 80)
      this.pathsOf(next, 1)
      this.prepare()
    })
  }

  cutThread(tie) {
    if (tie.thread) this.forest?.cut(tie.thread)
    tie.thread = null
  }

  /** 首尾按“从谁身上长出去”来排：换人时留着的那条线不倒过来重画 */
  routeTies() {
    const { s, view } = this.layout
    for (const [tie, { points, hits }] of this.pathsOf(this.person)) {
      if (tie.curve === points) continue
      if (tie.curve && tie.drawn.value > .5) continue                           // 正显着的那条，绕法不变
      const line = tie.from === this.person ? points : [...points].reverse()
      Object.assign(tie, { curve: points, points: line, hits })
      this.cutThread(tie)
      if (this.forest && line.length > 2) tie.thread = this.forest.thread(line.map(([x, y]) => [x / s + view[0], y / s + view[1]]))
      const d = line.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join('')
      tie.line.setAttribute('d', d)
      tie.hit.setAttribute('d', d)
    }
  }

  // ---------- 指到线 ----------

  cancelHover() {
    this.hoverNear = null
    clearTimeout(this.timer)
  }

  listen() {
    const { root } = this
    const tieAt = target => (target instanceof Element && !this.file ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    const focused = () => (document.activeElement?.matches(':focus-visible') ? tieAt(document.activeElement) : null)
    const where = event => { const box = this.stage.getBoundingClientRect(); return [event.clientX - box.left, event.clientY - box.top] }
    const aim = (tie, point) => {
      if (tie === this.hoverNear) return
      this.hoverNear = tie
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.heatUp(tie ?? focused(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(tieAt(event.target), where(event)))
    root.addEventListener('pointerleave', () => aim(null))
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      this.cancelHover()
      this.heatUp(tieAt(event.target))
    })
    this.bonds.addEventListener('click', event => this.heatUp(tieAt(event.target), event.detail ? where(event) : undefined))          // 触屏没有悬停，点一下出字
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return this.person && other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  heatUp(tie, point) {
    if (this.file || !tie?.on) tie = null
    this.hot = tie
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie, point)
    this.wake()
  }

  placeSay(tie, near) {
    const { layout, say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => tie.points[Math.round((i + 1) / 26 * (tie.points.length - 1))])
    const avoid = [
      ...[...this.face].map(([name, { pale }]) => ({ box: this.faceBox(name), cost: pale.target ? .5 : 9 })), ...[...this.tribe.keys()].map(id => ({ box: this.tribeBox(id), cost: 4 })),
      ...[this.brand, this.nav].map(element => this.boxOf(element)).filter(Boolean).map(box => ({ box, cost: 5 })),
      ...points.map(([x, y]) => ({ box: [x - 5, y - 5, x + 5, y + 5], cost: 1.2 })),          // 别盖住自己说的那条线
    ]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [12, 26, 46, 74, 110, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 档案 ----------

  fill(name) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('acahualla', name, this.content === name)
    this.content = name
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), arrow()))
    const inside = this.tiesOf(name).sort((a, b) => a.strength - b.strength).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).map(tie => row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const lines = [me.full !== name && me.full, [this.data.sections[me.section].name, me.role].filter(Boolean).join('　')].filter(Boolean)
    const ties = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const facts = factsOf(bio)
    // 基础档案、介绍、关系在同一个盒子里往下滚
    const tale = [...(facts ? [facts] : []), ...(bio ? [storyOf(bio, this.data, BIOS._words)] : [])]
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups: ties, arrow: arrow(), opened: () => this.mark() })
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${me.full}的档案` }, ...tale, make('div', { className: 'ties' }, ...ties), ...(rest ? [rest] : []))
    const more = [-1, 1].map(way => make('button', { className: `more ${way < 0 ? 'up' : 'down'}`, type: 'button', tabIndex: -1, ariaHidden: 'true', onclick: () => list.scrollBy({ top: way * list.clientHeight * .6, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }) },
      draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16 }, draw('path', { d: way < 0 ? 'M3 10l5-5 5 5' : 'M3 6l5 5 5-5' }))))
    this.sheet.className = `file ${me.section}`
    this.sheet.replaceChildren(
      this.dim = make('div', { className: 'dim', ariaHidden: 'true' }),          // 字底下压暗一点，浅的那片林子上才读得清；旗不压
      this.who = make('div', { className: 'who' }, make('h2', { textContent: name, tabIndex: -1 }), make('div', { className: 'post' }, ...lines.map(text => make('span', { textContent: text })))),
      this.why = make('p', { className: 'why' }, ...me.why.split(/(?<=[，。；、])/).map(part => make('span', { textContent: part }))),          // 一小句一小句折行，不把词拆开
      this.scroll = make('div', { className: 'scroll' }, list, ...more))
    this.rows = [...tale, ...list.querySelectorAll('li'), ...(rest ? [rest] : [])]          // 一样一样走进来
    this.mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; this.mark() }, { passive: true })
    this.mug.replaceChildren(this.hex(me))
    const { top } = read
    if (this.layout) this.placeFile()
    list.scrollTop = top
    this.mark()
  }

  /** 旗上的字、介绍和名单摆在哪 */
  placeFile() {
    const { file: { who, why, list, cloth }, tall } = this.layout
    const from = cloth[2] - (this.slide ?? 0)
    this.dim.style.maskImage = [`linear-gradient(90deg, transparent ${from}px, rgb(0 0 0 / .5) ${mix(from, tall ? who.left : list.left, .6)}px, #000 ${(tall ? who.left : list.left) + 20}px)`, ...(tall ? [`linear-gradient(180deg, transparent ${list.top - 34}px, #000 ${list.top + 20}px)`] : [])].join(', ')
    for (const [element, box] of [[this.who, who], [this.why, why]]) Object.assign(element.style, { left: `${box.left}px`, top: `${box.top}px`, width: `${box.width}px` })
    Object.assign(this.scroll.style, { left: `${list.left}px`, right: `${list.right}px`, top: `${list.top}px`, bottom: `${list.bottom}px` })
    this.mark()
  }

  /** 档案里写谁、挂谁家的旗：还没露出来就直接写好；已经露着就先把字收了再换 */
  turnPages() {
    const wanted = this.file ? this.person : null
    if (!wanted) {
      if (this.content) this.page.to(1)
      return
    }
    if (this.content !== wanted) {
      if (this.filed.value < .30) {
        this.fill(wanted)
        this.page.set(1)
        this.raise(false)
      } else {
        this.page.to(0)
        if (this.page.value === 0) {
          this.fill(wanted)
          this.raise(true)
        }
      }
    }
    if (this.content === wanted && (this.hoist.value > .55 || this.hoist.still)) this.page.to(1)
  }

  /** 换旗。swap：旧的升上去，新的放下来 */
  raise(swap) {
    const key = this.sectionOf(this.content)
    if (this.flags[0] === key) return
    this.flags = [key, swap ? this.flags[0] : null]
    this.hoist.set(swap ? 0 : 1)
    this.hoist.to(1)
    if (this.layout) this.forest?.hang(key, this.layout.mode)
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [...this.lit, ...[...this.face.values()].flatMap(face => [face.pale, face.chosen]), ...this.tie.map(tie => tie.heat)]
  }

  get runs() {
    return [this.shade, this.filed, this.page, this.hoist]
  }

  wake() {
    if (this.ended) return
    this.rest()
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    // 图齐了才开场：直接打开、刷新的时候，不对着一片深绿把开场演完
    const waiting = Boolean(this.forest && !this.forest.loaded && this.open.target && this.open.value < 1 && performance.now() - this.asked < PATIENCE)
    let busy = waiting
    this.turnPages()
    for (const part of [...(waiting ? [] : [this.open]), ...this.runs, ...this.springs]) busy = part.step(seconds) || busy
    for (const tie of this.tie) {
      if (tie.wait > 0) { tie.wait -= seconds; busy = true } else busy = tie.drawn.step(seconds) || busy
    }
    this.flow(seconds)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.stir()
  }

  /** 不演，直接到最后的样子 */
  jump() {
    for (const spring of this.springs) spring.set(spring.target)
    for (const tie of this.tie) { tie.wait = 0; tie.drawn.set(tie.drawn.target) }
    if (this.file && this.content !== this.person) {
      this.fill(this.person)
      this.raise(false)
    }
    this.page.to(1)
    for (const run of this.runs) run.set(run.target)
    this.apply()
  }

  /** 瀑布、云、旗往前走一点 */
  flow(seconds) {
    if (!this.reducedMotion.matches) this.time += seconds
  }

  /** 停稳以后，瀑布、云影、旗、鸟接着动。窗口看不见时停下 */
  stir() {
    if (this.breath || this.frame || this.ended || document.hidden || this.reducedMotion.matches || !this.forest?.loaded || this.open.value < 1) return
    let last = 0
    this.forest.stock(this.layout.mode)                                          // 趁空把五面旗先取好
    const beat = now => {
      this.breath = requestAnimationFrame(beat)
      if (last && now - last < IDLE - 3) return
      this.flow(last ? Math.min(.1, (now - last) / 1000) : 0)
      last = now
      this.paint()
    }
    this.breath = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.breath)
    this.breath = 0
  }

  /** 现在镜头看得见设计稿的哪一块：开场从树冠里抬起来，看档案时朝他那面旗走过去 */
  lookAt() {
    const { layout } = this
    const { view: full, wood, mode, s } = layout
    const lift = ease(this.open.value)
    const w = Math.max(wood[2], wood[3] * full[2] / full[3])
    const start = [wood[0] + wood[2] / 2 - w / 2, wood[1] + wood[3] / 2 - w * full[3] / full[2] / 2, w]
    const zoom = Math.exp(mix(Math.log(start[2]), Math.log(full[2]), lift))
    const slid = (full[2] - zoom) / (full[2] - start[2])
    let view = [mix(full[0], start[0], slid), mix(full[1], start[1], slid), zoom, zoom * full[3] / full[2]]
    const rush = this.content ? smooth(0, .74, this.filed.value) ** 1.25 : 0
    let hung = null
    if (this.content) {
      // 旗杆那一头对着旗杆那一头走：画面里远处那面旗一路放大到跟前这面这么高
      const [fx, fy, , fh] = SCENE[mode].flags[this.sectionOf(this.content)]
      const { cloth } = layout.file
      const big = ((cloth[3] - cloth[1]) / (fh * s)) ** rush
      const [x, y] = toWindow([fx, fy], { s, view: full })
      const go = (big - 1) / ((cloth[3] - cloth[1]) / (fh * s) - 1)
      const [tx, ty] = [mix(x, (cloth[0] + cloth[2]) / 2, go), mix(y, cloth[1], go)]                                // 旗顶边正中这会儿在窗口哪里
      if (rush > 0) view = [fx - tx / s / big, fy - ty / s / big, full[2] / big, full[3] / big]
      hung = { at: [tx, ty], tall: fh * s * big }
    }
    return { view, rush, lift, hung }
  }

  apply() {
    if (!this.layout) return
    const { layout, camera, last } = this
    const { view, rush, lift, hung } = this.lookAt()
    Object.assign(this, { view, hung, closeness: rush })
    const opened = this.open.value
    const filed = this.filed.value
    // 头像和字跟着同一个镜头走
    const k = layout.view[2] / view[2]
    const move = Math.abs(k - 1) < 1e-6 ? '' : `translate3d(${((layout.view[0] - view[0]) * layout.s * k).toFixed(2)}px, ${((layout.view[1] - view[1]) * layout.s * k).toFixed(2)}px, 0) scale(${k.toFixed(5)})`
    put(last, 'move', move, v => { camera.style.transform = v })
    const crowd = 1 - smooth(0, .20, filed)
    put(last, 'crowd', +crowd.toFixed(4), v => { camera.style.opacity = v })
    put(last, 'camera', crowd > 0 && opened > .4 ? 'visible' : 'hidden', v => { camera.style.visibility = v })
    put(last, 'bonds', lift === 1 ? '' : 'hidden', v => { this.bonds.style.visibility = v })
    for (const [name, face] of this.face) this.applyFace(face, name, opened, filed)
    for (const [id, { element, last: own }] of this.tribe) {
      const dim = this.lit[TRIBES.indexOf(id)].value
      put(own, 'op', +(smooth(.70, .92, opened) * mix(1, mix(.40, 1, dim), this.shade.value)).toFixed(3), v => { element.style.opacity = v })
    }
    for (const tie of this.tie) this.applyTie(tie)
    this.applyFile(filed, opened)
    const words = smooth(.72, 1, opened)
    put(last, 'brand', +(words * (1 - smooth(0, .22, filed))).toFixed(4), v => { this.brand.style.opacity = v })
    put(last, 'brandSeen', filed < .22 ? 'visible' : 'hidden', v => { this.brand.style.visibility = v })
    put(last, 'nav', +words.toFixed(4), v => { this.nav.style.opacity = v })
    if (!this.forest) {
      const [day, shade, far, banner] = this.still.children
      const zoom = k === 1 ? '' : `translate(${(layout.view[0] - view[0]) * layout.s * k + (k - 1) * parseFloat(day.style.left)}px, ${(layout.view[1] - view[1]) * layout.s * k + (k - 1) * parseFloat(day.style.top)}px) scale(${k})`
      for (const element of [day, shade]) Object.assign(element.style, { transform: zoom, transformOrigin: '0 0' })
      shade.style.opacity = this.shade.value
      far.style.opacity = smooth(.34, .66, filed)
      banner.style.opacity = smooth(.50, .80, filed)
      if (this.flags[0]) banner.style.backgroundImage = `url(${file(`img/flag-${this.flags[0]}.webp`)})`
    }
    this.paint()
  }

  applyFace({ link, hex, ring, late, pale, chosen, last }, name, opened, filed) {
    const come = settle((opened - .56 - late * .14) / .24)
    put(last, 'op', +(clamp01(come * 1.6) * mix(1, .42, pale.value)).toFixed(3), v => { link.style.opacity = v })
    put(last, 'pose', come < 1 ? `translateY(${((1 - come) * 14).toFixed(1)}px)` : '', v => { link.style.transform = v })
    put(last, 'off', pale.value > .5, v => link.classList.toggle('off', v))
    put(last, 'ring', +chosen.value.toFixed(3), v => { ring.style.opacity = v })
    put(last, 'lifted', filed > 0 && name === this.content ? 'hidden' : '', v => { hex.style.visibility = v })          // 打开档案时他的头像提到最上面一层去了
  }

  applyTie(tie) {
    const { drawn: { value }, last } = tie
    put(last, 'hidden', !tie.on && value < .004, v => { tie.button.hidden = v })
    if (this.forest) return
    tie.line.style.strokeDasharray = '1 1'
    tie.line.style.strokeDashoffset = 1 - value
    tie.line.style.opacity = tie.on ? 1 + Math.min(0, tie.heat.value) * .5 : value
  }

  applyFile(filed, opened) {
    const { sheet, mug, page, layout, last } = this
    const there = smooth(.35, .75, opened)
    const text = smooth(.70, .94, filed) * page.value * there
    put(last, 'sheet', text > .001 ? 'visible' : 'hidden', v => { sheet.style.visibility = v })
    if (this.focusWanted === 'file' && this.file) this.settleFocus()
    if (text > .001 && this.rows) {
      this.who.style.opacity = this.why.style.opacity = text
      this.dim.style.opacity = text
      const time = Math.min((filed - .72) * FILES, page.value * .7)
      const gap = Math.min(.018, .11 / this.rows.length)          // 行再多，走到旗跟前时也都站定了
      this.rows.forEach((row, i) => {
        const come = settle((time - i * gap) / .26)
        row.style.opacity = come * there
        row.style.transform = come < 1 ? `translateX(${((1 - come) * 18).toFixed(1)}px)` : ''
      })
    }
    // 头像单独一层：从他站的地方走到旗上，镜头冲过去时它一直看得见
    put(last, 'mug', filed > 0 && this.content ? 'visible' : 'hidden', v => { mug.style.visibility = v })
    if (filed > 0 && this.content) {
      const [hx, hy] = toWindow(SCENE[layout.mode].seats[this.content], layout)
      const [x, y, r] = layout.file.face
      const go = smooth(.04, .86, filed)
      const scale = mix(layout.r / r, 1, go)
      mug.style.transform = `translate(${(mix(hx, x, go) - r * scale * .866).toFixed(2)}px, ${(mix(hy, y, go) - r * scale).toFixed(2)}px) scale(${scale.toFixed(4)})`
      mug.style.opacity = (filed > .95 ? page.value : 1) * there
    }
  }

  /** 旗这会儿挂在窗口哪里（0 到 1）：走过去时叠在远处那面旗上一起长大；换旗时旧的升上去、新的放下来 */
  hanging() {
    const { layout, hung, filed: { value: filed }, hoist: { value: hoist } } = this
    if (filed <= 0 || !hung) return null
    const { width, height, file: { flag, jungle, cloth } } = layout
    const size = hung.tall / (cloth[3] - cloth[1])                                                               // 跟前这面旗现在是最后大小的几成
    const [ox, oy] = [(cloth[0] + cloth[2]) / 2 - flag[0], cloth[1] - flag[1]]
    const place = lift => [(hung.at[0] - ox * size) / width, (hung.at[1] - oy * size + lift * height) / height, flag[2] * size / width, flag[3] * size / height]
    const [now, old] = this.flags
    const down = settle((hoist - .30) / .70)
    const up = smooth(0, .46, hoist)
    const flags = []
    if (old && hoist < .5) flags.push({ key: old, rect: place(-up * 1.02), alpha: 1, gust: up })
    if (now) flags.push({ key: now, rect: place(old ? (down - 1) * 1.02 : 0), alpha: smooth(.40, .68, filed), gust: old ? Math.max(0, 1 - down) + .5 * smooth(1, .55, hoist) * smooth(.3, .6, hoist) : (1 - smooth(.6, 1, filed)) * .8 })
    const wide = 1 + .10 * (1 - settle(filed))                                                                    // 林子跟着往前推一点
    const near = [jungle[0] - jungle[2] * (wide - 1) / 2, jungle[1] - jungle[3] * (wide - 1) / 2, jungle[2] * wide, jungle[3] * wide]
    return { seen: smooth(.30, .62, filed), mode: layout.mode, jungle: [near[0] / width, near[1] / height, near[2] / width, near[3] / height], flags }
  }

  paint() {
    if (!this.forest?.loaded) return
    const { open: { value: opened }, person } = this
    const graph = 1 - smooth(0, .20, this.filed.value)
    this.forest.draw({
      view: this.view, shade: this.shade.value, lit: this.lit.map(spring => spring.value), chosen: person ? TRIBES.indexOf(this.sectionOf(person)) : -1,
      time: this.time, stir: this.reducedMotion.matches ? 0 : 1, deep: DEEP, veil: 1 - smooth(.04, .34, opened),
      leaves: opened < .72 ? { grow: mix(1.06, 2.7, ease(clamp01(opened / .72))), alpha: 1 - smooth(.42, .72, opened) } : null,
      lines: this.tie.filter(tie => tie.thread && tie.drawn.value > .003).map(({ thread, strength, seed, on, drawn: { value }, heat: { value: heat } }) => ({
        thread, seed, wide: (strength === 1 ? 10 : 5.4) * (1 + .22 * Math.max(0, heat)), reach: on ? [0, value] : [0, 1], alpha: (on ? 1 : value) * (1 + Math.min(0, heat) * .58) * graph,
      })),
      file: this.hanging(),
    })
  }
}
