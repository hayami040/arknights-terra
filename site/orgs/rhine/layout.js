// 每样东西摆在哪。设计稿是 1440×900；窗口更大就等比放大，多出来的宽度把两边推开；窄窗口另排一套。
// 返回的都是页面像素。

import { mix } from '../../js/motion.js'

const WIDE = {
  plates: {
    cmpt: [720, 444], def: [474, 138], bsn: [214, 306], hri: [214, 562], eng: [442, 744],
    stru: [966, 138], eco: [1196, 272], nrg: [1272, 458], orig: [1204, 640], scien: [988, 764],
  },
  guests: { 赫默: [722, 762], 伊芙利特: [600, 762], 白面鸮: [844, 762], 梅尔: [318, 688], 星源: [1064, 458], 麦哲伦: [1128, 806], 斯凯: [566, 624], 戴拉蕾德: [912, 604], 卡罗琳: [1040, 318] },
}

const box = (x, y, w, h) => ({ x, y, w, h, box: [x - w / 2, y - h / 2, x + w / 2, y + h / 2] })

function wide(width, height) {
  const u = Math.min(width / 1440, height / 900)
  const [spareX, spareY] = [width / u - 1440, height / u - 900]
  const place = ([x, y]) => [(720 + (x - 720) * (1 + spareX / 1440 * .7) + spareX / 2) * u, (450 + (y - 450) * (1 + spareY / 900 * .7) + spareY / 2) * u]
  const size = key => (key === 'cmpt' ? [236, 246] : [144, 164])
  const plates = Object.fromEntries(Object.entries(WIDE.plates).map(([key, at]) => [key, box(...place(at), ...size(key).map(v => v * u))]))
  const guests = Object.fromEntries(Object.entries(WIDE.guests).map(([name, at]) => {
    const [x, y] = place(at)
    return [name, { x, y, r: 34 * u }]
  }))
  // 编制线：左右各一根主干，每块牌一截短线
  const trunks = [[plates.cmpt.box[0] - 40 * u, ['def', 'bsn', 'hri', 'eng']], [plates.cmpt.box[2] + 40 * u, ['stru', 'eco', 'nrg', 'orig', 'scien']]]
  const centre = plates.cmpt.y
  const wires = trunks.flatMap(([x, keys], side) => keys.map(key => {
    const plate = plates[key]
    return [[side ? plates.cmpt.box[2] : plates.cmpt.box[0], centre], [x, centre], [x, plate.y], [side ? plate.box[0] : plate.box[2], plate.y]]
  }))
  const caseWidth = Math.min(964 + spareX * .62, 1180) * u
  const caseHeight = Math.min(788 + spareY * .5, 860) * u
  const left = 432 * u + (width - 432 * u - 44 * u - caseWidth) / 2
  return {
    mode: 'wide', u, width, height, plates, guests, wires,
    column: { x: 262 * u + spareX * .06 * u, y: Math.min(322 * u + spareY * .2 * u, height * .4), w: 268 * u },
    file: { left, top: (height - caseHeight) / 2, width: caseWidth, height: caseHeight },
    rowScale: u,
    eye: [width * .40, height * .44],
  }
}

/** 竖窄窗：总辖牌在最上面，事务科一列在左，科研科一列在右，中间留给头像和线 */
function tall(width, height) {
  const w = Math.max(92, Math.min(176, width * .235))
  const u = w / 144
  const edge = Math.max(12, width * .045)
  const top = 56
  const centre = Math.min(1, height * .19 / (246 * u * .9)) * u * .9
  const plates = { cmpt: box(width / 2, top + 123 * centre, 236 * centre, 246 * centre) }
  const start = plates.cmpt.box[3] + 32
  const h = Math.min(164 * u, (height - 60 - start) / 5 - 14)
  const [first, last] = [start + h / 2, height - 60 - h / 2]
  const column = (keys, x, from, to) => keys.forEach((key, i) => { plates[key] = box(x, mix(from, to, i / (keys.length - 1)), w, h) })
  column(['stru', 'eco', 'nrg', 'orig', 'scien'], width - edge - w / 2, first, last)
  const half = (last - first) / 8
  column(['def', 'bsn', 'hri', 'eng'], edge + w / 2, first + half, last - half)
  // 九个不是主任的人，在两列牌中间错开站
  const lane = [edge + w + 26 * u, width - edge - w - 26 * u]
  const r = Math.min(34 * u, (lane[1] - lane[0]) / 5.4)
  const spots = { 赫默: [.5, .02], 伊芙利特: [0, .19], 白面鸮: [1, .19], 戴拉蕾德: [.5, .33], 星源: [1, .42], 梅尔: [0, .50], 卡罗琳: [.5, .63], 麦哲伦: [1, .80], 斯凯: [0, .84] }
  const guests = Object.fromEntries(Object.entries(spots).map(([name, [x, y]]) => [name, { x: mix(lane[0] + r, lane[1] - r, x), y: mix(first, last, y), r }]))
  const wires = Object.entries(plates).filter(([key]) => key !== 'cmpt').map(([, plate]) => {
    const onRight = plate.x > width / 2
    return [[width / 2, plates.cmpt.box[3]], [width / 2, plate.y], [onRight ? plate.box[0] : plate.box[2], plate.y]]
  })
  const caseTop = top + 140
  return {
    mode: 'tall', u, width, height, plates, guests, wires,
    column: { x: edge + 62, y: top + 62, w: 108 },
    file: { left: edge, top: caseTop, width: width - edge * 2, height: height - caseTop - 68 },
    rowScale: Math.min(1, width / 900),
    eye: [width / 2, height * .42],
  }
}

export const layoutFor = (width, height) => (width / height < 1.12 || width < 720 ? tall : wide)(width, height)
