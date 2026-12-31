// 龙门：夜里的一条街，五块牌子各带着自己的人。点一个人，没关系的断电，灯管从他写到有关系的人；再点一次，拉起一扇卷帘门。
// 摆在哪在 layout.js；牌子、街、铺子的图是 art/orgs/lungmen/ 出的，每块牌通电、没通电、照在街上的光各一张，这里只换透明度。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { GLOWS } from './glows.js'
import { layoutFor, shopFor } from './layout.js'
import { MARKS } from './marks.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const MARK_OF = { gov: 'dragon', lgd: 'shield', pl: 'penguin', lee: 'knot', slum: 'rat' }
const SIGN_PAD = { l: 92, t: 56, r: 92, b: 56 }                // signs.py 里牌子四周留的边，设计稿像素
const POWER_ON = { gov: .16, lgd: .30, lee: .40, pl: .50, slum: .58 }      // 开场走到几成时通电
const OPENING = 1.6
const SHUT = .30                       // 档案里换人：前三成门落下，后七成拉起来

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
const image = (name, className) => make('img', { src: picture(name), className, alt: '', draggable: false, decoding: 'sync' })
const icon = d => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d }))
const back = () => icon('M10 3 5 8l5 5')
const onward = () => { const arrow = icon('m6 3 5 5-5 5'); arrow.classList.add('arrow'); return arrow }
const px = value => `${Math.round(value * 100) / 100}px`

/** 每一帧只写变了的：没变的样式再写一遍，浏览器照样要重算 */
const written = new WeakMap()
const css = (element, name, value) => {
  let last = written.get(element)
  if (!last) written.set(element, last = {})
  const text = typeof value === 'number' ? String(Math.round(value * 1000) / 1000) : value
  if (last[name] === text) return
  last[name] = text
  element.style.setProperty(name, text)
}

/** 卷帘门：先猛后缓。照第 1 话 3:40.17–3:41.2，前四成时间走七成半 */
const START = smooth(-.12, .52, 0)      // 一上来就有速度：抓住门底猛地一抬
const lift = t => (t < .52 ? .76 * (smooth(-.12, .52, t) - START) / (1 - START) : .76 + .24 * settle((t - .52) / .48))

const BIOS = await loadBios('lungmen')

export const mount = options => new View(options)

class View {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                // 铺子里现在写着谁
    this.frame = 0
    this.lastTime = 0
    this.open = new Run(0, OPENING, .45)
    this.filed = new Run(0, 1.1, .6)   // 档案：铺子落到位、门拉起来，都从这一个进度算
    this.turn = new Run(1, .85)        // 档案里换人：门落下、换字、拉起来
    this.dusk = new Spring(0, 14)      // 选了人，街暗下去
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.street = make('img', { className: 'street', alt: '', draggable: false, decoding: 'sync' }),          // 街要比牌子先出来，不能等解码
      this.night = make('div', { className: 'night' }),
      this.glows = make('div', { className: 'glows' }),
      this.boards = make('div', { className: 'boards' }),
      this.crowd = make('div', { className: 'crowd' }),
      this.shade = make('div', { className: 'shade' }),
      this.shop = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '拉下卷帘')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.sign = new Map(Object.keys(data.sections).map(key => {
      const [off, on] = [image(`sign-${key}-off`), image(`sign-${key}-on`)]
      const board = make('div', { className: 'board-sign' }, off, on)
      this.boards.append(board)
      for (const each of [off, on]) each.decode().catch(() => {})             // 先解好，通电那一刻不用等
      const glow = key === 'slum' ? null : make('img', { alt: '', draggable: false, decoding: 'sync' })
      if (glow) this.glows.append(glow)
      return [key, { key, board, on, off, glow, power: new Spring(0, 34), dim: new Spring(0, 24) }]
    }))

    this.face = new Map(data.people.map(person => {
      const post = make('i', { className: 'post' })
      const hint = make('em', { ariaHidden: 'true' }, '档案', icon('m6 3 5 5-5 5'))
      const name = make('span', {}, person.name, ...(person.was ? [make('small', { textContent: person.was })] : []))
      const link = make('a', { className: 'person-link', draggable: false }, this.hex(person, true), name, hint)
      this.crowd.append(post, link)
      return [person.name, { person, link, post, name, hint, there: new Spring(0, 24), pale: new Spring(0, 24), halo: new Spring(0, 24) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [haze, tube, core, hit] = ['haze', 'tube', 'core', 'hit'].map(name => draw('path', { class: name }))
      button.append(draw('svg', { 'aria-hidden': 'true' }, haze, tube, core, hit))
      this.crowd.append(button)
      return { ...tie, button, paths: [haze, tube, core, hit], hit, core, reach: new Run(0, .46), power: new Spring(0, 34), hot: new Spring(0, 18), hits: 0 }
    })
    this.buildShop()
    // 图没取到就过一会儿再取：少一块牌子比慢半秒难看得多
    root.addEventListener('error', ({ target }) => {
      const name = target.tagName === 'IMG' ? 'src' : target.tagName === 'image' ? 'href' : null
      const tried = Number(target.dataset?.tried ?? 0)
      if (!name || tried > 4) return
      target.dataset.tried = tried + 1
      const address = target.getAttribute(name)
      setTimeout(() => target.getAttribute(name) === address && target.setAttribute(name, `${address.split('?')[0]}?${tried + 1}`), 250 * (tried + 1))
    }, true)
    this.listen()
  }

  buildShop() {
    this.stand = make('div', { className: 'stand' })
    this.plate = make('header', { className: 'plate' }, make('span', { className: 'crest' }), make('h2', { tabIndex: -1 }), make('span', { className: 'whose' }))
    this.who = make('div', { className: 'who' }, make('p'))
    this.list = make('div', { className: 'list', role: 'region', tabIndex: 0 })
    this.list.addEventListener('scroll', () => { if (this.read) this.read.top = this.list.scrollTop; this.edges() }, { passive: true })
    this.more = [['up', 'm4 10 4-4 4 4'], ['down', 'm4 6 4 4 4-4']].map(([way, d]) => {
      const button = make('button', { className: `more ${way}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, icon(d))
      button.addEventListener('click', () => this.list.scrollBy({ top: (way === 'up' ? -.6 : .6) * this.list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    })
    this.board = make('div', { className: 'blackboard' }, this.list, ...this.more)
    this.door = make('div', { className: 'door' }, make('i', { className: 'grip' }))
    this.shop.append(
      this.plate,                 // 名字排最前：打开档案焦点落在这里，再按 Tab 就进到介绍
      make('div', { className: 'room' }, this.who, this.board, make('i', { className: 'counter' }), make('i', { className: 'lampshade' })),
      make('div', { className: 'doorway' }, make('i', { className: 'slit' }), this.door),
      make('i', { className: 'sill' }), this.stand, this.spill = make('i', { className: 'spill' }))
    this.slit = this.shop.querySelector('.slit')
  }

  /** 六边形头像：一圈炎国的颜色。没有官方头像的，用他那块牌子的官方图案；外面又没有头像的人是空的 */
  hex(person, large) {
    const outer = hexagon([0, 0, 100, 115.47])
    const svg = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (large) svg.append(draw('path', { d: hexagon([-7, -8, 107, 123.5]), class: 'seat' }), draw('path', { d: hexagon([-9, -10.4, 109, 125.9]), class: 'halo-haze' }), draw('path', { d: hexagon([-9, -10.4, 109, 125.9]), class: 'halo' }))
    const id = `lm-${Math.random().toString(36).slice(2, 9)}`
    svg.append(draw('clipPath', { id }, draw('path', { d: outer })))
    const mark = MARKS[MARK_OF[person.section]]
    if (person.face) {
      svg.append(draw('path', { d: outer, class: 'ground' }), draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    } else if (mark) {
      svg.append(draw('path', { d: outer, class: `ground ${person.section}` }), this.mark(person.section, [50, 57.7], 66))
    } else svg.append(draw('path', { d: outer, class: 'unknown' }))
    svg.append(draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    return svg
  }

  mark(section, [x, y], size) {
    const { box: [w, h], d, weave } = MARKS[MARK_OF[section]]
    const k = size / Math.max(w, h)
    return draw('g', { transform: `translate(${x - w * k / 2} ${y - h * k / 2}) scale(${k})`, class: `ink ${section}` }, ...(weave ? [draw('path', { d: weave, class: 'weave' })] : []), draw('path', { d, 'fill-rule': 'evenodd' }))
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    const still = instant || this.reducedMotion.matches
    const mine = this.person ? this.tiesOf(this.person) : []
    this.near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.lit = new Set([...this.near].map(name => this.people.get(name)?.section).filter(Boolean))

    if (this.file) {
      if (this.filed.value === 0 || still) {
        this.turn.set(1)
        this.fill(this.person)
      } else if (this.content !== this.person) {
        // 门正在哪儿就从哪儿落下去；还没落到底又换人，只改要换成谁
        if (this.turn.value >= SHUT) this.turn.value = this.fallingFrom(this.doorAt())
        this.turn.to(1)
      }
    }
    this.filed.to(this.file ? 1 : 0)
    this.dusk.to(this.person ? 1 : 0)
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      face.pale.to(this.person && !this.near.has(name) ? 1 : 0)
      face.halo.to(chosen && !this.file ? 1 : 0)
      face.link.href = this.href({ person: name, file: chosen })
      face.link.setAttribute('aria-label', name + (face.person.was ? `，${face.person.was}` : '') + (chosen ? '，打开档案' : ''))
      face.link.classList.toggle('chosen', chosen)
      face.link.classList.toggle('away', Boolean(this.person) && !this.near.has(name))
    }
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      if (on && tie.button.hidden) tie.reach.set(0)
      tie.power.to(on ? 1 : 0)
      if (on) {
        tie.reach.to(1)
        tie.button.hidden = false
      }
      tie.button.tabIndex = on ? 0 : -1
    }
    this.crowd.inert = this.file
    this.shop.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (this.person && !this.file && this.size) this.routeTies()
    if (still) {
      this.filed.set(this.filed.target)
      this.turn.set(1)
      this.morph = null
      this.aimLights()
      for (const part of this.parts) part.set(part.target)
    }
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) {
      this.open.set(1)
      this.aimLights()
      for (const part of this.parts) part.set(part.target)
    }
    this.apply()
    this.wake()
  }

  exit() {
    this.open.to(0)
    this.point(null)
    this.wake()
  }

  focus() {
    this.owed = !this.reachable          // 铺子还没露出来、街上的人还藏着时，浏览器不给焦点，等露出来再给
    const target = this.file ? this.plate.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  get reachable() {
    return this.file ? this.filed.value > 0 : !this.person || this.filed.value < .29
  }

  resize(width, height) {
    this.size = [width, height]
    const layout = this.layout = layoutFor(width, height, this.data.people)
    const { u, cover, vp, origin, base, tall, font, small } = layout
    const { root } = this
    root.style.setProperty('--u', u)
    root.style.setProperty('--font', px(font))
    root.style.setProperty('--small', px(small))
    root.classList.toggle('tall', tall)
    const view = tall ? 'tall' : 'wide'
    if (this.view !== view) {
      this.view = view
      this.street.src = picture(`street-${view}`)
      for (const { key, glow } of this.sign.values()) if (glow) glow.src = picture(`glow-${view}-${key}`)
    }
    const place = (element, shift = 0, [x, y, w, h] = [0, 0, ...base]) => {
      element.style.width = px(w * cover)
      element.style.height = px(h * cover)
      element.style.transform = `translate(${px(vp[0] + (x - origin[0]) * cover + shift)}, ${px(vp[1] + (y - origin[1]) * cover)})`
    }
    place(this.street)
    for (const { key, board, glow } of this.sign.values()) {
      const { left, top, box, shift } = layout.signs[key]
      const [w, h] = [(box[2] - box[0]) + (SIGN_PAD.l + SIGN_PAD.r) * u * this.signScale(key), (box[3] - box[1]) + (SIGN_PAD.t + SIGN_PAD.b) * u * this.signScale(key)]
      Object.assign(board.style, { width: px(w), height: px(h), transform: `translate(${px(left - SIGN_PAD.l * u * this.signScale(key))}, ${px(top - SIGN_PAD.t * u * this.signScale(key))})` })
      if (glow) place(glow, shift, GLOWS[view][key])
    }
    for (const [name, { link, post }] of this.face) {
      const { x, y, r, foot, label } = layout.spots[name]
      link.style.setProperty('--r', px(r))
      link.style.transform = `translate(${px(x)}, ${px(y)})`
      post.hidden = !foot
      if (foot) Object.assign(post.style, { transform: `translate(${px(x)}, ${px(label[3])})`, height: px(foot - label[3]) })
    }
    this.routes = new Map()
    if (this.person && !this.file) this.routeTies()
    if (this.content) this.fill(this.content)
    this.prepare()
    this.apply()
  }

  /** 竖窗里牌子比横窗的小一圈，图按同样的比例缩 */
  signScale(key) {
    const { box, k } = this.layout.signs[key]
    return (box[2] - box[0]) / k / { gov: 300, lgd: 100, pl: 292, lee: 318, slum: 300 }[key]
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearTimeout(this.later)
    clearTimeout(this.timer)
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  linkOf(name) {
    return this.face.get(name)?.link ?? null
  }

  /** 这个人的线怎么绕。算一次记住，窗口变了重算 */
  routesOf(me) {
    if (this.routes.has(me)) return this.routes.get(me)
    const { spots, signs, width, height } = this.layout
    const centre = name => [spots[name].x, spots[name].y]
    const other = tie => (tie.a === me ? tie.b : tie.a)
    const far = tie => Math.hypot(spots[other(tie)].x - spots[me].x, spots[other(tie)].y - spots[me].y)
    const mine = this.tiesOf(me).sort((a, b) => far(a) - far(b))
    const near = new Set([me, ...mine.map(other)])
    const lit = new Set([...near].map(name => this.people.get(name).section))
    const done = []
    const result = mine.map(tie => {
      const to = other(tie)
      const blocks = [...this.people.keys()].flatMap(name => {
        const ends = name === me || name === to
        const label = { box: spots[name].label, cost: !near.has(name) ? .5 : ends ? .8 : 3 }
        return ends ? [label] : [{ box: [spots[name].x, spots[name].y, spots[name].r], cost: near.has(name) ? 3 : 1.2 }, label]
      })
      for (const [key, sign] of Object.entries(signs)) blocks.push({ box: sign.box, cost: lit.has(key) ? 3 : .9 })
      const ends = [me, to].map(name => [...centre(name), spots[name].r])
      const { curve, hits } = route(centre(me), centre(to), { blocks, view: [16, 16, width - 16, height - 16], others: done, ends })
      done.push(curve)
      const grow = ([x, y, r]) => [x, y, r * 1.02]
      return { tie, curve, hits, from: edgeOf(curve, grow(ends[0]), 'from'), to: edgeOf(curve, grow(ends[1]), 'to') }
    })
    this.routes.set(me, result)
    return result
  }

  routeTies() {
    this.routesOf(this.person).forEach(({ tie, ...how }) => Object.assign(tie, how, { drawnTo: -1 }))
  }

  /** 趁空把每个人的线都算好，第一次点就不会卡 */
  prepare() {
    clearTimeout(this.later)
    const left = [...this.people.keys()].filter(name => !this.routes.has(name))
    const next = () => {
      if (!left.length) return
      if (!this.frame) this.routesOf(left.shift())
      this.later = setTimeout(next, 30)
    }
    this.later = setTimeout(next, 400)
  }

  // ---------- 指到线 ----------

  listen() {
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, point, wait) => {
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.point(tieAt(target), point), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    this.root.addEventListener('pointerleave', () => aim(null))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.crowd.addEventListener('click', event => event.target.closest('.bond') && aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))
  }

  tieToward(target) {
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return this.person && !this.file && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie, near) {
    const on = tie && tie.power.target === 1 && tie.curve
    for (const each of this.tie) each.hot.to(!on ? 0 : each === tie ? 1 : -1)
    this.wake()
    const { say } = this
    if (!on) return say.classList.remove('shown')
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const along = (curve, from, to, n) => Array.from({ length: n }, (_, i) => pointOn(curve, mix(from, to, (i + 1) / (n + 1))))
    const { spots, signs } = this.layout
    const avoid = [
      ...Object.entries(spots).flatMap(([name, { face, label }]) => [face, label].map(box => ({ box, cost: this.near.has(name) ? 8 : .6 }))),
      ...Object.entries(signs).map(([key, { box }]) => ({ box, cost: this.lit.has(key) ? 5 : .5 })),
      { box: [this.nav.offsetLeft, this.nav.offsetTop, this.nav.offsetLeft + this.nav.offsetWidth, this.nav.offsetTop + this.nav.offsetHeight], cost: 8 },
      // 别把这个人的其他几条线拦腰盖住
      ...this.tiesOf(this.person).filter(other => other !== tie).flatMap(other => along(other.curve, other.from, other.to, 22).map(([x, y]) => ({ box: [x - 4, y - 4, x + 4, y + 4], cost: 1.6 }))),
    ]
    const { left, top } = placeCaption({ points: along(tie.curve, tie.from, tie.to, 25), avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 铺子 ----------

  /** 换成这个人的铺子：门头、左边的介绍和基础档案、玻璃板里的故事和关系、门外的头像，连同铺子的大小 */
  fill(name) {
    const me = this.people.get(name)
    const old = this.content && this.content !== name ? this.shopBox : null
    const bio = BIOS[name]
    this.read = null                  // 换字的时候单子会自己滚回去，别记
    const read = readingOf('lungmen', name, this.content === name)
    this.content = name
    const other = tie => this.people.get(tie.a === name ? tie.b : tie.a)
    const inside = this.tiesOf(name)
    const beyond = this.data.outside.filter(tie => tie.a === name)
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), onward()))
    const [crest, title, whose] = this.plate.children
    crest.replaceChildren(...(me.section ? [draw('svg', { viewBox: '0 0 100 100', 'aria-hidden': 'true' }, this.mark(me.section, [50, 50], 76))] : []))
    crest.hidden = !me.section
    // 点的是哪个名字，哪个就在前、写大；全名不一样的，小一号跟在后面
    title.replaceChildren(me.name, ...(me.full === me.name ? [] : [make('small', { textContent: me.full })]))
    title.ariaLabel = me.full
    whose.textContent = me.was ?? (me.section ? this.data.sections[me.section].name : '')
    this.shop.dataset.of = me.section ?? 'none'
    this.stand.replaceChildren(this.hex(me, true))

    const facts = factsOf(bio)
    const measure = shopFor(this.layout)
    this.who.replaceChildren(make('p', { textContent: me.why }), ...(facts && !measure.phone ? [facts] : []))
    const lists = [make('ul', { className: 'here' }, ...inside.map(tie => row(other(tie), tie, this.href({ person: other(tie).name, file: true }))))]
    if (beyond.length) lists.push(make('ul', { className: 'beyond' }, ...beyond.map(tie => row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))))
    const fold = bio && foldRows({ rows: lists.flatMap(list => [...list.children]), read, groups: lists, arrow: onward(), opened: () => this.edges() })
    this.list.replaceChildren(...(facts && measure.phone ? [facts] : []), ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), ...lists, ...(fold ? [fold] : []))
    this.list.ariaLabel = `${me.full}的档案`

    // 先按正文那一栏的宽排一遍，量出字有多高，再定铺子多高
    const { style } = this.shop
    const sized = box => {
      Object.assign(style, { left: px(box.left), top: px(box.top), width: px(box.width), height: px(box.height) })
      for (const key of ['front', 'roll', 'step', 'counter', 'face', 'intro', 'board', 'who', 'gap', 'pad', 'row', 'font', 'text']) style.setProperty(`--${key}`, px(box[key]))
      this.shop.classList.toggle('phone', box.phone)
    }
    sized({ ...measure, board: 0 })
    const box = this.shopBox = shopFor(this.layout, { facts: bio?.facts?.length, want: this.list.scrollHeight })
    sized(box)
    this.nav.style.left = px(Math.max(24, this.layout.tall ? box.left : 24))
    this.list.scrollTop = read.top
    this.read = read
    this.edges()
    // 门关死的那一刻换大小：新的铺子先按旧的大小画，再长到自己的大小
    this.morph = old ? { x: old.width / box.width, y: old.height / box.height } : null
  }

  edges() {
    const { scrollTop, clientHeight, scrollHeight } = this.list
    this.board.toggleAttribute('data-more-above', scrollTop > 2)
    this.board.toggleAttribute('data-more-below', scrollTop + clientHeight < scrollHeight - 2)
  }

  /** 门现在升到几成。0 关着，1 全开 */
  doorAt() {
    const opened = lift(clamp01((this.filed.value - .34) / .62))
    const turned = this.turn.value < SHUT ? 1 - (this.turn.value / SHUT) ** 2 : lift((this.turn.value - SHUT) / (1 - SHUT))
    return Math.min(opened, turned)
  }

  fallingFrom(opened) {
    return SHUT * Math.sqrt(clamp01(1 - opened))
  }

  // ---------- 每一帧 ----------

  get parts() {
    return [this.dusk,
      ...[...this.sign.values()].flatMap(sign => [sign.power, sign.dim]),
      ...[...this.face.values()].flatMap(face => [face.there, face.pale, face.halo]),
      ...this.tie.flatMap(tie => [tie.reach, tie.power, tie.hot])]
  }

  /** 每块牌现在该有多亮、每个人出没出来，都看开场走到哪、选了谁、档案开没开 */
  aimLights() {
    const t = this.open.value
    const up = this.open.target === 1
    for (const sign of this.sign.values()) {
      const since = (t - POWER_ON[sign.key]) * OPENING
      let power = 0
      if (since >= 0) {
        if (!up) power = 1
        else if (sign.key === 'gov') power = since < .16 ? .45 : since < .24 ? .02 : 1          // 半亮、灭、全亮：定档PV 0:51.38–0:51.62
        else if (sign.key === 'slum') power = smooth(0, .22, since)                            // 它不通电，是被别人照亮的
        else power = since < .1 ? .5 : 1
      }
      if (!up && t < .7) power = 0
      if (this.person && !this.lit.has(sign.key)) power = 0
      if (this.file) power = 0
      sign.power.to(power)
      sign.dim.to(this.person && !this.lit.has(sign.key) ? 1 : 0)
    }
    const order = {}
    for (const { person, there } of this.face.values()) {
      const key = person.section ?? 'slum'
      const turn = order[key] = (order[key] ?? -1) + 1
      there.to(up ? (t >= Math.min(.93, POWER_ON[key] + (.16 + turn * .05) / OPENING) ? 1 : 0) : t > .55 ? 1 : 0)
    }
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.aimLights()
    const runs = [this.open, this.filed, this.turn].map(part => part.step(seconds)).some(Boolean)
    if (this.file && this.content !== this.person && this.turn.value >= SHUT) {
      this.fill(this.person)
      this.focus()
    }
    this.aimLights()
    const busy = this.parts.map(part => part.step(seconds)).some(Boolean) || runs
    this.apply()
    if (this.owed && this.reachable) this.focus()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  apply() {
    if (!this.layout) return
    const filed = this.filed.value
    const t = this.open.value
    const town = smooth(0, .24, t)
    css(this.street, 'opacity', town)
    css(this.night, 'opacity', this.dusk.value * .55)
    css(this.nav, 'opacity', smooth(.7, 1, t))
    for (const { power, dim, on, off, glow } of this.sign.values()) {
      css(on, 'opacity', power.value)
      css(off, 'opacity', town * mix(1, .7, dim.value))
      if (glow) {
        css(glow, 'opacity', power.value)
        glow.hidden = power.value < .004
      }
    }
    for (const { link, post, there, pale, halo, hint, name } of this.face.values()) {
      const seen = there.value
      css(link, '--pale', pale.value)
      css(link, 'opacity', seen)
      css(post, 'opacity', seen * mix(1, .35, pale.value))
      css(link, '--halo', halo.value)
      css(hint, 'opacity', halo.value)
      css(name, '--was', 1 - halo.value)
    }
    for (const tie of this.tie) {
      if (tie.button.hidden) continue
      if (tie.power.still && !tie.power.value) {
        tie.button.hidden = true
        tie.reach.set(0)
        continue
      }
      if (!tie.curve) continue
      const reach = 1 - (1 - clamp01((tie.reach.value - .16) / .84)) ** 2.4
      if (tie.drawnTo !== reach) {
        tie.drawnTo = reach
        const d = piece(tie.curve, tie.from, mix(tie.from, tie.to, reach))
        for (const path of tie.paths) path.setAttribute('d', d)
      }
      css(tie.button, 'opacity', reach ? tie.power.value * (tie.hot.value < 0 ? mix(1, .55, -tie.hot.value) : 1) : 0)
      css(tie.button, '--hot', Math.max(0, tie.hot.value))
    }
    this.applyShop(filed)
  }

  applyShop(filed) {
    const { shop, shopBox, layout } = this
    const arrive = 1 - (1 - clamp01(filed / .30)) ** 2.6
    css(this.shade, 'opacity', arrive * .5)
    css(this.crowd, 'opacity', 1 - arrive)
    css(this.crowd, 'visibility', arrive === 1 ? 'hidden' : 'visible')
    shop.classList.toggle('moving', filed > 0 && filed < 1)
    css(shop, 'visibility', filed ? 'visible' : 'hidden')
    if (!filed || !shopBox) return
    // 铺子从他的头像那里长出来：门外那枚头像从首屏的位置、大小走到门槛上
    const spot = layout.spots[this.content]
    const end = [shopBox.left + (shopBox.tall ? 32 + shopBox.face * .866 : 24 * layout.u + shopBox.who / 2), shopBox.top + shopBox.height - (shopBox.tall ? 0 : shopBox.step) - shopBox.face]
    if (shopBox.tall) end[1] = shopBox.top + shopBox.front + shopBox.roll + shopBox.gap + shopBox.intro / 2 - 6
    const small = mix(spot.r / shopBox.face, 1, arrive)
    const at = [mix(spot.x, end[0], arrive), mix(spot.y, end[1], arrive)]
    let [sx, sy] = [small, small]
    if (this.morph) {
      const grown = smooth(SHUT, SHUT + .24, this.turn.value)
      sx *= mix(this.morph.x, 1, grown)
      sy *= mix(this.morph.y, 1, grown)
      if (grown === 1) this.morph = null
    }
    const fixed = [end[0] - shopBox.left, end[1] - shopBox.top]
    const pivot = this.morph ? [shopBox.width / 2, shopBox.height] : fixed
    css(shop, 'transform-origin', `${px(pivot[0])} ${px(pivot[1])}`)
    css(shop, 'transform', `translate(${px(at[0] - end[0])}, ${px(at[1] - end[1])}) scale(${sx}, ${sy})`)
    css(shop, 'opacity', smooth(0, .12, filed))
    const door = this.doorAt()
    const travel = 1 - shopBox.roll / (shopBox.height - shopBox.front - shopBox.step)
    css(this.door, 'transform', `translateY(${-door * travel * 100}%)`)
    css(this.slit, 'opacity', smooth(.27, .35, filed) * (1 - smooth(.6, 1, door)))
    css(this.spill, 'opacity', door)
    const words = this.turn.value < 1 ? (this.turn.value < SHUT ? 1 : smooth(SHUT, SHUT + .2, this.turn.value)) : smooth(.72, .95, filed)
    css(this.plate, '--words', words)
  }
}
