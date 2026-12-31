// 莱茵生命的界面：科室图 → 点一块牌看他真实的关系 → 抽出他的档案。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
//
// 画面上每样东西都由几个弹簧和进度推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { layoutFor } from './layout.js'
import { LOGOS, WORDMARK } from './logos.js'
import { caseMarks, frostMarks } from './marks.js'
import { between, ROW_FROM, ROW_TO, rowPose } from './row.js'
import { Slabs } from './slabs.js'

const SVG = 'http://www.w3.org/2000/svg'
const PAPER = [235 / 255, 234 / 255, 230 / 255]
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const NONE = 'none'           // 没有写科室的人，左边摆一块只有徽记的牌

// 开场谁先落下、怎么歪着来：[晚多久, 起始角度]。照片子 0:59 到 1:06：总辖先到，空牌散着落，线射出去，字最后盖上
const ENTRANCE = {
  cmpt: [0, -15], eng: [.17, -13], nrg: [.19, 6], hri: [.22, -7], stru: [.24, 12], def: [.26, 5],
  scien: [.28, -6], bsn: [.31, 9], eco: [.33, -10], orig: [.36, 8],
}
// 大写字母有多高，占牌宽几成：照书 6_007 量的
const CAPS = { cmpt: .235, scien: .241, hri: .303 }
// 每块牌的黑面用哪一张揉皱的膜、取哪一块：[第几张, 横向, 纵向]
const FILMS = {
  cmpt: [2, 78, 86], stru: [1, 20, 96], eco: [4, 96, 92], nrg: [3, 88, 60], orig: [5, 60, 36], scien: [2, 96, 6],
  def: [1, 96, 10], bsn: [4, 62, 8], hri: [2, 30, 70], eng: [5, 10, 4], [NONE]: [3, 40, 70],
}
const STAMPS = ['orig', 'bsn', 'eco', 'def', 'scien', 'hri', 'eng', 'stru', 'nrg']        // 字按这个次序盖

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
const logo = ({ viewBox, d, rule = 'nonzero' }, className = '') =>
  draw('svg', { viewBox: viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('path', { d, 'fill-rule': rule }))
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const arrow = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M1.5 1 6.5 6l-5 5' }))

// 每个人的介绍单独一份（原稿 research/people/rhine.json，tools/site/build_people.py 出）。取不到也不挡着档案打开，只是没有介绍
const BIOS = await fetch(new URL('../../data/people/rhine.json', import.meta.url), { cache: 'no-cache' }).then(answer => (answer.ok ? answer.json() : {})).catch(() => ({}))
const MANY = 6                // 关系超过几条就先只列最要紧的
const WHOLE = ['埃琳娜', '乔伊丝', '拂哀菈', '布莱克', '古斯塔夫', '艾尔启', '米兰妮', '艾雅法拉', '特里蒙', '罗德岛', '哥伦比亚', '谢拉格', '梅兰德', '莱塔尼亚', '维多利亚', '卡兹戴尔', '万星园']      // 介绍里不拆成两行的词；这一家和外面有关系的人另外加上

// 从档案点去别人那里、再后退回来，还停在刚才读到的地方。只在后退、前进时恢复，重新点开一个人从头看
const READ = new Map()        // 谁 → { top 滚到哪, open “另外几人”展开了没有 }
let returning = false
addEventListener('popstate', () => { returning = true })
addEventListener('click', () => { returning = false }, true)

export function mount(options) {
  return new Rhine(options)
}

class Rhine {
  /** root 是外壳给的空容器；href(地址) 把 { person, file } 或 { place, person } 变成链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.order = data.people.map(p => p.name)                    // 薄片队伍的次序
    this.person = null
    this.file = false
    this.hot = null                                              // 指着哪条线
    this.lastTime = 0
    this.frame = 0

    this.open = new Run(0, 1.75, .5)
    this.wired = new Spring(1, 11)
    this.filed = new Spring(0, 9)
    this.clear = new Run(0, .46, .13)
    this.row = new Spring(0, 7)
    this.content = null                                          // 档案盒里现在写的是谁
    this.paths = new Map()                                       // 谁 → 他的线怎么绕，见 pathsOf()

    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      make('div', { className: 'paper' }, logo(LOGOS.emblem, 'watermark')),
      make('div', { className: 'spine' }),
      this.canvas = make('canvas', { className: 'slabs' }),
      this.wires = draw('svg', { class: 'wires', 'aria-hidden': 'true' }),
      this.ties = make('div', { className: 'bonds' }),
      this.guests = make('div', { className: 'guests' }),
      this.plates = make('div', { className: 'plates' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, logo(LOGOS.emblem, 'emblem'), logo(WORDMARK, 'wordmark'), make('span', { className: 'spoken', textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    root.insertAdjacentHTML('beforeend', `<svg width="0" height="0" class="filters" aria-hidden="true">${[[1, 5], [2, 13], [3, 28]].map(([i, blur]) => `<filter id="rush-${i}" x="-60%" y="-10%" width="220%" height="120%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="${blur} 0"/></filter>`).join('')}</svg>`)
    this.putBack = make('a', { className: 'leave' }, back(), '放回档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.plate = new Map()
    for (const [key, section] of [...Object.entries(data.sections), [NONE, { name: data.name, kind: 'research' }]]) this.plate.set(key, this.makePlate(key, section))
    this.guest = new Map(data.people.filter(p => !p.head).map(p => [p.name, this.makeGuest(p)]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.out = new Map(this.order.map(name => [name, new Spring(0, 7.2)]))

    this.slabs = Slabs.create(this.canvas)
    this.listen()
  }

  makePlate(key, section) {
    const link = make('a', { className: `plate ${section.kind}`, draggable: false })
    const mark = logo(LOGOS[key] ?? LOGOS.emblem, 'mark')
    const stamp = make('span', { className: 'stamp' }, mark)
    stamp.style.width = `${key === NONE ? 46 : (LOGOS[key].viewBox[2] * (CAPS[key] ?? .288)).toFixed(2)}%`
    const name = make('b', { textContent: section.head ?? '' })
    const office = make('i', { textContent: section.name })
    const opens = make('em', {}, '档案', arrow())
    link.append(make('span', { className: 'shade' }), make('span', { className: 'body' },
      make('span', { className: 'face' }, stamp), make('span', { className: 'strip' }, name, office, opens), make('span', { className: 'frame' }), make('span', { className: 'tab' }), make('span', { className: 'blank' })), make('span', { className: 'ring' }))
    const [film, across, down] = FILMS[key]
    const dark = link.querySelector(section.kind === 'service' ? '.strip' : '.face').style
    dark.backgroundImage = `url("${new URL(`img/black-${film}.webp`, import.meta.url).href}")`
    dark.backgroundPosition = `${across}% ${down}%`
    if (key === NONE) Object.assign(link, { tabIndex: -1, ariaHidden: 'true' })
    this.plates.append(link)
    return {
      key, section, link, stamp, name, office, opens, person: section.head ?? null, blank: link.querySelector('.blank'), shade: link.querySelector('.shade'), ring: link.querySelector('.ring'), frame: link.querySelector('.frame'),
      there: new Spring(key === NONE ? 0 : 1, 13), seat: new Spring(0, 9), slide: new Spring(0, 9), dim: new Spring(0, 13), chosen: new Spring(0, 14), rush: 0,
    }
  }

  hex(person, className = 'hex') {
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' })
    const outer = hexagon([0, 0, 100, 115.47])
    if (person?.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: 'back' }),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, preserveAspectRatio: 'xMidYMid slice', 'clip-path': `url(#${id})` }),
        draw('path', { d: outer, class: 'edge', 'clip-path': `url(#${id})` }))
    } else if (person) {
      const { viewBox: [x, y, w, h], d, rule = 'nonzero' } = LOGOS.emblem
      const scale = 58 / w
      picture.append(draw('path', { d: outer, class: 'ink' }), draw('path', { d, 'fill-rule': rule, class: 'sign', transform: `translate(${50 - (x + w / 2) * scale} ${57.7 - (y + h / 2) * scale}) scale(${scale})` }))
    } else picture.append(draw('path', { d: outer, class: 'unknown' }))
    return picture
  }

  makeGuest(person) {
    const picture = this.hex(person)
    picture.append(draw('path', { d: hexagon([-9, -10.4, 109, 125.9]), class: 'focus' }))
    const link = make('a', { className: 'guest', draggable: false }, picture, make('span', { textContent: person.name }), make('em', {}, '档案', arrow()))
    this.guests.append(link)
    return { link, person: person.name, show: new Spring(0, 13), chosen: new Spring(0, 14) }
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const core = draw('path', { class: 'core' })
    const end = draw('circle', { class: 'end', r: 0 })
    const hit = draw('path', { class: 'hit' })
    button.append(draw('svg', { 'aria-hidden': 'true' }, core, end, hit))
    this.ties.append(button)
    return { ...tie, button, core, end, hit, drawn: new Spring(0, 8), heat: new Spring(0, 16), curve: null, from: tie.a, middle: [new Spring(0, 10), new Spring(0, 10)], points: null }
  }

  // ---------- 换到哪个画面 ----------

  /** 外壳叫的：现在该看谁、档案打没打开。instant 时不演 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.wake()
    this.moveFocus(before)
  }

  /** 开场。instant 时直接是摆好的样子 */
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

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  plateOf(name) {
    return this.plate.get(this.people.get(name)?.section ?? NONE)
  }

  /** 每样东西该往哪去 */
  retarget() {
    const { person, file } = this
    const ties = person ? this.tiesOf(person) : []
    const near = new Set([person, ...ties.flatMap(tie => [tie.a, tie.b])])
    const own = file ? this.plateOf(person) : null
    this.wired.to(person ? 0 : 1)
    this.filed.to(file ? 1 : 0)
    for (const plate of this.plate.values()) {
      const mine = plate === own
      if (file) {
        if (mine) {
          // 已经在档案里换人：新牌从右边滑进来，旧牌往左滑出去
          if (plate.there.value < .06 && this.filed.value > .4) {
            plate.seat.set(1)
            plate.slide.set(1)
          }
          plate.seat.to(1)
          plate.slide.to(0)
        } else if (plate.seat.target === 1) plate.slide.to(-1)
      } else {
        if (plate.there.value < .06) {
          plate.seat.set(0)
          plate.slide.set(0)
        }
        plate.seat.to(0)
        plate.slide.to(0)
      }
      plate.there.to(plate.key === NONE ? Number(mine) : file ? Number(mine) : 1)
      plate.dim.to(!file && person && !near.has(plate.person) ? 1 : 0)
      plate.chosen.to(!file && person && plate.person === person ? 1 : 0)
    }
    for (const guest of this.guest.values()) {
      guest.show.to(!file && near.has(guest.person) ? 1 : 0)
      guest.chosen.to(!file && guest.person === person ? 1 : 0)
    }
    for (const tie of this.tie) {
      const on = !file && ties.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? (tie.strength === 1 ? 8 : 6.4) : 15
    }
    if (person && !file) this.routeTies(person)
    for (const [name, spring] of this.out) {
      const mine = file && name === person
      spring.to(mine ? 1 : 0)
      spring.speed = mine ? 7.2 : 8.4
    }
    if (file) this.turnRow(person)
  }

  /** 队伍转到他那一片正好在出口上；绕近路 */
  turnRow(person) {
    const n = this.order.length
    const goal = this.order.indexOf(person)
    const turns = Math.round((this.row.value - goal) / n)
    const next = goal + turns * n
    if (this.filed.value < .02) this.row.set(next)
    else this.row.to(next)
  }

  /** 这个人的线各怎么绕。算一次几毫秒到几十毫秒，算过的记着；窗口变了重算 */
  pathsOf(person) {
    const known = this.paths.get(person)
    if (known) return known
    const { layout } = this
    const u = layout.u
    const ties = this.tiesOf(person)
    const near = new Set(ties.flatMap(tie => [tie.a, tie.b]))
    const own = this.spotOf(person)
    const fixed = [this.boxOf(this.brand), this.boxOf(this.nav)].filter(Boolean)
    const done = []
    const paths = new Map()
    for (const tie of [...ties].sort((a, b) => a.strength - b.strength)) {
      const other = tie.a === person ? tie.b : tie.a
      const blocks = [
        ...[...this.plate.values()].filter(p => p.key !== NONE && p.person !== person && p.person !== other).map(p => ({ box: layout.plates[p.key].box, cost: near.has(p.person) ? 3 : .7 })),
        ...[...this.guest.keys()].filter(name => near.has(name) && name !== person && name !== other).map(name => ({ box: this.guestBox(name), cost: 3 })),
        ...fixed.map(box => ({ box, cost: 1 })),
      ]
      const target = this.spotOf(other)
      const { curve, hits } = route(own.at, target.at, { blocks, view: [24 * u, 24 * u, layout.width - 24 * u, layout.height - 24 * u], others: done, ends: [own.box, target.box] })
      done.push(curve)
      paths.set(tie, { curve, hits, boxes: [own.box, target.box] })
    }
    this.paths.set(person, paths)
    return paths
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = this.order.find(name => !this.paths.has(name))
    if (!next || this.preparing) return
    this.preparing = true
    idle(() => {
      this.preparing = false
      if (!this.root.isConnected) return
      this.pathsOf(next)
      this.prepare()
    })
  }

  routeTies(person) {
    for (const [tie, { curve: found, hits, boxes }] of this.pathsOf(person)) {
      const forward = tie.from === person
      const curve = forward ? found : [...found].reverse()
      const fresh = tie.drawn.value < .02
      tie.middle.forEach((spring, i) => (fresh ? spring.set(curve[1][i]) : spring.to(curve[1][i])))
      tie.curve = curve
      tie.boxes = forward ? boxes : [...boxes].reverse()
      tie.hits = hits                    // 自测要看：有没有从别人底下过
    }
  }

  spotOf(name) {
    const person = this.people.get(name)
    if (person.head) {
      const plate = this.layout.plates[person.section]
      return { at: [plate.x, plate.y], box: plate.box }
    }
    const { x, y, r } = this.layout.guests[name]
    return { at: [x, y], box: [x, y, r * .94] }
  }

  guestBox(name) {
    const { x, y, r } = this.layout.guests[name]
    const half = Math.max(r, name.length * 7.5 + 4)
    return [x - half, y - r * 1.15, x + half, y + r * 1.15 + 24]
  }

  boxOf(element) {
    if (!element.offsetWidth) return null
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  // ---------- 链接、读屏、焦点 ----------

  describe() {
    const { person, file } = this
    for (const plate of this.plate.values()) {
      if (plate.key === NONE) continue
      const chosen = plate.person === person
      plate.link.href = file ? this.href({ person }) : this.href({ person: plate.person, file: chosen })
      const here = file ? this.plateOf(person) === plate : true
      plate.link.tabIndex = here ? 0 : -1
      plate.link.ariaHidden = String(!here)
      plate.link.setAttribute('aria-label', file ? '放回档案' : `${plate.person}，${plate.section.name}${chosen ? '，抽出档案' : ''}`)
      plate.link.classList.toggle('chosen', chosen && !file)
    }
    for (const guest of this.guest.values()) {
      const chosen = guest.person === person
      guest.link.href = this.href({ person: guest.person, file: chosen })
      guest.link.hidden = !guest.show.target && guest.show.value < .01
      guest.link.tabIndex = guest.show.target ? 0 : -1
      guest.link.setAttribute('aria-label', guest.person + (chosen ? '，抽出档案' : ''))
      guest.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.putBack.hidden = !file
    if (file) this.putBack.href = this.href({ person })
    this.sheet.inert = !file
  }

  /** 键盘焦点跟着画面走：打开档案落在名字上，放回去落回他那块牌 */
  moveFocus(before) {
    if (before.person === this.person && before.file === this.file) return
    this.focusWanted = this.file ? 'file' : this.person ?? 'top'
    if (!this.file) this.settleFocus()
  }

  settleFocus() {
    const wanted = this.focusWanted
    if (!wanted) return
    const held = document.activeElement
    if (wanted === 'file') {
      // 内容还蒙着的时候浏览器不给焦点，等它露出来再给，见 applyFile()
      if (this.content !== this.person || this.sheet.style.visibility !== 'visible') return
      this.focusWanted = null
      return this.sheet.querySelector('h2').focus({ preventScroll: true })
    }
    this.focusWanted = null
    if (wanted === 'top') {
      if (held && this.root.contains(held) && held.offsetParent && held.tabIndex >= 0 && !this.nav.contains(held)) return
      return this.brand.focus({ preventScroll: true })
    }
    const person = this.people.get(wanted)
    const target = person.head ? this.plate.get(person.section).link : this.guest.get(wanted).link
    if (held !== target) target.focus({ preventScroll: true })
  }

  focus() {
    this.focusWanted ??= this.file ? 'file' : this.person ?? 'top'
    this.settleFocus()
  }

  // ---------- 指到线 ----------

  listen() {
    const { root } = this
    const markAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(target) : null)
    let timer = 0
    let near = null
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(timer)
      timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie(), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => {
      if (event.pointerType === 'touch') return
      aim(markAt(event.target), [event.clientX, event.clientY])
      this.pointerAt(event.clientX, event.clientY)
    })
    root.addEventListener('pointerleave', () => aim(null))
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(timer)
      this.heatUp(markAt(event.target))
    })
    this.ties.addEventListener('click', event => {
      const tie = markAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)      // 触屏没有悬停，点一下出字
    })
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人的牌或头像，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const link = target.closest?.('.plate, .guest')
    if (!link) return null
    const other = [...this.plate.values(), ...this.guest.values()].find(item => item.link === link)?.person
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file) tie = null
    if (tie && tie.drawn.target !== 1) tie = null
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
    const [from, to] = [edgeOf(tie.curve, tie.boxes[0], 'from'), edgeOf(tie.curve, tie.boxes[1], 'to')]
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(from, to, (i + 1) / 26)))
    const near = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const pad = (box, by) => [box[0] - by, box[1] - by, box[2] + by, box[3] + by]
    const avoid = [
      ...[...this.plate.values()].filter(p => p.key !== NONE).map(p => ({ box: pad(layout.plates[p.key].box, 6), cost: near.has(p.person) ? 8 : 3 })),
      ...[...this.guest.values()].filter(g => g.show.target).map(g => ({ box: pad(this.guestBox(g.person), 4), cost: 8 })),
      ...[this.boxOf(this.brand), this.boxOf(this.nav)].filter(Boolean).map(box => ({ box, cost: 6 })),
    ]
    const spot = placeCaption({ points, avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  /** 眼睛跟着鼠标偏一点点：薄片和盒子的厚度动，字不动 */
  pointerAt(x, y) {
    if (this.reducedMotion.matches) return
    this.gaze ??= [new Spring(0, 5), new Spring(0, 5)]
    this.gaze[0].to((x / this.layout.width - .5) * 2)
    this.gaze[1].to((y / this.layout.height - .5) * 2)
    if (this.filed.value > .01) this.wake()
  }

  // ---------- 档案里写什么 ----------

  fill(name) {
    const { data, sheet } = this
    const person = this.people.get(name)
    const bio = BIOS[name]
    if (this.content !== name && !returning) READ.delete(name)      // 改窗口大小会重排同一个人，读到哪还在哪
    const read = READ.get(name) ?? { top: 0, open: false }
    READ.set(name, read)
    this.content = name
    const row = (other, tie, href, more) => {
      const link = make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
        this.hex(other), make('b', { textContent: other?.name ?? tie.b }), make('span', { textContent: tie.summary }), ...(more ? [make('i', { textContent: more })] : []), arrow())
      return make('li', {}, link)
    }
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), tie, this.href({ person: other, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === name).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const list = make('div', { className: 'list', tabIndex: bio ? 0 : -1 }, ...(bio ? [this.story(bio)] : []), make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : []))
    if (bio) Object.assign(list, { role: 'region', ariaLabel: `${person.full}的档案` })
    if (bio) this.fold(read, list, [...inside, ...beyond])
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    const name2 = make('h2', { textContent: person.full, tabIndex: -1 })
    sheet.replaceChildren(
      make('div', { className: 'who' }, make('div', { className: 'portrait' }, this.hex(person, 'hex large')), name2, make('p', { textContent: person.why }),
        ...(bio?.facts?.length ? [make('dl', { className: 'facts' }, ...bio.facts.map(([key, value]) => make('div', {}, make('dt', { textContent: key }), make('dd', { textContent: value }))))] : [])),
      make('div', { className: 'scroll' }, list, more('up'), more('down')),
    )
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    this.markList = mark
    list.scrollTop = read.top
    mark()
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    this.paintGhost(name)
  }

  /** 介绍：小标题和段落。人名、地名包一层，折行时不拆开 */
  story({ bio, quote }) {
    const { data } = this
    const whole = [...new Set([...WHOLE, ...data.people.map(p => p.name), ...data.outside.map(tie => tie.b)])].filter(word => /^[\u4e00-\u9fff]{3,5}$/.test(word)).sort((a, b) => b.length - a.length)
    const names = new RegExp(`(${whole.join('|')})`)
    const kept = text => text.split(names).map((part, i) => (i % 2 ? make('span', { className: 'whole', textContent: part }) : part))
    return make('div', { className: 'story' },
      ...bio.flatMap(([title, ...paragraphs]) => [make('h3', { textContent: title }), ...paragraphs.map(text => make('p', {}, ...kept(text)))]),
      ...(quote ? [make('blockquote', { textContent: `“${quote}”` })] : []))
  }

  /** 关系太多时先只列最要紧的，其余收成“另外几人”，点开就地展开。收起的仍能被浏览器的页内查找搜到 */
  fold(read, list, rows) {
    if (rows.length <= MANY || read.open) return
    const strong = rows.filter(row => row.querySelector('.strong')).slice(0, MANY)
    const shown = strong.length ? strong : rows.slice(0, 3)
    const rest = rows.filter(row => !shown.includes(row))
    const findable = 'onbeforematch' in HTMLElement.prototype
    for (const row of rest) row.setAttribute('hidden', findable ? 'until-found' : '')
    const groups = [...list.querySelectorAll('ul')]
    const tidy = () => { for (const group of groups) group.classList.toggle('empty', [...group.children].every(row => row.hidden)) }
    const faces = rest.map(row => row.querySelector('.hex')).filter(hex => hex.querySelector('image')).slice(0, 10).map(hex => {
      const copy = hex.cloneNode(true), clip = copy.querySelector('clipPath')      // 裁切形状要换个自己的名字：原来那行一收起，它的形状就用不了了
      clip.id += '-copy'
      for (const part of copy.querySelectorAll('[clip-path]')) part.setAttribute('clip-path', `url(#${clip.id})`)
      return copy
    })
    const button = make('button', { className: 'unfold', type: 'button', ariaExpanded: 'false' }, make('span', { textContent: `另外\u202F${rest.length}\u202F人` }), make('div', { className: 'faces', ariaHidden: 'true' }, ...faces), arrow())
    const unfold = event => {
      read.open = true
      for (const row of rest) row.removeAttribute('hidden')
      button.remove()
      tidy()
      if (event.type === 'click' && !event.detail) rest[0].querySelector('a').focus()       // 键盘按开的，接着从新露出来的第一个往下走
      this.markList()
    }
    button.addEventListener('click', unfold)
    list.addEventListener('beforematch', unfold, { once: true })
    tidy()
    list.append(button)
  }

  /** 磨砂后面透出来的影子：把档案里的几大块画小、画糊 */
  paintGhost(name) {
    if (!this.slabs) return
    const { file } = this.layout
    const [W, H] = [48, Math.round(48 * file.height / file.width)]
    const small = document.createElement('canvas')
    small.width = W
    small.height = H
    const g = small.getContext('2d')
    const base = this.sheet.getBoundingClientRect()
    const fill = (element, colour, grow = 0) => {
      const r = element.getBoundingClientRect()
      g.fillStyle = colour
      g.fillRect((r.left - base.left) / base.width * W - grow, (r.top - base.top) / base.height * H - grow, r.width / base.width * W + grow * 2, r.height / base.height * H + grow * 2)
    }
    const box = this.sheet.querySelector('.scroll').getBoundingClientRect()
    fill(this.sheet.querySelector('.portrait'), 'rgb(196 214 214 / .85)')
    fill(this.sheet.querySelector('.hex.large'), 'rgb(90 92 96 / .7)', -.6)
    fill(this.sheet.querySelector('h2'), 'rgb(28 28 28 / .92)')
    for (const text of this.sheet.querySelectorAll('.story p')) {
      const r = text.getBoundingClientRect(), y = clamp01((r.top - base.top) / base.height) * H, end = Math.min(r.bottom, box.bottom)
      if (end <= r.top) continue
      g.fillStyle = 'rgb(110 100 88 / .22)'
      g.fillRect((r.left - base.left) / base.width * W, y, r.width / base.width * W, (end - r.top) / base.height * H)
    }
    for (const link of this.sheet.querySelectorAll('.list a')) {
      const r = link.getBoundingClientRect()
      if (r.top < box.top || r.bottom > box.bottom) continue
      fill(link.children[0], 'rgb(110 108 104 / .55)', -.2)
      fill(link.children[2], 'rgb(110 100 88 / .26)', -.2)
    }
    const soft = document.createElement('canvas')
    soft.width = W * 2
    soft.height = H * 2
    const s = soft.getContext('2d')
    s.imageSmoothingQuality = 'high'
    const passes = [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0], [-2, 0], [2, 0], [0, 2], [0, -2]]
    s.globalCompositeOperation = 'lighter'                       // 错开几遍取平均，就糊了
    s.globalAlpha = 1 / passes.length
    for (const [dx, dy] of passes) s.drawImage(small, dx * 1.6, dy * 1.6, W * 2, H * 2)
    this.slabs.setGhost(name, soft)
  }

  // ---------- 窗口 ----------

  resize(width, height, density) {
    this.layout = layoutFor(width, height)
    const { layout, root } = this
    root.style.setProperty('--u', layout.u)
    root.dataset.mode = layout.mode
    for (const [key, plate] of this.plate) {
      const at = layout.plates[key] ?? { w: layout.plates.eco.w, h: layout.plates.eco.h }
      Object.assign(plate.link.style, { width: `${at.w}px`, height: `${at.h}px` })
      // 摆到左边时名字隐去，科室名往上挪到条子中间；总辖牌本来就大，放大得少，科室名要单独补到一样大
      plate.rise = plate.name.offsetHeight * .55
      plate.grow = 24 * Math.min(1, layout.column.w / 200) * (layout.mode === 'wide' ? layout.u : 1) / (parseFloat(getComputedStyle(plate.office).fontSize) * layout.column.w / at.w)
    }
    for (const [name, guest] of this.guest) guest.link.style.setProperty('--r', `${layout.guests[name].r}px`)
    Object.assign(this.sheet.style, { left: `${layout.file.left}px`, top: `${layout.file.top}px`, width: `${layout.file.width}px`, height: `${layout.file.height}px` })
    this.wires.setAttribute('viewBox', `0 0 ${width} ${height}`)
    this.wires.replaceChildren(...layout.wires.map(() => draw('path')))
    if (this.slabs) {
      this.slabs.resize(width, height, density)
      const scale = Math.min(2048 / layout.file.width, density)
      this.slabs.setBoard(layout.file.width, layout.file.height, frostMarks(layout.file.width, layout.file.height, Math.min(1, scale)), caseMarks(layout.file.width, layout.file.height, scale, layout.mode === 'wide' && { x: 169 * layout.u, up: 118 * layout.u, wide: 172 * layout.u }))
    }
    if (this.content) this.fill(this.content)
    this.paths.clear()
    this.prepare()
    if (this.person && !this.file) this.routeTies(this.person)
    for (const tie of this.tie) tie.middle.forEach(spring => spring.set(spring.target))
    if (this.hot) this.placeSay(this.hot)
    this.apply()
  }

  // ---------- 每一帧 ----------

  wake() {
    if (this.frame) return
    this.frame = requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = this.advance(seconds)
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  get springs() {
    return [
      this.wired, this.filed, this.row, ...(this.gaze ?? []), ...this.out.values(),
      ...[...this.plate.values()].flatMap(p => [p.there, p.seat, p.slide, p.dim, p.chosen]),
      ...[...this.guest.values()].flatMap(g => [g.show, g.chosen]),
      ...this.tie.flatMap(t => [t.drawn, t.heat, ...t.middle]),
    ]
  }

  advance(seconds) {
    this.turnPages()
    let busy = false
    for (const thing of [this.open, this.clear, ...this.springs]) busy = thing.step(seconds) || busy
    return busy || this.waiting
  }

  /** 档案盒里换内容：旧的先蒙回磨砂，薄片回队；新的写好，等它到了面前再变清 */
  turnPages() {
    const wanted = this.file ? this.person : null
    const arrived = wanted && this.out.get(wanted).value > .955
    const right = this.content === wanted
    this.clear.to(wanted && right && arrived ? 1 : 0)
    if (wanted && !right && this.clear.value === 0) this.fill(wanted)
    this.waiting = Boolean(wanted) && this.clear.target === 0
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of this.springs) spring.set(spring.target)
    if (this.file) {
      if (this.content !== this.person) this.fill(this.person)
      this.clear.set(1)
    } else this.clear.set(0)
    this.apply()
    if (fade) for (const layer of [this.canvas, this.ties, this.guests, this.plates, this.sheet, this.wires]) layer.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 220, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * 1.75                         // 换成秒，下面都按秒写
    const filed = this.filed.value
    const graph = 1 - smooth(.02, .5, filed)
    this.applyWires(opened, graph)
    for (const plate of this.plate.values()) this.applyPlate(plate, opened)
    for (const guest of this.guest.values()) this.applyGuest(guest, graph)
    for (const tie of this.tie) this.applyTie(tie, 1 - smooth(0, .22, filed))
    this.applyFile(filed)
    this.root.classList.toggle('filing', this.file)
    const there = smooth(0, .4, opened)
    this.brand.style.opacity = there
    this.nav.style.opacity = smooth(.8, 1.3, opened)
  }

  applyWires(opened, graph) {
    const { layout, wired } = this
    const drawn = settle((opened - .50) / .62) * wired.value
    this.wires.style.visibility = drawn * graph > .001 ? 'visible' : 'hidden'
    if (drawn * graph <= .001) return
    this.wires.style.opacity = graph
    layout.wires.forEach((points, i) => {
      // 从总辖牌往外走到 drawn 那么远
      const lengths = points.slice(1).map(([x, y], j) => Math.abs(x - points[j][0]) + Math.abs(y - points[j][1]))
      let left = drawn * lengths.reduce((a, b) => a + b, 0)
      let d = `M${points[0]}`
      for (const [j, length] of lengths.entries()) {
        const t = Math.min(1, left / (length || 1))
        const [p, q] = [points[j], points[j + 1]]
        d += `L${(p[0] + (q[0] - p[0]) * t).toFixed(1)} ${(p[1] + (q[1] - p[1]) * t).toFixed(1)}`
        left -= length
        if (left <= 0) break
      }
      this.wires.children[i].setAttribute('d', d)
    })
  }

  applyPlate(plate, opened) {
    const { layout } = this
    const { key, link } = plate
    const home = layout.plates[key] ?? { ...layout.column, w: layout.plates.eco.w, h: layout.plates.eco.h }
    const [late, tilt] = ENTRANCE[key] ?? [0, 0]
    const landing = settle((opened - late) / (key === 'cmpt' ? .52 : .40))
    const seen = plate.there.value * clamp01((opened - late) / .12)
    link.style.visibility = seen > .004 ? 'visible' : 'hidden'
    if (seen <= .004) return
    const seat = plate.seat.value
    const lift = plate.chosen.value * (1 - seat)
    const column = layout.column
    const x = mix(home.x, column.x, seat) + plate.slide.value * (plate.slide.value > 0 ? layout.width * .42 : column.x + column.w)
    const y = mix(home.y, column.y, seat)
    const scale = mix(1, column.w / home.w, seat) * (1 + .035 * lift) * mix(key === 'cmpt' ? 1.55 : 1.4, 1, landing)
    const turn = tilt * (1 - landing)
    link.style.transform = `translate(${(x - home.w / 2).toFixed(2)}px, ${(y - home.h / 2).toFixed(2)}px) rotate(${turn.toFixed(3)}deg) scale(${scale.toFixed(4)})`
    link.style.opacity = seen
    link.style.zIndex = seat > .02 ? 4 : plate.dim.value > .5 ? 1 : 3        // 线走在蒙白的牌上面、亮着的牌下面
    // 滑得快的时候横着拖影，分三档
    const speed = Math.abs(plate.slide.velocity) * layout.width * .42
    const rush = speed > 3000 ? 3 : speed > 1400 ? 2 : speed > 480 ? 1 : 0
    if (rush !== plate.rush) {
      plate.rush = rush
      link.style.filter = rush ? `url(#rush-${rush})` : ''
    }
    // 字最后盖上：比牌大一截落下来，由淡变实
    const turnOf = STAMPS.indexOf(key)
    const stamped = key === 'cmpt' || key === NONE ? 1 : settle((opened - .74 - turnOf * .062) / .20)
    plate.stamp.style.transform = stamped < 1 ? `scale(${mix(1.75, 1, stamped).toFixed(3)})` : ''
    plate.stamp.style.opacity = key === 'cmpt' || key === NONE ? 1 : clamp01((opened - .74 - turnOf * .062) / .10)
    const named = smooth(.86, 1.10, opened - (turnOf > 0 ? turnOf * .062 : 0))
    plate.name.style.opacity = named * (1 - smooth(.1, .6, seat))
    plate.office.style.opacity = named
    plate.office.style.transform = seat > .001 ? `translateY(${(-seat * plate.rise).toFixed(2)}px) scale(${mix(1, plate.grow, seat).toFixed(3)})` : ''
    plate.opens.style.opacity = lift
    plate.blank.style.opacity = plate.dim.value
    plate.shade.style.opacity = clamp01((.55 + .45 * lift) * (1 - plate.dim.value * .8) * landing)
    plate.ring.style.opacity = lift
    plate.frame.style.opacity = seat
  }

  applyGuest(guest, graph) {
    const { link } = guest
    const seen = guest.show.value * graph
    link.hidden = seen <= .004
    if (link.hidden) return
    const { x, y } = this.layout.guests[guest.person]
    link.style.transform = `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${mix(.72, 1, guest.show.value) * (1 + .05 * guest.chosen.value)})`
    link.style.opacity = seen
  }

  applyTie(tie, graph) {
    const { drawn } = tie
    const shown = drawn.value * graph > .004 && tie.curve
    tie.button.hidden = !shown
    if (!shown) return
    const curve = [tie.curve[0], [tie.middle[0].value, tie.middle[1].value], tie.curve[2]]
    const [start, end] = [edgeOf(curve, tie.boxes[0], 'from', 2), edgeOf(curve, tie.boxes[1], 'to', 2)]
    const from = tie.from === this.person || !this.person
    // 从现在看着的这个人出发，往对方长过去
    const d = from ? piece(curve, start, mix(start, end, drawn.value)) : piece(curve, mix(end, start, drawn.value), end)
    tie.core.setAttribute('d', d)
    tie.hit.setAttribute('d', d)
    const heat = tie.heat.value
    const u = Math.max(.8, this.layout.u)
    tie.core.style.strokeWidth = `${((tie.strength === 1 ? 4 : 1.9) + Math.max(0, heat) * 1.6) * u}px`
    tie.button.style.opacity = graph * Math.min(1, drawn.value * 4) * (1 + Math.min(0, heat) * .72)
    const [x, y] = pointOn(curve, from ? end : start)
    tie.end.setAttribute('cx', x)
    tie.end.setAttribute('cy', y)
    tie.end.setAttribute('r', ((tie.strength === 1 ? 5.5 : 3.8) * smooth(.86, 1, drawn.value) * u).toFixed(2))
  }

  applyFile(filed) {
    const { layout, sheet } = this
    const clear = this.clear.value
    const reach = clear * 136 - 30
    sheet.style.visibility = clear > .001 ? 'visible' : 'hidden'
    sheet.style.opacity = this.slabs ? 1 : filed
    sheet.style.maskImage = clear < 1 ? `linear-gradient(to bottom, #000 ${reach.toFixed(1)}%, transparent ${(reach + 28).toFixed(1)}%)` : ''
    sheet.classList.toggle('bare', !this.slabs)
    if (this.focusWanted === 'file' && this.file) this.settleFocus()
    if (clear > .001) this.floatLayers(clear)
    this.root.style.setProperty('--line', smooth(.05, .9, filed).toFixed(3))
    this.root.style.setProperty('--line-x', `${layout.column.x}px`)
    if (!this.slabs) return
    const any = filed > .004 || [...this.out.values()].some(s => s.value > .004)
    this.canvas.style.visibility = any ? 'visible' : 'hidden'
    if (!any) return
    const n = this.order.length
    const front = this.row.value
    const rest = { x: layout.file.left + layout.file.width / 2, y: layout.file.top + layout.file.height / 2, k: 1, yaw: 0, pitch: 0, roll: 0 }
    const room = { height: layout.height, scale: layout.rowScale }
    const low = 1 - filed
    const boards = []
    for (let at = Math.ceil(ROW_FROM); at <= ROW_TO; at += 1) {
      // 第 at 格上站的是谁：队伍首尾相接，一直排得满
      const index = Math.round(front) + at
      const place = index - front
      const name = this.order[((index % n) + n) % n]
      const out = Math.abs(place) < 2.6 || this.out.get(name).value > 0 ? this.out.get(name).value : 0
      if (place < ROW_FROM || place > ROW_TO || (out > .004 && !this.isNearest(name, index))) continue
      const pose = rowPose(place, room)
      pose.y += low * (260 + 30 * (place + 9)) * layout.rowScale
      pose.fog = Math.max(pose.fog, smooth(.2, 1, low))
      if (out <= .004) boards.push({ ...pose, z: 0 })
      else {
        boards.push({
          ...between(pose, rest, out), ghost: name, ghostLevel: .62 * smooth(.25, .75, out), shadow: smooth(.2, .9, out),
          clear: this.content === name ? clear : 0, sheet: this.portraitSheet, z: out,
        })
      }
    }
    boards.sort((a, b) => a.z - b.z || a.k - b.k)
    const gaze = this.gaze ? this.gaze.map(s => s.value) : [0, 0]
    this.slabs.draw({ boards, eye: [layout.eye[0] + gaze[0] * 90, layout.eye[1] + gaze[1] * 60], paper: PAPER })
  }

  /** 衬纸、名条、白卡是一层层浮在盒子里的：露出来有先后，鼠标动时近的多动一点 */
  floatLayers(clear) {
    const [portrait, name, note, facts] = this.sheet.querySelector('.who')?.children ?? []
    if (!note) return
    const [x, y] = this.gaze?.map(spring => spring.value) ?? [0, 0]
    for (const [element, depth, late, slide] of [[portrait, 1.5, .16, 0], [name, 5, .42, -34], [note, 3, .56, -22], ...(facts ? [[facts, 1.5, .56, -14]] : [])]) {
      const come = 1 - settle((clear - late) / .44)
      element.style.transform = `translate(${(-x * depth + come * slide).toFixed(2)}px, ${(-y * depth).toFixed(2)}px)`
    }
  }

  /** 同一个人在循环的队伍里可能露面两次，抽出来的只算离出口最近的那一片 */
  isNearest(name, index) {
    const n = this.order.length
    const base = this.order.indexOf(name)
    return index === base + Math.round((this.row.value - base) / n) * n
  }

  get portraitSheet() {
    const { file, mode, u } = this.layout
    if (mode === 'tall') return [2, 2, 2, 2]
    return [22 * u / file.width, 22 * u / file.height, 316 * u / file.width, 1 - 22 * u / file.height]
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    this.slabs?.destroy()
    this.root.replaceChildren()
  }
}
