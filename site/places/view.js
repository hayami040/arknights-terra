// 一座普通建筑的简单档案。点近景上的一座城，镜头往它跟前靠一点，人和线退掉，四周沉进夜色，
// 它的名字从地上移到旁边，底下出一段介绍。全站的建筑档案都是这一副样子。
//
// 画面叠在原来的画布上，同时拿着这一国的无字底图和成品图：放大、退回都在同一层里一起缩放，
// 头像、线和国名在缩回途中就地淡出、淡回，停稳对齐以后再无声交给底下的画布，不会重影或跳变。
// 位置都用图上像素写（3200×2000）；frame() 给出近景停稳时怎么摆 { scale, left, top }。

import { Run, Spring, clamp01, mix, smooth } from '../js/motion.js'
import { compose } from './layout.js'

const PUSH = 7.2                      // 推进去、换一座的快慢，约 0.7 秒走完
const PULL = 8.2                      // 退回近景的快慢，略利落一点，约 0.95 秒落稳
const TURN = 13                       // 换一座建筑时，字退下去、再出来的快慢
const HANDOFF = 0.14                  // 落稳对齐以后，把画面交还底下画布和热点的淡出时间（秒）
const WIDTHS = [1600, 2400, 3200]
const CACHE = ['localhost', '127.0.0.1'].includes(location.hostname) ? 'no-store' : 'default'
const PATIENCE = 300                  // 底图还没取到时最多等多久再开场（毫秒）。平时几十毫秒就到；等太久，点下去像没反应
const POOL_UNIT = 100                 // 那团光画的时候半径是 100 像素，用时再放大，见 places.css 的 .light
const SIDES = ['left', 'right', 'below']

const make = (tag, props = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), props)
  element.append(...children)
  return element
}

/** 直接到位，不走过程 */
const land = part => (part.finish ? part.finish() : part.set(part.target))

/** 一组一起动的弹簧：镜头是 left、top、scale，光是 x、y、rx、ry */
class Springs {
  constructor(names, speed) {
    this.springs = names.map(name => [name, new Spring(0, speed)])
  }

  to(goal) {
    for (const [name, spring] of this.springs) spring.to(goal[name])
  }

  set(goal) {
    for (const [name, spring] of this.springs) spring.set(goal[name])
  }

  step(seconds) {
    return this.springs.map(([, spring]) => spring.step(seconds)).some(Boolean)
  }

  finish() {
    for (const [, spring] of this.springs) spring.set(spring.target)
  }

  get value() {
    return Object.fromEntries(this.springs.map(([name, spring]) => [name, spring.value]))
  }
}

/**
 * root：放在哪个元素里；data：data/places/<国>.json；href({ spot })：档案和近景的地址；
 * frame()：近景停稳时怎么摆；picture(宽)：那张底图的地址；reducedMotion：系统要不要减少动态效果。
 */
export function mount(options) {
  return new PlaceView(options)
}

class PlaceView {
  constructor(options) {
    Object.assign(this, options)
    this.width = 0
    this.height = 0
    this.density = 1
    this.id = null                    // 该看哪一座
    this.loaded = false               // 底图和成品图取到没有
    this.entering = false
    this.exiting = false
    this.onExit = null
    this.fadeTimer = 0
    this.addresses = []               // 为这张底图/成品图建的 blob 地址，换图或销毁时释放
    this.written = null               // 字现在写的是哪一座；换的时候，旧的字退完才换
    this.open = new Spring(0, PUSH)   // 0 是近景原样，1 是靠到跟前
    this.words = new Spring(0, TURN)
    this.spotCamera = new Springs(['left', 'top', 'scale'], PUSH)       // 建筑打开态自己的镜头；换一座时平滑移过去
    this.camera = { value: null }
    Object.defineProperty(this.camera, 'value', { get: () => this.cameraValue() })
    this.pool = new Springs(['x', 'y', 'rx', 'ry'], PUSH)
    this.dusk = new Springs(SIDES, PUSH)        // 字在哪一边，那一边就沉得更深
    this.lift = new Spring(0, TURN)             // 提亮过的那一张显出几成。本来画得暗的几座才有
    this.handoff = new Run(1, HANDOFF, HANDOFF) // 退回落稳后把画面交给底下画布和热点的淡出进度
    this.moving = [this.open, this.words, this.spotCamera, this.pool, this.dusk, this.lift, this.handoff]
    this.before = 0
    this.build()
  }

  build() {
    const { root, data } = this
    this.veil = make('div', { className: 'veil' })
    this.image = make('img', { className: 'ground', alt: '', draggable: false })
    this.bright = make('img', { className: 'ground bright', alt: '', draggable: false, hidden: true })      // 同一张底图，提亮过的，只淡入淡出：逐帧改亮度的话，每帧都要把整张大图重画
    this.ink = make('img', { className: 'ground ink', alt: '', draggable: false })                          // 同一国的成品图（含头像、线、国名、地名），随镜头一起缩放，避免退回时重影
    this.pictures = make('div', { className: 'pictures' }, this.image, this.bright, this.ink)
    this.edges = make('div', { className: 'edges' })
    this.scene = make('div', { className: 'scene' }, this.pictures, this.edges)
    this.light = make('div', { className: 'light' })
    this.dusks = SIDES.map(side => make('div', { className: `dusk ${side}` }))
    this.title = make('h2', { tabIndex: -1 })
    this.what = make('p', { className: 'what' })
    this.text = make('div', { className: 'text' })
    this.text.setAttribute('role', 'region')
    this.text.addEventListener('scroll', () => this.markMore(), { passive: true })
    this.entry = make('article', { className: 'entry' }, this.title, this.what, this.text)
    this.leave = make('a', { className: 'leave', href: this.href({}) })
    this.leave.innerHTML = '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg>'
    this.leave.append(`回到${data.name}`)
    this.others = make('nav', { className: 'others' })
    this.others.setAttribute('aria-label', `${data.name}的其他地方`)
    this.links = new Map(data.places.map(({ id, name, label, box }) => {
      const link = make('a', { textContent: name, href: this.href({ spot: id }) })
      this.others.append(link)
      const [l, t, r, b] = label ?? [box[0], box[3], box[2], box[3] + 40]
      return [id, { link, x: (l + r) / 2, y: (t + b) / 2 }]
    }))
    root.append(this.veil, this.scene, this.light, ...this.dusks, this.entry, this.others, this.leave)
  }

  // ---------- 外面叫的 ----------

  /** 看哪一座。已经开着时是换一座：镜头直接移过去，字先退再出 */
  show(spot) {
    if (spot === this.id) return
    this.id = spot
    if (this.open.value === 0) {
      this.write()
      this.spotCamera.set(this.layout.camera)
      this.pool.set(this.layout.pool)
      this.dusk.set(this.layout.dusk)
    } else this.words.to(0)
    this.aim()
    this.wake()
  }

  /** instant：不推镜头，直接就是打开的样子（刷新、直接打开网址）。底图没取到就先等一小会；还不到，字先出来，图到了再淡进来 */
  enter(instant = false) {
    clearTimeout(this.fadeTimer)
    this.exiting = false
    this.onExit = null
    this.open.speed = PUSH
    this.handoff.set(1)
    this.entering = true
    if (this.loaded) this.begin(instant)
    else {
      const enough = new Promise(done => setTimeout(done, PATIENCE))
      Promise.race([this.ready, enough]).then(() => this.entering && this.begin(instant))
    }
  }

  begin(instant) {
    this.entering = false
    this.pictures.classList.toggle('late', !this.loaded)
    const still = this.reducedMotion.matches
    this.open.to(1)
    if ((instant || still) && this.written !== this.id) this.write()
    if (this.written === this.id) this.words.to(1)
    this.aim()
    if (instant || still) for (const part of this.moving) land(part)
    if (still) this.fade(1)
    this.wake()
  }

  exit(onDone = null) {
    clearTimeout(this.fadeTimer)
    this.entering = false
    this.onExit = onDone
    if (this.reducedMotion.matches) {
      this.exiting = false
      this.fade(0)
      if (onDone) this.fadeTimer = setTimeout(() => { const done = this.onExit; this.onExit = null; done?.() }, 300)
      return
    }
    this.exiting = true
    this.open.speed = PULL
    this.open.to(0)
    this.words.to(0)
    this.aim()
    this.wake()
  }

  /** 系统要减少动态效果：镜头不动，整层淡入淡出 */
  fade(to) {
    const { style } = this.root
    if (to) {
      style.transition = 'none'
      style.opacity = 0
      void this.root.offsetWidth
    }
    style.transition = 'opacity .28s'
    style.opacity = to
  }

  focus() {
    this.title.focus({ preventScroll: true })
  }

  resize(width, height, density) {
    Object.assign(this, { width, height, density })
    if (!width) return
    this.fetch()
    if (this.id === null) return
    this.write()
    this.aim()
    this.spotCamera.finish()
    this.pool.finish()
    this.paint()
  }

  destroy() {
    cancelAnimationFrame(this.request)
    clearTimeout(this.fadeTimer)
    this.entering = false
    this.exiting = false
    this.onExit = null
    this.file = null
    for (const url of this.addresses) URL.revokeObjectURL(url)
    this.addresses = []
  }

  /** 按对数缩放算当前镜头：进场和退场视觉速度对称，平移沿直线走、不露黑边 */
  cameraValue() {
    const rest = this.frame()
    const aim = this.spotCamera.value
    if (!aim.scale) return rest
    const at = clamp01(this.open.value)
    const scale = rest.scale * (aim.scale / rest.scale) ** at
    const span = aim.scale - rest.scale
    const k = Math.abs(span) > 1e-6 ? (scale - rest.scale) / span : at
    return {
      scale,
      left: mix(rest.left, aim.left, k),
      top: mix(rest.top, aim.top, k),
    }
  }

  // ---------- 摆 ----------

  get place() {
    return this.data.places.find(place => place.id === this.id)
  }

  /** 图按窗口挑一档宽度。靠近以后要放大着看，直接取够大的 */
  fetch() {
    const need = 3200 * this.frame().scale * this.density * 1.6
    const file = this.picture(WIDTHS.find(width => width >= need) ?? WIDTHS.at(-1))
    if (this.file === file) return
    this.file = file
    this.loaded = false
    this.ready = this.load(file).catch(() => {}).then(() => { this.loaded = true })          // 真取不到，也得让人看到字
  }

  /** 本机看每次都重新取（和 js/pictures.js 同理）；在网上看走浏览器缓存 */
  async load(file) {
    const grab = async path => {
      const answer = await fetch(path, { cache: CACHE })
      if (!answer.ok) throw new Error(`没取到 ${path}`)
      return URL.createObjectURL(await answer.blob())
    }
    const [baseUrl, finalUrl] = await Promise.all([grab(file), grab(file.replace('/base-', '/final-'))])
    if (this.file !== file) {
      URL.revokeObjectURL(baseUrl)
      URL.revokeObjectURL(finalUrl)
      return
    }
    const old = this.addresses
    this.addresses = [baseUrl, finalUrl]
    this.image.src = baseUrl
    this.bright.src = baseUrl
    this.ink.src = finalUrl
    await Promise.all([this.image.decode(), this.bright.decode(), this.ink.decode()])
    for (const url of old) URL.revokeObjectURL(url)
    if (this.file === file) this.pictures.classList.add('here')
  }

  /** 写上这一座的字，再照字有多高来摆 */
  write() {
    const { place, entry } = this
    this.title.textContent = place.name
    this.what.textContent = place.what
    this.text.replaceChildren(...place.text.map(words => make('p', { textContent: words })))
    this.text.scrollTop = 0
    this.written = this.id
    this.layout = compose({ width: this.width, height: this.height, place, rest: this.frame(), measure: size => this.measure(size) })
    const { left, top, width, room } = this.layout.entry
    const rest = this.frame()
    const bare = new Set(this.layout.bare ? this.layout.bare.split(' ') : [])
    if (rest.left > 1) bare.add('left')
    if (rest.top > 1) bare.add('top')
    if (rest.left + 3200 * rest.scale < this.width - 1) bare.add('right')
    if (rest.top + 2000 * rest.scale < this.height - 1) bare.add('bottom')
    this.edges.dataset.bare = [...bare].join(' ')
    this.bright.hidden = place.lift <= 1
    this.bright.style.filter = `brightness(${place.lift})`
    this.dusks[SIDES.findIndex(side => this.layout.dusk[side])].style.setProperty('--edge', `${this.layout.edge}px`)
    Object.assign(entry.style, { left: `${left}px`, top: `${top}px`, width: `${width}px`, maxHeight: `${room}px` })
    this.text.setAttribute('aria-label', `${place.name}的介绍`)
    this.markMore()
    this.titleBox = { left, top: top + this.title.offsetTop, height: this.title.offsetHeight }
    this.clearNames()
  }

  /** 字放不下、要滚的时候：哪一头还有内容，那一头就化开，不露出切了一半的行；滚得动才让键盘停上去 */
  markMore() {
    const { scrollTop, clientHeight, scrollHeight } = this.text
    const longer = scrollHeight > clientHeight + 2
    this.text.toggleAttribute('data-more-above', longer && scrollTop > 2)
    this.text.toggleAttribute('data-more-below', longer && scrollTop + clientHeight < scrollHeight - 2)
    if (longer) this.text.tabIndex = 0
    else this.text.removeAttribute('tabindex')
  }

  /** 正文在这个宽度、这个字号下有多高 */
  measure({ width, size }) {
    this.root.style.setProperty('--size', `${size}px`)
    Object.assign(this.entry.style, { width: `${width}px`, maxHeight: 'none' })
    return this.entry.offsetHeight
  }

  /** 镜头、光该去哪 */
  aim() {
    if (!this.width) return
    // 换的时候旧的字还在，新的那座先照旧字的高度估一个，字换上以后再校准
    const layout = this.written === this.id ? this.layout
      : compose({ width: this.width, height: this.height, place: this.place, rest: this.frame(), measure: () => this.entry.offsetHeight })
    this.spotCamera.to(layout.camera)
    this.pool.to(layout.pool)
    this.dusk.to(layout.dusk)
    // 换一座时先退掉旧的那张，字换上的时候（见 write）再显新的
    this.lift.to(this.open.target && this.written === this.id && this.place.lift > 1 ? 1 : 0)
  }

  /** 镜头停稳时，别处的地名压在正文或按钮上、或者出了画面的，都不出现 */
  clearNames() {
    const { entry, camera } = this.layout
    const { offsetLeft, offsetTop, offsetWidth, offsetHeight } = this.leave
    const blocks = [
      [entry.left - 24, entry.top - 24, entry.left + entry.width + 24, entry.top + entry.height + 24],
      [offsetLeft - 8, offsetTop - 8, offsetLeft + offsetWidth + 8, offsetTop + offsetHeight + 8],
    ]
    for (const [id, { link, x, y }] of this.links) {
      link.hidden = false
      const across = link.offsetWidth / 2
      const down = link.offsetHeight / 2
      const [atX, atY] = [x * camera.scale + camera.left, y * camera.scale + camera.top]
      const inside = atX - across > 4 && atY - down > 4 && atX + across < this.width - 4 && atY + down < this.height - 4
      const covered = blocks.some(([l, t, r, b]) => atX + across > l && atX - across < r && atY + down > t && atY - down < b)
      link.hidden = id === this.id || !inside || covered
    }
  }

  // ---------- 每一帧 ----------

  wake() {
    this.request ??= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.request = null
    const seconds = this.before ? Math.min(1 / 24, (time - this.before) / 1000) : 1 / 60
    let busy = this.moving.map(part => part.step(seconds)).some(Boolean)
    if (this.written !== this.id && this.words.value < .05) {
      this.write()
      this.aim()
      if (this.reducedMotion.matches) for (const part of [this.spotCamera, this.pool, this.dusk, this.lift]) land(part)
      if (this.open.target) this.words.to(1)
      busy = true
    }
    if (this.exiting && this.open.value <= .004 && this.handoff.target > 0) {
      this.handoff.to(0)
      busy = true
    }
    if (this.exiting && this.handoff.value === 0) {
      this.open.set(0)
      this.exiting = false
      this.paint()
      this.before = 0
      const done = this.onExit
      this.onExit = null
      done?.()
      return
    }
    this.paint()
    this.before = busy ? time : 0
    if (busy) this.wake()
  }

  paint() {
    if (!this.layout) return
    const at = clamp01(this.open.value)
    const words = this.words.value
    const { left, top, scale } = this.camera.value
    const { x, y, rx, ry } = this.pool.value
    const dusk = this.dusk.value
    const dark = smooth(.12, .88, at)
    const veil = smooth(.01, .45, at)
    const ink = this.reducedMotion.matches ? 0 : 1 - smooth(.02, .36, at)
    this.scene.style.transform = `translate(${left}px, ${top}px) scale(${scale})`
    this.scene.style.opacity = this.reducedMotion.matches ? smooth(0, .9, words) : smooth(0, 1, this.handoff.value)
    this.ink.style.opacity = ink
    this.bright.style.opacity = this.lift.value
    this.edges.style.opacity = veil
    this.veil.style.opacity = veil
    this.light.style.transform = `translate(${x}px, ${y}px) scale(${rx / POOL_UNIT}, ${ry / POOL_UNIT})`
    this.light.style.opacity = dark
    this.dusks.forEach((element, i) => { element.style.opacity = dark * clamp01(dusk[SIDES[i]]) })
    this.leave.style.opacity = smooth(.5, .9, at)
    const shown = smooth(.84, .985, at) * smooth(.1, .9, words)
    for (const element of [this.what, this.text, this.others]) element.style.opacity = shown
    this.paintTitle(at, words, { left, top, scale })
    for (const { link, x: atX, y: atY } of this.links.values()) {
      link.style.transform = `translate(${atX * scale + left}px, ${atY * scale + top}px) translate(-50%, -50%)`
    }
  }

  /** 名字从地图上原来的地方移过来，边走边变大；退回时贴着正在缩回的地名落回去，和成品图合拢。图上没标名的，直接淡出来 */
  paintTitle(at, words, { left, top, scale }) {
    const { title, titleBox } = this
    const { label } = this.data.places.find(place => place.id === this.written)
    if (!label || at > .999) {
      title.style.transform = ''
      title.style.opacity = smooth(.05, .8, words) * smooth(.4, .95, at)
      return
    }
    const small = (label[3] - label[1]) * scale / titleBox.height * 1.28          // 框的高比字高一点
    const fromX = label[0] * scale + left
    const fromY = (label[1] + label[3]) / 2 * scale + top - titleBox.height * small / 2
    const glide = smooth(.18, .96, at)
    title.style.transform = `translate(${mix(fromX - titleBox.left, 0, glide)}px, ${mix(fromY - titleBox.top, 0, glide)}px) scale(${mix(small, 1, glide)})`
    title.style.opacity = smooth(.06, .24, at) * Math.max(smooth(.05, .8, words), this.open.target ? 1 - smooth(.5, 1, at) : 1)
  }
}
