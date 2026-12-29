// 近景上“这座建筑能点”的提示：地名后面一个小箭头；指到、聚焦时整座建筑描一圈亮边。
// 次级势力那几座是名字底下一枚徽记，一眼分得开。图上没标名的几座，平时不加字，指到时才写出名字。
// 位置都是图上像素，外层容器整个缩放（site/js/marks.js 的 .marks）。

const SVG = 'http://www.w3.org/2000/svg'
const ARROW = { gap: 9, width: 9, height: 17 }          // 箭头离名字多远、多大（图上像素）
const EDGE = 3190                                       // 离图的右边太近时，箭头往里收

const makeSvg = (tag, attributes = {}, ...children) => {
  const element = document.createElementNS(SVG, tag)
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value)
  element.append(...children)
  return element
}

/** 图上没标名的，名字写在它脚下 */
function nameBox({ name, box: [left, , right, bottom] }) {
  const half = (name.length * 34 + 8) / 2
  const middle = Math.min(3190 - half, Math.max(half + 10, (left + right) / 2))
  const top = Math.min(1956, bottom + 8)
  return [middle - half, top, middle + half, top + 36]
}

/** 一座建筑的热点：一个真链接，盖在画上，里面是轮廓、点击区和箭头 */
export function placeMark(place, href, [width, height]) {
  const { name, what, label, outline } = place
  const [left, top, right, bottom] = label ?? nameBox(place)
  const middle = (top + bottom) / 2 - 1
  const arrow = Math.min(right + ARROW.gap, EDGE - ARROW.width)
  const drawing = makeSvg('svg', { viewBox: `0 0 ${width} ${height}`, width, height, 'aria-hidden': 'true' },
    makeSvg('path', { class: 'area', d: outline }),
    makeSvg('path', { class: 'under', d: outline }),
    makeSvg('path', { class: 'outline', d: outline }),
    makeSvg('rect', { class: 'area', x: left - 6, y: top - 6, width: arrow + ARROW.width + 12 - left, height: bottom - top + 12 }))
  if (label) {
    const d = `M${arrow} ${middle - ARROW.height / 2}l${ARROW.width} ${ARROW.height / 2}l${-ARROW.width} ${ARROW.height / 2}`
    drawing.append(makeSvg('path', { class: 'arrow shade', d }), makeSvg('path', { class: 'arrow', d }))
  } else {
    const words = makeSvg('text', { class: 'name', x: (left + right) / 2, y: bottom - 7, 'text-anchor': 'middle' })
    words.textContent = name
    drawing.append(words)
  }
  const link = Object.assign(document.createElement('a'), { className: 'spot', href })
  link.append(drawing)
  link.setAttribute('aria-label', `${name}，${what}`)
  // 链接自己只占名字那一块，读屏软件找得到、焦点框也合身；点得到的是整座建筑
  Object.assign(link.style, { left: `${left}px`, top: `${top}px`, width: `${right - left}px`, height: `${bottom - top}px` })
  Object.assign(drawing.style, { left: `${-left}px`, top: `${-top}px` })
  return link
}
