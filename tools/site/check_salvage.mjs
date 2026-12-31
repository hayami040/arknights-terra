// 雷亚-伊比利亚的打捞的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'salvage',
  short: '打捞',
  people: 13,
  ties: 24,
  hero: '艾丽妮',
  partner: '旅骨',
  other: '克莱门莎',
  quiet: '圣徒卡门',
  touch: ['旅骨', '鲁菲纳'],
  roads: [['艾丽妮', '斯卡蒂'], ['艾丽妮', '凯尔希'], ['奥卢斯', '棘刺']],
  limits: { open: .08, filed: .08, edge: .16, arms: .2 },
  words: { token: '六角牌', open: '金牌展开成档案', partner: '他', other: '她', smooth: '金牌、翻面、吊臂都没有跳' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    things: v => [...v.face.keys()].map(name => { const { x, y, w, r } = v.layout.people[name]; return [name, [x - w / 2, y - r / 2, x + w / 2, y + r / 2], 'fixed'] }),          // 六角形正中那块长方形；尖角之间隔多远在下面“特有”里按六角形量
    filed: (v, name) => v.file && v.person === name && v.content === name && v.filed.value === 1 && v.edge.value === 0,
    progress: v => ({ open: v.open.value, filed: v.filed.value, edge: v.edge.value, arms: v.arms.value }),
  }`,
  /** 沉下去的、烧成金的是不是该那几位 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`(() => { const f = [...${VIEW}.face]; return { sunk: f.filter(([, x]) => x.pale.value === 1).map(([n]) => n), gold: f.filter(([, x]) => getComputedStyle(x.gold).opacity === '1').map(([n]) => n) } })()`)
    const wrong = []
    if (seen.sunk.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`沉下去的是${seen.sunk}`)
    if (seen.gold.join() !== name) wrong.push(`烧成金的是${seen.gold}`)
    return wrong
  },
  resized: `v => v.layout.width === innerWidth && Math.abs(v.board.getBoundingClientRect().left - v.slot.x) < 1`,
}

const t = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '艾丽妮', back: '圣徒卡门' }),
  async '打捞（特有）：桥上不写字、没有头像的人、档案里的两个名字'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page)
    const { plan, ours, person, VIEW, at, enter } = t
    for (const [w, h] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.size(w, h)
      await page.until(`${VIEW}.layout.width === innerWidth && ${VIEW}.layout.height === innerHeight`)          // 版面还没换过来就量，量到的是上一个窗口
      await t.still(page)
      const near = await page.run(`(() => { const p = Object.entries(${VIEW}.layout.people); let least = [999]; p.forEach(([a, s], i) => { for (const [b, t] of p.slice(i + 1)) { const x = s.x - t.x, y = s.y - t.y, gap = Math.max(Math.abs(x), Math.abs(x * .5 + y * .866), Math.abs(x * .5 - y * .866)) - (s.w + t.w) / 2; if (gap < least[0]) least = [gap, a, b] } }); return least })()`)
      report(`${w}×${h}：六角牌之间至少隔 12`, near[0] >= 12, `最近的是${near[1]}和${near[2]}，隔 ${near[0].toFixed(1)}`)
      report(`${w}×${h}：桥上不写字，四处的名字只在档案里`, await page.run(`(names => { const ring = document.querySelector('.org .ring'); return !ring.textContent.trim() && !ring.querySelector('text') && ![...document.querySelectorAll('.org text')].some(t => names.includes(t.textContent)) })(${JSON.stringify(Object.values(plan.sections).map(s => s.name))})`))          // 2026-12-29 用户要求去掉
    }
    await page.size(1440, 900)
    await enter(page)
    const faces = await page.run(`[...${VIEW}.face].map(([name, f]) => [name, Boolean(f.medal.querySelector('image')), f.medal.querySelector('img').src.includes('-mark-')])`)
    report('有干员头像的 5 位放头像，其余 8 位都是同一枚起重机徽记', faces.filter(f => f[1]).length === 5 && faces.every(([name, face, mark]) => face === Boolean(person(name).avatar) && mark === !face))
    await page.until(`Boolean(${VIEW}.live?.whole)`)
    const live = await page.run(`(() => { const { live } = ${VIEW}; return [Boolean(live?.whole), live?.canvas.classList.contains('wet'), live?.gl.getError()] })()`)
    report('海是实时画的那一片，三张底料都到了', live[0] && live[1] && live[2] === 0, String(live))
    const narrow = {}
    for (const [w, h] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) { await page.size(w, h); await page.until(`${VIEW}.layout.width === innerWidth && ${VIEW}.layout.height === innerHeight`); await t.still(page); narrow[`${w}×${h}`] = await page.run(`Math.min(...[...${VIEW}.face.values()].map(f => f.medal.querySelector('.portrait')?.getBoundingClientRect().width ?? 999))`) }
    await page.size(1440, 900)
    report('首屏头像宽不小于 68', Object.values(narrow).every(v => v >= 68), Object.entries(narrow).map(([k, v]) => `${k} 最小 ${v.toFixed(1)}`).join('，'))
    const wrong = []
    for (const name of ours) {
      await enter(page, at(name, true))
      const seen = await page.run(`({ title: document.querySelector('.salvage h2').textContent, real: document.querySelector('.salvage .real')?.textContent ?? '', office: document.querySelector('.salvage .office')?.textContent ?? '', low: probe.boxOf(document.querySelector('.salvage .who')), list: probe.boxOf(document.querySelector('.salvage .scroll')), board: probe.boxOf(document.querySelector('.salvage .file')) })`)
      const section = plan.members[name] === undefined ? Object.values(plan.sections).find(s => s.head === name).name : plan.sections[plan.members[name]]?.name ?? ''
      if (seen.title !== name || seen.real !== (plan.extra[name]?.real ?? '') || seen.office !== section) wrong.push(`${name}：${seen.title}、${seen.real}、${seen.office}`)
      if (seen.low[3] > seen.board[3] - 20 || seen.list[3] > seen.board[3] - 20) wrong.push(`${name}的字出了金牌`)
    }
    report('档案里先是点进来的名字，本名在下；不归哪一处的省掉那一行；字都在牌里', !wrong.length, wrong.join('；'))
  },
}
