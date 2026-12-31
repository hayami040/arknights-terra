// 每样东西摆在哪。三套：宽窗 1440×900、小宽窗 1280×720、竖窗 820×1180；别的大小挑近的一套整体放大缩小，字不跟着缩。
// 站位是 docs/次级势力/深海猎人和弥利亚留姆/线框/src/造数据.mjs 找的：头像和字互不相碰，每个人的线都不从亮着的人底下过。

const PLANS = {
  wide: {
    size: [1440, 900], radius: 40,
    chart: { x: 720, y: 474, r: 505, flat: .574, lens: .10, lift: .62, up: 1 },
    crest: [650, 709, 156],
    seats: { 乌尔比安: [250, 178], 布雷奥甘: [109, 334], 安哲拉: [106, 610], 斯卡蒂: [345, 480], 歌蕾蒂娅: [578, 576], 幽灵鲨: [430, 640], 深巡: [690, 330], 布兰都斯: [800, 470], 图利娅: [859, 314], 海霓: [946, 471], 安妮娅: [1080, 363], 卡西娅: [1130, 520], 帕波斯: [1000, 640], 阿维图斯: [790, 660], 克莱门莎: [280, 792], 玛利图斯: [1180, 792] },
    file: { chart: { x: 372, y: 690, r: 236, flat: .1643, lens: .1986, lift: .62, up: 1 }, face: [292, 330, 113], page: [720, 104, 672, 760], row: 34, text: 14 },
  },
  small: {
    size: [1280, 720], radius: 40,
    chart: { x: 640, y: 373, r: 445, flat: .55, lens: .10, lift: .56, up: .92 },
    crest: [571, 581, 112],
    seats: { 乌尔比安: [236, 140], 布雷奥甘: [78, 251], 安哲拉: [84, 460], 斯卡蒂: [272, 374], 歌蕾蒂娅: [508, 456], 幽灵鲨: [371, 507], 深巡: [610, 250], 布兰都斯: [710, 380], 图利娅: [769, 234], 海霓: [868, 373], 安妮娅: [968, 284], 卡西娅: [1025, 417], 帕波斯: [871, 526], 阿维图斯: [675, 532], 克莱门莎: [276, 612], 玛利图斯: [1050, 612] },
    file: { chart: { x: 332, y: 548, r: 206, flat: .1643, lens: .1986, lift: .62, up: 1 }, face: [262, 262, 92], page: [556, 92, 676, 592], row: 34, text: 14 },
  },
  tall: {
    size: [820, 1180], radius: 40,
    chart: { x: 410, y: 556, r: 372, flat: .91, lens: .10, lift: .55, up: .92 },
    crest: [236, 772, 150],
    seats: { 乌尔比安: [225, 147], 布雷奥甘: [97, 265], 安哲拉: [143, 961], 斯卡蒂: [127, 483], 歌蕾蒂娅: [320, 586], 幽灵鲨: [116, 650], 深巡: [415, 327], 布兰都斯: [457, 528], 图利娅: [601, 345], 海霓: [580, 567], 安妮娅: [686, 479], 卡西娅: [690, 619], 帕波斯: [612, 797], 阿维图斯: [372, 806], 克莱门莎: [281, 1070], 玛利图斯: [599, 988] },
    file: { chart: { x: 624, y: 338, r: 190, flat: .1643, lens: .1986, lift: .62, up: .9 }, face: [560, 164, 76], page: [40, 428, 740, 672], row: 32, text: 14 },
  },
}
const TOWER = [-.35, -.30, .37]        // 信标塔在盘里的位置、多高，和 chart.json 一致

/** 盘里一点落在屏幕哪里，和 chart.js 的着色同一个算法 */
export const onChart = ({ x, y, r, flat, lens }, u, v, up = 0) => {
  const w = 1 / (1 - lens * v)
  return [x + r * u * w, y + r * flat * v * w - up * w]
}

export function layoutFor(width, height) {
  const mode = height > width ? 'tall' : Math.min(width / 1440, height / 900) >= .93 ? 'wide' : 'small'
  const plan = PLANS[mode]
  const k = Math.min(width / plan.size[0], height / plan.size[1])
  const [dx, dy] = [(width - plan.size[0] * k) / 2, (height - plan.size[1] * k) / 2]
  const at = ([x, y]) => [x * k + dx, y * k + dy]
  const place = ({ x, y, ...rest }) => { const [X, Y] = at([x, y]); return { ...rest, x: X, y: Y } }
  const chart = c => { const q = place(c); return { ...q, r: c.r * k } }
  const { file } = plan
  const [fx, fy] = at(file.face)
  const [px, py] = at(file.page)
  const big = Math.max(1, Math.min(1.18, k))
  const down = chart(file.chart)
  const tip = onChart(down, TOWER[0], TOWER[1], TOWER[2] * down.r * down.up)
  // 竖窗（手机）里那一页往下铺到按钮上面；一行正文最多 38 个字，页面的宽跟着它走
  const tall = mode === 'tall' ? Math.max(file.page[3] * k, height - py - 80) : file.page[3] * k
  return {
    mode, width, height, k,
    radius: plan.radius * Math.max(.86, Math.min(1.25, k)),
    seats: Object.fromEntries(Object.entries(plan.seats).map(([name, seat]) => [name, at(seat)])),
    chart: chart(plan.chart),
    crest: [...at(plan.crest), plan.crest[2] * k, plan.chart.flat],
    tower: tower(chart(plan.chart)),
    file: {
      chart: down, row: Math.round(file.row * big), text: Math.round(file.text * big), story: Math.round(16 * big),
      face: { x: fx, y: fy, r: file.face[2] * k }, tip,
      page: { left: px, top: py, width: file.page[2] * k, height: tall },
    },
  }
}

/** 塔占的地方，线尽量绕开 */
function tower(chart) {
  const [x, y] = onChart(chart, TOWER[0], TOWER[1])
  const top = onChart(chart, TOWER[0], TOWER[1], TOWER[2] * chart.r * chart.up)[1]
  return [x - chart.r * .075, top, x + chart.r * .075, y + chart.r * .05]
}
