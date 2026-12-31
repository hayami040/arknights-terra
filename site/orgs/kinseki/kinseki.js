// 金石会：会长家那面摞起来的电视墙，一人一台。点一台看他的关系，再点一次换到他的台，屏幕里是他的档案。
// 墙、屏幕里的雪花和光在 wall.js（用显卡画）；每台在哪、多大在 places.js；这里管三层怎么换、字、线和键盘焦点。

import { mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { CASES, PLACES } from './places.js'
import { SNOW, Wall } from './wall.js'
import { WORDS } from './words.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const FIRST = '铁斋'                    // 开场第一台亮、退出最后一台灭的
const OPENING = 1.2                    // 开场多长（秒），下面 GATES 都按它算
const FILING = 1.05
const LANDED = .56                    // 档案电视到位是第几秒；往后只剩雪花散开、字出来
const DARK_NAME = .36                  // 关掉的电视上名字还剩多亮
const PHONE = .7                       // 画面缩到这么小就是手机：档案电视撑满窗口，基础档案挪进单子最上面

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
const icon = (d, name = '') => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, class: name, 'aria-hidden': 'true' }, draw('path', { d }))
const back = () => icon('M10 3 5 8l5 5')
/** 那套又窄又高的字。fold：名字里有间隔号的折成两行 */
const word = (name, fold = false) => {
  const { box, d } = (fold && WORDS[`${name}/`]) || WORDS[name]
  return draw('svg', { viewBox: box.join(' '), class: 'word', 'aria-hidden': 'true' }, draw('path', { d }))
}
/** 看得见的是矢量字，读屏软件读的是藏着的真文字 */
const said = text => make('span', { className: 'read', textContent: text })
const rgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255)
const middle = ([x0, y0, x1, y1]) => [(x0 + x1) / 2, (y0 + y1) / 2]

/** edgeOf 一格一格找，长线一格有六七像素；在那一格里再对半找，接点才正好压在机壳边上。inward 是往框里走的方向 */
const exact = (curve, [left, top, right, bottom], outside, inward) => {
  let [out, within] = [outside, outside + inward / 160]
  for (let i = 0; i < 8; i += 1) {
    const t = (out + within) / 2
    const [x, y] = pointOn(curve, t)
    if (x > left - 1 && x < right + 1 && y > top - 1 && y < bottom + 1) within = t
    else out = t
  }
  return out
}

const BIOS = await loadBios('kinseki')

export const mount = options => new View(options)

class View {
  /** root 空容器；data 是 site/data/orgs/kinseki.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                // 档案屏幕上现在写的是谁
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.lastTime = 0
    this.snowTime = 0
    this.open = new Run(0, OPENING, .4)
    this.filed = new Run(0, FILING, .95)     // 收回时从 LANDED 那一刻起走，实际约半秒
    this.veil = new Spring(0, 26)      // 换台时盖住档案屏幕的雪花
    this.turn = new Spring(0, 14)      // 旋钮转到多少度
    this.mode = null
    this.routes = { wide: new Map(), tall: new Map() }
    this.build()
    this.snowing = setInterval(() => this.snow(), SNOW * 1000)
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const [kai, city] = Object.values(data.sections)
    root.append(
      this.canvas = make('canvas', { className: 'wall', ariaHidden: 'true' }),
      this.scene = make('div', { className: 'scene' },
        this.brand = make('h1', { className: 'brand', tabIndex: -1 }, word(kai.name), said(kai.name)),
        this.second = make('p', { className: 'brand second' }, word(city.name), said(city.name)),
        this.sets = make('div', { className: 'sets' }),
        this.ties = make('div', { className: 'bonds' })),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.wall = Wall.create(this.canvas)
    root.classList.toggle('plain', !this.wall)                    // 没有显卡画布：墙是一张图，屏幕用样式画
    this.putBack = make('a', { className: 'leave' }, back(), '放回电视墙')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.tv = new Map(data.people.map((person, i) => {
      const glass = make('span', { className: 'glass' }, person.face ? this.hex(person) : word(person.name, true))
      const name = person.face ? word(person.name) : null
      const lip = make('span', { className: 'lip' }, ...(name ? [name] : []), make('em', { textContent: person.role ?? '' }), make('strong', { textContent: '档案' }, back()))
      const link = make('a', { className: `tv${person.face ? '' : ' blank'}`, draggable: false }, glass, lip, make('span', { className: 'ring' }))
      if (person.screen) link.style.setProperty('--screen', person.screen)
      this.sets.append(link)
      return [person.name, { person, link, glass, lip, ring: link.lastChild, seed: (i * 7 + 3) % 31 / 31, tint: person.screen ? rgb(person.screen) : null, lit: new Spring(1, 15), flash: new Spring(0, 21), chosen: new Spring(0, 16) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [under, core, hit] = ['under', 'core', 'hit'].map(name => draw('path', { class: name }))
      const plugs = [0, 1].map(() => draw('g', { class: 'plug' }, draw('circle', { r: 7.5 }), draw('circle', { r: 4.6 })))
      button.append(draw('svg', { 'aria-hidden': 'true' }, under, core, hit, ...plugs))
      this.ties.append(button)
      return { ...tie, button, under, core, hit, plugs, drawn: new Run(0, .38, .2), wait: 0, hits: 0 }
    })
    this.buildFile()
    this.listen()
  }

  /** 六边形头像；没有官方头像的自己人是一片雪花，外面的人是空的 */
  hex(person, own = true) {
    const outer = hexagon([0, 0, 100, 115.47])
    const shape = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    const id = `hex-${Math.random().toString(36).slice(2, 9)}`
    if (person.face) {
      shape.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'behind' }),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }),
        draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    } else if (own) {
      shape.append(draw('clipPath', { id }, draw('path', { d: outer })),
        draw('image', { href: this.static, x: -180, y: 0, width: 696, height: 520, 'clip-path': `url(#${id})` }), draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    } else shape.append(draw('path', { d: outer, class: 'nobody' }))
    return shape
  }

  /** 一张定住的雪花，档案和小头像用；墙上会动的那种在 wall.js */
  get static() {
    if (this.staticUrl) return this.staticUrl
    const canvas = Object.assign(document.createElement('canvas'), { width: 348, height: 260 })
    const context = canvas.getContext('2d')
    const image = context.createImageData(348, 260)
    let r = 77
    const random = () => (r = r * 16807 % 2147483647) / 2147483647
    for (let y = 0; y < 260; y += 1) {
      const line = (.78 + .34 * Math.sin(y * .034 + 1)) * (.86 + .28 * random())
      for (let x = 0; x < 348; x += 1) {
        const v = (30 + (random() * .7 + .3 * random()) ** 1.9 * 225) * line
        image.data.set([v * .74, v * .95, v, 255], (y * 348 + x) * 4)
      }
    }
    context.putImageData(image, 0, 0)
    this.staticUrl = canvas.toDataURL('image/png')
    return this.staticUrl
  }

  buildFile() {
    this.sheet.append(
      this.case = make('div', { className: 'case' }),
      this.marks = make('div', { className: 'marks' }, make('i'), make('i')),
      this.page = make('div', { className: 'page' },
        this.inner = make('div', { className: 'inner' }),
        this.cover = make('div', { className: 'cover' })))
    // 单子的外框一直留着，换人只换里面的字：介绍接着关系，一起滚
    this.list = make('div', { className: 'list', role: 'region', tabIndex: 0 })
    this.list.addEventListener('scroll', () => { if (this.read) this.read.top = this.list.scrollTop; this.edges() }, { passive: true })
    this.reel = make('div', { className: 'reel' }, this.list, ...[['up', 'm4 10 4-4 4 4'], ['down', 'm4 6 4 4 4-4']].map(([way, d]) => {
      const button = make('button', { className: `more ${way}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, icon(d))
      button.addEventListener('click', () => this.list.scrollBy({ top: (way === 'up' ? -.6 : .6) * this.list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }))
    this.cover.style.backgroundImage = `linear-gradient(rgb(8 14 16 / .36) 0 0), url(${this.static})`
    this.root.style.setProperty('--static', `url(${this.static})`)
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    const still = instant || this.reducedMotion.matches
    this.point(null)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])

    if (this.file) {
      if (before.file && before.person !== this.person) this.turn.to(this.turn.target + 30)
      if (!before.file && !this.filed.value) this.content = null          // 重新打开的：从头看；后退回来的停在读到的地方
      if (still || this.filed.value < .5) this.fill(this.person)
      if (!still && this.filed.value === 0) this.veil.set(1)
    }
    if (!this.file) this.filed.value = Math.min(this.filed.value, LANDED / FILING)          // 到位以后那一段机器没动，收的时候不用白等
    this.filed.to(this.file ? 1 : 0)

    for (const [name, set] of this.tv) {
      const chosen = name === this.person
      const on = !this.file && (!this.person || near.has(name)) ? 1 : 0
      if (!still && (on > set.lit.target || (chosen && !this.file && before.person !== name))) set.flash.set(Math.max(set.flash.value, .9)).to(0)
      set.lit.to(on)
      set.chosen.to(chosen && !this.file ? 1 : 0)
      set.link.href = this.href({ person: name, file: chosen })          // 再点一次就是打开档案
      set.link.setAttribute('aria-label', [name, set.person.role, chosen && '打开档案'].filter(Boolean).join('，'))
      set.link.classList.toggle('chosen', chosen)
    }
    let turn = 0
    for (const tie of [...this.tie].sort((a, b) => a.strength - b.strength)) {
      const on = !this.file && mine.includes(tie)
      if (on) {
        if (!tie.drawn.value) tie.root = this.person          // 从谁那头长出来，收也收回谁那头；画到一半换了人不变，不然线会突然换头
        this.trace(tie)
        if (tie.drawn.target !== 1 && tie.drawn.value === 0) tie.wait = .08 + .02 * turn
        turn += 1
        tie.button.hidden = false
      } else tie.wait = 0
      tie.drawn.to(on ? 1 : 0)
      tie.button.tabIndex = on ? 0 : -1
    }
    this.scene.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (still) this.stand(instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  /** 直接到位。系统开了“减少动态效果”时，明暗和淡入淡出还留着，别的都不演 */
  stand(all) {
    for (const tie of this.tie) { tie.wait = 0; tie.drawn.set(tie.drawn.target) }
    this.turn.set(this.turn.target)
    this.veil.set(0)
    this.filed.set(this.filed.target)
    for (const set of this.tv.values()) {
      set.flash.set(0)
      if (all) { set.lit.set(set.lit.target); set.chosen.set(set.chosen.target) }
    }
  }

  enter(instant = false) {
    this.entered = true
    this.open.to(1)
    if (instant || this.file || this.reducedMotion.matches) this.open.set(1)          // 直接回到某份档案时，墙在它后面，不用再开一遍场
    this.apply()
    this.wake()
  }

  exit() {
    this.entered = false
    this.open.to(0)
    if (this.reducedMotion.matches) this.open.set(1)          // 整层由外壳淡掉，里面不用再演
    this.point(null)
    this.wake()
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他，什么都没选落在标题上 */
  focus() {
    const target = this.file ? this.inner.querySelector('h2') : this.person ? this.tv.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  resize(width, height, density = devicePixelRatio) {
    this.size = [width, height]
    const mode = width / height < 1.02 ? 'tall' : 'wide'
    const place = this.place = PLACES[mode]
    const scale = Math.min(width / place.size[0], height / place.size[1])
    this.at = { scale, left: (width - place.size[0] * scale) / 2, top: (height - place.size[1] * scale) / 2 }
    this.root.style.setProperty('--s', scale)
    this.root.style.setProperty('--k', scale * place.k)
    this.root.classList.toggle('tall', mode === 'tall')
    if (this.mode !== mode) {
      this.mode = mode
      this.wall?.use(mode, (m, state) => picture(`${m}-${state}`), () => { this.paint() })
      if (!this.wall) this.canvas.style.backgroundImage = `url(${picture(`${mode}-off`)})`
      this.prepare()
    }
    if (!this.wall) {
      const [padX, padY] = place.pad.map(v => v * scale)
      Object.assign(this.canvas.style, { backgroundSize: `${place.size[0] * scale + 2 * padX}px ${place.size[1] * scale + 2 * padY}px`, backgroundPosition: `${this.at.left - padX}px ${this.at.top - padY}px` })
    }
    this.wall?.resize(width, height, Math.min(2, density))
    const put = (element, [x0, y0, x1, y1]) => Object.assign(element.style, { left: `${x0}px`, top: `${y0}px`, width: `${x1 - x0}px`, height: `${y1 - y0}px` })
    for (const [name, set] of this.tv) {
      const { box, screen, pale } = place.sets[name]
      const [x, y] = box
      put(set.link, this.toWindow(box))
      put(set.glass, screen.map((v, i) => (v - (i % 2 ? y : x)) * scale))
      set.link.classList.toggle('pale', pale)
      set.lip.style.height = `${(box[3] - screen[3]) * scale}px`
    }
    for (const [element, bay] of [[this.brand, place.bays[0]], [this.second, place.bays[1]]]) {
      const above = mode === 'tall' && bay !== place.bays[0] ? place.bays[0].floor + 26 : 0
      const [x, y] = this.toWindow([bay.x0 + (mode === 'tall' ? 20 : bay === place.bays[0] ? 36 : 26), (above + bay.top) / 2])
      Object.assign(element.style, { left: `${x}px`, top: `${y}px` })
    }
    // 档案电视站在地台上，靠右。竖窗里字要往下排，机器往上接高：上下两头照原样，中间那截拉长（longer）
    const kind = CASES[mode]
    const tall = mode === 'tall'
    const phone = tall && scale < PHONE
    const right = tall ? 804 : 1412
    const [w, h] = kind.size
    const foot = this.toWindow([0, place.bays.at(-1).floor])[1]
    this.slot = this.toWindow([right - w, place.bays.at(-1).floor - h, right, place.bays.at(-1).floor])
    if (tall) this.slot[1] = phone ? 12 : Math.max(16, this.slot[1] - 160 * scale)
    if (phone) this.slot[3] = height - (height - foot) / 2 - 32          // 一直站到按钮上面
    const longer = this.slot[3] - this.slot[1] - h * scale
    put(this.sheet, this.slot)
    put(this.page, kind.screen.map((v, i) => v * scale + (i === 3 ? longer : 0)))
    const image = `url(${picture(`case-${mode}`)})`
    Object.assign(this.case.style, tall ? { backgroundImage: '', borderWidth: `${60 * scale}px 0 ${120 * scale}px`, borderImage: `${image} 120 0 240 fill` } : { backgroundImage: image, borderWidth: 0, borderImage: '' })
    for (const [i, mark] of [...this.marks.children].entries()) {
      const knob = kind.knobs[i]
      mark.hidden = !knob
      if (knob) Object.assign(mark.style, { left: `${knob[0] * scale}px`, top: `${knob[1] * scale + longer}px`, height: `${knob[2] * scale}px` })
    }
    this.root.style.setProperty('--text', `${Math.max(16, Math.round(16 * scale))}px`)          // 取整数，不然一行会少排一个字
    if (this.phone !== phone) {
      this.phone = phone
      this.root.classList.toggle('phone', phone)
      if (this.content) this.fill(this.content, true)
    }
    this.root.style.setProperty('--foot', `${height - foot}px`)
    this.root.style.setProperty('--side', `${this.at.left + (mode === 'tall' ? 16 : 36) * scale}px`)
    for (const tie of this.tie) if (!tie.button.hidden) this.trace(tie)
    this.edges()
    this.apply()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearInterval(this.snowing)
    clearTimeout(this.preparing)
    this.gone = true
    this.wall?.destroy()
  }

  /** 一倍画面上的点或框 → 窗口像素 */
  toWindow(points) {
    const { scale, left, top } = this.at
    return points.map((v, i) => (i % 2 ? top : left) + v * scale)
  }

  boxOf(name) {
    return this.toWindow(this.place.sets[name].box)
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 在一倍的画面上绕，绕一次就记住；窗口变大变小只是跟着缩放 */
  way(tie, mode = this.mode) {
    const known = this.routes[mode]
    const key = `${tie.a}|${tie.b}`
    if (!known.has(key)) {
      const { sets, size, bays } = PLACES[mode]
      const [a, b] = [sets[tie.a].box, sets[tie.b].box]
      const blocks = Object.keys(sets).filter(name => name !== tie.a && name !== tie.b).map(name => ({ box: sets[name].box, cost: 3 }))
      const { curve, hits } = route(middle(a), middle(b), { blocks, view: [mode === 'tall' ? 10 : 16, bays[0].top + 6, size[0] - (mode === 'tall' ? 10 : 16), bays.at(-1).floor], ends: [a, b] })
      known.set(key, { curve, hits, from: exact(curve, a, edgeOf(curve, a, 'from', 1), -1), to: exact(curve, b, edgeOf(curve, b, 'to', 1), 1) })
    }
    return known.get(key)
  }

  trace(tie) {
    const { curve, hits, from, to } = this.way(tie)
    Object.assign(tie, { hits, from, to, curve: curve.map(p => this.toWindow(p)) })
  }

  /** 趁空把每条线都绕好，第一次选人时就不用当场算 */
  prepare() {
    clearTimeout(this.preparing)
    const { mode } = this
    const next = i => {
      if (this.gone || mode !== this.mode || i >= this.tie.length) return
      this.way(this.tie[i], mode)
      this.preparing = setTimeout(next, 24, i + 1)
    }
    this.preparing = setTimeout(next, 60, 0)
  }

  // ---------- 指到线 ----------

  listen() {
    let timer = 0
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, wait) => {
      clearTimeout(timer)
      timer = setTimeout(() => this.point(tieAt(target)), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, 0))
    this.ties.addEventListener('click', event => aim(event.target, 0))          // 触屏没有悬停，点一下出字
  }

  /** 指着另一台，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    const other = [...this.tv].find(([, { link }]) => link.contains(target))?.[0]
    return this.person && !this.file && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie) {
    const on = tie && tie.drawn.target === 1 ? tie : null
    this.ties.classList.toggle('pointed', Boolean(on))
    for (const other of this.tie) other.button.classList.toggle('lit', other === on)
    this.say.classList.toggle('shown', Boolean(on))
    if (!on) return
    this.say.firstChild.textContent = `${on.a}和${on.b}`
    this.say.lastChild.textContent = on.summary
  }

  // ---------- 档案 ----------

  /** 换成这个人的字：左边是头像、名字和基础档案，右边是介绍，下面接着他的关系。again：同一个人重排一遍 */
  fill(name, again = false) {
    if (this.content === name && !again) return
    const read = readingOf('kinseki', name, this.content === name)
    this.read = null                  // 换字的时候单子会自己滚回去，别记
    this.content = name
    const me = this.people.get(name)
    const bio = BIOS[name]
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person, !nation), make('b', { textContent: person.name, className: person.name.length > 6 ? 'long' : '' }), make('span', { textContent: tie.summary }), make('i', { textContent: nation ?? '' }), icon('m6 3 5 5-5 5', 'arrow')))
    const inside = this.tiesOf(name).sort((a, b) => a.strength - b.strength).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).sort((a, b) => a.strength - b.strength).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const notes = [...(me.now ? [me.now] : []), ...(me.alias?.split('，') ?? [])]          // 后来怎样了，然后是别的名字
    const title = make('h2', { tabIndex: -1 }, word(name, !me.face), said(name))
    const portrait = make('div', { className: `portrait${me.face ? '' : ' blank'}` }, ...(me.face ? [this.hex(me)] : [title]))
    if (me.screen) portrait.style.background = me.screen
    const facts = factsOf(bio)
    const words = make('div', { className: 'words' }, ...(me.face ? [title] : []),
      make('p', { textContent: me.why }), ...(notes.length ? [make('em', {}, ...notes.map(line => make('span', { textContent: line })))] : []), ...(facts && !this.phone ? [facts] : []))
    const lists = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const story = bio && storyOf(bio, this.data, BIOS._words)
    const fold = bio && foldRows({ rows: [...inside, ...beyond], read, groups: lists, arrow: icon('m6 3 5 5-5 5', 'arrow'), opened: () => this.edges() })
    this.list.replaceChildren(...(facts && this.phone ? [facts] : []), ...(story ? [story] : []), ...lists, ...(fold ? [fold] : []))
    this.list.ariaLabel = `${me.full}的档案`
    this.inner.replaceChildren(make('div', { className: 'who' }, portrait, words), this.reel)
    this.parts = [portrait, words, ...this.list.querySelectorAll(':scope > :not(ul), li')]
    this.list.scrollTop = read.top
    this.read = read
    this.edges()
  }

  /** 单子那头还有没有内容，有就淡出边缘 */
  edges() {
    const { scrollTop, clientHeight, scrollHeight } = this.list
    this.reel.toggleAttribute('data-more-above', scrollTop > 2)
    this.reel.toggleAttribute('data-more-below', scrollTop + clientHeight < scrollHeight - 2)
  }

  // ---------- 每一帧 ----------

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.snowTime += seconds
    const parts = [this.open, this.filed, this.turn, ...[...this.tv.values()].flatMap(set => [set.lit, set.flash, set.chosen])]
    let busy = parts.map(part => part.step(seconds)).some(Boolean)
    for (const tie of this.tie) {
      if (tie.wait > 0) { tie.wait -= seconds; busy = true; continue }
      const before = tie.drawn.value
      busy = tie.drawn.step(seconds) || busy
      if (tie.drawn.value === 1 && before < 1 && !this.reducedMotion.matches) this.tv.get(tie.a === this.person ? tie.b : tie.a).flash.set(.5).to(0)          // 线接上了，那台闪一下
    }
    // 雪花盖到底了才换内容；换好了、机器也到位了，再散开
    if (this.file && this.content !== this.person && (this.veil.value > .95 || this.filed.value < .5)) { this.fill(this.person); this.focus() }
    this.veil.to(this.file ? (this.content !== this.person || this.filed.value * FILING < LANDED ? 1 : 0) : this.filed.value ? 1 : 0)
    busy = this.veil.step(seconds) || busy || this.veil.target !== this.veil.value
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  /** 停稳以后只有雪花还在走：不算“还在动”，看不见、档案盖着、系统要求少动时不走 */
  snow() {
    if (!this.wall || !this.entered || this.frame || document.hidden || this.reducedMotion.matches || this.filed.value === 1) return
    this.snowTime += SNOW
    this.paint()
  }

  /** 开场走到第几秒时，这一台亮几成；倒着走就是退出时一台台灭 */
  gateOf(name) {
    if (!this.gates) {
      const { sets } = PLACES.wide
      const [x, y] = middle(sets[FIRST].box)
      const far = Object.entries(sets).map(([other, { box }]) => [other, Math.hypot(middle(box)[0] - x, middle(box)[1] - y)])
      const most = Math.max(...far.map(([, d]) => d))
      this.gates = new Map(far.map(([other, d]) => [other, other === FIRST ? 0 : .45 + .46 * d / most]))
    }
    return this.gates.get(name)
  }

  apply() {
    if (!this.size) return
    const now = this.open.value * OPENING
    const filed = this.filed.value * FILING

    // 开场先只看见一台，再一下退到整面墙
    const close = 1 - settle((now - .30) / .26)
    const zoom = mix(1, 2.4, close)
    const [x, y] = middle(this.boxOf(FIRST))
    const [w, h] = this.size
    const shift = [mix(0, w / 2 - x, close) + x * (1 - zoom), mix(0, h / 2 - y, close) + y * (1 - zoom)]
    this.view = { zoom, shift }
    this.scene.style.transform = close ? `translate(${shift[0]}px, ${shift[1]}px) scale(${zoom})` : ''
    this.brand.style.opacity = this.second.style.opacity = smooth(.98, 1.04, now)
    this.nav.style.opacity = smooth(1, 1.2, now)
    this.scene.style.opacity = mix(1, .42, smooth(0, .5, filed))

    for (const [name, set] of this.tv) {
      const start = this.gateOf(name)
      set.gate = smooth(start, start + .05, now)
      set.burst = now > start && this.open.target === 1 && now < start + .2 ? 1 - smooth(start + .04, start + .2, now) : 0
      const power = set.gate * set.lit.value
      const white = Math.min(1, set.flash.value + set.burst)
      set.show = { level: power, flash: white * set.gate }
      set.glass.style.opacity = set.gate * mix(DARK_NAME, 1, set.lit.value) * (1 - .85 * white)
      set.lip.style.opacity = smooth(.5, .8, now) * mix(.78, 1, set.lit.value)
      set.ring.style.opacity = set.chosen.value
      set.lip.lastChild.style.opacity = set.chosen.value
      if (!this.wall) set.link.style.setProperty('--level', power)
    }

    for (const tie of this.tie) {
      if (tie.button.hidden) continue
      if (tie.drawn.still && !tie.drawn.value) { tie.button.hidden = true; continue }
      // 从选中的人那头长出去；收回时也缩回他那头
      const grown = settle(tie.drawn.value)
      const reverse = tie.b === tie.root
      const [t0, t1] = reverse ? [mix(tie.to, tie.from, grown), tie.to] : [tie.from, mix(tie.from, tie.to, grown)]
      const d = piece(tie.curve, t0, t1)
      for (const path of [tie.under, tie.core, tie.hit]) path.setAttribute('d', d)
      const plugs = [[tie.from, reverse ? smooth(.86, 1, grown) : smooth(0, .1, grown)], [tie.to, reverse ? smooth(0, .1, grown) : smooth(.86, 1, grown)]]
      for (const [i, [t, size]] of plugs.entries()) tie.plugs[i].setAttribute('transform', `translate(${pointOn(tie.curve, t).map(v => v.toFixed(1)).join(' ')}) scale(${(size * Math.max(.78, this.at.scale)).toFixed(3)})`)
    }

    // 档案：那台电视从墙上他的位置迎面过来
    const there = this.there = this.reducedMotion.matches ? 1 : settle((filed - .12) / .43)
    const shown = this.file || filed > 0          // 一打开就算看得见（还是全透明的），不然键盘焦点给不进去
    this.sheet.style.visibility = shown ? 'visible' : ''
    if (shown) {
      const mine = this.boxOf(this.person ?? this.content)
      const k = mix((mine[2] - mine[0]) / (this.slot[2] - this.slot[0]), 1, there)
      const [cx, cy] = middle(mine)
      const [tx, ty] = middle(this.slot)
      this.sheet.style.transform = there === 1 ? '' : `translate(${mix(cx - tx, 0, there)}px, ${mix(cy - ty, 0, there)}px) scale(${k})`
      this.sheet.style.opacity = this.reducedMotion.matches ? this.filed.value : smooth(.07, .13, filed)
      this.cover.style.opacity = this.veil.value
      this.cover.style.backgroundPosition = this.veil.value ? `0 0, ${Math.floor(this.snowTime / .05) * 97 % 348}px ${Math.floor(this.snowTime / .05) * 61 % 260}px` : ''
      const seen = 1 - this.veil.value
      for (const [i, part] of this.parts.entries()) part.style.opacity = smooth(Math.min(.55, i * .045), Math.min(.55, i * .045) + .42, seen)
      this.marks.style.setProperty('--turn', `${this.turn.value}deg`)
    }
    this.paint()
  }

  paint() {
    if (!this.wall || !this.size || !this.view) return
    const { zoom, shift } = this.view
    const { scale, left, top } = this.at
    this.wall.draw({
      place: this.place,
      frame: { scale: scale * zoom, left: left * zoom + shift[0], top: top * zoom + shift[1] },
      screens: [...this.tv].map(([name, set]) => ({ box: this.place.sets[name].screen, tint: set.tint, seed: set.seed, ...set.show })),
      time: this.snowTime,
      dim: Math.max(smooth(0, .5, this.filed.value), 1 - smooth(.0, .5, this.open.value * OPENING) * .9 - .1),
    })
  }
}
