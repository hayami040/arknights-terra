// 建筑档案怎么摆：镜头停在哪、光落在哪、字在哪一边。只有算式，不碰页面。

const PICTURE = [3200, 2000]
const clamp = (value, least, most) => Math.min(most, Math.max(least, value))

const CLOSEST = 2.6                   // 最多放大到近景的几倍：再大，手绘的笔触就糊了
const FARTHEST = 1.16                 // 本来就很大的城也靠近一点，看得出镜头动了

/** 字号和栏宽：一行 24 到 26 个字，栏宽正好是整数个字 */
function column(width) {
  const size = width >= 1800 ? 18 : width < 1100 ? 16 : 16
  return { size, width: size * 25 }
}

const duskOn = side => ({ left: 0, right: 0, below: 0, [side]: 1 })

/**
 * place：这座建筑（box 是图上像素）；rest：近景停稳时的摆法；measure({ width, size })：字在这个宽度、字号下有多高。
 * 返回 entry（字的框，room 是最多多高）、camera（图的摆法）、pool（光的中心和大小）、dusk（字在哪一边，那一边是 1）、
 * edge（正文占到离那一边多远）、bare（停稳时图的哪几条边露在窗口里，那几条要化进夜色）。
 */
export function compose(options) {
  return options.width / options.height > 1.05 ? beside(options) : below(options)
}

function beside({ width, height, place, rest, measure }) {
  const [l, t, r, b] = place.box
  const middle = [(l + r) / 2, (t + b) / 2]
  const side = middle[0] * rest.scale + rest.left < width * .5 ? 'right' : 'left'
  const words = column(width)
  const margin = Math.round(clamp(width * .07, 48, 160) / 4) * 4
  const lit = width - words.width - margin * 2                          // 建筑这一边有多宽
  const scale = clamp(Math.min(lit * .66 / (r - l), height * .6 / (b - t)), rest.scale * FARTHEST, rest.scale * CLOSEST)
  const centre = side === 'right' ? lit * .52 : width - lit * .52
  const camera = {
    scale,
    left: keep(centre - middle[0] * scale, width, PICTURE[0] * scale, side === 'right' ? 'start' : 'end'),
    top: keep(height * .5 - middle[1] * scale, height, PICTURE[1] * scale),
  }
  const tall = measure(words)
  const room = height - 160
  const top = Math.round(clamp(height * .5 - tall / 2, 80, Math.max(80, height - tall - 80)))
  return { dusk: duskOn(side), edge: margin + words.width + 16, bare: bareEdges(camera, width, height), camera, entry: { left: side === 'right' ? width - margin - words.width : margin, top, width: words.width, height: tall, room }, pool: poolOf(place, camera) }
}

function below({ width, height, place, rest, measure }) {
  const [l, t, r, b] = place.box
  const middle = [(l + r) / 2, (t + b) / 2]
  const { size } = column(width)
  const across = Math.floor((width - 48) / size)
  const words = { size, width: Math.min(across, 34) * size }
  const tall = Math.min(measure(words), height * .5)
  const lit = height - tall - 120
  const scale = clamp(Math.min(width * .7 / (r - l), lit * .62 / (b - t)), rest.scale * FARTHEST, rest.scale * CLOSEST * 1.5)
  const camera = {
    scale,
    left: keep(width / 2 - middle[0] * scale, width, PICTURE[0] * scale),
    top: Math.min(height * .08, lit * .54 - middle[1] * scale),
  }
  return { dusk: duskOn('below'), edge: tall + 72, bare: bareEdges(camera, width, height), camera, entry: { left: Math.round((width - words.width) / 2), top: Math.round(height - tall - 56), width: words.width, height: tall, room: height * .5 }, pool: poolOf(place, camera) }
}

/** 不让图的边露进窗口。only 只管一头：字那一边反正沉在夜色里，露出来也看不见 */
function keep(offset, view, picture, only) {
  if (picture <= view) return offset
  if (only === 'start') return Math.min(0, offset)
  if (only === 'end') return Math.max(view - picture, offset)
  return clamp(offset, view - picture, 0)
}

function bareEdges({ scale, left, top }, width, height) {
  const edges = { left: left > 1, top: top > 1, right: left + PICTURE[0] * scale < width - 1, bottom: top + PICTURE[1] * scale < height - 1 }
  return Object.keys(edges).filter(name => edges[name]).join(' ')
}

function poolOf({ box: [l, t, r, b] }, { scale, left, top }) {
  const x = (l + r) / 2 * scale + left
  const y = (t + b) / 2 * scale + top
  return { x, y, rx: Math.max(300, (r - l) * scale * 1.02), ry: Math.max(240, (b - t) * scale * 1.12) }
}
