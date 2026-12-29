// 每样东西摆在哪。设计稿：宽窗 1440×900，竖窗 820×1180；名条的位置是 docs/次级势力/整合运动/线框/src/place.py 算的。

export const FACED = 72                    // 有头像的六边形多宽；没有头像的是标志，小一号
const PLAIN = 57
const LEAD = 104                           // 塔露拉

const WIDE = {
  塔露拉: [681, 481], 爱国者: [899, 634], 盾卫: [814, 744], 霜星: [999, 443], 雪怪小队: [1031, 745], 浮士德: [1294, 623], 幻影弩手: [1285, 723], 梅菲斯特: [1304, 524], 碎骨: [586, 348],
  弑君者: [862, 220], 阿丽娜: [595, 710], 九: [1187, 260], Guard: [515, 609], 雷德: [1172, 161], 米拉娜: [714, 102], 卡德尔: [600, 200], 裂响: [942, 100],
}
const TALL = {
  塔露拉: [407, 678], 爱国者: [366, 507], 盾卫: [158, 471], 霜星: [662, 647], 雪怪小队: [337, 330], 浮士德: [686, 457], 幻影弩手: [131, 347], 梅菲斯特: [565, 364], 碎骨: [332, 909],
  弑君者: [539, 891], 阿丽娜: [686, 784], 九: [169, 698], Guard: [118, 571], 雷德: [155, 792], 米拉娜: [448, 1038], 卡德尔: [646, 1036], 裂响: [248, 1034],
}
// 拍好的旗：整张图多大（设计稿像素），布在图里占哪，从左边起多宽不许拉伸（标志和四个字在这一段）
export const SHOT = {
  wide: { width: 1530, height: 900, flag: [30, 14, 1476, 860], keep: 384, mark: [92, 92, 236, 560.8], word: [92, 668, 236, 60] },
  tall: { width: 820, height: 1180, flag: [24, 14, 772, 1140], keep: 820, mark: [50, 44, 104, 247.1], word: [178, 200, 214, 54] },
}

export function layoutFor(width, height, people) {
  const mode = width >= height ? 'wide' : 'tall'
  const shot = SHOT[mode]
  const u = mode === 'wide' ? Math.min(width / 1440, height / 900) : Math.min(width / 820, height / 1180)
  const top = (height - shot.height * u) / 2                      // 窗口比设计稿高：旗在旗杆中段，上下多露一点黑
  const left = mode === 'wide' ? 0 : (width - shot.width * u) / 2
  // 宽窗口里只拉标志右边那一截布；特别宽时不再拉，旗梢右边露出黑底
  const room = width / u - shot.keep
  const pull = mode === 'wide' ? Math.min(1.4, room / (shot.width - shot.keep) * (1 + 6 / room)) : 1
  const clothRight = left + (shot.keep + (shot.flag[0] + shot.flag[2] - shot.keep) * pull) * u
  const spread = mode === 'wide' ? Math.min(1.3, (clothRight / u - 396 - 58) / (1396 - 396)) : 1
  const tags = {}
  for (const { name, face } of people) {
    const [x, y] = (mode === 'wide' ? WIDE : TALL)[name]
    const lead = name === '塔露拉'
    const small = mode === 'tall' && !lead && !face ? .9 : mode === 'tall' && lead ? .92 : 1
    const hex = (lead ? LEAD : face ? FACED : PLAIN) * small
    const h = (lead ? 70 : 52) * small
    const w = (lead ? 262 : face ? 194 : mode === 'tall' ? 180 : 188) * small
    const at = [mode === 'wide' ? (396 + (x - 396) * spread) * u : left + x * u, top + y * u]
    const [W, H, R] = [w * u, h * u, hex * u]
    const tallest = Math.max(H, R * 1.1547)
    tags[name] = { x: at[0], y: at[1], w: W, h: H, hex: R, lead, box: [at[0] - W / 2, at[1] - tallest / 2, at[0] + W / 2, at[1] + tallest / 2] }
  }
  const at = ([x, y, w, h]) => ({ left: left + x * u, top: top + y * u, width: w * u, height: h * u })
  let file
  if (mode === 'wide') {
    // 册子右边贴着旗梢里面；窄窗口字不能再小，往左长，但不盖住四个字
    const right = Math.min(clothRight - 8 * u, width - 22)
    const limit = (shot.word[0] + shot.word[2] + 22) * u
    const w = Math.min(Math.max(1050 * u * Math.min(1.12, spread), 976), right - limit)
    const tight = u < .9
    file = { left: right - w, top: top + (tight ? 28 : 36) * u, width: w, height: (tight ? 830 : 800) * u }
  } else file = { left: left + 40 * u, top: top + 30 * u, width: 736 * u, height: 1050 * u }
  return { width, height, mode, u, top, left, shot, pull, clothRight, tags, mark: at(shot.mark), word: at(shot.word), file }
}
