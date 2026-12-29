// 走到一个人的路牌跟前：头牌、箭头、字板。牌子从街上他那一块的大小长过来，字板再从箭头底下往下展开，字一行行亮。
import { mix, Run, settle, smooth } from '../../js/motion.js'
import { arrow, hex } from './hex.js'
import { GAP, PAD } from './layout.js'

export const OPENS = 1.25              // 打开几秒
export const CLOSES = .85

const make = (tag, props = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), props)
  element.append(...children)
  return element
}
const image = name => new URL(`img/${name}.webp`, import.meta.url).href

export class Sheet {
  /** rows 是 { person, mark, tie, href, nation }；ours 是这里的人有几行，后面都是外面的 */
  constructor({ person, mark, group, role, rows, ours }) {
    Object.assign(this, { person: person.name, group, count: rows.length, split: ours > 0 && ours < rows.length })
    this.run = new Run(0, OPENS, CLOSES)
    this.wait = 0
    const row = ({ person: other, mark: sign, tie, href, nation }) => make('li', {}, make('a', { href, className: tie.strength === 1 ? 'strong' : '', draggable: false },
      hex(other, sign, 24), make('b', { textContent: other.name }), make('span', { textContent: tie.summary }), ...(nation ? [make('i', { textContent: nation })] : []), arrow()))
    this.items = rows.map(row)
    const lists = []
    if (ours) lists.push(make('ul', {}, ...this.items.slice(0, ours)))
    if (rows.length > ours) lists.push(make('ul', { className: 'beyond' }, ...this.items.slice(ours)))
    this.list = make('div', { className: 'list', tabIndex: -1 }, ...lists)
    this.hop = make('button', { className: 'hop', type: 'button', tabIndex: -1, ariaHidden: 'true', hidden: true }, arrow())
    this.poles = [0, 1].map(() => make('div', { className: 'pole' }))
    this.board = make('div', { className: 'board' }, this.list, this.hop)
    this.field = make('div', { className: 'field' }, ...this.poles, this.board)
    this.plate = make('img', { className: 'plate', alt: '', draggable: false })
    this.face = make('div', { className: 'face' }, hex(person, mark, 100))
    // 一句一段，只在逗号后面折行
    const why = make('p', {}, ...person.why.split(/(?<=[，；])/).map(part => make('span', { textContent: part })))
    this.who = make('div', { className: 'who' }, make('h2', { tabIndex: -1, ariaLabel: person.full }, make('b', { textContent: person.name })), make('em', {}, ...[person.full !== person.name && person.full, role].filter(Boolean).map(text => make('span', { textContent: text }))), why)
    this.head = make('div', { className: 'head' }, this.plate, this.face, this.who)
    this.root = make('article', { className: `sheet ${group}` }, this.field, this.head)
    this.list.addEventListener('scroll', () => this.more(), { passive: true })
    this.hop.addEventListener('click', () => this.list.scrollBy({ top: this.list.clientHeight * .6 * (this.end ? -1 : 1), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }))
  }

  /** 图先取好，点开时不现等 */
  static fetch(group, tall) {
    return Promise.all([`head${tall ? 'tall' : ''}-${group}`, `board-${group}`, 'pole'].map(name => { const picture = new Image(); picture.src = image(name); return picture.decode().catch(() => {}) }))
  }

  /** from 是他在街上的那块牌：[圆心 x, 圆心 y, 半径]，窗口像素 */
  resize({ sign, tall, height }, from) {
    this.sign = sign
    this.from = from
    const { k, board, hub, words, poles } = sign
    const { style } = this.root
    this.root.classList.toggle('tall', tall)
    const src = image(`head${tall ? 'tall' : ''}-${this.group}`)
    if (this.plate.src !== src) this.plate.src = src
    style.setProperty('--board', `url(${image(`board-${this.group}`)})`)
    // 行高：能用的高度除以行数，夹在 30 到 52 之间；行少字板就矮，不留一片空
    const line = Math.max(30, Math.min(52 * Math.min(1.12, Math.max(1, k)), Math.floor((board.room - (this.split ? GAP : 0)) / this.count * 100) / 100))
    const tallest = Math.min(this.count * line + (this.split ? GAP : 0), Math.max(line * 3, board.room))
    for (const [name, value] of Object.entries({ '--row': line, '--rim': sign.rim, '--pad': PAD, '--gap': GAP, '--name': Math.max(24, 30 * k), '--k': 14 * k })) style.setProperty(name, `${value}px`)
    this.root.classList.toggle('roomy', line > 44)
    this.box = [board.left, board.top, board.left + board.width, board.top + tallest + PAD * 2]
    Object.assign(this.board.style, { left: `${board.left}px`, top: `${board.top}px`, width: `${board.width}px`, height: `${tallest + PAD * 2}px` })
    // 柱子一直插到窗口外面的地里。横窗左边那根撑着头牌，跟头牌一起走近，所以要够长；其余的立在字板后面，字板顺着它们往下展开
    this.poles.forEach((pole, i) => {
      const own = !i && !tall
      const top = own ? 540 * k + sign.image[1] : board.top + 10 * k
      if (own) this.head.prepend(pole)
      else this.field.prepend(pole)
      Object.assign(pole.style, { left: `${poles[i] - 30 * k}px`, width: `${60 * k}px`, top: `${top}px`, height: `${(height - top) * (own ? 5 : 1) + 4}px`, borderWidth: `${70 * k}px 0 0` })
    })
    const [l, t, w, h] = sign.image
    Object.assign(this.plate.style, { left: `${l}px`, top: `${t}px`, width: `${w}px`, height: `${h}px` })
    const [x, y, r] = hub
    Object.assign(this.face.style, { left: `${x - r * .866}px`, top: `${y - r}px`, width: `${r * 1.732}px`, height: `${r * 2}px` })
    Object.assign(this.who.style, { left: `${words.left}px`, top: `${words.top}px`, width: `${words.width}px`, height: `${words.height}px` })
    this.head.style.transformOrigin = `${x}px ${y}px`
    this.more()
  }

  /** 单子上下还有没有 */
  more() {
    const { scrollTop, scrollHeight, clientHeight } = this.list
    const over = scrollHeight > clientHeight + 1
    this.end = scrollTop + clientHeight >= scrollHeight - 1
    this.list.toggleAttribute('data-more-above', over && scrollTop > 1)
    this.list.toggleAttribute('data-more-below', over && !this.end)
    this.hop.hidden = !over
    this.hop.classList.toggle('up', this.end)
  }

  step(seconds) {
    if (this.wait > 0) {
      this.wait -= seconds
      return true
    }
    return this.run.step(seconds)
  }

  /** 镜头推近、街虚掉几成 */
  get near() {
    return smooth(0, .62, this.run.value)
  }

  apply(seen = 1) {
    const at = this.run.value
    const { hub: [x, y, r] } = this.sign
    const grown = smooth(0, .62, at)
    const [fx, fy, fr] = this.from
    this.head.style.transform = grown === 1 ? 'none' : `translate3d(${(fx - x) * (1 - grown)}px, ${(fy - y) * (1 - grown)}px, 0) scale(${mix(fr / r, 1, grown)})`
    this.head.style.opacity = smooth(0, .14, at) * seen
    const down = settle((at - .40) / .38)
    this.field.style.opacity = smooth(.38, .46, at) * seen
    this.board.style.clipPath = down === 1 ? 'none' : `inset(-60px -60px calc(100% - ${(this.box[3] - this.box[1] + 60) * down}px))`
    this.who.style.opacity = smooth(.44, .64, at)
    this.items.forEach((item, i) => { item.style.opacity = smooth(0, .12, at - .62 - .24 * i / Math.max(1, this.count - 1)) })
  }
}
