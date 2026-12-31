// 崔林特尔梅的界面：站在双塔广场上 → 点一个人，地上亮起他的金圈和金线 → 再点一次，整页变成白纸，是他的人物页。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
// 镜头、站位、线怎么走在 stage.js；画面上每样东西都由几个弹簧和进度推着走，点到一半改主意就从当前位置接着去。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { pointOn } from '../../js/wires.js'
import { FIGURE, TOWERS, WORD } from './logos.js'
import { inlay, ringOf, stageFor, wrongOf } from './stage.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const OPENING = 1.5              // 开场几秒
const FILING = 1.1               // 打开档案几秒
const TURNING = .5               // 档案里换人几秒
const STAGGER = 12              // 人物页里头几段一段接一段地出，后面的跟着第 12 段
const REMNANT = 'remnant'        // 巫王和残党：没有头像时用书 5_022 那枚图形，别人用双塔徽
// 金线在地面上的宽度、画面上最细几个像素；强度 1 一种，2 和 3 一种
const STRONG = [.0040, 3.6]
const WEAK = [.0014, 1.4]

const BIOS = await loadBios('twintowers')      // 每个人的介绍，见 docs/人物档案/做法.md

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
/** 没变就不写：样式每写一次浏览器都要重算 */
const written = new WeakMap()
const put = (element, name, value) => {
  let seen = written.get(element)
  if (!seen) written.set(element, seen = {})
  const text = typeof value === 'number' ? String(Math.round(value * 1000) / 1000) : value
  if (seen[name] === text) return
  seen[name] = text
  if (name.startsWith('--')) element.style.setProperty(name, text)
  else element.style[name] = text
}
const asset = name => new URL(`img/${name}`, import.meta.url).href
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
const routes = fetch(new URL('routes.json', import.meta.url)).then(answer => { if (!answer.ok) throw new Error(answer.status); return answer.json() })
const ROUTES = await routes

/** 双塔徽：大的是从双塔模型做的浮雕章，行里的小号只有二十几个像素高，只留一白一紫两个剪影 */
const emblem = () => draw('image', { href: asset('emblem.webp'), width: 100, height: 115.47, preserveAspectRatio: 'none' })
const towers = () => draw('g', { transform: 'translate(-4 6) scale(.089)' },
  draw('path', { d: TOWERS.black, fill: '#a79bbd' }), draw('path', { d: TOWERS.white, fill: '#f4efe4' }))
function figure() {
  const scale = 82 / FIGURE.box[1]
  return draw('g', { transform: `translate(${50 - FIGURE.box[0] * scale / 2} 16.7) scale(${scale})` }, draw('path', { d: FIGURE.d, fill: '#efe6d6', 'fill-rule': 'evenodd' }))
}

export const mount = options => new View(options)

class View {
  /** root 空容器；data 是 site/data/orgs/twintowers.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                       // 档案里写着谁
    this.frame = 0
    this.lastTime = 0
    this.open = new Run(0, OPENING, .35)
    this.dusk = new Spring(0, 15)             // 天光落下去几成
    this.filed = new Run(0, FILING, .55)
    this.turn = new Run(1, TURNING)
    this.painted = new Spring(0, 14)          // 底图取到了没有
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const wordmark = draw('svg', { viewBox: `0 0 ${WORD.box.join(' ')}`, class: 'word', 'aria-hidden': 'true' }, draw('path', { d: WORD.d, 'fill-rule': 'evenodd' }))
    const crest = draw('svg', { viewBox: '270 70 660 1240', class: 'crest', 'aria-hidden': 'true' },
      draw('path', { d: TOWERS.black, class: 'dark' }), draw('path', { d: TOWERS.gold, class: 'gold' }), draw('path', { d: TOWERS.white, class: 'light' }), draw('path', { d: TOWERS.dark, class: 'groove' }))
    this.brand = make('h1', { className: 'brand', tabIndex: -1 }, crest, wordmark)
    this.brand.setAttribute('aria-label', data.name)
    this.pictures = ['day', 'dusk'].map(light => make('img', { className: light, alt: '', draggable: false }))
    root.append(
      this.world = make('div', { className: 'world' },
        make('div', { className: 'plaza' }, ...this.pictures),
        this.rings = draw('svg', { class: 'rings', 'aria-hidden': 'true' }),
        this.ties = make('div', { className: 'bonds' }),
        this.crowd = make('div', { className: 'crowd' })),
      this.veil = make('div', { className: 'veil' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand,
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '合上档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.sheet.append(
      this.print = make('img', { className: 'print', src: asset('print.webp'), alt: '' }),
      this.banner = make('div', { className: 'banner' }, this.bannerText = make('p', { className: 'line' })),
      this.flyer = make('div', { className: 'flyer', ariaHidden: 'true' }),
      this.page = make('div', { className: 'page' }),
    )
    this.figure = new Map(data.people.map(person => {
      const picture = this.hex(person, { standing: true })
      const slab = make('span', { className: 'slab' }, picture)
      const base = make('span', { className: 'base' }, make('span', { className: 'cut', textContent: person.name }), make('span', { className: 'slot' }))
      const tag = make('span', { className: 'tag' }, '档案', arrow())
      const link = make('a', { className: 'figure', draggable: false }, base, slab, tag)
      this.crowd.append(link)
      const ring = draw('g', {}, draw('ellipse', { class: 'groove' }), draw('ellipse', { class: 'wide' }), draw('ellipse', { class: 'inner' }), draw('path', { class: 'ticks' }), draw('ellipse', { class: 'groove one' }), draw('ellipse', { class: 'one' }))
      this.rings.append(ring)
      return [person.name, { person, link, slab, picture, base, tag, ring, pale: new Spring(0, 13), lit: new Spring(0, 17), order: 0 }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [groove, core, hit] = [draw('path', { class: 'groove' }), draw('path', { class: 'core' }), draw('path', { class: 'hit' })]
      button.append(draw('svg', { 'aria-hidden': 'true' }, groove, core, hit))
      this.ties.append(button)
      return { ...tie, button, groove, core, hit, drawn: new Run(0, .6, .2), hot: new Spring(0, 24), bend: new Run(1, .35), curve: null, was: null, hits: 0 }
    })
    this.listen()
  }

  /** 六边形：有官方头像的放头像，没有的放徽。standing 是广场上插在石座里的那种：有厚度，根部有槽里的暗影 */
  hex(person, { small = false, stranger = false, standing = false } = {}) {
    const outer = hexagon([0, 0, 100, 115.47])
    const id = `tower-${Math.random().toString(36).slice(2, 9)}`
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (stranger && !person.face) return picture.append(draw('path', { d: hexagon([4, 4.6, 96, 110.9]), class: 'blank' })), picture
    const inside = draw('g', { class: 'inside' }, draw('path', { d: outer, class: 'slate' }))
    if (person.face) inside.append(draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47 }))
    else inside.append(person.section === REMNANT ? figure() : small ? towers() : emblem())
    const front = draw('g', { 'clip-path': `url(#${id})` }, inside, draw('path', { d: outer, class: 'edge' }))
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })), front)
    if (standing) {
      const dark = [[0, .74], [.2, .42], [.5, .16], [1, 0]].map(([offset, opacity]) => draw('stop', { offset, 'stop-color': '#150c14', 'stop-opacity': opacity }))
      picture.prepend(draw('linearGradient', { id: `${id}-root`, gradientUnits: 'userSpaceOnUse', x1: 0, x2: 0, class: 'depth' }, ...dark), ...['left', 'right', 'side'].map(name => draw('path', { class: `rim ${name}` })))
      inside.append(draw('path', { d: outer, fill: `url(#${id}-root)` }))                     // 空着的时候中间是透的，暗影只落在边框上
      front.append(draw('path', { d: outer, class: 'root', stroke: `url(#${id}-root)` }))
    }
    return picture
  }

  /** 牌的厚度和根部的暗影。镜头比牌高，看得见朝上的两条边；站得偏的，还看得见朝画面中间的那一侧 */
  stand(picture, { x, r, high, hex, lip }) {
    const unit = 115.47 / (2 * r)                    // 一个页面像素是六边形自己的几个单位
    const thick = 3.8 * high / 24 * unit
    const [dx, dy] = [(this.size[0] / 2 - x) / (this.stage.shot.f * this.stage.u) * thick, -.47 * thick]
    const face = (name, [ax, ay], [bx, by]) => picture.querySelector(`.${name}`).setAttribute('d', `M${ax} ${ay}L${bx} ${by}l${dx.toFixed(2)} ${dy.toFixed(2)}L${(ax + dx).toFixed(2)} ${(ay + dy).toFixed(2)}Z`)
    face('left', [0, 28.87], [50, 0])
    face('right', [50, 0], [100, 28.87])
    face('side', ...(dx > 0 ? [[100, 28.87], [100, 86.6]] : [[0, 86.6], [0, 28.87]]))
    const root = (lip - hex[1]) * unit
    const depth = picture.querySelector('.depth')
    depth.setAttribute('y1', root.toFixed(2))
    depth.setAttribute('y2', (root - 7 * high / 24 * unit).toFixed(2))
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    if (this.file) this.fill(before)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.dusk.to(this.person ? 1 : 0)
    this.filed.to(this.file ? 1 : 0)
    for (const [name, one] of this.figure) {
      const chosen = name === this.person
      one.pale.to(this.person && !near.has(name) ? 1 : 0)
      one.lit.to(chosen ? 1 : 0)
      one.link.href = this.href({ person: name, file: chosen })               // 再点一次就是打开档案
      one.link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      one.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = mine.includes(tie)
      tie.drawn.to(on ? 1 : 0)
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on && !this.file ? 0 : -1
    }
    this.crowd.inert = this.ties.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (this.size && before.person !== this.person) this.lay()
    if (instant || this.reducedMotion.matches) for (const part of this.parts) part.set(part.target)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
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
    const target = this.file ? this.page.querySelector('h2') : this.person ? this.figure.get(this.person).link : this.brand
    target?.focus({ preventScroll: true })
  }

  resize(width, height) {
    this.size = [width, height]
    const stage = this.stage = stageFor(width, height)
    const { u, font, picture, kind } = stage
    const { root } = this
    for (const [name, value] of Object.entries({ '--u': u, '--font': `${font}px`, '--left': `${picture.left}px`, '--top': `${picture.top}px`, '--wide': `${picture.width}px`, '--high': `${picture.height}px` })) root.style.setProperty(name, value)
    root.dataset.kind = kind
    if (this.kind !== kind) {
      this.kind = kind
      this.painted.set(0)
      this.pictures.forEach((image, i) => { image.src = asset(`${kind}-${i ? 'dusk' : 'day'}.webp`) })
      Promise.all(this.pictures.map(image => image.decode().catch(() => {}))).then(() => {
        if (this.kind !== kind) return
        this.painted.to(1)
        if (this.open.value === 0 || this.reducedMotion.matches) this.painted.set(1)
        this.wake()
      })
    }
    const middle = width / 2
    const far = [...stage.places].sort(([, a], [, b]) => Math.abs(b.x - middle) - Math.abs(a.x - middle)).map(([name]) => name)
    const last = ['巫王', '伊维格娜德', '赫琳玛特']
    const order = [...far.filter(name => !last.includes(name)), ...last]
    for (const [name, one] of this.figure) {
      const at = stage.places.get(name)
      const [left, top, right, bottom] = at.box
      one.order = order.indexOf(name) / (order.length - 1)
      one.great = last.includes(name)
      Object.assign(one.link.style, { left: `${left}px`, top: `${top}px`, width: `${right - left}px`, height: `${bottom - top}px`, zIndex: Math.round(at.y) })
      Object.assign(one.slab.style, { left: `${at.hex[0] - left}px`, width: `${at.hex[2] - at.hex[0]}px`, height: `${at.lip - top}px` })
      Object.assign(one.picture.style, { width: `${at.hex[2] - at.hex[0]}px`, height: `${at.r * 2}px` })
      this.stand(one.picture, at)
      Object.assign(one.base.style, { left: `${at.base[0] - left}px`, width: `${at.half * 2}px`, height: `${at.high}px` })
      const tag = at.tags[ROUTES[stage.table][name].tag]
      Object.assign(one.tag.style, { left: `${tag[0] - left}px`, top: `${tag[1] - top}px`, width: `${tag[2] - tag[0]}px`, height: `${tag[3] - tag[1]}px` })
      one.tagBox = tag
      this.shapeRing(one, name)
    }
    this.lay()
    this.fitPage()
    this.apply()
    this.wake()
  }

  destroy() {
    this.gone = true                          // 晚到的定时器和取图不再叫醒它
    clearTimeout(this.timer)
    cancelAnimationFrame(this.frame)
  }

  // ---------- 地上的圈和线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  shapeRing({ ring }, name) {
    const put = (element, { x, y, rx, ry }, k = 1) => { for (const [key, value] of Object.entries({ cx: x, cy: y, rx: rx * k, ry: ry * k })) element.setAttribute(key, value.toFixed(1)) }
    const [groove, wide, inner, ticks, underOne, one] = ring.children
    const [big, small] = [ringOf(this.stage, name, 1.35), ringOf(this.stage, name, 1.02)]
    put(groove, big, .925); put(wide, big); put(inner, big, .85); put(underOne, small); put(one, small)
    groove.style.strokeWidth = `${big.rx * .15 + 5}px`
    ticks.setAttribute('d', Array.from({ length: 36 }, (_, i) => {
      const [c, s] = [Math.cos(i / 18 * Math.PI), Math.sin(i / 18 * Math.PI)]
      return `M${(big.x + c * big.rx * .885).toFixed(1)} ${(big.y + s * big.ry * .885).toFixed(1)}L${(big.x + c * big.rx * .965).toFixed(1)} ${(big.y + s * big.ry * .965).toFixed(1)}`
    }).join(''))
  }

  /** 现在这个人的线怎么走。先绕好存着的，按窗口放大缩小就行 */
  lay() {
    if (!this.person) return
    const { stage, person } = this
    const table = ROUTES[stage.table][person]
    const mine = this.tiesOf(person)
    for (const tie of mine) {
      const other = tie.a === person ? tie.b : tie.a
      const curve = table.to[other].map(stage.put)
      const turned = tie.from && tie.from !== person
      if (tie.drawn.value > 0 && tie.curve && turned) {                       // 换人时两人之间那条不断，从原来的走法弯过来
        tie.was = [...tie.now()].reverse()
        tie.bend.set(0).to(1)
      } else tie.bend.set(1)
      tie.from = person
      tie.curve = curve
      tie.now = () => (tie.bend.value === 1 ? tie.curve : tie.curve.map((p, i) => p.map((v, k) => mix(tie.was[i][k], v, smooth(0, 1, tie.bend.value)))))
      tie.hits = wrongOf(stage, person, other, curve, table.tag, mine)
      tie.hit.setAttribute('d', `M${curve[0].join(' ')}Q${curve[1].join(' ')} ${curve[2].join(' ')}`)
    }
  }

  // ---------- 指到线、指到人 ----------

  listen() {
    const { root } = this
    const nameAt = target => [...this.figure].find(([, { link }]) => link.contains(target))?.[0]
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(nameAt(target))
    const aim = (target, point, wait) => {
      clearTimeout(this.timer)
      const tie = tieAt(target)
      this.timer = setTimeout(() => { this.point(tie, point); this.hover(nameAt(target)) }, wait ?? (tie || nameAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    root.addEventListener('pointerleave', () => aim(root))
    root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(other) {
    return this.person && !this.file && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  /** 没选人的时候指着谁，他脚下的圈亮一半 */
  hover(name) {
    if (this.person) return
    for (const [key, one] of this.figure) one.lit.to(key === name ? .5 : 0)
    if (this.reducedMotion.matches) for (const one of this.figure.values()) one.lit.set(one.lit.target)
    this.wake()
  }

  point(tie, near) {
    const good = tie && tie.drawn.target === 1 && !this.file ? tie : null
    for (const other of this.tie) other.hot.to(good === other ? 1 : good ? -1 : 0)
    this.wake()
    if (!good) return this.say.classList.remove('shown')
    const { say } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, (i + 1) / 26))
    const whole = e => [e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight]
    const others = this.tiesOf(this.person).filter(o => o !== tie).flatMap(o => Array.from({ length: 13 }, (_, i) => pointOn(o.curve, (i + 1) / 14))).map(([x, y]) => ({ box: [x - 5, y - 5, x + 5, y + 5], cost: .12 }))
    const avoid = [...[...this.stage.places.values()].map(at => ({ box: at.box, cost: 8 })), { box: this.figure.get(this.person).tagBox, cost: 8 }, ...[this.brand, this.nav].map(e => ({ box: whole(e), cost: 5 })), ...others]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 人物页 ----------

  fill(before) {
    const name = this.person
    if (this.content === name && (before.file || this.filed.value > 0)) return          // 合上以后再打开同一个人，从头看
    const bio = BIOS[name]
    const read = readingOf('twintowers', name, false)
    const me = this.people.get(name)
    this.ghost?.remove()
    this.ghost = null
    // 档案开着换人：旧的一页很快淡掉，新的一行一行出来；横幅和纸不动
    if (this.content && this.filed.value > 0 && !this.reducedMotion.matches) {
      this.ghost = make('div', { className: 'page ghost', inert: true, ariaHidden: 'true' }, ...[...this.page.children].map(e => e.cloneNode(true)), make('div', { className: 'flyer' }, ...[...this.flyer.children].map(e => e.cloneNode(true))), Object.assign(this.bannerText.cloneNode(true), { className: 'line old' }))
      this.ghost.querySelectorAll('[tabindex], a').forEach(e => { e.tabIndex = -1 })
      this.ghost.querySelector('.flyer').style.cssText = this.flyer.style.cssText
      this.sheet.append(this.ghost)
      this.ghost.querySelector('.list').scrollTop = this.page.querySelector('.list').scrollTop          // 淡掉的是刚才读到的那一段
      this.turn.set(0).to(1)
    } else this.turn.set(1)
    this.content = name
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person, { small: true, stranger: Boolean(nation) }), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), make('i', { textContent: nation ?? '' }), arrow()))
    const inside = this.tiesOf(name).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).map(tie => row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const heading = make('h2', { textContent: name, tabIndex: -1 })
    heading.setAttribute('aria-label', me.full)
    const groups = [make('ul', { className: 'inside' }, ...inside), make('ul', { className: 'beyond' }, ...beyond)]
    const list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${name}的档案` }, ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), make('div', { className: 'rows' }, ...groups))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'instant' : 'smooth' }))
      return button
    }
    const who = make('div', { className: 'who' }, heading, ...(me.full === name ? [] : [make('span', { className: 'full', textContent: me.full })]),
      ...(me.fate ? [make('span', { className: 'fate', textContent: me.fate })] : []))
    // 他是谁写在横幅里；给读屏的那一份留在页面里
    who.append(make('p', { textContent: me.why }))
    this.page.replaceChildren(who, make('div', { className: 'scroll' }, list, more('up'), more('down')))
    this.bannerText.textContent = me.why
    this.flyer.replaceChildren(this.hex(me))
    this.basics = factsOf(bio)
    this.gather = () => { this.lines = [...this.page.querySelectorAll('.basics, .story > *, li, .unfold')].filter(line => !line.hidden) }
    this.mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const rest = foldRows({ rows: [...inside, ...beyond], read, groups, arrow: arrow(), opened: () => { this.gather(); this.mark(); this.apply() } })
    if (rest) list.append(rest)
    this.fitPage()
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; this.mark() }, { passive: true })
    this.mark()
  }

  /** 介绍和关系一起滚的那一栏：横窗停在白塔左边，竖窗占满宽。字号取整数，一行才排得下整数个字 */
  fitPage() {
    if (!this.size || !this.page.firstChild) return
    const [, height] = this.size
    const { u, kind } = this.stage
    const tall = kind === 'tall'
    const space = height - (tall ? 400 : 314) * u - (tall ? 92 : 84) * Math.max(u, .8)
    for (const [name, value] of Object.entries({ '--list': `${space}px`, '--read': `${Math.max(16, Math.round(16 * u))}px`, '--small': `${Math.max(14, Math.round(14 * u))}px` })) this.root.style.setProperty(name, value)
    // 基础档案：横窗写在头像下面，黑塔右边；竖窗里那儿没有空处，放到介绍上面
    const list = this.page.querySelector('.list')
    if (this.basics) tall ? list.prepend(this.basics) : this.page.querySelector('.who').after(this.basics)
    this.gather()
    const at = this.portrait()
    Object.assign(this.flyer.style, { width: `${at.w}px`, height: `${at.h}px` })
    this.mark?.()
  }

  /** 六边形在人物页上的位置 */
  portrait() {
    const [width] = this.size
    const { u, kind } = this.stage
    const tall = kind === 'tall'
    const r = (tall ? 92 : 104) * u
    return { x: tall ? width - 44 * u - r * .87 : width - 120 * u - r * 1.15, y: (tall ? 290 : 254) * u, w: r * 1.7321, h: r * 2 }
  }

  // ---------- 每一帧 ----------

  get parts() {
    return [this.dusk, this.filed, this.turn, ...[...this.figure.values()].flatMap(one => [one.pale, one.lit]), ...this.tie.flatMap(tie => [tie.drawn, tie.hot, tie.bend])]
  }

  wake() {
    if (this.gone) return
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = [this.open, this.painted, ...this.parts].map(part => part.step(seconds)).some(Boolean)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  apply() {
    if (!this.size) return
    this.applyWorld()
    this.applyFile()
  }

  applyWorld() {
    const { stage } = this
    const time = this.open.value * OPENING
    const calm = this.reducedMotion.matches
    const covered = this.filed.value * FILING >= .28
    put(this.world, 'visibility', covered ? 'hidden' : '')
    if (covered) return
    const lift = calm ? 0 : (1 - settle(time / .55)) * stage.shot.pad[3] * stage.u
    put(this.world, 'transform', lift ? `translateY(${(-lift).toFixed(1)}px)` : '')
    put(this.veil, 'opacity', 1 - smooth(0, .42, time) * this.painted.value)
    put(this.pictures[1], 'opacity', this.dusk.value)
    put(this.root, '--dusk', this.dusk.value.toFixed(3))
    for (const [name, one] of this.figure) {
      const born = .35 + one.order * .40
      const filled = .58 + one.order * .40
      const [outline, inside] = [smooth(born, born + .12, time), smooth(filled, filled + .16, time)]
      const away = this.content === name && this.filed.value > 0
      put(one.link, 'opacity', outline * mix(1, .34, one.pale.value))
      put(one.picture, 'opacity', away ? 0 : 1)
      put(one.picture, '--inside', inside)
      put(one.picture, 'transform', one.great && !calm && inside < 1 ? `scale(${mix(1.12, 1, settle((time - filled) / .34))})` : '')
      put(one.base.firstChild, 'opacity', smooth(1.0 + one.order * .12, 1.22 + one.order * .12, time))
      put(one.tag, 'opacity', name === this.person ? smooth(.72, 1, one.lit.value) * smooth(1.2, 1.4, time) : 0)
      const { ring, lit } = one
      const near = this.nearRing(name)
      const [groove, wide, inner, ticks, underOne, small] = ring.children
      put(ring, 'display', lit.value > .002 || near > .002 ? '' : 'none')
      // 圈从外往里亮：照片子里地纹亮起来的次序
      put(wide, 'opacity', smooth(0, .5, lit.value)); put(groove, 'opacity', smooth(0, .5, lit.value) * .5)
      put(ticks, 'opacity', smooth(.4, .85, lit.value)); put(inner, 'opacity', smooth(.6, 1, lit.value))
      put(small, 'opacity', near); put(underOne, 'opacity', near * .5)
    }
    for (const tie of this.tie) {
      if (tie.button.hidden) continue
      if (tie.drawn.still && !tie.drawn.value) { tie.button.hidden = true; continue }
      if (!tie.curve) continue
      const strong = tie.strength === 1
      const run = this.runOf(tie)
      const hot = Math.max(0, tie.hot.value)
      const [wide, least] = strong ? STRONG : WEAK
      const now = tie.now()
      const size = [run, wide * (1 + hot * .35), least + hot]
      tie.core.setAttribute('d', run > .004 ? inlay(stage, now, ...size) : '')
      tie.groove.setAttribute('d', run > .004 ? inlay(stage, now, ...size, 1.4) : '')
      put(tie.core, 'fill', hot ? `color-mix(in srgb, #ffe7b0 ${Math.round(hot * 100)}%, #dbbd84)` : '')
      put(tie.button, 'opacity', mix(1, .6, Math.max(0, -tie.hot.value)))
    }
  }

  /** 这条线走到几成：强的先出发 */
  runOf(tie) {
    const wait = tie.strength === 1 ? .16 : .28
    return clamp01((tie.drawn.value - wait) / (1 - wait))
  }

  /** 有关的人脚下那道细圈：线走到了才亮 */
  nearRing(name) {
    let most = 0
    for (const tie of this.tie) if (tie.from && tie.from !== name && (tie.a === name || tie.b === name) && tie.drawn.value) most = Math.max(most, smooth(.88, 1, this.runOf(tie)))
    return most * (1 - (this.figure.get(name).lit.target === 1 ? this.figure.get(name).lit.value : 0))
  }

  applyFile() {
    const { sheet, filed } = this
    const shown = filed.value > 0 || this.file          // 一打开就露出来（这时还是透明的）：蒙着的东西浏览器不给焦点
    put(sheet, 'visibility', shown ? 'visible' : 'hidden')
    put(this.nav, 'opacity', smooth(.9, 1.3, this.open.value * OPENING))
    put(this.brand, 'opacity', smooth(.9, 1.3, this.open.value * OPENING))
    this.root.classList.toggle('paper', filed.value * FILING > .16)
    if (!shown || !this.lines) return
    const calm = this.reducedMotion.matches
    const time = filed.value * FILING
    const turned = this.turn.value * TURNING
    const swap = this.turn.value < 1
    // 白纸先到，人和名字跟着，横幅最后从右边滑进来：照 PV 0:50 到 0:52
    put(sheet, 'backgroundColor', `rgb(250 247 246 / ${smooth(0, .28, time)})`)
    put(sheet, '--grain', smooth(.2, .5, time))
    const from = this.stage.places.get(this.content)
    const to = this.portrait()
    const go = calm ? 1 : settle(time / .46)
    const scale = mix(from.r * 2 / to.h, 1, go)
    put(this.flyer, 'transform', `translate(${mix(from.x, to.x, go) - to.w / 2}px, ${mix(from.middle, to.y, go) - to.h / 2}px) scale(${scale})`)
    put(this.flyer, 'opacity', swap ? smooth(.06, .28, turned) : 1)
    const slide = calm ? 1 : settle((time - .55) / .35)
    put(this.banner, 'transform', slide < 1 ? `translateX(${(1 - slide) * 104}%)` : '')
    put(this.banner, 'opacity', time > .5 || calm ? 1 : 0)
    put(this.bannerText, 'opacity', swap ? smooth(.10, .30, turned) : 1)
    put(this.print, 'opacity', smooth(.5, 1.0, time))
    put(this.banner, '--towers', calm ? 1 : smooth(.86, 1.0, time))          // 横幅停稳了，上面的金线塔才浮出来，不和纸上的错开
    const [who] = this.page.children
    put(who, 'opacity', Math.min(smooth(.20, .48, time), swap ? smooth(.08, .28, turned) : 1))
    this.lines.forEach((line, i) => {
      const step = Math.min(i, STAGGER) * .026
      const seen = Math.min(smooth(.35 + step, .53 + step, time), swap ? smooth(.10 + step * .5, .26 + step * .5, turned) : 1)
      put(line, 'opacity', seen)
      put(line, 'transform', seen < 1 && !calm ? `translateY(${((1 - seen) * 10).toFixed(1)}px)` : '')
    })
    put(this.putBack, 'opacity', smooth(.6, 1, time))
    if (this.ghost) {
      put(this.ghost, 'opacity', 1 - smooth(0, .12, turned))
      if (!swap) { this.ghost.remove(); this.ghost = null }
    }
  }
}
