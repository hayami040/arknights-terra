// 大骑士领的界面：一座正在比赛的竞技场。五家的人坐在看台上 → 点一个人，全场熄灯、追光打到他 → 再点，镜头推向吊屏，屏上是他全部的关系。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js；赛馆本身用显卡画，在 arena.js；谁坐哪、窗口里看得见哪一块在 layout.js。
// 每样东西都由弹簧和进度推着走（见 motion.js），半路改主意从当前位置接着去新的地方。依据见 docs/次级势力/大骑士领/打磨方案.md。

import { mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { piece } from '../../js/wires.js'
import { Hall } from './arena.js'
import { BIG, footprint, layoutFor, nameOf, wind } from './layout.js'
import { LOGOS } from './logos.js'
import { SPOTS } from './spots.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const RESIDENT = 5                     // 没有头像的人，家里有几条线以上才一直摆着
const OPENING = 1.5
const OPENS = 1.15                     // 镜头推到吊屏跟前
const IDLE = 1000 / 31                 // 停稳以后观众、灯带、烟还在动，一秒画三十张就够
const CARD = [1060, 720]               // 吊屏主屏的画面多大
const SHOWN = [960, 540]               // 四家的屏
const PATIENCE = 2500                  // 赛馆的图没到齐，开场最多等多久（毫秒，按真的时间算，不跟着帧数走）
const POOL = { chosen: 1, near: .42 }  // 追光：选中的人、和他有关的人

const picture = name => new URL(`img/${name}.webp`, import.meta.url).href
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
const logo = (key, className = '') => draw('svg', { viewBox: LOGOS[key].viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('path', { d: LOGOS[key].d, 'fill-rule': 'evenodd' }))
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))
const image = (name, className) => make('img', { src: picture(name), className, alt: '', draggable: false, decoding: 'async' })
let serial = 0

export const mount = options => new Arena(options)

/** 平滑地起步、平滑地停 */
const glide = t => { const v = Math.min(1, Math.max(0, t)); return v * v * v * (v * (v * 6 - 15) + 10) }
const FRAMES = { wide: [-130, -195, 1570, 1095], tall: [-251, -190, 1071, 1370] }
/** 没有干员头像的人用哪枚标志；监正会和外面的人没有 */
const markOf = person => (person.face || !LOGOS[person.section] ? null : person.section === 'armorless' ? 'star' : person.section)
/** 标志放进一个框里：左上角挪到哪、放大多少 */
const fitted = (mark, w, h) => {
  const [x, y, bw, bh] = LOGOS[mark].viewBox
  const size = (mark === 'star' ? 74 : 70) / 100 * w / Math.max(bw, bh * (mark === 'star' ? 1 : .98))
  return { x: w / 2 - (x + bw / 2) * size, y: h / 2 - (y + bh / 2) * size, size }
}
/** 屏上的画面用的画布 */
const screen = (width, height) => make('canvas', { width, height }).getContext('2d')
const write = (g, text, x, y, size, align, colour = '#fff') => {
  Object.assign(g, { font: `600 ${size}px "PingFang SC", "Noto Sans SC", sans-serif`, textAlign: align, textBaseline: 'middle', fillStyle: colour, letterSpacing: `${size * .04}px` })
  g.fillText(text, x + (align === 'center' ? size * .02 : 0), y)
}
const stamp = (g, mark, x, y, w, h, colour, part) => {
  const [bx, by, bw, bh] = LOGOS[mark].viewBox
  const at = part ? { size: part * w / Math.max(bw, bh) } : fitted(mark, w, h)
  if (part) Object.assign(at, { x: w / 2 - (bx + bw / 2) * at.size, y: h / 2 - (by + bh / 2) * at.size })
  g.save()
  g.translate(x + at.x, y + at.y)
  g.scale(at.size, at.size)
  g.fillStyle = colour
  g.fill(new Path2D(LOGOS[mark].d), 'evenodd')
  g.restore()
}
const load = src => new Promise((done, failed) => { const image = new Image(); image.onload = () => image.decode().then(() => done(image), () => done(image)); image.onerror = failed; image.src = src })

class Arena {
  /** root 空容器；data 是 site/data/orgs/kawalerielki.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.teams = Object.fromEntries(Object.entries(data.sections).map(([key, section]) => [key, section.name]))
    this.person = null
    this.file = false
    this.hot = null                    // 指着哪条线
    this.frame = 0                     // 有东西在动时的那一轮；停稳了是 0
    this.breath = 0                    // 停稳以后观众和灯带自己动的那一轮
    this.lastTime = 0
    this.asked = 0                     // 什么时候叫的开场
    this.time = 40                     // 观众、烟、走字走到第几秒
    this.paths = new Map()             // 谁 → 他的线怎么绕，见 pathsOf()

    this.open = new Run(0, OPENING, 1)
    this.dim = new Spring(0, 15)       // 选了人，全场熄灯
    this.swapped = new Run(1, .3)      // 吊屏换画面，一道亮线从上刷到下
    this.aim = [new Spring(0, 13), new Spring(0, 13)]          // 追光打在哪
    this.filed = new Run(0, OPENS, .75)
    this.pages = []                    // 吊屏上的内容，一人一页：{ side, list, x }，x 从 1（右边外面）到 0，再到 -1
    this.card = undefined              // 吊屏主屏上现在是谁；null 是城徽
    this.portraits = new Map()         // 取到的头像；大屏分几帧画，画到一半就可能有人被选中
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.canvas = make('canvas', { className: 'hall' }),
      this.still = make('img', { className: 'still', alt: '', draggable: false, hidden: true }),
      this.veil = make('div', { className: 'veil', hidden: true }),
      this.brand = make('h1', { className: 'brand', tabIndex: -1, textContent: data.name }),
      this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.look = make('a', { className: 'look', tabIndex: -1, ariaHidden: 'true', draggable: false, hidden: true }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.sheet = this.makeBoard(),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '收起吊屏')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    // 四家的名字和徽写在看台上方的大屏里，用显卡画；监正会没有徽，名字写在主席台正面
    this.team = new Map(Object.entries(this.teams).map(([key, name]) => {
      const label = make('b', { textContent: name, className: key === 'board' ? 'board' : 'unseen' })
      this.root.insertBefore(label, this.ties)
      return [key, { label, light: new Spring(1, 15), far: new Spring(0, 15) }]
    }))
    // 一家一家排：键盘也按这个次序走
    const order = Object.keys(this.teams)
    const count = name => data.ties.filter(tie => tie.a === name || tie.b === name).length
    this.face = new Map([...data.people].sort((a, b) => order.indexOf(a.section) - order.indexOf(b.section)).map((person, index) => {
      const label = make('span', {}, make('b', { textContent: nameOf(person.name) }))
      const sign = make('i', { className: 'sign' }, image('sign'), this.hex(person))
      const link = make('a', { className: `face ${person.section}`, draggable: false }, make('i', { className: 'shade' }), sign, label)
      this.faces.append(link)
      const resident = person.face || count(person.name) >= RESIDENT
      return [person.name, { link, label, picture: sign, index, resident, pale: new Spring(0, 15), big: new Spring(0, 15), show: new Spring(resident ? 1 : 0, 15), lamp: new Spring(0, 13) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [haze, halo, core, hit] = ['haze', 'halo', 'core', 'hit'].map(name => draw('path', { class: name }))
      button.append(draw('svg', { 'aria-hidden': 'true' }, haze, halo, core, hit))
      this.ties.append(button)
      return { ...tie, button, strokes: [haze, halo, core, hit], core, hit, drawn: new Run(0, .34, .18), wait: 0, hits: 0 }
    })
    this.hall = Hall.create(this.canvas, () => this.ready())
    if (this.hall) this.paint()
    else {
      this.root.classList.add('plain')
      this.still.hidden = this.veil.hidden = false
      this.canvas.hidden = true
    }
    this.seen = () => (document.hidden ? this.rest() : this.stir())
    document.addEventListener('visibilitychange', this.seen)
    this.listen()
  }

  /** 吊屏上的字：左边是人，右面两列单子。屏本身是显卡画的 */
  makeBoard() {
    const more = way => {
      const button = make('button', { className: `more ${way}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, arrow())
      button.addEventListener('click', () => { const { list } = this.page; list.scrollBy({ top: (way === 'up' ? -.6 : .6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }) })
      return button
    }
    this.heads = [make('b', { textContent: '五家的人' }), make('b', { textContent: '五家以外的人' })]
    this.left = make('div', { className: 'pane' })
    this.right = make('div', { className: 'pane' })
    this.reveal = make('div', { className: 'inner' }, make('div', { className: 'side' }, this.left),
      make('div', { className: 'heads' }, ...this.heads), make('div', { className: 'main' }, this.right, more('up'), more('down')))
    return make('article', { className: 'file' }, make('div', { className: 'window' }, this.reveal))
  }

  /** 六边形头像；没有干员头像的用他那一家的徽记，监正会和外面的人是空的 */
  hex(person) {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    const edge = () => draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` })
    const id = `kwr-${serial += 1}`
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })))
    if (person.face) {
      picture.append(draw('image', { href: this.portrait(person.name), x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }), edge())
      return picture
    }
    const mark = markOf(person)
    picture.append(draw('path', { d: outer, class: mark ? 'plate' : 'blank' }))
    if (mark) {
      const { x, y, size } = fitted(mark, 100, 115.47)
      picture.append(draw('g', { 'clip-path': `url(#${id})` }, draw('path', { d: LOGOS[mark].d, class: 'mark', 'fill-rule': 'evenodd', transform: `translate(${x} ${y}) scale(${size})` })))          // 星那枚只取中间，伸出去的剑裁掉
    }
    picture.append(edge())
    return picture
  }

  portrait(name) {
    return new URL(`people/${encodeURIComponent(name)}.webp`, import.meta.url).href
  }

  // ---------- 屏上的画面 ----------

  /** 四家的大屏：同一帧转播的底，当中是自家的立体徽，底下是名字 */
  async paint() {
    const keys = Object.keys(this.teams).filter(key => LOGOS[key])
    const pictures = Promise.all([load(picture('show')), ...keys.map(key => load(picture(`${key}-lit`)))])
    const heads = Promise.all(this.data.people.filter(p => p.face).map(async p => [p.name, await load(this.portrait(p.name)).catch(() => null)]))
    try {
      const [[show, ...crests]] = await Promise.all([pictures, document.fonts.ready])
      if (this.gone) return
      this.show_ = show
      for (const [i, key] of keys.entries()) {
        await this.hall.turn()
        if (this.gone) return
        const [w, h] = SHOWN
        const g = screen(w, h)
        g.drawImage(show, 0, 0, w, h)
        const large = this.layout?.tall ?? innerWidth / innerHeight < 1.12          // 竖窗里屏小，徽和字占得满一点
        const side = h * (large ? .58 : .60)
        g.shadowColor = 'rgb(225 238 255 / .55)'
        g.shadowBlur = h * .07
        g.drawImage(crests[i], w / 2 - side / 2, h * (large ? .37 : .425) - side / 2, side, side)
        g.shadowBlur = 0
        write(g, this.teams[key], w / 2, h * (large ? .775 : .765), h * (large ? .20 : .115), 'center')
        this.hall.put(key, g.canvas)
      }
      this.showCard(this.person)
      this.swapped.set(1)
      this.ready()
      this.portraits = new Map(await heads)
      if (this.gone) return
      if (this.card) { this.card = undefined; this.showCard(this.person) }
    } catch (error) { console.error('大屏的画面没画成', error) }
  }

  /** 吊屏换成这个人；null 换回城徽 */
  showCard(name) {
    if (!this.show_ || this.card === name) return
    this.card = name
    const [w, h] = CARD
    const g = screen(w, h)
    g.drawImage(this.show_, 0, 0, w, h)
    if (name === null) {
      const side = h * .37
      const [x, y] = [w / 2 - side / 2, h * .405 - side / 2]
      g.fillStyle = '#dd1620'; g.fillRect(x, y, side / 2, side)
      g.fillStyle = '#0a74c8'; g.fillRect(x + side / 2, y, side / 2, side)
      stamp(g, 'city', x, y, side, side, '#fff', .84)
      g.strokeStyle = '#fff'; g.lineWidth = 6; g.strokeRect(x, y, side, side)
      write(g, this.data.name, w / 2, h * .725, h * .14, 'center')
    } else {
      const person = this.people.get(name)
      g.fillStyle = 'rgb(4 6 9 / .42)'; g.fillRect(0, h * .165, w, h * .67)
      const r = h * .285
      const [x, y] = [w * .30, h * .5]
      const path = new Path2D(hexagon([x - r * .866, y - r, x + r * .866, y + r]))
      g.save(); g.clip(path)
      g.fillStyle = markOf(person) ? '#0b0c0e' : '#2b2f33'; g.fillRect(x - r, y - r, r * 2, r * 2)
      const head = this.portraits.get(name)
      if (head) g.drawImage(head, x - r, y - r, r * 2, r * 2)
      else if (markOf(person)) stamp(g, markOf(person), x - r * .866, y - r, r * 1.732, r * 2, '#f2f1ee')
      g.restore()
      g.strokeStyle = '#ffee1c'; g.lineWidth = 12; g.stroke(path)
      const short = nameOf(name)
      const size = Math.min(h * .185, w * .43 / short.length)
      write(g, short, w * .50, h * .425, size, 'left')
      write(g, '档案', w * .502, h * .625, h * .098, 'left', '#ffee1c')
      const tip = w * .502 + h * .098 * 2.35
      g.strokeStyle = '#ffee1c'; g.lineWidth = 8; g.lineCap = g.lineJoin = 'round'
      g.beginPath(); g.moveTo(tip, h * .59); g.lineTo(tip + h * .032, h * .625); g.lineTo(tip, h * .66); g.stroke()
    }
    this.hall.put('main', g.canvas)
    this.swapped.set(0).to(1)
  }

  /** 图和画面取到了：画上 */
  ready() {
    if (this.gone || !this.hall?.loaded) return
    this.apply()
    this.wake()
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、吊屏推没推近。instant：不演，直接是那个样子 */
  show({ person = null, file = false } = {}, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    if (before.person !== this.person || before.file !== this.file) this.point(null)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    const houses = new Set([...near].filter(Boolean).map(name => this.people.get(name).section))
    if (this.file) this.fill(before.file)
    this.filed.to(this.file ? 1 : 0)
    this.dim.to(this.person ? 1 : 0)
    if (this.hall) this.showCard(this.person)
    for (const [key, team] of this.team) {
      team.light.to(this.person ? 0 : 1)
      team.far.to(this.person && !houses.has(key) ? 1 : 0)
    }
    this.follow(before.person)
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      const here = face.resident || near.has(name)
      face.pale.to(this.person && !near.has(name) ? 1 : 0)
      face.big.to(chosen ? 1 : 0)
      face.show.to(here ? 1 : 0)
      face.lamp.to(chosen ? POOL.chosen : this.person && near.has(name) ? POOL.near : 0)
      if (here) face.link.hidden = false
      face.link.tabIndex = here ? 0 : -1
      face.link.href = this.href({ person: name, file: chosen })
      face.link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      face.link.classList.toggle('chosen', chosen)
    }
    this.look.hidden = !this.person || this.file
    if (this.person) this.look.href = this.href({ person: this.person, file: true })
    const paths = this.person && this.size ? this.pathsOf(this.person) : []
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      if (on) {
        const path = paths.find(p => p.tie === tie)
        if (path) Object.assign(tie, path.shape)
        tie.wait = tie.drawn.target ? tie.wait : .12 + (path ? paths.indexOf(path) : 0) * .013
        tie.button.hidden = false
      }
      tie.drawn.to(on ? 1 : 0)
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.ties.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (instant || this.reducedMotion.matches) this.finish()
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  /** 追光奔着这个人去；原来没选人的，从场地正中甩过去 */
  follow(before) {
    if (!this.layout || !this.person) return
    const { seats } = this.layout.design
    if (!before && this.dim.value < .05) this.aim.forEach((spring, i) => spring.set(this.layout.design.rest[i]))
    this.aim.forEach((spring, i) => spring.to(seats[this.person][i] + (i ? 10 : 0)))
  }

  /** 不演：每样都直接到位 */
  finish() {
    for (const part of [...this.springs, this.filed]) part.set(part.target)
    this.trim()
  }

  enter(instant = false) {
    this.open.to(1)
    this.asked = performance.now()
    if (instant || this.reducedMotion.matches) this.open.set(1)
    this.apply()
    this.wake()
  }

  exit() {
    this.open.to(0)
    this.point(null)
    this.wake()
  }

  /** 焦点跟着画面走：吊屏推近了落在名字上，收起来落回他，什么都没选落在城名上 */
  focus() {
    const target = this.file ? this.page.side.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  resize(width, height, sharp = 1) {
    const mode = this.layout?.mode
    this.size = [width, height]
    this.paths.clear()
    const layout = this.layout = layoutFor(width, height, this.teams)
    layout.design = { seats: Object.fromEntries(Object.entries(layout.seats).map(([name, [x, y]]) => [name, [x / layout.u + layout.view[0], y / layout.u + layout.view[1]]])), rest: layout.tall ? [410, 700] : [720, 650] }
    const { u, r, font, board, screen: corners, file } = layout
    const { style } = this.root
    this.root.classList.toggle('tall', layout.tall)
    this.root.classList.toggle('narrow', layout.narrow)
    for (const [name, value] of Object.entries({ '--u': `${u}px`, '--r': `${r}px`, '--font': `${font}px` })) style.setProperty(name, value)
    const [[left, top], [right], , [, bottom]] = corners
    for (const part of [this.brand, this.look]) Object.assign(part.style, { left: `${left}px`, top: `${top}px`, width: `${right - left}px`, height: `${bottom - top}px` })
    Object.assign(this.team.get('board').label.style, { left: `${board.x}px`, top: `${board.y}px`, fontSize: `${board.font}px` })
    Object.assign(this.sheet.style, { left: `${file.left}px`, top: `${file.top}px`, width: `${file.width}px`, height: `${file.height}px` })
    for (const page of this.pages) this.fit(page)
    if (this.hall) {
      this.hall.resize(width, height, sharp, layout)
      if (mode && mode !== layout.mode) this.paint()          // 横竖换了，屏上徽和字的大小也换
    } else {
      const [x0, y0, x1, y1] = FRAMES[layout.mode]
      if (!this.still.src.includes(`${layout.mode}-still`)) this.still.src = picture(`${layout.mode}-still`)
      Object.assign(this.still.style, { left: `${(x0 - layout.view[0]) * u}px`, top: `${(y0 - layout.view[1]) * u}px`, width: `${(x1 - x0) * u}px`, height: `${(y1 - y0) * u}px` })
    }
    this.lamps = this.lampsBefore = this.lampsFor = undefined
    if (this.person) {
      for (const { tie, shape } of this.pathsOf(this.person)) Object.assign(tie, shape)
      const [x, y] = layout.design.seats[this.person]
      this.aim[0].set(x)
      this.aim[1].set(y + 10)
    }
    this.apply()
    this.prepare()
  }

  destroy() {
    this.gone = true
    cancelAnimationFrame(this.frame)
    this.rest()
    clearTimeout(this.idle)
    clearTimeout(this.aiming)
    document.removeEventListener('visibilitychange', this.seen)
    this.hall?.destroy()
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  foot(name, chosen = false) {
    const { seats, r, font } = this.layout
    return footprint(seats[name], name, r, font, chosen)
  }

  faceBox(name) {
    const { ball: [x, y, r], text } = this.foot(name)
    return [Math.min(x - r * .866, text[0]), y - r, Math.max(x + r * .866, text[2]), text[3]]
  }

  /** 从这个人看过去，每条线怎么绕、露哪一截。窗口不变就只算一次 */
  pathsOf(name) {
    if (this.paths.has(name)) return this.paths.get(name)
    const ties = this.tiesOf(name).map(tie => ({ tie, other: tie.a === name ? tie.b : tie.a, strong: tie.strength === 1 }))
    const near = new Set(ties.map(item => item.other))
    const seen = [...this.face].filter(([other, face]) => other !== name && (face.resident || near.has(other))).map(([other]) => other)
    const list = wind(name, ties, seen, this.layout)
    this.paths.set(name, list)
    return list
  }

  /** 趁空把每个人的线都绕好，点的时候不用等 */
  prepare() {
    clearTimeout(this.idle)
    const names = [...this.face.keys()]
    const next = () => {
      const name = names.find(n => !this.paths.has(n))
      if (!name) return
      if (!this.frame) this.pathsOf(name)
      this.idle = setTimeout(next, this.frame ? 120 : 12)
    }
    this.idle = setTimeout(next, 200)
  }

  // ---------- 指到线 ----------

  listen() {
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, wait) => {
      clearTimeout(this.aiming)
      const tie = tieAt(target)
      this.aiming = setTimeout(() => this.point(tie), wait ?? (tie ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, 0))
    this.ties.addEventListener('click', event => aim(event.target, 0))          // 触屏没有悬停，点一下出字
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie) {
    const hot = tie && !this.file && tie.drawn.target === 1 ? tie : null
    if (hot === this.hot) return
    this.hot = hot
    this.ties.classList.toggle('aimed', Boolean(hot))
    for (const each of this.tie) each.button.classList.toggle('hot', each === hot)
    if (!hot) return this.say.classList.remove('shown')
    this.say.firstChild.textContent = `${hot.a}和${hot.b}`
    this.say.lastChild.textContent = hot.summary
    // 固定在下面那条带子里，居中；窄窗口里让开退回的按钮
    const [width] = this.size
    const buttons = this.nav.offsetLeft + this.nav.offsetWidth + 16
    const least = Math.max(buttons, 0)
    this.say.style.left = `${Math.round(Math.min(width - this.say.offsetWidth - 12, Math.max(least, (width - this.say.offsetWidth) / 2)))}px`
    this.say.classList.add('shown')
  }

  // ---------- 吊屏 ----------

  get page() {
    return this.pages.at(-1)
  }

  /** 换成这个人的一页。turning：吊屏本来就亮着，新的从右边走进来，旧的绕过转角走出去 */
  fill(turning) {
    if (this.page?.person === this.person) return this.page.x.to(0)
    const me = this.people.get(this.person)
    const row = (person, tie, href, nation) => make('li', {}, make(href ? 'a' : 'div', { ...(href ? { href } : {}), className: `row${tie.strength === 1 ? ' strong' : ''}`, draggable: false },
      this.hex(person), make('b', { textContent: nation === undefined ? nameOf(person.name) : person.name }), make('span', { textContent: tie.summary }), make('i', { textContent: nation ?? '' }), arrow()))
    const inside = this.tiesOf(me.name).map(tie => {
      const other = this.people.get(tie.a === me.name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === me.name).map(tie =>
      row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    // 大字是刚才点的那个名字，真名在后面小一号
    const name = make('h2', { tabIndex: -1, textContent: nameOf(me.name) })
    const side = make('div', { className: 'who' }, this.hex(me), make('div', { className: 'team', textContent: this.teams[me.section] }), name, ...(me.full === nameOf(me.name) ? [] : [make('div', { className: 'full', textContent: me.full })]), make('p', { textContent: me.why }), )
    const list = make('div', { className: 'list', tabIndex: -1 },
      make('div', { className: 'column' }, make('h3', { textContent: '五家的人' }), make('ul', {}, ...inside)),
      ...(beyond.length ? [make('div', { className: 'column beyond' }, make('h3', { textContent: '五家以外的人' }), make('ul', {}, ...beyond))] : []))
    const page = { person: me.name, side, list, x: new Spring(turning ? 1 : 0, 9.5), rows: Math.max(inside.length, beyond.length), beyond: beyond.length > 0 }
    for (const old of this.pages) {
      old.x.to(-1)
      old.side.inert = old.list.inert = true
    }
    if (!turning) this.pages.splice(0).forEach(old => { old.side.remove(); old.list.remove() })
    page.x.to(0)
    this.pages.push(page)
    this.left.prepend(side)                                                     // 新的放前面：找“现在这一页”总是第一个
    this.right.prepend(list)
    list.addEventListener('scroll', () => this.edgesOf(page), { passive: true })
    list.addEventListener('focusin', event => event.target.scrollIntoView?.({ block: 'nearest' }))
    this.fit(page)
  }

  /** 字按行数变大，把屏铺满，像真的比分牌 */
  fit(page) {
    if (!this.layout) return
    const { u, tall, narrow, file } = this.layout
    const single = tall || narrow          // 两列放不下：接成一列，往下滚
    const { rows, list } = page
    const kind = single ? 'plain' : rows <= 4 ? 'huge' : rows <= 8 ? 'large' : 'plain'
    const least = Math.max(u, .86)
    const room = file.height - 58 * u
    const tallness = kind === 'huge' ? Math.min(170 * least, room / rows) : kind === 'large' ? Math.min(94 * least, room / rows) : single ? Math.max(30, 35 * least) : Math.max(29 * least, Math.min(46 * least, room / rows))
    const font = Math.max(12, (rows > 13 || single ? 14 : 15) * u)
    list.className = `list ${kind}`
    for (const [name, value] of Object.entries({ '--row': tallness, '--text': font, '--column': single ? 0 : rows <= 8 ? 430 * u : font * 30.2 })) list.style.setProperty(name, `${value}px`)
    if (page !== this.page) return
    this.heads[1].hidden = !page.beyond
    this.heads[1].style.left = `calc(${list.style.getPropertyValue('--column')} + ${26 * u}px)`
    this.edgesOf(page)
  }

  /** 上面、下面还有没有内容：有才淡出、出箭头 */
  edgesOf({ list }) {
    if (this.page?.list !== list) return
    const { dataset } = this.right.parentElement
    const [above, below] = [list.scrollTop > 2, list.scrollTop + list.clientHeight < list.scrollHeight - 2]
    for (const [name, on] of [['above', above], ['below', below]]) {
      if (on) dataset[name] = list.dataset[name] = ''
      else { delete dataset[name]; delete list.dataset[name] }
    }
  }

  /** 走出去的页拆掉；吊屏全灭了，内容也清掉 */
  trim() {
    const gone = this.pages.filter(page => (page !== this.page && page.x.still) || (!this.file && this.filed.value === 0))
    for (const page of gone) { page.side.remove(); page.list.remove() }
    if (gone.length) this.pages = this.pages.filter(page => !gone.includes(page))
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.dim, this.swapped, ...this.aim, ...[...this.team.values()].flatMap(team => [team.light, team.far]), ...[...this.face.values()].flatMap(face => [face.pale, face.big, face.show, face.lamp]), ...this.tie.map(tie => tie.drawn), ...this.pages.map(page => page.x)]
  }

  wake() {
    this.rest()
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    if (!this.reducedMotion.matches) this.time += seconds
    // 图齐了才开灯：直接打开、刷新的时候，不对着一片黑把开场演完
    const waiting = Boolean(this.hall && !this.hall.loaded && this.open.target && performance.now() - this.asked < PATIENCE)
    let busy = waiting
    for (const tie of this.tie) if (tie.wait > 0 && tie.drawn.target && !tie.drawn.value) { tie.wait -= seconds; busy = true }
    for (const part of [this.open, this.filed, ...this.springs]) {
      if (part.still || (waiting && part === this.open)) continue
      const tie = part instanceof Run && this.tie.find(each => each.drawn === part)
      if (tie && tie.wait > 0 && tie.drawn.target) continue
      busy = part.step(seconds) || busy
    }
    this.trim()
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
    else this.stir()
  }

  /** 停稳以后，观众、手机光、灯带、烟和彩纸接着动；推到吊屏跟前看字的时候停下 */
  stir() {
    if (this.breath || this.frame || this.gone || document.hidden || this.reducedMotion.matches || !this.hall?.loaded || !this.open.value || this.filed.value === 1) return
    let last = 0
    const beat = now => {
      this.breath = requestAnimationFrame(beat)
      if (last && now - last < IDLE - 3) return
      this.time += last ? Math.min(.1, (now - last) / 1000) : 0
      last = now
      this.applyHall()
    }
    this.breath = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.breath)
    this.breath = 0
  }

  apply() {
    if (!this.layout) return
    const { layout } = this
    const now = this.open.value * OPENING
    const filed = this.filed.value * OPENS
    const zoom = glide(filed / (OPENS * .82))
    this.applyHall()

    // 人和线跟着镜头一起放大，很快淡掉
    const hush = 1 - smooth(0, .24, filed)
    const [scale, x, y] = this.camera(zoom)
    const moved = zoom ? `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${scale.toFixed(4)})` : 'none'
    for (const part of [this.faces, this.ties]) {
      part.style.transform = moved
      part.style.opacity = hush
      part.style.visibility = hush ? 'visible' : 'hidden'
    }
    const { label } = this.team.get('board')
    label.style.opacity = smooth(.62, .85, now) * hush * mix(1, mix(.5, .85, 1 - this.team.get('board').far.value), this.dim.value)
    label.style.visibility = hush ? 'visible' : 'hidden'

    for (const [name, face] of this.face) {
      const shown = face.show.value
      if (!face.show.target && shown < .01) { face.link.hidden = true; continue }
      const [px, py] = layout.seats[name]
      const at = .80 + face.index * .012
      const came = smooth(at, at + .2, now)
      const rise = (1 - settle((now - at) / .32)) * 16 * layout.u
      const size = mix(1, BIG, face.big.value)
      face.link.style.transform = `translate(${px.toFixed(2)}px, ${(py + rise).toFixed(2)}px)`
      face.picture.style.transform = `scale(${(size * mix(.9, 1, shown)).toFixed(4)})`
      face.label.style.transform = `translate(-50%, ${(layout.r * size + face.big.value * 2).toFixed(2)}px)`
      face.link.style.opacity = came * shown * mix(1, .2, face.pale.value)
    }
    for (const tie of this.tie) {
      if (tie.button.hidden) continue
      if (tie.drawn.still && !tie.drawn.target) { tie.button.hidden = true; continue }
      if (!tie.curve) continue
      const d = piece(tie.curve, tie.from, mix(tie.from, tie.to, settle(tie.drawn.value)))
      if (d === tie.d) continue
      tie.d = d
      for (const path of tie.strokes) path.setAttribute('d', d)
    }
    this.nav.style.opacity = smooth(.9, 1.2, now)
    this.nav.style.transform = zoom && !layout.tall ? `translateX(${(smooth(.25, .75, filed) * (layout.file.left + 22 * layout.u - 40 * Math.max(.8, layout.u))).toFixed(1)}px)` : 'none'          // 推近以后挪进屏里，不压在吊屏的灯条上
    this.applyBoard(filed, zoom)
  }

  /** 镜头推到几成时，窗口里原来那一层该放大多少、挪多少。from 是这一层在哪个镜头下摆好的 */
  camera(zoom, from = this.layout.view) {
    const { u, view, end, close } = this.layout
    const now = Hall.prototype.window.call({ view, end }, zoom)
    const scale = from[2] / now[2]
    return [scale, (from[0] - now[0]) * u * view[2] / now[2], (from[1] - now[1]) * u * view[2] / now[2], close]
  }

  /** 追光用哪三架灯：挑他这一侧的，光不从吊屏前面过 */
  lampsOf(x) {
    const { mode, view } = this.layout
    const middle = view[0] + view[2] / 2
    const cost = lamp => Math.abs(lamp[0] - x) + ((lamp[0] - middle) * (x - middle) < 0 ? 600 : 0) + (Math.abs(lamp[0] - x) < 60 ? 300 : 0)
    return [...SPOTS[mode].lamps].filter(([at]) => Math.abs(at - middle) > 120).sort((a, b) => cost(a) - cost(b)).slice(0, 3)
  }

  /** 赛馆：灯、屏、追光、光柱 */
  applyHall() {
    const { layout, hall, person } = this
    if (!layout) return
    const now = this.open.value * OPENING
    const filed = this.filed.value * OPENS
    const zoom = glide(filed / (OPENS * .82))
    const dim = this.dim.value
    const seen = smooth(0, .10, now)
    if (!hall) {
      this.still.style.opacity = seen
      this.veil.style.opacity = mix(dim * .62, .93, zoom)
      return
    }
    if (!hall.loaded) return
    const { design } = layout
    const pools = []
    for (const [name, { lamp, show }] of this.face) if (lamp.value > .01) {
      const [x, y] = design.seats[name]
      pools.push([x, y + 8, lamp.value > .6 ? mix(56, 112, (lamp.value - .6) / .4) : 56, lamp.value * show.value])
    }
    pools.sort((a, b) => b[3] - a[3])
    const houses = Object.fromEntries([...this.team].map(([key, { light, far }]) => [key, mix(mix(.62, .07, far.value), 1, light.value)]))
    const [ax, ay] = this.aim.map(spring => spring.value)
    if (person && this.lampsFor !== person) Object.assign(this, { lampsFor: person, lampsBefore: this.lamps ?? [], lamps: this.lampsOf(design.seats[person][0]) })
    const turned = this.swapped.value          // 换人：旧的三道渐灭，新的三道渐亮，都跟着光斑走
    const chase = [[this.lampsBefore ?? [], 1 - turned], [this.lamps ?? [], this.lampsBefore?.length ? turned : 1]].flatMap(([lamps, share]) => lamps.map(([x, y], i) => [x, y, ax, ay, layout.tall ? 58 : 74, share * dim * [.50, .40, .30][i] * (1 - zoom)])).filter(beam => beam[5] > .002)
    hall.draw({
      clock: now, seen, bright: 1 - dim, dark: mix(.8, 1.15, dim), time: this.time, stir: this.reducedMotion.matches ? 0 : 1,
      zoom, file: smooth(.42, .72, filed), swapped: this.swapped.value, houses, pools, chase,
      papers: this.reducedMotion.matches ? 0 : smooth(.95, 1.4, now) * mix(1, .35, dim) * (1 - zoom),
    })
  }

  /** 吊屏上的字和屏一起放大；屏暗下去以后从上往下露出来 */
  applyBoard(filed, zoom) {
    const { sheet, reveal, layout } = this
    const still = this.reducedMotion.matches
    sheet.style.visibility = this.file || filed > 0 ? 'visible' : 'hidden'          // 一打开就算露着，焦点才给得到名字
    if (!filed) return
    const [scale, x, y] = this.camera(zoom, layout.end)
    const { left, top } = layout.file
    sheet.style.transform = zoom < 1 ? `translate(${(x + left * (scale - 1)).toFixed(2)}px, ${(y + top * (scale - 1)).toFixed(2)}px) scale(${scale.toFixed(5)})` : 'none'
    const open = still ? 1 : smooth(.52, OPENS, filed)
    const window = reveal.parentElement
    window.style.transform = open < 1 ? `translateY(${(open - 1) * 100}%)` : 'none'
    reveal.style.transform = open < 1 ? `translateY(${(1 - open) * 100}%)` : 'none'
    for (const { side, list, x: at } of this.pages) for (const part of [side, list]) part.style.transform = at.value ? `translateX(${(at.value * 100).toFixed(3)}%)` : 'none'
  }
}
