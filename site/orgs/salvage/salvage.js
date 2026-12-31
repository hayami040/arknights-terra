// 雷亚-伊比利亚的打捞：从云上看一圈起重机围着的海 → 点一块六角牌，牌烧成金，缆绳拉到有关系的人 → 金牌展开成他的档案。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。样子和依据见 docs/次级势力/港都打捞/设计卡.md。
//
// 云、环、牌都摆在同一个世界里，由一个镜头管着放大和移动：开场往上抽，打开档案往他那块牌推。
// 海是显卡实时画的（sea.js），画布和窗口一样大，每一帧把同一个镜头告诉它；停稳以后它自己接着流，见 flow()。

import { placeCaption } from '../../js/caption.js'
import { mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { layoutFor } from './layout.js'
import { MARK } from './marks.js'
import { Plate } from './plate.js'
import { BODY, RING, Sea } from './sea.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.3                    // 开场几秒
const FILING = 1.1                     // 打开档案几秒
const LIFTED = .2                      // 吊臂抬起来以后，从上面看还剩几成长
const CLOSE_UP = 2.2                   // 打开档案时推近几倍
const SHEET = [21.6, 14.4]             // 横的海和云那几张图盖多大（一格是版面上的 100 像素），和 art/orgs/salvage/stage.json 一致
const SHEET_TALL = [13.2, 17.6]
const FACE_UP = .13                    // 头像比牌的中心高多少（占外接圆半径），和 medal.py 一致
const FACE_WIDE = .655                 // 头像占牌宽几成

const BIOS = await loadBios('salvage')          // 每个人的介绍，见 docs/人物档案/做法.md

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
const HEX = hexagon([0, 0, 100, 115.47])

export const mount = options => new Salvage(options)

class Salvage {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                              // 金牌上现在写的是谁
    this.frame = 0
    this.lastTime = 0
    this.swell = 20                                  // 海走到第几秒
    this.open = new Run(0, OPENING, .6)
    this.filed = new Run(0, FILING, .8)
    this.edge = new Run(0, .2, .25)                  // 档案里换人：金牌转到侧面几成，转到底时换内容
    this.arms = new Spring(1, 17)                    // 吊臂伸出几成，也管正中那块大牌
    this.look = [new Spring(0, 11), new Spring(0, 11)]          // 镜头推向哪里
    this.tallness = new Spring(0, 13)                // 金牌多高
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const picture = className => make('img', { className, alt: '', draggable: false, decoding: 'sync' })
    root.append(
      this.water = make('canvas', { className: 'water', ariaHidden: 'true' }),
      this.world = make('div', { className: 'world', ariaHidden: 'true' },
        this.sea = picture('sea'),
        this.low = make('div', { className: 'cloud low' }, picture('')),
        this.ring = make('div', { className: 'ring' }, this.dusk = picture('dusk'), this.bridge = picture('bridge'), this.booms = make('div', { className: 'booms' })),
        this.far = picture('far'),
        this.high = make('div', { className: 'cloud high' }, picture(''))),
      this.ties = make('div', { className: 'bonds' }),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, make('img', { src: file('img/city.webp'), alt: '', draggable: false }), make('span', { className: 'spoken', textContent: data.name })),
      this.faces = make('div', { className: 'faces' }),
      this.board = make('div', { className: 'board' }, this.canvas = make('canvas', { ariaHidden: 'true' }), this.sheet = make('article', { className: 'file' })),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.live = Sea.create(this.water)
    this.plate = new Plate(this.canvas, file('img/gold.webp'))
    this.putBack = make('a', { className: 'leave' }, back(), '收起档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.face = new Map(data.people.map(person => [person.name, this.makeFace(person)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.listen()
  }

  makeFace(person) {
    const kind = `${person.head ? 'head' : 'small'}-${person.face ? 'frame' : 'mark'}`
    const layer = (tone, className) => make('img', { className, src: file(`img/${kind}-${tone}.webp`), alt: '', draggable: false })
    const [gold, hot] = [layer('gold', 'gold'), layer('hot', 'hot')]
    const medal = make('span', { className: 'medal' }, layer('black', 'black'), gold, hot, ...(person.face ? [this.portrait(person)] : []))
    const link = make('a', { className: 'face', draggable: false }, medal, make('span', { className: 'hex' }), make('b', { textContent: person.name }), make('em', {}, '档案', arrow()))
    link.append(draw('svg', { viewBox: '0 0 100 115.47', class: 'focus', 'aria-hidden': 'true' }, draw('path', { d: HEX })))
    this.faces.append(link)
    return { link, medal, gold, hot, name: link.querySelector('b'), opens: link.querySelector('em'), pale: new Spring(0, 13), gilt: new Run(0, .4, .25) }
  }

  /** 六角头像。没有干员头像的自己人用起重机徽记；外面的人没有头像，一枚空的六角 */
  portrait(person, className = 'portrait') {
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' })
    if (person?.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: HEX })), draw('path', { d: HEX, class: 'ground' }),
        draw('image', { href: file(`people/${encodeURIComponent(person.name)}.webp`), x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }), draw('path', { d: HEX, class: 'rim' }))
    } else if (person) {
      const [x, y, w, h] = MARK.viewBox
      const scale = 74 / w
      picture.append(draw('path', { d: HEX, class: 'ink' }), draw('path', { d: MARK.d, class: 'sign', transform: `translate(${50 - (x + w / 2) * scale} ${56 - (y + h / 2) * scale}) scale(${scale})` }))
    } else picture.append(draw('path', { d: HEX, class: 'unknown' }))
    return picture
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [under, core, lamp, hit] = [draw('path', { class: 'under' }), draw('path', { class: 'core' }), draw('circle', { class: 'lamp' }), draw('path', { class: 'hit' })]
    button.append(draw('svg', { 'aria-hidden': 'true' }, under, core, lamp, hit))
    this.ties.append(button)
    return { ...tie, button, under, core, lamp, hit, from: tie.a, drawn: new Spring(0, 9), heat: new Spring(0, 16), hits: 0 }
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file: opened = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(opened && this.person)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.point(null)
    this.filed.to(this.file ? 1 : 0)
    this.arms.to(this.person ? 0 : 1)
    if (this.person && this.layout) this.aim()
    if (this.file && this.filed.value < .03) this.fill(this.person)          // 还没展开：直接写他的。已经开着就转一面再换，见 tick()
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      face.pale.to(this.person && !near.has(name) ? 1 : 0)
      face.gilt.to(chosen ? 1 : 0)
      face.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开档案
      face.link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      face.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = this.person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 9 : 7.5) : 20
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    if (this.file) this.putBack.href = this.href({ person: this.person })
    if (this.layout) this.stretch()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) {
      this.focusWanted = true
      this.settleFocus()
    }
  }

  /** 直接到位；减少动态效果时整层淡入一下 */
  jump(fade) {
    for (const part of [this.filed, ...this.look, ...this.springs]) part.set(part.target)
    if (this.file) this.fill(this.person, this.content === this.person)
    this.edge.set(0)
    this.stretch()
    this.tallness.set(this.tallness.target)
    this.apply()
    if (fade) for (const layer of [this.ring, this.ties, this.faces, this.board]) layer.animate([{ opacity: .1 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  enter(instant = false) {
    this.root.classList.add('awake')
    this.open.to(1)
    if (instant || this.reducedMotion.matches) this.open.set(1)
    this.apply()
    this.wake()
  }

  exit() {
    this.open.to(0)
    if (this.reducedMotion.matches) this.open.set(1)          // 整层由外壳淡掉，里面不动
    this.root.classList.remove('awake')
    this.point(null)
    this.wake()
  }

  focus() {
    this.focusWanted = true
    this.settleFocus()
  }

  /** 焦点跟着画面走。档案的字还没露出来时浏览器不给焦点，等它露出来，见 apply() */
  settleFocus() {
    if (!this.focusWanted) return
    if (this.file && (this.content !== this.person || this.sheet.style.visibility !== 'visible')) return
    this.focusWanted = false
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    if (document.activeElement !== target) target.focus({ preventScroll: true })
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearTimeout(this.timer)
    cancelAnimationFrame(this.flowing)
    this.frame = this.flowing = 0
    this.live?.destroy()
    this.live = null
    this.canvas.width = this.canvas.height = 0
  }

  // ---------- 窗口 ----------

  resize(width, height, density = devicePixelRatio) {
    const layout = this.layout = layoutFor(width, height)
    const { root } = this
    const { mode, middle, put } = layout
    this.size = [width, height]
    root.dataset.mode = mode
    root.style.setProperty('--u', layout.u)
    const sky = mode === 'tall' ? 'tall' : 'wide'
    const place = (element, src, w, h, [x, y] = middle) => {
      if (src) this.load(element, src)
      Object.assign(element.style, { width: `${w}px`, height: `${h}px`, left: `${x - w / 2}px`, top: `${y - h / 2}px` })
    }
    // 海和云按环的大小放，窗口特别宽时再放大到盖得住
    const [across, down] = mode === 'tall' ? SHEET_TALL : SHEET
    const unit = Math.max(layout.u * 100 * (mode === 'long' ? .89 : 1), (width * 1.04) / across, (height * 1.06) / down)
    if (this.live) {
      this.sea.hidden = true
      this.live.resize(width, height, Math.min(2, density))
      this.live.load({ body: file(`img/sea-body-${mode}.webp`), marks: file(`img/sea-marks-${mode}.webp`), waves: file('img/waves.png') })
    } else place(this.sea, file(`img/sea-still-${mode}.webp`), ...layout.size.map(v => v * layout.u * BODY), [width / 2, height / 2])          // 没有 WebGL2：同一片海的一张静图
    for (const [cloud, name] of [[this.low, 'low'], [this.high, 'high']]) {
      place(cloud, '', unit * across, unit * down)
      this.load(cloud.firstChild, file(`img/cloud-${name}-${sky}.webp`))
    }
    const [w, h] = layout.size.map(v => v * layout.u * RING)
    const centre = [width / 2, height / 2]
    place(this.bridge, file(`img/bridge-${mode}.webp`), w, h, centre)
    place(this.dusk, file(`img/dusk-${mode}.webp`), w, h, centre)
    place(this.far, file(`img/far-${mode}.webp`), w, h, centre)
    this.buildBooms(w, h, centre)
    for (const [name, face] of this.face) {
      const { x, y, w: wide, r, turn } = layout.people[name]
      const { link } = face
      link.style.setProperty('--w', `${wide}px`)
      link.style.left = `${x}px`
      link.style.top = `${y}px`
      face.name.style.fontSize = `${Math.max(12, wide * .115)}px`
      // “档案 ›”放在朝外的一侧，线都往里走，不会压着它
      const [ox, oy] = [Math.cos(turn), Math.sin(turn)]
      const [ax, ay] = [Math.min(width - 32 - x, Math.max(32 - x, ox * (wide * .5 + 44))), Math.max(16 - y, oy * (r + 22))]
      face.opens.style.transform = `translate(${ax}px, ${ay}px) translate(-50%, -50%)`
    }
    const city = Math.min(...layout.radius) * layout.u * .94
    this.brand.style.setProperty('--w', `${city}px`)
    this.brand.style.left = `${middle[0]}px`
    this.brand.style.top = `${middle[1]}px`
    // 金牌
    const { board } = layout
    const q = this.scale = mode === 'tall' ? 1 : Math.min(1.25, Math.max(1, Math.min(width / 1440, height / 900)))
    root.style.setProperty('--q', q)
    const wide = mode === 'tall' ? Math.min(width - (width < 560 ? 12 : 48), 672) : Math.min(board.width * q, width - 232 * q)          // 竖窗、横窗都按一行 38 个字收窄；手机上牌占满宽，一行才放得下二十来个字
    const right = width - 36 * q - wide / 2                                  // 横窗放正中，左边给“收起档案”留 172；放不下就往右靠
    this.slot = { wide, top: mode === 'tall' ? 20 : 28, low: mode === 'tall' ? 76 : 28, tip: board.tip * (mode === 'tall' ? 1 : q), x: mode === 'tall' ? width / 2 : Math.min(right, Math.max(width / 2, 172 + wide / 2)) }
    this.sheet.style.width = `${wide}px`
    this.plate.resize(wide, height - this.slot.top - this.slot.low, Math.min(2, density))
    if (this.content) this.fill(this.content, true)
    this.measure()
    if (this.person) this.aim()
    this.look.forEach(spring => spring.set(spring.target))
    this.stretch()
    this.tallness.set(this.tallness.target)
    this.apply()
  }

  /** 换图，并且趁空先解开：开场第一帧就要用，临时解会空一下 */
  load(element, src) {
    if (element.src === src) return
    element.src = src
    element.decode().catch(() => {})
  }

  /** 十条朝里的吊臂共用一张图，各切一块，绕着自己的根收短 */
  buildBooms(w, h, [cx, cy]) {
    const { layout } = this
    const src = file(`img/booms-${layout.mode}.webp`)
    const u = layout.u
    const [left, top] = [cx - w / 2, cy - h / 2]
    this.boom = Object.values(layout.arms).map(({ root, way, long }) => {
      const at = layout.put(root)
      const angle = Math.atan2(way[1], way[0])
      const [ahead, side, behind] = [(long + 26) * u, 46 * u, 26 * u]
      const corners = [[-behind, -side], [ahead, -side], [ahead, side], [-behind, side]].map(([s, t]) => [at[0] + way[0] * s - way[1] * t, at[1] + way[1] * s + way[0] * t])
      const [x0, y0] = [0, 1].map(i => Math.min(...corners.map(c => c[i])))
      const [x1, y1] = [0, 1].map(i => Math.max(...corners.map(c => c[i])))
      const element = make('div')
      Object.assign(element.style, {
        left: `${x0}px`, top: `${y0}px`, width: `${x1 - x0}px`, height: `${y1 - y0}px`,
        backgroundImage: `url("${src}")`, backgroundSize: `${w}px ${h}px`, backgroundPosition: `${left - x0}px ${top - y0}px`,
        clipPath: `polygon(${corners.map(([x, y]) => `${x - x0}px ${y - y0}px`).join()})`, transformOrigin: `${at[0] - x0}px ${at[1] - y0}px`,
      })
      return { element, angle }
    })
    this.booms.replaceChildren(...this.boom.map(boom => boom.element))
  }

  /** 镜头要推向的那块牌 */
  aim() {
    const { x, y } = this.layout.people[this.person]
    const now = this.filed.value > .02
    for (const [spring, value] of [[this.look[0], x], [this.look[1], y]]) now ? spring.to(value) : spring.set(value)
  }

  /** 金牌该多高：跟着现在写的这份档案走 */
  stretch() {
    if (this.tall === undefined) return
    if (this.filed.value < .02) this.tallness.set(this.tall)
    else this.tallness.to(this.tall)
  }

  measure() {
    if (!this.content || !this.layout) return
    const { slot, size: [, height] } = this
    const most = height - slot.top - slot.low
    const { sheet } = this
    const list = sheet.querySelector('.list')
    const rows = list.scrollHeight                   // 不用先松开高矮再量：一松开，读到的地方就丢了
    const who = sheet.querySelector('.who').offsetHeight
    const need = this.layout.mode === 'tall' ? who + rows + 28 : Math.max(who, rows + 12)
    this.tall = Math.min(most, Math.ceil(need + slot.tip * 2 + 30 * this.scale))
    sheet.style.height = `${this.tall}px`
    sheet.style.setProperty('--tip', `${slot.tip}px`)
    this.slot.y = slot.top + most / 2
    this.mark?.()
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  faceBox(name) {
    return this.layout.people[name].box
  }

  /** 从一块牌的中心朝 way 走多远出它的边 */
  reach({ w }, [dx, dy], more) {
    const half = w / 2 + more
    return half / Math.max(Math.abs(dx), Math.abs(dx * .5 + dy * .866), Math.abs(dx * .5 - dy * .866))
  }

  /** 一条线的两头：直的，从牌边到牌边 */
  span(tie) {
    const { people } = this.layout
    const other = tie.from === tie.a ? tie.b : tie.a
    const [a, b] = [people[tie.from], people[other]]
    const long = Math.hypot(b.x - a.x, b.y - a.y)
    const way = [(b.x - a.x) / long, (b.y - a.y) / long]
    const [start, end] = [this.reach(a, way, 2), long - this.reach(b, way, 9 * this.layout.u)]
    return { from: [a.x + way[0] * start, a.y + way[1] * start], to: [a.x + way[0] * end, a.y + way[1] * end] }
  }

  /** 从几个人底下过。版面已经挑成 0，自测再数一遍 */
  crossed({ from, to }, tie) {
    return Object.entries(this.layout.people).filter(([name, p]) => name !== tie.a && name !== tie.b && Array.from({ length: 60 }, (_, i) => [mix(from[0], to[0], i / 59) - p.x, mix(from[1], to[1], i / 59) - p.y])
      .some(([x, y]) => Math.max(Math.abs(x), Math.abs(x * .5 + y * .866), Math.abs(x * .5 - y * .866)) < p.w / 2 + 2)).length
  }

  // ---------- 指到线 ----------

  listen() {
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    let near = null
    const aim = (target, point, wait) => {
      const tie = target instanceof Element ? tieAt(target) : null
      if (tie === near && wait === undefined) return
      near = tie
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.point(tie, point), wait ?? (tie ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    this.root.addEventListener('pointerleave', () => aim(null))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))          // 触屏没有悬停，点一下出字
    this.root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return this.person && !this.file && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie, near) {
    const on = tie && tie.drawn.target === 1 ? tie : null
    this.hot = on
    for (const other of this.tie) other.heat.to(on ? (other === on ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(on))
    this.wake()
    if (!on) return
    const { say, layout } = this
    say.firstChild.textContent = `${on.a}和${on.b}`
    say.lastChild.textContent = on.summary
    const along = ({ from, to }, n) => Array.from({ length: n }, (_, i) => [mix(from[0], to[0], (i + 1) / (n + 1)), mix(from[1], to[1], (i + 1) / (n + 1))])
    const pad = (box, by) => [box[0] - by, box[1] - by, box[2] + by, box[3] + by]
    const avoid = [
      ...Object.values(layout.people).map(({ box }) => ({ box: pad(box, 5), cost: 12 })),
      ...this.tiesOf(this.person).filter(other => other !== on).flatMap(other => along(this.span(other), 28).map(([x, y]) => ({ box: [x - 6, y - 6, x + 6, y + 6], cost: .7 }))),
      { box: pad([this.nav.offsetLeft, this.nav.offsetTop, this.nav.offsetLeft + this.nav.offsetWidth, this.nav.offsetTop + this.nav.offsetHeight], 4), cost: 8 },
    ]
    const spot = placeCaption({ points: along(this.span(on), 25), avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [12, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  // ---------- 档案 ----------

  /** 左边是这个人，右边是介绍和关系，自己往下滚。same：还是刚才写着的那个人（换窗口大小），停在读到的地方 */
  fill(name, same = false) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('salvage', name, same)
    this.content = name
    const row = (person, tie, href, more, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.portrait(person, 'portrait hex'), make('b', { textContent: person?.name ?? tie.b }), make('small', { textContent: more ?? '' }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), arrow()))
    const inside = this.tiesOf(name).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }), other.call)
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), '', tie.nation))
    const groups = [make('ul', {}, ...inside), make('ul', { className: 'beyond' }, ...beyond)].filter(group => group.children.length)
    const rest = bio && foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: () => { this.measure(); this.stretch(); this.wake() } })
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${me.name}的档案` }, ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), ...groups, ...(rest ? [rest] : []))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const section = this.data.sections[me.section]?.name
    const facts = factsOf(bio)
    this.big = this.portrait(me, `portrait large${me.face ? '' : ' relief'}`)
    this.sheet.replaceChildren(
      make('div', { className: 'who' }, make('div', { className: 'seat' }, this.big), this.words = make('div', { className: 'words' },
        make('h2', { textContent: me.name, tabIndex: -1 }),
        ...(me.real ? [make('div', { className: 'real', textContent: me.real })] : []),
        ...(section ? [make('div', { className: 'office', textContent: section })] : []),
        make('p', { textContent: me.why }),
        ...(me.fate ? [make('p', { textContent: me.fate })] : [])), ...(facts ? [facts] : [])),
      this.scroll = make('div', { className: 'scroll' }, list, more('up'), more('down')))
    this.mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    this.inks = [this.words, this.scroll, ...(facts ? [facts] : [])]
    this.measure()
    list.scrollTop = read.top
    this.mark()
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; this.mark() }, { passive: true })
    this.home = null
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.arms, ...[...this.face.values()].flatMap(face => [face.pale, face.gilt]), ...this.tie.flatMap(tie => [tie.drawn, tie.heat])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
    this.flow()
  }

  /** 海一直在流，和画面的动效分开走一个钟：停没停稳只看 frame。档案全打开、退出完、系统要求少动时停住 */
  flow() {
    const going = () => this.live && this.layout && !this.reducedMotion.matches && this.filed.value < 1 && (this.open.value > 0 || this.open.target > 0)
    if (this.flowing || !going()) return
    let last = 0
    const step = time => {
      this.flowing = 0
      if (!going()) return
      this.flowing = requestAnimationFrame(step)
      const passed = last ? (time - last) / 1000 : 1 / 60
      if (passed < .03 && !this.frame) return                            // 停稳以后一秒三十格就够，浪走得慢
      last = time
      this.swell += Math.min(.1, passed)
      if (!this.frame) this.live.draw(undefined, this.swell)             // 画面自己在动的时候，apply() 会画
    }
    this.flowing = requestAnimationFrame(step)
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    // 金牌开着又换了人：先转到侧面，看不见字的那一刻换内容，再转回来
    const stale = this.file && this.content !== this.person
    this.edge.to(stale ? 1 : 0)
    if (stale && (this.edge.value === 1 || this.filed.value < .03)) {
      this.fill(this.person)
      this.stretch()
      this.edge.to(0)
      this.focusWanted = true
    }
    const busy = [this.open, this.filed, this.edge, this.tallness, ...this.look, ...this.springs].map(part => part.step(seconds)).some(Boolean)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy || (this.file && this.content !== this.person)) this.wake()
  }

  apply() {
    if (!this.layout) return
    const { layout, root } = this
    const [mx, my] = layout.middle
    const opened = this.open.value * OPENING                          // 换成秒，下面都按秒写
    const filed = this.filed.value * FILING
    const rise = settle(opened / .75)                                 // 开场：从水面往上抽
    const still = this.arms.value
    const push = smooth(0, .75, filed) ** 1.35                        // 打开档案：往他那块牌推，越推越快
    const first = mix(1.9, 1, rise)
    const zoom = mix(1, CLOSE_UP, push)
    const [fx, fy] = this.look.map(spring => spring.value)
    const { slot } = this
    const seat = [mix(fx, slot.x, push), mix(fy, slot.y ?? fy, push)]          // 他那块牌现在在屏幕上哪里
    // 世界里一点 p 画到屏幕上：先推向他，再从环心抽开
    const z = zoom * first
    const shift = [mx + (seat[0] - fx * zoom - mx) * first, my + (seat[1] - fy * zoom - my) * first]
    const view = `translate(${shift[0]}px, ${shift[1]}px) scale(${z})`
    this.world.style.transform = view
    this.live?.draw({ shift, zoom: z, unit: layout.u, size: layout.size, reach: smooth(.75, 1.3, opened) * still, stand: smooth(.42, .64, opened) }, this.swell)
    this.faces.style.transform = view
    const soft = smooth(.12, .5, filed)                               // 近处的牌和环换成糊的那张
    this.ring.style.opacity = smooth(.05, .5, opened) * (1 - soft)
    this.bridge.style.opacity = mix(.12, 1, still)                    // 选了人：亮的桥淡掉，露出底下同一座沉在暗处的
    this.far.style.opacity = soft * .8
    this.far.style.visibility = soft > 0 ? 'visible' : 'hidden'
    for (const [cloud, from, reach] of [[this.low, .1, .55], [this.high, .15, 1.1]]) {
      const come = settle((opened - from) / .72)
      cloud.style.opacity = smooth(from, from + .3, opened)
      cloud.style.transform = `scale(${1 + (1 - come) * reach})`
    }
    const stretched = smooth(.75, 1.3, opened) * mix(LIFTED, 1, still)
    for (const { element, angle } of this.boom) element.style.transform = `rotate(${angle}rad) scaleX(${Math.max(.02, stretched)}) rotate(${-angle}rad)`
    this.booms.style.opacity = smooth(.6, .85, opened) * mix(.35, 1, still)

    const there = smooth(.5, .8, opened)
    const city = smooth(.3, 1, still)
    this.brand.style.opacity = there * city * (1 - soft)
    this.brand.style.transform = `translate(-50%, -50%) scale(${mix(.86, 1, there) * mix(.9, 1, city)})`
    this.brand.style.visibility = city > .01 && soft < 1 ? 'visible' : 'hidden'
    this.nav.style.opacity = smooth(.2, .6, opened)

    this.faces.style.opacity = 1 - smooth(.2, .55, filed)
    this.faces.style.visibility = filed < .56 ? 'visible' : 'hidden'
    for (const [name, face] of this.face) this.applyFace(name, face, opened, filed)
    this.ties.style.opacity = 1 - smooth(0, .15, filed)
    for (const tie of this.tie) this.applyTie(tie)
    this.applyBoard(filed, seat)
    root.classList.toggle('filing', filed > 0)
    this.settleFocus()
  }

  applyFace(name, { link, medal, gold, hot, name: label, opens, pale, gilt }, opened, filed) {
    const { x, y, head } = this.layout.people[name]
    const start = head ? .7 : .82
    const come = settle((opened - start) / .36)
    const [mx, my] = this.layout.middle
    const long = Math.hypot(x - mx, y - my) || 1
    const slide = head ? 0 : (1 - come) * -40 * this.layout.u                  // 小牌从环心方向往外滑到位
    const sunk = pale.value
    link.style.transform = `translate(${(x - mx) / long * slide}px, ${(y - my) / long * slide}px) translate(-50%, -50%) scale(${mix(.9, 1, come) * mix(1, .94, sunk)})`
    const mine = name === this.content && filed > 0
    link.style.opacity = smooth(start, start + .22, opened) * mix(1, .32, sunk)
    // 烧成金：先从中间亮起来，漫到整块，再退成金色
    const t = gilt.value
    const up = gilt.target === 1
    gold.style.opacity = smooth(up ? .3 : 0, up ? .62 : 1, t)
    hot.style.opacity = up ? smooth(0, .45, t) * (1 - smooth(.5, 1, t)) : 0
    hot.style.transform = `scale(${mix(.72, 1, smooth(0, .5, t))})`
    link.classList.toggle('gilded', t > .5)
    const quick = 1 - smooth(0, .15, filed)
    label.style.opacity = mine ? quick : 1
    opens.style.opacity = smooth(.6, 1, t) * quick
    medal.style.visibility = mine ? 'hidden' : 'inherit'                       // 他这块牌交给金牌的画布接着画，头像也是
  }

  applyTie(tie) {
    const { button, core, under, lamp, hit, drawn, heat } = tie
    if (button.hidden) return
    if (drawn.still && !drawn.value) { button.hidden = true; return }
    const span = this.span(tie)
    tie.hits = this.crossed(span, tie)
    const { from, to } = span
    const [x, y] = [mix(from[0], to[0], drawn.value), mix(from[1], to[1], drawn.value)]
    const d = `M${from[0].toFixed(1)} ${from[1].toFixed(1)}L${x.toFixed(1)} ${y.toFixed(1)}`
    for (const path of [core, under, hit]) path.setAttribute('d', d)
    lamp.setAttribute('cx', x)
    lamp.setAttribute('cy', y)
    const lit = smooth(.9, 1, drawn.value)
    lamp.setAttribute('r', (tie.strength === 1 ? 5.5 : 4) * this.layout.u ** .5 * mix(.5, 1, lit))
    lamp.style.opacity = mix(0, 1, lit)
    button.firstChild.style.opacity = heat.value < 0 ? mix(1, .35, -heat.value) : 1
    core.style.strokeWidth = `calc(var(--thick) * ${mix(1, 1.35, Math.max(0, heat.value))})`
  }

  /** 金牌：从他那块牌的大小展开；头像从牌里走到左上；字从左到右显出来 */
  applyBoard(filed, [x, y]) {
    const { board, sheet, slot } = this
    const on = filed > 0 && this.content
    board.style.visibility = on ? 'visible' : 'hidden'
    if (!on) { sheet.style.visibility = 'hidden'; return }
    const grow = smooth(.02, .75, filed) ** 1.35
    const w = this.layout.people[this.content].w
    const tall = this.tallness.value
    const [a, b, c] = [mix(w / 2, slot.wide / 2, grow), mix(w / 1.732, tall / 2, grow), mix(w / 3.464, tall / 2 - slot.tip, grow)]
    this.plate.draw(a, b, c, mix(w * .037, 10 * this.scale, grow), smooth(.6, 1, filed))
    const turn = this.edge.value * 90 * (this.edge.target ? 1 : -1)
    board.style.transform = `translate(${x}px, ${y}px)${turn ? ` perspective(1600px) rotateX(${turn}deg)` : ''}`
    // 头像
    const box = this.home ??= this.portraitHome()
    const move = grow                                                   // 和牌同一个快慢，走到哪都在牌里
    const wide = mix(w * FACE_WIDE, box.w, move)
    const scale = wide / box.w
    this.big.style.transform = `translate(${mix(-box.x, 0, move)}px, ${mix(-box.y - w / 1.732 * FACE_UP, 0, move)}px) scale(${scale})`
    // 字
    const shown = smooth(.65, FILING, filed)
    const cut = shown < 1 ? `inset(-8px ${((1 - shown) * 100).toFixed(2)}% -8px -8px)` : 'none'
    for (const ink of this.inks) Object.assign(ink.style, { opacity: smooth(.62, .8, filed), clipPath: cut })
    sheet.style.visibility = 'visible'
  }

  /** 档案里头像的中心离牌中心多远、多宽 */
  portraitHome() {
    const seat = this.big.parentElement
    let [x, y] = [seat.offsetWidth / 2, seat.offsetHeight / 2]
    for (let e = seat; e && e !== this.sheet; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop }
    return { x: x - this.slot.wide / 2, y: y - this.tall / 2, w: seat.offsetWidth }
  }
}
