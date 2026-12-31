// 黑钢国际界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里写黑钢是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'blacksteel',
  short: '黑钢',
  people: 8,
  ties: 11,
  hero: '杰西卡',
  partner: '芙兰卡',
  other: '雷蛇',
  touch: ['芙兰卡', '香草'],
  limits: { open: .08, filed: .08, dim: .12, slip: .10 },
  words: {
    name: '黑钢国际', token: '牌子', open: '放下工牌', partner: '她', other: '她',
    half: '工牌放到一半收起、收到一半又放，最后是打开的', smooth: '工牌、灯都没有跳', quick: '工牌里飞快地换人，写的是最后点的那个人',
  },
  probe: `{
    link: (v, name) => v.plate.get(name).link,
    lines: v => v.tie.filter(t => t.mine && !v.file).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.lit.value === 1 && t.shone[1] - t.shone[0] > .02 && t.shown[1] - t.shown[0] > .02 && t.hit.getTotalLength() > 4, hits: t.hits })),
    filed: (v, name) => v.file === true && v.filed.value === 1 && v.content === name && v.sheet.querySelector('h2').getAttribute('aria-label') === v.people.get(name).full,
    things: v => [...v.plate.keys()].map(name => [name, v.plateBox(name), 'fixed']),
    rows: v => [...v.sheet.querySelectorAll('.list a')].map(a => ({ link: a, name: a.dataset.name, summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.closest('.beyond') ? a.querySelector('i')?.textContent ?? '' : null })),
    list: v => v.list,
    file: v => probe.boxOf(v.card),
    progress: v => ({ open: v.open.value, filed: v.filed.value, dim: v.dim.value, slip: Math.max(...[...v.plate.values()].map(p => p.pale.value)) }),
  }`,
  /** 没关系的人压暗、有关系的不压；别的线淡下去但还在 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.plate.values()].filter(p => p.pale.value === 1).map(p => p.name), faint: v.tie.filter(t => t.pale.value === 1 && t.shown[1] - t.shown[0] > .02).length, thick: v.tie.filter(t => (t.thick >= 4) !== (t.strength === 1)).length } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    if (seen.pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`压暗的是${seen.pale}`)
    if (seen.faint !== inside.length - lines.length) wrong.push(`淡下去的线 ${seen.faint} 条`)
    if (seen.thick) wrong.push(`${seen.thick} 条线粗细不对`)
    return wrong
  },
  windowMore: `(v, wrong, name) => {
    const card = probe.boxOf(v.card)
    if (card[1] < 40 || innerHeight - card[3] < 90) wrong.push(name + '的工牌顶到边了，看不见夹子或黄带')
    const h = v.sheet.querySelector('.why'); if (h.scrollWidth > h.clientWidth + 1) wrong.push(name + '的介绍放不下')
    for (const p of v.sheet.querySelectorAll('.list a span')) if (p.scrollWidth > p.clientWidth + 1) wrong.push(name + '：“' + p.textContent + '”被截断')
    const foil = probe.boxOf(v.sheet.querySelector('.foil')), words = document.createRange()
    for (const e of v.sheet.querySelectorAll('h2 > *, .unit, .why, .basics dd')) { words.selectNodeContents(e); if ([...words.getClientRects()].some(b => probe.hit([b.left, b.top, b.right, b.bottom], foil, 0))) wrong.push(name + '：镭射徽记压住“' + e.textContent + '”') }
  }`,
  withoutWebgl: `v => getComputedStyle(v.desk).visibility === 'visible'`,
}

const t = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '杰西卡', back: '杰西卡' }),          // 关系超过 6 条的只有她一个
  async '黑钢（特有）：首屏 11 条线全在、指得到，已故和离队写在名字下，动效用完收干净'(open, report) {
    const page = await t.open(open)
    await t.enter(page)
    const first = await page.run(`(() => { const v = ${t.VIEW}; return { lines: v.tie.filter(t => t.shown[0] <= t.from && t.shown[1] >= t.to && t.to - t.from > .02 && !t.hits && t.dark === 0).length, ink: (() => { const c = v.wire, g = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < g.length; i += 64) n += g[i] > 128; return n })(), words: Object.fromEntries([...v.plate.values()].map(p => [p.name, p.words.querySelector('i').textContent])) } })()`)
    report('首屏 11 条线都画着，没有一条从别人底下过', first.lines === org.ties && first.ink > 200, `${first.lines} 条，画布上有颜色的点 ${first.ink}`)
    report('卡尔写着已故，杰西卡写着已离队', first.words['卡尔（黑钢）'].startsWith('已故') && first.words['杰西卡'].startsWith('已离队'), `${first.words['卡尔（黑钢）']}；${first.words['杰西卡']}`)
    const wrong = []
    for (const tie of t.inside) {
      await page.move(20, 450)
      const spot = await page.run(`(() => { const t = ${t.VIEW}.tie.find(t => t.a === ${JSON.stringify(tie.a)} && t.b === ${JSON.stringify(tie.b)}), n = t.hit.getTotalLength(); for (let i = 0; i < 40; i += 1) { const q = t.hit.getPointAtLength(n * ((.5 + i * .618) % 1)); if (t.button.contains(document.elementFromPoint(q.x, q.y))) return [q.x, q.y] } return null })()`)
      if (!spot) { wrong.push(`${tie.a}和${tie.b}指不到`); continue }
      await page.move(...spot)
      await page.until(`probe.said(${t.VIEW})?.text === ${JSON.stringify(tie.summary)}`, 2500).catch(() => wrong.push(`${tie.a}和${tie.b}没出字`))
    }
    report('还没选人时，每条线也指得出那一句', !wrong.length, wrong.join('；'))
    await t.show(page, '克里夫', true); await t.still(page)
    await page.run(`probe.rows(${t.VIEW}).find(r => r.name === '杰西卡').link.click()`); await t.still(page)
    report('换完人，旧的那张工牌拆掉了', await page.run(`document.querySelectorAll('.blacksteel .hang').length === 1`))
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },
}
