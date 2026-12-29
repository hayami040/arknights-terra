// 双塔广场的镜头、站位、绕线。站在柱廊南口里平着看，天际线在上面，地面从塔脚一直铺到画面下沿，照书 5_020。
// 底图（art/orgs/twintowers/plaza.py）用的是同一台镜头，数在 camera.json；改了这里的数，底图要重渲。
// 单位：两座塔的中心在 x = ±.27。镜头在原点，往前走 d，离地 h。

import { pointOn, route } from '../../js/wires.js'

export const SHOTS = {
  wide: { base: [1440, 900], pad: [360, 280, 360, 380], sky: 178, f: 850, h: .235, r: 40 },
  tall: { base: [820, 1180], pad: [180, 420, 180, 380], sky: 205, f: 850, h: .235, r: 48 },
}
/** 头像的大小按人定，不按远近：按真透视缩，最远的女皇会最小 */
const BIG = { 伊维格娜德: 1.22, 赫琳玛特: 1.22, 巫王: 1.22 }
/** 每个人的落脚点，设计稿像素。按“和谁有关系就离谁近”排，不代表编制 */
export const SEATS = {
  wide: { 伊维格娜德: [590, 412], 赫琳玛特: [850, 412], 布兰特: [446, 430], 薇薇安娜: [322, 436], 露辛达: [190, 448], 珂拉: [500, 572], 塑心: [195, 684], 洛里斯: [330, 640], 尤利娅: [80, 560], 扬: [70, 800], 深律: [996, 430], 折光: [1120, 436], 弗莱蒙特: [960, 572], 埃芒加德: [1250, 448], 止颂: [1130, 620], 黑键: [1347, 678], 格哈德: [1070, 760], 巫王: [720, 852], 希曼夫人: [430, 830], 艾曼纽: [270, 816] },
  tall: { 伊维格娜德: [280, 452], 赫琳玛特: [540, 452], 布兰特: [107, 435], 薇薇安娜: [213, 620], 露辛达: [58, 602], 珂拉: [60, 725], 塑心: [339, 769], 洛里斯: [190, 890], 尤利娅: [61, 930], 扬: [161, 1043], 深律: [679, 460], 折光: [756, 600], 弗莱蒙特: [560, 610], 埃芒加德: [755, 746], 止颂: [547, 759], 黑键: [729, 905], 格哈德: [675, 1075], 巫王: [470, 1120], 希曼夫人: [330, 1140], 艾曼纽: [277, 1018] },
}
const FOUNTAIN = 1.47
const STAIRS = 1.6

const cross = (a, b, pad = 0) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > -pad && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > -pad
const through = (curve, box) => {
  for (let i = 0; i <= 80; i += 1) {
    const [x, y] = pointOn(curve, i / 80)
    if (x > box[0] + 1 && x < box[2] - 1 && y > box[1] + 1 && y < box[3] - 1) return true
  }
  return false
}

/** 石座顶面有一道槽，六边形插在里面。槽的前沿比石座正面的上沿高出多少，占正面高度几成；槽画在 plinth-slot 图里（plaza.py 的 plinths()），两边要一致 */
const LIP = 6.1 / 24
/** 一个人占的地方：六边形立在石座上，石座正面刻名字。y 是石座底边，lip 以下的六边形埋在槽里看不见 */
function body(name, [x, y], r, font) {
  const half = Math.max(r * .72, name.length * font / 2 + 7)
  const high = font + 9
  const foot = y - high
  const tag = font * 3.9
  return {
    x, y, r, half, high, middle: foot - r + 2, lip: foot - high * LIP,
    hex: [x - r * .87, foot - 2 * r + 2, x + r * .87, foot],
    base: [x - half, foot, x + half, y],
    box: [x - Math.max(half, r * .87), foot - 2 * r + 2, x + Math.max(half, r * .87), y],
    // “档案 ›”挂在哪：右边、左边、石座脚前
    tags: [[x + r * .87 + 3, foot - 27, x + r * .87 + 3 + tag, foot - 2], [x - r * .87 - 3 - tag, foot - 27, x - r * .87 - 3, foot - 2], [x - tag / 2, y + 5, x + tag / 2, y + font + 9]],
  }
}

/** 这么大的窗口里，画面怎么摆、人站在哪。都是页面像素 */
export function stageFor(width, height) {
  const kind = width < height ? 'tall' : 'wide'
  const shot = SHOTS[kind]
  const [w, h] = shot.base
  const u = Math.min(width / w, height / h)
  const font = Math.max(12.5, 15 * u)
  const put = ([x, y]) => [width / 2 + (x - w / 2) * u, height / 2 + (y - h / 2) * u]
  const row = d => shot.sky + shot.f * shot.h / d             // 地面上离镜头 d 的那一行
  const places = new Map(Object.entries(SEATS[kind]).map(([name, at]) => [name, body(name, put(at), Math.max(28, shot.r * u) * (BIG[name] ?? 1), font)]))
  const pool = .135 * shot.f / FOUNTAIN
  const steps = .5 * shot.f / STAIRS
  return {
    kind, shot, u, width, height, font, places, put,
    table: kind === 'tall' ? 'tall' : u < .76 ? 'tiny' : u < .9 ? 'small' : 'wide',          // 用哪一份先绕好的线
    back: ([x, y]) => [(x - width / 2) / u + w / 2, (y - height / 2) / u + h / 2],
    // 线不许过的：喷泉、塔前台阶
    solid: [[w / 2 - pool, row(FOUNTAIN) - 40, w / 2 + pool, row(FOUNTAIN) + 14], [w / 2 - steps, -h, w / 2 + steps, row(STAIRS)]].map(([l, t, r, b]) => [...put([l, t]), ...put([r, b])]),
    far: put([0, row(STAIRS)])[1],
    /** 页面上的一点在设计稿里的哪一行 */
    line: y => (y - height / 2) / u + h / 2,
    picture: { left: width / 2 - (w / 2 + shot.pad[0]) * u, top: height / 2 - (h / 2 + shot.pad[1]) * u, width: (w + shot.pad[0] + shot.pad[2]) * u, height: (h + shot.pad[1] + shot.pad[3]) * u },
  }
}

/** 脚下的圈：地上的正圆，照这一行的透视压扁；最靠下的几行真算会变成竖着的蛋形，压扁到 .58 为止 */
export function ringOf(stage, name, k) {
  const at = stage.places.get(name)
  const rx = (at.half + 9 * stage.u) * k
  return { x: at.x, y: at.y - 1, rx, ry: Math.max(3, rx * Math.min(.58, (stage.line(at.y) - stage.shot.sky) / stage.shot.f)) }
}
const discOf = (stage, name) => {
  const { x, y, rx, ry } = ringOf(stage, name, 1.02)
  return [x - rx, y, x + rx, y + ry]
}

/** 这一点在不在广场的地面上：还原到地面坐标，看在不在柱廊环里 */
function onPlaza(stage, [x, y]) {
  const { shot, u, width } = stage
  const k = (stage.line(y) - shot.sky) / shot.h
  if (k <= 0) return false
  const [side, d] = [(x - width / 2) / u / k, shot.f / k]
  return d < 1.1 || (side / .83) ** 2 + ((d - 1.1) / .73) ** 2 < 1
}

/** 这条线压到了几样不该压的：别人和两头自己的头像、名字，“档案 ›”，别人脚下的圈，喷泉、台阶，或者离开了广场地面 */
export function wrongOf(stage, name, other, curve, tag, ties) {
  const { places } = stage
  const boxes = [...[...places.values()].flatMap(at => [at.hex, at.base]), places.get(name).tags[tag], ...stage.solid, ...ties.map(tie => otherOf(tie, name)).filter(n => n !== other).map(n => discOf(stage, n))]
  const grounded = Array.from({ length: 41 }, (_, i) => pointOn(curve, i / 40)).every(p => onPlaza(stage, p) && p[1] < stage.height)
  return boxes.filter(box => through(curve, box)).length + (grounded ? 0 : 1)
}

/**
 * 选中一个人时他的全部线，和“档案 ›”放哪。线从他脚下的圈边出发，落到对方的圈边，只走石板：
 * 绕开所有人的头像和名字（两头自己的也算）、别人脚下的圈、喷泉、台阶。ties 要先强后弱。
 */
export function wiresOf(stage, name, ties) {
  let best = null
  for (const tag of stage.places.get(name).tags) {              // 先试右边，挡了线再换左边、脚前
    const next = lay(stage, name, ties, tag)
    if (!best || next.bad < best.bad) best = next
    if (!next.bad) break
  }
  return best
}

const TURNS = [0, -.45, .45, -.9, .9]
const MORE = [0, -.45, .45, -.9, .9, -1.35, 1.35, -1.8, 1.8]
const otherOf = (tie, name) => (tie.a === name ? tie.b : tie.a)

function lay(stage, name, ties, tag) {
  const { places, width, height } = stage
  const names = [...places.keys()]
  const fits = tag[0] > 6 && tag[2] < width - 6 && tag[3] < height - 4 && names.every(n => n === name || !(cross(tag, places.get(n).hex) || cross(tag, places.get(n).base)))
  const shapes = names.flatMap(n => [places.get(n).hex, places.get(n).base])
  const blocks = [...shapes, tag, ...stage.solid].map(box => ({ box, cost: 3 }))
  const rings = ties.map(tie => ({ name: otherOf(tie, name), box: discOf(stage, otherOf(tie, name)), cost: 3 }))
  const view = [14, stage.far, width - 14, height - 8]
  const done = []
  const curves = new Map()
  let bad = fits ? 0 : 1
  for (const tie of ties) {
    const other = otherOf(tie, name)
    const [from, to] = [ringOf(stage, name, 1.35), ringOf(stage, other, 1.02)]
    const rim = (ring, toward, turns) => {
      const angle = Math.atan2((toward.y - ring.y) / ring.ry, (toward.x - ring.x) / ring.rx)
      return turns.map(turn => [ring.x + Math.cos(angle + turn) * ring.rx, ring.y + Math.sin(angle + turn) * ring.ry])
    }
    const mine = [...blocks, ...rings.filter(ring => ring.name !== other)]
    const own = [places.get(name).hex, places.get(name).base, tag, places.get(other).hex, places.get(other).base]
    let best = null
    const seek = turns => {
      for (const a of rim(from, to, turns)) {
        for (const b of rim(to, from, turns)) {
          const next = route(a, b, { blocks: mine, view, others: done })
          const long = Math.hypot(a[0] - b[0], a[1] - b[1]) / stage.u
          next.score += long * .0004 + Math.max(0, 70 - long) * .06          // 挨着站的两个人，线从脚前面绕一下，不然两圈一碰就看不见线了
          if (!best || next.score < best.score) best = next
        }
      }
    }
    seek(TURNS)
    if (best.hits || Math.hypot(best.curve[0][0] - best.curve[2][0], best.curve[0][1] - best.curve[2][1]) < 70 * stage.u || own.some(box => through(best.curve, box))) {
      best.score += 9
      seek(MORE)
    }
    const wrong = wrongOf(stage, name, other, best.curve, places.get(name).tags.indexOf(tag), ties)
    bad += wrong
    done.push(best.curve)
    curves.set(tie, { curve: best.curve, hits: wrong })
  }
  return { bad, tag, curves }
}

/**
 * 嵌在地上的一条金，只要 0 到 t 这一截，返回 path 的 d。地面上一样宽，看起来近宽远窄、横着走的比竖着走的薄。
 * wide 是地面上的宽度；least 是画面上最细几个像素，不然远处看不见；grow 往外再加几个像素，画底下那道槽用
 */
export function inlay(stage, [a, q, z], t, wide, least, grow = 0) {
  const { shot, u } = stage
  const [left, right] = [[], []]
  const steps = Math.max(2, Math.round(40 * t))
  for (let i = 0; i <= steps; i += 1) {
    const s = t * i / steps
    const v = 1 - s
    const x = v * v * a[0] + 2 * v * s * q[0] + s * s * z[0]
    const y = v * v * a[1] + 2 * v * s * q[1] + s * s * z[1]
    const [dx, dy] = [2 * v * (q[0] - a[0]) + 2 * s * (z[0] - q[0]), 2 * v * (q[1] - a[1]) + 2 * s * (z[1] - q[1])]
    const deep = stage.line(y) - shot.sky
    const flat = deep / shot.f                                   // 圆在这一行被压扁成多少
    const long = Math.hypot(dx, dy / flat) || 1
    const [nx, ny] = [-dy / flat / long, dx / long * flat]          // 地面上转 90 度，再压回画面
    const half = Math.hypot(nx, ny) || 1
    const size = Math.max(least, wide * deep / shot.h * u * half) / 2 + grow
    left.push([x + nx / half * size, y + ny / half * size])
    right.unshift([x - nx / half * size, y - ny / half * size])
  }
  return `M${[...left, ...right].map(p => p.map(n => n.toFixed(1)).join(' ')).join('L')}Z`
}
