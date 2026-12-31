// 把网页上的一页照原样画到画布上：纸、蜡笔画、头像、线、每一行字。翻页和开场时拿它当贴图，纸怎么弯，上面的东西就怎么弯。
// 停稳的时候看见的一直是网页本身，所以字的位置、大小要和网页量出来的一样，换过去才不跳。

import { hexagon } from '../../js/shapes.js'
import { EMBLEM } from './emblem.js'

const HEX = [0, 0, 100, 115.47]
const pictures = new Map()

/** 取一张图，取过的不再取。keep 不要时只解好、不留点阵（传给显卡一次就不再用的大图） */
export function picture(url, keep = true) {
  if (!pictures.has(url)) {
    const image = new Image()
    image.src = url
    const entry = { image, ready: false, promise: null }
    // 解好的点阵留着：不留的话，每次往画布上画，浏览器都可能重新解一遍，几千像素宽的图要几十毫秒
    entry.promise = image.decode().then(() => keep && createImageBitmap(image)).then(bitmap => { entry.bitmap = bitmap; entry.ready = true }, () => { entry.ready = true; entry.broken = true })
    pictures.set(url, entry)
  }
  return pictures.get(url)
}

const pieces = new Map()

/** 一张大图里的一块，缩到要用的大小，在后台裁好。只留最近用的几块：整张大图的点阵太占内存。cut 是左、上、宽、高，图上的像素。先取成文件再裁：直接拿网页上的图裁，解图会卡住画面 */
export function patch(url, cut, width, height) {
  const key = [url, ...cut.map(v => v.toFixed(1)), Math.round(width), Math.round(height)].join('|')
  let entry = pieces.get(key)
  if (entry) pieces.delete(key)
  else {
    entry = { ready: false }
    entry.promise = fetch(url).then(answer => (answer.ok ? answer.blob() : Promise.reject(new Error(`没取到 ${url}`)))).then(file => createImageBitmap(file, ...cut, { resizeWidth: Math.round(width), resizeHeight: Math.round(height), resizeQuality: 'high' })).then(bitmap => { entry.bitmap = bitmap; entry.ready = true }, () => { entry.ready = true; entry.broken = true })
  }
  pieces.set(key, entry)
  for (const [old, { bitmap }] of [...pieces].slice(0, Math.max(0, pieces.size - 10))) { bitmap?.close(); pieces.delete(old) }
  return entry
}

const shown = element => {
  let opacity = 1
  for (let at = element; at && !at.classList.contains('org'); at = at.parentElement) {
    const style = getComputedStyle(at)
    if (style.display === 'none') return 0
    opacity *= Number(style.opacity)
  }
  return opacity
}

export class Snap {
  /** origin 窗口上的哪一点是画布的左上角；scale 一个网页像素画成几个 */
  constructor([left, top, width, height], scale) {
    this.canvas = document.createElement('canvas')
    this.canvas.width = Math.round(width * scale)
    this.canvas.height = Math.round(height * scale)
    this.g = this.canvas.getContext('2d')
    this.g.setTransform(scale, 0, 0, scale, -left * scale, -top * scale)
    this.scale = scale
    this.origin = [left, top]
  }

  image(url, x, y, w, h, opacity = 1) {
    const { bitmap } = picture(url)
    if (!bitmap) return
    this.g.globalAlpha = opacity
    this.g.drawImage(bitmap, x, y, w, h)
    this.g.globalAlpha = 1
  }

  /** patch() 裁好的一块 */
  part(entry, x, y, w, h, opacity = 1) {
    if (!entry.bitmap) return
    this.g.globalAlpha = opacity
    this.g.drawImage(entry.bitmap, x, y, w, h)
    this.g.globalAlpha = 1
  }

  /** 歪着写的一行字：照它的正中间转 */
  tilted(element, degrees) {
    const { g } = this
    const opacity = shown(element)
    if (!opacity) return
    const style = getComputedStyle(element)
    const r = element.getBoundingClientRect()
    g.save()
    g.font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`
    g.fillStyle = style.color
    g.globalAlpha = opacity
    g.textAlign = 'center'
    g.translate((r.left + r.right) / 2, (r.top + r.bottom) / 2)
    g.rotate(degrees * Math.PI / 180)
    const { fontBoundingBoxAscent: up, fontBoundingBoxDescent: down } = g.measureText('字')
    g.fillText(element.textContent, 0, (up - down) / 2)
    g.restore()
  }

  /** 六边形头像，和 glasgow.js 里 hex() 画的一样 */
  hex(svg) {
    const { g } = this
    const r = svg.getBoundingClientRect()
    const opacity = shown(svg)
    if (!opacity || !r.width) return
    const k = r.width / 100
    const outer = new Path2D(hexagon(HEX))
    g.save()
    g.globalAlpha = opacity
    g.translate(r.left, r.top)
    g.scale(k, k)
    const { kind } = svg.dataset
    if (kind === 'none') {
      g.fillStyle = '#d3bc8a'
      g.fill(outer)
      g.clip(outer)
      g.strokeStyle = '#a4875a'
      g.lineWidth = 9
      g.stroke(outer)
    } else {
      g.clip(outer)
      g.fillStyle = kind === 'face' ? '#4b4238' : '#c0975a'
      g.fill(outer)
      if (kind === 'face') {
        const { bitmap, ready, broken } = picture(svg.dataset.url)
        if (ready && !broken) g.drawImage(bitmap, -7.7, 0, 115.47, 115.47)
      } else {
        const [x, y, w, h] = EMBLEM.viewBox
        const s = 74 / w
        g.save()
        g.translate(50 - (x + w / 2) * s, 57.7 - (y + h / 2) * s)
        g.scale(s, s)
        g.fillStyle = '#241a14'
        g.fill(new Path2D(EMBLEM.d), 'evenodd')
        g.restore()
      }
      g.strokeStyle = '#ec9440'
      g.lineWidth = Number(getComputedStyle(svg).getPropertyValue('--edge-width')) || 7
      g.stroke(outer)
    }
    g.restore()
  }

  /** 一段字，照网页排好的每一行画 */
  text(node) {
    const { g } = this
    const element = node.parentElement
    const words = node.data
    if (!words.trim()) return
    const opacity = shown(element)
    if (!opacity) return
    const style = getComputedStyle(element)
    g.font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`
    g.fillStyle = style.color
    g.globalAlpha = opacity
    const { fontBoundingBoxAscent: up, fontBoundingBoxDescent: down } = g.measureText('字')
    const range = document.createRange()
    const put = (text, box) => g.fillText(text, box.left, box.top + (box.height - up - down) / 2 + up)
    range.selectNodeContents(node)
    const boxes = [...range.getClientRects()].filter(b => b.width)
    const mixed = /[A-Za-z0-9·]/.test(words)                          // 中英文挨着时浏览器会让开一点，只能一个字一个字照着放
    if (boxes.length === 1 && !mixed) put(words, boxes[0])
    else {
      for (let i = 0; i < words.length; i += 1) {
        range.setStart(node, i)
        range.setEnd(node, i + 1)
        const box = range.getBoundingClientRect()
        if (box.width) put(words[i], box)
      }
    }
    g.globalAlpha = 1
  }

  texts(root) {
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT)
    while (walk.nextNode()) this.text(walk.currentNode)
  }

  /** 蜡笔线：path 现在画到哪就画到哪 */
  crayon(path, patterns) {
    const { g } = this
    const opacity = shown(path)
    const d = path.getAttribute('d')
    if (!d || !opacity) return
    const style = getComputedStyle(path)
    g.save()
    g.globalAlpha = opacity
    g.lineCap = 'round'
    g.lineWidth = parseFloat(style.strokeWidth)
    g.strokeStyle = patterns[path.dataset.wax]
    const dash = path.dataset.dash
    if (dash) g.setLineDash(dash.split(' ').map(Number))
    g.stroke(new Path2D(d))
    g.restore()
  }

  /** 会滚的那一栏，介绍和单子都在里面：只画露出来的，两头照网页的样子淡掉 */
  list(list, fade) {
    const box = list.getBoundingClientRect()
    const [left, top] = [Math.floor(box.left), Math.floor(box.top)]
    const [wide, high] = [Math.ceil(box.right) - left, Math.ceil(box.bottom) - top]
    const layer = new Snap([left, top, wide, high], this.scale)
    for (const row of list.querySelectorAll('.basics, .story > *, li, .unfold')) {
      if (row.hidden) continue
      const r = row.getBoundingClientRect()
      if (r.bottom < box.top || r.top > box.bottom) continue
      for (const svg of row.querySelectorAll('.hex')) layer.hex(svg)
      layer.texts(row)
      for (const arrow of row.querySelectorAll('.arrow')) layer.stroke(arrow)
    }
    const { g } = layer
    g.globalCompositeOperation = 'destination-in'
    const shade = g.createLinearGradient(0, box.top, 0, box.bottom)
    for (const [at, a] of fade(box.height)) shade.addColorStop(at, `rgb(0 0 0 / ${a})`)
    g.fillStyle = shade
    g.fillRect(left, top, wide, high)
    this.g.drawImage(layer.canvas, left, top, wide, high)
  }

  /** 小图标：一条细线 */
  stroke(svg) {
    const { g } = this
    const r = svg.getBoundingClientRect()
    const opacity = shown(svg)
    if (!opacity || !r.width) return
    const [, , w, h] = svg.getAttribute('viewBox').split(' ').map(Number)
    g.save()
    const turned = parseFloat(getComputedStyle(svg).rotate) || 0          // “另外几人”那枚箭头是横着的转过来的
    g.translate((r.left + r.right) / 2, (r.top + r.bottom) / 2)
    g.rotate(turned * Math.PI / 180)
    const k = (turned % 180 ? r.height : r.width) / w
    g.scale(k, k)
    g.translate(-w / 2, -h / 2)
    g.globalAlpha = opacity
    g.strokeStyle = getComputedStyle(svg).color
    g.lineWidth = 1.6
    g.lineCap = g.lineJoin = 'round'
    g.stroke(new Path2D(svg.querySelector('path').getAttribute('d')))
    g.restore()
  }
}
