// 每样东西摆在哪：谁坐哪块看台、窗口里看得见赛馆的哪一块、推到吊屏跟前又是哪一块；线从哪出发到哪停、压没压到字。只有算式，不碰页面。
// 人跟着赛馆那张图走：设计稿横窗 1440×900、竖窗 820×1180，等比放大，再宽再高露出更多的赛馆，不把人推开。座位由 docs/次级势力/大骑士领/静帧/排位.mjs 排出来。

import { route } from '../../js/wires.js'
import { placesFor } from './place.js'

export const SEATS = {
  wide: { 焰尾: [1166, 440], 罗素: [804, 370], 临光: [274, 440], 玛恩纳: [274, 305], 瑕光: [46, 604], 鞭刃: [198, 462], '斯尼茨·临光': [198, 309], '西里尔·临光': [46, 500], 约兰塔: [122, 313], 光头马丁: [46, 318], 弗格瓦尔德: [122, 484], 野鬃: [1318, 484], 远牙: [1166, 305], 灰毫: [1394, 318], 杰米: [1318, 313], 正义骑士号: [1394, 502], 白金: [1050, 428], 罗伊: [1050, 302], 莫妮克: [970, 302], 玄铁: [890, 302], 前任白金: [890, 422], 马克维茨: [488, 424], 恰尔内: [488, 302], 麦基: [408, 302], 砾: [636, 370], 德米安: [720, 370] },
  tall: { 焰尾: [708, 544], 罗素: [340, 396], 临光: [42, 650], 玛恩纳: [112, 544], 瑕光: [42, 446], 鞭刃: [182, 318], '斯尼茨·临光': [112, 442], '西里尔·临光': [42, 548], 约兰塔: [112, 646], 光头马丁: [42, 322], 弗格瓦尔德: [112, 320], 野鬃: [778, 322], 远牙: [778, 446], 灰毫: [708, 320], 杰米: [708, 442], 正义骑士号: [778, 548], 白金: [560, 430], 罗伊: [562, 316], 莫妮克: [634, 318], 玄铁: [632, 434], 前任白金: [616, 536], 马克维茨: [258, 316], 恰尔内: [190, 436], 麦基: [260, 430], 砾: [480, 396], 德米安: [410, 396] },
}

const SHORT = { '斯尼茨·临光': '斯尼茨', '西里尔·临光': '西里尔' }
/** 看台上写短名，档案里写全名 */
export const nameOf = name => SHORT[name] ?? name
/** 选中的人放大多少 */
export const BIG = 1.2
const TITLE = '大骑士领'
const KINDS = {
  wide: { size: [1440, 900], r: 39, font: 14, stop: 790, file: [-612, 576, 1000], clear: 34 },          // file：推近以后主屏上能写字的一块，左、右（离正中多远），主屏放到多高
  tall: { size: [820, 1180], r: 33, font: 13, stop: 1070, file: [-368, 368, 1230], clear: 40 },
}
const places = { wide: placesFor('wide'), tall: placesFor('tall') }

export function layoutFor(width, height, teams) {
  const tall = width / height < 1.12
  const mode = tall ? 'tall' : 'wide'
  const kind = KINDS[mode]
  const { shot, screen, top, bottom, centre, board } = places[mode]
  const [w, h] = kind.size
  const { frame } = shot
  const u = Math.max(Math.min(width / w, height / h), width / (frame[2] - frame[0]), height / (frame[3] - frame[1]))
  // 窗口里看得见设计稿的哪一块
  const [wide, high] = [width / u, height / u]
  const view = [w / 2 - wide / 2, Math.min(frame[3] - high, Math.max(frame[1], h / 2 - high / 2)), wide, high]
  const place = ([x, y]) => [(x - view[0]) * u, (y - view[1]) * u]
  // 推到跟前：主屏放到 kind.file[2] 那么高，上沿离窗口顶 clear
  const close = kind.file[2] / (bottom - top)
  const above = kind.clear + Math.max(0, high - h) / 2
  const end = [centre - wide / close / 2, top - above / close, wide / close, high / close]
  const middle = width / 2
  const edge = Math.max(middle + kind.file[0] * u, 16)          // 手机上屏比窗口还宽，字离窗口边至少留 16
  const sheet = { left: edge, top: (above + (tall ? 14 : 12)) * u, width: Math.min(middle + kind.file[1] * u, width - 16) - edge }
  sheet.height = Math.min(height - (tall ? 84 : 92) * Math.max(.8, u), (above + kind.file[2] - 30) * u) - sheet.top
  const font = Math.max(12, kind.font * u)
  const own = Math.max(14, (tall ? 17 : 21) * u)
  const at = place(board)
  const half = teams.board.length * own * .53 + 6
  const brand = screen.map(place)
  const people = SEATS[mode]
  return {
    mode, tall, u, width, height, font, r: kind.r * u, view, end, close, file: sheet, place, middle,
    seats: Object.fromEntries(Object.entries(people).map(([name, spot]) => [name, place(spot)])),
    board: { x: at[0], y: at[1], font: own, box: [at[0] - half, at[1] - own * .60, at[0] + half, at[1] + own * .60] },
    screen: brand,
    words: [[teams.board, [at[0] - half, at[1] - own * .60, at[0] + half, at[1] + own * .60]], [TITLE, [place([places[mode].near.collar[0][0] - 6, 0])[0], brand[0][1] - 60 * u, place([places[mode].near.collar[1][0] + 6, 0])[0], brand[2][1] + 20 * u]]],
    bounds: [10, place([0, tall ? 286 : 250])[1], width - 10, Math.min(height - 10, place([0, kind.stop])[1])],
  }
}

/** 一个人占的地方：六边形和名字 */
export function footprint([x, y], name, r, font, chosen = false) {
  const size = chosen ? r * BIG : r
  const half = nameOf(name).length * font / 2 + (chosen ? 8 : 2)
  const top = y + size + (chosen ? 3 : 2)
  return { ball: [x, y, size], text: [x - half, top, x + half, top + font + (chosen ? 9 : 6)] }
}

const along = ([a, q, z], t) => {
  const s = 1 - t
  return [s * s * a[0] + 2 * s * t * q[0] + t * t * z[0], s * s * a[1] + 2 * s * t * q[1] + t * t * z[1]]
}
const inHexagon = ([px, py], [x, y, r], pad) => {
  const size = r + pad
  const across = Math.abs(px - x)
  return across < size * .866 && Math.abs(py - y) < size - across * .577
}
const inBox = ([x, y], box, pad) => x > box[0] - pad && x < box[2] + pad && y > box[1] - pad && y < box[3] + pad
const touches = (p, foot, pad) => inHexagon(p, foot.ball, pad) || inBox(p, foot.text, pad)
const STEPS = 240

/** 线露出来的一截：走出选中的人（六边形和名字都算）才开始，碰到对方（六边形或名字）就停 */
export function visible(curve, from, to) {
  let start = 0
  let end = 1
  for (let i = STEPS; i >= 0; i -= 1) if (touches(along(curve, i / STEPS), from, 3)) { start = i / STEPS; break }
  for (let i = Math.ceil(start * STEPS); i <= STEPS; i += 1) if (touches(along(curve, i / STEPS), to, 3)) { end = i / STEPS; break }
  return [start, end]
}

/** 露出来的一截压到了谁：别人的头像和名字、两头自己的名字、监正会的名字、吊屏 */
export function pressed(curve, [start, end], people, words) {
  const hit = new Set()
  for (let i = 0; i <= STEPS; i += 1) {
    const p = along(curve, start + (end - start) * i / STEPS)
    for (const [name, foot] of people) if ((foot.ball && inHexagon(p, foot.ball, 0)) || inBox(p, foot.text, 0)) hit.add(name)
    for (const [name, box] of words) if (inBox(p, box, 0)) hit.add(name)
  }
  return [...hit]
}

/** 线至少露出这么长（设计稿像素），不然看不见，也分不出粗细 */
export const LEAST = { strong: 34, weak: 28 }

/**
 * 从 name 看过去，他的每条线怎么绕、露哪一截。list 是 [{ other, strong, … }]，seen 是这时看得见的其他人。近的先绕。
 * 挨着坐的两个人，直着连整条都在头像底下：改成从头顶或脚下拱过去，拱到露得出来为止
 */
export function wind(name, list, seen, { seats, r, font, words, bounds, u }) {
  const from = seats[name]
  const away = other => Math.hypot(seats[other][0] - from[0], seats[other][1] - from[1])
  const near = new Set(list.map(item => item.other))
  const foot = new Map(seen.map(other => [other, footprint(seats[other], other, r, font)]))
  const me = footprint(from, name, r, font, true)
  const done = []
  return [...list].sort((a, b) => away(a.other) - away(b.other)).map(item => {
    const to = seats[item.other]
    const it = foot.get(item.other)
    const others = seen.filter(other => other !== item.other).map(other => [other, foot.get(other)])
    const blocks = [...others.flatMap(([other, box]) => [box.ball, box.text].map(shape => ({ box: shape, cost: near.has(other) ? 2 : 1 }))), ...words.map(([, box]) => ({ box, cost: 1 }))]
    const judge = curve => {
      const span = visible(curve, me, it)
      const [a, z] = span.map(t => along(curve, t))
      const middle = along(curve, (span[0] + span[1]) / 2)
      const long = (Math.hypot(a[0] - middle[0], a[1] - middle[1]) + Math.hypot(z[0] - middle[0], z[1] - middle[1])) / u
      return { curve, from: span[0], to: span[1], long, pressed: pressed(curve, span, [...others, [name, { text: me.text }], [item.other, { text: it.text }]], words) }
    }
    const least = item.strong ? LEAST.strong : LEAST.weak
    let best = judge(route(from, to, { blocks, view: bounds, others: done, ends: [[...from, r], [...to, r]] }).curve)
    if (best.long < least || best.pressed.length) {
      const cost = shape => shape.pressed.length * 3 + Math.max(0, least + 4 - shape.long) / 10
      let least1 = cost(best)
      const [dx, dy] = [to[0] - from[0], to[1] - from[1]]
      const length = Math.hypot(dx, dy)
      for (let i = 2; i <= 34 && least1 > .01; i += 1) {
        const lift = (i % 2 ? -1 : 1) * Math.floor(i / 2) * r * .28 * (length < r * 4 ? 1 : 2)
        const side = dx > 0 || (dx === 0 && dy > 0) ? 1 : -1                  // 先往上拱
        const shape = judge([from, [(from[0] + to[0]) / 2 + dy / length * lift * side, (from[1] + to[1]) / 2 - dx / length * lift * side], to])
        const now = cost(shape) + Math.abs(lift) / r * .004
        if (now < least1 - .02) [best, least1] = [shape, now]
      }
    }
    done.push(best.curve)
    return { ...item, shape: { ...best, hits: best.pressed.length } }
  })
}
