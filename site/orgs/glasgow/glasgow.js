// 格拉斯哥帮的界面：摩根的回忆录翻到画着钢梁的那一页 → 点一个人，红蜡笔画出她的关系 → 翻到她那一页。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
//
// 停稳的时候看见的是网页：真的字、真的链接。翻页和开场的那一秒里，盖上一层画布，把同一页画成贴图来弯（snap.js、leaf.js），停稳就揭掉。

import { mix, Run, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { piece } from '../../js/wires.js'
import { EMBLEM } from './emblem.js'
import { arcOver, layoutFor } from './layout.js'
import { Leaf, TIMES } from './leaf.js'
import { PLAN } from './plan.js'
import { patch, picture, Snap } from './snap.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const OPENING = TIMES.all
const DIMMING = .36                    // 退出时灯暗下去用几秒：暗到和铁桥差不多，镜头正好开始往后拉
const BOIL = 260                       // 云和羽兽的线隔多久换一张（毫秒），像手翻动画
const BAND = 26                        // 头像两边最多多带一点影子（书页的单位）
const READY = 5                        // 翻页准备好了是第几步，见 prepareTurn()
const PATIENCE = 1100                   // 开场要用的图迟迟不来，最多等多久（毫秒）
const at = path => new URL(path, import.meta.url).href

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
const px = value => `${value.toFixed(2)}px`
const place = (element, { x, y, w, h }) => Object.assign(element.style, { left: px(x), top: px(y), width: px(w), height: px(h) })

const BIOS = await loadBios('glasgow')      // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new Glasgow(options)

class Glasgow {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.order = Object.keys(PLAN.wide.seats)
    this.person = null
    this.file = false
    this.shown = 'home'                // 现在摊开的是哪一页：home 是那根梁，别的是人名
    this.turning = null                // 正在翻：{ from, to, back, run, step }
    this.hot = null
    this.frame = 0
    this.lastTime = 0
    this.open = new Run(0, OPENING)
    this.dim = new Run(0, DIMMING, .24)
    this.pale = new Spring(0, 14)      // 云和羽兽退下去几成；梁一直在，人才有东西坐着
    this.boil = 0                      // 云的线现在是第几张
    this.screened = false              // 开场用的整屏贴图备好了没有
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    this.leaf = null
    root.append(
      this.room = make('img', { className: 'layer', alt: '', draggable: false }),
      this.paper = make('img', { className: 'layer paper', alt: '', draggable: false, hidden: true }),
      this.home = make('section', { className: 'spread home' }),
      this.sheet = make('article', { className: 'file' }),
      this.canvas = make('canvas', { className: 'leaf', ariaHidden: 'true' }),
      this.bits = make('img', { className: 'layer', alt: '', draggable: false }),
      this.dust = this.motes(),
      this.nav = make('nav', { className: 'ways' }),
      this.veil = make('div', { className: 'veil' }),
      this.dark = make('div', { className: 'dark' }),
      this.wax(),
    )
    this.home.append(
      this.sky = make('div', { className: 'sky' }, make('img', { alt: '', draggable: false })),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.ties = make('div', { className: 'bonds' }),
      this.sitters = make('div', { className: 'sitters' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
    )
    this.putBack = make('a', { className: 'leave', hidden: true }, back(), '翻回去')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.sitter = new Map(this.order.map(name => {
      const cut = make('i', { className: 'cut' })
      const frame = draw('svg', { viewBox: '0 0 100 115.47', class: 'frame', 'aria-hidden': 'true' }, draw('path', { d: hexagon([0, 0, 100, 115.47]) }))
      const ring = draw('path', { class: 'ring', pathLength: 100, 'data-wax': 'full' })
      const label = make('span', { textContent: name })
      const turn = make('em', {}, '翻到这一页', arrow())
      const link = make('a', { className: 'sitter', draggable: false }, cut, frame, draw('svg', { class: 'circle', 'aria-hidden': 'true' }, ring), label, turn)
      this.sitters.append(link)
      return [name, { name, link, cut, ring, label, turn, pale: new Spring(0, 13), chosen: new Spring(0, 11) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const loose = draw('path', { class: 'loose', 'data-wax': 'loose' })
      const core = draw('path', { class: 'core', 'data-wax': 'full' })
      const hit = draw('path', { class: 'hit' })
      button.append(draw('svg', { 'aria-hidden': 'true' }, loose, core, hit))
      this.ties.append(button)
      return { ...tie, button, loose, core, hit, drawn: new Spring(0, 9), heat: new Spring(0, 16), wait: 0, from: tie.a, hits: 0, points: Array.from({ length: 6 }, () => new Spring(0, 12)) }
    })
    try { this.leaf = Leaf.create(this.canvas) } catch (error) { console.warn('翻页的画布用不了，改成淡入淡出', error) }
    root.classList.toggle('flat', !this.leaf)
    setTimeout(() => { for (const tie of data.outside) if (tie.face) picture(this.faceOf(tie.b)) }, 400)          // 外面的人的头像趁空先取，翻过去时才都在
    Promise.all(['Hand', 'Bold'].map(kind => document.fonts.load(`16px "Glasgow ${kind}"`, '帮'))).catch(() => {}).finally(() => { this.fonts = true; if (this.layout && this.root.isConnected) this.resize(this.layout.width, this.layout.height, this.density) })
    for (const name of ['red-full', 'red-loose']) picture(at(`img/${name}.webp`))
    this.listen()
    this.boiling = setInterval(() => this.redraw(), BOIL)
  }

  /** 窗光里的灰：几粒，只在照得亮的地方慢慢飘，全交给样式表，不占每一帧 */
  motes() {
    const box = make('div', { className: 'dust' })
    for (let i = 0; i < 20; i += 1) {
      const r = k => { const v = Math.sin((i + 1) * k) * 43758.5453; return v - Math.floor(v) }
      const mote = make('i')
      const size = 1.6 + 2.6 * r(3.1) ** 2
      Object.assign(mote.style, { left: `${(4 + 84 * r(12.9)).toFixed(1)}%`, top: `${(3 + 58 * r(78.2)).toFixed(1)}%`, width: px(size), height: px(size), animationDuration: `${(11 + 12 * r(5.7)).toFixed(1)}s`, animationDelay: `${(-22 * r(9.3)).toFixed(1)}s` })
      mote.style.setProperty('--x', px(18 + 46 * r(4.4)))
      mote.style.setProperty('--y', px(-20 + 62 * r(6.6)))
      mote.style.setProperty('--lit', (.35 + .5 * r(2.2)).toFixed(2))
      box.append(mote)
    }
    return box
  }

  /** 云和羽兽换一张：同样的画手描了三遍，轮着放，线就像活的。翻页、开场、看档案时停着 */
  redraw() {
    if (this.reducedMotion.matches || document.hidden || this.turning || this.shown !== 'home' || this.open.value < 1 || !this.layout) return
    this.boil = (this.boil + 1) % 3
    this.sky.firstChild.style.transform = `translateY(${-this.boil * 100 / 3}%)`
  }

  /** 红蜡笔的颗粒：线画到哪，纸上那一处的颗粒就露出来，颗粒不跟着线走 */
  wax() {
    const defs = draw('defs')
    for (const kind of ['full', 'loose']) {
      defs.append(draw('pattern', { id: `glasgow-${kind}`, width: 213, height: 213, patternUnits: 'userSpaceOnUse' }, draw('image', { href: at(`img/red-${kind}.webp`), width: 213, height: 213 })))
    }
    return draw('svg', { width: 0, height: 0, class: 'defs', 'aria-hidden': 'true' }, defs)
  }

  faceOf(name) {
    return at(`people/${encodeURIComponent(name)}.webp`)
  }

  /** 六边形：有官方头像的放头像；帮里没有头像的放喷漆徽记；外面没有头像的空着 */
  hex(person, className = 'hex') {
    const kind = person?.face ? 'face' : person?.own ?? this.people.has(person?.name) ? 'sign' : 'none'
    const picture_ = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'data-kind': kind, 'aria-hidden': 'true' })
    const outer = hexagon([0, 0, 100, 115.47])
    const id = `glasgow-hex-${Math.random().toString(36).slice(2, 9)}`
    picture_.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'fill' }))
    if (kind === 'face') {
      picture_.dataset.url = this.faceOf(person.name)
      picture_.append(draw('image', { href: picture_.dataset.url, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    } else if (kind === 'sign') {
      const [x, y, w, h] = EMBLEM.viewBox
      const s = 74 / w
      picture_.append(draw('path', { d: EMBLEM.d, 'fill-rule': 'evenodd', class: 'sign', transform: `translate(${50 - (x + w / 2) * s} ${57.7 - (y + h / 2) * s}) scale(${s})` }))
    }
    picture_.append(draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    return picture_
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget()
    this.describe()
    const still = this.reducedMotion.matches
    if (this.person) this.paperOf(this.person)              // 选中一个人就先把她那一页的纸取来，翻的时候才接得上
    if (instant || still) this.jump(!instant)
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focusWanted = true
    this.settleFocus()
  }

  enter(instant = false) {
    this.dim.to(0)
    this.open.to(1)
    if (instant || this.reducedMotion.matches || !this.leaf) { this.open.set(1); this.dim.set(0) }
    else if (this.open.value * OPENING < TIMES.settled) {
      this.screened &&= this.screenOf === this.screenKey                // 趁镜头在路上时备好的那张还对不对得上
      this.since = performance.now()
    }
    this.wake()
  }

  /** 退出：灯暗下去，镜头往后拉时化回铁桥。开场不倒着放：半秒里又闪白又换竖条，看着是连闪几下（用户 2026-12-29 指出） */
  exit() {
    this.heatUp(null)
    this.dim.to(1)
    if (this.open.value * OPENING < TIMES.book) this.open.set(this.open.value)          // 开场走到一半就退：停在这一刻暗下去；书已经出来的，让光接着落完
    if (this.reducedMotion.matches || !this.leaf) this.dim.set(1)
    this.wake()
  }

  focus() {
    this.focusWanted = true
    this.settleFocus()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearInterval(this.boiling)
    this.leaf?.destroy()
    this.root.replaceChildren()
  }

  get want() {
    return this.file ? this.person : 'home'
  }

  // ---------- 每样东西该往哪去 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  retarget() {
    const { person } = this
    const mine = person ? this.tiesOf(person) : []
    const near = new Set([person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.pale.to(person ? 1 : 0)
    for (const [name, sitter] of this.sitter) {
      sitter.pale.to(person && !near.has(name) ? 1 : 0)
      sitter.chosen.to(name === person ? 1 : 0)
      sitter.chosen.speed = name === person ? 11 : 26
    }
    if (person) this.route(person)
    const turn = [...mine].sort((a, b) => a.strength - b.strength)
    for (const tie of this.tie) {
      const i = turn.indexOf(tie)
      if (i < 0) {
        tie.wait = 0
        tie.drawn.to(0)
        tie.drawn.speed = 26
      } else if (tie.drawn.target !== 1) {
        tie.wait = .07 + i * .022
        tie.drawn.speed = 11
      }
    }
    // 梁那一页没露在外面的时候，不用演
    if (this.shown !== 'home' && !this.turning) for (const spring of this.homeSprings) spring.set(spring.target)
    if (this.shown !== 'home' && !this.turning) for (const tie of this.tie) if (turn.includes(tie)) { tie.wait = 0; tie.drawn.set(1) }
  }

  /** 这个人的线各怎么走：左右两边各自从远到近排，远的从头顶正中出去，近的靠外 */
  route(person) {
    const { layout } = this
    if (!layout) return
    const from = layout.seats[person]
    const reach = tie => layout.seats[tie.a === person ? tie.b : tie.a].x - from.x
    for (const side of [-1, 1]) {
      const list = this.tiesOf(person).filter(tie => Math.sign(reach(tie)) === side).sort((a, b) => Math.abs(reach(b)) - Math.abs(reach(a)))
      list.forEach((tie, i) => {
        const other = tie.a === person ? tie.b : tie.a
        const { curve, hits } = arcOver(layout, person, other, i, list.length)
        tie.hits = hits
        tie.button.style.zIndex = i + 1                                  // 近的压在远的上面：几条线刚出头顶时挨着，近的那条短，不然鼠标指不到
        const fresh = tie.drawn.value < .02
        if (fresh) tie.from = person
        const flat = (tie.from === person ? curve : [...curve].reverse()).flat()
        tie.points.forEach((spring, k) => (fresh ? spring.set(flat[k]) : spring.to(flat[k])))
      })
    }
  }

  curveOf(tie) {
    const v = tie.points.map(spring => spring.value)
    return [[v[0], v[1]], [v[2], v[3]], [v[4], v[5]]]
  }

  describe() {
    const { person, file } = this
    for (const [name, { link }] of this.sitter) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })
      link.setAttribute('aria-label', name + (chosen ? '，翻到这一页' : ''))
      link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) tie.button.tabIndex = !file && person && (tie.a === person || tie.b === person) ? 0 : -1
    this.home.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    if (file) this.putBack.href = this.href({ person })
  }

  /** 焦点跟着画面走。翻着的时候那一页还蒙着，等落平了再给 */
  settleFocus() {
    if (!this.focusWanted || this.turning || this.shown !== this.want || this.root.inert) return
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.sitter.get(this.person).link : this.brand
    if (document.activeElement !== target) target.focus({ preventScroll: true })
    this.focusWanted = document.activeElement !== target                 // 那一页还藏着时浏览器不给焦点，记着，这一帧画完再试
  }

  // ---------- 指到线 ----------

  listen() {
    let timer = 0
    let near = null
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    const aim = tie => {
      if (tie === near) return
      near = tie
      clearTimeout(timer)
      timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie()), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    this.root.addEventListener('pointermove', event => event.pointerType !== 'touch' && aim(tieAt(event.target)))
    this.root.addEventListener('pointerleave', () => aim(null))
    this.root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(timer)
      this.heatUp(tieAt(event.target))
    })
    this.ties.addEventListener('click', event => this.heatUp(tieAt(event.target)))
    this.root.addEventListener('dragstart', event => event.preventDefault())
  }

  tieToward(target) {
    const link = target.closest('.sitter')
    if (!link || !this.person || this.file) return null
    const other = [...this.sitter.values()].find(sitter => sitter.link === link)?.name
    return other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') && this.root.contains(held) ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie) {
    if (this.file || (tie && !this.tiesOf(this.person).includes(tie))) tie = null
    this.hot = tie ?? null
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie)
    this.wake()
  }

  /** 一句概括写在名字下面的空地上，线都在头顶，压不着 */
  placeSay(tie) {
    const { layout, say } = this
    const { page, seats, u } = layout
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const [w, h] = [say.offsetWidth, say.offsetHeight]
    const [a, b] = [seats[tie.a], seats[tie.b]]
    const left = Math.min(page.x + page.w - w - 14 * u, Math.max(page.x + (layout.tall ? 14 : 174) * u, (a.x + b.x - w) / 2))
    const floor = Math.max(...Object.values(seats).filter(s => s.x + s.half > left - 8 && s.x - s.half < left + w + 8).map(s => s.name + layout.nameLine))
    const top = Math.min(page.y + page.h - h - 12 * u, floor + layout.tagLine + 10 * u)
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px) rotate(-.6deg)`
  }

  // ---------- 某个人那一页 ----------

  fill(name) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('glasgow', name, this.shown === name)
    const { layout } = this
    this.written = name
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), arrow()))
    const strongFirst = (a, b) => a.strength - b.strength
    const inside = this.tiesOf(name).sort(strongFirst).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).sort(strongFirst).map(tie =>
      row({ name: tie.b, face: tie.face, own: false }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const title = make('h2', { textContent: name, tabIndex: -1 })
    title.setAttribute('aria-label', me.full)
    const lines = [me.full === name ? null : me.full, ...me.from.split('；')].filter(Boolean)
    const list = this.list = make('div', { className: 'list', tabIndex: 0, role: 'region', ariaLabel: `${me.full}的档案` }, ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : []))
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const room = layout.roomFor(name)
    this.sheet.style.setProperty('--list-h', px(room ?? layout.list.h))
    const why = make('p', { className: 'why', textContent: me.why })
    const who = make('div', { className: 'who' }, title, make('div', { className: 'from' }, ...lines.map(text => make('span', { textContent: text }))), why)
    this.sheet.replaceChildren(
      who,
      make('div', { className: 'scroll' }, list, more('up'), more('down')),
    )
    // 名字一栏按这一页最长的名字留宽，后面的句子才能从同一条线开始
    this.sheet.style.setProperty('--names', `${Math.ceil(Math.max(...[...list.querySelectorAll('b')].map(b => b.getBoundingClientRect().width)))}px`)
    list.classList.add('set')
    // 基础档案写在左页介绍底下；写不下（矮窗、竖窗）就挪到右页最上面。手机上那句介绍也一起挪
    const facts = factsOf(bio)
    if (facts) {
      who.append(facts)
      if (layout.tall || who.getBoundingClientRect().bottom > layout.floor) list.prepend(facts)
    }
    if (layout.phone) list.prepend(why)
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const rest = foldRows({ rows: [...inside, ...beyond], read, groups: [...list.querySelectorAll('ul')], arrow: arrow(), opened: mark })
    if (rest) list.append(rest)
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    list.scrollTop = read.top
    mark()
    for (const svg of this.sheet.querySelectorAll('.hex[data-url]')) picture(svg.dataset.url)
  }

  // ---------- 纸 ----------

  /** 翻页时要的那一页的底子：梁那一页在整张桌子的图上，每个人那一页各有一张。返回裁好、缩好的一块 */
  paperOf(key) {
    const { page, room, paper, dense } = this.layout
    const box = key === 'home' ? room : paper
    return patch(this.paperUrl(key), [page.x - box.x, page.y - box.y, page.w, page.h].map(v => v * dense), page.w * this.density, page.h * this.density)
  }

  /** 整个窗口后面的那张桌子，开场、退场拼整屏贴图时用。先裁好：现解整张大图要一百毫秒 */
  get view() {
    const { room, width, height, dense } = this.layout
    const k = Math.min(this.density, 1.5)
    return patch(this.paperUrl('home'), [-room.x, -room.y, width, height].map(v => v * dense), width * k, height * k)
  }

  paperUrl(key) {
    return at(key === 'home' ? `img/room-${this.layout.mode}.webp` : `img/p${this.order.indexOf(key)}-${this.layout.mode}.webp`)
  }

  /** 桌上摊开的换成谁的那一页。新的一张先解好、藏着，叫它出来时才换，中间不闪 */
  spread(key) {
    if (key === 'home') return null
    const next = make('img', { className: 'layer paper', alt: '', draggable: false, hidden: true, src: this.paperUrl(key) })
    next.decode().catch(() => {})
    place(next, this.layout.paper)
    this.paper.before(next)
    return next
  }

  lay(next) {
    if (next) { this.paper.remove(); this.paper = next }
    this.paper.hidden = this.shown === 'home'
  }

  // ---------- 翻页 ----------

  /** 该摊开的和现在摊开的不是一页，就翻过去 */
  turnPages() {
    const { want, turning } = this
    if (!turning) {
      if (this.shown === want) return false
      if (!this.leaf) { this.flip(want); return false }
      const place = key => (key === 'home' ? -1 : this.order.indexOf(key))
      this.turning = { from: this.shown, to: want, back: place(want) < place(this.shown), run: new Run(0, want === 'home' ? .8 : this.shown === 'home' ? 1.1 : .95, .7), step: 0 }
      return true
    }
    const { run } = turning
    if (want === turning.to) run.to(1)
    else if (want === turning.from) run.to(0)
    else run.to(run.value > .5 ? 1 : 0)                                  // 又改去第三页：先落到近的那边，再翻一次
    if (turning.step < READY) {
      if (want === turning.from) return this.land(turning.from), false
      return this.prepareTurn()
    }
    if (run.still) this.land(run.value ? turning.to : turning.from)
    return true
  }

  /** 翻之前的准备分几帧做，不让哪一帧太长：画旧的（一页名字、一页单子）→ 摆好新的 → 画新的 → 开始翻。一共不到 0.1 秒 */
  prepareTurn() {
    const { turning } = this
    if (turning.step === 0) turning.snap = this.snapSpread(turning.from, { part: 1 })
    if (turning.step === 1) this.leaf.keep('before', this.snapSpread(turning.from, { part: 2, into: turning.snap }).canvas)
    if (turning.step === 2) {
      if (turning.to === 'home') this.settleHome()
      else {
        this.held = this.sheet.cloneNode(true)                            // 旧的那页还露着，新的在它底下摆
        this.held.classList.add('held')
        this.held.inert = true
        if (turning.from !== 'home') { this.sheet.after(this.held); this.held.querySelector('.list').scrollTop = this.list.scrollTop }
        this.fill(turning.to)
        turning.paper = this.spread(turning.to)
      }
      this.waitedFrom = performance.now()
    }
    if (turning.step === 3) {
      const waited = performance.now() - this.waitedFrom
      const late = [...this.sheet.querySelectorAll('.hex[data-url]')].some(svg => !picture(svg.dataset.url).ready)
      if (late && turning.to !== 'home' && waited < 260 || !this.paperOf(turning.to).ready && waited < 1500) return true
      turning.snap = this.snapSpread(turning.to, { part: 1 })
    }
    if (turning.step === 4) this.leaf.keep('after', this.snapSpread(turning.to, { part: 2, into: turning.snap }).canvas)
    turning.step += 1
    return true
  }

  /** 落平：换回网页 */
  land(key = this.turning.run.target ? this.turning.to : this.turning.from) {
    const { turning } = this
    this.turning = null
    this.held?.remove()
    this.held = null
    if (key !== 'home' && this.written !== key) this.fill(key)
    this.shown = key
    if (key === turning.to) this.lay(turning.paper ?? (key === 'home' ? null : this.spread(key)))
    else turning.paper?.remove()
    this.canvas.style.visibility = 'hidden'
    this.settleFocus()
  }

  /** 不翻，直接换 */
  flip(key) {
    if (key !== 'home') this.fill(key)
    this.shown = key
    this.lay(this.spread(key))
  }

  /** 梁那一页的东西直接到位：要翻回去的时候，那一页应该是已经画好的样子 */
  settleHome() {
    for (const spring of this.homeSprings) spring.set(spring.target)
    for (const tie of this.tiesOf(this.person)) { tie.wait = 0; tie.drawn.set(1) }
    if (this.person) this.route(this.person)
    for (const tie of this.tie) for (const spring of tie.points) spring.set(spring.target)
    this.applyHome()
  }

  patterns(g) {
    const out = {}
    for (const kind of ['full', 'loose']) {
      const { bitmap, ready, broken } = picture(at(`img/red-${kind}.webp`))
      out[kind] = ready && !broken ? g.createPattern(bitmap, 'repeat') : '#b3261a'
      if (typeof out[kind] !== 'string') out[kind].setTransform(new DOMMatrix().scale(213 / 512))
    }
    return out
  }

  /** 摊开的某两页画成一张图。书本身从书的图上取同一块。part 1 只画书和名字那半，2 接着画剩下的，不写就一次画完 */
  snapSpread(key, { names = true, into, part = 0 } = {}) {
    const { layout } = this
    const { page } = layout
    const snap = into ?? new Snap([page.x, page.y, page.w, page.h], this.density)
    if (part !== 2) snap.part(this.paperOf(key), page.x, page.y, page.w, page.h)
    if (part === 1 && key === 'home') return snap
    const element = key === 'home' ? this.home : this.sheet
    const kept = element.style.visibility
    element.style.visibility = 'visible'
    if (key === 'home') {
      const wax = this.patterns(snap.g)
      const { sky, people } = layout
      const clouds = picture(this.skyUrl)
      if (clouds.bitmap) { snap.g.globalAlpha = Number(this.sky.style.opacity || 1); snap.g.drawImage(clouds.bitmap, 0, this.boil * clouds.bitmap.height / 3, clouds.bitmap.width, clouds.bitmap.height / 3, sky.x, sky.y, sky.w, sky.h); snap.g.globalAlpha = 1 }
      snap.text(this.brand.firstChild)
      for (const tie of this.tie) if (!tie.button.hidden) for (const path of [tie.loose, tie.core]) snap.crayon(path, wax)
      for (const name of this.order) {
        const s = this.sitter.get(name)
        const [left, right] = this.bandOf(name)
        snap.g.save()
        snap.g.beginPath()
        snap.g.rect(left, people.y, right - left, people.h)
        snap.g.clip()
        snap.image(this.peopleUrl, people.x, people.y, people.w, people.h, mix(1, .24, s.pale.value))
        snap.g.restore()
        snap.g.save()
        const box = s.ring.ownerSVGElement.getBoundingClientRect()
        snap.g.translate(box.left, box.top)
        if (s.chosen.value > .5) snap.crayon(s.ring, wax)
        snap.g.restore()
        if (names) snap.tilted(s.label, layout.tilt)
        if (names && s.chosen.value > .5) { snap.text(s.turn.firstChild); snap.stroke(s.turn.querySelector('.arrow')) }
      }
    } else {
      if (part !== 2) snap.texts(element.querySelector('.who'))
      if (part !== 1 && !layout.phone) snap.list(this.list, height => {
        const [up, down] = [this.list.hasAttribute('data-more-above') ? 40 / height : 0, this.list.hasAttribute('data-more-below') ? 56 / height : 0]
        return [[0, up ? 0 : 1], ...(up ? [[8 / height, 0], [up, 1]] : []), ...(down ? [[1 - down, 1], [1 - 8 / height, 0]] : []), [1, down ? 0 : 1]]
      })
    }
    element.style.visibility = kept
    return snap
  }

  get screenKey() {
    return [this.shown, this.person, this.layout.width, this.layout.height].join('|')
  }

  /** 一个人的头像在那一长条图上占从哪到哪：和旁边的人各让一半，影子留得住 */
  bandOf(name) {
    const { seats, people, u } = this.layout
    const i = this.order.indexOf(name)
    const middle = (a, b) => (seats[a].x + seats[b].x) / 2
    const mine = seats[name]
    return [i ? Math.max(middle(this.order[i - 1], name), mine.x - mine.half - BAND * u) : people.x, i < this.order.length - 1 ? Math.min(middle(name, this.order[i + 1]), mine.x + mine.half + BAND * u) : people.x + people.w]
  }

  /** 还藏着的时候（鼠标刚指到建筑、镜头还在推）就把开场要用的几张图备好，开场第一帧才不卡 */
  readyScreen() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    if (!this.leaf) return
    if (!this.dusk) this.dusk = Promise.all(['back', 'front'].map(kind => { const { image, promise } = picture(at(`img/dusk-${kind}.webp`), false); return promise.then(() => new Promise(done => idle(() => { this.root.isConnected && this.leaf.keep(`dusk-${kind}`, image); done() }))) })).then(() => { this.dusky = true })
    Promise.all([this.dusk, this.view.promise, this.paperOf(this.shown).promise, ...this.wanted.map(url => picture(url).promise)]).then(() => idle(() => {
      if (!this.leaf || !this.root.isConnected || this.screened || this.open.value > 0 || !this.pictured || this.turning) return
      this.keepScreen()
    }, { timeout: 400 }))
  }

  keepScreen() {
    this.leaf.keep('screen', this.snapScreen(), true)
    this.screened = true
    this.screenOf = this.screenKey
  }

  /** 整个窗口画成一张图，给开场和退场用 */
  snapScreen() {
    const { layout } = this
    const { width, height, bits } = layout
    const snap = new Snap([0, 0, width, height], Math.min(this.density, 1.5))
    snap.g.fillStyle = '#1c110b'
    snap.g.fillRect(0, 0, width, height)
    snap.part(this.view, 0, 0, width, height)
    this.snapSpread(this.shown, { names: false, into: snap })
    snap.image(this.bits.src, bits.x, bits.y, bits.w, bits.h)
    return snap.canvas
  }

  get wanted() {
    return [this.bits.src, this.skyUrl, this.peopleUrl]
  }

  get pictured() {
    return this.fonts && this.dusky && this.view.ready && this.paperOf(this.shown).ready && this.wanted.every(url => picture(url).ready)
  }

  // ---------- 窗口 ----------

  resize(width, height, density = 1) {
    this.density = Math.min(2, density)
    const layout = this.layout = layoutFor(width, height)
    const { root, sheet } = this
    layout.tagLine = Math.max(13, 15 * layout.u) * 1.5
    if (this.turning) this.land()
    root.dataset.mode = layout.mode
    root.toggleAttribute('data-folded', layout.folded)
    root.toggleAttribute('data-phone', layout.phone)
    const set = { '--u': layout.u, '--name': px(layout.nameSize), '--row': px(layout.row), '--text': px(layout.text), '--small': px(layout.small), '--read': px(layout.read) }
    for (const [name, value] of Object.entries(set)) root.style.setProperty(name, value)
    const source = kind => at(`img/${kind}-${layout.mode}.webp`)
    for (const [element, kind] of [[this.room, 'room'], [this.bits, 'bits'], [this.sky.firstChild, 'sky']]) if (element.src !== source(kind)) element.src = source(kind)
    Object.assign(this, { skyUrl: source('sky'), peopleUrl: source('people') })
    for (const url of this.wanted) picture(url)
    this.paperOf('home')
    if (this.shown !== 'home') { this.lay(this.spread(this.shown)); this.paperOf(this.shown) }
    place(this.room, layout.room)
    place(this.bits, layout.bits)
    place(this.sky, layout.sky)
    place(this.dust, layout.page)
    Object.assign(this.brand.style, { left: px(layout.title.x), top: px(layout.title.y), fontSize: px(layout.title.size) })
    for (const [name, { link, cut, ring, label, turn }] of this.sitter) {
      const seat = layout.seats[name]
      const top = seat.top
      place(link, { x: seat.x - seat.half, y: top, w: seat.half * 2, h: seat.name + layout.nameLine - top })
      const { people } = layout
      const [left, right] = this.bandOf(name)
      place(cut, { x: left - seat.x + seat.half, y: people.y - top, w: right - left, h: people.h })
      Object.assign(cut.style, { backgroundImage: `url("${this.peopleUrl}")`, backgroundSize: `${px(people.w)} ${px(people.h)}`, backgroundPosition: `${px(people.x - left)} 0`, transformOrigin: `${px(seat.x - left)} ${px(top - people.y)}` })
      label.style.top = px(seat.name - top)
      turn.style.top = px(seat.name - top + layout.nameLine)
      const [cx, cy, r] = [seat.half, seat.tall, seat.half * 1.17]
      const wide = name.length % 2 ? 1.02 : .98                          // 每个圈歪得不一样
      ring.setAttribute('d', `M${cx - r * wide} ${cy + r * .12}C${cx - r * 1.08} ${cy - r * 1.3} ${cx + r * 1.12} ${cy - r * 1.34} ${cx + r} ${cy + r * .02}C${cx + r * .96} ${cy + r * 1.3} ${cx - r * .92} ${cy + r * 1.32} ${cx - r * 1.07 * wide} ${cy - r * .18}`)
    }
    for (const spot of ['who', 'list']) for (const [k, v] of Object.entries(layout[spot])) sheet.style.setProperty(`--${spot}-${k}`, px(v))
    if (this.leaf) this.leaf.resize(width, height, this.density)
    this.screened = false
    root.style.setProperty('--tilt', `${layout.tilt}deg`)
    if (this.shown !== 'home') this.fill(this.shown)
    if (this.person) this.route(this.person)
    for (const tie of this.tie) for (const spring of tie.points) spring.set(spring.target)
    if (this.hot) this.placeSay(this.hot)
    this.apply()
    this.readyScreen()
    if (!this.open.still) this.wake()
  }

  // ---------- 每一帧 ----------

  get homeSprings() {
    return [this.pale, ...[...this.sitter.values()].flatMap(s => [s.pale, s.chosen]), ...this.tie.flatMap(t => [t.drawn, t.heat, ...t.points])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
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
    let busy = this.turnPages()
    if (this.turning?.step === READY) busy = this.turning.run.step(seconds) || busy
    // 开场要等图都到了、整屏那张贴图画好了才走
    if (!this.open.still) {
      if (!this.leaf || this.screened || this.open.value * OPENING > TIMES.settled && this.open.target === 1) this.open.step(seconds)
      else if (this.pictured) {
        this.keepScreen()
      } else if (performance.now() - (this.since ?? 0) > PATIENCE) {
        this.open.set(this.open.target)
        this.veil.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 260, easing: 'ease-out' })
      }
      busy = true
    }
    if (this.shown === 'home' || this.turning) {
      for (const tie of this.tie) if (tie.wait > 0) {
        tie.wait -= seconds
        busy = true
        if (tie.wait <= 0) { tie.wait = 0; tie.drawn.to(1) }
      }
    }
    for (const spring of this.homeSprings) busy = spring.step(seconds) || busy
    return this.dim.step(seconds) || busy
  }

  /** 直接到位；fade 时淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    if (this.turning) this.land()
    const moved = this.shown !== this.want
    if (moved) this.flip(this.want)
    this.settleHome()
    this.apply()
    if (fade) for (const layer of [this.home, this.sheet]) layer.animate([{ opacity: .1 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const seconds = this.open.value * OPENING
    const covered = this.leaf && this.screened && seconds < TIMES.settled && !(this.open.still && this.open.value === 1)
    const turning = this.turning?.step === READY
    this.applyHome(seconds)
    this.home.style.visibility = this.shown === 'home' && !turning ? 'visible' : 'hidden'
    this.sheet.style.visibility = this.shown !== 'home' && !turning && !this.held ? 'visible' : 'hidden'
    if (this.held) this.held.style.visibility = turning ? 'hidden' : 'visible'
    this.nav.style.opacity = this.dust.style.opacity = smooth(TIMES.settled - .1, OPENING, seconds)
    this.dark.style.opacity = .62 * smooth(0, 1, this.dim.value)
    // 图还没齐、贴图还没画好的那一会儿，先是一片黄昏的颜色
    this.veil.style.visibility = seconds < TIMES.settled && !covered && this.leaf ? 'visible' : 'hidden'
    if (covered) {
      this.canvas.style.visibility = 'visible'
      this.canvas.classList.add('above')
      this.leaf.opening({ seconds, beam: this.layout.beam, page: this.layout.page })
    } else {
      this.canvas.classList.remove('above')
      this.canvas.style.visibility = turning ? 'visible' : 'hidden'
      if (turning) this.leaf.turn({ page: this.layout.page, tall: this.layout.tall, value: this.turning.run.value * (2 - this.turning.run.value) * .35 + this.turning.run.value * .65, back: this.turning.back, before: 'before', after: 'after' })
    }
    this.settleFocus()
  }

  applyHome(seconds = OPENING) {
    const u = this.layout.u
    this.sky.style.opacity = mix(1, .2, this.pale.value)
    this.order.forEach((name, i) => {
      const s = this.sitter.get(name)
      const written = this.leaf ? Math.min(1, Math.max(0, (seconds - TIMES.names - i * .075) / .22)) : 1
      s.link.style.opacity = mix(1, .24, s.pale.value)
      s.label.style.clipPath = written < 1 ? `inset(-20% ${(100 - written * 100).toFixed(1)}% -20% 0)` : ''
      s.ring.style.strokeDasharray = `${(s.chosen.value * 100).toFixed(2)} 200`
      s.ring.style.visibility = s.chosen.value > .01 ? '' : 'hidden'
      s.turn.style.opacity = smooth(.72, 1, s.chosen.value)
      s.turn.style.visibility = s.chosen.value > .7 ? 'inherit' : 'hidden'
    })
    for (const tie of this.tie) {
      const shown = tie.drawn.value > .004
      tie.button.hidden = !shown
      if (!shown) continue
      const curve = this.curveOf(tie)
      const forward = tie.from === this.person || !this.person || (tie.a !== this.person && tie.b !== this.person)
      const d = forward ? piece(curve, 0, tie.drawn.value) : piece(curve, 1 - tie.drawn.value, 1)
      for (const path of [tie.loose, tie.core, tie.hit]) path.setAttribute('d', d)
      const heat = tie.heat.value
      const k = Math.max(.9, u)
      const wide = ((tie.strength === 1 ? 5.4 : 2.5) + Math.max(0, heat) * (tie.strength === 1 ? 2 : 1.4)) * k
      tie.core.style.strokeWidth = px(wide)
      tie.loose.style.strokeWidth = px(wide * 1.32 + .6)
      tie.button.style.opacity = 1 + Math.min(0, heat) * .55
    }
  }

  /** 自测用：某个人占的框 */
  sitterBox(name) {
    const s = this.layout.seats[name]
    return [s.x - s.half, s.top, s.x + s.half, s.name + this.layout.nameLine]
  }

  /** 自测用：翻页走到几成。落平时是 0，和下一次翻页接得上 */
  get lifted() {
    return this.turning?.step === READY ? Math.sin(Math.PI * this.turning.run.value) : 0
  }
}

