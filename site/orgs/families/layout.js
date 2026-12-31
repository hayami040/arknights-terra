// 每样东西摆在哪。人的位置是地图上的一点（官方地图 2483×1484 的读数），窗口多大就把地图放多大；竖窄窗把地图转 90 度，东朝上，字和名牌不转。

// 名字: [横, 纵, 徽记归哪一方, 是不是领着一家, 在城外没有地点]
const WIDE = {
  贝纳尔多: [1775, 1225, 'bellone', 1], 伺夜: [1500, 1300, 'bellone'], 贝洛内: [2110, 1235, 'bellone'],
  阿尔贝托: [1655, 972, 'saluzzo', 1], 拉普兰德: [1950, 900, 'saluzzo'], 丹布朗: [432, 610, 'saluzzo'],
  乔万娜: [1868, 575, 'rossetti', 1], 瓦拉赫: [2170, 510, 'rossetti'],
  斥罪: [1400, 505, 'court'], 罗索: [1130, 430, 'court'], 卡拉奇: [562, 352, 'city'], 卢比奥: [728, 510, 'city'],
  德克萨斯: [1210, 1030, 'texas'], 文: [1125, 770, null],
  西西里夫人: [1050, 160, null, 1, 1], '萨尔瓦多雷·德克萨斯': [1600, 113, 'texas', 0, 1], 甘比诺: [650, 1408, null, 0, 1], 卡彭: [925, 1408, null, 0, 1],
}
const TALL = {
  ...WIDE, 贝纳尔多: [1730, 1262, 'bellone', 1], 伺夜: [1460, 1262, 'bellone'], 斥罪: [1400, 560, 'court'], 罗索: [1190, 480, 'court'], 卡拉奇: [745, 325, 'city'], 卢比奥: [560, 470, 'city'],
  '萨尔瓦多雷·德克萨斯': [1192, 143, 'texas', 0, 1], 甘比诺: [486, 1413, null, 0, 1], 卡彭: [326, 1413, null, 0, 1], 西西里夫人: [1010, 151, null, 1, 1], 瓦拉赫: [2075, 330, 'rossetti'],
  德克萨斯: [1215, 990, 'texas'], 丹布朗: [470, 740, 'saluzzo'], 贝洛内: [2070, 1230, 'bellone'], 拉普兰德: [2010, 800, 'saluzzo'], 乔万娜: [1868, 520, 'rossetti', 1],
}
// 地盘的名字，官方原字。[名字, 横, 纵, 徽记]
const NAMES = {
  wide: [['罗塞蒂家族周边', 2170, 250, 'rossetti'], ['萨卢佐家族周边', 2200, 1000, 'saluzzo'], ['贝洛内家族周边', 2220, 1365, 'bellone'], ['法院外围', 1230, 548, 'court'], ['新城区市政厅外围', 700, 128, 'city'], ['剧院外围', 930, 860, 'theatre'], ['电视塔外围', 960, 1190, 'tv'], ['新城区市区', 560, 790, null]],
  tall: [['罗塞蒂家族周边', 2282, 275, 'rossetti'], ['萨卢佐家族周边', 2282, 790, 'saluzzo'], ['贝洛内家族周边', 2282, 1235, 'bellone'], ['法院外围', 1085, 565, 'court'], ['新城区市政厅外围', 478, 225, 'city'], ['剧院外围', 960, 800, 'theatre'], ['电视塔外围', 1040, 1130, 'tv'], ['新城区市区', 690, 800, null]],
}
const FONT = '"PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif'
const ruler = document.createElement('canvas').getContext('2d')
const wide = (text, size) => { ruler.font = `600 ${size}px ${FONT}`; return ruler.measureText(text).width }
export const shortOf = name => name.split('·')[0]

export function layoutFor(width, height) {
  const tall = width < height
  const k = tall ? Math.min(width / 1540, height / 2210) : Math.min(width / 2330, height / 1470)
  const [cx, cy] = tall ? [1372, 755] : [1300, 740]
  const map = tall
    ? { k, to: (x, y) => [width / 2 + (y - cy) * k, height / 2 - (x - cx) * k], back: (x, y) => [cx - (y - height / 2) / k, cy + (x - width / 2) / k], matrix: [0, -k, k, 0, width / 2 - cy * k, height / 2 + cx * k] }
    : { k, to: (x, y) => [width / 2 + (x - cx) * k, height / 2 + (y - cy) * k], back: (x, y) => [cx + (x - width / 2) / k, cy + (y - height / 2) / k], matrix: [k, 0, 0, k, width / 2 - cx * k, height / 2 - cy * k] }
  // 名牌跟着窗口大一点小一点，字不小于 12
  const u = tall ? Math.max(.82, Math.min(1, k / .62)) : Math.max(.86, Math.min(1.3, k / .612))
  const plates = {}
  for (const [name, [x, y, side, head, out]] of Object.entries(tall ? TALL : WIDE)) {
    const [px, py] = map.to(x, y)
    const font = (head ? 17 : 15) * u
    const [w, h, hex] = [(head ? 74 : 64) * u + wide(shortOf(name), font) + (tall ? 9 : 14) * u, (head ? 50 : 44) * u, (head ? 80 : 69) * u]
    const left = px - w / 2
    const top = out ? py - h / 2 : py - 20 * u - h
    plates[name] = { x: px, y: py, left, top, w, h, hex, font, side, head: Boolean(head), out: Boolean(out), box: [left - 11 * u, top + h + 2 * u - hex * 1.1547, left + w, top + h + 2 * u] }
  }
  const pad = tall ? 24 : Math.max(24, (height - 840 * Math.max(1, u)) / 2)
  const s = tall ? 1 : Math.max(1, Math.min(1.2, u))
  // 文件夹的宽跟着正文走：一行最多 38 个字，纸里左右至少留 least；字号取整数，带小数会让一行少排一个字
  const phone = tall && width < 600                     // 相片旁边放不下基础档案，挪到内页最上面
  const text = Math.round(16 * s)
  const left = tall ? (phone ? 16 : 24) : Math.max(196, width * .145)
  const span = width - left - (tall ? left : Math.max(28, width * .03))
  const flap = tall ? 0 : Math.min(400 * s, span * .33)
  const sides = tall ? (phone ? 24 : 48) : flap + 40    // 内页以外横着占多少
  const least = phone ? 16 : 48 * s
  const column = Math.min(38, Math.floor((span - sides - least * 2) / text)) * text
  const paper = tall ? span - sides : column + Math.min((span - sides - column) / 2, 64 * s) * 2
  const folder = { left: left + (span - sides - paper) / 2, width: sides + paper, room: tall ? height - 96 : height - pad * 2, top: 24, pad, s, phone, text, flap, paper, side: Math.floor((paper - column) / 2 - .5) }
  return { width, height, mode: tall ? 'tall' : 'wide', u, map, plates, names: NAMES[tall ? 'tall' : 'wide'].map(([text, x, y, side]) => ({ text, side, at: map.to(x, y) })), folder }
}

/** 文件夹多高：内页里的字一共 want 高、盖子上的字 words 高，短的收矮，长的到顶、在纸里滚。竖窗的盖子在上面，flap 是它的高 */
export function folderFor({ mode, height, folder }, want, words) {
  const { room, phone, s } = folder
  const [out, tall] = [52, mode === 'tall']                       // 纸到皮边留多少
  const flap = tall ? Math.max(phone ? 176 : 230, words + (phone ? 48 : 66)) : folder.flap
  const above = tall ? flap : 0
  const photo = tall ? (phone ? 112 : 150) : Math.max(120, Math.min(220 * s, (room - 112 * s - words) / 1.09))
  const least = tall ? above + 190 : Math.max(480 * s, photo * 1.09 + words + 112 * s)
  const full = Math.min(room, Math.max(least, above + want + out))
  return { flap, photo, page: Math.min(want, full - above - out), full, top: tall ? folder.top : (height - full) / 2 }
}
