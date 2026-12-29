// 薄片队伍怎么排、抽出来一路怎么走。只有算式，长度都是设计稿的像素（1440×900），由外面乘缩放。

const mix = (a, b, t) => a + (b - a) * t
const clamp01 = v => Math.min(1, Math.max(0, v))
const smooth = (from, to, v) => {
  const t = clamp01((v - from) / (to - from))
  return t * t * (3 - 2 * t)
}

// 队伍沿一条弧线走：左边远处平着进来，拐下来，往右下角走近。每行是 [第几个位置, x, 离底边多高, 大小, 转多少]
const PATH = [
  [-9, -120, 452, .118, .98], [-7, -30, 446, .128, .92], [-5, 62, 424, .140, .84], [-3, 150, 380, .153, .74],
  [-1, 230, 312, .168, .63], [1, 298, 226, .184, .52], [3, 352, 124, .201, .42], [5, 392, 6, .219, .34], [7, 420, -130, .238, .28],
]

/** 过这几个点的光滑曲线，取第 at 个位置 */
function along(at, column) {
  const i = Math.min(PATH.length - 2, Math.max(0, Math.floor((at - PATH[0][0]) / 2)))
  const t = (at - PATH[i][0]) / 2
  const [a, b, c, d] = [i - 1, i, i + 1, i + 2].map(j => PATH[Math.min(PATH.length - 1, Math.max(0, j))][column])
  return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
}

export const ROW_FROM = PATH[0][0]
export const ROW_TO = PATH.at(-1)[0]

/** 队伍里第 at 个位置长什么样：0 是要抽的那一个，负的在远处 */
export function rowPose(at, { height, scale = 1 }) {
  return {
    x: along(at, 1) * scale, y: height - along(at, 2) * scale, k: along(at, 3) * scale,
    yaw: along(at, 4), pitch: -.20, roll: .035,
    cover: .95, fog: smooth(-1.5, -8.5, at), alpha: 1, warm: 0,
  }
}

/** 从队伍里到停稳：先往上抽，再转过来、飞到面前 */
export function between(from, to, t) {
  const rise = smooth(0, .36, t)
  const come = smooth(.20, 1, t)
  return {
    x: mix(from.x, to.x, come), y: mix(from.y, to.y, come) - 150 * rise * (1 - come), k: Math.exp(mix(Math.log(from.k), Math.log(to.k), come)),
    yaw: mix(from.yaw, to.yaw, smooth(.30, .97, t)), pitch: mix(from.pitch, to.pitch, come), roll: mix(from.roll, to.roll, come),
    cover: from.cover * (1 - rise), fog: from.fog * (1 - rise), alpha: 1, warm: 3.2 * t * (1 - t),
  }
}
