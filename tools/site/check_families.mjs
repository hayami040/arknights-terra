// 沃尔西尼界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

const OUT = ['西西里夫人', '萨尔瓦多雷·德克萨斯', '甘比诺', '卡彭']          // 城外的四位没有地点，不该有环和尖角
const NEAR_LEAST = 28                                                     // 一条线至少露在牌外面这么多像素

export const org = {
  id: 'families',
  short: '沃尔西尼',
  people: 18,
  ties: 51,
  hero: '伺夜',
  partner: '斥罪',
  other: '德克萨斯',
  quiet: '阿尔贝托',
  touch: ['卢比奥', '卡拉奇'],
  limits: { open: .08, filed: .08, page: .2, light: .16 },
  words: { token: '名牌', open: '翻开文件夹', partner: '她', other: '她', half: '文件夹翻到一半合上、合到一半又翻，最后是翻开的', smooth: '文件夹、内页、灯都没有跳' },
  probe: `{
    link: (v, name) => v.plate.get(name).link,
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.core.getTotalLength() > 4, hits: t.hits })),
    filed: (v, name) => v.file === true && v.content === name && v.filed.value === 1 && v.page.value === 1,
    things: v => Object.entries(v.layout.plates).map(([name, p]) => [name, p.box, 'fixed']),
    file: v => probe.boxOf(v.folder),
    covered: (v, box) => [...v.plate.values()].filter(p => p.pale.target === 0 && probe.hit(box, v.layout.plates[p.person].box, 2)).map(p => p.person),
    progress: v => ({ open: v.open.value, filed: v.filed.value, page: v.page.value, light: v.light.x.value / 2330 }),
  }`,
  /** 谁变淡、环在不在、线露出来多长、灯在不在他身上 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}, q = v.layout.plates[${JSON.stringify(name)}], [x, y] = v.layout.map.to(v.light.x.value, v.light.y.value)
      return { pale: [...v.plate.values()].filter(p => p.pale.value === 1).map(p => p.person), lamp: Math.hypot(x - q.x, y - q.y), rings: [...v.plate.values()].filter(p => p.pin && +getComputedStyle(p.pin).opacity > .5).map(p => p.person), short: [...v.pathsOf(${JSON.stringify(name)})].filter(([, p]) => p.seen < ${NEAR_LEAST}).map(([t]) => t.a + '-' + t.b), fence: getComputedStyle(v.fence).opacity } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const same = (a, b) => [...a].sort().join() === [...b].sort().join()
    if (!same(seen.pale, [...ours].filter(n => !near.has(n)))) wrong.push(`变淡的是${seen.pale}`)
    if (!same(seen.rings, [...near].filter(n => !OUT.includes(n)))) wrong.push(`有环的是${seen.rings}`)
    if (seen.lamp > 30) wrong.push(`灯离他 ${seen.lamp.toFixed(0)} 像素`)
    if (seen.short.length) wrong.push(`线露得太短：${seen.short}`)
    if (seen.fence !== '0') wrong.push('选了人，区界还在')
    return wrong
  },
  /** 牌盖不盖别人的环、地盘名压不压牌和按钮、城外的人和区界隔没隔开、徽记和名单对不对 */
  windowMore: `(v, wrong, name) => {
    const { plates } = v.layout, all = Object.entries(plates)
    for (const [a, p] of all) for (const [b, q] of all) if (a !== b && !q.out && probe.hit(p.box, [q.x - 11, q.y - 11, q.x + 11, q.y + 11])) wrong.push(name + a + '的牌盖住' + b + '的环')
    for (const e of v.names.children) { const box = probe.boxOf(e); for (const [a, p] of all) { if (probe.hit(p.box, box, 1)) wrong.push(name + a + '压住“' + e.textContent + '”'); if (!p.out && probe.hit([p.x - 11, p.y - 11, p.x + 11, p.y + 11], box, 1)) wrong.push(name + a + '的环压住“' + e.textContent + '”') }
      for (const o of [v.brand, probe.leave(v)]) if (probe.hit(box, probe.boxOf(o), 1)) wrong.push(name + '“' + e.textContent + '”压住标题或按钮') }
    for (const [a, p] of all) if (p.out && v.dots.flat().some(([x, y]) => x > p.box[0] - 6 && x < p.box[2] + 6 && y > p.box[1] - 6 && y < p.box[3] + 6)) wrong.push(name + a + '压到区界')
    for (const [a, p] of all) if (p.box[0] < 4 || p.box[1] < 4 || p.box[2] > innerWidth - 4 || p.box[3] > innerHeight - 4) wrong.push(name + a + '出了画面')
  }`,
  resized: `v => Math.abs(probe.boxOf(v.folder)[0] - v.layout.folder.left) < 1 && Math.abs(probe.boxOf(v.folder)[3] - probe.boxOf(v.folder)[1] - v.sized.full) < 1`,
  withoutWebgl: `v => v.lamp === null && v.still.querySelectorAll('img').length === 2`,
}

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '伺夜', back: '斥罪' }),
  async '沃尔西尼（特有）：身份照关系文件、城外四位没有记号、同一方的徽记一样'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open)
    await t.enter(page)
    const marks = await page.run(`[...${t.VIEW}.plate.values()].map(p => ({ name: p.person, pin: Boolean(p.pin), tip: getComputedStyle(p.link.querySelector('.card'), '::after').display !== 'none', sign: p.link.querySelector('.hex use')?.getAttribute('href') ?? null, face: Boolean(p.link.querySelector('.hex image')) }))`)
    const wrong = marks.filter(m => (m.pin || m.tip) === OUT.includes(m.name)).map(m => m.name)
    report('城外四位没有尖角和环，城里的都有', !wrong.length, wrong.join('、'))
    const section = name => t.plan.members[name] ?? Object.entries(t.plan.sections).find(([, s]) => s.head === name)?.[0] ?? null
    const signed = ['bellone', 'saluzzo', 'rossetti', 'court', 'city', 'texas']
    const bad = marks.filter(m => { const avatar = Boolean(t.person(m.name).avatar), side = section(m.name); return m.face !== avatar || m.sign !== (!avatar && signed.includes(side) ? `#families-${side}` : null) }).map(m => m.name)
    report('有干员头像的用头像，没有的用自己一方的徽记，其余空着', !bad.length, bad.join('、') || marks.filter(m => m.sign).map(m => m.name).join('、'))
    const lines = []
    for (const { name } of marks) {
      await t.show(page, name, true)
      const said = await page.run(`[...document.querySelectorAll('.families .standing li')].map(e => e.textContent)`)
      const want = (t.person(name).branch ?? '').split('；').filter(Boolean)
      if (said.filter(line => line !== '已去世').join() !== want.join()) lines.push(name)
      const first = await page.run(`document.querySelector('.families h2 span').textContent`)
      if (first !== name.split('·')[0]) lines.push(`${name}的标题是${first}`)
    }
    report('档案里的身份逐字照关系文件，标题先写点进来的名字', !lines.length, lines.join('、'))
    // 插袋：四种窗口、每个人，不压字、不压内页、不出皮边；圈着的那一点就是他站的地方
    const crowded = []
    let shown = 0
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.size(width, height)
      await sleep(120)
      const found = await page.run(`(() => { const v = ${t.VIEW}, wrong = []; let shown = 0
        for (const name of v.people.keys()) { v.show({ person: name, file: true }, { instant: true }); if (v.pocket.hidden) continue; shown += 1
          const box = probe.boxOf(v.pocket), out = probe.boxOf(v.folder)
          if (probe.hit(box, probe.boxOf(v.who.lastChild))) wrong.push(name + '压字'); if (probe.hit(box, probe.boxOf(v.leaf), 1)) wrong.push(name + '压内页')
          if (box[0] < out[0] + 20 || box[2] > out[2] - 20 || box[3] > out[3] - 20) wrong.push(name + '出皮边')
          const pen = v.tuck.querySelector('.pen'), q = v.layout.plates[name]; if (Boolean(pen) === q.out) wrong.push(name + (pen ? '不该有圈' : '没有圈')) }
        return { wrong, shown } })()`)
      shown += found.shown
      crowded.push(...found.wrong.map(text => `${width}×${height} ${text}`))
    }
    report('插袋不压字、不压内页，有固定地方的人才圈', shown > 0 && !crowded.length, crowded.join('、') || `四种窗口共露出 ${shown} 次`)
    await page.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false })
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },
}
