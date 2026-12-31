// 深池和塔拉的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'dublinn',
  short: '深池',
  people: 16,
  ties: 30,
  hero: '苇草',
  partner: '死芒',
  other: '和弦',
  quiet: '死芒',
  touch: ['死芒', '苇草'],
  limits: { open: .08, filed: .12 },
  words: { token: '头像', partner: '她', other: '她', open: '抽出手抄的纸页', smooth: '开场、抽纸都没有跳' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    lines: v => v.tie.filter(t => !t.button.hidden && Math.max(t.fromA.target, t.fromB.target) === 1).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.core.getTotalLength() > 8, hits: t.hits })),
    things: v => [...v.face.keys()].map(name => [name, v.faceBox(name), 'fixed']),
    file: v => { const boxes = v.papers.filter(p => !p.box.classList.contains('empty')).map(p => p.rest); return [Math.min(...boxes.map(b => b.x)), Math.min(...boxes.map(b => b.y)), Math.max(...boxes.map(b => b.x + b.w)), Math.max(...boxes.map(b => b.y + b.h))] },
    list: v => probe.rows(v).at(-1)?.link.closest('.list') ?? v.list,
    filed: (v, name) => v.file && v.person === name && v.written === name && v.filed.value === 1 && v.turn.value === 1,
    progress: v => ({ open: v.open.value, filed: v.filed.value }),
  }`,
  /** 谁亮着、亮的是谁的颜色、谁退下去了 */
  async perPerson(page, name, lines, { inside, of, plan, VIEW }) {
    const wrong = []
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const hue = plan.members[name] === 'pool' ? 0 : 1
    const seen = await page.run(`[...${VIEW}.face].map(([name, f]) => [name, f.seen.value, f.heat.map(h => h.value)])`)
    for (const [who, bright, heat] of seen) {
      if (near.has(who) !== (bright === 1)) wrong.push(`${who}该${near.has(who) ? '亮' : '暗'}`)
      if (near.has(who) ? heat[hue] < 1 || heat[1 - hue] : heat[0] || heat[1]) wrong.push(`${who}的火色不对`)
    }
    return wrong
  },
  resized: `v => document.querySelector('.org .scene').width === Math.round(innerWidth * Math.min(devicePixelRatio, 2))`,
  withoutWebgl: `v => v.scene.gl === null && !document.querySelector('.org .plain').hidden && document.querySelectorAll('.org .plain img').length === 2`,
}

const { HOME, VIEW, at, enter, link } = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '苇草', back: '死芒' }),
  async '深池（特有）：近的先亮，全屏只剩一种火'(open, report) {
    const page = await toolsFor(org).open(open)
    await enter(page, HOME)
    const order = await page.run(`(async () => { const v = ${VIEW}, seen = new Map(); ${link('苇草')}.click()
      await new Promise(done => { const look = now => { for (const [n, f] of v.face) if (n !== '苇草' && f.heat[1].target === 1 && v.person && !seen.has(n)) seen.set(n, now); v.person && !v.frame && seen.size ? done() : requestAnimationFrame(look) }; requestAnimationFrame(look) })
      const far = n => v.tie.find(t => [t.a, t.b].includes(n) && [t.a, t.b].includes('苇草')).length
      return [...seen].map(([n, at]) => [n, Math.round(far(n)), at]) })()`)
    const rows = order.sort((a, b) => a[2] - b[2] || a[1] - b[1])          // 同一帧里到的不分先后
    let late = 0
    for (let i = 1; i < rows.length; i += 1) if (rows[i][1] < rows[i - 1][1] - 60) late += 1
    report(`点苇草：${rows.length} 个人依次亮，近的先到（${rows.map(([n]) => n).slice(0, 4).join('、')}……）`, rows.length === 12 && late === 0)
    const colours = await page.run(`[...new Set(${VIEW}.tie.filter(t => !t.button.hidden).map(t => t.core.getAttribute('fill')))]`)
    report('点了塔拉的人，线都是黄火', colours.join() === '#f0ba56')
    await enter(page, at('死芒'))
    report('点了深池的人，线都是紫火', (await page.run(`[...new Set(${VIEW}.tie.filter(t => !t.button.hidden).map(t => t.core.getAttribute('fill')))]`)).join() === '#8c74e0')
  },
  async '深池（特有）：没有头像的人用官方徽记，外面的人用空六边形'(open, report) {
    const page = await toolsFor(org).open(open)
    await enter(page, HOME)
    const bad = await page.run(`(() => { const v = ${VIEW}; return [...v.face.values()].filter(f => Boolean(f.link.querySelector('image')) === Boolean(f.link.querySelector('.sign'))).map(f => f.person.name) })()`)
    const without = await page.run(`[...${VIEW}.face.values()].filter(f => f.link.querySelector('.sign')).length`)
    report(`${without} 个没有头像的人画的是徽记`, !bad.length && without === 12)
    await enter(page, at('苇草', true))
    report('外面没有头像的人是空六边形', await page.run(`[...document.querySelectorAll('.org .beyond a')].every(a => Boolean(a.querySelector('image')) !== Boolean(a.querySelector('.blank')))`))
  },
}
