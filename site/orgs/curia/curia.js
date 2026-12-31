// 拉特兰城：黑暗里一尊被逐件标注的天使像，十三个部分引出十三个人 → 点一个人看他真实的关系，两个人能共感线是金的，不能是白的 → 黑翻成白页，一张手稿，画着他自己的一件东西。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。每样东西照官方哪几秒，见 docs/次级势力/教皇厅和公证所/设计卡.md 第 10 节。
//
// 引线（灰、细、一头是像一头是人）和关系线（粗些、两头都是人）不同时出现：引线缩完了关系线才起头，关系线收完了引线才回来。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { piece, pointOn, route } from '../../js/wires.js'
import { EMBLEM } from './emblem.js'
import { LAYERS } from './layers.js'
import { fitThing, HEAD, layoutFor, NUMBERS, PARTS } from './layout.js'
import { NEEDLES } from './needles.js'
import { feels, HALO, haloOf, MARK, OWN, RING, shares } from './own.js'
import { THINGS } from './things.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24
const HOVER_OPEN = 110
const HOVER_CLOSE = 160
const OPENING = 1.4            // 开场几秒
const FILING = 1.1             // 打开档案几秒
const PLATES = [3, 4, 5, 6, 9, 10, 7, 8, 11, 12]                                             // 照片子 0:18.5 到 0:19.4：从下往上一对对来，左边先
const COMES = Object.fromEntries(PLATES.map((n, i) => [`plate${n}`, .10 + .09 * Math.floor(i / 2) + (i % 2 ? .05 : 0)]))
const FLIGHT = .32
const FINE = 2.45           // 图比画面坐标细这么多倍：按图的原大排，再整个缩小，显卡直接用原图，动的时候不用重画
const image = name => new URL(`img/${name}.webp`, import.meta.url).href
const thingAt = name => new URL(`things/${name}.webp`, import.meta.url).href
const SPROUT = [.62, .50, .20]      // 针和字母：开场第几秒起、从下往上铺开要几秒、一根长多久
const ASK = { text: 'How do angels connect?', at: [960, 457], wide: 194, size: 21, starts: .62, takes: .5 }      // 《众生行记》0:21.9 的问句，铳底下、两根引线中间那么宽；开场第几秒起、几秒打完
const TRACE = .5              // 手稿从剪影里一行行显出来要几秒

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
const emblem = (box, className) => {
  const [x, y, w, h] = EMBLEM.box
  const scale = Math.min(box[2] / w, box[3] / h)
  return draw('path', { class: className, d: EMBLEM.d, 'fill-rule': 'evenodd', transform: `translate(${box[0] + box[2] / 2 - (x + w / 2) * scale} ${box[1] + box[3] / 2 - (y + h / 2) * scale}) scale(${scale})` })
}

const BIOS = await loadBios('curia')          // 每个人的介绍，见 docs/人物档案/做法.md

export const mount = options => new Curia(options)

class Curia {
  /** root 空容器；data 是 site/data/orgs/curia.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.content = null                               // 档案页上现在写的是谁
    this.frame = 0
    this.lastTime = 0
    this.open = new Run(0, OPENING, .3)
    this.lit = new Run(1, .3, .3)                     // 退出时整个沉进黑里，不把羽板一片片拆下来
    this.lead = new Run(1, .24, .18)                  // 引线伸出来几成
    this.dusk = new Spring(0, 16)                     // 选了人，像暗下去
    this.filed = new Run(0, FILING, .8)
    this.clear = new Run(0, .5, .13)                  // 档案页上的字露出来几成
    this.mug = new Spring(1, 24)                      // 档案页上的头像：换人时先隐去再换
    this.aura = new Spring(1, 9)                      // 像头顶的大光环：选中的人能共感就亮着，不能就灭
    this.trace = new Run(0, TRACE, .3)                // 他那件东西画出来几成
    this.drawn = true                                 // 手稿的图到了没有
    this.paths = new Map()
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    const layer = name => {
      const [x, y, w, h] = LAYERS[name]
      const picture = make('img', { src: image(name), alt: '', draggable: false })
      Object.assign(picture.style, { left: `${(x - 960) * FINE}px`, top: `${(y - 142) * FINE}px`, width: `${w * FINE}px`, height: `${h * FINE}px` })
      return picture
    }
    this.part = new Map(Object.keys(PARTS).map(key => [key, { key, picture: key.startsWith('gun') ? null : layer(key), glow: layer(`lit-${key}`), warm: new Spring(0, 18) }]))
    this.ember = layer('halo')
    this.ember.className = 'out'
    const parts = [...this.part.values()]
    root.append(
      this.night = make('div', { className: 'night' },
        this.figure = make('div', { className: 'figure' }, ...PLATES.map(n => this.part.get(`plate${n}`).picture), this.body = layer('body'), this.ember, this.part.get('halo').picture),
        this.marks = make('canvas', { className: 'marks' }),
        this.shade = make('div', { className: 'shade' }),
        this.glows = make('div', { className: 'figure' }, ...parts.map(p => p.glow))),
      this.leaders = draw('svg', { class: 'leaders', 'aria-hidden': 'true' }),
      this.ties = make('div', { className: 'bonds' }),
      this.faces = make('div', { className: 'faces' }),
      this.bloom = make('div', { className: 'bloom' }),
      this.leaf = make('div', { className: 'leaf' }),
      this.art = make('div', { className: 'art', ariaHidden: 'true' }, this.black = make('img', { alt: '', draggable: false }), this.sketch = make('img', { alt: '', draggable: false })),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, draw('svg', { viewBox: '0 0 100 93', 'aria-hidden': 'true' }, emblem([0, 0, 100, 93], '')), data.name),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '收起档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.face = new Map(data.people.map(person => {
      const { picture, ring, glow } = this.hex(person, { both: true })
      picture.append(draw('path', { d: hexagon([-5, -5.8, 105, 121.3]), class: 'focus' }))
      const label = make('span', { className: 'label' }, make('b', { textContent: person.name }), make('small', { textContent: person.post }), make('em', {}, '档案', arrow()))
      const link = make('a', { className: 'face', draggable: false }, picture, label)
      this.faces.append(link)
      const line = person.part ? draw('g', {}, draw('path'), draw('circle', { r: 2 })) : null
      if (line) this.leaders.append(line)
      return [person.name, { person, link, picture, ring, glow, label, line, halo: haloOf(person.name), bond: new Spring(feels(person.name) ? 1 : 0, 14), extra: !person.part, pale: new Spring(0, 14), chosen: new Spring(0, 15), show: new Spring(person.part ? 1 : 0, 14), warm: new Spring(0, 18), comes: this.arrival(person.part) }]
    }))
    this.tie = data.ties.map(tie => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}${shares(tie.a, tie.b) ? ' shared' : ''}`, type: 'button', hidden: true })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const [core, hit] = [draw('path', { class: 'core' }), draw('path', { class: 'hit' })]
      button.append(draw('svg', { 'aria-hidden': 'true' }, core, hit))
      this.ties.append(button)
      return { ...tie, button, core, hit, drawn: new Run(0, tie.strength === 1 ? .34 : .38, .18), heat: new Spring(0, 16), wait: 0, hits: 0, curve: null }
    })
    this.listen()
  }

  /** 开场时：这一位的引线什么时候起头、多久伸到、头像什么时候亮 */
  arrival(part) {
    if (!part) return [0, .01, 0]
    if (part === 'halo') return [1.12, .14, 1.26]
    if (part.startsWith('gun')) return [.60, .18, .78]
    return [COMES[part] + FLIGHT - .08, .18, COMES[part] + FLIGHT + .10]
  }

  /**
   * 六边形头像，头顶带光环。没有干员头像的：教宗用国徽，其余自己人用自己的信物，外面的人是空的。
   * both 两种状态都画上，叠着换（首屏用）；不然按 bond 画一种：两个人能共感，圈是金的、光环是亮的。
   */
  hex(person, { className = 'hex', bond = true, halo = true, both = false } = {}) {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' })
    if (!person) return picture.append(draw('path', { d: hexagon([3, 3.5, 97, 112]), class: 'unknown' })), { picture }
    const id = `hex-${Math.random().toString(36).slice(2, 9)}`
    picture.append(draw('clipPath', { id }, draw('path', { d: outer })), draw('path', { d: outer, class: person.face ? 'ground' : 'ground mark' }))
    if (person.face) picture.append(draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    else picture.append(...this.sign(OWN[person.name]?.mark))
    const edge = hexagon([1.7, 1.9, 98.3, 113.57])                    // 圈画在边上，盖住裁头像时的毛边
    const ring = both || bond ? draw('path', { d: edge, class: 'edge' }) : null
    if (both || !bond) picture.append(draw('path', { d: edge, class: 'edge plain' }))
    if (ring) picture.append(ring)
    const kind = haloOf(person.name)
    const top = (name, state) => draw('path', { d: RING[name], class: `halo ${state}`, 'fill-rule': 'evenodd' })
    let glow = null
    if (halo && kind !== 'none') {
      if (kind !== 'on') picture.append(top(kind, kind))
      else {
        if (both || !bond) picture.append(top('on', 'off'))
        if (both || bond) picture.append(glow = top('on', 'on'))
      }
    }
    return { picture, ring, glow }
  }

  sign(mark) {
    if (!mark) return [emblem([20, 27, 60, 60], 'sign')]
    const { solid, cut, note } = MARK[mark]
    return [draw('path', { d: solid, class: 'sign', 'fill-rule': 'evenodd' }), draw('path', { d: cut, class: 'cut' }), ...(note ? [draw('path', { d: note, class: 'gap' })] : [])]
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    if (this.file && !before.file && this.filed.value === 0) this.content = null          // 合上过的档案重新点开，从头写一遍，不停在上次滚到的地方
    this.heatUp(null)
    this.retarget()
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) {
      this.focusWanted = true
      this.settleFocus()
    }
  }

  enter(instant = false) {
    this.open.to(1)
    this.lit.to(1)
    if (instant || this.reducedMotion.matches) {
      this.open.set(1)
      this.lit.set(1)
    }
    this.apply()
    this.wake()
  }

  exit() {
    this.lit.to(0)
    if (this.reducedMotion.matches) this.lit.set(0)
    this.heatUp(null)
    this.wake()
  }

  focus() {
    this.focusWanted = true
    this.settleFocus()
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    clearTimeout(this.timer)
    this.root.replaceChildren()
  }

  // ---------- 换到哪个画面 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  retarget() {
    const { person, file } = this
    const mine = person ? this.tiesOf(person) : []
    const near = new Set([person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.lead.to(person ? 0 : 1)
    this.dusk.to(person ? 1 : 0)
    this.filed.to(file ? 1 : 0)
    this.aura.to(!person || feels(person) ? 1 : 0)
    if (person) this.fetch(person)
    for (const [name, face] of this.face) {
      face.pale.to(person && !near.has(name) ? 1 : 0)
      face.chosen.to(name === person ? 1 : 0)
      face.bond.to((person ? near.has(name) && shares(person, name) : feels(name)) ? 1 : 0)
      if (face.extra) face.show.to(near.has(name) ? 1 : 0)
    }
    let turn = 0
    for (const tie of [...this.tie].sort((a, b) => a.strength - b.strength)) {
      const on = mine.includes(tie)
      if (on && tie.drawn.target !== 1) tie.wait = turn++ * .02
      tie.drawn.to(on ? 1 : 0)
    }
    if (person) this.routeTies(person)
  }

  /** 选中谁就先把他的手稿取来，点开档案时不用等 */
  fetch(name) {
    this.fetched ??= new Map()
    if (this.fetched.has(name)) return
    this.fetched.set(name, ['', '-shape'].map(tail => Object.assign(new Image(), { src: thingAt(OWN[name].thing + tail) })))
  }

  describe() {
    const { person, file } = this
    for (const [name, { link, extra, show }] of this.face) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })
      link.setAttribute('aria-label', `${name}，${this.people.get(name).post}${chosen ? '，打开档案' : ''}`)
      link.classList.toggle('chosen', chosen)
      if (extra) {
        link.tabIndex = show.target ? 0 : -1
        if (show.target) link.hidden = false
      }
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1 && !file
      tie.button.tabIndex = on ? 0 : -1
    }
    this.faces.inert = this.ties.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    if (person) this.putBack.href = this.href({ person })
  }

  /** 焦点跟着画面走：打开档案落在名字上，收起来落回他，什么都没选落在标题上 */
  settleFocus() {
    if (!this.focusWanted) return
    if (this.file && (this.content !== this.person || getComputedStyle(this.sheet).visibility !== 'visible')) return          // 还蒙着的时候浏览器不给焦点，等它露出来
    this.focusWanted = false
    const target = this.file ? this.sheet.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    if (document.activeElement !== target) target.focus({ preventScroll: true })
  }

  // ---------- 窗口 ----------

  resize(width, height) {
    this.layout = layoutFor(width, height)
    const { layout, root } = this
    const { page } = layout
    root.dataset.mode = layout.tall ? 'tall' : 'wide'
    root.classList.toggle('narrow', layout.narrow)
    root.classList.toggle('low', layout.low)
    const px = (name, value) => root.style.setProperty(name, `${value}px`)
    px('--name', layout.name)
    px('--post', layout.post)
    px('--rx', layout.radius[0])
    px('--ry', layout.radius[1])
    px('--dim', width * (layout.tall ? .5 : .34))          // 纸右上角那片灰有多大：到写字的地方正好回到纸白
    for (const [key, box] of Object.entries({ who: page.who, list: page.list })) for (const side of ['left', 'top', 'width', 'height']) if (box[side] !== undefined) px(`--${key}-${side}`, box[side])
    for (const [name, face] of this.face) {
      const { x, y, side } = layout.seats[name]
      face.at = [x, y]
      face.link.dataset.side = side
    }
    this.leaders.setAttribute('viewBox', `0 0 ${width} ${height}`)
    for (const face of this.face.values()) face.hidden = face.link.hidden
    for (const face of this.face.values()) face.link.hidden = false
    const centred = face => ['below', 'above'].includes(layout.seats[face.person.name].side)          // 字在上下的左右居中，在左右的上下居中（CSS 里用位移做的，offset 量不到）
    for (const face of this.face.values()) {                       // 字占多大量出来，不按字数猜
      const [x, y] = face.at
      const { label } = face
      const em = label.lastChild
      const [w, h] = [label.offsetWidth, label.offsetHeight]
      const [left, top] = [x + label.offsetLeft - (centred(face) ? w / 2 : 0), y + label.offsetTop - (centred(face) ? 0 : h / 2)]
      const at = left + em.offsetLeft - (centred(face) ? em.offsetWidth / 2 : 0)
      face.text = [left, top, left + w, top + h]
      face.textChosen = [Math.min(left, at), Math.min(top, top + em.offsetTop), Math.max(left + w, at + em.offsetWidth), Math.max(top + h, top + em.offsetTop + em.offsetHeight)]
    }
    for (const face of this.face.values()) {                       // 窗口窄了字不再跟着缩，右边的人往里让，不让字出窗口
      const over = Math.max(0, face.textChosen[2] - (width - 10))
      if (!over) continue
      face.at = [face.at[0] - over, face.at[1]]
      for (const box of [face.text, face.textChosen]) { box[0] -= over; box[2] -= over }
    }
    for (const face of this.face.values()) face.link.hidden = face.hidden
    const [ox, oy] = layout.point([960, 330])
    this.glare = { x: ox, y: oy, reach: Math.max(...[[0, 0], [width, 0], [0, height], [width, height]].map(([a, b]) => Math.hypot(a - ox, b - oy))) }
    if (this.content) this.fill(this.content)
    for (const face of this.face.values()) if (face.line) face.reach = this.leaderReach(face)
    this.sizeMarks()
    this.paths.clear()
    if (this.person) this.routeTies(this.person)
    this.prepare()
    this.apply()
  }

  /** 头像连字占的框 */
  faceBox(name, chosen = name === this.person) {
    const { at: [x, y], text, textChosen } = this.face.get(name)
    const [rx, ry] = this.layout.radius
    const grow = chosen ? 1.18 : 1
    const t = chosen ? textChosen : text
    const up = this.face.get(name).halo === 'none' ? 1 : 1 + (HALO.ry - HALO.y + (haloOf(name) === 'born' ? 14 : 0)) / 57.7          // 连光环一起算
    return [Math.min(x - rx * grow, t[0]), Math.min(y - ry * grow * up, t[1]), Math.max(x + rx * grow, t[2]), Math.max(y + ry * grow, t[3])]
  }

  boxOf(element) {
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  /** 石像身上的针、字母和编号画在一张画布上，画布只有用得着的那一块大 */
  sizeMarks() {
    const { marks, layout } = this
    const xs = [...NEEDLES.flatMap(q => [q[0], q[4]]), ...NUMBERS.map(q => q[1])]
    const ys = [...NEEDLES.flatMap(q => [q[1], q[5]]), ...NUMBERS.map(q => q[2])]
    const [left, top] = layout.point([Math.min(...xs) - 14, Math.min(...ys) - 14])
    const [right, bottom] = layout.point([Math.max(...xs) + 14, Math.max(...ys) + 14])
    const dense = Math.min(2, window.devicePixelRatio || 1)
    this.pad = { left: Math.floor(left), top: Math.floor(top), dense, low: Math.max(...NEEDLES.map(q => q[1])), high: Math.min(...NEEDLES.map(q => q[1])) }
    Object.assign(marks, { width: Math.ceil((right - left) * dense), height: Math.ceil((bottom - top) * dense) })
    Object.assign(marks.style, { left: `${this.pad.left}px`, top: `${this.pad.top}px`, width: `${marks.width / dense}px`, height: `${marks.height / dense}px` })
    this.marked = null
  }

  /** 照《众生行记》0:18.6 到 0:19.6：针从石头里长出来，字母跟着亮；板落定了编号才写上。选了人就和引线一起缩回去，不和关系线混在一起 */
  drawMarks(opened) {
    const { marks, pad, layout } = this
    const lead = settle(this.lead.value)
    const now = `${opened.toFixed(3)} ${lead.toFixed(3)}`
    if (now === this.marked) return
    this.marked = now
    const pen = marks.getContext('2d')
    pen.setTransform(pad.dense, 0, 0, pad.dense, -pad.left * pad.dense, -pad.top * pad.dense)
    pen.clearRect(pad.left, pad.top, marks.width, marks.height)
    pen.textAlign = 'center'
    pen.textBaseline = 'middle'
    pen.lineWidth = Math.max(.6, .8 * layout.figure.k)
    const type = (weight, size) => `${weight} ${Math.max(12, size * layout.figure.k).toFixed(1)}px "Courier New", Courier, monospace`
    for (const [ax, ay, bx, by, tx, ty, letter, size, light] of NEEDLES) {
      const wait = SPROUT[0] + SPROUT[1] * (pad.low - ay) / (pad.low - pad.high)
      const grown = settle((opened - wait) / SPROUT[2]) * lead
      if (grown <= .01) continue
      const [from, to] = [layout.point([ax, ay]), layout.point([bx, by])]
      pen.strokeStyle = `rgb(214 212 205 / ${(light * .62).toFixed(3)})`
      pen.beginPath()
      pen.moveTo(...from)
      pen.lineTo(mix(from[0], to[0], grown), mix(from[1], to[1], grown))
      pen.stroke()
      pen.fillStyle = `rgb(236 234 227 / ${(light * smooth(.6, 1, grown)).toFixed(3)})`
      pen.font = type(400, size)
      pen.fillText(letter, ...layout.point([tx, ty]))
    }
    pen.font = type(600, 14)
    for (const [number, x, y, key] of NUMBERS) {
      const seen = smooth(0, .12, opened - (COMES[key] === undefined ? 1.2 : COMES[key] + FLIGHT)) * lead
      if (seen <= .01) continue
      pen.fillStyle = key === 'halo' ? `rgb(233 230 223 / ${seen.toFixed(3)})` : `rgb(47 46 43 / ${seen.toFixed(3)})`
      pen.fillText(number, ...layout.point([x, y]))
    }
    this.ask(pen, clamp01((opened - ASK.starts) / ASK.takes) * lead, opened)
  }

  /** 问句：照片子一个字一个字打出来，光标跟着走；选了人就倒着删掉 */
  ask(pen, typed, opened) {
    const count = Math.round(ASK.text.length * typed)
    this.asked = ASK.text.slice(0, count)
    if (!count) return
    const { k } = this.layout.figure
    const face = size => `400 ${size}px "Source Serif 4", Charter, Georgia, serif`
    pen.font = face(100)
    const size = Math.max(12, Math.min(ASK.size * k, ASK.wide * k / pen.measureText(ASK.text).width * 100))
    pen.font = face(size)
    pen.textAlign = 'left'
    pen.fillStyle = '#f3f1ea'
    const [x, y] = this.layout.point(ASK.at)
    const left = x - pen.measureText(ASK.text).width / 2
    pen.fillText(this.asked, left, y)
    const done = count === ASK.text.length && opened > ASK.starts + ASK.takes + .2
    if (!done) pen.fillRect(left + pen.measureText(this.asked).width + size * .06, y - size * .52, Math.max(1, size * .055), size * 1.02)
  }

  // ---------- 线 ----------

  /** 一点在不在他的头像或光环上：线到这里就停，不从光环中间穿过去 */
  onHead([px, py], name, chosen = false) {
    const face = this.face.get(name)
    const [x, y] = face.at
    const [rx, ry] = this.layout.radius
    const grow = chosen ? 1.18 : 1
    if (Math.hypot(px - x, py - y) < rx * 1.04 * grow) return true
    if (face.halo === 'none') return false
    const unit = rx * grow / 50                                       // 头像坐标里一格在窗口里多大
    return Math.hypot((px - x) / (HALO.rx + 2), (py - (y - ry * grow + HALO.y * unit)) / (HALO.ry + 3)) < unit
  }

  /** 首屏的引线伸到几成为止 */
  leaderReach({ person, at: [x, y] }) {
    const from = this.layout.point(PARTS[person.part].at)
    const length = Math.hypot(x - from[0], y - from[1])
    const most = (length - this.layout.radius[1] - 8 * this.layout.u) / length
    for (let i = 0; i <= 120; i += 1) if (this.onHead([mix(from[0], x, i / 120), mix(from[1], y, i / 120)], person.name)) return Math.min(most, (i - 1) / 120)
    return most
  }

  /** 这个人的线各怎么绕，算过的记着；窗口变了重算 */
  pathsOf(person) {
    const known = this.paths.get(person)
    if (known) return known
    const { width, height, u, radius } = this.layout
    const mine = [...this.tiesOf(person)].sort((a, b) => a.strength - b.strength)
    const near = new Set(mine.flatMap(tie => [tie.a, tie.b]))
    const disc = (name, chosen) => { const [x, y] = this.face.get(name).at; return [x, y, radius[0] * 1.04 * (chosen ? 1.18 : 1)] }
    const done = []
    const paths = new Map()
    for (const tie of mine) {
      const other = tie.a === person ? tie.b : tie.a
      const blocks = [{ box: this.face.get(person).textChosen, cost: 3 }, { box: this.face.get(other).text, cost: 3 }]
      for (const [name, { extra, text }] of this.face) {
        if (name === person || name === other || (extra && !near.has(name))) continue
        const cost = near.has(name) ? 3 : .04               // 变淡的人垫在线底下，从他上面过不要紧，能让就让
        blocks.push({ box: disc(name), cost }, { box: text, cost })
        if (this.face.get(name).halo !== 'none') { const [x, y] = this.face.get(name).at; blocks.push({ box: [x - radius[0] * .68, y - radius[1] * 1.42, x + radius[0] * .68, y - radius[1]], cost }) }
      }
      for (const element of [this.brand, this.nav]) blocks.push({ box: this.boxOf(element), cost: 1 })
      blocks.push({ box: HEAD.map(this.layout.point).flat(), cost: .5 })          // 像的头和光环：线从旁边绕，不横在脸上
      const ends = [disc(person, true), disc(other)]
      const { curve, hits } = route(ends[0].slice(0, 2), ends[1].slice(0, 2), { blocks, view: [16 * u, 16 * u, width - 16 * u, height - 16 * u], others: done, ends })
      done.push(curve)
      const N = 200
      let [from, to] = [0, N]                                       // 从他头上（连光环）最后一次出来的地方起，第一次碰到对方的头或光环为止
      for (let i = 0; i <= N * .6; i += 1) if (this.onHead(pointOn(curve, i / N), person, true)) from = i + 1
      for (let i = N; i > from; i -= 1) if (this.onHead(pointOn(curve, i / N), other)) to = i - 1
      paths.set(tie, { curve, hits, from: from / N, to: Math.max(from, to) / N })
    }
    this.paths.set(person, paths)
    return paths
  }

  routeTies(person) {
    if (!this.layout) return
    for (const [tie, found] of this.pathsOf(person)) {
      if (tie.drawn.value > 0 && tie.owner && tie.owner !== person) {          // 上一个人的线正好也是他的：两头对调，已经长出来的那一截不动
        tie.drawn.set(1)
      }
      Object.assign(tie, found, { owner: person })
      tie.drawn.to(1)
    }
  }

  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = [...this.people.keys()].find(name => !this.paths.has(name))
    if (!next || this.preparing) return
    this.preparing = true
    idle(() => {
      this.preparing = false
      if (!this.root.isConnected || !this.layout) return
      this.pathsOf(next)
      this.prepare()
    })
  }

  // ---------- 指到 ----------

  listen() {
    const { root } = this
    const faceAt = target => (target instanceof Element ? [...this.face].find(([, { link }]) => link.contains(target))?.[0] : null)
    const tieAt = target => (target instanceof Element ? this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(faceAt(target)) : null)
    let near = null
    const aim = (tie, point) => {
      if (tie === near) return
      near = tie
      clearTimeout(this.timer)
      this.timer = setTimeout(() => this.heatUp(tie ?? this.focusedTie(tieAt), point), tie ? HOVER_OPEN : HOVER_CLOSE)
    }
    root.addEventListener('pointermove', event => {
      if (event.pointerType === 'touch') return
      aim(tieAt(event.target), [event.clientX, event.clientY])
      this.warmUp(faceAt(event.target))
    })
    root.addEventListener('pointerleave', () => { aim(null); this.warmUp(null) })
    root.addEventListener('focusin', event => {
      if (!event.target.matches(':focus-visible')) return
      near = null
      clearTimeout(this.timer)
      this.heatUp(tieAt(event.target))
      this.warmUp(faceAt(event.target))
    })
    this.ties.addEventListener('click', event => {
      const tie = tieAt(event.target)
      if (tie) this.heatUp(tie, event.detail ? [event.clientX, event.clientY] : undefined)          // 触屏没有悬停，点一下出字
    })
    root.addEventListener('dragstart', event => event.preventDefault())
  }

  /** 指着另一个人，等于指着他和现在这个人之间的线 */
  tieToward(name) {
    if (!name || !this.person || this.file || name === this.person) return null
    return this.tiesOf(this.person).find(tie => tie.a === name || tie.b === name) ?? null
  }

  focusedTie(tieAt) {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? tieAt(held) : null
  }

  /** 首屏指到谁，他的引线和那一片亮一点 */
  warmUp(name) {
    if (this.warmed === name) return
    this.warmed = name
    const part = name && !this.person ? this.people.get(name).part : null
    for (const [other, face] of this.face) face.warm.to(other === name ? 1 : 0)
    for (const item of this.part.values()) item.warm.to(item.key === part ? 1 : 0)
    this.wake()
  }

  heatUp(tie, point) {
    if (this.file || tie?.drawn.target !== 1) tie = null
    this.hot = tie
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie, point)
    this.wake()
  }

  placeSay(tie, near) {
    const { say, layout } = this
    say.classList.toggle('shared', shares(tie.a, tie.b))
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, mix(tie.from, tie.to, (i + 1) / 26)))
    const pad = ([a, b, c, d], by) => [a - by, b - by, c + by, d + by]
    const avoid = [...this.face].filter(([, f]) => f.show.target).map(([name, f]) => ({ box: pad(this.faceBox(name), 4), cost: f.pale.target ? 2 : 8 }))
    for (const element of [this.brand, this.nav]) avoid.push({ box: pad(this.boxOf(element), 4), cost: 6 })
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: [layout.width, layout.height], gaps: [10, 24, 44, 72, 108, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
  }

  // ---------- 档案页上写什么 ----------

  fill(name) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('curia', name, this.content === name)
    this.content = name
    const row = (other, label, tie, href, nation) => {
      const bond = shares(name, label)
      return make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
        this.hex(other, { bond, halo: bond }).picture,
        make('span', { className: 'line' }, make('span', { className: 'whom' }, make('b', { textContent: label }), ...(nation ? [make('i', { textContent: nation })] : []), arrow()), make('span', { className: 'what', textContent: tie.summary }))))
    }
    const strongFirst = (a, b) => a.strength - b.strength
    const inside = this.tiesOf(name).sort(strongFirst).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, other.name, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).sort(strongFirst).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie.b, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const ties = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const rest = foldRows({ rows: [...inside, ...beyond], read, groups: ties, arrow: arrow(), opened: () => mark() })
    const story = bio ? [storyOf(bio, this.data, BIOS._words)] : []
    // 手机上旁边没有空地，他那件东西接在单子后面，往下滚看得到
    const { thing } = OWN[name]
    const [wide, high] = THINGS[thing].size
    const kept = this.layout.narrow ? [make('img', { className: 'kept', src: thingAt(thing), alt: '', width: wide, height: high, draggable: false })] : []
    const list = make('div', { className: 'list', tabIndex: bio ? 0 : -1 }, ...story, make('div', { className: 'columns' }, ...ties, ...(rest ? [rest] : [])), ...kept)
    if (bio) Object.assign(list, { role: 'region', ariaLabel: `${me.full}的档案` })
    const more = side => {
      const button = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (side === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    this.words = [make('h2', { textContent: name, tabIndex: -1 }), ...(me.full !== name ? [make('small', { textContent: me.full })] : []), make('em', { textContent: me.post }), make('p', { textContent: me.why })]
    this.portrait = this.hex(me, { className: 'hex large', bond: feels(name) }).picture
    this.rows = [...list.querySelectorAll('.story > *, li, .unfold')]
    const who = make('div', { className: 'who' }, this.portrait, make('div', { className: 'words' }, ...this.words))
    const scroll = make('div', { className: 'scroll' }, list, more('up'), more('down'))
    scroll.style.top = scroll.style.height = ''
    this.sheet.replaceChildren(who, scroll)
    this.placeBasics(factsOf(bio), who, list)
    if (this.layout.narrow) {                              // 手机上名字和介绍占几行不一定，单子接着它往下排
      const top = who.offsetTop + who.offsetHeight + 24
      Object.assign(scroll.style, { top: `${top}px`, height: `${this.nav.offsetTop - 12 - top}px` })
    }
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    const { top } = read
    list.addEventListener('scroll', () => { if (list.isConnected) read.top = list.scrollTop; mark() }, { passive: true })
    list.scrollTop = top
    mark()
    const { offsetLeft: x, offsetTop: y } = this.portrait.parentElement
    this.home = [x + this.portrait.clientWidth / 2, y + this.portrait.clientHeight / 2 + parseFloat(getComputedStyle(this.portrait).marginTop), this.portrait.clientWidth]
    this.hang(name)
  }

  /** 基础档案写在名字底下；竖窗里那一块短，矮窗里会碰到左下角的按钮，就挪到单子最上面 */
  placeBasics(basics, who, list) {
    if (!basics) return
    this.words.push(basics)
    if (!this.layout.tall) {
      who.lastChild.append(basics)
      if (who.offsetTop + who.offsetHeight < this.nav.offsetTop - 16) return
    }
    list.prepend(basics)
  }

  /** 他那件东西挂在字以外最宽敞的一块 */
  hang(name) {
    const { thing } = OWN[name]
    if (this.layout.narrow) return
    const scroll = this.sheet.querySelector('.scroll'), list = scroll.firstChild
    const { page } = this.layout
    const text = [page.list.left, page.list.top, page.list.left + page.list.width, page.list.top + Math.min(list.scrollHeight, scroll.clientHeight)]
    const [left, top, width, height] = fitThing(this.layout, text, thing, THINGS[thing])
    this.core = THINGS[thing].core
    for (const picture of [this.black, this.sketch]) Object.assign(picture.style, { left: `${left}px`, top: `${top}px`, width: `${width}px`, height: `${height}px` })
    if (this.hung === thing) return
    this.hung = thing
    this.drawn = false
    this.black.src = thingAt(`${thing}-shape`)
    this.sketch.src = thingAt(thing)
    this.sketch.decode().catch(() => {}).then(() => { if (this.hung === thing) { this.drawn = true; this.wake() } })
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.dusk, this.mug, this.aura, ...[...this.part.values()].map(p => p.warm), ...[...this.face.values()].flatMap(f => [f.pale, f.chosen, f.show, f.warm, f.bond]), ...this.tie.map(t => t.heat)]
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
    this.turnPages()
    let busy = this.waiting
    for (const thing of [this.open, this.lit, this.filed, this.clear, this.trace, ...this.springs]) busy = thing.step(seconds) || busy
    if (this.lit.value === 0 && this.open.value) this.open.set(0)
    // 引线和金线轮着来：一样收完了，另一样才起头
    const leaving = this.tie.some(tie => tie.drawn.target === 0 && tie.drawn.value > 0)
    if (this.lead.target === 0 || !leaving) busy = this.lead.step(seconds) || busy
    else busy = true
    for (const tie of this.tie) {
      if (tie.drawn.still) continue
      busy = true
      if (tie.drawn.target === 0) tie.drawn.step(seconds)
      else if (this.lead.value === 0 && !leaving && (tie.wait -= seconds) <= 0) tie.drawn.step(seconds)
    }
    return busy
  }

  /** 档案页换内容：旧的字和头像先隐去，写好新的再露出来 */
  turnPages() {
    const wanted = this.file ? this.person : null
    const right = this.content === wanted
    if (wanted && !right) {
      if (this.filed.value === 0) {
        this.fill(wanted)
        this.mug.set(1)
        this.trace.set(0)
        this.fromBlack = true
      } else {
        this.mug.to(0)
        if (this.clear.value === 0 && this.mug.value < .02) {
          this.fill(wanted)
          this.mug.to(1)
          this.trace.set(0)
          this.fromBlack = false
        }
      }
    } else if (wanted) this.mug.to(1)
    else this.fromBlack = true
    this.clear.to(wanted && this.content === wanted && this.filed.value * FILING >= .5 ? 1 : 0)
    if (wanted) this.trace.to(this.content === wanted && this.drawn && this.filed.value * FILING >= .36 ? 1 : this.trace.value)
    this.waiting = Boolean(wanted) && (this.content !== wanted || this.clear.target === 0 || this.trace.target !== 1 || !this.drawn)
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    for (const spring of [...this.springs, this.lead, this.filed, ...this.tie.map(t => t.drawn)]) spring.set(spring.target)
    if (this.file) {
      if (this.content !== this.person) this.fill(this.person)
      this.trace.set(1)
      this.mug.set(1)
      this.clear.set(1)
    } else this.clear.set(0)
    this.apply()
    if (fade) for (const layer of [this.night, this.leaders, this.ties, this.faces, this.leaf, this.art, this.sheet]) layer.animate([{ opacity: .15 }, {}], { duration: 150, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING                   // 换成秒，下面都按秒写
    const filed = this.filed.value * FILING
    const covered = filed >= .5                                // 白页已经铺满，底下的不用画
    this.applyNight(opened, covered)
    this.applyFaces(opened, covered, filed)
    for (const tie of this.tie) this.applyTie(tie, covered)
    this.applyPage(filed)
    const there = smooth(0, .3, opened) * this.lit.value
    this.brand.style.opacity = there
    this.nav.style.opacity = there
    this.root.classList.toggle('day', filed > .26)
    if (this.focusWanted) this.settleFocus()
  }

  applyNight(opened, covered) {
    const { layout } = this
    this.night.style.visibility = covered ? 'hidden' : 'visible'
    if (covered) return
    const lit = this.lit.value
    const { x, y, k } = layout.figure
    const place = `translate(${x}px, ${y}px) scale(${k / FINE})`
    this.figure.style.transform = this.glows.style.transform = place
    this.figure.style.opacity = lit
    this.shade.style.opacity = this.dusk.value * .68
    this.marks.style.opacity = lit
    this.drawMarks(opened)
    const rise = clamp01(opened / .25)                         // 身体和铳从上往下亮起来
    this.body.style.opacity = rise
    this.body.style.clipPath = rise < 1 ? `inset(0 0 ${((1 - rise) * 60).toFixed(1)}% 0)` : ''
    for (const part of this.part.values()) {
      const { key, picture, glow } = part
      const bright = key === 'halo' ? this.aura.value * this.dusk.value * lit : 0          // 像暗下去，头顶的光环留着亮
      const warm = part.warm.value * (1 - this.dusk.value) * lit                          // 首屏指到谁，他那一片亮一点
      glow.style.visibility = bright + warm > .004 ? 'visible' : 'hidden'
      glow.style.opacity = Math.max(bright, warm * .6)
      glow.style.filter = warm > bright ? 'brightness(1.3)' : ''
      if (!picture) continue
      if (key === 'halo') {
        const t = clamp01((opened - .75) / .37)                // 从右边滑过头，弹回正中
        picture.style.opacity = smooth(0, .3, t) * this.aura.value
        this.ember.style.opacity = 1 - this.aura.value
        picture.style.transform = t < 1 ? `translateX(${(46 * FINE * Math.exp(-3.4 * t) * Math.cos(5.2 * t) * (1 - t * t)).toFixed(2)}px)` : ''
        continue
      }
      const t = settle((opened - COMES[key]) / FLIGHT)
      const [px, py] = PARTS[key].at
      const [dx, dy] = [px - 960, py - 330]
      const far = FINE * (1 - t) * (60 + 60 * Math.abs(dx) / 330) / Math.hypot(dx, dy)
      picture.style.opacity = clamp01((opened - COMES[key]) / .1)
      picture.style.transform = t < 1 ? `translate(${(dx * far).toFixed(2)}px, ${(dy * far).toFixed(2)}px)` : ''
    }
  }

  applyFaces(opened, covered, filed) {
    const { layout } = this
    const lit = this.lit.value
    this.faces.style.visibility = this.leaders.style.visibility = covered ? 'hidden' : 'visible'
    if (covered) return
    const lead = this.lead.value
    for (const face of this.face.values()) {
      const { link, at: [x, y], line, person } = face
      const [starts, takes, lights] = face.comes
      const seen = face.show.value * smooth(0, .14, opened - lights) * lit
      link.hidden = face.extra && seen <= .004 && !face.show.target
      if (link.hidden) continue
      const travelling = this.content === person.name && filed > 0          // 他的头像正往档案页上走，原来这枚收起来
      link.style.transform = `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px)`
      link.style.opacity = seen * mix(1, .3, face.pale.value)
      link.style.zIndex = face.pale.value > .5 ? 0 : 2
      face.picture.style.transform = `scale(${(mix(.9, 1, smooth(0, .14, opened - lights)) * (1 + .18 * face.chosen.value + .04 * face.warm.value * (1 - this.dusk.value))).toFixed(4)})`
      face.picture.style.visibility = travelling ? 'hidden' : ''
      face.label.lastChild.style.opacity = face.chosen.value
      face.ring.style.opacity = face.bond.value
      if (face.glow) face.glow.style.opacity = face.bond.value
      if (!line) continue
      const grown = settle((opened - starts) / takes) * smooth(0, 1, lead)
      line.style.visibility = grown > .002 && lit > .01 ? 'visible' : 'hidden'
      if (grown <= .002) continue
      const from = layout.point(PARTS[person.part].at)
      const stop = face.reach * grown
      line.firstChild.setAttribute('d', `M${from[0].toFixed(1)} ${from[1].toFixed(1)}L${mix(from[0], x, stop).toFixed(1)} ${mix(from[1], y, stop).toFixed(1)}`)
      line.lastChild.setAttribute('cx', from[0].toFixed(1))
      line.lastChild.setAttribute('cy', from[1].toFixed(1))
      line.style.opacity = lit * mix(.86, 1, face.warm.value)
      line.classList.toggle('warm', face.warm.target === 1)
    }
  }

  applyTie(tie, covered) {
    const { drawn, button } = tie
    const shown = drawn.value > 0 && tie.curve && !covered
    button.hidden = !shown
    if (!shown) return
    const d = piece(tie.curve, tie.from, mix(tie.from, tie.to, settle(drawn.value)))
    tie.core.setAttribute('d', d)
    tie.hit.setAttribute('d', d)
    const heat = tie.heat.value
    const u = Math.max(.85, this.layout.u)
    tie.core.style.strokeWidth = `${((tie.strength === 1 ? 3.2 : 1.4) + Math.max(0, heat) * 1.2) * u}px`
    button.style.opacity = this.lit.value * (1 + Math.min(0, heat) * .62)
  }

  /** 白页。照《众生行记》0:45.13 到 0:45.40：暗场翻成白，东西先是黑剪影，再出灰阶和线 */
  applyPage(filed) {
    const { glare, layout } = this
    const on = filed > 0
    for (const element of [this.bloom, this.leaf, this.art, this.sheet]) element.style.visibility = on ? 'visible' : 'hidden'
    if (!on) return
    const spread = smooth(0, .42, filed)
    this.bloom.style.transform = `translate(${glare.x}px, ${glare.y}px) scale(${(spread * glare.reach / 60).toFixed(3)})`          // 底子半径 100，里面 60 是实的
    this.leaf.style.opacity = smooth(.30, .5, filed)
    const reveal = Math.min(smooth(0, 1, this.trace.value), smooth(.30, .80, filed))
    this.art.style.opacity = this.mug.value
    this.black.style.opacity = this.fromBlack ? smooth(.10, .24, filed) : 0          // 在档案页上换人时不从剪影来起，直接画
    this.black.style.visibility = reveal >= 1 ? 'hidden' : 'inherit'
    this.black.style.clipPath = reveal > 0 ? `inset(${(reveal * 100).toFixed(2)}% 0 0 0)` : ''
    this.sketch.style.visibility = reveal > 0 ? 'inherit' : 'hidden'
    this.sketch.style.clipPath = reveal < 1 ? `inset(0 0 ${((1 - reveal) * 100).toFixed(2)}% 0)` : ''
    this.art.style.transform = filed < FILING ? `scale(${mix(1.05, 1, smooth(.08, .72, filed)).toFixed(4)})` : ''
    if (!this.portrait || !this.home) return
    // 他的头像从原来的座位走到左上
    const walk = smooth(.12, .76, filed)
    const seat = this.face.get(this.content).at
    const [hx, hy, wide] = this.home
    const from = layout.radius[0] * 2 * 1.18 / wide
    this.portrait.style.transform = walk < 1 ? `translate(${((seat[0] - hx) * (1 - walk)).toFixed(2)}px, ${((seat[1] - hy) * (1 - walk)).toFixed(2)}px) scale(${mix(from, 1, walk).toFixed(4)})` : ''
    this.portrait.style.opacity = this.mug.value
    const clear = this.clear.value * .55
    this.sheet.classList.toggle('ready', this.clear.value === 1)
    this.words.forEach((element, i) => { element.style.opacity = smooth(0, .16, clear - i * .03) })
    this.rows.forEach((element, i) => { element.style.opacity = this.clear.value === 1 ? '' : smooth(0, .16, clear - .05 - Math.min(i, 22) * .0155) })          // 一行行出来
  }
}
