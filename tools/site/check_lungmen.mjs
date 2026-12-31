// 龙门界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写龙门是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

const WAS = { 陈: '已离开近卫局', 九: '已离开近卫局', 林舸瑞: '已交出鼠王的位子', 张文浩: '已被送进近卫局' }

export const org = {
  id: 'lungmen',
  short: '龙门',
  people: 20,
  ties: 45,
  hero: '陈',
  partner: '魏彦吾',
  other: '诗怀雅',
  limits: { open: .08, filed: .12, door: .16 },
  words: { token: '头像', open: '拉起卷帘门' },
  probe: `{
    lines: v => v.tie.filter(t => !t.button.hidden && t.power.target === 1).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.hit.getTotalLength() > 4, hits: t.hits })),
    filed: (v, name) => v.file === true && v.content === name && v.doorAt() === 1,
    list: v => v.list,
    things: v => [...Object.entries(v.layout.spots).flatMap(([name, s]) => [[name, s.face, 'fixed'], [name + '的名字', s.label, 'fixed']]), ...Object.entries(v.layout.signs).map(([key, s]) => ['牌子' + key, s.box, 'fixed'])],
    covered: (v, box) => Object.entries(v.layout.spots).filter(([name, s]) => v.near.has(name) && (probe.hit(box, s.face, 2) || probe.hit(box, s.label, 2))).map(([name]) => name),
    progress: v => ({ open: v.open.value, filed: v.filed.value, door: v.doorAt() }),
  }`,
  /** 谁的灯灭了、哪几块牌断了电、它照在街上的光跟没跟着灭 */
  async perPerson(page, name, lines, { inside, of, plan, ours, VIEW }) {
    const wrong = []
    const section = Object.fromEntries([...Object.entries(plan.sections).map(([key, s]) => [s.head, key]), ...Object.entries(plan.members)])
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.face].filter(([, f]) => f.pale.value === 1).map(([n]) => n), off: [...v.sign.values()].filter(s => +s.on.style.opacity === 0).map(s => s.key), glow: [...v.sign.values()].filter(s => s.glow && !s.glow.hidden).map(s => s.key) } })()`)
    const lit = new Set([...near].map(n => section[n]).filter(Boolean))
    if (seen.pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`灭了的人是${seen.pale}`)
    if (seen.off.sort().join() !== Object.keys(plan.sections).filter(key => !lit.has(key)).sort().join()) wrong.push(`断电的牌子是${seen.off}`)
    if (seen.glow.sort().join() !== [...lit].filter(key => key !== 'slum').sort().join()) wrong.push(`还照在街上的光是${seen.glow}`)
    return wrong
  },
  resized: `v => { const s = v.layout.spots['陈'], r = v.face.get('陈').link.querySelector('.edge').getBoundingClientRect(); return Math.abs(r.x + r.width / 2 - s.x) < 1.5 && Math.abs(r.y + r.height / 2 - s.y) < 1.5 }`,
}

const t = toolsFor(org)
if (t.ours.size !== org.people) throw new Error('check_lungmen.mjs 里的人数和名单对不上')

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '陈', back: '魏彦吾' }),
  async '龙门（特有）：小字、归属、铺子'(open, report) {
    const page = await t.open(open)
    await t.enter(page)
    const small = await page.run(`Object.fromEntries([...${t.VIEW}.face].map(([name, f]) => [name, f.link.querySelector('small')?.textContent]).filter(([, was]) => was))`)
    report('不在原来位置上的四位写着小字，别人没有', JSON.stringify(Object.entries(small).sort()) === JSON.stringify(Object.entries(WAS).sort()))
    await t.enter(page, t.at('孑', true))
    report('孑的门头不写归属', await page.run(`document.querySelector('.org .whose').textContent === '' && document.querySelector('.org .crest').hidden`))
    const alone = [...t.ours].filter(name => !t.of(t.outside, name).length)
    const wrong = []
    for (const name of t.ours) {
      await t.show(page, name, true)
      const seen = await page.run(`(() => { document.querySelector('.org .unfold')?.click(); const v = ${t.VIEW}, f = document.querySelector('.org .file').getBoundingClientRect(), b = document.querySelector('.org .blackboard'), l = document.querySelector('.org .list'), p = document.querySelector('.org .stand').getBoundingClientRect(), low = Math.max(...[...document.querySelectorAll('.org .who > *')].map(e => e.getBoundingClientRect().bottom)), tight = [...document.querySelectorAll('.org .list a')].filter(a => [...a.children].some((e, i, all) => all[i + 1] && e.getBoundingClientRect().right > all[i + 1].getBoundingClientRect().left + 1) || a.querySelector('span').scrollWidth > a.querySelector('span').clientWidth + 1).map(a => a.querySelector('b').textContent); return { beyond: Boolean(document.querySelector('.org .beyond')), out: f.left < 0 || f.top < 0 || f.right > innerWidth || f.bottom > innerHeight, tight, scroll: b.hasAttribute('data-more-below'), long: l.scrollHeight > l.clientHeight + 2, over: low > p.top - 8, ground: document.querySelector('.org .file').dataset.of } })()`)
      if (seen.beyond === alone.includes(name)) wrong.push(`${name}的“以外”那一组`)
      if (seen.out) wrong.push(`${name}的铺子出了窗口`)
      if (seen.tight.length) wrong.push(`${name}：${seen.tight}这几行挤住了`)
      if (seen.scroll !== seen.long) wrong.push(`${name}${seen.long ? '下面还有却没有提示' : '到底了还提示往下'}`)
      if (seen.over) wrong.push(`${name}左边的基础档案碰到头像`)
    }
    report(`外面没有认识的人的不出“以外”那一组（${alone.join('、')}）；二十间铺子都放得下，字不挤，左边不碰头像，下面还有就有提示`, !wrong.length, wrong.join('；'))
    await page.close?.()
  },
}
