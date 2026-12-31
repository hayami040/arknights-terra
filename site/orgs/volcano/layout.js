// 窗口里看得见街的哪一块、放大多少；大路牌怎么摆。两种镜头：横窗平着看过去，竖窗从高一点往下看（scene.js 的 wide、tall）。
import { clamp01, mix } from '../../js/motion.js'
import { SCENE } from './scene.js'

const LEAST = 6 / 7                    // 再小，牌子上的字就小于 12 了：窗口再窄就整条街左右滚，不再缩
/** 两种镜头各要留多大：keep 是牌子占的那一块至少要看得见这么宽高，mid 是正中 */
const FIT = {
  // 底下留一条石板地（878）给“回到汐斯塔”，花池上写字看不清；窗口很扁时先保住最上面那块牌（110）
  wide: { keep: [1400, 850], mid: ([w, h]) => [mix(680, 720, clamp01((w - 1300) / 100)), Math.max(450, Math.min(878 - h / 2, 110 + h / 2))], pool: [560, 652, 300, 188], floor: 864 },
  tall: { keep: [812, 1150], mid: ([, h]) => [410, mix(640, 590, clamp01((h - 860) / 290))], pool: [300, 742, 150, 216], floor: 1146 },
}

export function layoutFor(windowWidth, windowHeight) {
  const height = Math.max(560, windowHeight)
  const tall = windowWidth / height < 1.12
  const mode = tall ? 'tall' : 'wide'
  const { keep, mid, pool, floor } = FIT[mode]
  const { frame } = SCENE[mode]
  const width = Math.max(windowWidth, Math.ceil(tall ? keep[0] * LEAST : 0))
  // 牌子都看得见的前提下尽量大；底图比牌子多画了一圈，窗口再扁再方也不露边
  const s = Math.max(Math.min(width / keep[0], height / keep[1]), width / frame[2], height / frame[3], LEAST)
  const seen = [width / s, height / s]
  const middle = mid(seen)
  const view = [0, 1].map(i => Math.min(frame[i] + frame[i + 2] - seen[i], Math.max(frame[i], middle[i] - seen[i] / 2)))
  // 手机：街照旧左右滑着看，档案另排，正好放进窗口
  const phone = tall && windowWidth < width
  return { mode, tall, phone, width, height, s, view: [...view, ...seen], pool, low: Math.max(3, Math.min(24, height - (floor - view[1]) * s - 13)), name: Math.max(14, 16 * s), role: Math.max(12, 12 * s), sign: phone ? signFor('phone', windowWidth, height) : signFor(mode, width, height) }
}

/** 设计稿像素 → 窗口像素；view 不给就是停稳时的 */
export const toWindow = ([x, y], { s, view }) => [(x - view[0]) * s, (y - view[1]) * s]

/** 一块牌占的地方，连框：六边形一个、字板一个 */
export function boxesOf(name, layout) {
  const { at: [x, y], r, w, h } = SCENE[layout.mode].seats[name]
  const box = (l, t, rr, b) => [...toWindow([l, t], layout), ...toWindow([rr, b], layout)]
  return [box(x - (r + 4) * .866, y - r - 4, x + (r + 4) * .866, y + r + 3), box(x - w / 2 - 2, y + r + 4, x + w / 2 + 2, y + r + 6 + h)]
}

/** 灯串上第几成处在哪（设计稿像素） */
export const ropeAt = ({ p, q, sag }, t) => [mix(p[0], q[0], t), mix(p[1], q[1], t) + sag * Math.hypot(q[0] - p[0], q[1] - p[1]) * 4 * t * (1 - t)]

/** 一串灯从几个人底下过；停稳时应该是 0 */
export function hitsOf(rope, mode) {
  const { seats } = SCENE[mode]
  let hits = 0
  for (const [name, { at: [cx, cy], r, w, h }] of Object.entries(seats)) {
    if (name === rope.a || name === rope.b) continue
    for (let i = 0; i <= 120; i += 1) {
      const [x, y] = ropeAt(rope, i / 120)
      const [dx, dy] = [Math.abs(x - cx), y - cy]
      if ((dx < .866 * (r + 5) && Math.abs(dy) < r + 5 - dx * .577) || (dx < w / 2 + 2 && dy > r + 6 && dy < r + 6 + h)) { hits += 1; break }
    }
  }
  return hits
}

// ---------- 大路牌 ----------
// 头牌连箭头是一张图，字板是另一张图拉到要的大小。数字是 board.py 里的画面像素（横 1440×900，竖 820×1180）

const PARTS = {
  wide: { stage: [1440, 900], image: [56, 8, 920, 624], hub: [296, 288, 94], board: [478, 1362, 132], words: [122, 402, 348, 170], poles: [404, 1132], low: 44, around: [84, 1384] },
  tall: { stage: [820, 1180], image: [8, 24, 804, 394], hub: [160, 191, 68], board: [40, 780, 372], words: [256, 92, 414, 198], poles: [150, 670], low: 104, around: [18, 802] },
  // 同竖窗的那两块牌，缩到窗口那么宽；介绍他的那句挪到字板上，头牌只留名字
  phone: { stage: [820, 0], image: [8, 24, 804, 394], hub: [160, 191, 68], board: [40, 780, 372], words: [256, 92, 414, 198], poles: [150, 670], low: 0, around: [18, 802] },
}
const RIM = 22                         // 字板的边框多宽
export const PAD = 22                  // 字板里头上下各空多少
export const GAP = 20                  // 这里的人和外面的人之间

const PHONE_TOP = 36                   // 手机上头牌从标题底下开始
const PHONE_LOW = 60                   // 手机上底下留给两个按钮

function signFor(mode, width, height) {
  const plan = PARTS[mode]
  const [phone, tall] = [mode === 'phone', mode !== 'wide']
  const k = phone ? width / plan.stage[0] : Math.min(1.3, Math.max(.8, Math.min(width / plan.stage[0], height / plan.stage[1])))
  const x = (width - (plan.around[0] + plan.around[1]) * k) / 2
  const y = phone ? PHONE_TOP : Math.max(0, (height - plan.stage[1] * k) / 2) * .8
  const [l, r, t] = plan.board
  const [hx, hy, hr] = plan.hub
  // 一行最多 38 个字，剩下的宽度左右分；横窗里头牌压住字板左边一条，分的时候让开
  const font = Math.max(16, Math.round(16 * k)), wide = (r - l) * k, hidden = mode === 'wide' ? 16 * k : 0
  const top = mode === 'wide' ? Math.max(38, 38 * k) : PAD          // 横窗的箭头尖伸进字板，字从它底下开始
  const least = phone ? [16, 16] : tall ? [24, 20] : [50 * k, 26]
  const inner = Math.min(38 * font, wide - least[0] - least[1])
  const left = Math.max(least[0], hidden + (wide - hidden - inner) / 2)
  return {
    k, tall, phone, font, top, pads: [left, wide - left - inner], rim: RIM * k,
    image: [x + plan.image[0] * k, y + plan.image[1] * k, plan.image[2] * k, plan.image[3] * k],
    hub: [x + hx * k, y + hy * k, hr * k],
    board: { left: x + l * k, top: y + t * k, width: (r - l) * k, room: height - y - t * k - (RIM + plan.low) * k - top - PAD - (phone ? PHONE_LOW : 0) },
    words: { left: x + plan.words[0] * k, top: y + plan.words[1] * k, width: plan.words[2] * k, height: plan.words[3] * k },
    poles: plan.poles.map(at => x + at * k),
  }
}
