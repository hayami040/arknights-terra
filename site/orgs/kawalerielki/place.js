// 赛馆里几样东西在哪：和 art/orgs/kawalerielki/arena/ 里搭模型用的是同一套算式、同样的数，这里投到设计稿坐标上。只有算式，不碰页面。
// 单位米，x 向右、y 朝里、z 朝上。设计稿横窗 1440×900，竖窗 820×1180。

const [A, B] = [44, 31]                 // 场地半长、半宽
export const SHOTS = {
  wide: { cam: [0, -61, 24.9], aim: [0, 6, 11.4], f: 772.1, size: [1440, 900], middle: 450, frame: [-130, -195, 1570, 1095], houses: { nearl: 155, union: 120, armorless: 60, pinus: 25 }, screen: [25.4, 41.1] },
  tall: { cam: [0, -45, 28.5], aim: [0, 6, 15.5], f: 560, size: [820, 1180], middle: 440, frame: [-251, -190, 1071, 1370], houses: { nearl: 133.5, union: 115, armorless: 65, pinus: 46.5 }, screen: [15.6, 39.2] },
}
const minus = (a, b) => a.map((v, i) => v - b[i])
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
const unit = a => { const n = Math.hypot(...a); return a.map(v => v / n) }

/** 一个点投到设计稿上：[x, y, 离镜头多远] */
export function projector({ cam, aim, f, size, middle }) {
  const ahead = unit(minus(aim, cam))
  const right = unit(cross(ahead, [0, 0, 1]))
  const up = cross(right, ahead)
  return p => {
    const d = minus(p, cam)
    const z = dot(d, ahead)
    return [size[0] / 2 + dot(d, right) / z * f, middle - dot(d, up) / z * f, z]
  }
}

/** 离场边 d 米的那一圈上，角度 t 的点；越往外越圆 */
const ring = (t, d) => {
  const n = 5.2 - 2.6 * Math.min(1, Math.max(0, d / 34))
  const [c, s] = [Math.cos(t), Math.sin(t)]
  const r = (Math.abs(c / (A + d)) ** n + Math.abs(s / (B + d)) ** n) ** (-1 / n)
  return [r * c, r * s]
}

/** 绕场一圈的灯带：两个高度之间，横向每 span 米一张图。只留镜头前面的 */
function band(project, d, low, high, span, steps = 360) {
  const out = []
  let length = 0
  let last = ring(0, d)
  let strip = []
  for (let i = 0; i <= steps; i += 1) {
    const at = ring(i / steps * 2 * Math.PI, d)
    length += Math.hypot(at[0] - last[0], at[1] - last[1])
    last = at
    const [a, b] = [project([...at, low]), project([...at, high])]
    if (a[2] < 4 || b[2] < 4) { strip = []; continue }
    strip.push([...a, -length / span, 1], [...b, -length / span, 0])
    if (strip.length > 4) strip.splice(0, 2)
    if (strip.length === 4) out.push(strip[0], strip[1], strip[2], strip[2], strip[1], strip[3])
  }
  return out
}

/** 一块面朝 face 的板，上宽 w、下宽 low；图照上宽平着投，下面两边少一截 */
function plate(project, c, w, h, face, tilt, low = w, u = [0, 1]) {
  const n = [Math.cos(face), Math.sin(face), 0]
  const r = [-n[1], n[0], 0]
  const up = [n[0] * Math.sin(tilt), n[1] * Math.sin(tilt), Math.cos(tilt)]
  const at = (s, t) => project(c.map((v, i) => v + r[i] * s + up[i] * t))
  const inset = (u[1] - u[0]) * (1 - low / w) / 2
  const [a, b, d, e] = [[...at(-low / 2, -h / 2), u[0] + inset, 1], [...at(low / 2, -h / 2), u[1] - inset, 1], [...at(-w / 2, h / 2), u[0], 0], [...at(w / 2, h / 2), u[1], 0]]
  return [a, b, d, d, b, e]
}

// 吊屏的尺寸，和 arena.py 里的一样
const [JX, JY, JZ, K0, K1, HH] = [0, 4, 30, 8.7, 7.5, 9.7]
const TILT = Math.atan2(K0 - K1, HH)

/** 这种窗口里所有会放画面的面，和几处要对准的位置 */
export function placesFor(mode) {
  const shot = SHOTS[mode]
  const project = projector(shot)
  const front = -Math.PI / 2
  const face = (y, z) => [JX, JY - y, JZ + z]
  const [w, z] = shot.screen
  const main = plate(project, face((K0 + K1) / 2 - .10 + .02, 0), 2 * (K0 - 1.95), HH - .5, front, TILT, 2 * (K1 - 1.75))
  const collar = K0 + .34
  const wide = 2 * (collar - 1.8)
  const chamfer = (side, zz, h, half, cut, u) => {                // 斜角上那一小段，颜色接着大面走
    const [p, q] = [[side * (half - cut), -half], [side * half, -(half - cut)]].map(([x, y]) => [JX + x, JY + y])
    const [l, r] = side < 0 ? [q, p] : [p, q]
    const c = [[...project([...l, JZ + zz - h / 2]), u, 1], [...project([...r, JZ + zz - h / 2]), u, 1], [...project([...l, JZ + zz + h / 2]), u, 0], [...project([...r, JZ + zz + h / 2]), u, 0]]
    return [c[0], c[1], c[2], c[2], c[1], c[3]]
  }
  const corner = i => main[i].slice(0, 2)
  const [top, bottom] = [2, 0].map(i => corner(i)[1])
  const [TY, TH] = [B + 1.2, 8.4]
  const slope = h => TY - 6.5 + 4.6 * h / TH
  return {
    shot, project,
    far: {
      ribbon: [[band(project, 2.12, .55, 1.75, 64), 1], [band(project, 17.36, 12.45, 13.95, 84), -.8], [band(project, 37.5, 31, 33.2, 104), .7]],
      blocks: band(project, 2.12, 1.86, 2.5, 62),
      screens: Object.fromEntries(Object.entries(shot.houses).map(([key, degrees]) => {
        const a = degrees * Math.PI / 180
        const [x, y] = ring(a, 36)
        return [key, plate(project, [x, y, z], w, w * .5625, Math.atan2(-y, -x), .10)]
      })),
    },
    near: {
      main,
      collar: [...plate(project, face(collar, HH / 2 + 1.95), wide, 2.2, front, 0), ...chamfer(-1, HH / 2 + 1.95, 2.2, collar, 1.8, .004), ...chamfer(1, HH / 2 + 1.95, 2.2, collar, 1.8, .996)],
      lower: plate(project, face(K1 + .10 - .16, -HH / 2 - .98), 2 * (K1 + .10 - 1.5), 1.05, front, .30, 2 * (K1 + .10 - 1.5) - .65, [1 / 6 - .0945, 1 / 6 + .0865]),
      small: plate(project, [JX, JY - 6.26, JZ + HH / 2 + 4.92], 7.4, 1.75, front, 0),
    },
    /** 吊屏的主屏：左上、右上、右下、左下 */
    screen: [corner(2), corner(5), corner(1), corner(0)],
    top, bottom, centre: (corner(2)[0] + corner(5)[0]) / 2,
    /** 监正会的名字写在主席台正面两道长窗中间 */
    board: project([0, slope(3.85), 3.85]),
  }
}
