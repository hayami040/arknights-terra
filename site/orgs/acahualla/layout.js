// 窗口里看得见雨林的哪一块、放大多少；档案的旗、名单怎么摆。两种镜头：横窗平着看过去，竖窗从高一点往下看（scene.js 的 wide、tall）。
import { clamp01, mix } from '../../js/motion.js'
import { SCENE } from './scene.js'

const LEAST = .84                      // 再小，头像底下的字就挤了：窗口再窄就整片左右滚，不再缩
/** keep 是人和旗占的那一块至少要看得见这么宽高，mid 是正中；wood 是开场从哪片树冠里抬起头来 */
const FIT = {
  wide: { keep: [1400, 850], mid: ([w, h]) => [mix(730, 720, clamp01((w - 1300) / 100)), Math.max(450, Math.min(880 - h / 2, 40 + h / 2))], wood: [150, 742, 250, 156] },
  tall: { keep: [806, 1150], mid: ([, h]) => [410, mix(640, 590, clamp01((h - 860) / 290))], wood: [610, 950, 150, 216] },
}
/** 档案：旗的图 700×812（杆子在上面）；face 是旗上头像的圆心和半径，都是旗图里的像素 */
const FILE = {
  wide: { stage: [1440, 900], flag: [0, 0, 1], face: [186, 562, 55], who: [254, 508, 330], why: [132, 642, 440], list: [706, 52, 112, 44], low: 40 },
  tall: { stage: [820, 1180], flag: [-6, 0, .66], face: [352, 606, 74], who: [468, 176, 312], why: [468, 316, 300], list: [40, 40, 566, 88], low: 24 },
  small: { stage: [390, 844], flag: [-14, 0, .34], face: [352, 606, 86], who: [208, 62, 176], why: [208, 150, 164], list: [16, 16, 292, 60], low: 24 },          // 手机：整片雨林比窗口宽、左右滑，档案照窗口的宽来排
}
const PLANE = { wide: [-160, -130, 1760, 1160], tall: [-70, -60, 960, 1300] }          // 虚林子那张图盖住设计稿的哪一块

export function layoutFor(windowWidth, windowHeight) {
  const height = Math.max(560, windowHeight)
  const tall = windowWidth / height < 1.12
  const mode = tall ? 'tall' : 'wide'
  const { keep, mid, wood } = FIT[mode]
  const { frame } = SCENE[mode]
  const width = Math.max(windowWidth, Math.ceil(tall ? keep[0] * LEAST : 0))
  const s = Math.max(Math.min(width / keep[0], height / keep[1]), width / frame[2], height / frame[3], LEAST)
  const seen = [width / s, height / s]
  const middle = mid(seen)
  const view = [0, 1].map(i => Math.min(frame[i] + frame[i + 2] - seen[i], Math.max(frame[i], middle[i] - seen[i] / 2)))
  return { mode, tall, width, height, s, r: 36 * s * (tall ? .92 : 1), view: [...view, ...seen], wood, low: Math.max(6, Math.min(28, height * .03)), small: width > windowWidth, file: fileFor(mode, width, height, windowWidth) }
}

/** 设计稿像素 → 窗口像素；view 不给就是停稳时的 */
export const toWindow = ([x, y], { s, view }) => [(x - view[0]) * s, (y - view[1]) * s]

function fileFor(mode, width, height, windowWidth) {
  const small = width > windowWidth
  const plan = FILE[small ? 'small' : mode]
  const [w, h] = plan.stage
  const u = small ? Math.min(1.3, Math.max(.9, Math.min(windowWidth / w, height / 640))) : Math.min(1.3, Math.max(.78, Math.min(width / w, height / h)))
  const x = Math.max(0, ((small ? windowWidth : width) - w * u) / 2)
  const [fx, fy, big] = plan.flag
  const flag = [x + fx * u, fy * u, 700 * big * u, 812 * big * u]
  const k = big * u
  const back = Math.max(u, width / PLANE[mode][2], height / PLANE[mode][3])
  const jungle = [width / 2 - PLANE[mode][2] * back / 2, Math.min(0, height / 2 - PLANE[mode][3] * back / 2), PLANE[mode][2] * back, PLANE[mode][3] * back]
  const [left, right, top, bottom] = plan.list
  return {
    u, k, flag, jungle,
    read: Math.round(16 * Math.max(1, u)), small: Math.round(14 * Math.max(1, u)),          // 正文、关系和基础档案的字号，取整数
    cloth: [flag[0] + 98 * k, 66 * k, flag[0] + 606 * k, 788 * k],                       // 布占的那一块
    face: [flag[0] + plan.face[0] * k, flag[1] + plan.face[1] * k, plan.face[2] * k],
    who: { left: x + plan.who[0] * u, top: plan.who[1] * u, width: plan.who[2] * u },
    why: { left: x + plan.why[0] * u, top: plan.why[1] * u, width: plan.why[2] * u },
    list: { left: x + left * u, right: width - (small ? windowWidth : width) + x + right * u, top: top * u, bottom: bottom * u },
  }
}
