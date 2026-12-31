// 每样东西摆在哪。船是正交镜头拍的，人站在船身坐标里（X 船头 -1、船尾 +1；Y 负是左舷，朝观众），这里用和拍船同一套角度换成页面像素。
// 船身坐标、角度和 art/orgs/landship/ship.py 一致，改了一边要改另一边。座位由 tools/site/orgs/landship_seats.mjs 排，写在 seats.js。
import { SEATS } from './seats.js'

const RAD = Math.PI / 180
/** 两套镜头：宽窗低一点，竖窗俯一点。y 是抬开以后每层的地面中心在哪；picture 是图的宽高；r 是头像半宽 */
export const VIEWS = {
  wide: { a: 24.8 * RAD, e: 17 * RAD, s: 507, width: 1440, height: 900, picture: [1440, 600], y: [168, 403, 526, 725], tracks: 20, r: 34, code: 'w' },
  tall: { a: 22 * RAD, e: 33 * RAD, s: 350, width: 820, height: 1180, picture: [820, 560], y: [286, 520, 735, 955], tracks: 20, r: 34, code: 't' },
}
/** 舱：第几层、X 从到、Y 从到、比这层地面高多少 */
export const ROOMS = {
  lead: [0, -.24, .50, -.29, .29, 0],
  sweep: [0, .56, .92, -.33, .10, .085],
  elite: [1, -.235, .91, -.33, .34, 0],
  medical: [2, .16, .91, -.33, .34, 0],
  engineering: [3, -.235, .76, -.33, .34, 0],
}
/** 船身上慢闪的红色航标灯，船身坐标 X、Y、Z（离地） */
export const BEACONS = [[-.327, -.366, .462], [.986, .220, .506], [.845, .042, .573], [.905, -.286, .523], [-.418, .338, .563]]
export const LABELS = 20.5                     // 名字那一行多高
export const TALLNESS = 1.1547 * 2           // 六边形的高是半宽的几倍

/** 船身坐标 → 画稿上的像素。floor 是这层地面中心的纵坐标 */
export const project = (view, floor, X, Y, Z = 0) => [
  view.width / 2 + view.s * (X * Math.cos(view.a) - Y * Math.sin(view.a)),
  floor - view.s * ((X * Math.sin(view.a) + Y * Math.cos(view.a)) * Math.sin(view.e) + Z * Math.cos(view.e)),
]
/** 名字多宽：汉字按一个字宽，拉丁字母按六成 */
export const nameWidth = (name, size) => [...name].reduce((sum, c) => sum + (c.charCodeAt(0) > 255 ? 1 : .6), 0) * size

/** 一个人占的地方，画稿像素。foot 是脚下那一点：头像立在上面，名字写在下面 */
export function figure(view, seat, name, size = 14) {
  const [k, X, Y, Z] = seat
  const [x, y] = project(view, view.y[k], X, Y, Z)
  const tall = view.r * TALLNESS
  const half = Math.max(view.r, nameWidth(name, size) / 2)
  return { x, foot: y, middle: y - tall / 2, box: [x - half, y - tall, x + half, y + LABELS] }
}

const roomShape = (view, floor, room) => {
  const [, x0, x1, y0, y1, z] = room
  return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([X, Y]) => project(view, floor, X, Y, z))
}

export function layoutFor(width, height) {
  const mode = width / height < 1.12 || width < 720 ? 'tall' : 'wide'
  const view = VIEWS[mode]
  const u = Math.min(width / view.width, height / view.height)
  const [left, top] = [(width - view.width * u) / 2, (height - view.height * u) / 2]
  const at = ([x, y]) => [left + x * u, top + y * u]
  const size = Math.max(12 / u, 14)
  const people = Object.fromEntries(Object.entries(SEATS[mode]).map(([name, seat]) => {
    const { x, middle, foot, box } = figure(view, seat, name, size)
    return [name, { x: left + x * u, y: top + middle * u, foot: top + foot * u, r: view.r * u, deck: seat[0], box: [...at(box), ...at(box.slice(2))] }]
  }))
  const tall = mode === 'tall'
  // 部门名：竖窗里下面三层写在左边空处，别的都拉一条引线出去
  const lead = tall
    ? { lead: [[.02, .29], [0, -96]], sweep: [[.80, .10], [0, -118]] }
    : { lead: [[.147, .23], [0, -84]], sweep: [[.92, .02], [146, -26]], elite: [[.91, .02], [122, -20]], medical: [[.91, .02], [122, -20]], engineering: [[.76, -.27], [166, -14]] }
  const labels = Object.fromEntries(Object.entries(ROOMS).map(([key, room]) => {
    if (!lead[key]) return [key, { at: at([28, view.y[room[0]] - 26]), side: 'right', from: null }]
    const [[X, Y], [dx, dy]] = lead[key]
    const from = project(view, view.y[room[0]], X, Y, room[5])
    return [key, { from: at(from), at: at([from[0] + dx, from[1] + dy]), side: dx ? 'right' : 'over' }]
  }))
  const rooms = Object.fromEntries(Object.entries(ROOMS).map(([key, room]) => [key, { deck: room[0], shape: roomShape(view, view.y[room[0]], room).map(at) }]))

  // 档案：夹子和缩在一边的船
  const compact = !tall && u < .92
  const tabs = tall ? 96 : Math.round(112 * Math.min(1, Math.max(.9, u)))
  const edge = tall ? 24 : Math.round(40 * u)
  const file = tall
    ? { left: edge, top: Math.max(230, height * .268), right: width - edge, bottom: height - 88, cover: 204 }
    : { left: Math.round((compact ? 348 / .8 : 372) * u), top: 40 * u, right: width - edge, bottom: height - 40 * u, cover: Math.round((compact ? 212 / .8 : 252) * u) }
  if (!tall) {                                // 特别宽的窗口，夹子不跟着无限拉长
    const most = 1100 * u
    const spare = file.right - file.left - most
    if (spare > 0) { file.left += spare * .5; file.right -= spare * .5 }
  }
  // 手机：夹子竖着放，照片那一面在上，纸在下面占满宽，签排成一行。cover 是上面那一面多高
  const narrow = tall && width < 560
  if (narrow) Object.assign(file, { left: 16, top: 184, right: width - 16, bottom: height - 72, cover: 184 })
  const mini = narrow
    ? { scale: .2, x: width - 116, y: 16, gap: .74 }
    : tall
    ? { scale: .29, x: width / 2 - 30, y: 34, gap: .78 }
    : { scale: .272 * u, x: file.left / 2 + 6 * u, y: 116 * u, gap: 1.24 }
  return { mode, narrow, view, u, width, height, left, top, people, labels, rooms, file: { ...file, tabs }, mini, size: size * u }
}
