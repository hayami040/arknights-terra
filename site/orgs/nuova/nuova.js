// 新沃尔西尼的界面：白天的十字路口 → 点一个人，天黑下来，和他有关的楼亮灯，屋顶之间拉起红线 → 城褪成一张黑白照片，撕开，底下是法庭里他的文件。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
// 画面上每样东西都由几个弹簧和进度推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { groundToView, invert, multiply, transformPoint } from '../../js/camera.js'
import { placeCaption } from '../../js/caption.js'
import { lifted } from '../../js/inner.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { fileBox, layoutFor, shortOf } from './layout.js'
import { SALUZZO, SIGN } from './logos.js'
import { Photo } from './photo.js'
import { CREST, TOKENS } from './tokens.js'
import { TOWN } from './town.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 14          // 偶尔卡一帧时最多按这么长算：再长就看得出跳
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const OPENING = 1.35                  // 开场几秒：招牌一块块立起来，下面按秒写先后
const TEARING = 1.15                  // 打开文件几秒：褪成黑白，再撕开
const FADED = .32                     // 第几秒城已经全是黑白的，从这里开始撕
const PULL = .12                      // 几根线的先后加起来最多差多少秒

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
const img = name => new URL(`img/${name}.webp`, import.meta.url).href
const picture = (name, className = '') => make('img', { src: img(name), className, alt: '', draggable: false, decoding: 'async' })
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
const px = v => `${v.toFixed(2)}px`
/** 灯亮起来先闪一下：0 到 1 走到几成，灯就亮几成 */
const flicker = v => (v < .22 ? v / .22 * .72 : v < .40 ? mix(.72, .30, (v - .22) / .18) : mix(.30, 1, smooth(.40, .85, v)))

/** 绕好的线，按窗口大小记着：“宽 高” → 人 → 线 */
const WOVEN = new Map()

const BIOS = await loadBios('nuova')      // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new Nuova(options)

class Nuova {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.hot = null
    this.frame = 0
    this.lastTime = 0
    this.pages = []                               // 第一张是现在这个人的，后面是正被抽走的

    this.open = new Run(0, OPENING, .36)
    this.dark = new Spring(0, 9)                  // 天黑几成
    this.tear = new Run(0, TEARING, .6)           // 褪成黑白、撕开
    this.away = new Run(0, .5, .3)                // 撕开了的两半又合上、颜色回来几成
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.scene = make('div', { className: 'scene' },
        this.city = make('div', { className: 'city', ariaHidden: 'true' }, this.day = make('img', { className: 'day', alt: '', draggable: false }), this.night = make('img', { className: 'night', alt: '', draggable: false }), this.lamps = make('div', { className: 'lamps' }), this.rim = make('div', { className: 'rim' })),
        this.names = make('div', { className: 'names' }),
        this.ties = make('div', { className: 'bonds' }),
        this.faces = make('div', { className: 'faces' }),
        this.pins = draw('svg', { class: 'pins', 'aria-hidden': 'true' }, draw('defs', {}, draw('radialGradient', { id: 'nuova-pin', cx: .35, cy: .3, r: .8 }, ...[[0, '#ff9a8c'], [.4, '#dc1c22'], [1, '#6d080d']].map(([offset, colour]) => draw('stop', { offset, 'stop-color': colour })))))),
      this.sheet = make('article', { className: 'file' }, this.hall = make('div', { className: 'hall' }), this.paper = make('div', { className: 'paper' })),
      this.canvas = make('canvas', { className: 'photo', ariaHidden: 'true' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, make('span', { className: 'sign' }, draw('svg', { viewBox: SIGN.viewBox.join(' '), 'aria-hidden': 'true' }, draw('path', { d: SIGN.d + SIGN.pin, 'fill-rule': 'evenodd' }))), make('span', { textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '收起文件')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.photo = new Photo(this.canvas, img('grain'))

    this.lamp = new Map(Object.keys(data.sections).map(key => {
      const element = make('img', { alt: '', draggable: false })
      this.lamps.append(element)
      return [key, { key, element, glow: new Spring(0, 9), wait: 0 }]
    }))
    this.place = new Map(Object.entries(data.sections).map(([key, section]) => {
      const element = make('span', { textContent: section.name })
      this.names.append(element)
      return [key, { key, name: section.name, element, pale: new Spring(0, 24) }]
    }))
    this.token = new Map(data.people.map(person => [person.name, this.makeToken(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.listen()
  }

  /** 六边形里放什么：干员头像、他的信物、萨卢佐家徽；外面的人没有头像时放他家的徽记或那一国的国徽 */
  hex(person, { small = false, crest = null } = {}) {
    const outer = hexagon([0, 0, 100, 115.47])
    const hex = draw('svg', { viewBox: '0 0 100 115.47', class: small ? 'hex small' : 'hex', 'aria-hidden': 'true' }, draw('path', { d: outer, class: 'ground' }))
    const middle = (width, box) => `translate(${50 - (box[0] + box[2] / 2) * width / box[2]} ${57.7 - (box[1] + box[3] / 2) * width / box[2]}) scale(${width / box[2]})`
    if (person.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      hex.append(draw('clipPath', { id }, draw('path', { d: outer })),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice', 'clip-path': `url(#${id})` }))
    } else if (TOKENS[shortOf(person.name)]) {
      const thing = draw('g', { transform: middle(small ? 70 : 61, [0, 0, 100, 100]) })
      thing.innerHTML = TOKENS[shortOf(person.name)]
      hex.append(thing)
    } else if (person.mark === 'saluzzo' && !small) hex.append(draw('path', { d: SALUZZO.d, class: 'a', 'fill-rule': 'evenodd', transform: middle(66, SALUZZO.viewBox) }))
    else hex.append(draw('image', { href: img(`who/${crest ?? person.mark}`), x: 13, y: 20.7, width: 74, height: 74 }))
    hex.append(draw('path', { d: hexagon([2, 2.3, 98, 113.2]), class: 'edge' }), draw('path', { d: outer, class: 'veil' }))
    return hex
  }

  makeToken(person) {
    const body = make('span', { className: 'body' }, make('span', { className: 'board sun' }), make('span', { className: 'board moon' }), this.hex(person), draw('svg', { viewBox: '0 0 100 115.47', class: 'ring', 'aria-hidden': 'true' }, draw('path', { d: hexagon([-7, -8, 107, 123.5]) })))
    const link = make('a', { className: 'token', draggable: false }, body, make('span', { className: 'called', textContent: shortOf(person.name) }), make('em', {}, '档案', arrow()))
    this.faces.append(link)
    const [sun, moon] = body.children
    return { person, name: person.name, link, body, sun, moon, veil: body.querySelector('.veil'), called: link.querySelector('.called'), more: link.querySelector('em'), pale: new Spring(0, 24), chosen: new Spring(0, 20), lift: new Spring(0, 18) }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [soft, shade, rim, core, twist, hit] = ['soft', 'shade', 'rim', 'core', 'twist', 'hit'].map(name => draw('path', { class: name }))
    button.append(draw('svg', { 'aria-hidden': 'true' }, soft, shade, rim, core, twist, hit))
    this.ties.append(button)
    const pins = [0, 1].map(() => draw('g', { visibility: 'hidden' }, draw('circle', { cx: 1.6, cy: 3.2, r: 5.2, class: 'under' }), draw('circle', { r: 5, class: 'head' })))
    this.pins.append(...pins)
    return { ...tie, button, soft, shade, rim, core, twist, hit, pins, drawn: new Spring(0, 19), heat: new Spring(0, 16), wait: 0, from: tie.a, curve: null, hits: 0 }
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget(before)
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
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

  focus() {
    // 文件还没露面的时候浏览器不给焦点，等它看得见了再给，见 applyFile()
    this.owed = this.file && this.sheet.style.visibility !== 'visible'
    if (this.owed) return
    const target = this.file ? this.pages[0]?.name2 : this.person ? this.token.get(this.person).link : this.brand
    const held = document.activeElement
    if (target === this.brand && held && this.root.contains(held) && held.offsetParent && held.tabIndex >= 0 && !this.nav.contains(held)) return
    if (held !== target) target?.focus({ preventScroll: true })
  }

  destroy() {
    clearTimeout(this.aiming)
    clearTimeout(this.shooting)
    this.gone = true
    cancelAnimationFrame(this.frame)
    for (const bitmap of this.film?.values() ?? []) bitmap?.close()
    this.root.replaceChildren()
  }

  // ---------- 换到哪个画面 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 和这个人有关的都有谁，算上他自己 */
  nearOf(name) {
    return new Set([name, ...this.tiesOf(name).flatMap(tie => [tie.a, tie.b])])
  }

  /** 他的画面里亮着灯的是哪几家 */
  litFor(name) {
    return new Set([...this.nearOf(name)].map(who => this.people.get(who).section).filter(Boolean))
  }

  retarget(before) {
    const { person, file } = this
    const mine = person ? this.tiesOf(person) : []
    const near = person ? this.nearOf(person) : null
    const lit = person ? this.litFor(person) : new Set()
    this.dark.to(person ? 1 : 0)
    clearTimeout(this.shooting)
    if (person && !file) this.shooting = setTimeout(() => this.shoot(true), 700)          // 天黑稳了先把照片拍好，点下去就能撕
    for (const token of this.token.values()) {
      token.pale.to(near && !near.has(token.name) ? 1 : 0)
      token.chosen.to(token.name === person ? 1 : 0)
    }
    for (const place of this.place.values()) place.pale.to(person && !lit.has(place.key) ? 1 : 0)
    if (person && !(before.file && file)) this.routeTies(person)
    // 近的先到：按线长排，前后差加起来不超过 PULL 秒
    const order = [...mine].sort((a, b) => (a.length ?? 0) - (b.length ?? 0))
    for (const tie of this.tie) {
      const on = mine.includes(tie)
      if (on && tie.drawn.target === 0) {
        if (tie.drawn.value < .02) tie.from = person
        tie.wait = file ? 0 : .10 + PULL * order.indexOf(tie) / Math.max(1, order.length - 1)
      }
      tie.drawn.to(on ? 1 : 0).speed = on ? 19 : 34
    }
    // 灯：自己那家先亮，别家等线拉到了再亮
    for (const lamp of this.lamp.values()) {
      const on = lit.has(lamp.key)
      if (on && lamp.glow.target === 0) {
        const first = order.findIndex(tie => this.people.get(tie.a === person ? tie.b : tie.a).section === lamp.key)
        lamp.wait = this.people.get(person).section === lamp.key ? .05 : .20 + .035 * first
      }
      lamp.glow.to(on ? 1 : 0).speed = on ? 9 : 16
    }
    if (file) {
      if (this.away.target === 1 && this.away.value >= 1) this.resetFile()
      this.away.to(0)
      if (!this.pages.length || this.pages[0].name !== person) this.addPage(person, this.tear.value > .4 && this.pages.length > 0)
      this.tear.to(1)
    } else if (this.tear.value > .985) this.away.to(1)          // 已经撕开了：两半合上，颜色回来；还没撕完就反悔：倒着合上
    else this.tear.to(0)
  }

  resetFile() {
    this.tear.set(0)
    this.away.set(0)
    for (const page of this.pages) page.element.remove()
    this.pages = []
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    for (const thing of [...this.tie, ...this.lamp.values()]) thing.wait = 0
    if (!this.file) this.resetFile()
    else {
      this.tear.set(1)
      this.away.set(0)
      this.clearPages()
    }
    if (fade) for (const layer of [this.scene, this.sheet, this.canvas]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  describe() {
    const { person, file } = this
    for (const { name, link } of this.token.values()) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })
      link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = !file && tie.drawn.target === 1
      if (tie.drawn.target === 1) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.ties.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    this.nav.classList.toggle('apart', file)
    if (file) this.putBack.href = this.href({ person })
  }

  // ---------- 线怎么绕 ----------

  /** 六边形的圆 */
  ringOf(name) {
    const { x, y, r } = this.layout.seats[name]
    return [x, y, r * .93]
  }

  /** 名字占的框；选中的人底下多一行“档案” */
  nameBox(name, chosen = name === this.person) {
    const { x, y, r } = this.layout.seats[name]
    const half = this.token.get(name).called.offsetWidth / 2 + 3
    return [x - half, y + r + 3, x + half, y + r + 3 + this.under * (chosen ? 2 : 1)]
  }

  faceBox(name) {
    const { x, y, r } = this.layout.seats[name]
    const [left, , right, bottom] = this.nameBox(name)
    return [Math.min(left, x - r * .87), y - r, Math.max(right, x + r * .87), bottom]
  }

  titleBox({ name, element }) {
    const [x, y] = this.layout.places[name]
    return [x - element.offsetWidth / 2, y - element.offsetHeight / 2 + 3, x + element.offsetWidth / 2, y + element.offsetHeight / 2 - 3]
  }

  boxOf({ offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h }) {
    return [x, y, x + w, y + h]
  }

  /** 一根一根地绕，每绕好一根停一下：趁空绕的时候随时能让开 */
  *weave(person) {
    const { width, height } = this.layout
    const near = this.nearOf(person)
    const own = this.ringOf(person)
    const fixed = [this.brand, this.nav].map(element => ({ box: this.boxOf(element), cost: 3 })).concat([...this.place.values()].map(place => ({ box: this.titleBox(place), cost: 1.5 })))
    const done = []
    const paths = new Map()
    const far = tie => Math.hypot(this.ringOf(tie.a)[0] - this.ringOf(tie.b)[0], this.ringOf(tie.a)[1] - this.ringOf(tie.b)[1])
    for (const tie of [...this.tiesOf(person)].sort((a, b) => far(a) - far(b))) {
      const other = tie.a === person ? tie.b : tie.a
      const ring = this.ringOf(other)
      const blocks = [...this.token.keys()].filter(name => name !== person && name !== other).flatMap(name => [this.ringOf(name), this.nameBox(name, false)].map(box => ({ box, cost: near.has(name) ? 3 : 1.2 })))
      blocks.push({ box: this.nameBox(person, true), cost: 2 }, { box: this.nameBox(other, false), cost: 2 }, ...fixed)
      const rules = { blocks, view: [10, 10, width - 10, height - 10], others: done, ends: [own, ring] }
      let best = route(own.slice(0, 2), ring.slice(0, 2), rules)
      // 从正中连过去绕不开的，两头各在六边形里挪一挪再试
      const around = ([x, y, r]) => [[x, y], ...[.62, .88].flatMap(k => Array.from({ length: 8 }, (_, i) => [x + Math.cos(i * Math.PI / 4) * r * k, y + Math.sin(i * Math.PI / 4) * r * k]))]
      for (const from of best.hits ? around(own) : []) {
        yield
        if (!best.hits) break
        for (const to of around(ring)) {
          const next = route(from, to, rules)
          if (next.hits < best.hits || (next.hits === best.hits && next.score < best.score)) best = next
        }
      }
      const { curve, hits } = best
      done.push(curve)
      paths.set(`${tie.a} ${tie.b}`, { curve, hits, ends: [own, ring] })
      yield
    }
    this.paths.set(person, paths)
  }

  /** 他的每根线怎么走：“甲 乙” → { curve, hits, ends } */
  pathsOf(person) {
    if (!this.paths.has(person)) for (const step of this.weave(person)) void step
    return this.paths.get(person)
  }

  /** 趁空把每个人的线都绕好，点的时候不用当场算。绕好的按窗口大小留着，退出去再进来不用重算 */
  prepare() {
    if (this.preparing) return
    const { paths } = this
    const idle = window.requestIdleCallback ?? (run => setTimeout(() => run({ timeRemaining: () => 6 }), 60))
    let work = null
    const go = deadline => {
      this.preparing = false
      if (this.gone || !this.root.isConnected || this.paths !== paths) return
      do {
        const next = [...this.people.keys()].find(name => !paths.has(name))
        if (!next) return
        work ??= this.weave(next)
        if (work.next().done) work = null
      } while (deadline.timeRemaining() > 5)
      this.preparing = true
      idle(go)
    }
    this.preparing = true
    idle(go)
  }

  routeTies(person) {
    const paths = this.pathsOf(person)
    for (const tie of this.tiesOf(person)) {
      const { curve, hits, ends } = paths.get(`${tie.a} ${tie.b}`)
      const forward = tie.drawn.value < .02 || tie.from === person
      if (tie.drawn.value < .02) tie.from = person
      tie.curve = forward ? curve : [...curve].reverse()
      tie.ends = forward ? ends : [...ends].reverse()
      tie.hits = hits
      tie.length = Math.hypot(curve[2][0] - curve[0][0], curve[2][1] - curve[0][1])
      tie.span = [edgeOf(tie.curve, tie.ends[0], 'from'), edgeOf(tie.curve, tie.ends[1], 'to')]
      // 影子落在下面的街上：两头贴着屋顶，中间离得最远
      const k = this.layout.unit
      const [a, q, z] = tie.curve
      tie.cast = [[a[0] + 2 * k, a[1] + 8 * k], [q[0] + 10 * k, q[1] + 54 * k], [z[0] + 2 * k, z[1] + 8 * k]]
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
      clearTimeout(this.aiming)
      this.aiming = setTimeout(() => this.heatUp(tie ?? this.focusedTie(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => {
      if (event.pointerType === 'touch') return
      aim(tieAt(event.target), [event.clientX, event.clientY])
      this.liftUp(event.target)
    })
    root.addEventListener('pointerleave', () => { aim(null); this.liftUp(null) })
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

  /** 指着的那一片抬起来一点。判定在不动的外层，抬的是里面那层 */
  liftUp(target) {
    const link = target?.closest?.('.token') ?? null
    if (link === this.lifted) return
    this.lifted = link
    for (const token of this.token.values()) token.lift.to(token.link === link ? 1 : 0)
    this.wake()
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.token.values()].find(({ link }) => link.contains(target))?.name
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file || (tie && tie.drawn.target !== 1)) tie = null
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
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.span[0], tie.span[1], (i + 1) / 26)))
    const mine = this.tiesOf(this.person)
    const avoid = [
      ...[...this.token.values()].map(({ name, pale }) => ({ box: this.faceBox(name), cost: pale.target ? 1.5 : 9 })),
      ...[...this.place.values()].map(place => ({ box: this.titleBox(place), cost: place.pale.target ? .5 : 1.5 })),
      ...[this.brand, this.nav].map(element => ({ box: this.boxOf(element), cost: 6 })),
      ...mine.filter(other => other !== tie).flatMap(other => Array.from({ length: 12 }, (_, i) => pointOn(other.curve, (i + .5) / 12)).map(([x, y]) => ({ box: [x - 7, y - 7, x + 7, y + 7], cost: .25 }))),
    ]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [12, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 文件 ----------

  addPage(name, slides) {
    const { data } = this
    const person = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('nuova', name, this.pages[0]?.name === name)
    const row = (hex, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      hex, make('b', { textContent: tie.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), arrow()))
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.hex(this.people.get(other), { small: true }), { ...tie, name: other }, this.href({ person: other, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === name).map(tie =>
      row(this.hex({ name: tie.b, face: tie.face }, { small: true, crest: CREST[tie.b] ?? tie.place }), { ...tie, name: tie.b }, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    // 他的事接着他的关系，一起滚
    const lists = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const fold = bio && foldRows({ rows: [...inside, ...beyond], read, groups: lists, arrow: arrow(), opened: () => this.fitPage(page) })
    const list = make('div', { className: 'list', role: 'region', ariaLabel: `${person.full}的档案`, tabIndex: 0 }, ...(bio ? [storyOf(bio, data, BIOS._words)] : []), ...lists, ...(fold ? [fold] : []))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const name2 = make('h2', { textContent: person.full, tabIndex: -1 })
    const element = make('div', { className: 'page' },
      make('div', { className: 'who' },
        make('div', { className: 'where' }, make('div', { className: 'print' }, picture(`where/${encodeURIComponent(shortOf(name))}`)), make('div', { className: 'pinned' }, this.hex(person), picture('pin', 'pin'))),
        make('div', { className: 'words' }, name2, ...(person.real ? [make('div', { className: 'real', textContent: person.real })] : []), make('p', { textContent: person.why }), ...(person.fate ? [make('p', { className: 'fate', textContent: person.fate })] : [])),
        this.seal()),
      make('div', { className: 'scroll' }, list, more('up'), more('down')))
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const page = { name, element, list, facts: factsOf(bio), name2, mark, slide: new Spring(slides ? 1 : 0, 9).to(0) }
    if (slides) for (const old of this.pages) {
      old.slide.to(-1)
      old.element.inert = true
      old.element.ariaHidden = 'true'
    } else {
      for (const old of this.pages) old.element.remove()
      this.pages = []
    }
    this.pages.unshift(page)
    element.style.zIndex = this.sheets = (this.sheets ?? 0) + 1          // 后来的盖在上面
    this.paper.prepend(element)                   // 现在这一张排在最前，读屏和 Tab 先到它
    this.fitPage(page)
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { read.top = list.scrollTop; mark() }, { passive: true })
  }

  /** 字少的纸就短，底下露出法庭；装不下的顶到头，字自己滚 */
  fitPage({ element, list, facts, mark }) {
    const { box, layout } = this
    if (!box) return
    if (facts) box.phone ? list.prepend(facts) : element.querySelector('.words').append(facts)
    const foot = 34
    const kept = list.scrollTop
    const high = name => parseFloat(getComputedStyle(element.querySelector(name)).height)          // 公章是 svg，没有 offsetHeight
    element.style.height = '0px'                 // 先压到最矮，才量得出字有多高
    const text = list.scrollHeight
    const who = box.phone ? Math.max(high('.where') + high('.seal') + 16, high('.words')) : layout.tall ? Math.max(high('.where') + 14, high('.words') + high('.seal') + 12) : high('.where') + high('.words') + high('.seal') + 58
    const need = box.inset + 10 + (layout.tall ? who + 34 + text : Math.max(who, text - 10))
    const whole = need + foot > box.height - box.inset
    element.style.height = whole ? '100%' : px(need + foot)
    element.style.setProperty('--foot', px(whole ? box.inset : foot))
    list.scrollTop = kept
    mark()
  }

  /** 市政厅的落款：法院的公章和代理市长的签名。PV-2 只写了有这两样，样子没有官方图，是推的 */
  seal() {
    const words = [...'新沃尔西尼法院']
    const ring = (r, w) => draw('circle', { cx: 60, cy: 60, r, fill: 'none', 'stroke-width': w })
    return draw('svg', { class: 'seal', viewBox: '0 0 240 120', 'aria-hidden': 'true' },
      draw('g', { class: 'stamp', transform: 'rotate(-9 60 60)' }, ring(55, 2.6), ring(50.5, 1), ring(33, 1.4), ...words.map((word, i) => {
        const text = draw('text', { x: 60, y: 21.5, transform: `rotate(${(i - (words.length - 1) / 2) * 25} 60 60)` })
        text.textContent = word
        return text
      }), draw('path', { d: 'M60 36V80M46 80H74M43 45H77M43 45L36 62H50ZM77 45L70 62H84Z', fill: 'none', 'stroke-width': 2.4, 'stroke-linejoin': 'round' })),
      Object.assign(draw('text', { x: 84, y: 78, class: 'signed' }), { textContent: 'Leontuzzo' }))
  }

  clearPages() {
    for (const page of this.pages.splice(1)) page.element.remove()
  }

  /** 天黑的城按这个人亮着的灯拍成一张照片。图还没取到就等一等；calmly 是不急着用，一帧洗一步 */
  shoot(calmly = false) {
    const { layout, photo, person, night } = this
    if (!person || !layout) return
    const ready = night.complete && night.naturalWidth
    const lit = this.litFor(person)
    if (!ready || [...lit].some(key => !this.lamp.get(key).element.complete)) {
      if (this.developing) return
      this.developing = true
      Promise.all([night, ...[...this.lamp.values()].map(lamp => lamp.element)].map(image => image.decode().catch(() => {}))).then(() => {
        this.developing = false
        if (!this.gone) this.wake()
      })
      return
    }
    photo.take(`${person} ${layout.width} ${layout.height}`, pen => {
      pen.drawImage(this.negative(night) ?? night, layout.left, layout.top, ...layout.picture)
      for (const key of lit) pen.drawImage(this.negative(this.lamp.get(key).element) ?? this.lamp.get(key).element, ...layout.lights[key])
    }, calmly)
  }

  // ---------- 窗口 ----------

  resize(width, height, density = devicePixelRatio) {
    const layout = this.layout = layoutFor(width, height, [...this.people.keys()])
    const { root, lamp } = this
    const mode = layout.tall ? 'tall' : 'wide'
    const { left, top, picture: [w, h], signs, unit } = layout
    root.dataset.mode = mode
    root.classList.toggle('low', !layout.tall && height < 800)
    for (const [name, value] of Object.entries({ '--k': unit, '--text': px(layout.text), '--title': px(layout.title), '--cell-w': px(signs.cell[0]), '--cell-h': px(signs.cell[1]) })) root.style.setProperty(name, value)
    root.style.setProperty('--signs-day', `url("${img(`signs-${mode}-day`)}")`)
    root.style.setProperty('--signs-night', `url("${img(`signs-${mode}-night`)}")`)

    const day = layout.tall ? 'day-tall' : `push-3-${[1600, 2400, 3200].find(v => v >= w * density - 1) ?? 3200}`
    for (const [image, name] of [[this.day, day], [this.night, `night-${mode}`], ...[...lamp].map(([key, { element }]) => [element, `lit-${mode}-${key}`])]) if (image.dataset.name !== name) Object.assign(image, { src: img(name) }).dataset.name = name
    for (const image of [this.day, this.night]) Object.assign(image.style, { left: px(left), top: px(top), width: px(w), height: px(h) })
    for (const [key, { element }] of lamp) {
      const [x, y, lw, lh] = layout.lights[key]
      Object.assign(element.style, { left: px(x), top: px(y), width: px(lw), height: px(lh) })
    }
    // 图盖不满窗口（特别宽、接近方形）：边上沉进夜色
    this.rim.hidden = left < .5 && top < .5
    Object.assign(this.rim.style, { left: px(left), top: px(top), width: px(w), height: px(h) })
    for (const [name, token] of this.token) {
      const { r } = layout.seats[name]
      token.link.style.setProperty('--r', px(r))
      const at = signs.order.indexOf(shortOf(name))
      token.body.style.setProperty('--at', `${-(at % signs.columns) * signs.cell[0]}px ${-Math.floor(at / signs.columns) * signs.cell[1]}px`)
    }
    root.style.setProperty('--sheet', `${signs.columns * signs.cell[0]}px ${Math.ceil(signs.order.length / signs.columns) * signs.cell[1]}px`)
    root.style.setProperty('--board', `${-signs.cell[0] / 2}px ${-signs.top}px`)
    for (const { name, element } of this.place.values()) Object.assign(element.style, { left: px(layout.places[name][0]), top: px(layout.places[name][1]) })
    this.under = this.token.values().next().value.called.offsetHeight || 20
    for (const tie of this.tie) tie.button.firstChild.setAttribute('viewBox', `0 0 ${width} ${height}`)
    this.pins.setAttribute('viewBox', `0 0 ${width} ${height}`)

    const box = this.box = fileBox(layout)
    Object.assign(this.paper.style, { left: px(box.left), top: px(box.top), width: px(box.width), height: px(box.height) })
    for (const [name, value] of [['--inset', box.inset], ['--who', box.who], ['--read', box.text]]) this.paper.style.setProperty(name, px(value))
    this.paper.classList.toggle('phone', box.phone)
    this.photo.resize({ width, height, strip: box.strip, density: Math.min(2, density) })
    for (const page of this.pages) this.fitPage(page)

    const size = `${width} ${height}`
    if (!WOVEN.has(size)) WOVEN.set(size, new Map())
    this.paths = WOVEN.get(size)
    this.preparing = false
    if (this.person) this.routeTies(this.person)
    this.prepare()
    if (this.hot) this.placeSay(this.hot)
    this.apply()
  }

  /**
   * 推进的最后一档画的就是这座城的白天。镜头还没停稳时，这边的画面跟着地图那边的镜头走，两边叠在一起才看不出换手。
   * 16:9 和竖窗该有的摆法和地图那边不一样：换手以后，把差的那一点在剩下的路上化掉。
   * 返回 { move, seen }：move 是三乘三矩阵，停稳时的位置 → 现在的位置；seen 是城这张图显出几成。不在推进时是 null。只读地图的镜头，不动它。
   */
  glide() {
    const stage = window.terra?.stage
    const inner = stage?.diving
    if (!stage?.flight || inner?.id !== this.data.id) return null
    const { scale, left, top, tall, width, height } = this.layout
    const own = inner.levels.at(-1).camera
    const mapOf = camera => {
      const lift = inner.planeLift(camera)
      return multiply(groundToView(lifted(camera, lift)), invert(groundToView({ ...lifted(own, lift), cx: 1600, cy: 1000 })))
    }
    // 竖窗的图和推进那张不是同一张，按两张图里都没动过的两处（斥罪的牌子、裁缝店门口）对上
    let same = [1, 0, 0, 0, 1, 0, 0, 0, 1]
    if (tall) {
      const spots = ({ size: [w, h], seats, names }) => [seats['斥罪'], names['德蒙塔诺裁缝店']].map(([x, y]) => [x * w, y * h])
      const [[a, b], [c, d]] = [spots(TOWN.tall), spots(TOWN.wide)]
      const k = (d[0] - c[0]) / (b[0] - a[0])
      same = [k, 0, c[0] - a[0] * k, 0, k, c[1] - a[1] * k, 0, 0, 1]
    }
    const here = [scale, 0, left, 0, scale, top, 0, 0, 1]                       // 停稳时：图上像素 → 窗口
    const now = multiply(mapOf(stage.camera), same)                             // 地图那边现在画在哪
    const rest = multiply(mapOf(stage.restAt(this.data.id)), same)              // 地图那边停稳时画在哪
    const ahead = inner.remaining(stage.camera)
    const apart = Math.log(rest[0] / rest[8] / scale)                           // 两边停稳时差多少倍（对数）
    const from = Math.max(.10, apart)
    const middle = [(width / 2 - left) / scale, (height / 2 - top) / scale]
    const there = transformPoint(now, ...middle)
    if (!there) return null
    // 横窗：差得不多，剩下的路上匀着化掉。竖窗：差将近一倍，放大到该有的大小就停住，不冲过头再退回来
    const soft = Math.sqrt((ahead - apart) ** 2 + .04)
    const grown = tall ? -(soft + ahead - apart) / 2 + (Math.sqrt(apart ** 2 + .04) - apart) / 2 * clamp01(1 - ahead / apart) : (apart - ahead) * smooth(0, from, ahead)
    const zoom = Math.exp(grown - (apart - ahead))
    const v = tall ? 1 - smooth(apart - .15, apart + .12, ahead) : 1 - smooth(0, from, ahead)
    const fix = [zoom, 0, mix(there[0], width / 2, v) - there[0] * zoom, 0, zoom, mix(there[1], height / 2, v) - there[1] * zoom, 0, 0, 1]
    return { move: multiply(multiply(fix, now), invert(here)), seen: tall ? 1 - smooth(apart - .20, apart + .10, ahead) : 1 - smooth(from, from + .07, ahead) }
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.dark, ...this.pages.map(page => page.slide), ...[...this.place.values()].map(p => p.pale), ...[...this.lamp.values()].map(l => l.glow),
      ...[...this.token.values()].flatMap(t => [t.pale, t.chosen, t.lift]), ...this.tie.flatMap(t => [t.drawn, t.heat])]
  }

  wake() {
    if (!this.gone) this.frame ||= requestAnimationFrame(time => this.tick(time))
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
    let busy = false
    for (const part of [this.open, this.tear, this.away, this.dark]) busy = part.step(seconds) || busy
    for (const { slide } of this.pages) busy = slide.step(seconds) || busy
    for (const { pale } of this.place.values()) busy = pale.step(seconds) || busy
    for (const { pale, chosen, lift } of this.token.values()) for (const spring of [pale, chosen, lift]) busy = spring.step(seconds) || busy
    for (const { heat } of this.tie) busy = heat.step(seconds) || busy
    // 有先后的：线、灯
    for (const [thing, spring] of [...this.tie.map(tie => [tie, tie.drawn]), ...[...this.lamp.values()].map(lamp => [lamp, lamp.glow])]) {
      if (thing.wait > 0 && spring.target === 1) {
        thing.wait -= seconds
        busy = true
      } else busy = spring.step(seconds) || busy
    }
    if (!busy && this.open.value === 1 && !this.ready) this.getReady()
    if (this.away.target === 1 && this.away.still) this.resetFile()
    if (this.pages.length > 1 && this.pages[0].slide.still) this.clearPages()
    if (window.terra?.stage?.flight && this.root.style.opacity !== '0') busy = true          // 地图那边的镜头还在走，跟着
    return busy
  }

  apply() {
    if (!this.layout) return
    const time = this.open.value * OPENING
    const glide = this.glide()
    const moved = glide?.move
    this.city.style.opacity = glide ? glide.seen : 1
    this.city.style.transform = moved ? `matrix3d(${[moved[0], moved[3], 0, moved[6], moved[1], moved[4], 0, moved[7], 0, 0, 1, 0, moved[2], moved[5], 0, moved[8]].map(v => (v / moved[8]).toFixed(8)).join()})` : ''
    this.applyLight()
    this.order.forEach((name, i) => this.applyToken(this.token.get(name), time - .22 - i * .026, moved))
    const named = smooth(.55, .95, time)
    for (const { element, pale } of this.place.values()) element.style.opacity = named * mix(1, .4, pale.value)
    for (const tie of this.tie) this.applyTie(tie)
    this.applyFile()
    this.brand.style.opacity = smooth(.25, .6, time)
    this.nav.style.opacity = smooth(.8, 1.2, time)
  }

  /** 开场演完、画面静下来以后：把夜里的图都解好，垫到画面上 */
  getReady() {
    if (this.readying) return
    this.readying = true
    Promise.all([this.night, ...[...this.lamp.values()].map(lamp => lamp.element)].map(image => image.decode().catch(() => {}))).then(() => {
      if (this.gone) return
      this.ready = true
      this.wake()
      for (const image of [this.night, ...[...this.lamp.values()].map(lamp => lamp.element)]) this.negative(image)
    })
  }

  /** 拍照片要用的底片：在后台先解好一份，画到画布上时就不用当场解 */
  negative(image) {
    this.film ??= new Map()
    const { src, dataset: { name } } = image
    if (this.film.has(name)) return this.film.get(name)
    this.film.set(name, null)
    // 从文件解，不从网页上那张图解：那样会占着主线程
    fetch(src).then(answer => { if (!answer.ok) throw new Error(answer.status); return answer.blob() }).then(createImageBitmap).then(bitmap => { if (this.gone) bitmap.close(); else this.film.set(name, bitmap) }, () => {})
    return null
  }

  /** 离街口近的先立起来 */
  get order() {
    if (this.ordered?.layout === this.layout) return this.ordered.names
    const { seats, width, height } = this.layout
    const far = name => Math.hypot(seats[name].x - width / 2, seats[name].y - height / 2)
    this.ordered = { layout: this.layout, names: [...this.token.keys()].sort((a, b) => far(a) - far(b)) }
    return this.ordered.names
  }

  applyLight() {
    const dark = this.dark.value
    const { day, night } = this
    // 天黑那张和八家的灯先以看不见的浓淡垫着，显卡提前备好，点人的那一下才不卡
    const faint = this.ready && this.open.target === 1 ? .003 : 0          // 退出去时不垫：那时候显卡要忙着画地图
    night.style.opacity = Math.max(faint, dark)
    night.style.visibility = dark > .002 || faint ? 'visible' : 'hidden'
    day.style.visibility = dark < .998 ? 'visible' : 'hidden'
    for (const { element, glow } of this.lamp.values()) {
      const on = flicker(clamp01(glow.value)) * smooth(.25, .8, dark)
      element.style.opacity = Math.max(faint, on)
      element.style.visibility = on > .002 || faint ? 'visible' : 'hidden'
    }
  }

  applyToken(token, late, moved) {
    const { layout, dark } = this
    const { link, body, sun, moon, veil, called, more, pale, chosen, lift } = token
    const up = settle(late / .30)
    const seen = late > 0
    link.style.visibility = seen ? 'visible' : 'hidden'
    if (!seen) return
    const seat = layout.seats[token.name]
    const [x, y] = moved ? transformPoint(moved, seat.x, seat.y) ?? [seat.x, seat.y] : [seat.x, seat.y]
    link.style.transform = `translate(${px(x)}, ${px(y)})`
    link.style.zIndex = pale.value > .5 ? 1 : 3
    // 招牌从屋顶上立起来：以脚下为轴，由平放转到直立
    const raised = Math.max(lift.value * (1 - pale.value * .6), chosen.value * .7) * 3
    body.style.transform = up < 1 ? `perspective(${px(seat.r * 9)}) rotateX(${(-82 * (1 - up)).toFixed(2)}deg)` : raised > .01 ? `translateY(${px(-raised)})` : ''
    body.style.opacity = smooth(0, .10, late)
    moon.style.opacity = smooth(0, .6, dark.value)
    sun.style.opacity = 1 - smooth(.5, 1, dark.value)
    veil.style.opacity = pale.value * .66
    called.style.opacity = smooth(.16, .34, late) * mix(1, .45, pale.value)
    more.style.opacity = chosen.value
  }

  applyTie(tie) {
    const { drawn, button, pins } = tie
    const long = drawn.value
    const shown = long > .004 && tie.curve
    if (button.hidden && !shown) return
    button.hidden = !shown && drawn.target === 0
    for (const pin of pins) pin.setAttribute('visibility', shown ? 'visible' : 'hidden')
    const parts = ['soft', 'shade', 'rim', 'core', 'twist', 'hit']
    if (!shown) return parts.forEach(name => tie[name].removeAttribute('d'))
    const [start, end] = tie.span
    const tip = mix(start, end, long)
    const d = piece(tie.curve, start, tip)
    const cast = piece(tie.cast, start, tip)
    for (const name of parts) tie[name].setAttribute('d', name === 'soft' || name === 'shade' ? cast : d)
    const heat = tie.heat.value
    const strong = tie.strength === 1
    const wide = (strong ? 3.8 : 1.9) * Math.max(.85, this.layout.unit ** .5) + Math.max(0, heat) * 1.4
    tie.core.style.strokeWidth = px(wide)
    tie.rim.style.strokeWidth = px(wide + 1.3)
    tie.shade.style.strokeWidth = px(wide * 1.1)
    tie.soft.style.strokeWidth = px(wide * 1.1 + 5)
    tie.twist.style.strokeWidth = px(wide * .34)
    const level = 1 + Math.min(0, heat) * .62
    button.style.opacity = level
    const size = strong ? 1 : .88
    ;[[start, clamp01(long * 8)], [end, smooth(.86, 1, long)]].forEach(([at, pressed], i) => {
      const [x, y] = pointOn(tie.curve, at)
      const pin = pins[i]
      pin.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)}) scale(${(size * mix(1.5, 1, pressed)).toFixed(3)})`)
      pin.setAttribute('opacity', (pressed * mix(1, level, .7)).toFixed(3))
    })
  }

  applyFile() {
    const time = this.tear.value * TEARING
    const away = this.away.value
    const on = time > .001
    const { sheet, canvas, scene, photo, paper } = this
    const torn = clamp01((time - FADED) / (TEARING - FADED))
    if (on && (torn === 0 || !photo.halves)) this.shoot()          // 撕开以后不重拍：在文件里换了人，露着的两条边不跟着变
    const taken = Boolean(photo.halves)
    // 褪成黑白：整张照片盖在城上面显出来；收起时两半先合上，颜色再回来
    const grey = on && taken ? smooth(0, FADED, time) * (1 - smooth(.55, 1, away)) : 0
    const shut = settle(away / .58)
    canvas.style.visibility = grey > .003 ? 'visible' : 'hidden'
    canvas.style.opacity = grey
    if (grey > .003) photo.draw(torn, shut)
    const covered = grey > .997 || (on && !taken && this.file && torn > .5)
    const open = torn > 0 && away < .58
    scene.style.visibility = covered ? 'hidden' : 'visible'
    sheet.style.visibility = open ? 'visible' : 'hidden'
    this.putBack.style.opacity = smooth(.55, .9, torn)
    if (!open) return
    if (this.owed && this.file) this.focus()
    // 法庭先露出来，纸随后落到那束光里
    const land = settle((time - FADED - .12) / .42)
    paper.style.transform = land < 1 ? `translateY(${px(-46 * (1 - land))}) rotate(${(-1.1 * (1 - land)).toFixed(3)}deg)` : ''
    paper.style.opacity = smooth(0, .4, land)
    // 换人：新的一页从右边盖上来，旧的往左让一点、淡掉
    for (const { element, slide: { value } } of this.pages) {
      element.style.opacity = value < 0 ? 1 + value : 1
      element.style.transform = value ? `translateX(${px(value > 0 ? value * (this.layout.width - this.box.left + 30) : value * 26)})` : ''
    }
  }
}
