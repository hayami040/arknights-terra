// 六边形里的东西：有官方头像的是头像，没有的是他那一拨的官方标志，外面又没有头像的人是一枚空的。外面那圈边在牌子上，是渲好的，这里不画。
import { LOGOS } from './logos.js'

const SVG = 'http://www.w3.org/2000/svg'
const SHAPE = 'M50 0 100 28.8V86.200L50 115 0 86.200V28.800Z'
const GROUND = { city: '#a92b39', bar: '#f6e6cf', street: '#f6e6cf' }
const SPOT = { city: [26, 32.500, 48, 41.300], bar: [12.500, 20, 75, 75], street: [12, 19.500, 76, 76] }
const SMALL = 40                       // 比这小就用去掉小字的那一版
let count = 0

export const draw = (tag, attributes = {}, ...children) => {
  const element = document.createElementNS(SVG, tag)
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value)
  element.append(...children)
  return element
}

/** 一枚标志，原样画出来 */
export function logo(name, attributes = {}) {
  const { box, body } = LOGOS[name]
  const picture = draw('svg', { viewBox: box.join(' '), 'aria-hidden': 'true', ...attributes })
  picture.innerHTML = body
  return picture
}

/** person 有 face 就是头像；mark 是他那一拨用哪枚标志，外面的人没有。size 只用来挑大小版 */
export function hex(person, mark, size) {
  const id = `volcano-hex-${count += 1}`
  const inside = draw('g', { 'clip-path': `url(#${id})` }, draw('rect', { width: 100, height: 115, fill: person.face ? '#7d2430' : GROUND[mark] ?? '#d8c6a8' }))
  if (person.face) inside.append(draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x: -3, y: 4.500, width: 106, height: 106 }))
  else if (mark) {
    const [x, y, width, height] = SPOT[mark]
    const symbol = logo(size < SMALL && LOGOS[`${mark}Small`] ? `${mark}Small` : mark, { x, y, width, height })
    symbol.setAttribute('color', '#f7ecda')
    inside.append(symbol)
  }
  return draw('svg', { viewBox: '0 0 100 115', class: 'hex', 'aria-hidden': 'true' }, draw('clipPath', { id }, draw('path', { d: SHAPE })), inside)
}

export const arrow = () => draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true', class: 'arrow' }, draw('path', { d: 'M6 3l5 5-5 5' }))
