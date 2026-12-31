// 多索雷斯界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

// 每个人在哪一处，次序同 scene.js
const PLACE = `{ 迪亚兹: 0, 特克诺: 1, 雷内尔: 3, 马特奥: 3, 坎黛拉: 4, 龙舌兰: 5, 何塞: 6, 潘乔: 7, 羽毛笔: 7, 塔吉克: 8, 'U-Official': 9, 跃跃: 10, 红毛: 11 }`

export const org = {
  id: 'dossoles',
  short: '多索雷斯',
  people: 13,
  ties: 19,
  hero: '龙舌兰',
  partner: '羽毛笔',
  other: '潘乔',
  limits: { open: .08, filed: .12, page: .34 },
  words: { token: '牌', half: '排行榜打开到一半收起、收到一半又打开，最后是打开的' },
  probe: `{
    link: (v, name) => v.pin.get(name)?.link ?? null,
    things: v => [...v.pin.keys()].flatMap(name => v.pinBoxes(name).map((box, i) => [name + (i ? '的头像' : ''), box, i || name !== v.person ? 'fixed' : 'extra'])),          // 名牌、头像各算一块；选中的名牌会加宽，要和别人的逐个比
    covered: (v, box) => [...v.pin.keys()].filter(name => v.pinBoxes(name).some(b => probe.hit(box, b, 2))),
    file: v => [v.bar, v.board].map(probe.boxOf).reduce((a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])]),
    filed: (v, name) => v.file && v.person === name && v.content === name && v.filed.value === 1 && v.page.value === 1,
    progress: v => ({ open: v.open.value * (1 - v.gone.value), filed: v.filed.value, page: v.page.value }),
  }`,
  // 有关系的牌亮着、落点是红的，没关系的整枚变成白模的样子；有关系的楼全蓝，没关系的全白
  async perPerson(page, name, lines) {
    const state = await page.run(`(() => { const v = terra.orgs.current.view, c = v.town.on; return { dusk: v.dusk.value, on: [...c], pale: [...v.pin].filter(([, p]) => p.pale.value === 1 && getComputedStyle(p.faded.root).opacity === '1' && getComputedStyle(p.live.root).visibility === 'hidden').map(([n]) => n), red: [...v.pin].filter(([n, p]) => p.chosen.value === 1 || p.reached === 1).map(([n]) => n), place: ${PLACE} } })()`)
    const near = new Set([name, ...lines.flatMap(line => [line.a, line.b])])
    const wrong = []
    const blue = new Set([...near].map(n => state.place[n]))
    if (state.dusk !== 1) wrong.push('城没压暗')
    if (state.on.some((v, i) => v !== (blue.has(i) ? 1 : 0))) wrong.push(`变蓝的楼不对：${state.on}`)
    if (state.pale.length !== org.people - near.size || state.pale.some(n => near.has(n))) wrong.push(`变白的人不对：${state.pale}`)
    if (state.red.length !== near.size || state.red.some(n => !near.has(n))) wrong.push(`落点红的人不对：${state.red}`)
    return wrong
  },
  // 两条线不叠成一条：离开共同落点 90 以后，中心距小于 16、走向又差不到 20 度的不超过 12%（交叉过去不算叠）；线不从别人的落点上过；线不出窗口；表有几行就多高，白锚不压表
  windowMore: `(v, wrong, name) => {
    v.show({ person: name }, { instant: true })
    const u = v.layout.u, from = v.layout.spots[name], far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), lines = v.tiesOf(name).map(t => [t, t.line])
    const way = (l, i) => { const a = l[Math.max(0, i - 1)], b = l[Math.min(l.length - 1, i + 1)]; return Math.atan2(b[1] - a[1], b[0] - a[0]) }
    const beside = (p, g, l) => { let best = 1e9, at = 0; l.forEach((q, i) => { const d = far(p, q); if (d < best) { best = d; at = i } }); const turn = Math.abs(g - way(l, at)) % Math.PI; return best < 16 * u && Math.min(turn, Math.PI - turn) < .35 }
    lines.forEach(([t, line], i) => {
      const rest = line.map((p, i) => [p, way(line, i)]).filter(([p]) => far(p, [from.x, from.y]) > 90 * u)
      for (const [o, other] of lines.slice(i + 1)) if (rest.filter(([p, g]) => beside(p, g, other)).length > rest.length * .12) wrong.push(name + '：' + t.a + t.b + '和' + o.a + o.b + '两条线叠在一起')
      for (const [n, s] of Object.entries(v.layout.spots)) if (n !== t.a && n !== t.b && line.some(p => far(p, [s.x, s.y]) < 11 * u)) wrong.push(name + '：' + t.a + t.b + '的线从' + n + '的落点上过')
      if (line.some(p => p[0] < 0 || p[1] < 0 || p[0] > innerWidth || p[1] > innerHeight)) wrong.push(name + '：' + t.a + t.b + '的线出了窗口')
    })
    v.show({ person: name, file: true }, { instant: true })
    const { board, list, logo } = v, box = e => e.getBoundingClientRect(), last = v.rows.at(-1), b = box(board)
    if (list.scrollHeight <= list.clientHeight + 1 && Math.abs(box(last).bottom - b.bottom) > 2) wrong.push(name + '的表底下空着 ' + Math.round(b.bottom - box(last).bottom))
    if (!logo.hidden && (probe.hit(probe.boxOf(logo), probe.boxOf(board)) || box(logo).right > innerWidth)) wrong.push(name + '的档案：白锚压住表或出了窗口')
  }`,
  withoutWebgl: `v => !v.still.hidden && v.still.complete && v.still.naturalWidth > 0 && v.canvas.hidden`,
}

const t = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '龙舌兰', back: '羽毛笔' }),
  async '多索雷斯（处境）：处境变过的七位，状态写在最前面，其余六位没有这一行'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page)
    const roles = Object.fromEntries(Object.entries(t.plan.extra).filter(([, more]) => more.role))
    const wrong = []
    for (const name of t.ours) {
      await t.show(page, name, true)
      const said = await page.run(`document.querySelector('.dossoles .who em')?.textContent ?? null`)
      if (said !== (roles[name]?.role ?? null)) wrong.push(`${name}写的是“${said}”`)
      if (said && !/^已/.test(said)) wrong.push(`${name}的状态不在最前面`)
    }
    report(`${Object.keys(roles).length} 位写着，都以“已”开头`, Object.keys(roles).length === 7 && !wrong.length, wrong.join('；'))
  },
  async '多索雷斯（看得清）：点一个人那一层，线和字在真画出来的画面上分得开'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page, t.at('龙舌兰'))
    const found = await page.run(`(() => {
      const v = terra.orgs.current.view, g = document.createElement('canvas').getContext('2d', { willReadFrequently: true })
      const light = ([r, b, d]) => { const [x, y, z] = [r, b, d].map(c => (c /= 255) > .04045 ? ((c + .055) / 1.055) ** 2.4 : c / 12.92); return .2126 * x + .7152 * y + .0722 * z }
      const ratio = (a, b) => { const [x, y] = [light(a), light(b)].sort((m, n) => n - m); return (x + .05) / (y + .05) }
      const css = c => { g.clearRect(0, 0, 1, 1); g.fillStyle = c; g.fillRect(0, 0, 1, 1); return [...g.getImageData(0, 0, 1, 1).data].slice(0, 3) }
      const look = () => { v.applyTown(); const c = new OffscreenCanvas(v.canvas.width, v.canvas.height).getContext('2d'); c.drawImage(v.canvas, 0, 0); return c.getImageData(0, 0, v.canvas.width, v.canvas.height) }
      const k = v.canvas.width / innerWidth, at = (d, [x, y]) => { const i = (Math.round(y * k) * d.width + Math.round(x * k)) * 4; return [...d.data.slice(i, i + 3)] }
      const saved = v.tie.map(t => t.drawn.value), lit = look(); for (const t of v.tie) t.drawn.set(0); const bare = look(); v.tie.forEach((t, i) => t.drawn.set(saved[i]))
      // 沿每条线取点：画了线和没画线差多少；没差别的就是被楼挡住的。再把去雷内尔的那条压到贴地，它得钻到山后面去
      const seenOf = (d, line) => { const p = line.slice(4, -4), shown = p.filter(q => at(d, q).some((c, i) => Math.abs(c - at(bare, q)[i]) > 12)); return { hid: 1 - shown.length / p.length, red: shown.filter(q => { const [r, b, d2] = at(d, q); return r > 180 && b < 130 && d2 < 140 }).length / Math.max(1, shown.length) } }
      const seen = v.tiesOf('龙舌兰').map(t => seenOf(lit, t.line)), low = v.tiesOf('龙舌兰').find(t => t.b === '雷内尔'), was = low.lift.value; low.lift.set(0); const down = seenOf(look(), v.lineOf(low, low.bend.value, 0)); low.lift.set(was); v.applyTown()
      const pale = v.pin.get('红毛').faded.root.querySelector('.tag'), live = v.pin.get('潘乔').live.root.querySelector('.tag'), red = v.pin.get('龙舌兰').red.root.querySelector('.tag'), ink = e => getComputedStyle(e).getPropertyValue('--ink')
      return { 贴地时挡住: down.hid, 挡住最多: Math.max(...seen.map(s => s.hid)), 露着的是红的: Math.min(...seen.map(s => s.red)), 白牌的字: ratio(css(getComputedStyle(pale).color), css(ink(pale))), 黑牌的字: ratio(css(getComputedStyle(live).color), css(ink(live))), 红牌的字: ratio(css(getComputedStyle(red).color), css(ink(red))) }
    })()`)
    report('路线露得出来，压到贴地就被楼和山挡住', found.挡住最多 < .12 && found.露着的是红的 > .9 && found.贴地时挡住 > .15, `平时最多挡住 ${(found.挡住最多 * 100).toFixed(0)}%，露着的 ${(found.露着的是红的 * 100).toFixed(0)}% 是红的；贴地时挡住 ${(found.贴地时挡住 * 100).toFixed(0)}%`)
    const least = { 白牌的字: 4.5, 黑牌的字: 7, 红牌的字: 4.5 }
    report('三种牌上的字都不低于下限', Object.entries(least).every(([key, value]) => found[key] >= value), Object.keys(least).map(key => `${key} ${found[key].toFixed(1)}（下限 ${least[key]}）`).join('，'))
  },
  async '多索雷斯（停稳以后）：水和船在动，系统开了减少动态效果就不动'(open, report) {
    const moves = async calm => {
      const page = await t.open(open, { reducedMotion: calm })
      await t.enter(page)
      const first = await page.run('terra.orgs.current.view.time'); await new Promise(done => setTimeout(done, 2600))
      return await page.run('terra.orgs.current.view.time') - first
    }
    const [on, off] = [await moves(false), await moves(true)]
    report('停稳以后还在走，减少动态效果时一动不动', on > 1 && off === 0, `2.6 秒里走了 ${on.toFixed(2)} 秒，减少动态效果时 ${off}`)
  },
}
