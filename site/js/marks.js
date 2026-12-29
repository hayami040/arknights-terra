// 热点：一个地方的人、线、国家，做成盖在画上的真链接和按钮。画里已经有的东西这里都不再画，
// 只在指到时补一层亮线，再告诉 stage 谁不退后、哪一国发亮。
//
// 所有位置都用图上像素写，整个容器一起缩放到画停稳的样子。

import { hexagon } from './shapes.js'
import { FAR } from './stage.js'

const SVG = 'http://www.w3.org/2000/svg'
const OPEN_AFTER = 110        // 停留一会儿才算指到，路过不触发（毫秒）
const CLOSE_AFTER = 180       // 移出一会儿才算离开，好让鼠标走到旁边的字上

/**
 * 每个地方自己的地址。人也写进地址，链接本身就说清楚要去看谁；org 是推进了哪座建筑，file 是打开了他的档案；
 * sheet 是一份档案分好几张时翻到哪张，只在档案打开时有；spot 是打开了哪座普通建筑的简单档案，和别的不同时有
 */
export function addressOf(place, person, org, file, spot, sheet) {
  if (place === FAR) return './'
  if (spot) return `?n=${place}&b=${encodeURIComponent(spot)}`
  return `?n=${place}${org ? `&o=${org}` : ''}${person ? `&p=${encodeURIComponent(person)}` : ''}${file ? '&f=1' : ''}${file && sheet ? `&s=${encodeURIComponent(sheet)}` : ''}`
}

/** 顺着朝画外的线走，那句话怎么写。对方不在画面里，得说出他是谁 */
export function roadName(tie, atlas) {
  return `去${atlas.places[tie.home].name}找${tie.b}`
}

const make = (tag, props = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), props)
  element.append(...children)
  return element
}

const makeSvg = (tag, attributes = {}, ...children) => {
  const element = document.createElementNS(SVG, tag)
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value)
  element.append(...children)
  return element
}

const setBox = (element, [left, top, right, bottom]) => {
  Object.assign(element.style, { left: `${left}px`, top: `${top}px`, width: `${right - left}px`, height: `${bottom - top}px` })
}

export class Marks {
  /**
   * onActive(mark, point)：指到或聚焦的东西变了；mark 是 { kind, ... } 或 null，point 是鼠标在哪
   * onIntent(place)：可能要去这一国，先取图
   */
  constructor({ container, atlas, orgs = {}, spots = null, onActive, onIntent }) {
    Object.assign(this, { container, atlas, orgs, spots, onActive, onIntent })       // spots：普通建筑的简单档案，见 places.js
    this.marks = new Map()      // 元素 → 它代表什么
    this.nearing = null         // 鼠标正在谁上面
    this.pointed = null         // 停够了时间，算指到了谁
    this.active = null          // 正亮着谁：指到的，或者焦点所在的
    this.pinned = null          // 触屏在远景里点亮的那条线，见 pin()
    this.timer = 0
    this.intentTimer = 0

    this.pointer = [NaN, NaN]   // 鼠标最后在哪
    this.ignored = null         // 画面换了、鼠标没动时，它底下碰巧是谁不算指到

    addEventListener('pointermove', event => { this.pointer = [event.clientX, event.clientY] }, { capture: true, passive: true })
    container.addEventListener('pointermove', event => this.pointerMoved(event))
    container.addEventListener('pointerout', event => this.pointerMoved(event, true))
    container.addEventListener('focusin', event => this.focusMoved(event))
    container.addEventListener('focusout', () => queueMicrotask(() => this.refresh()))
  }

  // ---------- 搭 ----------

  build(place) {
    this.clear()
    const own = this.atlas.places[place]
    this.place = place
    const section = make('section')
    this.heading = make('h1', { tabIndex: -1, textContent: own.name })       // 只给读屏；刚进来时焦点先落在这里
    section.append(this.heading)
    for (const nation of own.nations ?? []) section.append(this.nationMark(nation))
    for (const org of Object.values(this.orgs)) if (org.place === place) section.append(this.buildingMark(org))
    this.addSpots(place, section)
    for (const person of own.people) {
      section.append(this.personMark(person, own))
      // 线跟在它起头的那个人后面：按 Tab 时先到人，再到他的线
      for (const tie of own.ties.filter(t => t.a === person.name)) section.append(this.tieMark(tie))
    }
    this.container.dataset.place = place
    this.container.replaceChildren(section)
    this.ignored = this.pointer.join()
  }

  /** 普通建筑的热点，排在次级势力后面、人前面。它们的数据来晚了，也从这里补上 */
  addSpots(place, section = this.container.firstElementChild) {
    if (this.place !== place || !this.spots || section.querySelector('.spot')) return
    const links = this.spots.linksOf(place, this.atlas.size).map(({ id, link }) => {
      link.classList.add('spot')
      return this.register(link, { kind: 'spot', spot: id })
    })
    const last = [...section.querySelectorAll('.building')].at(-1) ?? this.heading
    last.after(...links)
  }

  /** 上面盖了东西（简单档案开着）：谁也不亮，等收起来再说 */
  rest() {
    clearTimeout(this.timer)
    this.nearing = null
    this.pointed = null
    this.ignored = this.pointer.join()
    this.activate(null)
  }

  clear() {
    clearTimeout(this.timer)
    this.container.replaceChildren()
    this.marks.clear()
    this.place = null
    this.nearing = null
    this.pointed = null
    this.pinned = null
    this.activate(null)
  }

  /** 画停稳后摆在哪 */
  arrange({ scale, left, top }) {
    const [width, height] = this.atlas.size
    Object.assign(this.container.style, { width: `${width}px`, height: `${height}px`, transform: `translate(${left}px, ${top}px) scale(${scale})` })
    this.container.style.setProperty('--scale', scale)
  }

  register(element, mark) {
    this.marks.set(element, { ...mark, element })
    return element
  }

  picture(...children) {
    const [width, height] = this.atlas.size
    return makeSvg('svg', { viewBox: `0 0 ${width} ${height}`, width, height, 'aria-hidden': 'true' }, ...children)
  }

  nationMark(nation) {
    const drawing = this.picture(
      makeSvg('path', { class: 'area', d: nation.area }),
      makeSvg('path', { class: 'outline', d: nation.outline }),
    )
    const link = make('a', { className: 'nation', href: addressOf(nation.id) }, drawing)
    link.setAttribute('aria-label', nation.name)
    setBox(link, nation.label)                           // 链接本身只占国名那一块，焦点框套在它外面
    Object.assign(drawing.style, { left: `${-nation.label[0]}px`, top: `${-nation.label[1]}px` })
    return this.register(link, { kind: 'nation', place: nation.id, path: new Path2D(nation.area) })
  }

  /** 能推进去的建筑：名字底下画着它的徽记，指到时轮廓亮起来 */
  buildingMark(org) {
    const { file, at: [x, y], width } = org.badge
    const drawing = this.picture(
      makeSvg('path', { class: 'area', d: org.outline }),
      makeSvg('path', { class: 'under', d: org.outline }),
      makeSvg('path', { class: 'outline', d: org.outline }),
      makeSvg('rect', { class: 'area', x: org.label[0], y: org.label[1], width: org.label[2] - org.label[0], height: y + width * .3 - org.label[1] }),
      ...(org.write ? [this.writtenName(org)] : []),
      makeSvg('image', { class: 'badge', href: file, x: x - width / 2, y: y - width / 2, width, height: width }),
    )
    const link = make('a', { className: 'building', href: addressOf(org.place, null, org.id) }, drawing)
    link.setAttribute('aria-label', `进入${org.city}`)
    setBox(link, org.label)                              // 链接自己占名字那一块，读屏软件找得到；点得到的是整块园区
    Object.assign(drawing.style, { left: `${-org.label[0]}px`, top: `${-org.label[1]}px` })
    return this.register(link, { kind: 'building', place: org.id, path: new Path2D(org.outline) })
  }

  /** 近景图上没有写名字的建筑，名字由网页写上去，样子照图里的城名 */
  writtenName({ city, label: [left, top, right, bottom] }) {
    const words = makeSvg('text', { class: 'name', x: (left + right) / 2, y: (top + bottom) / 2, 'text-anchor': 'middle', 'dominant-baseline': 'central' })
    words.textContent = city
    return words
  }

  personMark(person, own) {
    const ties = own.ties.filter(t => t.a === person.name || t.b === person.name)
    const [left, top, right, bottom] = person.head
    const width = right - left
    const height = bottom - top
    const ring = makeSvg('svg', { viewBox: `0 0 ${width} ${height}`, width, height, 'aria-hidden': 'true' },
      ...['under', 'over'].map(name => makeSvg('path', { class: name, d: hexagon([0, 0, width, height]) })))
    const element = person.home
      ? make('a', { className: 'person', href: addressOf(person.home, person.name) }, ring)
      : make('button', { className: 'person', type: 'button' }, ring)
    const home = person.home ? `，${this.atlas.places[person.home].name}` : ''
    element.setAttribute('aria-label', person.name + home)
    element.setAttribute('aria-description', ties.map(t => `和${t.a === person.name ? t.b : t.a}：${t.summary}`).join('；'))
    setBox(element, [left, top, right, Math.max(bottom, person.label[3])])
    return this.register(element, {
      kind: 'person', name: person.name, place: person.home, ties,
      names: new Set([person.name, ...ties.flatMap(t => [t.a, t.b])]),
    })
  }

  tieMark(tie) {
    const element = tie.home
      ? make('a', { className: 'tie', href: addressOf(tie.home, tie.b) })
      : make('button', { className: 'tie', type: 'button' })
    const stroke = {}
    const drawing = this.picture()
    if (tie.fade) {
      // 朝画外的线越走越淡，和画里一样
      const id = `fade-${tie.a}-${tie.b}`
      const [x1, y1, x2, y2] = tie.fade
      drawing.append(makeSvg('linearGradient', { id, gradientUnits: 'userSpaceOnUse', x1, y1, x2, y2 },
        makeSvg('stop', { offset: 0, class: 'full' }), makeSvg('stop', { offset: 1, class: 'none' })))
      stroke.style = `stroke: url(#${id})`
    }
    for (const name of ['halo', 'glow', 'core']) drawing.append(makeSvg('path', { class: name, d: tie.lit, ...stroke }))
    drawing.append(makeSvg('path', { class: 'hit', d: tie.path }))
    element.append(drawing)
    const goes = tie.home ? `。${roadName(tie, this.atlas)}` : ''
    element.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}${goes}`)
    return this.register(element, { kind: 'tie', tie, place: tie.home, ties: [tie], names: new Set([tie.a, tie.b]) })
  }

  // ---------- 指到、聚焦 ----------

  markAt(target) {
    const element = target instanceof Element ? target.closest('.nation, .building, .spot, .person, .tie') : null
    return this.marks.get(element) ?? null
  }

  pointerMoved(event, leaving = false) {
    if (event.pointerType === 'touch') return             // 触屏没有悬停，点一下由 click 管
    const point = [event.clientX, event.clientY]
    if (this.ignored === point.join()) return
    this.ignored = null
    const mark = this.markAt(leaving ? event.relatedTarget : event.target)
    if (mark === this.nearing) return
    this.nearing = mark
    clearTimeout(this.timer)
    if (mark === this.pointed) return
    this.timer = setTimeout(() => {
      this.pointed = mark
      this.refresh(point)
    }, mark ? OPEN_AFTER : CLOSE_AFTER)
  }

  /** 鼠标走到线旁边那行字上时，线还算指着 */
  hold() {
    clearTimeout(this.timer)
  }

  release() {
    clearTimeout(this.timer)
    this.nearing = null
    this.timer = setTimeout(() => {
      this.pointed = null
      this.refresh()
    }, CLOSE_AFTER)
  }

  /** 键盘把焦点挪过来了：鼠标还停在别处也听键盘的，等鼠标真的再动才重新算它指着谁 */
  focusMoved(event) {
    if (event.target.matches(':focus-visible')) {
      clearTimeout(this.timer)
      this.nearing = null
      this.pointed = null
      this.ignored = this.pointer.join()
    }
    this.refresh()
  }

  /** 触屏没有悬停：远景里点一条线，让它一直亮着，点别处才灭 */
  pin(mark) {
    this.pinned = mark
    mark.element.focus({ preventScroll: true })
    this.refresh()
  }

  /** 现在该亮谁：鼠标指着的优先，其次是焦点所在 */
  refresh(point) {
    this.activate(this.pointed ?? this.focusedMark(), point)
  }

  focusedMark() {
    const mark = this.marks.get(document.activeElement)
    if (!mark) return null
    // 远景里用鼠标点过、退回来的那一国不该一直亮着；近景里点一个人就是要看他的线
    return this.place !== FAR || mark === this.pinned || mark.element.matches(':focus-visible') ? mark : null
  }

  activate(mark, point) {
    if (mark === this.active) return
    this.active = mark
    for (const other of this.marks.values()) {
      const lit = other === mark || (other.kind === 'tie' && Boolean(mark?.ties?.includes(other.tie)))
      other.element.classList.toggle('lit', lit)
    }
    // 鼠标指到的已经停够了时间；键盘一路 Tab 过去的也等一会儿，路过的不白取图
    clearTimeout(this.intentTimer)
    if (mark?.place) this.intentTimer = setTimeout(() => this.onIntent(mark.place), mark === this.pointed ? 0 : OPEN_AFTER)
    this.onActive(mark, point)
  }

  // ---------- 别处要用的 ----------

  elementFor({ place, person, org, spot }) {
    const all = [...this.marks.values()]
    if (spot) return all.find(m => m.kind === 'spot' && m.spot === spot)?.element ?? this.heading
    if (org) return all.find(m => m.kind === 'building' && m.place === org)?.element ?? this.heading
    return all.find(m => person && m.kind === 'person' && m.name === person)?.element
      ?? all.find(m => m.kind === 'nation' && m.place === place)?.element
      ?? this.heading
  }
}
