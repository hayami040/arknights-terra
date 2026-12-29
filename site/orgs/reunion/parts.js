// 小零件：造元素、箭头、六边形。
import { hexagon } from '../../js/shapes.js'

const SVG = 'http://www.w3.org/2000/svg'

export const make = (tag, props = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), props)
  element.append(...children)
  return element
}
export const draw = (tag, attributes = {}, ...children) => {
  const element = document.createElementNS(SVG, tag)
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value)
  element.append(...children)
  return element
}
export const arrow = kind => (kind === 'back'
  ? draw('svg', { viewBox: '0 0 16 16', width: 16, height: 16, 'aria-hidden': 'true' }, draw('path', { d: 'M10 3 5 8l5 5' }))
  : draw('svg', { viewBox: '0 0 8 12', width: 8, height: 12, class: 'go', 'aria-hidden': 'true' }, draw('path', { d: 'M2 1.5 6.2 6 2 10.5' })))

const OUTER = hexagon([0, 0, 100, 115.47])
const INNER = hexagon([5.5, 6.35, 94.5, 109.12])
let made = 0

/**
 * 六边形。三种：干员头像，红圈；霜星、爱国者只有官方敌人头像，墨黑圈，裁掉那张图自带的白边和投影；没有头像的，整合运动的官方标志。
 * 外人没有头像的给 null，画一枚空的。
 */
export function hex(person, name = 'hex') {
  const picture = draw('svg', { viewBox: '0 0 100 115.47', class: name, 'aria-hidden': 'true' })
  if (!person) return picture.append(draw('path', { d: INNER, class: 'blank' })), picture
  picture.append(draw('path', { d: OUTER, class: 'rim' }))
  if (!person.face) {
    picture.append(draw('path', { d: INNER, class: 'dark' }), draw('image', { href: new URL('mark.svg', import.meta.url).href, x: 32.5, y: 16.5, width: 35, height: 83 }))
    return picture
  }
  made += 1
  const id = `reunion-hex-${made}`
  const foe = person.name === '霜星' || person.name === '爱国者'
  // 敌人头像四边各有约一成二是白边和影子，放大到都在外面；脸在上半截，再往下放一点
  const [size, x, y] = foe ? (person.name === '霜星' ? [150, -28, -11] : [148, -27, -10]) : [108, -4, 6]
  picture.append(
    draw('clipPath', { id }, draw('path', { d: INNER })),
    draw('path', { d: INNER, class: 'ember' }),
    draw('image', { href: new URL(`people/${encodeURIComponent(person.name)}.webp`, import.meta.url).href, x, y, width: size, height: size, 'clip-path': `url(#${id})` }),
    draw('path', { d: INNER, class: foe ? 'edge foe' : 'edge', 'clip-path': `url(#${id})` }),
  )
  return picture
}
