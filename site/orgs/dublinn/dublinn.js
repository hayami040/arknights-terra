// 深池和塔拉：还火那一夜的红龙广场。烧着紫火的龙骨架在中间，十六个人围着；点谁，就换成谁的火来照，火走到了，那个人才亮。
// 广场的光在 scene.js，谁站在哪在 spots.js。外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js。

import { placeCaption } from '../../js/caption.js'
import { mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, pointOn, route } from '../../js/wires.js'
import { MARK, MARK_VIEW } from './mark.js'
import { Scene } from './scene.js'
import { TALL, TALL_SCENE, WIDE } from './spots.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const IDLE_FRAME = 32                  // 停稳以后只有火在烧，视频一秒 24 格，画三十来遍就够
const UNIT = 74                        // 六边形多宽，spots.js 里的 1
const LEAST = 69                       // 有头像的人，小窗口里也不小于这么宽（像素）
const HEART = [745, 350]               // 骨架的胸口：光从这里亮起来
const OPENING = 1.8
const FILING = 1.1
const SHORTEST = 420                   // 行再少，一张纸也有这么长
const HUES = { pool: '#8c74e0', tara: '#f0ba56' }
const CORES = { pool: '#cec5f2', tara: '#fdf3d6' }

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
const arrow = (d, size = 16, name = 'arrow') => draw('svg', { viewBox: '0 0 16 16', width: size, height: size, class: name, 'aria-hidden': 'true' }, draw('path', { d }))
const back = () => arrow('M10 3 5 8l5 5')
const onward = (size = 14) => arrow('M6 3l5 5-5 5', size)
const emblem = name => draw('svg', { viewBox: MARK_VIEW, class: `mark ${name}`, 'aria-hidden': 'true' }, draw('path', { d: MARK, 'fill-rule': 'evenodd' }))
/** 编织纹：字幕条右端和纸角都有一小段 */
const plait = (across, down) => {
  const step = 12
  let d = ''
  for (let i = -down; i < across; i += 1) {
    for (const lean of [1, -1]) {
      const x = lean > 0 ? i * step : (i + down) * step
      const from = Math.max(0, lean > 0 ? -x : x - across * step)
      const to = Math.min(down * step, lean > 0 ? across * step - x : x)
      if (to > from) d += `M${x + lean * from} ${from}L${x + lean * to} ${to}`
    }
  }
  return draw('svg', { viewBox: `-1 -1 ${across * step + 2} ${down * step + 2}`, class: 'plait', 'aria-hidden': 'true' }, draw('path', { d }))
}

const BIOS = await loadBios('dublinn')      // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new View(options)

class View {
  /** root 空容器；data 是 site/data/orgs/dublinn.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.owed = false                  // 还欠着一次焦点
    this.written = null                // 纸上现在写的是谁
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.idle = 0                      // 停稳以后火苗自己烧的那一圈
    this.lastTime = 0
    this.clock = 0
    this.open = new Run(0, OPENING, .6)
    this.alive = new Spring(1, 26)     // 离开时火一下灭掉
    this.filed = new Run(0, FILING, .7)
    this.turn = new Run(1, .8)         // 档案里换人：前三成旧纸落下去，后七成新纸抽起来
    this.glow = new Spring(1, 22)      // 骨架的火照出来的光
    this.burn = new Spring(1, 22)
    this.night = new Spring(1, 14)
    this.mine = { who: null, on: new Spring(0, 19) }          // 选中的人的火；theirs 是上一个，正在灭
    this.theirs = { who: null, on: new Spring(0, 19) }
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    this.canvas = make('canvas', { className: 'scene' })
    this.plain = make('div', { className: 'plain', hidden: true })
    root.append(
      this.canvas, this.plain,
      this.sides = make('div', { className: 'sides', ariaHidden: 'true' }, ...Object.entries(data.sections).map(([key, { name }]) => make('b', { className: key, textContent: name }))),
      this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span'), plait(3, 3)),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, emblem('white'), data.city),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.scene = new Scene(this.canvas, this.plain, () => this.wake())
    this.putBack = make('a', { className: 'leave' }, back(), '收起档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.face = new Map(data.people.map(person => {
      const pools = ['pool', 'tara'].map(hue => make('i', { className: `pool ${hue}` }))
      const link = make('a', { className: `face${person.head ? ' head' : ''}`, draggable: false }, make('span', { className: 'fire', ariaHidden: 'true' }, ...pools), this.hex(person, false),
        make('span', { className: 'name' }, person.name, make('em', { ariaHidden: 'true' }, '档案', onward())))
      this.faces.append(link)
      const marks = ['pool', 'tara'].map(hue => link.querySelector(`.hex .${hue}`))
      const own = person.section === 'pool' ? 0 : 1
      return [person.name, { person, link, pools, marks, own, name: link.querySelector('.name'), seen: new Spring(1, 20), heat: [new Spring(own ? 0 : 1, 26), new Spring(own ? 1 : 0, 26)] }]
    }))
    this.tie = data.ties.map(tie => {
      const strong = tie.strength === 1
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [halo, core, vein, hit, spark] = [draw('path', { class: 'halo' }), draw('path', { class: 'core' }), draw('path', { class: 'vein' }), draw('path', { class: 'hit' }), draw('circle', { class: 'spark', r: strong ? 6 : 4 })]
      button.append(draw('svg', { 'aria-hidden': 'true' }, halo, core, vein, spark, hit))
      this.ties.append(button)
      return { ...tie, strong, button, halo, core, vein, hit, spark, fromA: new Run(0, .4, .14), fromB: new Run(0, .4, .14), waitA: 0, waitB: 0, hits: 0 }
    })
    this.buildFile()
    this.listen()
  }

  /** 六边形头像；没有官方头像的用官方徽记：深池和塔拉是同一枚，颜色跟着火 */
  hex(person, plain = true) {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (person && !person.face && !person.section) return picture.append(draw('path', { d: outer, class: 'blank' })), picture
    const id = `dub-${Math.random().toString(36).slice(2, 9)}`
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'ground' }))
    if (person.face) picture.append(draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    else picture.append(...(plain ? [person.section] : ['cold', 'pool', 'tara']).map(hue => draw('svg', { viewBox: MARK_VIEW, x: 17, y: 22, width: 66, height: 66, class: `sign ${hue}` }, draw('path', { d: MARK, 'fill-rule': 'evenodd' }))))
    picture.append(draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }), draw('path', { d: outer, class: 'focus' }))
    return picture
  }

  buildFile() {
    const scroller = (...inside) => {
      const list = make('div', { className: 'list', tabIndex: -1 }, ...inside)
      const more = side => {
        const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, arrow(side === 'down' ? 'M3 6l5 5 5-5' : 'M3 10l5-5 5 5'))
        button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
        return button
      }
      list.addEventListener('scroll', () => this.markScroll(), { passive: true })
      return [list, make('div', { className: 'scroll' }, list, more('up'), more('down'))]
    }
    this.intro = make('div', { className: 'intro' })                       // 基础档案和介绍
    this.inside = make('ul')
    this.beyondTitle = make('h3', { textContent: `${Object.values(this.data.sections).map(section => section.name).join('和')}以外` })
    this.beyond = make('ul', { className: 'beyond' })
    ;[this.list, this.listBox] = scroller(this.intro, this.inside)
    ;[this.listTwo, this.listTwoBox] = scroller()
    this.who = make('div', { className: 'who' })
    const paper = (n, ...inside) => {
      const lit = make('div', { className: 'lit' }, make('i', { className: 'skin' }), ...inside)
      return { box: make('section', { className: `paper n${n}` }, make('i', { className: 'skin dim' }), lit), lit }
    }
    this.papers = [paper(3), paper(2, make('div', { className: 'text' }, this.listTwoBox)), paper(1, make('div', { className: 'text' }, this.who, this.listBox, plait(2, 9)))]
    this.portrait = make('div', { className: 'portrait', ariaHidden: 'true' })
    this.sheet.append(this.portrait, ...[...this.papers].reverse().map(p => p.box))          // 键盘先走上面那张；谁压着谁由 z-index 定
  }

  markScroll() {
    if (this.read) Object.assign(this.read, { top: this.list.scrollTop, side: this.listTwo.scrollTop })
    for (const list of [this.list, this.listTwo]) {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    const changed = before.person !== this.person
    const still = instant || this.reducedMotion.matches
    if (this.file) {
      if (still || this.filed.value === 0 || this.written === this.person) this.fill(before.file && this.filed.value > 0)
      else {
        const { value } = this.turn                      // 纸已经在外面：先落下去，换了字再起来。半路上又换人，从现在的高低接着
        if (value >= .3) this.turn.set(.3 * (1 - (value - .3) / .7))
        this.turn.to(1)
      }
    }
    this.filed.to(this.file ? 1 : 0)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    if (changed) this.pass()
    this.glow.to(this.person ? .17 : 1)
    this.burn.to(this.person ? 0 : 1)
    this.night.to(this.file ? .34 : this.person ? .8 : 1)
    this.mine.on.to(this.person && !this.file ? 1 : 0)
    const hue = this.person ? (this.people.get(this.person).section === 'pool' ? 0 : 1) : null
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      face.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开档案
      face.link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      face.link.classList.toggle('chosen', chosen)
      face.waiting = Boolean(this.person && !chosen && near.has(name))      // 火还没走到
      face.hue = hue
      face.seen.to(!this.person || chosen ? 1 : near.has(name) ? .5 : .26)
      face.heat.forEach((heat, i) => heat.to(!this.person ? (i === face.own ? 1 : 0) : chosen && i === hue ? 1.15 : 0))
    }
    if (this.person) this.routeTies()
    const longest = Math.max(1, ...mine.map(tie => tie.length ?? 1))
    const swap = changed && before.person && this.person
    for (const tie of this.tie) {
      const on = !this.file && mine.includes(tie)
      for (const [end, other] of [['A', 'a'], ['B', 'b']]) {
        const run = tie[`from${end}`]
        const lead = on && tie[other] === this.person
        if (lead && run.target !== 1) {
          run.there = (swap ? .18 : .2) + .22 * (tie.length ?? 1) / longest          // 只有一条规则：近的先到
          tie[`wait${end}`] = swap ? .1 : .06
        }
        run.to(lead ? 1 : 0)
      }
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.root.classList.toggle('picked', Boolean(this.person))
    this.faces.inert = this.file
    this.sheet.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (still) this.settleAll()
    this.apply()
    this.wake()
    if (changed || before.file !== this.file) this.focus()
  }

  /** 火从上一个人交给这一个：两层光此消彼长。又点回上一个时，把两层对调，亮度接着用 */
  pass() {
    const next = this.person && this.face.get(this.person).person
    if (this.theirs.who === next || !this.mine.on.value) [this.mine, this.theirs] = [this.theirs, this.mine]
    else if (this.mine.who !== next) {
      const spare = this.theirs
      this.theirs = this.mine
      this.mine = spare
      this.mine.on.set(0)
    }
    if (next) this.mine.who = next
    this.theirs.on.to(0)
  }

  settleAll() {
    for (const tie of this.tie) for (const end of ['A', 'B']) { tie[`wait${end}`] = 0; tie[`from${end}`].set(tie[`from${end}`].target) }
    this.arrive()
    for (const spring of this.springs) spring.set(spring.target)
    this.filed.set(this.filed.target)
    this.turn.set(1)
  }

  enter(instant = false) {
    this.open.to(1)
    this.alive.to(1)
    if (instant || this.reducedMotion.matches) { this.open.set(1); this.alive.set(1) }
    this.apply()
    this.wake()
  }

  exit() {
    this.open.to(0)
    this.alive.to(0)
    this.point(null)
    this.wake()
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他，什么都没选落在标题上 */
  focus() {
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    target?.focus({ preventScroll: true })
    this.owed = Boolean(this.file && target && document.activeElement !== target)          // 纸还是暗的，字还看不见，浏览器不给焦点：等光扫到再给
  }

  resize(width, height, sharp = 1) {
    this.size = [width, height]
    const tall = this.tall = width / height < 1.1
    const [w, h] = tall ? [820, 1180] : [1440, 900]
    const u = this.u = Math.min(width / w, height / h)
    const [ox, oy] = [(width - w * u) / 2, (height - h * u) / 2]
    const spots = tall ? TALL : WIDE
    const type = this.type = Math.max(14, 15 * u)
    const { scale, x, y } = tall ? TALL_SCENE : { scale: 1, x: 0, y: 0 }
    const view = [ox + x * u, oy + y * u, u * scale]
    this.view = view
    this.root.classList.toggle('tall', tall)
    this.root.style.setProperty('--u', u)
    this.root.style.setProperty('--type', `${type}px`)
    for (const [name, face] of this.face) {
      const [sx, sy, size] = spots[name] ?? [w / 2, h / 2, 1]
      const across = Math.max(size * UNIT * u, face.person.face ? LEAST : 0)
      Object.assign(face, { x: ox + sx * u, y: oy + sy * u, across })
      face.far = Math.hypot((face.x - view[0]) / view[2] - HEART[0], ((face.y - view[1]) / view[2] - HEART[1]) * 1.2)
      face.person.spot = [(face.x - view[0]) / view[2], (face.y + across * .62 - view[1]) / view[2]]
      face.link.style.setProperty('--w', `${across}px`)
      face.link.style.left = `${face.x}px`
      face.link.style.top = `${face.y}px`
      face.title = face.person.head ? Math.max(16, 18 * u) : type
      face.label = this.measure(name, face.title)
    }
    this.farthest = Math.max(...[...this.face.values()].map(face => face.far))
    const [left, right] = tall ? [140, 118] : [262, 176]
    const sides = [...this.sides.children]
    Object.assign(sides[0].style, { left: `${ox + (tall ? 40 : 44) * u}px`, top: `${oy + left * u}px` })
    Object.assign(sides[1].style, { right: `${ox + 36 * u}px`, top: `${oy + right * u}px` })
    this.scene.resize(width, height, sharp, view, tall)
    this.placeFile()
    this.routed = false
    if (this.person) this.routeTies()
    this.prepare()
    if (this.written) this.fill(true)
    this.apply()
    this.wake()
  }

  measure(text, size) {
    const pen = View.pen ??= document.createElement('canvas').getContext('2d')
    pen.font = `600 ${size}px "Songti SC", serif`
    return pen.measureText(text).width
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    cancelAnimationFrame(this.idle)
    clearTimeout(this.later)
    this.frame = this.idle = 0
    this.gone = true
    this.scene.destroy()
  }

  /** 趁空把线都绕好、把每个人的火光都取来 */
  prepare() {
    clearTimeout(this.later)
    this.later = setTimeout(() => {
      this.routeTies()
      this.scene.prepare([...this.face.keys()])
    }, 60)
  }

  // ---------- 线 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  hexBox({ x, y, across }) {
    return [x - across / 2, y - across * .577, x + across / 2, y + across * .577]
  }

  nameBox({ x, y, across, title, label }) {
    return [x - label / 2, y + across * .577 + 2, x + label / 2, y + across * .577 + 6 + title * 1.3]
  }

  faceBox(name) {
    const face = this.face.get(name)
    const [a, b] = [this.hexBox(face), this.nameBox(face)]
    return [Math.min(a[0], b[0]), a[1], Math.max(a[2], b[2]), b[3]]
  }

  /** 每条线的弧只跟窗口有关，和选中谁无关：绕开所有人的头像和名字，两头自己的名字也算 */
  routeTies() {
    if (this.routed || !this.size) return
    this.routed = true
    const [width, height] = this.size
    for (const tie of this.tie) {
      const [a, b] = [this.face.get(tie.a), this.face.get(tie.b)]
      const blocks = [...this.face.values()].flatMap(face => [
        ...(face === a || face === b ? [] : [{ box: [face.x, face.y, face.across * .56], cost: 3 }]),
        { box: this.nameBox(face), cost: 2 },
      ])
      const round = face => [face.x, face.y, face.across * .5]
      const { curve, hits } = route([a.x, a.y], [b.x, b.y], { blocks, view: [16, 16, width - 16, height - 16], ends: [round(a), round(b)] })
      const [from, to] = [edgeOf(curve, round(a), 'from'), edgeOf(curve, round(b), 'to')]
      const points = Array.from({ length: 41 }, (_, i) => pointOn(curve, mix(from, to, i / 40)))
      const length = points.reduce((sum, p, i) => sum + (i ? Math.hypot(p[0] - points[i - 1][0], p[1] - points[i - 1][1]) : 0), 0)
      Object.assign(tie, { curve, hits, from, to, points, length })
    }
  }

  /** 一缕火：从出发的人那头粗，到对方那头细；边缘略微不齐。t0～t1 是看得见的一截，lean 是哪一头粗 */
  flameOf(tie, t0, t1, width, lean, seed) {
    const n = Math.max(3, Math.round((t1 - t0) * tie.length / 13))
    const [up, down] = [[], []]
    for (let i = 0; i <= n; i += 1) {
      const t = mix(t0, t1, i / n)
      const [x, y] = pointOn(tie.curve, mix(tie.from, tie.to, t))
      const [ax, ay] = pointOn(tie.curve, mix(tie.from, tie.to, t - .004))
      const [bx, by] = pointOn(tie.curve, mix(tie.from, tie.to, t + .004))
      const long = Math.hypot(bx - ax, by - ay) || 1
      const [nx, ny] = [(ay - by) / long, (bx - ax) / long]
      const w = width * mix(1.35, .72, lean > 0 ? t : 1 - t) / 2
      const k = Math.round(t * tie.length / 13)
      const rough = s => w * (1 + .30 * Math.sin(k * 2.7 + s + seed) * Math.sin(k * 1.13 + s * 2.1))
      up.push(`${(x + nx * rough(0)).toFixed(1)} ${(y + ny * rough(0)).toFixed(1)}`)
      down.push(`${(x - nx * rough(2)).toFixed(1)} ${(y - ny * rough(2)).toFixed(1)}`)
    }
    return `M${up.join('L')}L${down.reverse().join('L')}Z`
  }

  // ---------- 指到线 ----------

  listen() {
    let timer = 0
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target)
    const aim = (target, point, wait) => {
      clearTimeout(timer)
      timer = setTimeout(() => this.point(tieAt(target), point), wait ?? (tieAt(target) ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))          // 触屏没有悬停，点一下出字
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    const other = [...this.face].find(([, { link }]) => link.contains(target))?.[0]
    return this.person && !this.file && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) : null
  }

  point(tie, near) {
    const on = tie && Math.max(tie.fromA.target, tie.fromB.target) === 1
    for (const other of this.tie) other.button.classList.toggle('back', Boolean(on && other !== tie))
    if (!on) return this.say.classList.remove('shown')
    const { say } = this
    const [title, text] = say.children
    title.textContent = `${tie.a}和${tie.b}`
    text.textContent = tie.summary
    const boxes = [...this.face.values()].flatMap(face => [this.hexBox(face), this.nameBox(face)])
    const avoid = [...boxes.map(box => ({ box, cost: 8 })), ...[this.brand, this.nav].map(e => ({ box: [e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight], cost: 5 }))]
    const { left, top } = placeCaption({ points: tie.points.slice(2, -2), avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size, gaps: [10, 24, 44, 72, 108, 160, 220] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 档案 ----------

  /** 纸有多大。字不跟着窗口缩，只有很大的窗口才放大 */
  placeFile() {
    const [width, height] = this.size
    const large = width >= 1800 && height >= 1000
    const { tall } = this
    const small = !tall && (width < 1360 || height < 820)
    const page = this.page = { text: large ? 18 : 15, read: large ? 18 : 16, row: large ? 62 : 53, pad: large ? 48 : tall ? (width < 560 ? 24 : 40) : small ? 32 : 36, edge: tall || !small ? 44 : 32 }
    if (tall && width < 560) Object.assign(page, { front: [12, 192, width - 24], hex: [62, 134, 84] })          // 手机上纸占满宽，头像缩小，不被纸压住
    else if (tall) Object.assign(page, { front: [width * .073, Math.min(250, height * .212), width * .854], hex: [width * .073 + 66, 158, 132] })
    else {
      const left = Math.min(440, Math.max(238, width * .23))
      const right = width - (large ? 64 : 40)
      const front = (right - left + 34) * (small ? .53 : .56)          // 前一张写介绍，一行放得下三十来个字；小窗口里给关系多留一点，一句话不折行
      page.front = [left, 0, front]
      page.behind = [left + front - 34, 0, right - left - front + 34]
      const hex = Math.min(220, Math.max(132, width * .118))
      page.hex = [large ? 220 : (left - 8) / 2 + (small ? 4 : 8), height * .47, hex]
    }
    const { style } = this.sheet
    style.setProperty('--text', `${page.text}px`)
    style.setProperty('--read', `${page.read}px`)
    style.setProperty('--row', `${page.row}px`)
    style.setProperty('--pad', `${page.pad}px`)
  }

  /** same：还是刚才开着的那个人（改窗口大小、半路又点回来），接着读，不回到开头 */
  fill(same = false) {
    const me = this.people.get(this.person ?? this.written)
    const bio = BIOS[me.name]
    const { tall } = this
    const read = readingOf('dublinn', me.name, same && this.written === me.name)
    this.read = null                                                       // 正在换字，滚动条自己跳的不算读到的地方
    this.written = me.name
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), onward(16)))
    const inside = this.tiesOf(me.name).map(tie => {
      const other = this.people.get(tie.a === me.name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const outside = this.data.outside.filter(tie => tie.a === me.name).map(tie => row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    this.who.replaceChildren(make('h2', { tabIndex: -1, ariaLabel: me.full }, me.name, ...(me.full === me.name ? [] : [make('small', { textContent: me.full })])), make('p', { textContent: me.why }))
    const facts = factsOf(bio)
    this.intro.replaceChildren(...(facts ? [facts] : []), ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []))
    for (const title of this.intro.querySelectorAll('h3')) title.classList.toggle('named', title.textContent.startsWith('《'))
    Object.assign(this.list, { tabIndex: bio ? 0 : -1, role: bio ? 'region' : null, ariaLabel: bio ? `${me.full}的档案` : null })
    this.inside.replaceChildren(...inside)
    this.beyond.replaceChildren(...outside)
    this.portrait.replaceChildren(make('i', { className: `ember ${me.section}` }), this.hex(me))
    this.portrait.className = `portrait ${me.section}`
    // 有外面的人就写成两张：前一张是介绍，后一张是关系；没有的话关系接在介绍底下。竖窗总是一张
    this.two = !tall && outside.length > 0
    this.fold?.remove()
    this.fold = bio && foldRows({ rows: [...inside, ...outside], read, groups: [this.inside, this.beyond], arrow: onward(16), opened: () => this.lay() })
    for (const part of [this.beyondTitle, this.beyond]) part.remove()
    ;(this.two ? this.listTwo : this.list).append(this.inside, ...(outside.length ? [this.beyondTitle, this.beyond] : []), ...(this.fold ? [this.fold] : []))
    this.lay()
    this.list.scrollTop = read.top
    this.listTwo.scrollTop = read.side ?? 0
    this.read = read
    this.markScroll()
  }

  /** 纸多高跟着字走：先放到最矮量一遍，短的收矮，长的到顶就在纸里滚 */
  lay() {
    const { page, tall, two } = this
    const [width, height] = this.size
    const [third, second, first] = this.papers
    const kept = [this.list.scrollTop, this.listTwo.scrollTop]
    const need = (paper, w, list, above) => {
      Object.assign(paper.box.style, { width: `${w}px`, height: '0px' })
      return page.pad * 1.5 + above() + list.scrollHeight
    }
    const front = need(first, page.front[2], this.list, () => this.who.offsetHeight)
    const wish = Math.max(front, two ? need(second, page.behind[2], this.listTwo, () => 0) : 0)
    const room = tall ? height - page.front[1] - 148 : height - page.edge * 2
    const high = Math.min(room, Math.max(Math.min(SHORTEST, room), Math.ceil(wish)))
    const top = tall ? page.front[1] : (height - high) / 2
    const put = (paper, x, y, w, h, tilt) => {
      paper.rest = { x, y, w, h, tilt }
      Object.assign(paper.box.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px` })
      paper.box.style.setProperty('--tilt', `${tilt}deg`)
    }
    put(first, page.front[0], top, page.front[2], high, -.35)
    if (two) {
      put(second, page.behind[0], top + 10, page.behind[2], high - 4, .5)
      put(third, page.behind[0] + 10, top + 20, page.behind[2] - 4, high - 6, 1.1)
    } else {
      put(second, page.front[0] + 8, top + 8, page.front[2], high - 4, .8)
      put(third, page.front[0] + 14, top + 16, page.front[2] - 4, high - 6, 1.6)
    }
    second.box.classList.toggle('empty', !two)
    first.box.classList.toggle('tight', front > high - 24)                 // 字写满了，纸角的编织纹收窄；纸边窄的窗口里不放
    first.box.classList.toggle('narrow', page.pad < 36)
    ;[this.list.scrollTop, this.listTwo.scrollTop] = kept
    this.markScroll()
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.alive, this.glow, this.burn, this.night, this.mine.on, this.theirs.on, ...[...this.face.values()].flatMap(face => [face.seen, ...face.heat])]
  }

  wake() {
    if (this.gone) return
    cancelAnimationFrame(this.idle)
    this.idle = 0
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    this.clock += seconds
    let busy = false
    for (const tie of this.tie) {
      for (const end of ['A', 'B']) {
        const run = tie[`from${end}`]
        if (run.still) continue
        busy = true
        if (run.target === 1 && tie[`wait${end}`] > 0) tie[`wait${end}`] -= seconds
        else run.step(seconds)
      }
    }
    this.arrive()
    const before = this.turn.value
    busy = [this.open, this.filed, this.turn, ...this.springs].map(part => part.step(seconds)).some(Boolean) || busy
    if (before < .3 && this.turn.value >= .3 && this.person) {               // 旧纸落到底，换上新的字
      this.fill()
      if (this.file) this.owed = true
    }
    const fading = this.apply()
    this.lastTime = busy ? time : 0
    if (busy || fading) this.wake()
    else this.rest()
  }

  /** 火走到了，那个人才亮：亮的是选中的人的颜色 */
  arrive() {
    if (!this.person) return
    for (const tie of this.tiesOf(this.person)) {
      const lead = tie.a === this.person ? tie.fromA : tie.fromB
      const face = this.face.get(tie.a === this.person ? tie.b : tie.a)
      if (!face.waiting || this.file || lead.target !== 1 || lead.value < .97) continue
      face.waiting = false
      face.seen.to(1)
      face.heat[face.hue].to(1)
    }
  }

  /** 停稳以后只剩骨架上的火在烧。看不见、关了动态效果、火已经灭了时都不画 */
  rest() {
    if (this.reducedMotion.matches || this.gone || !this.scene.gl || !this.open.value) return
    let last = performance.now()
    const burn = time => {
      this.idle = requestAnimationFrame(burn)
      if (time - last < IDLE_FRAME) return
      this.clock += Math.min(.1, (time - last) / 1000)
      last = time
      if (this.night.value > .5) this.scene.draw(this.clock)
    }
    this.idle = requestAnimationFrame(burn)
  }

  apply() {
    if (!this.size) return false
    const t = this.open.value * OPENING
    const f = this.filed.value * FILING
    const alive = this.alive.value
    const calm = this.reducedMotion.matches
    const { now } = this.scene
    // 光：先在胸口亮一小团，长到台座边，再照到外圈的人
    now.reach = 330 * settle((t - .15) / .55) + 1150 * smooth(.5, 1.4, t)
    now.night = smooth(.1, 1, t) * this.night.value
    now.glow = smooth(.12, .5, t) * this.glow.value * alive * (1 - smooth(0, .3, f))
    now.burn = smooth(.15, .6, t) * (1 + .3 * smooth(.3, .8, t) * (1 - smooth(1.2, 1.8, t))) * this.burn.value * alive
    this.scene.roll(calm)
    now.mine = this.mine.who
    now.theirs = this.theirs.who
    now.mineOn = this.mine.on.value * smooth(.5, 1.2, t) * alive
    now.theirsOn = this.theirs.on.value * alive
    const fading = this.scene.draw(this.clock)
    // 人
    const gone = smooth(0, .3, f)
    for (const [name, face] of this.face) {
      const due = .55 + .65 * face.far / this.farthest
      const here = smooth(due, due + .25, t)
const lifted = f > 0 && name === this.written ? 0 : 1 - gone          // 他的头像飞到左边去了
      face.link.style.opacity = here * face.seen.value * lifted
      face.name.style.opacity = smooth(1.1, 1.5, t)
      face.heat.forEach((heat, i) => {
        face.pools[i].style.opacity = Math.min(1, heat.value * .7) * alive
        if (face.marks[i]) face.marks[i].style.opacity = Math.min(1, heat.value)
      })
    }
    this.brand.style.opacity = this.nav.style.opacity = smooth(1.1, 1.6, t)
    this.sides.style.opacity = smooth(1.1, 1.6, t) * (1 - gone)
    this.applyTies(smooth(0, .18, f), alive * smooth(.4, 1, t))
    this.applyFile(f, calm)
    return fading
  }

  applyTies(gone, bright) {
    this.ties.style.opacity = (1 - gone) * bright
    for (const tie of this.tie) {
      if (tie.button.hidden) continue
      const [a, b] = [tie.fromA, tie.fromB]
      if (a.still && b.still && !a.value && !b.value) { tie.button.hidden = true; continue }
      const ends = [[a, tie.a, 1], [b, tie.b, -1]].filter(([run]) => run.value > .004)
      const parts = ends.map(([run, who, lean]) => {
        const v = smooth(0, 1, run.value) * .35 + run.value * .65
        return { v, lean, who, span: lean > 0 ? [0, v] : [1 - v, 1] }
      }).sort((p, q) => p.v - q.v)
      const main = parts.at(-1)          // 换人时两人之间那条，旧的缩回去、新的长出来，谁长听谁的颜色
      if (!main) { for (const path of [tie.halo, tie.core, tie.vein, tie.hit]) path.setAttribute('d', ''); tie.spark.setAttribute('opacity', 0); continue }
      const { section } = this.people.get(main.who)
      const wide = (tie.strong ? 6 : 2.4) * Math.max(.8, Math.min(1.2, this.u))
      const shape = width => parts.map(part => this.flameOf(tie, ...part.span, width, part.lean, tie.length % 7)).join('')
      tie.halo.setAttribute('d', shape(wide * (tie.strong ? 3 : 3.4)))
      tie.core.setAttribute('d', shape(wide))
      tie.vein.setAttribute('d', shape(wide * (tie.strong ? .36 : .3)))
      tie.halo.setAttribute('fill', HUES[section])
      tie.halo.style.stroke = HUES[section]
      tie.core.setAttribute('fill', HUES[section])
      tie.vein.setAttribute('fill', CORES[section])
      const cut = main.span.map(s => tie.points[Math.round(s * 40)])
      const seen = tie.points.slice(Math.round(main.span[0] * 40), Math.round(main.span[1] * 40) + 1)
      tie.hit.setAttribute('d', seen.length > 1 ? `M${seen.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L')}` : `M${cut[0].join(' ')}h.1`)
      const [x, y] = pointOn(tie.curve, mix(tie.from, tie.to, main.lean > 0 ? main.v : 1 - main.v))
      tie.spark.setAttribute('cx', x.toFixed(1))
      tie.spark.setAttribute('cy', y.toFixed(1))
      tie.spark.setAttribute('fill', CORES[section])
      tie.spark.setAttribute('opacity', 1)
    }
  }

  /** 档案：纸从他脚边抽起来，先是暗的；一道斜光从左往右扫过去，扫到哪里字才出来 */
  applyFile(f, calm) {
    const shown = f > 0
    this.sheet.style.visibility = shown ? 'visible' : 'hidden'
    if (!shown || !this.written) return
    const turn = this.turn.value
    const down = turn >= 1 ? 1 : turn < .3 ? 1 - turn / .3 : (turn - .3) / .7
    const p = Math.min(f / FILING, down)               // 开档案、换人共用一条时间线
    if (calm) {
      this.sheet.style.opacity = p
      for (const paper of this.papers) { paper.box.style.transform = ''; paper.box.style.opacity = 1; paper.lit.style.maskImage = paper.lit.style.webkitMaskImage = '' }
      this.placePortrait(1, 1)
      return
    }
    const face = this.face.get(this.written)
    const [fx, fy] = [face.x, face.y + face.across * .7]
    const turning = turn < 1
    this.papers.forEach((paper, i) => {
      const late = (2 - i) * .045
      const rise = settle((p - .045 - late) / .5)
      const { x, y, w, h, tilt } = paper.rest
      const [cx, cy] = [x + w / 2, y + h / 2]
      const { style } = paper.box
      if (rise >= 1) style.transform = ''
      else if (turning) style.transform = `translate(0, ${(1 - rise) * 90}px) rotate(${(1 - rise) * (3 - i * 2)}deg)`
      else style.transform = `translate(${(fx - cx) * (1 - rise)}px, ${(fy - cy) * (1 - rise)}px) rotate(${(1 - rise) * (-16 + i * 7)}deg) scale(${mix(.14, 1, rise)})`
      style.opacity = smooth(.04 + late, .16 + late, p)
      const sweep = smooth(.45, .92, p)
      const edge = mix(-22, 114, sweep)
      paper.lit.style.maskImage = paper.lit.style.webkitMaskImage = sweep >= 1 ? '' : `linear-gradient(104deg, #000 ${edge - 14}%, rgb(0 0 0 / .5) ${edge}%, transparent ${edge + 16}%)`
      paper.lit.style.visibility = sweep > 0 ? 'inherit' : 'hidden'
    })
    if (this.owed && this.file && p > .5 && this.written === this.person) this.focus()
    this.placePortrait(turning ? 1 : settle(f / .45), turning ? smooth(0, .3, p) : 1)
  }

  placePortrait(go, seen) {
    const face = this.face.get(this.written)
    const [x, y, across] = this.page.hex
    const size = mix(face.across, across, go)
    Object.assign(this.portrait.style, { width: `${across}px`, opacity: seen, transform: `translate(${mix(face.x, x, go) - across / 2}px, ${mix(face.y, y, go) - across * .577}px) scale(${size / across})` })
  }
}
