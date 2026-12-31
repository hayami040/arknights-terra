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
 * 档案那一列字（介绍、关系）放在哪；want 是字全排出来有多高。宽窗里对着人像上下居中，短的收矮，长的到顶再滚：
 * 右边不过两处断口的左沿（右上那处从 file.x + 846u 起，右下那处从 file.y + 430u 起）；竖窗排在孔底下，到那幅黑像画的上沿为止。
 * 返回 [左, 上, 右, 下]
 */
export function listBox({ mode, phone, u, width, height, file, art, text }, want = Infinity) {
  if (mode === 'tall') {
    const wide = phone ? width - 40 : Math.min(width - 112 * u, 38 * text)
    return [(width - wide) / 2, file.y + file.r * (phone ? .264 : .272), (width + wide) / 2, Math.min(height - 40 * u, file.y + art[1] * file.r) - 8]
  }
  const [left, first, last] = [file.x + 284 * u, Math.max(24, file.y - 322 * u), Math.min(height - 40 * u, file.y + 424 * u)]
  const tall = Math.min(want, last - first)
  const top = Math.max(first, Math.min(file.y - tall / 2, last - tall))
  return [left, top, left + Math.min(34, Math.floor(544 * u / text)) * text, top + tall]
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
  // 手机又窄又长，陶片放大到盖住整个窗口，字才有地方写
  const phone = tall && height > 1240 * u
  const file = phone
    ? { x: cx, y: height * .17, r: Math.min(height * .88, width * 2), row: 44 }
    : tall
      ? { x: cx, y: 268 * u, r: 1070 * u, row: Math.max(32, 36 * u) }
      : { x: cx - 396 * u, y: height * .42, r: 1018 * u, row: Math.max(32, 36 * u) }
  // 陶背上的黑像画：孔的左下。竖窗放在列表底下；手机上缩小一点，贴着底
  const foot = (height - 44 - file.y) / file.r
  const art = phone ? [-.118, foot - .134, .118, foot] : tall ? [-.19, .60, .19, .816] : [-.149, .285, .240, .506]
  // 档案里的正文、清单多大：取整数，带小数一行会少排一个字
  const text = phone ? 15 : Math.max(14, Math.round(16 * u))
  const small = Math.max(14, Math.round(14 * u))
  return { mode: tall ? 'tall' : 'wide', phone, u, width, height, ring, people, moons, pipers, hero, star, top, ground, file, art, fonts, text, small }
}
