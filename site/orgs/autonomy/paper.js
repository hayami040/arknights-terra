// 撕边的纸：房间四周的大撕口、团名和概括的纸条、档案的两张纸。都画在画布上，形状每次一样（同一个种子）。

/** 可以重来的随机数 */
const dice = seed => () => (seed = seed * 16807 % 2147483647) / 2147483647 - .5

/** 沿一圈折线撕：大的起伏加小的毛刺。返回一串点 */
export function tear(corners, { rough = 1, step = 5, seed = 7 } = {}) {
  const next = dice(seed * 7919 + 13)
  const points = []
  let slow = 0
  let mid = 0
  corners.forEach(([x, y], i) => {
    const [a, b] = corners[(i + 1) % corners.length]
    const long = Math.hypot(a - x, b - y)
    const count = Math.max(1, Math.round(long / step))
    for (let k = 0; k < count; k += 1) {
      slow = slow * .93 + next() * 1.3
      mid = mid * .6 + next() * 1.1
      const off = (slow + mid * .7 + next() * .8) * rough * Math.min(1, Math.min(k, count - k) / 3 + .35)
      points.push([x + (a - x) * k / count - (b - y) / long * off, y + (b - y) * k / count + (a - x) / long * off])
    }
  })
  return points
}

export const trace = (context, points) => {
  context.beginPath()
  for (const [x, y] of points) context.lineTo(x, y)
  context.closePath()
}

const inset = ([left, top, right, bottom], by) => [[left + by, top + by], [right - by, top + by], [right - by, bottom - by], [left + by, bottom - by]]

/** 一张撕边的纸，连影子画进 canvas。width、height 是纸的大小；margin 是四周留给影子的 */
export function sheet(canvas, { width, height, margin, ratio, paper, seed, u, tone = null, shadow = .42 }) {
  canvas.width = Math.round((width + margin * 2) * ratio)
  canvas.height = Math.round((height + margin * 2) * ratio)
  Object.assign(canvas.style, { width: `${width + margin * 2}px`, height: `${height + margin * 2}px`, left: `${-margin}px`, top: `${-margin}px` })
  const context = canvas.getContext('2d')
  context.setTransform(ratio, 0, 0, ratio, margin * ratio, margin * ratio)
  const box = [0, 0, width, height]
  const outer = tear(inset(box, 1.6 * u), { rough: 1.5 * u, step: 4 * u, seed })
  context.save()
  context.shadowColor = `rgb(26 14 8 / ${shadow})`
  context.shadowBlur = margin * .62 * ratio
  context.shadowOffsetX = margin * .16 * ratio
  context.shadowOffsetY = margin * .34 * ratio
  context.fillStyle = '#efe9dd'
  trace(context, outer)
  context.fill()
  context.restore()
  context.save()
  trace(context, outer)
  context.clip()
  context.fillStyle = '#f1ece1'                                        // 撕开的地方露出来的白纤维
  context.fillRect(0, 0, width, height)
  trace(context, tear(inset(box, 4.4 * u), { rough: 2.1 * u, step: 3 * u, seed: seed + 3 }))
  context.strokeStyle = 'rgb(96 78 58 / .30)'
  context.lineWidth = 1.1 * u
  context.stroke()
  context.clip()
  context.fillStyle = tone ?? '#d8d3c8'
  context.fillRect(0, 0, width, height)
  const grain = context.createPattern(paper, 'repeat')
  grain.setTransform(new DOMMatrix().scale(.75 * u))
  context.fillStyle = grain
  context.globalAlpha = tone ? .5 : 1
  context.fillRect(0, 0, width, height)
  context.globalAlpha = 1
  const light = context.createLinearGradient(0, 0, width * .5, height)      // 左上来光
  light.addColorStop(0, 'rgb(255 250 238 / .20)')
  light.addColorStop(.5, 'rgb(255 250 238 / 0)')
  light.addColorStop(1, 'rgb(70 50 34 / .10)')
  context.fillStyle = light
  context.fillRect(0, 0, width, height)
  context.restore()
}

/** 整间屋：画进撕口里，四周露一圈白纸茬，里面压一道影子，像真的陷在纸后面 */
export function roomPicture(canvas, { width, height, ratio, room: [left, top, right, bottom], picture, image, u }) {
  canvas.width = Math.round(width * ratio)
  canvas.height = Math.round(height * ratio)
  const context = canvas.getContext('2d')
  context.setTransform(ratio, 0, 0, ratio, 0, 0)
  const [w, h] = [right - left, bottom - top]
  const hole = grow => [[left - grow + 18 * u, top + 26 * u - grow], [left + 60 * u, top - grow], [left + w * .5, top + 5 * u - grow], [right - 90 * u, top - grow], [right + grow - 6 * u, top + 16 * u - grow],
    [right + grow - 10 * u, top + h * .45], [right + grow, bottom - 24 * u + grow], [right - 60 * u, bottom + grow], [left + w * .4, bottom - 4 * u + grow], [left + 30 * u, bottom + grow], [left - grow, bottom - 40 * u], [left + 6 * u - grow, top + h * .5]]
  const rim = tear(hole(15 * u), { rough: 3.4 * u, step: 5 * u, seed: 21 })
  context.save()
  context.shadowColor = 'rgb(60 44 30 / .38)'
  context.shadowBlur = 16 * u * ratio
  context.shadowOffsetY = 5 * u * ratio
  context.fillStyle = '#f1ece1'
  trace(context, rim)
  context.fill()
  context.restore()
  context.save()
  trace(context, rim)
  context.clip()
  const next = dice(4711)                                             // 纸茬里一丝一丝的纤维
  context.lineWidth = .8 * u
  for (const [x, y] of tear(hole(8 * u), { rough: 12 * u, step: 1.6 * u, seed: 5 })) {
    context.strokeStyle = next() > 0 ? 'rgb(255 255 252 / .75)' : 'rgb(150 134 112 / .22)'
    context.beginPath()
    context.moveTo(x, y)
    context.lineTo(x + next() * 13 * u, y + next() * 13 * u)
    context.stroke()
  }
  context.restore()
  const inner = tear(hole(0), { rough: 2.6 * u, step: 5 * u, seed: 33 })
  context.save()
  trace(context, inner)
  context.clip()
  context.fillStyle = '#4b3a2d'
  context.fillRect(left - 20, top - 20, w + 40, h + 40)
  context.drawImage(image, ...picture)
  for (const [blur, alpha, line] of [[26, .55, 10], [7, .60, 3]]) {         // 纸边投在屋里的影子
    context.save()
    context.shadowColor = `rgb(22 12 6 / ${alpha})`
    context.shadowBlur = blur * u * ratio
    context.shadowOffsetX = 3 * u * ratio
    context.shadowOffsetY = 5 * u * ratio
    context.strokeStyle = 'rgb(22 12 6 / .5)'
    context.lineWidth = line * u
    trace(context, inner)
    context.stroke()
    context.restore()
  }
  context.restore()
}
