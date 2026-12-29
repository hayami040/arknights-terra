// 档案盒面上有什么：磨砂时看得见的白徽记、标签、夹子、螺丝；变清以后的压槽、螺丝。都画在画布上，贴到板面。
import { LOGOS } from './logos.js'

const make = (width, height, scale) => {
  const canvas = document.createElement('canvas')
  canvas.width = Math.round(width * scale)
  canvas.height = Math.round(height * scale)
  const g = canvas.getContext('2d')
  g.scale(scale, scale)
  return [canvas, g]
}

/** 把一个标志画进框里，靠中对齐 */
export function drawLogo(g, { viewBox: [left, top, width, height], d, rule = 'nonzero' }, x, y, wide, colour) {
  const scale = wide / width
  g.save()
  g.translate(x - wide / 2, y - height * scale / 2)
  g.scale(scale, scale)
  g.translate(-left, -top)
  g.fillStyle = colour
  g.fill(new Path2D(d), rule)
  g.restore()
}

function screw(g, x, y, r) {
  const ring = g.createRadialGradient(x, y, 0, x, y, r)
  ring.addColorStop(0, '#6d6a66')
  ring.addColorStop(.18, '#8d8984')
  ring.addColorStop(.3, '#f7f5f1')
  ring.addColorStop(.52, '#c9c3b8')
  ring.addColorStop(.7, '#efece5')
  ring.addColorStop(.86, 'rgb(150 138 120 / .75)')
  ring.addColorStop(1, 'rgb(150 138 120 / 0)')
  g.fillStyle = ring
  g.beginPath()
  g.arc(x, y, r, 0, 7)
  g.fill()
  g.strokeStyle = 'rgb(70 66 62 / .8)'
  g.lineWidth = r * .1
  g.beginPath()
  for (const a of [.4, .4 + Math.PI / 2]) {
    g.moveTo(x - Math.cos(a) * r * .24, y - Math.sin(a) * r * .24)
    g.lineTo(x + Math.cos(a) * r * .24, y + Math.sin(a) * r * .24)
  }
  g.stroke()
}

/** 压出来的槽：一道暗、下面贴一道亮 */
function groove(g, points, close = false) {
  const trace = shift => {
    g.beginPath()
    points.forEach(([x, y], i) => (i ? g.lineTo(x, y + shift) : g.moveTo(x, y + shift)))
    if (close) g.closePath()
    g.stroke()
  }
  g.lineJoin = 'round'
  g.lineCap = 'round'
  g.lineWidth = 1.6
  g.strokeStyle = 'rgb(255 255 255 / .85)'
  trace(1.5)
  g.lineWidth = 1.3
  g.strokeStyle = 'rgb(150 137 118 / .55)'
  trace(0)
}

/** 磨砂面 */
export function frostMarks(width, height, scale) {
  const [canvas, g] = make(width, height, scale)
  drawLogo(g, LOGOS.emblem, width * .56, height * .52, width * .46, 'rgb(255 255 255 / .92)')
  // 左上角的标签：白底，小徽记，一段涂黑的
  g.fillStyle = 'rgb(255 255 255 / .94)'
  g.fillRect(width * .085, height * .115, width * .175, height * .105)
  drawLogo(g, LOGOS.emblem, width * .218, height * .184, width * .045, '#22211f')
  g.fillStyle = '#22211f'
  g.fillRect(width * .195, height * .128, width * .048, height * .018)
  g.fillRect(width * .098, height * .170, width * .066, height * .024)
  g.fillStyle = 'rgb(34 33 31 / .55)'
  g.fillRect(width * .098, height * .132, width * .082, height * .010)
  g.fillStyle = 'rgb(168 150 128 / .7)'
  g.fillRect(width * .035, 0, width * .05, height * .05)
  screw(g, width * .965, height * .045, width * .019)
  screw(g, width * .03, height * .958, width * .019)
  return canvas
}

/** 清了以后的盒面：四角螺丝、一圈压槽，中间留空放字。embossed 时左下角压一枚大徽记（那里没有字才压） */
export function caseMarks(width, height, scale, embossed) {
  const [canvas, g] = make(width, height, scale)
  const [l, t, r, b] = [16, 16, width - 16, height - 16]
  const c = 26
  groove(g, [[l + c + 92, t], [r - c - 40, t], [r - c, t + 0], [r, t + c], [r, b - c - 70], [r - 10, b - c - 58], [r - 10, b - c - 8], [r - c - 18, b], [l + c, b], [l, b - c], [l, t + c + 64], [l + 10, t + c + 52], [l + 10, t + c + 10], [l + c + 22, t]], true)
  groove(g, [[width * .60, t + 5], [width * .60 + 9, t + 12], [width * .69, t + 12], [width * .69 + 9, t + 5]])
  g.fillStyle = 'rgb(186 164 140 / .62)'
  g.fillRect(34, 0, 52, 13)
  if (embossed) drawLogo(g, LOGOS.emblem, embossed.x, height - embossed.up, embossed.wide, 'rgb(255 255 255 / .62)')
  for (const [x, y] of [[l + 9, t + 9], [r - 9, t + 9], [l + 9, b - 9], [r - 9, b - 9]]) screw(g, x, y, 9)
  return canvas
}
