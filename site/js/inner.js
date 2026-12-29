// 建筑里面的界面，在地图这一头要的东西：从近景一直推到建筑面前，那几档更近的图怎么接、什么时候化成底色。
//
// 和国家之间推镜头用同一套镜头算法，只多一条：近景那张图是按地面对齐的，到了跟前要按屋顶对齐，
// 不然楼会散开。所以所有的层一起换一张“对齐用的平面”，换到多高只看镜头的高度。

import { cosPitch, sinPitch } from './camera.js'
import { clamp01, smooth } from './motion.js'

const cotPitch = () => cosPitch / sinPitch
const BLEND = [.30, .75]      // 两档之间走到几成开始换下一档、几成换完
const SOFT = [-.14, .24]     // 近一档图的边：它还比窗口大一点的时候就开始软，等边进到画面里已经看不出是一张方图
// 离终点还差多少（对数倍数，0 是到了）的时候发生什么。莱茵用的就是这几个数；别家要改，写在 tools/site/orgs/<代号>.json 的 push 里
const NORMAL = {
  solid: [.10, .95],          // 全化成底色；开始化
  openAt: .62,                // 里面的界面开场（叫 enter）
  shown: [.04, .34],          // 里面的界面全显出来；开始显
}

/** 同一个镜头，换一张高出 lift 的平面来说 */
export const lifted = (camera, lift) => ({ ...camera, y: camera.y + lift * cotPitch(), h: camera.h - lift })

export class Inner {
  /** raw 是 data/orgs.json 里的一家；groundZ 是近景地砖面离海面多高 */
  constructor(raw) {
    const { push } = raw
    const cot = cotPitch()
    const own = ({ target: [x, y], dist, f }) => ({ x, y: y + push.groundZ * cot, h: dist * sinPitch - push.groundZ, f })
    this.raw = raw
    this.id = raw.id
    this.inside = raw.place
    this.camera = own(push.end)
    this.nearDepth = push.nearDepth ?? null
    this.levels = push.levels.map((level, i) => ({ id: `${raw.id}/${i + 1}`, file: level.file, depth: level.depth ?? null, camera: own(level) }))
    this.colour = push.colour
    this.pace = { ...NORMAL, ...push }
    const [r, g, b] = push.colour
    this.dark = r * .3 + g * .59 + b * .11 < .5         // 底色是暗的：画面上暗的地方先化；是亮的，亮的地方先化
    this.roof = push.planeAt.at(-1)[1] - push.groundZ
    const near = push.planeAt[0]
    // [镜头高度的对数, 平面比地砖面高多少]，从高到低；比近景还高的那一头接回地砖面，飞去别国时才对得上远景
    // 对数从 base 算起：平时是海平面；落点在海平面以下的（阿戈尔），镜头也会到海平面以下，从落点往下一格算
    this.base = push.base ?? 0
    this.planes = [[Math.log(near[0] * 1.7 - this.base), 0], ...push.planeAt.map(([height, plane]) => [Math.log(height - this.base), plane - push.groundZ])]
    this.groundZ = push.groundZ
  }

  /** 镜头在这个高度时，各层按高出地砖面多少的平面对齐 */
  planeLift(camera) {
    const height = Math.log(camera.h + this.groundZ - this.base)
    const { planes } = this
    if (height >= planes[0][0]) return planes[0][1]
    for (let i = 1; i < planes.length; i += 1) {
      const [low, lift] = planes[i]
      const [high, before] = planes[i - 1]
      if (height >= low) return lift + (before - lift) * (height - low) / (high - low)
    }
    return planes.at(-1)[1]
  }

  /** 离屋顶还有多高（对数）。一路上放大多少都照它算 */
  closeness(camera) {
    return Math.log(Math.max(1e-3, camera.h - this.roof))
  }

  /** 离终点还差多少倍（对数），到了是 0 */
  remaining(camera) {
    return this.closeness(camera) - this.closeness(this.camera)
  }

  /** 每一档显出几成、边有多软。near 是近景自己的镜头 */
  stages(camera, near) {
    const now = this.closeness(camera)
    let before = this.closeness(near)
    return this.levels.map(level => {
      const at = this.closeness(level.camera)
      const gone = (before - now) / (before - at)
      const left = now - at
      before = at
      return { level, alpha: smooth(...BLEND, gone), feather: .62 * smooth(...SOFT, left) }
    })
  }

  /** 画面化成底色几成 */
  dissolved(camera) {
    return 1 - smooth(...this.pace.solid, this.remaining(camera))
  }

  /** 镜头高到这里，对齐用的就是普通的地砖面了：换成另一家来管，画面也不会跳 */
  get handover() {
    return Math.exp(this.planes[0][0]) + this.base - this.groundZ
  }

  opening(camera) {
    return this.remaining(camera) < this.pace.openAt
  }

  opacity(camera) {
    return clamp01(1 - smooth(...this.pace.shown, this.remaining(camera)))
  }
}
