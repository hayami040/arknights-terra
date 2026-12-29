// 陶片背面的黑像画：figures.js 里的矢量画成一张给着色器用的图。红 = 黑釉，绿 = 刻线，蓝 = 红彩。

import { FIGURES } from './figures.js'

const [WIDE, HIGH] = [440, 250]

/** 返回画布，四边已经留空 */
export function drawFigure(name, canvas = document.createElement('canvas')) {
  const figure = FIGURES[name]
  canvas.width = 1408
  canvas.height = 800
  const g = canvas.getContext('2d')
  g.fillStyle = '#000'
  g.fillRect(0, 0, canvas.width, canvas.height)
  if (!figure) return canvas
  const k = canvas.width / WIDE
  g.setTransform(k, 0, 0, k, 0, 0)
  g.lineJoin = 'miter'
  g.lineCap = 'butt'
  // 三样各占一个颜色通道，叠在一起互不影响
  g.globalCompositeOperation = 'lighter'
  g.fillStyle = '#f00'
  g.fill(new Path2D(figure.black), 'evenodd')
  if (figure.red) { g.fillStyle = '#00f'; g.fill(new Path2D(figure.red), 'evenodd') }
  g.strokeStyle = '#0f0'
  for (const [width, line] of figure.cut) { g.lineWidth = width; g.stroke(new Path2D(line)) }
  return canvas
}

export const RATIO = WIDE / HIGH
