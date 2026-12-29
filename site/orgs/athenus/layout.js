// 每样东西摆在哪。设计稿 1440×900，照活动 PV 0:51 的壁画：橙色大圆环上嵌着一圈圆片，环是剧场的观众席，环里是台上，弹琴的克瑞斯拉站在星里。
// 窗口更大就等比放大；宽出来的让环横着拉开一点。竖窗是同一套摆法，环收窄拉长。返回的都是页面像素。

/**
 * 环上七个座位，从左到右；台上三位。谁在台上谁在席上照剧本 ME-8，吕刻伊昂和同窗在最远的角落也照剧本。
 * 其余的次序是排的：让河与河少交叉（docs/次级势力/雅赛努斯/进度.md 的“座次”），理事官坐在正对舞台的那一位。
 */
export const SEATS = ['行铃', '卡珊卓拉', '佩里安德洛斯', '里底娅', '调香师', '赫卡德墨', '吕刻伊昂']
export const STAGE = ['缇缇', '摆渡人', '帕拉斯']

// hero：人像 [中心 x, 中心 y, 高]；bands：上饰带多高、地平线离底边多高
export const WIDE = { ring: [146, 508, 494, 46], sweep: [9, 171], stage: [[454, 261], [968, 290], [725, 423]], hero: [701, 166, 300], disc: 67, fonts: [20, 14], bands: [38, 84] }
export const TALL = { ring: [330, 226, 540, 34], sweep: [5, 174], stage: [[322, 452], [490, 367], [482, 527]], hero: [402, 206, 206], disc: 52, fonts: [17.6, 12.4], bands: [28, 88] }

/** 几条河挨着流到同一片陶片时，落点错开一点：[从 a 出发, 到 b]，单位是陶片半径 */
export const LEAN = {
  wide: { '摆渡人-缇缇': [[-.1, -.8], [.35, -.5]], '摆渡人-卡珊卓拉': [[-.3, .12], [0, -.3]], '帕拉斯-缇缇': [[-.35, -.3], [-.35, .5]], '帕拉斯-卡珊卓拉': [[0, .15], [0, .25]] },
  tall: {},
}

const RAD = Math.PI / 180
/** 星心在人像的哪里，单位是人像的高。人像照原片 480 高，星心比人像中心靠右 30、靠上 85 */
export const HUB = [30 / 480, -85 / 480]

/** 名字写在哪一边：靠边的写在环外侧，其余写在陶片底下 */
function nameBox({ x, y, r, side, shift }, name, role, [big, small], k) {
  const w = Math.max([...name].length * big, [...role].length * small) + 4
  const h = big * 1.3 + small * 1.45
  const gap = (side === 'under' ? 6 : 16) * k
  if (side === 'left') return [x - r - gap - w, y - h / 2, x - r - gap, y + h / 2]
  if (side === 'right') return [x + r + gap, y - h / 2, x + r + gap + w, y + h / 2]
  return [x + shift - w / 2, y + r + gap, x + shift + w / 2, y + r + gap + h]
}

/**
 * 档案右边那一列字放在哪：rows 行、分成 blocks 段。宽窗里对着人像上下居中，上不碰断口，右边顺着陶片的弧收进来；
 * 竖窗排在孔底下。返回 [左, 上, 右, 下]
 */
export function listBox({ mode, u, width, height, file }, rows, blocks) {
  const tall = rows * file.row + (blocks - 1) * 26 * u
  if (mode === 'tall') return [56 * u, file.y + file.r * .272, width - 56 * u, height - 60 * u]
  const top = Math.max(file.y - 206 * u, Math.min(file.y - tall / 2, height - 40 * u - tall))
  const low = Math.min(height - 40 * u, top + tall)
  const reach = Math.max(Math.abs(low - file.y), Math.abs(top - file.y) * .9) / file.r
  return [file.x + 284 * u, top, Math.min(file.x + 908 * u, file.x + file.r * Math.sqrt(.935 ** 2 - reach ** 2)), height - 40 * u]
}

export function layoutFor(width, height, roles, wide = WIDE, narrow = TALL) {
  const tall = width / height < 1.12 || width < 720
  const plan = tall ? narrow : wide
  const [W, H] = tall ? [820, 1180] : [1440, 900]
  const u = tall ? Math.min(width / W, height / 1000) : Math.min(width / W, height / H)
  const cx = width / 2
  const lift = tall ? Math.max(0, (height / u - H) * .42) : (height / u - H) / 2          // 高出来的往下匀
  const spare = tall ? 0 : Math.max(0, width / u - W)
  const [ringY, a, b, half] = plan.ring
  const ring = { x: cx, y: (ringY + lift) * u, a: (a + spare * .18) * u, b: b * u, half: half * u }
  const open = ring.a / (a * u)
  const people = {}
  const fonts = [plan.fonts[0] * u, plan.fonts[1] * u].map((size, i) => Math.max(i ? 12 : 13, size))
  const put = (name, x, y, side, shift = 0) => {
    const spot = { x, y, r: plan.disc * u, side, shift }
    people[name] = { ...spot, name: nameBox(spot, name, roles[name], fonts, u) }
  }
  const angle = i => (plan.sweep[0] + (plan.sweep[1] - plan.sweep[0]) * i / 6) * RAD
  const onRing = t => [ring.x - Math.cos(t) * ring.a, ring.y + Math.sin(t) * ring.b]
  SEATS.forEach((name, i) => put(name, ...onRing(angle(i)), i < 2 ? 'left' : i > 4 ? 'right' : 'under', tall ? (i - 3) * 12 * u : 0))          // 竖窗挤，底下左右两位的名字往外让一点
  STAGE.forEach((name, i) => put(name, cx + (plan.stage[i][0] - W / 2) * u * open, (plan.stage[i][1] + lift) * u, 'under'))
  // 相邻两位中间是月相，从左边的弯月到底下的满月再到右边的弯月
  const moons = Array.from({ length: 6 }, (_, i) => { const t = angle(i + .5); return { at: onRing(t), t, full: 1 - Math.abs(i - 2.5) / 2.5 } })
  const [heroX, heroY, tallness] = plan.hero
  const h = tallness * u
  const hero = { x: cx + (heroX - W / 2) * u, y: (heroY + lift * .6) * u, h }
  hero.box = [hero.x - h * .27, hero.y - h * .49, hero.x + h * .285, hero.y + h * .49]
  const star = { x: hero.x + HUB[0] * h, y: hero.y + HUB[1] * h, r: h * .46 }
  // 吹笛的和弹琴的，在环外左右下方，和原片一样斜着飞；竖窗没地方，不画
  const pipers = tall ? [] : [-1, 1].map(side => ({ x: cx + side * (532 * u + spare * u * .3), y: ring.y + ring.b * .93, h: 132 * u }))
  const top = plan.bands[0] * u
  const ground = height - plan.bands[1] * u
  // 档案：陶片翻到背面，三面出画，右边露出断口
  const file = tall
    ? { x: cx, y: 268 * u, r: 1070 * u, row: 32.4 * u }
    : { x: cx - 396 * u, y: height * .42, r: 1018 * u, row: Math.max(29, 37 * u) }
  // 陶背上的黑像画：孔的左下。竖窗放在列表底下、有空才画
  const art = tall ? [-.19, .60, .19, .816] : [-.149, .285, .240, .506]
  return { mode: tall ? 'tall' : 'wide', u, width, height, ring, people, moons, pipers, hero, star, top, ground, file, art, fonts }
}
