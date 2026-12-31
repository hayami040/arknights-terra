// 沃尔西尼：一盏灯照着城图 → 点一个人，灯移到他身上，连出他的关系 → 翻开他的皮文件夹。
// 外壳（地址、前进后退、Esc、推进来推出去）在 site/js/orgs.js，这里只管画面本身。
//
// 画面上每样东西都由几个弹簧和进度推着走（见 motion.js），点到一半改主意，从当前位置接着去新的地方。

import { placeCaption } from '../../js/caption.js'
import { clamp01, mix, Run, settle, smooth, Spring } from '../../js/motion.js'
import { hexagon } from '../../js/shapes.js'
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { edgeOf, piece, pointOn, route } from '../../js/wires.js'
import { BORDERS, FRAME } from './city.js'
import { Lamp, PICTURES } from './lamp.js'
import { folderFor, layoutFor, shortOf } from './layout.js'
import { LOGOS } from './logos.js'

const SVG = 'http://www.w3.org/2000/svg'
const LONGEST_FRAME = 1 / 24           // 偶尔卡一帧时按这么长算，宁可慢一点，不跳
const HOVER_OPEN = 110                 // 停一会儿才算指到，路过不触发（毫秒）
const HOVER_CLOSE = 160
const OPENING = 1.9                    // 开场几秒
const FILING = 1.1                     // 打开文件夹几秒
// 没有干员头像的人用他那一方的官方徽记，底色取官方名牌里的方块。[底色, 徽记色, 徽记占多宽]
const SIDES = { bellone: ['#3f3e50', '#e6dcd3', 66], saluzzo: ['#242426', '#e6dcd3', 66], rossetti: ['#c9c1b4', '#a8302c', 66], court: ['#8c2f33', '#efe6dc', 50], city: ['#1f447a', '#efe6dc', 50], texas: ['#4a3a22', '#e8c98c', 78] }
// 灯：横、纵、离纸多高、光圈多大、多亮、没照到的地方剩多少。都是地图上的单位
const CLIP = 'M5 20V50a6 6 0 0 0 12 0V12a5 5 0 0 0-10 0V26'          // 回形针：外圈压在相片前面，里圈到纸边就绕到背后去了
const LIGHT = ['x', 'y', 'high', 'pool', 'power', 'rest']
const HOME = [1500, 770, 400, 1640, 1.18, .86]
const PERSON = { high: 250, pool: 1060, power: 1.22, rest: .66 }
const FILED = { high: 520, pool: 1500, power: .10, rest: .50 }
// 开场灯走的路：老城东南角 → 贝洛内 → 萨卢佐 → 罗塞蒂 → 法院 → 市政 → 剧院
const WALK = [[2060, 1390], [1800, 1210], [1760, 930], [1990, 500], [1420, 440], [760, 400], [700, 760], [1050, 800]]
const WALKING = [.15, .98]             // 从第几秒走到第几秒

const KIN = ['bellone', 'saluzzo', 'rossetti']      // 官方地图上，三家地盘里的名牌右下角都有一抹朱红
const PRINT = .66                      // 插在档案里那张城图，地图一格画多大
const CHEVRON = 'M8 26 30 14 52 26V33L30 21 8 33ZM8 42 30 30 52 42V49L30 37 8 49Z'          // 盖子下边压的两道折线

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
const logo = (key, className) => draw('svg', { viewBox: LOGOS[key].viewBox.join(' '), class: className, 'aria-hidden': 'true' }, draw('use', { href: `#families-${key}` }))
/** 沿一串点走到几成，拐弯是圆的 */
const along = (points, t) => {
  const at = clamp01(t) * (points.length - 1)
  const i = Math.min(points.length - 2, Math.floor(at))
  const f = at - i
  const [a, b, c, d] = [points[i - 1] ?? points[i], points[i], points[i + 1], points[i + 2] ?? points[i + 1]]
  return [0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f ** 3))
}

/** 徽章的料子：珐琅面上斜着的一层光；没有徽记的是一枚空白的铁牌 */
const enamel = () => draw('defs', {},
  draw('linearGradient', { id: 'families-sheen', x1: .1, y1: 0, x2: .9, y2: 1 }, ...[[0, '#fff', .26], [.36, '#fff', .04], [.56, '#000', .04], [1, '#000', .36]].map(([offset, colour, opacity]) => draw('stop', { offset, 'stop-color': colour, 'stop-opacity': opacity }))),
  draw('linearGradient', { id: 'families-iron', x1: .15, y1: 0, x2: .8, y2: 1 }, ...[[0, '#565c63'], [.34, '#3b4046'], [.52, '#474c53'], [.7, '#2f3338'], [1, '#24272b']].map(([offset, colour]) => draw('stop', { offset, 'stop-color': colour }))),
  draw('pattern', { id: 'families-brush', width: 100, height: 7, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(-28)' }, ...[[.6, '#fff', .05], [2.1, '#000', .13], [3.4, '#fff', .035], [5.2, '#000', .09], [6.1, '#fff', .06]].map(([y, colour, opacity]) => draw('path', { d: `M0 ${y}H100`, stroke: colour, 'stroke-opacity': opacity, 'stroke-width': .7 }))))

const BIOS = await loadBios('families')

export const mount = options => new Families(options)

class Families {
  /** root 空容器；data 是 site/data/orgs/families.json 加上 placeName；href({ person, file }) 或 href({ place, person }) 给出链接 */
  constructor({ root, data, href, reducedMotion }) {
    Object.assign(this, { root, data, href, reducedMotion })
    this.people = new Map(data.people.map(p => [p.name, p]))
    this.person = null
    this.file = false
    this.frame = 0                     // 不是 0 就是还在动：外面和自测靠它知道停稳了没有
    this.lastTime = 0
    this.open = new Run(0, OPENING, .5)
    this.gone = new Run(0, .4, .25)    // 退出：黑从上往下压
    this.filed = new Run(0, FILING, .6)
    this.page = new Run(1, .26, .2)    // 内页在不在：1 在，0 抽出去了
    this.stretch = new Spring(0, 13)   // 换人时文件夹高矮变了多少像素
    this.fenced = new Spring(1, 16)    // 区界和地盘名
    this.light = Object.fromEntries(LIGHT.map((name, i) => [name, new Spring(HOME[i], 11.5)]))
    this.content = null                // 文件夹里现在写的是谁
    this.paths = new Map()             // 谁 → 他的线怎么绕，见 pathsOf()
    this.build()
  }

  // ---------- 搭 ----------

  build() {
    const { root, data } = this
    root.append(
      draw('svg', { width: 0, height: 0, class: 'stock', 'aria-hidden': 'true' }, ...Object.entries(LOGOS).map(([key, { viewBox, d }]) => draw('symbol', { id: `families-${key}`, viewBox: viewBox.join(' ') }, draw('path', { d, 'fill-rule': 'evenodd' }))), enamel()),
      this.canvas = make('canvas', { className: 'city' }),
      this.fence = make('canvas', { className: 'fence' }),
      this.names = make('div', { className: 'names', ariaHidden: 'true' }),
      this.ties = make('div', { className: 'bonds' }),
      this.rings = draw('svg', { class: 'rings', 'aria-hidden': 'true' }),
      this.plates = make('div', { className: 'plates' }),
      this.veil = make('div', { className: 'veil' }),
      this.sheet = make('article', { className: 'file' }),
      this.say = make('p', { className: 'say', ariaHidden: 'true' }, make('b'), make('span')),
      this.brand = make('h1', { className: 'brand', tabIndex: -1 }, logo('city', 'emblem'), make('span', { textContent: data.name })),
      this.nav = make('nav', { className: 'ways' }),
    )
    this.putBack = make('a', { className: 'leave' }, back(), '合上档案')
    this.leave = make('a', { className: 'leave', href: this.href({ place: data.place }) }, back(), `回到${data.placeName}`)
    this.nav.append(this.putBack, this.leave)
    this.lamp = Lamp.create(this.canvas, () => { this.relight = true; this.wake() }, () => {
      this.lamp = null
      this.useStill()
      if (this.layout) this.resize(this.layout.width, this.layout.height)
    })
    if (!this.lamp) this.useStill()
    const sides = layoutFor(1440, 900).plates
    this.plate = new Map(data.people.map(person => [person.name, this.makePlate(person, sides[person.name])]))
    this.tie = data.ties.map(tie => this.makeTie(tie))
    this.buildFolder()
    this.listen()
  }

  /** 没有显卡画布：一张全暗、一张全亮，亮的那张套一个圆遮罩当灯 */
  useStill() {
    const picture = name => make('img', { src: new URL(`img/city-${name}.webp`, import.meta.url).href, alt: '', width: FRAME[2] - FRAME[0], height: FRAME[3] - FRAME[1] })
    this.still = make('div', { className: 'still' }, make('div', {}, picture('dark')), make('div', { className: 'lit' }, picture('lit')))
    this.canvas.replaceWith(this.still)
    this.canvas = null
  }

  makePlate(person, { side, head, out }) {
    const link = make('a', { className: `plate${head ? ' head' : ''}${out ? ' out' : ''}${KIN.includes(side) && !out ? ' kin' : ''}`, draggable: false },
      make('span', { className: 'card' }), make('span', { className: 'ring' }), this.hex(person, side), make('b', { textContent: shortOf(person.name) }), make('em', {}, '档案', arrow()))
    this.plates.append(link)
    const pin = out ? null : draw('g', {}, draw('circle', { r: 4.5, class: 'dot' }), draw('circle', { r: 10, class: 'loop', pathLength: 1 }))
    if (pin) this.rings.append(pin)
    return { person: person.name, side, link, pin, loop: pin?.lastChild, ring: link.querySelector('.ring'), opens: link.querySelector('em'), pale: new Spring(0, 15), chosen: new Spring(0, 15), warm: new Spring(0, 18), knock: new Spring(0, 9) }
  }

  /** 六边形：干员头像，或他那一方的徽记，或空着 */
  hex(person, side, className = 'hex') {
    const outer = hexagon([0, 0, 100, 115.47])
    const picture = draw('svg', { viewBox: '0 0 100 115.47', class: className, 'aria-hidden': 'true' })
    const [ground, ink, width] = !person?.face && SIDES[side] || ['#3a3f45']
    const badge = !person?.face && person
    picture.append(draw('path', { d: outer, fill: badge && !ink ? 'url(#families-iron)' : ground }))
    if (badge && !ink) picture.append(draw('path', { d: outer, fill: 'url(#families-brush)' }))
    if (person?.face) {
      const id = `hex-${Math.random().toString(36).slice(2, 9)}`
      picture.append(draw('clipPath', { id }, draw('path', { d: outer })),
        draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -7.7, y: 0, width: 115.47, height: 115.47, 'clip-path': `url(#${id})` }))
    } else if (ink) {
      const [, , w, h] = LOGOS[side].viewBox
      const tall = width * h / w
      picture.append(draw('use', { href: `#families-${side}`, x: 50 - width / 2, y: 57.7 - tall / 2, width, height: tall, fill: ink }))
    }
    // 徽章里圈压一道边：暗线在里、亮线在外，看着是凸起来的
    if (badge) picture.append(draw('path', { d: outer, fill: 'url(#families-sheen)' }), draw('path', { d: hexagon([9.5, 11, 90.5, 104.5]), class: 'press low' }), draw('path', { d: hexagon([8.5, 9.8, 91.5, 105.7]), class: 'press high' }))
    if (person) picture.append(draw('path', { d: hexagon([2, 2.3, 98, 113.2]), class: 'edge' }))
    return picture
  }

  makeTie(tie) {
    const button = make('button', { className: `bond s${Math.min(2, tie.strength)}`, type: 'button', hidden: true })
    button.setAttribute('aria-label', `${tie.a}和${tie.b}：${tie.summary}`)
    const [under, core, hit] = ['under', 'core', 'hit'].map(name => draw('path', { class: name }))
    button.append(draw('svg', { 'aria-hidden': 'true' }, under, core, hit))
    this.ties.append(button)
    return { ...tie, button, under, core, hit, from: tie.a, hits: 0, curve: null, drawn: new Spring(0, 10), heat: new Spring(0, 18), points: Array.from({ length: 6 }, () => new Spring(0, 13)) }
  }

  /** 文件夹：右边一块底、一张内页，左边一片能翻的盖子（正面压一枚五角星，里面别着相片） */
  buildFolder() {
    this.board = make('div', { className: 'board leather' })
    this.leaf = make('div', { className: 'leaf' })
    this.slips = ['last', 'next'].map(name => make('div', { className: `slip ${name}`, ariaHidden: 'true' }, make('i')))
    // 皮上缝的插袋，露出一张折过的城图，他在的地方用红笔圈着；没有固定地方的人，袋里只是一封信
    this.tuck = make('div', { className: 'tuck' })
    this.pocket = make('div', { className: 'pocket', ariaHidden: 'true' }, this.tuck, make('div', { className: 'pouch leather' }))
    this.inside = make('div', { className: 'inside' }, make('div', { className: 'skin leather' }))
    this.who = make('div', { className: 'who' })
    this.inside.append(this.who)
    const star = 'M108 18L127 72 135 118 141 171 126 120 117 74ZM180 83L134 116 93 138 45 161 90 132 130 109ZM141 171L95 138 62 106 25 67 67 99 102 131ZM45 161L63 108 84 66 108 18 90 68 70 111ZM25 67L81 67 128 73 180 83 127 81 81 76Z'
    this.cover = make('div', { className: 'cover' }, make('div', { className: 'skin leather' }), make('div', { className: 'patch leather' }), draw('svg', { viewBox: '0 0 200 200', class: 'star', 'aria-hidden': 'true' }, draw('path', { d: star, class: 'low' }), draw('path', { d: star, class: 'high' }), draw('path', { d: star, class: 'cut' })), draw('svg', { viewBox: '0 0 60 60', class: 'star chevron', 'aria-hidden': 'true' }, ...['low', 'high', 'cut'].map(name => draw('path', { d: CHEVRON, class: name }))))
    this.flap = make('div', { className: 'flap' }, this.inside, this.cover)
    // 盖子上有名字，在页面顺序里排最前：打开档案焦点落在名字上，再按 Tab 就进到介绍。画的时候它仍压在内页上面
    this.folder = make('div', { className: 'folder' }, this.flap, this.board, ...this.slips, this.leaf)
    this.sheet.append(this.folder)
    this.flyer = make('div', { className: 'flyer', ariaHidden: 'true' })
    this.root.append(this.flyer)
  }

  // ---------- 外壳叫的 ----------

  /** 该看谁、档案打没打开。instant：不演，直接是那个样子 */
  show({ person = null, file = false }, { instant = false } = {}) {
    const before = { person: this.person, file: this.file }
    this.person = this.people.has(person) ? person : null
    this.file = Boolean(file && this.person)
    this.heatUp(null)
    this.retarget(before)
    this.describe()
    if (instant || this.reducedMotion.matches) this.jump(!instant)
    this.apply()
    this.wake()
    if (before.person !== this.person || before.file !== this.file) this.focus()
  }

  enter(instant = false) {
    this.gone.to(0)
    this.open.to(1)
    // 直接打开某个人、从别国退回来的，已经有要看的东西了，不再从头扫一遍灯
    if (instant || this.reducedMotion.matches || (this.person && this.open.value === 0)) {
      this.open.set(1)
      this.gone.set(0)
    }
    this.apply()
    this.wake()
  }

  exit() {
    this.gone.to(1)
    if (this.open.value < 1) this.open.to(0)       // 还在开场就走：原路倒回去
    if (this.reducedMotion.matches) this.gone.set(1)
    this.heatUp(null)
    this.wake()
  }

  /** 焦点跟着画面走：打开档案落在名字上，合起来落回他那块牌，什么都没选落在标题上 */
  focus() {
    if (this.file) {
      this.wantsName = true
      return this.focusName()
    }
    this.wantsName = false
    const held = document.activeElement
    const target = this.person ? this.plate.get(this.person).link : this.brand
    if (target === this.brand && held && this.plates.contains(held)) return
    target.focus({ preventScroll: true })
  }

  /** 盖子还没翻过来、内页还没换好时，名字是藏着的，浏览器不给焦点：等它露出来再给 */
  focusName() {
    if (!this.wantsName || !this.file || this.content !== this.person || this.sheet.style.visibility !== 'visible' || this.flap.classList.contains('shut')) return
    this.wantsName = false
    this.who.querySelector('h2').focus({ preventScroll: true })
  }

  destroy() {
    cancelAnimationFrame(this.frame)
    this.lamp?.destroy()
    this.root.replaceChildren()
  }

  // ---------- 每样东西该往哪去 ----------

  tiesOf(name) {
    return this.tie.filter(tie => tie.a === name || tie.b === name)
  }

  retarget(before = {}) {
    const { person, file } = this
    const mine = person ? this.tiesOf(person) : []
    const near = new Set([person, ...mine.flatMap(tie => [tie.a, tie.b])])
    this.fenced.to(person ? 0 : 1)
    this.fenced.speed = person ? 30 : 11
    this.filed.to(file ? 1 : 0)
    for (const plate of this.plate.values()) {
      plate.pale.to(person && !near.has(plate.person) ? 1 : 0)
      plate.chosen.to(person === plate.person ? 1 : 0)
      plate.warm.to(0)
    }
    for (const tie of this.tie) {
      const on = !file && mine.includes(tie)
      if (on && tie.drawn.target === 0 && tie.drawn.value < .02) tie.from = person
      tie.drawn.to(on ? 1 : 0)
      tie.drawn.speed = on ? 9.5 : 26
    }
    if (person && !file && this.layout) this.routeTies(person)
    this.aimLight()
    if (file && this.content !== person) {
      if (this.filed.value === 0 || before.person === null || !before.file) {      // 文件夹还没拿出来，直接换好
        this.fill(person)
        this.page.set(1)
      } else this.page.to(0)
    } else this.page.to(1)
  }

  aimLight() {
    if (!this.layout) return
    const { map, plates, folder } = this.layout
    let goal = HOME
    if (this.file) {
      const [x, y] = map.back(folder.left + folder.width / 2, this.layout.height / 2)
      goal = [x, y, FILED.high, FILED.pool, FILED.power, FILED.rest]
    } else if (this.person) {
      const { x, y } = plates[this.person]
      const [u, v] = map.back(x, y - 14)
      goal = [u, v, PERSON.high, PERSON.pool, PERSON.power, PERSON.rest]
    }
    LIGHT.forEach((name, i) => this.light[name].to(goal[i]))
  }

  // ---------- 线 ----------

  /** 线能接在哪：地上的环，或者名牌的左右两边；城外的人没有环，接在牌的上下左右 */
  dockOf(name) {
    const { x, y, box, out } = this.layout.plates[name]
    const middle = (box[1] + box[3]) / 2 + 8
    const sides = [[box[0] + 5, middle], [box[2] - 2, middle]]
    return out ? [[(box[0] + box[2]) / 2 + 10, box[1] < this.layout.height / 2 ? box[3] - 3 : box[1] + 12], ...sides] : [[x, y], ...sides]
  }

  /** 这个人的线各怎么绕。算过的记着；窗口变了重算 */
  pathsOf(person) {
    const known = this.paths.get(person)
    if (known) return known
    const { plates, width, height, u } = this.layout
    const ties = this.tiesOf(person)
    const near = new Set(ties.flatMap(tie => [tie.a, tie.b]))
    const fixed = [this.brand, this.nav].map(e => this.boxOf(e)).filter(Boolean)
    const [px, py] = [plates[person].x, plates[person].y]
    const far = tie => { const p = plates[tie.a === person ? tie.b : tie.a]; return Math.hypot(p.x - px, p.y - py) }
    const done = []
    const paths = new Map()
    for (const tie of [...ties].sort((a, b) => far(a) - far(b))) {
      const other = tie.a === person ? tie.b : tie.a
      const own = [plates[person].box, plates[other].box]
      const blocks = [
        ...Object.entries(plates).filter(([name]) => name !== person && name !== other).map(([name, p]) => ({ box: p.box, cost: near.has(name) ? 3 : .16 })),
        ...Object.entries(plates).filter(([name, p]) => name !== person && name !== other && near.has(name) && !p.out).map(([, p]) => ({ box: [p.x, p.y, 11 * u], cost: 2 })),
        ...fixed.map(box => ({ box, cost: 1 })),
      ]
      let best = null
      for (const [i, from] of this.dockOf(person).entries()) {
        for (const [j, to] of this.dockOf(other).entries()) {
          const found = route(from, to, { blocks, view: [10, 10, width - 10, height - 10], others: done, ends: [] })
          let seen = 0
          for (let s = 0; s < 40; s += 1) {
            const [p, q] = [pointOn(found.curve, s / 40), pointOn(found.curve, (s + 1) / 40)]
            if (!own.some(b => p[0] > b[0] && p[0] < b[2] && p[1] > b[1] && p[1] < b[3])) seen += Math.hypot(q[0] - p[0], q[1] - p[1])
          }
          const cost = found.score + (i ? .22 : 0) + (j ? .22 : 0) + (seen < 28 ? 5 : 0)
          if (!best || cost < best.cost) best = { curve: found.curve, hits: found.hits, cost, seen, docks: [i, j] }
        }
      }
      done.push(best.curve)
      paths.set(tie, best)
    }
    this.paths.set(person, paths)
    return paths
  }

  /** 趁空把每个人的线先算好，点下去就不用等 */
  prepare() {
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 60))
    const next = [...this.people.keys()].find(name => !this.paths.has(name))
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
    for (const [tie, { curve: found, hits, docks }] of this.pathsOf(person)) {
      const forward = tie.from === person
      const curve = (forward ? found : [...found].reverse()).flat()
      const fresh = tie.drawn.value < .02
      tie.points.forEach((spring, i) => (fresh ? spring.set(curve[i]) : spring.to(curve[i])))
      tie.docks = forward ? docks : [...docks].reverse()
      tie.hits = hits                    // 自测要看：有没有从别人底下过
    }
  }

  curveOf(tie) {
    const v = tie.points.map(spring => spring.value)
    return [[v[0], v[1]], [v[2], v[3]], [v[4], v[5]]]
  }

  boxOf(element) {
    if (!element.offsetWidth) return null
    const { offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h } = element
    return [x, y, x + w, y + h]
  }

  // ---------- 链接、读屏 ----------

  describe() {
    const { person, file } = this
    for (const { person: name, link } of this.plate.values()) {
      const chosen = name === person
      link.href = this.href({ person: name, file: chosen })          // 再点一次就是打开档案
      const { standing = [] } = this.people.get(name)
      link.setAttribute('aria-label', [name, ...standing, ...(chosen ? ['打开档案'] : [])].join('，'))
      link.classList.toggle('chosen', chosen)
    }
    for (const tie of this.tie) {
      const on = tie.drawn.target === 1
      if (on) tie.button.hidden = false
      tie.button.tabIndex = on ? 0 : -1
    }
    this.plates.inert = file
    this.sheet.inert = !file
    this.putBack.hidden = !file
    if (file) this.putBack.href = this.href({ person })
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
      this.warmUp(event.target)
    })
    root.addEventListener('pointerleave', () => { aim(null); this.warmUp(null) })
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

  /** 指着的那块名牌亮边 */
  warmUp(target) {
    const link = target?.closest?.('.plate')
    let moved = false
    for (const plate of this.plate.values()) {
      const goal = plate.link === link ? 1 : 0
      if (plate.warm.target !== goal) { plate.warm.to(goal); moved = true }
    }
    if (moved) this.wake()
  }

  /** 指着另一个人的牌，等于指着他和现在这个人之间的线 */
  tieToward(target) {
    if (!this.person || this.file) return null
    const link = target?.closest?.('.plate')
    const other = link && [...this.plate.values()].find(plate => plate.link === link)?.person
    return other && other !== this.person ? this.tiesOf(this.person).find(tie => tie.a === other || tie.b === other) ?? null : null
  }

  focusedTie() {
    const held = document.activeElement
    return held?.matches?.(':focus-visible') ? this.tie.find(tie => tie.button === held) ?? this.tieToward(held) : null
  }

  heatUp(tie, point) {
    if (this.file || tie?.drawn.target !== 1) tie = null
    this.hot = tie
    for (const other of this.tie) other.heat.to(tie ? (other === tie ? 1 : -1) : 0)
    this.say.classList.toggle('shown', Boolean(tie))
    if (tie) this.placeSay(tie, point)
    this.wake()
  }

  placeSay(tie, point) {
    const { say, layout: { plates, width, height, u } } = this
    say.firstChild.textContent = `${tie.a}和${tie.b}`
    say.lastChild.textContent = tie.summary
    const paths = this.pathsOf(this.person)
    const curve = paths.get(tie).curve
    const points = Array.from({ length: 25 }, (_, i) => pointOn(curve, .06 + .88 * i / 24))
    const near = new Set(this.tiesOf(this.person).flatMap(t => [t.a, t.b]))
    const avoid = [
      ...Object.entries(plates).map(([name, { box }]) => ({ box: [box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6], cost: near.has(name) ? 8 : 1 })),
      ...Object.entries(plates).filter(([name, p]) => near.has(name) && !p.out).map(([, { x, y }]) => ({ box: [x - 14 * u, y - 14 * u, x + 14 * u, y + 14 * u], cost: 6 })),
      ...[this.brand, this.nav].map(e => this.boxOf(e)).filter(Boolean).map(box => ({ box, cost: 6 })),
      // 别的线也躲开，不然看着像断成两截
      ...[...paths].filter(([other]) => other !== tie).flatMap(([, { curve: c }]) => Array.from({ length: 28 }, (_, i) => { const [x, y] = pointOn(c, i / 27); return { box: [x - 3, y - 3, x + 3, y + 3], cost: .5 } })),
    ]
    const spot = placeCaption({ points, avoid, near: point, size: [say.offsetWidth, say.offsetHeight], view: [width, height], gaps: [12, 26, 46, 74, 110, 160, 220, 300] })
    say.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  }

  // ---------- 文件夹里写什么 ----------

  fill(name) {
    const { data, layout } = this
    const person = this.people.get(name)
    const was = this.content && this.filed.value > .4 ? this.sized : null
    const bio = BIOS[name]
    const read = readingOf('families', name, this.content === name)
    this.content = name
    const side = this.plate.get(name).side
    const row = (other, tie, href, more) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      this.hex(other, other && this.plate.get(other.name)?.side), make('b', { textContent: other?.name ?? tie.b }), make('span', { textContent: tie.summary }), ...(more ? [make('i', { textContent: more })] : []), arrow()))
    const inside = this.tiesOf(name).map(tie => {
      const other = tie.a === name ? tie.b : tie.a
      return row(this.people.get(other), tie, this.href({ person: other, file: true }))
    })
    const beyond = data.outside.filter(tie => tie.a === name).map(tie =>
      row(tie.face ? { name: tie.b, face: true } : null, tie, this.href({ place: tie.place, person: tie.person ? tie.b : null }), tie.nation))
    // 内页：他的事接着他的关系，一起滚
    const lists = [make('ul', {}, ...inside), ...(beyond.length ? [make('ul', { className: 'beyond' }, ...beyond)] : [])]
    const fold = bio && foldRows({ rows: [...inside, ...beyond], read, groups: lists, arrow: arrow(), opened: () => this.mark() })
    const list = this.list = make('div', { className: 'list', role: 'region', ariaLabel: `${person.full}的档案`, tabIndex: 0 }, ...(bio ? [storyOf(bio, data, BIOS._words)] : []), ...lists, ...(fold ? [fold] : []))
    this.facts = factsOf(bio)
    const more = way => {
      const button = make('button', { className: `more ${way}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: way === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
      button.addEventListener('click', () => list.scrollBy({ top: (way === 'down' ? .6 : -.6) * list.clientHeight, behavior: this.reducedMotion.matches ? 'auto' : 'smooth' }))
      return button
    }
    // 点进来的名字在前，本名跟在后面；本名就是名字加姓的，姓接着写，不重复
    const short = shortOf(name)
    const rest = person.full === short ? '' : person.full.startsWith(`${short}·`) ? person.full.slice(short.length) : ` ${person.full}`
    const title = make('h2', { tabIndex: -1, ariaLabel: person.full }, make('span', { textContent: short }), ...(rest ? [make('small', { className: rest.startsWith('·') ? 'surname' : '', textContent: rest })] : []))
    this.portrait = this.hex(person, side, 'hex large')
    this.who.replaceChildren(
      make('div', { className: 'print' }, make('span', { className: 'mount' }), make('div', { className: 'photo' }, this.portrait), draw('svg', { viewBox: '0 0 22 66', class: 'clip', 'aria-hidden': 'true' }, ...['drop', 'wire', 'shine'].map(name => draw('path', { d: CLIP, class: name })))),
      make('div', { className: 'words' }, title, ...((person.standing ?? []).length ? [make('ul', { className: 'standing' }, ...person.standing.map(text => make('li', { textContent: text })))] : []), make('p', { textContent: person.why })))
    this.scroll = make('div', { className: 'scroll' }, list, more('up'), more('down'))
    this.leaf.replaceChildren(this.scroll)
    this.flyer.replaceChildren(this.hex(person, side, 'hex'))
    this.sizeFolder()
    this.fillPocket()
    if (was) this.stretch.set(was.full - this.sized.full).to(0)
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    list.scrollTop = read.top
    list.addEventListener('scroll', () => { read.top = list.scrollTop; mark() }, { passive: true })
    mark()
    this.mark = mark
    if (layout) this.measure()
  }

  /** 先按正文那一栏的宽排一遍，量出字有多高，再定文件夹多高 */
  sizeFolder() {
    const { folder, mode } = this.layout
    const tall = mode === 'tall'
    const px = v => `${v}px`
    const words = this.who.lastChild
    if (this.facts) folder.phone ? this.list.prepend(this.facts) : words.append(this.facts)
    this.folder.classList.toggle('phone', folder.phone)
    for (const [name, value] of [['--text', folder.text], ['--side', folder.side], ['--photo', folder.phone ? 112 : tall ? 150 : 220 * folder.s]]) this.folder.style.setProperty(name, px(value))
    Object.assign(this.folder.style, { left: px(folder.left), width: px(folder.width) })
    Object.assign(this.flap.style, { left: 0, top: 0, width: tall ? '100%' : px(folder.flap) })
    Object.assign(this.leaf.style, { width: px(folder.paper), height: px(0) })
    const { page, full, top, flap, photo } = this.sized = folderFor(this.layout, this.list.scrollHeight, words.offsetHeight)
    this.folder.style.setProperty('--photo', px(photo))
    Object.assign(this.folder.style, { top: px(top), height: px(full) })
    this.flap.style.height = tall ? px(flap) : '100%'
    Object.assign(this.board.style, tall ? { left: 0, top: px(flap - 10), width: '100%', height: px(full - flap + 10) } : { left: px(flap - 10), top: 0, width: px(folder.width - flap + 10), height: '100%' })
    Object.assign(this.leaf.style, { left: px(tall ? (folder.width - folder.paper) / 2 : flap + 14), top: px(tall ? flap + 20 : 26), height: px(page) })
    this.leaf.toggleAttribute('data-folded', page > 330)
    for (const slip of this.slips) Object.assign(slip.style, { left: this.leaf.style.left, top: this.leaf.style.top, width: this.leaf.style.width, height: px(page) })
  }

  /** 插袋缝在哪边：盖子上字底下有地方就缝在盖子上，没有就缝在内页底下；两边都挤就不缝 */
  fillPocket() {
    const { layout: { folder, mode, plates, map, height }, sized: { page, full, flap }, pocket, tuck } = this
    const tall = mode === 'tall'
    const words = this.who.lastChild
    const left = tall ? 0 : full - words.offsetTop - words.offsetHeight - 44 * folder.s
    const right = full - (tall ? flap + 20 : 26) - page - 34
    const room = left > 150 ? left : right
    pocket.hidden = Math.max(left, right) <= 150 || height < 500
    if (pocket.hidden) return
    const onFlap = left > 150
    const span = onFlap ? folder.flap - 58 : Math.min(460 * folder.s, this.leaf.offsetWidth * .62)
    const deep = Math.min(room, (onFlap ? 300 : 250) * folder.s)
    if (onFlap) this.inside.insertBefore(pocket, this.who)
    else this.board.after(pocket)
    Object.assign(pocket.style, { width: `${span}px`, height: `${deep}px`, bottom: '27px', left: onFlap ? '29px' : 'auto', right: onFlap ? 'auto' : '30px' })
    const plate = plates[this.content]
    tuck.classList.toggle('letter', plate.out)
    tuck.replaceChildren()
    tuck.style.backgroundPosition = tuck.style.backgroundSize = ''
    if (plate.out) return tuck.append(draw('svg', { viewBox: '0 0 300 200', preserveAspectRatio: 'none' }, draw('path', { d: 'M0 0H300L158 96q-8 6-16 0Z', class: 'lid' }), draw('path', { d: 'M0 0 142 96q8 6 16 0L300 0', class: 'fold' })))
    const z = PRINT * folder.s
    const [x, y] = map.back(plate.x, plate.y)
    const [cx, cy] = [span * .92 * .56, deep * .33]
    tuck.style.backgroundSize = `auto, ${(FRAME[2] - FRAME[0]) * z}px auto`
    tuck.style.backgroundPosition = `0 0, ${cx - (x - FRAME[0]) * z}px ${cy - (y - FRAME[1]) * z}px`
    const ring = draw('svg', { viewBox: '-40 -30 80 60', class: 'pen' }, draw('path', { d: 'M-19-13C-6-24 22-20 27-4 31 12 8 22-9 19-26 16-31 1-20-11-12-19 6-23 19-15' }))
    Object.assign(ring.style, { left: `${cx - 40}px`, top: `${cy - 30}px` })
    tuck.append(ring)
  }

  /** 相片里那枚六边形摆在屏幕哪，飞过去的那枚要对上 */
  measure() {
    const { folder } = this.layout
    let [x, y, e] = [folder.left, this.sized.top, this.portrait.parentElement]
    for (; e && e !== this.folder; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop }
    const photo = this.portrait.parentElement
    this.landing = [x + photo.offsetWidth / 2, y + photo.offsetHeight / 2, photo.offsetWidth * .76]
  }

  // ---------- 窗口 ----------

  resize(width, height, density = devicePixelRatio) {
    const layout = this.layout = layoutFor(width, height)
    const { root } = this
    root.style.setProperty('--u', layout.u)
    root.style.setProperty('--s', layout.folder.s)
    root.dataset.mode = layout.mode
    this.lamp?.resize(width, height, density, layout.map)
    if (this.still) for (const image of this.still.querySelectorAll('img')) image.style.transform = `matrix(${layout.map.matrix.join(',')}) translate(${FRAME[0]}px, ${FRAME[1]}px)`
    for (const [name, plate] of this.plate) {
      const p = layout.plates[name]
      const { style } = plate.link
      for (const [key, value] of [['--w', p.w], ['--h', p.h], ['--hex', p.hex], ['--font', p.font]]) style.setProperty(key, `${value}px`)
      plate.pin?.setAttribute('transform', `translate(${p.x} ${p.y}) scale(${layout.u})`)
    }
    this.rings.setAttribute('viewBox', `0 0 ${width} ${height}`)
    this.names.replaceChildren(...layout.names.map(({ text, side, at: [x, y] }) => {
      const name = make('p', {}, ...(side ? [logo(side, 'crest')] : []), make('span', { textContent: text }))
      name.style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%)`
      return name
    }))
    this.fence.width = Math.round(width * Math.min(2, density))
    this.fence.height = Math.round(height * Math.min(2, density))
    this.plotFence()
    this.arrivals()
    if (this.content) {
      this.sizeFolder()
      this.fillPocket()
      this.measure()
      this.mark()
    }
    this.paths.clear()
    this.prepare()
    if (this.person && !this.file) this.routeTies(this.person)
    for (const tie of this.tie) for (const spring of tie.points) spring.set(spring.target)
    this.aimLight()
    for (const spring of Object.values(this.light)) if (this.open.value === 0 || this.open.value === 1) spring.set(spring.target)
    if (this.hot) this.placeSay(this.hot)
    this.relight = true
    this.apply()
  }

  /** 区界：官方地图上一粒粒的圆点。先把每粒的位置算好 */
  plotFence() {
    const { map, u } = this.layout
    const gap = 8.8 * u
    this.dots = BORDERS.map(points => {
      const line = points.map(p => map.to(...p))
      const out = []
      let left = 0
      for (let i = 1; i < line.length; i += 1) {
        const [[x0, y0], [x1, y1]] = [line[i - 1], line[i]]
        const length = Math.hypot(x1 - x0, y1 - y0)
        for (; left < length; left += gap) out.push([x0 + (x1 - x0) * left / length, y0 + (y1 - y0) * left / length])
        left -= length
      }
      return out
    })
    this.fenceAt = -1
  }

  drawFence(share) {
    if (share === this.fenceAt) return
    this.fenceAt = share
    const { fence, layout: { width, u } } = this
    const g = fence.getContext('2d')
    const k = fence.width / width
    g.setTransform(k, 0, 0, k, 0, 0)
    g.clearRect(0, 0, width, this.layout.height)
    for (const [colour, dx, dy] of [['rgb(8 10 14 / .62)', 1.4 * u, 2.2 * u], ['#ffca82', 0, 0]]) {
      g.fillStyle = colour
      g.beginPath()
      for (const dots of this.dots) {
        for (const [x, y] of dots.slice(0, Math.ceil(dots.length * share))) {
          g.moveTo(x + dx + 2.1 * u, y + dy)
          g.arc(x + dx, y + dy, 2.1 * u, 0, 7)
        }
      }
      g.fill()
    }
  }

  /** 开场灯走到谁那里是第几秒 */
  arrivals() {
    const { plates, map } = this.layout
    for (const [name, plate] of this.plate) {
      const p = plates[name]
      const [x, y] = map.back(p.x, p.y)
      let best = [Infinity, 1]
      for (let i = 0; i <= 80; i += 1) {
        const [u, v] = along(WALK, i / 80)
        const away = Math.hypot(u - x, v - y)
        if (away < 330) { best = [0, i / 80]; break }
        if (away < best[0]) best = [away, i / 80]
      }
      plate.arrive = Math.min(1.0, mix(...WALKING, best[1])) + (p.head ? 0 : .08)
    }
  }

  // ---------- 每一帧 ----------

  get springs() {
    return [this.fenced, this.stretch, ...Object.values(this.light), ...[...this.plate.values()].flatMap(p => [p.pale, p.chosen, p.warm, p.knock]), ...this.tie.flatMap(t => [t.drawn, t.heat, ...t.points])]
  }

  wake() {
    this.frame ||= requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frame = 0
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    if (this.page.target === 0 && this.page.value === 0) {         // 旧的一页抽出去了，写好新的再插进来
      if (this.file) this.fill(this.person)
      this.page.to(1)
    }
    let busy = false
    for (const part of [this.open, this.gone, this.filed, this.page, ...this.springs]) busy = part.step(seconds) || busy
    if (this.page.target === 0) busy = true
    this.apply()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  /** 不演，直接到位；fade 时整个画面淡一下（系统开了“减少动态效果”） */
  jump(fade) {
    if (this.file && this.content !== this.person) this.fill(this.person)
    for (const part of [this.filed, ...this.springs]) part.set(part.target)
    this.page.set(1)
    for (const tie of this.tie) tie.met = tie.drawn.value === 1            // 直接到位的，环不用再动一下
    this.apply()
    // 淡的是盖在最上面的一层底色，不去动下面各层的透明度：名牌那层一变透明就自成一层，会被关系线盖住，那 0.2 秒里点不到牌
    if (fade) this.veil.animate([{ opacity: .85, visibility: 'visible', transform: 'none' }, { opacity: 0, visibility: 'visible', transform: 'none' }], { duration: 200, easing: 'ease-out' })
  }

  apply() {
    if (!this.layout) return
    const opened = this.open.value * OPENING                      // 换成秒，下面都按秒写
    const filed = this.filed.value * FILING
    this.applyLight(opened)
    const graph = 1 - smooth(0, .3, filed)
    const fence = clamp01((opened - 1.1) / .7)
    this.drawFence(fence)
    this.fence.style.opacity = this.fenced.value
    this.names.style.opacity = this.fenced.value * smooth(1.55, 1.85, opened)
    for (const plate of this.plate.values()) this.applyPlate(plate, opened, graph)
    for (const tie of this.tie) this.applyTie(tie, graph)
    this.applyFolder(filed)
    this.brand.style.opacity = smooth(1.45, 1.8, opened)
    this.brand.style.setProperty('--file', smooth(0, .3, filed).toFixed(3))              // 文件夹盖过来时名字让开，只留城徽
    this.nav.style.opacity = smooth(1.5, 1.9, opened)
    // 开头和结尾都是一片没点灯的底色：进来时从它里面亮起来，退出时它从上往下压过来
    const gone = this.gone.value
    this.veil.style.opacity = Math.max(1 - smooth(0, .22, opened), gone > 0 ? 1 : 0)
    this.veil.style.transform = opened < .25 || !gone ? '' : `translateY(${(-130 + 130 * smooth(0, 1, gone)).toFixed(2)}%)`
    this.veil.style.visibility = opened < .22 || gone > 0 ? 'visible' : 'hidden'
  }

  applyLight(opened) {
    const v = LIGHT.map(name => this.light[name].value)
    let lamp = v
    if (opened < 1.5) {
      const t = clamp01((opened - WALKING[0]) / (WALKING[1] - WALKING[0]))
      const [x, y] = along(WALK, mix(t, t * t * (3 - 2 * t), .5))
      const spread = smooth(.92, 1.46, opened)
      const walking = [x, y, 190, mix(300, 640, smooth(0, .4, opened)), 1.15 * smooth(0, .15, opened), .35 * smooth(0, .5, opened)]
      lamp = v.map((value, i) => mix(walking[i], value, spread))
    }
    const [x, y, high, pool, power, rest] = lamp
    const moving = (this.open.value > 0 && !this.open.still && opened < 1.5) || Object.values(this.light).some(spring => !spring.still)
    const key = `${lamp.map(n => n.toFixed(3)).join()}${moving ? '' : '停'}`
    if (key === this.lit && !this.relight) return
    this.lit = key
    if (this.lamp) {
      this.lamp.draw({ x, y, high, pool, soft: .92, power, rest, moving })
      if (this.lamp.loaded === PICTURES) this.relight = false
      return
    }
    const { map } = this.layout
    const [cx, cy] = map.to(x, y)
    const mask = `radial-gradient(circle ${(pool * map.k * .92).toFixed(0)}px at ${cx.toFixed(0)}px ${cy.toFixed(0)}px, #000 0, rgb(0 0 0 / .72) 34%, rgb(0 0 0 / .26) 66%, transparent 100%)`
    const lit = this.still.lastChild
    Object.assign(lit.style, { maskImage: mask, opacity: clamp01(power) })
    this.relight = false
  }

  applyPlate(plate, opened, graph) {
    const { link, pin } = plate
    const p = this.layout.plates[plate.person]
    const come = settle((opened - plate.arrive) / .24)
    const [pale, chosen, warm] = [plate.pale.value, plate.chosen.value, plate.warm.value]
    const seen = clamp01((opened - plate.arrive) / .14) * mix(1, .16, pale) * graph
    link.style.visibility = seen > .003 ? 'visible' : 'hidden'
    link.style.opacity = seen
    link.style.transform = `translate(${p.left.toFixed(2)}px, ${(p.top + 6 * (1 - come)).toFixed(2)}px)`
    link.style.zIndex = pale > .5 ? 1 : 3                          // 线走在变淡的牌上面、亮着的牌下面
    plate.ring.style.opacity = Math.max(chosen, warm * .75)
    plate.opens.style.opacity = smooth(.35, 1, chosen)
    plate.opens.style.visibility = chosen > .02 ? 'visible' : 'hidden'
    if (!pin) return
    pin.style.opacity = clamp01((opened - plate.arrive) / .14) * mix(1, 0, pale) * graph
    plate.loop.style.strokeDashoffset = 1 - smooth(plate.arrive, plate.arrive + .3, opened)
    plate.loop.style.transform = `scale(${(1 + .24 * Math.max(warm, chosen * .5) + .5 * plate.knock.value).toFixed(3)})`
  }

  applyTie(tie, graph) {
    const { drawn, button } = tie
    const shown = drawn.value * graph > .004 && tie.docks
    button.hidden = !shown && drawn.target === 0
    if (!shown) return
    const curve = this.curveOf(tie)
    const r = 10 * this.layout.u
    const ring = (i, end) => (tie.docks[i] === 0 && !this.layout.plates[end].out ? [...curve[i ? 2 : 0], r] : null)
    const other = tie.from === tie.a ? tie.b : tie.a
    const [first, last] = [ring(0, tie.from), ring(1, other)]
    const [start, end] = [first ? edgeOf(curve, first, 'from') : 0, last ? edgeOf(curve, last, 'to') : 1]
    const reach = drawn.value
    const forward = tie.from === this.person || !this.person
    const d = forward ? piece(curve, start, mix(start, end, reach)) : piece(curve, mix(end, start, reach), end)
    for (const path of [tie.under, tie.core, tie.hit]) path.setAttribute('d', d)
    const heat = tie.heat.value
    const wide = ((tie.strength === 1 ? 3.6 : 1.7) + Math.max(0, heat) * 2.2) * Math.max(.86, this.layout.u)
    tie.core.style.strokeWidth = `${wide.toFixed(2)}px`
    tie.under.style.strokeWidth = `${(wide + 3).toFixed(2)}px`
    button.style.opacity = graph * Math.min(1, reach * 5) * (1 + Math.min(0, heat) * .5)
    // 线头碰到对方的环，环动一下
    const met = drawn.target === 1 && reach > .93
    if (met && !tie.met) this.plate.get(this.person === tie.a ? tie.b : tie.a)?.knock.set(1).to(0)
    tie.met = met
  }

  applyFolder(filed) {
    const { sheet, folder, flap, leaf, layout } = this
    const shown = filed > .001
    sheet.style.visibility = shown ? 'visible' : 'hidden'
    this.flyer.style.visibility = 'hidden'
    if (!shown || !this.sized) return
    const tall = layout.mode === 'tall'
    const come = settle(filed / .40)
    const away = 1 - come
    folder.style.transform = `translate(${(away * layout.width * .34).toFixed(2)}px, ${(away * layout.height * .92).toFixed(2)}px) rotate(${(away * 7).toFixed(3)}deg)`
    // 换人时高矮变了：皮从旧的高度收放过来，字不跟着拉
    const grown = this.stretch.value / this.sized.full
    const skin = `translateY(${(tall ? 0 : -this.stretch.value / 2).toFixed(2)}px) scaleY(${(1 + grown).toFixed(4)})`
    this.board.style.transform = skin
    this.inside.firstChild.style.transform = tall ? '' : skin
    this.pocket.style.transform = `translateY(${(tall ? this.stretch.value : this.stretch.value / 2).toFixed(2)}px)`      // 跟着皮的下边走
    const turn = 180 * (1 - smooth(.30, .74, filed))
    flap.style.transform = turn ? (tall ? `perspective(1800px) rotateX(${(-turn).toFixed(2)}deg)` : `perspective(2200px) rotateY(${turn.toFixed(2)}deg)`) : ''
    flap.classList.toggle('shut', turn > 90)
    if (this.wantsName) this.focusName()
    flap.style.setProperty('--shade', (Math.sin(turn * Math.PI / 180) * .55).toFixed(3))
    // 灯光从左上往右下扫过纸面，行跟着亮出来
    const page = this.page.value
    const sweep = smooth(.60, 1.07, filed)
    const reach = sweep * 142 - 32
    this.scroll.style.maskImage = sweep < 1 ? `linear-gradient(118deg, #000 ${reach.toFixed(1)}%, transparent ${(reach + 30).toFixed(1)}%)` : ''
    leaf.style.transform = page < 1 ? `translateX(${((1 - settle(page)) * 90).toFixed(2)}px)` : ''
    leaf.style.opacity = smooth(0, .7, page)
    leaf.style.setProperty('--glow', (1 - sweep).toFixed(3))
    const [print, words] = this.who.children
    const clip = print.lastChild
    words.style.opacity = smooth(.80, 1.08, filed) * smooth(.2, 1, page)
    clip.style.opacity = smooth(.84, .96, filed)
    clip.style.transform = `translateY(${((1 - settle((filed - .84) / .24)) * -14).toFixed(2)}px)`
    print.style.opacity = this.tuck.style.opacity = smooth(.1, .8, page)
    // 选中的六边形从名牌上飞进相片里
    const flying = filed < .74 && this.content === this.person && this.landing
    this.portrait.style.visibility = flying ? 'hidden' : 'inherit'
    if (!flying) return
    const p = layout.plates[this.content]
    const from = [p.left - 11 * layout.u + p.hex / 2, p.box[1] + p.hex * .577, p.hex]
    const t = smooth(.02, .66, filed)
    const [x, y, w] = from.map((v, i) => mix(v, this.landing[i], t))
    this.flyer.style.visibility = 'visible'
    this.flyer.style.transform = `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${(w / 100).toFixed(4)})`
  }
}
