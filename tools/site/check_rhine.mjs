// 莱茵生命界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写莱茵是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'rhine',
  short: '莱茵',
  people: 19,
  ties: 54,
  hero: '缪尔赛思',
  partner: '塞雷娅',
  other: '赫默',
  quiet: '多萝西',
  touch: ['娜斯提', '缪尔赛思'],
  roads: [['缪尔赛思', '博士'], ['缪尔赛思', '灵知'], ['缪尔赛思', '霍尔海雅']],
  first: ['克丽斯腾', '塞雷娅', '小贾斯汀', '雅拉', '娜斯提', '帕尔维斯', '缪尔赛思', '斐尔迪南', '多萝西', '马里亚姆'],
  limits: { open: .08, filed: .12, seat: .12, out: .12, clear: .16 },
  words: {
    name: '莱茵', building: '总部', token: '牌', open: '抽出档案', partner: '她', other: '她', numbers: '19 个人', all: '十位主任和其余九人', pointing: '十位主任', reach: '十块牌都 Tab 得到',
    half: '档案抽到一半放回、放到一半又抽，最后是打开的', smooth: '牌、档案盒、变清都没有跳', quick: '档案里飞快地换人，写的和盒子上的是同一个人',
  },
  probe: `{
    link: (v, name) => { const p = v.people.get(name); return (p.head ? v.plate.get(p.section) : v.guest.get(name)).link },
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.core.getTotalLength() > 4, hits: t.hits })),
    filed: (v, name) => v.file === true && v.clear.value === 1 && v.content === name,
    things: v => [...Object.entries(v.layout.plates).map(([key, plate]) => [key, plate.box, 'fixed']), ...[...v.guest.values()].filter(g => g.show.target).map(g => [g.person, v.guestBox(g.person), 'extra'])],
    file: v => { const f = v.layout.file; return [f.left, f.top, f.left + f.width, f.top + f.height] },
    covered: (v, box) => [...[...v.plate.values()].filter(p => p.section.head && p.dim.target === 0 && probe.hit(box, v.layout.plates[p.key].box, 2)), ...[...v.guest.values()].filter(g => g.show.target && probe.hit(box, v.guestBox(g.person), 2))].map(p => p.person),
    progress: v => ({ open: v.open.value, filed: v.filed.value, seat: Math.max(...[...v.plate.values()].map(p => p.seat.value)), out: Math.max(...[...v.out.values()].map(o => o.value)), clear: v.clear.value }),
  }`,
  /** 露出来的头像、变淡的牌 */
  async perPerson(page, name, lines, { inside, of, heads, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}; return { faces: [...v.guest.values()].filter(g => !g.link.hidden).map(g => g.person), pale: [...v.plate.values()].filter(p => p.section.head && p.dim.value === 1).map(p => p.person) } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    if (seen.faces.sort().join() !== [...near].filter(n => !heads.includes(n)).sort().join()) wrong.push(`露出来的头像是${seen.faces}`)
    if (seen.pale.sort().join() !== heads.filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的牌是${seen.pale}`)
    return wrong
  },
  resized: `v => Math.abs(document.querySelector('.org .file').getBoundingClientRect().left - v.layout.file.left) < 1 && document.querySelector('canvas.slabs').width === innerWidth * devicePixelRatio`,
  withoutWebgl: `v => v.slabs === null && getComputedStyle(document.querySelector('.org .file')).visibility === 'visible'`,
}

if (toolsFor(org).heads.sort().join() !== [...org.first].sort().join()) throw new Error('check_rhine.mjs 里的十位主任和名单对不上')

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '塞雷娅', back: '缪尔赛思' }),
}
