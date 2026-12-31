// 卡兹戴尔城界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'furnace',
  short: '卡兹戴尔城',
  people: 26,
  ties: 60,
  hero: '魔王',
  partner: 'W',
  other: '赫德雷',
  quiet: '死魂灵长者',
  touch: ['曼弗雷德', '赫德雷'],
  roads: [['W', '塔露拉'], ['弗莱蒙特', '黑键'], ['魔王', '赦罪师首领']],
  limits: { open: .08, filed: .12, page: .12 },
  words: { token: '头像', building: '卡兹戴尔城', open: '还出那一页纸', partner: '她', other: '他', half: '纸还原到一半收起、烧到一半又打开，最后是打开的', smooth: '炉口让开、纸还原都没有跳', quick: '档案里飞快地换人，写的是最后点的那个人' },
  probe: `{
    link: (v, name) => v.seat.get(name).link,
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.lines[1].getTotalLength() > 4, hits: t.hits })),
    filed: (v, name) => v.file === true && v.content === name && v.sheetOf === name && v.page.value === 1 && v.ink.value === 1,
    rows: v => [...document.querySelectorAll('.furnace .file:not(.draft) .list a')].map(a => ({ link: a, name: a.querySelector('b').textContent, summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.dataset.nation ?? null })),
    things: v => [...v.layout.seat].flatMap(([name, at]) => [[name, at.hex, 'fixed'], [name + '的名字', at.label, 'fixed']]),
    file: v => { const [x, y, w, h] = v.contentBox; return [x, y, x + w, y + h] },
    covered: (v, box) => [...v.layout.seat].filter(([name, at]) => v.seat.get(name).pale.target === 0 && (probe.hit(box, at.hex, 2) || probe.hit(box, at.label, 2))).map(([name]) => name),
    progress: v => ({ open: v.open.value, filed: v.filed.value, page: v.page.value }),
  }`,
  /** 谁变淡、火压没压下去、去处写没写 */
  async perPerson(page, name, lines, { inside, of, plan, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.seat.values()].filter(s => s.pale.value === 1).map(s => s.person), press: v.press.value, where: v.seat.get(${JSON.stringify(name)}).link.querySelector('i')?.textContent ?? null } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    if (seen.pale.sort().join() !== Object.keys(plan.members).filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的是${seen.pale}`)
    if (seen.press !== 1) wrong.push('火没有压下去')
    if (seen.where !== (plan.extra[name].where ?? null)) wrong.push(`去处写的是${seen.where}`)
    return wrong
  },
  resized: `v => { const r = document.querySelector('.furnace .file:not(.draft)').getBoundingClientRect(); return Math.abs(r.left - v.contentBox[0]) < 1 && Math.abs(r.height - v.contentBox[3]) < 1 }`,
  withoutWebgl: `v => v.paper === null && getComputedStyle(document.querySelector('.furnace .file:not(.draft)')).visibility === 'visible'`,
  /** 强度 1 的线，露在两个头像外面的够不够长；档案正文不小于 14 */
  windowMore: `(v, wrong, name) => {
    const small = [...document.querySelectorAll('.furnace .file:not(.draft) :is(.list b, .list a span, .story p, .basics dd, .who p)')].find(e => parseFloat(getComputedStyle(e).fontSize) < 14); if (small) wrong.push(name + '的正文小于 14')
    v.show({ person: name }, { instant: true }); for (const t of v.tie) if (!t.button.hidden && t.strength === 1 && t.lines[1].getTotalLength() < 44) wrong.push(name + '：' + t.a + '和' + t.b + '的粗线只露出 ' + Math.round(t.lines[1].getTotalLength()))
    v.show({ person: name, file: true }, { instant: true })
  }`,
}

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '魔王', back: 'W' }),
  async '卡兹戴尔城（特有）：生死三处、没有去处的人、连点三个人'(open, report) {
    const t = toolsFor(org)
    const { VIEW, plan } = t
    const page = await t.open(open)
    await t.enter(page)
    const rings = await page.run(`(() => { const v = ${VIEW}, l = v.layout, far = at => Math.hypot(at.x - l.c[0], (at.y - l.c[1]) / l.k); return [...l.seat].map(([name, at]) => [name, at.ring, Math.round(far(at) - (at.ring === 'in' ? l.inner : at.ring === 'out' ? l.outer : 0)), v.seat.get(name).link.className]) })()`)
    const bad = rings.filter(([name, ring, off, look]) => {
      const { ring: want, state } = plan.extra[name]
      return ring !== want || (ring !== 'fire' && Math.abs(off) > 1) || (ring === 'out') !== ['dead', 'away'].includes(state) || !look.includes(state ?? 'here')
    })
    report('火里、火边、外圈冷铁，每个人都在该在的地方', !bad.length && rings.length === org.people && rings.filter(r => r[1] === 'fire').length === 1, bad.map(b => b[0]).join('、'))
    for (const name of ['魔王', '特雷西斯']) {
      await t.enter(page, t.at(name, true))
      const row = await page.run(`(() => { const r = probe.rows(${VIEW}).find(r => r.name === '普瑞赛斯'), a = r.link; a.scrollIntoView({ block: 'center' }); const b = a.getBoundingClientRect(); return { href: a.hasAttribute('href'), arrow: Boolean(a.querySelector('.arrow')), nation: a.querySelector('i')?.textContent ?? '', at: [b.x + b.width / 2, b.y + b.height / 2] } })()`)
      await page.click(...row.at); await sleep(200)
      report(`${name}的档案里，普瑞赛斯那一行不画箭头、点了没反应`, !row.href && !row.arrow && !row.nation && await t.reached(page, t.at(name, true)))
    }
    // 连点三个人：任何一刻画面上最多两页纸，最后是第三个人的
    await t.enter(page, t.at('W', true))
    await page.run(`(() => { const p = ${VIEW}.paper, draw = p.draw.bind(p); window.most = 0; p.draw = scene => { most = Math.max(most, scene.pages.length); draw(scene) } })()`)
    const pick = name => page.run(`(() => { const r = probe.rows(${VIEW}).find(r => r.nation === null && r.name === '${name}') ?? probe.rows(${VIEW})[0]; r.link.click(); return r.name })()`)
    const chain = [await pick('魔王')]; await sleep(140); chain.push(await pick('赫德雷')); await sleep(260); chain.push(await pick('伊内丝'))
    await t.still(page)
    const end = await page.run(`({ person: ${VIEW}.person, filed: probe.filed(${VIEW}, ${VIEW}.person), title: document.querySelector('.furnace .file:not(.draft) h2').textContent, most })`)
    report('连点三个人，最多两页纸，最后写的是第三个', end.filed && end.person === chain[2] && end.title === chain[2] && end.most === 2, `${chain.join(' → ')}，最多 ${end.most} 页`)
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },
}
