// 泽地部族界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'wetland',
  short: '泽地',
  people: 6,
  ties: 8,
  hero: '寒檀',
  partner: '远山',
  other: '麦哲伦',
  first: ['远山', '提丰', '麦哲伦', '拉瑟', '寒檀', '埃克提尔尼尔'],
  quiet: '提丰',
  touch: ['远山', '拉瑟'],
  limits: { open: .08, filed: .12, lit: .22 },
  words: { token: '头像', open: '冰面裂开露出档案', half: '冰裂到一半合上、合到一半又裂，最后是打开的', smooth: '霜和洞、灯火都没有跳' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    things: v => v.order.map(name => [name, v.faceBox(name), 'fixed']),
    filed: (v, name) => v.file && v.person === name && v.filed.value === 1 && v.turn.value === 1 && v.written === name,
    file: v => { const b = v.place.file.box; return v.place.file.stacked ? [b[0], b[1], b[2], b[3]] : [b[0], b[1] + 40, b[2], b[3] - 40] },
    progress: v => ({ open: v.open.value, filed: v.filed.value, lit: Math.min(...[...v.face.values()].map(f => f.lit.value)) }),
  }`,
  /** 没关系的人灯灭了、头像淡了；有关系的都亮着 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const lit = await page.run(`[...${VIEW}.face].filter(([, f]) => f.lit.value === 1 && getComputedStyle(f.link).opacity === '1').map(([name]) => name)`)
    const dark = await page.run(`[...${VIEW}.face].filter(([, f]) => f.lit.value === 0 && Number(getComputedStyle(f.link).opacity) < .4).map(([name]) => name)`)
    const wrong = []
    if (lit.sort().join() !== [...near].sort().join()) wrong.push(`灯亮着的是${lit}`)
    if (dark.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`灯灭了的是${dark}`)
    return wrong
  },
  windowMore: `(v, wrong, name) => {
    const [l, t, r, b] = v.place.file.box, page = v.page, inside = e => { const q = e.getBoundingClientRect(); return q.left >= l + 8 && q.right <= r - 8 && q.top >= t + 8 && q.bottom <= b - 8 }
    for (const e of [page.querySelector('.who'), page.querySelector('.scroll')]) if (!inside(e)) wrong.push(name + '的档案有字出了冰洞')
  }`,
  resized: `v => Math.abs(document.querySelector('.org .file').getBoundingClientRect().left - v.place.file.inner[0]) < 1 && document.querySelector('.wetland canvas.water').width === Math.round(innerWidth * Math.min(2, devicePixelRatio))`,
  withoutWebgl: `v => v.water === null && document.querySelector('.wetland img.water').complete && getComputedStyle(document.querySelector('.wetland .pool')).opacity === '1'`,
}

const { VIEW, HOME, open: near, enter, at, still } = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '寒檀', back: '寒檀' }),          // 关系超过 6 条的只有寒檀
  async '泽地（特有）：首屏八条线都在、水停稳后还在动、酒壶只在拉瑟的档案里'(open, report) {
    const page = await near(open)
    await enter(page, HOME)
    const lines = await page.run(`probe.lines(${VIEW}).filter(l => l.drawn && !l.hits).length`)
    report('首屏八条关系线都画着，没有从别人底下过', lines === 8, `${lines} 条`)
    const before = await page.run(`${VIEW}.time`)
    await new Promise(done => setTimeout(done, 700))
    report('停稳以后水面还轻轻动，外壳看来已经停稳', await page.run(`${VIEW}.time`) > before && await page.run(`${VIEW}.frame === 0`))
    const found = []
    for (const name of org.first) { await enter(page, at(name, true)); if (await page.run(`Boolean(document.querySelector('.wetland .flask'))`)) found.push(name) }
    report('酒壶只在拉瑟那一份', found.join() === '拉瑟', found.join('、'))
    const calm = await near(open, { reducedMotion: true })
    await enter(calm, HOME); await still(calm)
    const still_ = await calm.run(`${VIEW}.drift`)
    report('减少动态效果：水面不动', still_ === 0 && !page.problems.length && !calm.problems.length, [...page.problems, ...calm.problems].join('；'))
  },
}
