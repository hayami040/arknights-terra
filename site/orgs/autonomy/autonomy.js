// 乌萨斯学生自治团：纸上撕开一块，里面是他们的活动室。八个人钉在墙上，十三根红线是他们之间真有的关系；取下一张就是档案。
// 照宣传片《人们，我们》：2:43–2:46 房间擦出来，1:14 图钉拉着红线，1:50 红线抖一下绷直，1:13 两张纸从两边进来。依据和时长见 docs/次级势力/乌萨斯学生自治团/设计卡.md。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { FULL, SMALL } from './emblem.js'
import { FIRE } from './fire.js'
import { fileOut, layOut } from './layout.js'
import { roomPicture, sheet } from './paper.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24            // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                  // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160

// 每段几秒；下面各处的时刻都是这一段开始以后第几秒
const OPENING = 1.5
const CLOSING = .35
const FILE = 1
const FILE_BACK = .7
const SWAP = .8
const SWAP_OUT = .32
const SHAKE = .4                        // 线抖多久才绷直
const GROW = .2                         // 一根线长到头

const ORDER = ['凛冬', '真理', '早露', '古米', '烈夏', '苦艾', '丹尼尔', '薇卡']          // 钉上去的先后：团长，和他有线的，再远一层
const TILT = [-1.2, .8, -1, 1.5, -.7, 1.2, 1.7, -1.6]

const art = name => new URL(`img/${name}.webp`, import.meta.url).href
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
const onward = () => draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'arrow', 'aria-hidden': 'true' }, draw('path', { d: 'M2 2l4 4-4 4' }))
const back = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
const createImageBitmapOf = async image => { await image.decode(); return createImageBitmap(image) }
const picture = name => Object.assign(new Image(), { src: art(name), decoding: 'async' })
const ease = t => { const v = clamp01(t); return v < .5 ? 4 * v ** 3 : 1 - (2 - 2 * v) ** 3 / 2 }

/** 弧上从 t0 到 t1 的一截，还是一道弧 */
const part = ([a, q, z], t0, t1) => {
  const at = (s, t) => [0, 1].map(i => (1 - s) * (1 - t) * a[i] + (s * (1 - t) + t * (1 - s)) * q[i] + s * t * z[i])
  return [at(t0, t0), at(t0, t1), at(t1, t1)]
}

const BIOS = await loadBios('autonomy')

export const mount = options => new View(options)

class View {
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.frame = 0                      // 不是 0 就是还在动
    this.lastTime = 0
    this.open = new Run(0, OPENING, CLOSING)
    this.filed = new Run(0, FILE, FILE_BACK)
    this.page = null                    // 现在这一份档案；leaving 是正退出去的
    this.leaving = []
    this.images = {}
    this.wiped = null
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      this.city = make('div', { className: 'city' }),
      this.room = make('canvas', { className: 'room' }),
      this.flame = make('canvas', { className: 'flame' }),
      this.faces = make('div', { className: 'faces' }),
      this.ties = make('div', { className: 'bonds' }),
      this.glow = make('div', { className: 'glow' }),
      this.shade = make('div', { className: 'dusk' }),
      this.sheets = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('canvas'), make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, make('canvas'), this.emblem(FULL), make('span', { textContent: data.name }), make('i', { className: 'pin' }), make('i', { className: 'pin' })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '放回墙上')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)

    this.face = new Map([...data.people].sort((a, b) => ORDER.indexOf(a.name) - ORDER.indexOf(b.name)).map((person, i) => {
      const veil = make('i', { className: 'veil' })          // 没关系时盖上来的一层墙色：直接变透明会透出后面的石缝
      const link = make('a', { className: 'face', draggable: false },
        make('img', { className: 'scrap', alt: '', draggable: false }), veil, this.hex(person), make('span', {}, person.name, make('em', { textContent: '档案' }, draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, 'aria-hidden': 'true' }, draw('path', { d: 'M2 2l4 4-4 4' })))))
      this.faces.append(link)
      return [person.name, { link, veil, order: i, pale: new Spring(0, 24), lift: new Spring(0, 20) }]
    }))

    this.tie = [...data.ties].sort((a, b) => a.strength - b.strength).map((tie, i) => {
      const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', tabIndex: -1 })
      button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
      const paths = ['fall', 'dull', 'base', 'body', 'turn', 'hit'].map(name => draw('path', { class: name }))
      const strand = draw('path', { class: 'light' })
      const groove = draw('path', { class: 'dark' })
      const twist = draw('pattern', { id: `twist-${i}`, patternUnits: 'userSpaceOnUse' }, groove, strand)          // 一股一股斜着拧的花纹，跟着线的方向转
      paths[4].style.stroke = `url(#twist-${i})`
      const cord = draw('g', { class: 'cord' }, ...paths.slice(2, 5))
      const pins = [0, 1].map(() => draw('image', { href: art('tack'), class: 'tack' }))
      button.append(draw('svg', { 'aria-hidden': 'true' }, draw('defs', {}, twist), paths[0], paths[1], cord, paths[5], ...pins))
      this.ties.append(button)
      const from = ORDER.indexOf(tie.a) < ORDER.indexOf(tie.b) ? 0 : 1          // 开场时从哪一头长出来
      return { ...tie, button, paths, cord, pins, twist, strand, groove, hit: paths[5], from, starts: .60 + i * .02, pale: new Spring(0, 24), lit: new Spring(0, 15), hot: new Spring(0, 26), calm: new Spring(1, 40), shake: SHAKE, hits: 0 }
    })
    this.listen()
    this.load()
  }

  /** 图到了再画一遍；没到之前是纯色的 */
  load() {
    for (const name of ['room-wide', 'room-tall', 'paper', 'brush-edge']) {
      if (name === 'room-wide' && innerWidth < innerHeight || name === 'room-tall' && innerWidth >= innerHeight) continue          // 另一种窗口的那张，转过去时再取
      this.want(name)
    }
    if (!this.reducedMotion.matches) this.want(innerWidth < innerHeight ? 'fire-tall' : 'fire-wide')
  }

  want(name) {
    if (this.images[name]) return this.images[name]
    const image = this.images[name] = picture(name)
    if (name.startsWith('fire')) createImageBitmapOf(image).then(sheet => { image.sheet = sheet; this.flame.getContext('2d').drawImage(sheet, 0, 0, 1, 1); if (this.size && !this.gone) this.kindle() }).catch(() => {})          // 炉火那张先解好、先画一下送进显卡，烧起来的那一刻才不卡
    else image.decode().then(() => { image.ready = true; if (this.size && !this.gone) this.resize(...this.size) }).catch(() => {})
    return image
  }

  emblem(path) {
    return draw('svg', { viewBox: '62 62 386 386', class: 'emblem', 'aria-hidden': 'true' }, draw('path', { d: path, 'fill-rule': 'evenodd' }))
  }

  /** 六边形头像。没有干员头像的自己人用团徽；外面的人没有头像，用一枚空的 */
  hex(person, small = false) {
    const shape = hexagon([0, 0, 100, 115.47])
    const box = draw('svg', { viewBox: '0 0 100 115.47', class: 'hex', 'aria-hidden': 'true' })
    if (!person.face && !this.people.has(person.name)) return box.append(draw('path', { d: shape, class: 'nobody' })), box
    const id = `u${Math.random().toString(36).slice(2, 9)}`
    box.append(draw('path', { d: shape, class: 'edge' }), draw('clipPath', { id }, draw('path', { d: hexagon([4.6, 5.3, 95.4, 110.17]) })))
    const inside = draw('g', { 'clip-path': `url(#${id})` }, draw('rect', { width: 100, height: 116, class: person.face ? 'deep' : 'ink' }))
    inside.append(person.face
      ? draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -3.4, y: 4.4, width: 106.8, height: 106.8 })
      : draw('svg', { x: 15, y: 22.7, width: 70, height: 70, viewBox: '62 62 386 386' }, draw('path', { d: small ? SMALL : FULL, 'fill-rule': 'evenodd', class: 'sign' })))
    return box.append(inside), box
  }

  // ---------- 外壳叫的 ----------

  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    const quiet = instant || this.reducedMotion.matches
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.point(null)
    this.warm(null)
    if (this.file && this.page?.person !== this.person) {
      const beside = this.filed.value > 0 && this.page          // 档案已经开着：旧的两张往两边退，新的两张进来
      if (this.page) this.leaving.push(Object.assign(this.page, { going: new Run(0, SWAP_OUT).to(1) }))
      this.page = this.write(this.person)
      this.page.side = new Run(beside ? 0 : 1, SWAP).to(1)
    }
    this.filed.to(this.file ? 1 : 0)
    const mine = this.person ? this.tiesOf(this.person) : []
    const near = new Set([this.person, ...mine.flatMap(tie => [tie.a, tie.b])])
    for (const [name, face] of this.face) {
      const chosen = name === this.person
      face.pale.to(this.person && !near.has(name) ? 1 : 0)
      face.lift.to(chosen ? 1 : 0)
      face.link.href = this.href({ person: name, file: chosen })            // 再点一次就是打开档案
      face.link.setAttribute('aria-label', name + (chosen ? '，打开档案' : ''))
      face.link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = mine.includes(tie)
      if (on && !this.file && before.person !== this.person) Object.assign(tie, { shake: 0, calm: tie.calm.set(1), from: tie.a === this.person ? 0 : 1 })
      if (!on) tie.calm.to(0)
      tie.lit.to(on ? 1 : 0)
      tie.pale.to(this.person && !on ? 1 : 0)
      tie.button.classList.toggle('off', this.file || Boolean(this.person && !on))
      tie.button.tabIndex = on && !this.file ? 0 : -1
    }
    this.faces.inert = this.file
    this.ties.inert = this.file
    this.sheets.inert = !this.file
    this.putBack.hidden = !this.file
    this.putBack.href = this.href({ person: this.person })
    if (quiet) this.settle()
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  /** 不演：直接是那个样子。减少动态效果时，档案和人还留一点淡入淡出，由样式里的 transition 管 */
  settle() {
    for (const page of this.leaving) page.element.remove()
    this.leaving = []
    this.page?.side.set(1)
    this.filed.set(this.filed.target)
    for (const { pale, lift } of this.face.values()) [pale, lift].forEach(s => s.set(s.target))
    for (const tie of this.tie) { [tie.pale, tie.lit, tie.hot].forEach(s => s.set(s.target)); tie.shake = SHAKE }
    this.drop()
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
    if (this.reducedMotion.matches) this.open.set(1)          // 外壳会把整层淡掉
    this.wake()
  }

  focus() {
    const target = this.file ? this.page.element.querySelector('h2') : this.person ? this.face.get(this.person).link : this.brand
    target.focus({ preventScroll: true })
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    cancelAnimationFrame(this.burning)
    this.gone = true
    clearTimeout(this.timer)
  }

  // ---------- 摆 ----------

  resize(width, height, clarity = this.size?.[2] ?? devicePixelRatio) {
    this.size = [width, height, clarity]
    const ratio = Math.min(2, clarity)
    const layout = this.layout = layOut(width, height)
    const { u, city, title } = layout
    const { root, brand } = this
    root.style.setProperty('--u', u)
    root.classList.toggle('tall', layout.tall)
    Object.assign(this.city.style, { width: `${city.width}px`, height: `${city.height}px`, left: `${city.left}px` })
    const room = this.want(layout.picture.file)
    this.wants = { ratio, paper: this.images.paper }
    this.full ??= document.createElement('canvas')
    this.full.blank = !room.ready
    if (room.ready) roomPicture(this.full, { width, height, ratio, room: layout.room, picture: layout.picture.box, image: room, u })
    Object.assign(this.room, { width: Math.round(width * ratio), height: Math.round(height * ratio) })
    this.wiped = null
    cancelAnimationFrame(this.burning)
    this.burning = 0
    const [fl, ft, fr, fb] = layout.fire.box
    Object.assign(this.flame.style, { left: `${fl}px`, top: `${ft}px`, width: `${fr - fl}px`, height: `${fb - ft}px` })
    Object.assign(this.glow.style, { left: `${layout.room[0]}px`, top: `${layout.room[1]}px`, width: `${layout.room[2] - layout.room[0]}px`, height: `${layout.room[3] - layout.room[1]}px` })
    this.glow.style.setProperty('--at', `${(fl + fr) / 2 - layout.room[0]}px ${ft + (fb - ft) * .55 - layout.room[1]}px`)

    let i = 0
    for (const [name, { link, veil }] of this.face) {
      const [x, y] = layout.seats.get(name)
      Object.assign(link.style, { left: `${x}px`, top: `${y}px` })
      link.style.setProperty('--tilt', `${TILT[i++]}deg`)
      const scrap = art(`scrap-${layout.tall ? 'tall' : 'wide'}-${i}`)          // 每个人那张纸是按他钉的位置受着炉火拍的，横竖两种窗口各一张
      if (link.firstChild.src !== scrap) { link.firstChild.src = scrap; veil.style.maskImage = `url("${scrap}")` }
      if (room.ready) veil.style.background = this.wallBehind(room, name)
    }
    this.routeTies()

    Object.assign(brand.style, { left: 'left' in title ? `${title.left}px` : 'auto', right: 'right' in title ? `${title.right}px` : 'auto', top: `${title.top}px` })
    this.strip(brand, 91, 12 * u)
    for (const page of this.leaving) page.element.remove()
    this.leaving = []
    if (this.page) {
      const side = this.page.side
      this.page.element.remove()
      this.page = Object.assign(this.write(this.page.person, true), { side })
    }
    this.apply()
  }

  /** 一张纸条，大小照里面的字 */
  strip(element, seed, margin) {
    const { paper } = this.images
    if (paper?.ready) sheet(element.querySelector('canvas'), { width: element.offsetWidth, height: element.offsetHeight, margin, ratio: Math.min(2, this.size[2]), paper, seed, u: this.layout.u * .8, tone: '#e4dfd4', shadow: .5 })
  }

  /** 这个人身后那块墙是什么颜色：褪淡时盖的就是它 */
  wallBehind(image, name) {
    const { seats, picture: { box }, paperWidth, paperHeight } = this.layout
    const scale = image.naturalWidth / box[2]
    const [x, y] = seats.get(name)
    const dot = this.dot ??= Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true })
    dot.imageSmoothingQuality = 'high'
    dot.drawImage(image, (x - paperWidth / 2 - box[0]) * scale, (y - paperHeight / 2 - box[1]) * scale, paperWidth * scale, paperHeight * scale, 0, 0, 1, 1)
    return `rgb(${dot.getImageData(0, 0, 1, 1).data.slice(0, 3).join(' ')})`
  }

  faceBox(name) {
    const { seats, paperWidth, paperHeight } = this.layout
    const [x, y] = seats.get(name)
    return [x - paperWidth / 2, y - paperHeight / 2, x + paperWidth / 2, y + paperHeight / 2]
  }

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  /** 十三根一次绕好，三层都用这一份。按排版时的尺寸绕，再缩放：窗口大小不同，走法一样 */
  routeTies() {
    const { seats, room, u } = this.layout
    const done = []
    const small = list => list.map(v => v / u)
    for (const tie of this.tie) {
      const blocks = [...seats.keys()].filter(name => name !== tie.a && name !== tie.b).map(name => ({ box: small(this.faceBox(name)), cost: 3 }))
      const ends = [this.faceBox(tie.a), this.faceBox(tie.b)]
      const { button } = tie
      const { curve: found, hits } = route(small(seats.get(tie.a)), small(seats.get(tie.b)), { blocks, view: small(room), others: done, ends: ends.map(small) })
      done.push(found)
      const curve = found.map(point => point.map(v => v * u))
      const inner = ends.map(([l, t, r, b]) => [l + 8 * u, t + 8 * u, r - 8 * u, b - 8 * u])          // 图钉钉在纸边里头一点
      Object.assign(tie, { hits, curve: part(curve, edgeOf(curve, inner[0], 'from'), edgeOf(curve, inner[1], 'to')) })
      const size = 20 * Math.max(.8, u)
      tie.pins.forEach((pin, i) => { const [x, y] = tie.curve[i * 2]; for (const [key, value] of Object.entries({ x: x - size / 2, y: y - size / 2, width: size, height: size })) pin.setAttribute(key, value.toFixed(1)) })
      const wide = tie.strength === 1 ? Math.max(4.6, 6 * u) : Math.max(1.8, 2.2 * u)
      tie.wide = wide
      const [[ax, ay], , [zx, zy]] = tie.curve
      const cell = wide * (tie.strength === 1 ? .82 : 1.5)
      for (const [key, value] of Object.entries({ width: cell, height: cell, patternTransform: `translate(${ax} ${ay}) rotate(${Math.atan2(zy - ay, zx - ax) * 180 / Math.PI})` })) tie.twist.setAttribute(key, value)
      const lean = by => `M${-cell + by} ${cell}L${by} 0M${by} ${cell}L${cell + by} 0M${cell + by} ${cell}L${cell * 2 + by} 0`
      tie.strand.setAttribute('d', lean(-cell * .22))
      tie.groove.setAttribute('d', lean(cell * .30))
      tie.strand.setAttribute('stroke-width', cell * .20)
      tie.groove.setAttribute('stroke-width', cell * .24)
      tie.drawn = ''
      const [sx, sy] = [(ax + zx) / 2 - this.layout.light[0], (ay + zy) / 2 - this.layout.light[1]]          // 影子背着炉火走，越远拖得越长
      const reach = 5.5 / (Math.hypot(sx, sy) + 130 * u)
      button.style.setProperty('--fall', `${(sx * reach * u).toFixed(1)}px ${(sy * reach * u).toFixed(1)}px`)
    }
  }

  // ---------- 指到线 ----------

  listen() {
    const nameAt = target => [...this.face].find(([, { link }]) => link.contains(target))?.[0] ?? null
    const tieAt = target => this.tie.find(tie => tie.button.contains(target)) ?? this.tieToward(nameAt(target))
    const aim = (target, point, wait) => {
      clearTimeout(this.timer)
      const tie = tieAt(target)
      const name = this.person ? null : nameAt(target)
      this.timer = setTimeout(() => { this.point(tie, point); if (!tie) this.warm(name) }, wait ?? (tie || name ? HOVER_OPEN : HOVER_CLOSE))
    }
    this.root.addEventListener('pointerover', event => event.pointerType !== 'touch' && aim(event.target, [event.clientX, event.clientY]))
    this.root.addEventListener('pointerleave', event => event.pointerType !== 'touch' && aim(null))
    this.root.addEventListener('focusin', event => event.target.matches(':focus-visible') && aim(event.target, undefined, 0))
    this.ties.addEventListener('click', event => aim(event.target, event.detail ? [event.clientX, event.clientY] : undefined, 0))          // 触屏没有悬停，点一下出字
  }

  tieToward(other) {
    return this.person && !this.file && other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  /** 全图里指到一个人：他的线都粗一点 */
  warm(name) {
    for (const tie of this.tie) tie.hot.to(name && (tie.a === name || tie.b === name) ? 1 : 0)
    if (this.size) this.wake()
  }

  point(tie, near) {
    const { say } = this
    const ok = tie && !this.file && this.open.target === 1 && tie.pale.target === 0
    for (const other of this.tie) other.hot.to(ok && other === tie ? 1 : 0)
    if (this.size) this.wake()
    if (!ok) return say.classList.remove('shown')
    const [, title, text] = say.children
    title.textContent = `${tie.a}和${tie.b}`
    text.textContent = tie.summary
    this.strip(say, 57, 10)
    const points = Array.from({ length: 25 }, (_, i) => pointOn(tie.curve, (i + 1) / 26))
    const avoid = [...[...this.face.keys()].map(name => ({ box: this.faceBox(name), cost: 9 })), ...[this.brand, this.nav].map(e => ({ box: [e.offsetLeft, e.offsetTop, e.offsetLeft + e.offsetWidth, e.offsetTop + e.offsetHeight], cost: 6 }))]
    const { left, top } = placeCaption({ points, avoid, near, size: [say.offsetWidth, say.offsetHeight], view: this.size.slice(0, 2), gaps: [10, 20, 34, 52, 76, 108, 150, 200, 260] })
    say.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`
    say.classList.add('shown')
  }

  // ---------- 档案 ----------

  /** 写一份档案：左边一张是他和基础档案，右边一张是他的事，接着是他的关系。same：只是重排，还是同一份 */
  write(name, same = false) {
    const me = this.people.get(name)
    const bio = BIOS[name]
    const read = readingOf('autonomy', name, same)
    const row = (person, tie, href, nation) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(person, true), make('b', { textContent: person.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), onward()))
    const inside = this.tiesOf(name).map(tie => {
      const other = this.people.get(tie.a === name ? tie.b : tie.a)
      return row(other, tie, this.href({ person: other.name, file: true }))
    })
    const beyond = this.data.outside.filter(tie => tie.a === name).sort((a, b) => a.strength - b.strength)
      .map(tie => row({ name: tie.b, face: tie.face }, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    const lists = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const facts = factsOf(bio)
    const rough = fileOut(this.layout)
    const list = make('div', { className: 'list', role: 'region', ariaLabel: `${name}的档案`, tabIndex: 0 }, ...(facts && rough.phone ? [facts] : []), ...(bio ? [storyOf(bio, this.data, BIOS._words)] : []), ...lists)
    const more = make('button', { className: 'more', type: 'button', tabIndex: -1, ariaHidden: 'true', hidden: true }, draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16 }, draw('path', { d: 'M3 6l5 5 5-5' })))
    const who = make('div', { className: 'who' }, make('h2', { textContent: name, tabIndex: -1 }), ...(me.real ? [make('b', {}, ...me.real.split(/(?<=·)/).flatMap((part, i) => (i ? [make('wbr'), part] : [part])))] : []), make('p', { textContent: me.why }), ...(facts && !rough.phone ? [facts] : []))
    const page = {
      person: name, list, who, more,
      card: make('div', { className: 'card' }, make('canvas'), who),
      sheet: make('div', { className: 'sheet' }, make('canvas'), list, more),
      hex: this.hex(me),
      pins: [0, 1, 2].map(() => make('i', { className: 'pin' })),
      side: new Run(1, SWAP),
      going: null,
    }
    page.element = make('section', { className: 'page' }, page.card, page.sheet, page.hex, ...page.pins)
    page.element.classList.toggle('phone', rough.phone)
    for (const key of ['row', 'pad', 'side', 'text']) page.element.style.setProperty(`--${key}`, `${rough[key]}px`)
    const fold = bio && foldRows({ rows: [...inside, ...beyond], read, groups: lists, arrow: onward(), opened: () => this.edges(page) })
    if (fold) list.append(fold)
    this.sheets.prepend(page.element)
    // 先按纸的宽排一遍，量出字有多高，再定两张纸各多高
    const lay = place => {
      for (const part of ['card', 'sheet']) { const { left, top, width, height } = place[part]; Object.assign(page[part].style, { left: `${left}px`, top: `${top}px`, width: `${width}px`, height: `${height}px` }) }
    }
    lay(rough)
    const place = page.place = fileOut(this.layout, { who: who.offsetHeight, want: list.scrollHeight })
    lay(place)
    const { paper } = this.images
    const { u } = this.layout
    for (const [part, seed] of [['card', 141], ['sheet', 233]]) {
      const { width, height } = place[part]
      if (paper?.ready) sheet(page[part].firstChild, { width, height, margin: 34 * u, ratio: this.wants.ratio, paper, seed: seed + ORDER.indexOf(name) * 17, u, shadow: .62 })
    }
    const { card, sheet: right } = place
    ;[[card.left + card.width * .5, card.top + 15 * u], [right.left + 18 * u, right.top + 13 * u], [right.left + right.width - 20 * u, right.top + 13 * u]].forEach(([x, y], i) => Object.assign(page.pins[i].style, { left: `${x}px`, top: `${y}px` }))
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { read.top = list.scrollTop; this.edges(page) }, { passive: true })
    more.addEventListener('click', () => list.scrollBy({ top: list.clientHeight * .6, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
    this.edges(page)
    return page
  }

  /** 单子上下还有没有：有就那一边淡出 */
  edges({ list, more }) {
    const rest = list.scrollHeight - list.clientHeight - list.scrollTop
    list.toggleAttribute('data-more-above', list.scrollTop > 2)
    list.toggleAttribute('data-more-below', rest > 2)
    more.hidden = rest <= 2
  }

  // ---------- 炉火 ----------

  /** 停在活动室里才烧；开场、收场、看档案时不烧，露出底下静止的那一格。系统要减少动态时一直静止 */
  kindle() {
    const { flame, glow, layout } = this
    const on = !this.gone && !this.reducedMotion.matches && this.open.target === 1 && this.open.value === 1 && this.filed.value === 0
    const sheet = on && this.want(layout.tall ? 'fire-tall' : 'fire-wide').sheet
    const lit = Boolean(sheet)
    flame.classList.toggle('lit', lit)
    glow.classList.toggle('lit', lit)
    if (!lit) { cancelAnimationFrame(this.burning); this.burning = 0; return }
    if (this.burning) return
    const { cell: [w, h] } = layout.fire
    if (flame.width !== w || flame.height !== h) Object.assign(flame, { width: w, height: h })
    const context = flame.getContext('2d')
    let start = 0
    let shown = -1
    const burn = now => {
      start ||= now
      const frame = (FIRE.still + Math.floor((now - start) / 1000 * FIRE.fps)) % FIRE.heat.length          // 从静止的那一格接着烧
      if (frame !== shown) {
        shown = frame
        context.globalCompositeOperation = 'copy'
        context.drawImage(sheet, frame % FIRE.across * w, Math.floor(frame / FIRE.across) * h, w, h, 0, 0, w, h)
        glow.style.opacity = FIRE.heat[frame]
      }
      this.burning = requestAnimationFrame(burn)
    }
    this.burning = requestAnimationFrame(burn)
  }

  // ---------- 每一帧 ----------

  wake() {
    if (!this.gone) this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    let busy = [this.open, this.filed, this.page?.side, ...this.leaving.map(page => page.going)].map(part => part?.step(seconds)).some(Boolean)
    for (const { pale, lift } of this.face.values()) for (const spring of [pale, lift]) busy = spring.step(seconds) || busy
    for (const tie of this.tie) {
      for (const spring of [tie.pale, tie.lit, tie.hot, tie.calm]) busy = spring.step(seconds) || busy
      if (tie.shake < SHAKE) { tie.shake = Math.min(SHAKE, tie.shake + seconds); busy = true }
    }
    this.drop()
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  /** 退完的档案扔掉 */
  drop() {
    this.leaving = this.leaving.filter(page => page.going.value < 1 || page.element.remove())
    if (this.page && !this.file && this.filed.value === 0) { this.page.element.remove(); this.page = null }
  }

  apply() {
    if (!this.size) return
    const now = this.open.value * OPENING
    const { u } = this.layout
    this.city.style.opacity = smooth(0, .12, now)
    this.wipe(clamp01((now - .05) / .55))
    const shown = smooth(1.15, 1.40, now)
    this.brand.style.clipPath = shown < 1 ? `inset(-40px ${(1 - shown) * 100}% -40px -40px)` : ''
    this.nav.style.opacity = shown

    const filed = this.filed.value * FILE
    this.shade.style.opacity = smooth(0, .25, filed)
    this.shade.style.visibility = filed ? 'visible' : 'hidden'
    this.sheets.style.visibility = filed || this.file ? 'visible' : 'hidden'          // 一打开就要能接焦点，等不到动起来

    for (const [name, { link, veil, order, pale, lift }] of this.face) {
      const down = settle((now - .42 - order * .03) / .16)
      const taken = this.page?.person === name ? 1 - smooth(0, .09, filed) : 1
      link.style.opacity = Math.min(1, down * 1.6) * taken
      veil.style.opacity = pale.value * .68
      link.style.scale = mix(1.12, 1, down) * mix(1, 1.1, lift.value)
    }
    this.ties.style.opacity = 1 - smooth(0, .22, filed)
    for (const tie of this.tie) this.cord(tie, now, u)
    if (this.page) this.lay(this.page, filed)
    for (const page of this.leaving) this.lay(page, filed)
    this.kindle()
  }

  /** 干刷从左往右把房间擦出来；倒着走就是从右往左擦掉 */
  wipe(amount) {
    if (amount === this.wiped || this.full.blank) return
    this.wiped = amount
    const { room, full } = this
    const context = room.getContext('2d')
    context.globalCompositeOperation = 'copy'
    context.drawImage(full, 0, 0)
    if (amount >= 1) return
    const edge = this.images['brush-edge']
    const mask = this.mask ??= document.createElement('canvas')
    const [w, h] = [Math.ceil(room.width / 2), Math.ceil(room.height / 2)]
    if (mask.width !== w || mask.height !== h) Object.assign(mask, { width: w, height: h })
    const wide = h * 700 / 450
    const front = mix(-wide, w, amount)
    const ink = mask.getContext('2d')
    ink.clearRect(0, 0, w, h)
    if (front > 0) ink.fillRect(0, 0, front + 1, h)
    if (edge?.ready) ink.drawImage(edge, front, 0, wide, h)
    context.globalCompositeOperation = 'destination-in'
    context.drawImage(mask, 0, 0, room.width, room.height)
  }

  /** 一根线：长到哪、抖多少、多粗、褪没褪 */
  cord(tie, now, u) {
    const { button, paths: [fall, dull, base, body, turn, hit], cord, pins } = tie
    const grown = smooth(tie.starts, tie.starts + GROW, now)
    const since = now - tie.starts - GROW
    const wave = t => Math.cos(t / SHAKE * Math.PI * 6) * (1 - t / SHAKE) ** 2
    const opening = this.open.target === 1 && this.open.value < 1 && since > -GROW && since < SHAKE ? (since < 0 ? smooth(-GROW, 0, since) : wave(since)) * 7 * u : 0
    const picked = tie.shake < SHAKE ? Math.sin(tie.shake / SHAKE * Math.PI * 6) * (1 - tie.shake / SHAKE) ** 1.5 * 5 * u * tie.calm.value : 0
    const [a, q, z] = tie.curve
    const long = Math.hypot(z[0] - a[0], z[1] - a[1]) || 1
    const off = (opening + picked) * 2 * Math.min(1, long / (160 * u))
    const curve = [a, [q[0] - (z[1] - a[1]) / long * off, q[1] + (z[0] - a[0]) / long * off], z]
    const d = grown > .002 ? piece(curve, tie.from ? 1 - grown : 0, tie.from ? 1 : grown) : ''
    if (d !== tie.drawn) { tie.drawn = d; for (const path of [fall, dull, base, body, turn, hit]) path.setAttribute('d', d) }
    button.style.setProperty('--w', `${(tie.wide * (1 + .2 * tie.lit.value) * (1 + .6 * tie.hot.value)).toFixed(2)}px`)
    const red = 1 - tie.pale.value
    cord.style.opacity = red
    dull.style.opacity = tie.pale.value
    fall.style.opacity = mix(.25, 1, red)
    pins[tie.from].style.opacity = smooth(tie.starts - .06, tie.starts, now) * red
    pins[1 - tie.from].style.opacity = smooth(tie.starts + GROW - .03, tie.starts + GROW + .03, now) * red
  }

  /** 两张纸各在哪：从墙上取下来长大、从右边进来；档案里换人时从两边进、往两边退 */
  lay(page, filed) {
    const { card, sheet: right, hex } = page.place
    const { seats, paperWidth, paperHeight, hex: small, width, u } = this.layout
    const beside = page.side.value * SWAP
    const gone = page.going ? page.going.value * SWAP_OUT : 0
    const fly = ease(filed / .40)
    const come = settle((filed - .12) / .38)
    const aside = page.side.value === 1 ? 1 : settle((beside - .26) / .32)
    const away = smooth(.08, .32, gone)
    const words = Math.min(smooth(.45, .75, filed), page.side.value === 1 ? 1 : smooth(.52, .80, beside)) * (1 - smooth(0, .12, gone))
    const [x, y] = seats.get(page.person)
    const lifted = 1.1
    const out = (1 - aside + away) * (card.left + card.width + 60 * u)
    const sx = mix(paperWidth * lifted / card.width, 1, fly)
    const sy = mix(paperHeight * lifted / card.height, 1, fly)
    const cx = mix(x, card.left + card.width / 2, fly) - out
    const cy = mix(y, card.top + card.height / 2, fly)
    page.card.style.transform = `translate(${cx - card.left - card.width / 2}px, ${cy - card.top - card.height / 2}px) scale(${sx}, ${sy})`
    page.card.style.opacity = page.hex.style.opacity = smooth(0, .07, filed)
    const size = mix(small * lifted, hex.size, fly)
    page.hex.style.transform = `translate(${mix(x, hex.x, fly) - out}px, ${mix(y - 12 * u * lifted, hex.y, fly)}px) translate(-50%, -50%) scale(${size / 200})`
    const far = width - right.left + 60 * u
    page.sheet.style.transform = `translateX(${(1 - come + 1 - aside + away) * far}px)`
    page.who.style.opacity = words
    const { list, more } = page
    more.style.opacity = words
    if (words < 1) {          // 几刷子把字刷出来；上下还有内容的那一边照样淡出，刷完才不会突然变一下
      const [above, below] = ['above', 'below'].map(side => list.hasAttribute(`data-more-${side}`))
      const at = mix(-60, 101, words)
      Object.assign(list.style, {
        maskImage: `linear-gradient(${above ? 'transparent 4px, #000 40px' : '#000 0'}, ${below ? '#000 calc(100% - 56px), transparent calc(100% - 4px)' : '#000 100%'}), linear-gradient(#000, #000), url("${art('brush-edge')}")`,
        maskRepeat: 'no-repeat', maskComposite: 'intersect, add, add', maskSize: `100% 100%, ${Math.max(0, at)}% 100%, 60% 100%`, maskPosition: `0 0, 0 0, ${at / .4}% 0`,
      })
    } else if (list.style.maskImage) for (const key of ['maskImage', 'maskRepeat', 'maskComposite', 'maskSize', 'maskPosition']) list.style[key] = ''
    page.pins.forEach((pin, i) => {
      const press = Math.min(settle((filed - .75 - i * .03) / .16), page.side.value === 1 ? 1 : settle((beside - .62 - i * .02) / .12)) * (1 - smooth(0, .08, gone))
      pin.style.opacity = clamp01(press * 2)
      pin.style.scale = mix(1.7, 1, press)
    })
  }
}
