// 整合运动：一面橘红旗，十七个人的名字缝在上面；点一个人，白线从他缝到别人；再点，摊开一本名册。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js。每样东西摆在哪在 layout.js，布是什么形状在 blow.js，怎么打光在 cloth.js，名册里写什么在 roster.js。
// 停稳以后布还在风里慢慢动，名条、线跟着它走；外面和自测看的“停稳了没有”（frame）不算这阵风。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { edgeOf, pointOn, route } from '../../js/wires.js'
import { Blow, FLOATS, PULLED } from './blow.js'
import { Cloth, STRIP_FLOATS, STRIP_GRID } from './cloth.js'
import { layoutFor } from './layout.js'
import { arrow, draw, hex, make } from './parts.js'
import { fillRoster } from './roster.js'

const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.4                    // 开场几秒
const BOOK = 1.1                       // 打开名册几秒
const STITCH = { 1: { length: 17, gap: 7 }, 2: { length: 10, gap: 7 } }          // 一针多长、两针隔多远；贴图一像素是八分之一
const INK = [27, 27, 29]
const PAPER = [241, 239, 236]
const FADED = [48, 16, 6]              // 变淡的名条上，名字换成深褐，读得出

const LIVELY = [1, .35, 0]              // 风有多大：全图、点了一个人（要看线和字）、开着名册。0 也不是全停

const address = file => new URL(`img/${file}`, import.meta.url).href
const picture = name => address(`${name}.webp`)
const blend = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t)

export const mount = options => new View(options)

class View {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.order = data.people.map(p => p.name)
    this.person = null
    this.file = false
    this.content = null                // 名册里现在写着谁
    this.from = null                   // 线从谁那头缝起
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有。只剩风在吹的时候是 0
    this.air = 0                       // 只剩风在吹的时候，下一帧记在这里
    this.lastTime = 0
    this.open = new Run(0, OPENING, .45)
    this.filed = new Run(0, BOOK, .7)
    this.ink = new Spring(0, 19)       // 名册里的字显出来几成
    this.turn = new Run(1, .55)        // 换人时翻一页
    this.calm = new Spring(LIVELY[0], 3)
    this.build()
    this.pictures = this.fetchPictures()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.waving = make('canvas', { className: 'flag', ariaHidden: 'true' }),
      this.pole = make('canvas', { className: 'flag', ariaHidden: 'true' }),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.threads = make('canvas', { className: 'flag', ariaHidden: 'true' }),
      this.bonds = make('div', { className: 'bonds' }),
      this.folk = make('div', { className: 'folk' }),
      this.book = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.cloth = new Cloth(this.waving)
    root.classList.toggle('plain', !this.cloth.gl)          // 没有显卡画布：旗是一张拍好的图，名条是纯色的白布
    this.pages = make('div', { className: 'pages' })
    this.leaf = make('div', { className: 'leaf', ariaHidden: 'true' }, make('div', { className: 'recto' }), make('div', { className: 'verso' }))
    this.book.append(make('div', { className: 'under', ariaHidden: 'true' }), this.pages, this.leaf)
    this.putBack = make('a', { className: 'leave', draggable: false }, arrow('back'), '合上名册')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }), draggable: false }, arrow('back'), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.tag = new Map(data.people.map((person, i) => {
      const parts = {
        name: make('b', { textContent: person.name }), role: make('i', { textContent: person.role ?? '' }), opens: make('em', { ariaHidden: 'true' }, '名册', arrow('go')),
      }
      const face = hex(person)
      const link = make('a', { className: 'tag', draggable: false }, make('span', { className: 'words' }, parts.name, parts.role, parts.opens), face)
      link.classList.toggle('lead', person.name === '塔露拉')
      link.classList.toggle('faced', person.face)
      this.folk.append(link)
      return [person.name, { ...parts, person, link, face, kind: i % 3 + 1, pale: new Spring(0, 13), chosen: new Spring(0, 14), lift: new Spring(0, 16) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const hit = draw('path', { class: 'hit' })
      button.append(draw('svg', { 'aria-hidden': 'true' }, hit))
      this.bonds.append(button)
      return { ...tie, button, hit, drawn: new Spring(0, 8), heat: new Spring(0, 16), hits: 0 }
    })
    this.listen()
  }

  async fetchPictures() {
    const load = async name => {
      const image = new Image()
      const there = new Promise((done, failed) => Object.assign(image, { onload: done, onerror: () => failed(new Error(`取不到 ${name}`)) }))
      image.src = picture(name)
      // 先在后台解好再用，免得画的时候卡；窗口被挡住时浏览器会一直不解，所以图到了最多再等半秒
      await Promise.race([image.decode().catch(() => there), there.then(() => new Promise(done => setTimeout(done, 500)))])
      return image
    }
    const names = ['strip-1', 'strip-2', 'strip-3', 'strip-dark-1', 'strip-dark-2', 'strip-dark-3', 'stitch-1', 'stitch-2']
    this.stock = Object.fromEntries(await Promise.all(names.map(async name => [name, await load(name)])))
    // 显卡要的图在后台解成能直接交过去的样子，交的时候不卡
    const bitmap = async name => {
      const answer = await fetch(picture(name))
      if (!answer.ok) throw new Error(`${answer.status} ${name}`)
      return createImageBitmap(await answer.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })
    }
    const all = async wants => Object.fromEntries(await Promise.all(Object.entries(wants).map(async ([name, thing]) => [name, await thing])))
    this.shots = {}
    this.loadShot = async mode => (this.shots[mode] ??= all(this.cloth.gl
      ? { pole: load(`${mode}-pole`), cloth: bitmap(`${mode}-cloth`), relief: bitmap(`${mode}-relief`), wrinkle: bitmap(`${mode}-wrinkle`), blow: fetch(address(`blow-${mode}.bin`)).then(async answer => { if (!answer.ok) throw new Error(answer.status); return new Blow(await answer.arrayBuffer()) }) }
      : { pole: load(`${mode}-pole`), flag: load(`${mode}-flag`) }))
    if (this.cloth.gl) {
      const weave = await bitmap('weave')
      if (this.gone) return
      this.cloth.picture('weave', weave, true)
      const { stock } = this
      const [width, height] = [stock['strip-1'].naturalWidth, stock['strip-1'].naturalHeight]
      const sheet = Object.assign(document.createElement('canvas'), { width, height: height * 6 })
      names.slice(0, 6).forEach((name, i) => sheet.getContext('2d').drawImage(stock[name], 0, height * i))
      this.cloth.picture('strips', sheet)
    }
    if (this.layout) await this.dress()
  }

  /** 按现在的窗口把旗挂好。图还没到就等到了再挂 */
  async dress() {
    const { layout, cloth } = this
    if (!this.stock) return
    const shots = await this.loadShot(layout.mode)
    if (this.layout !== layout || this.gone) return
    const { width, height, density, u, top, left, shot, pull } = layout
    const sheet = canvas => {
      Object.assign(canvas, { width: Math.round(width * density), height: Math.round(height * density) })
      const g = canvas.getContext('2d')
      g.imageSmoothingQuality = 'high'
      g.setTransform(density, 0, 0, density, 0, 0)
      return g
    }
    // 左边一截原样，右边一截横着拉到够宽；两截接着的地方拉的倍数变了，位置是连着的
    const lay = (g, image) => {
      const k = image.naturalWidth / shot.width
      const keep = shot.keep
      g.drawImage(image, 0, 0, keep * k, image.naturalHeight, left, top, keep * u, shot.height * u)
      if (keep < shot.width) g.drawImage(image, keep * k - 1, 0, (shot.width - keep) * k + 1, image.naturalHeight, left + keep * u - u / k * pull, top, ((shot.width - keep) * pull + pull / k) * u, shot.height * u)
    }
    const { pole } = shots
    const p = sheet(this.pole)
    if (shots.flag) lay(p, shots.flag)
    lay(p, pole)
    if (top > 1) {                                                // 窗口更高时旗杆接着往上下长
      const k = pole.naturalWidth / shot.width
      const strip = [0, pole.naturalHeight * .25, 60 * k, 4]
      p.drawImage(pole, ...strip, left, 0, 60 * u, top + 1)
      p.drawImage(pole, ...strip, left, top + shot.height * u - 1, 60 * u, top + 2)
    }
    if (cloth.gl) {
      cloth.resize(width, height, density)
      if (this.blow !== shots.blow) {
        const blow = shots.blow
        if (this.blow) Object.assign(blow, { phase: this.blow.phase, settled: this.blow.settled })
        this.blow = blow
        cloth.weaveMesh(blow)
        for (const name of ['cloth', 'relief', 'wrinkle']) cloth.picture(name, shots[name])
      }
      this.pinTags()
    }
    this.ready = true
    this.apply()
    if (this.waiting) this.wake()
  }

  /** 窗口里的一点在布上的哪里（设计稿像素，从布的左上角算） */
  onFlag(x, y) {
    const { left, top, u, pull, shot: { keep, flag } } = this.layout
    const across = (x - left) / u
    return this.blow.spot((across > keep ? keep + (across - keep) / pull : across) - flag[0], (y - top) / u - flag[1])
  }

  /** 每条名条钉在布的哪里：布条上一格格的点，和字、头像跟着走用的五个点。只算一次 */
  pinTags() {
    const { layout, stock } = this
    const { u } = layout
    const [across, down] = STRIP_GRID
    this.strips = new Float32Array(this.tag.size * (across + 1) * (down + 1) * STRIP_FLOATS)
    for (const tag of this.tag.values()) {
      const at = layout.tags[tag.person.name]
      const pad = 8 / 64 * at.h
      const [x0, y0, W, H] = [at.x - at.w / 2 + at.hex / 2 - pad, at.y - at.h / 2 - pad, at.w - at.hex / 2 + pad * 2, at.h + pad * 2]
      const image = stock[`strip-${tag.kind}`]
      const share = Math.min(1, W * image.naturalHeight / H / image.naturalWidth)          // 靠右对齐：右头是撕开的边，左头压在头像底下，看不见
      tag.grid = []
      for (let j = 0; j <= down; j += 1) for (let i = 0; i <= across; i += 1) {
        const [x, y] = [x0 + W * i / across, y0 + H * j / down]
        tag.grid.push({ x: x - at.x, y: y - at.y, u: 1 - share * (1 - i / across), v: j / down, spot: this.onFlag(x, y) })
      }
      tag.pins = [[0, 0], [-at.w * .4, 0], [at.w * .4, 0], [0, -24 * u], [0, 24 * u]].map(([x, y]) => this.onFlag(at.x + x, at.y + y))
    }
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    if (this.file && !before.file && this.filed.value === 0) this.content = null       // 合上以后再打开同一个人，也从头看
    this.filed.to(this.file ? 1 : 0)
    this.calm.to(LIVELY[this.file ? 2 : this.person ? 1 : 0])
    for (const [name, tag] of this.tag) {
      const chosen = name === this.person
      tag.pale.to(this.person && !near.has(name) ? 1 : 0)
      tag.chosen.to(chosen ? 1 : 0)
      tag.lift.to(0)
      tag.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开名册
      tag.link.setAttribute('aria-label', [name, tag.person.role, chosen ? '打开名册' : ''].filter(Boolean).join('，'))
      tag.link.classList.toggle('chosen', chosen)
    }
    if (this.person) this.from = this.person
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = this.person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 9.5 : 8) : 17
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.folk.inert = this.file
    this.bonds.inert = this.file
    this.book.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (this.file && before.file && before.person !== this.person) {
      this.forward = this.order.indexOf(this.person) > this.order.indexOf(before.person)
      if (this.turn.still) this.turn.set(0).to(1)
    }
    if (this.person && !this.file) this.routeTies(mine)
    if (before.person !== this.person || before.file !== this.file) this.focusWanted = true
    this.turnPages()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.apply()
    this.wake()
    this.settleFocus()
  }

  enter(instant = false) {
    this.open.to(1)
    if (instant || this.reducedMotion.matches) {
      this.open.set(1)
      this.ripe = true                // 不演开场：旗已经在风里飘了一会儿
    }
    this.apply()
    this.wake()
  }

  exit() {
    this.open.to(0)
    if (this.reducedMotion.matches) this.open.set(1)
    this.heatUp(null)
    this.wake()
  }

  /** 焦点跟着画面走：打开名册落在名字上，合上落回他的名条，什么都没选落在标题上 */
  focus() {
    this.focusWanted = true
    this.settleFocus()
  }

  settleFocus() {
    if (!this.focusWanted) return
    if (this.file) {
      if (this.content !== this.person || this.book.style.visibility === 'hidden' || this.pages.style.visibility !== 'visible') return
      this.focusWanted = false
      return this.pages.querySelector('h2').focus({ preventScroll: true })
    }
    this.focusWanted = false
    const held = document.activeElement
    const target = this.person ? this.tag.get(this.person).link : this.brand
    if (held !== target) target.focus({ preventScroll: true })
  }

  resize(width, height, density = 1) {
    this.layout = { ...layoutFor(width, height, this.data.people), density: Math.min(2, density) }
    const { layout, root } = this
    root.style.setProperty('--u', layout.u)
    root.dataset.mode = layout.mode
    for (const canvas of [this.waving, this.pole, this.threads]) Object.assign(canvas.style, { width: `${width}px`, height: `${height}px` })
    Object.assign(this.threads, { width: Math.round(width * layout.density), height: Math.round(height * layout.density) })
    const place = (element, box) => Object.assign(element.style, { left: `${box.left}px`, top: `${box.top}px`, width: `${box.width}px`, height: `${box.height}px` })
    place(this.brand, layout.word)
    place(this.book, layout.file)
    for (const [name, tag] of this.tag) {
      const at = layout.tags[name]
      Object.assign(tag.link.style, { width: `${at.w}px`, height: `${at.h}px` })
      tag.link.style.setProperty('--hex', `${at.hex}px`)
    }
    for (const tie of this.tie) tie.curve = null
    this.ready = false
    this.dress()
    if (this.content) this.fill(this.content, true)
    if (this.person && !this.file) this.routeTies(this.tiesOf(this.person))
    this.prepare()
    if (this.hot) this.placeSay(this.hot)
    this.apply()
    this.wake()
  }

  destroy() {
    this.gone = true
    cancelAnimationFrame(this.frame)
    cancelAnimationFrame(this.air)
    this.cloth.destroy()
    this.root.replaceChildren()
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  boxOf(element) {
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  /** 一条线怎么走只算一次，从哪头看都是同一道：换人时共用的那根不用重缝 */
  routeTies(ties) {
    const { layout } = this
    const { tags, u, width, height } = layout
    for (const tie of ties) {
      if (tie.curve) continue
      const blocks = this.order.filter(name => name !== tie.a && name !== tie.b).map(name => ({ box: tags[name].box, cost: 3 }))
      blocks.push({ box: [layout.mark.left, layout.mark.top, layout.mark.left + layout.mark.width, layout.mark.top + layout.mark.height], cost: 2 }, { box: this.boxOf(this.nav), cost: 1 })
      const ends = [tie.a, tie.b].map(name => this.linkBox(name))
      const { curve, hits } = route([tags[tie.a].x, tags[tie.a].y], [tags[tie.b].x, tags[tie.b].y], { blocks, view: [36 * u, 16 * u, Math.min(width, layout.clothRight) - 8 * u, height - 24 * u], ends })
      // 停在名条和头像两样的外面
      const rings = [tie.a, tie.b].map(name => [tags[name].x - tags[name].w / 2 + tags[name].hex / 2, tags[name].y, tags[name].hex * .56])
      const start = Math.max(edgeOf(curve, ends[0], 'from', 5 * u), this.leaves(curve, rings[0], 5 * u))
      const end = Math.min(edgeOf(curve, ends[1], 'to', 5 * u), 1 - this.leaves([...curve].reverse(), rings[1], 5 * u))
      Object.assign(tie, { curve, hits, start, end, stitches: this.sew(curve, start, end, Math.min(2, tie.strength)) })
    }
  }

  /** 从这一头走，最后一次碰到那个圆是第几成 */
  leaves(curve, [x, y, r], pad) {
    let last = 0
    for (let i = 0; i <= 80; i += 1) { const [px, py] = pointOn(curve, i / 160); if (Math.hypot(px - x, py - y) < r + pad) last = i / 160 }
    return last
  }

  /** 名条的框，不算探出来的头像 */
  linkBox(name) {
    const { x, y, w, h } = this.layout.tags[name]
    return [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
  }

  /** 一针一针排开：每针在哪、朝哪。两头留的空一样宽 */
  sew(curve, start, end, kind) {
    const u = Math.max(.72, this.layout.u)
    const { length, gap } = STITCH[kind]
    const steps = 160
    const points = Array.from({ length: steps + 1 }, (_, i) => pointOn(curve, mix(start, end, i / steps)))
    const reach = [0]
    for (let i = 1; i <= steps; i += 1) reach.push(reach[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]))
    const total = reach[steps]
    const count = Math.max(1, Math.round((total + gap * u) / ((length + gap) * u)))
    const pace = total / count
    let j = 0
    return Array.from({ length: count }, (_, i) => {
      const goal = pace * (i + .5)
      while (j < steps - 1 && reach[j + 1] < goal) j += 1
      const t = (goal - reach[j]) / Math.max(.001, reach[j + 1] - reach[j])
      const [p, q] = [points[j], points[j + 1]]
      return { x: mix(p[0], q[0], t), y: mix(p[1], q[1], t), angle: Math.atan2(q[1] - p[1], q[0] - p[0]), stretch: Math.min(1.25, Math.max(.7, pace / ((length + gap) * u))) }
    })
  }

  /** 趁空把每条线先算好，点下去就不用等 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = this.tie.find(tie => !tie.curve)
    if (!next || this.preparing) return
    this.preparing = true
    idle(() => {
      this.preparing = false
      if (this.gone) return
      this.routeTies([next])
      this.prepare()
    })
  }

  // ---------- 指到线 ----------

  listen() {
    const { root } = this
    let timer = 0
    let near = null
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(timer)
      timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => {
      if (event.pointerType === 'touch') return
      aim(tieAt(event.target), [event.clientX, event.clientY])
      this.hover(event.target)
    })
    root.addEventListener('pointerleave', () => { aim(null); this.hover(null) })
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(timer)
      this.heatUp(tieAt(event.target))
    })
    this.bonds.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)      // 触屏没有悬停，点一下出字
    })
  }

  /** 指到名条，它抬起来一点 */
  hover(target) {
    let changed = false
    for (const tag of this.tag.values()) {
      const want = target && tag.link.contains(target) ? 1 : 0
      if (tag.lift.target !== want) { tag.lift.to(want); changed = true }
    }
    if (changed) this.wake()
  }

  /** 指着另一个人的名条，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.tag].find(([, { link }]) => link.contains(target))?.[0]
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file || tie && (tie.drawn.target !== 1 || !tie.curve)) tie = null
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
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.start, tie.end, (i + 1) / 26)))
    const lit = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const pad = (box, by) => [box[0] - by, box[1] - by, box[2] + by, box[3] + by]
    const { mark, word } = layout
    const avoid = [
      ...this.order.map(name => ({ box: pad(layout.tags[name].box, 5), cost: lit.has(name) ? 9 : 6 })),
      { box: [mark.left, mark.top, mark.left + mark.width, mark.top + mark.height], cost: 2 }, { box: [word.left, word.top, word.left + word.width, word.top + word.height], cost: 5 }, { box: this.boxOf(this.nav), cost: 8 },
    ]
    const spot = placeCaption({ points, avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300, 400] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  // ---------- 名册 ----------

  fill(name, same = false) {
    this.content = name
    fillRoster(this, name, same)
  }

  /** 换内容：旧的字先淡掉，再写新的，等册子摊开（或者那一页翻过去）再显出来 */
  turnPages() {
    const wanted = this.file ? this.person : null
    if (wanted && this.content !== wanted) {
      this.ink.to(0)
      if (this.ink.value < .02) this.fill(wanted)
    }
    const flat = this.filed.value > .70 && this.turn.value > .5
    if (this.content === wanted) this.ink.to(wanted && flat ? 1 : 0)
    if (!wanted) this.ink.to(0)
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.ink, this.calm, ...[...this.tag.values()].flatMap(tag => [tag.pale, tag.chosen, tag.lift]), ...this.tie.flatMap(tie => [tie.drawn, tie.heat])]
  }

  wake() {
    if (this.frame || this.gone) return
    cancelAnimationFrame(this.air)
    this.air = 0
    this.frame = this.next()
  }

  /** 约下一帧。同时只认最后约的那一次 */
  next() {
    const mine = this.turnOf = {}
    return requestAnimationFrame(time => { if (this.turnOf === mine && !this.gone) this.tick(time) })
  }

  /** 旗挂着、没在收，也没开“减少动态效果”：风一直吹 */
  get breezy() {
    return Boolean(this.blow && this.ready && this.open.value > 0 && !this.reducedMotion.matches)
  }

  tick(time) {
    this.frame = this.air = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.turnPages()
    // 图还没到就先不开场，免得抖开一面空的旗
    this.waiting = !this.ready && this.open.target > 0
    const parts = [...(this.waiting ? [] : [this.open]), this.filed, this.turn, ...this.springs]
    let busy = this.waiting
    for (const part of parts) busy = part.step(seconds) || busy
    if (this.file && (this.content !== this.person || !this.ink.still || this.ink.target === 0)) busy = true
    if (this.breezy) this.blow.step(seconds * mix(.45, 1, this.calm.value), this.open.value, this.open.target === 1)
    if (busy || this.wasBusy) this.apply()
    else this.applyWind()
    this.wasBusy = busy
    this.settleFocus()
    this.lastTime = busy || this.breezy ? time : 0
    if (busy) this.wake()
    else if (this.breezy) this.air = this.next()
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) if (spring !== this.calm || this.reducedMotion.matches) spring.set(spring.target)
    this.filed.set(this.filed.target)
    this.turn.set(1)
    if (this.file && this.content !== this.person) this.fill(this.person)
    this.ink.set(this.file ? 1 : 0)
    if (fade) for (const layer of [this.threads, this.folk, this.book]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 150, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const now = this.ready ? this.open.value * OPENING : 0        // 换成秒，下面都按秒写；图没到就先空着
    const filed = this.filed.value * BOOK
    const away = smooth(0, .20, filed)
    for (const tag of this.tag.values()) this.applyTag(tag, now, away)
    this.folk.style.visibility = away < 1 ? 'visible' : 'hidden'
    this.pole.style.opacity = this.ready ? smooth(0, .08, now) : 0
    this.moment = { now, there: 1 - smooth(0, .16, filed) }
    this.applyWind()
    this.applyBook(filed)
    this.nav.style.opacity = smooth(1.0, 1.35, now)
  }

  /** 跟着风动的：布、名条、线。只剩风在吹的时候每帧只做这一样 */
  applyWind() {
    const { now, there } = this.moment
    this.applyFlag(now)
    for (const tag of this.tag.values()) this.placeTag(tag)
    this.applyThreads(there)
  }

  applyFlag(now) {
    const { cloth, blow, layout, waving } = this
    const hung = Boolean(this.ready && blow && now > 0)
    waving.style.visibility = hung ? 'visible' : 'hidden'
    if (!hung) return
    if (this.ripe) {
      this.ripe = false
      if (blow.settled === 0) Object.assign(blow, { phase: 1.3, settled: 4 })
    }
    const { left, top, u, pull, shot } = layout
    const { keep, flag } = shot
    blow.pose(now / OPENING * PULLED, mix(.6, 1, this.calm.value))
    blow.dress({ mapX: x => left + (x + flag[0] > keep ? keep + (x + flag[0] - keep) * pull : x + flag[0]) * u, top: top + flag[1] * u, u })
    for (const tag of this.tag.values()) if (tag.seen) this.feelCloth(tag)
    cloth.draw({
      points: blow.out, u, wide: pull, strips: this.strips, count: this.layStrips(),
    })
  }

  /** 名条：白布一格格贴在布上，跟着弯、跟着明暗。返回有几条 */
  layStrips() {
    const { blow, strips, layout } = this
    const { u } = layout
    const { out, cols } = blow
    let at = 0
    let count = 0
    for (const tag of this.tag.values()) {
      if (!tag.seen) continue
      const { x, y, hex } = layout.tags[tag.person.name]
      const { move: [mx, my], lean: [a1, b1, c1, d1], scale } = tag
      for (const point of tag.grid) {
        const [dx, dy] = blow.moved(point.spot)
        // 字和头像只会整块地歪，布条大半跟着它们，只留三成自己弯，不然字会顶出布条
        const [px, py] = [point.x * scale, point.y * scale]
        const [ax, ay] = [mx + a1 * px + c1 * py, my + b1 * px + d1 * py]
        const { k, s, t } = point.spot
        const [a, b, c, d] = [k * FLOATS, (k + 1) * FLOATS, (k + cols) * FLOATS, (k + cols + 1) * FLOATS]
        strips[at] = x + tag.dx + mix(ax, px + dx * u, .3)
        strips[at + 1] = y + tag.dy + mix(ay, py + dy * u, .3)
        strips[at + 2] = point.u
        strips[at + 3] = point.v
        for (let i = 3; i < 8; i += 1) strips[at + 1 + i] = (out[a + i] * (1 - s) + out[b + i] * s) * (1 - t) + (out[c + i] * (1 - s) + out[d + i] * s) * t
        strips[at + 9] = tag.seen * mix(1, .22, tag.pale.value * (1 - tag.chosen.value))
        strips[at + 10] = tag.chosen.value
        strips[at + 11] = tag.raise
        strips[at + 12] = tag.kind - 1
        strips[at + 13] = point.x + (layout.tags[tag.person.name].w - hex) / 2
        strips[at + 14] = point.y
        strips[at + 15] = hex * .44
        at += STRIP_FLOATS
      }
      count += 1
    }
    return count
  }

  /** 布在这条名条底下挪了多少、歪了多少 */
  feelCloth(tag) {
    const { layout: { u, tags }, blow } = this
    const [c, l, r, t, b] = tag.pins.map(pin => blow.moved(pin))
    const bound = v => Math.max(-.09, Math.min(.09, v))
    const [wide, tall] = [tags[tag.person.name].w * .8 / u, 48]
    tag.move = [c[0] * u, c[1] * u]
    tag.lean = [1 + bound((r[0] - l[0]) / wide), bound((r[1] - l[1]) / wide), bound((b[0] - t[0]) / tall), 1 + bound((b[1] - t[1]) / tall)]
  }

  /** 字和头像跟着布走，布歪一点它们也歪一点 */
  placeTag(tag) {
    if (!tag.seen) return
    const at = this.layout.tags[tag.person.name]
    const { move: [x, y] = [0, 0], lean } = tag
    tag.link.style.transform = `translate(${(at.x - at.w / 2 + tag.dx + x).toFixed(2)}px, ${(at.y - at.h / 2 + tag.dy + y).toFixed(2)}px)${lean ? ` matrix(${lean.map(v => v.toFixed(4))},0,0)` : ''} scale(${tag.scale.toFixed(4)})`
  }

  applyTag(tag, now, away) {
    const { link, person } = tag
    const at = this.layout.tags[person.name]
    const lead = this.layout.tags.塔露拉
    const u = this.layout.u
    // 从塔露拉往外，离她近的先按上去
    const wait = .55 + .50 * clamp01(Math.hypot(at.x - lead.x, at.y - lead.y) / (760 * u))
    const landed = settle((now - wait) / .18)
    const seen = clamp01((now - wait) / .08) * (1 - away)
    link.style.visibility = seen > .004 ? 'visible' : 'hidden'
    tag.seen = seen > .004 ? seen : 0
    if (!tag.seen) return
    const [pale, chosen, lift] = [tag.pale.value, tag.chosen.value, tag.lift.value]
    // 线到头那一下，名条往选中的人那边被拽一点，再弹回去
    let [dx, dy] = [0, 0]
    if (this.from && this.from !== person.name && !this.reducedMotion.matches) {
      const tie = this.tie.find(t => t.drawn.value > .8 && (t.a === person.name && t.b === this.from || t.b === person.name && t.a === this.from))
      if (tie) {
        const pull = Math.sin(Math.PI * smooth(.84, .998, tie.drawn.value)) * 3.4 * u
        const [x, y] = [this.layout.tags[this.from].x - at.x, this.layout.tags[this.from].y - at.y]
        const far = Math.hypot(x, y) || 1
        ;[dx, dy] = [x / far * pull, y / far * pull]
      }
    }
    const raise = Math.max(lift, chosen)
    const scale = mix(1.14, 1, landed) * (1 + .02 * raise)
    Object.assign(tag, { dx, dy: dy - raise * 1.5, scale, raise })
    link.style.opacity = seen
    link.style.zIndex = pale > .5 ? 1 : 2
    link.style.setProperty('--shade', ((.34 + .22 * raise) * landed * (1 - pale)).toFixed(3))
    if (!this.cloth.gl) {
      link.style.setProperty('--light', mix(1, .22, pale))
      link.style.setProperty('--dark', chosen)
    }
    tag.face.style.opacity = mix(1, .40, pale)
    const written = smooth(.95, 1.25, now - (wait - .55) * .3)
    const ink = blend(blend(INK, FADED, pale), PAPER, chosen)
    tag.name.style.color = tag.role.style.color = `rgb(${ink.map(Math.round)})`
    tag.name.style.opacity = written
    tag.role.style.opacity = written * (1 - smooth(0, .5, chosen))
    tag.opens.style.opacity = smooth(.4, 1, chosen)
    tag.name.style.transform = person.role ? '' : `translateY(${(-chosen * 8.5 * (at.h / 52)).toFixed(2)}px)`
  }

  applyThreads(there) {
    const { threads, layout, stock, blow } = this
    const g = threads.getContext('2d')
    const live = this.tie.filter(tie => tie.curve && tie.drawn.value > .004 && there > .004)
    for (const tie of this.tie) if (!live.includes(tie)) tie.button.hidden = !(tie.drawn.target === 1 && there > .004)
    if (this.threadsClean && !live.length) return
    this.threadsClean = !live.length
    g.setTransform(1, 0, 0, 1, 0, 0)
    g.clearRect(0, 0, threads.width, threads.height)
    if (!stock) return
    const u = Math.max(.72, layout.u)
    for (const tie of live) {
      const kind = Math.min(2, tie.strength)
      const image = stock[`stitch-${kind}`]
      const { length } = STITCH[kind]
      const done = tie.drawn.value * tie.stitches.length
      const forward = tie.from !== tie.b
      const heat = tie.heat.value
      const fat = (1 + .28 * Math.max(0, heat)) * (layout.u < .72 ? .9 : 1)
      const [w, h] = [image.naturalWidth / 8 * u, image.naturalHeight / 8 * u * fat]
      const base = there * (1 + Math.min(0, heat) * .62)
      tie.stitches.forEach((_, i) => {
        const stitch = tie.stitches[forward ? i : tie.stitches.length - 1 - i]
        const come = clamp01(done - i)
        if (!come) return
        const s = layout.density
        const [c, n] = [Math.cos(stitch.angle), Math.sin(stitch.angle)]
        const [mx, my] = blow ? blow.moved(stitch.spot ??= this.onFlag(stitch.x, stitch.y)) : [0, 0]
        g.setTransform(c * s, n * s, -n * s, c * s, (stitch.x + mx * layout.u) * s, (stitch.y + my * layout.u) * s)
        g.globalAlpha = base * Math.min(1, come * 2)
        // 针从近的那头扎出来，拉到远的那头
        const long = mix(.35, 1, come) * stitch.stretch
        const lead = (1 - come) * length * u * .32 * (forward ? -1 : 1)
        g.drawImage(image, -w / 2 * long + lead, -h / 2, w * long, h)
      })
      tie.button.hidden = false
      if (tie.shape !== tie.curve) {
        tie.shape = tie.curve
        const [a, q, z] = tie.curve
        const from = pointOn(tie.curve, tie.start)
        const to = pointOn(tie.curve, tie.end)
        const middle = pointOn(tie.curve, (tie.start + tie.end) / 2)
        const bend = [2 * middle[0] - (from[0] + to[0]) / 2, 2 * middle[1] - (from[1] + to[1]) / 2]
        tie.hit.setAttribute('d', a && q && z ? `M${from.map(v => v.toFixed(1))}Q${bend.map(v => v.toFixed(1))} ${to.map(v => v.toFixed(1))}` : '')
      }
    }
    g.globalAlpha = 1
  }

  applyBook(filed) {
    const { book, layout, leaf, pages } = this
    const shown = filed > .004
    book.style.visibility = shown ? 'visible' : 'hidden'
    if (!shown) return
    const wide = layout.mode === 'wide'
    // 从屏幕下边进来，一直在旗的前面；合着的时候只占右半边
    const come = settle((filed - .08) / .40)
    const flip = smooth(.36, .80, filed)
    book.style.transform = come < 1 ? `translateY(${((1 - come) * (layout.height - layout.file.top + 40)).toFixed(2)}px) rotate(${((1 - come) * 5).toFixed(3)}deg)` : ''
    book.style.setProperty('--spread', wide && flip < 1 ? 0 : 1)          // 左页等封面翻到底才露出来，翻的时候看见的是封面的里子
    // 封面绕中缝翻到左边；换人时翻的是一张纸
    const turning = this.turn.value < 1
    const side = turning ? (this.forward ? smooth(0, 1, this.turn.value) : 1 - smooth(0, 1, this.turn.value)) : flip
    leaf.style.visibility = shown && (turning ? wide : wide ? flip < 1 : flip < 1) ? 'visible' : 'hidden'
    leaf.classList.toggle('paper', turning)
    leaf.style.transform = wide ? `rotateY(${(-180 * side).toFixed(2)}deg)` : `rotateX(${(100 * flip).toFixed(2)}deg)`
    leaf.style.opacity = wide ? 1 : 1 - smooth(.6, 1, flip)
    leaf.style.setProperty('--dim', (Math.sin(Math.PI * side) * .24).toFixed(3))
    // 左页的字等左页摊平了才有；翻起来的时候不留影子
    const ink = wide && flip < 1 ? 0 : this.ink.value
    pages.style.visibility = ink > .002 ? 'visible' : 'hidden'
    if (ink <= .002) return
    const [head, ...lists] = pages.querySelectorAll('[data-late]')
    if (head) {
      const landed = settle(ink / .75)
      head.style.opacity = clamp01(ink * 2)
      const card = head.querySelector('.photo')
      if (card) card.style.transform = `rotate(-1.6deg) scale(${mix(1.09, 1, landed).toFixed(4)})`
      const mark = head.querySelector('.card')
      if (mark) mark.style.transform = `translateX(${(-58 * (1 - smooth(.45, 1, ink))).toFixed(1)}%)`
    }
    const reach = ink * 150 - 40
    for (const list of lists) list.style.maskImage = ink < 1 ? `linear-gradient(to bottom, #000 ${reach.toFixed(1)}%, transparent ${(reach + 34).toFixed(1)}%)` : ''
  }
}
