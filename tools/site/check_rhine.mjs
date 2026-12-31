// 莱茵生命界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写莱茵是谁、画面上的东西怎么找，和它自己特有的几样。
import { readFileSync } from 'node:fs'
import { sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'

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

const bios = JSON.parse(readFileSync(new URL('../../research/people/rhine.json', import.meta.url)))

export const tests = {
  ...standardTests(org),

  '莱茵（介绍）：每个人都有介绍，和原稿一字不差；关系多的先收起，点开一个不少': async (open, report) => {
    const t = toolsFor(org)
    const { at, enter, inside, of, outside, VIEW } = t
    const names = [...inside.reduce((all, tie) => all.add(tie.a).add(tie.b), new Set())]
    report('19 个人都写了介绍和依据', names.length === org.people && names.every(name => bios[name]?.bio.length && bios[name].basis.length), names.filter(name => !bios[name]).join('、'))
    const queue = [...names]
    const wrong = []
    await Promise.all([0, 1, 2].map(async () => {
      const page = await t.open(open)
      while (queue.length) {
        const name = queue.shift(), bio = bios[name]
        if (!bio) continue
        await enter(page, at(name, true))
        const seen = await page.run(`(() => { const s = document.querySelector('.org .file'), text = q => [...s.querySelectorAll(q)].map(e => e.textContent), rows = [...s.querySelectorAll('.list li')], l = s.querySelector('.list')
          const before = { story: text('.story > *'), facts: text('.facts dt, .facts dd'), shown: rows.filter(r => !r.hidden).length, strong: rows.filter(r => !r.hidden).every(r => r.querySelector('.strong')), said: s.querySelector('.unfold span')?.textContent ?? '', wide: l.scrollWidth > l.clientWidth + 1, torn: [...s.querySelectorAll('.unfold image')].filter(i => !i.closest('svg').querySelector(i.getAttribute('clip-path').slice(4, -1))).length }
          s.querySelector('.unfold')?.click()
          return { ...before, all: rows.filter(r => !r.hidden).length, left: Boolean(s.querySelector('.unfold')) } })()`)
        const total = of(inside, name).length + of(outside, name).length
        const strong = [...of(inside, name), ...of(outside, name)].filter(tie => tie.strength === 1).length
        const shown = total <= 6 ? total : Math.min(6, strong) || 3
        const say = what => wrong.push(`${name}：${what}`)
        if (seen.story.join('|') !== [...bio.bio.flat(), ...(bio.quote ? [`“${bio.quote}”`] : [])].join('|')) say('介绍和原稿不一样')
        if (seen.facts.join('|') !== (bio.facts ?? []).flat().join('|')) say('基础档案和原稿不一样')
        if (seen.shown !== shown || (total > 6 && strong && !seen.strong)) say(`先列了 ${seen.shown} 条，应 ${shown}`)
        if (seen.said !== (total > shown ? `另外\u202F${total - shown}\u202F人` : '')) say(`写着“${seen.said}”`)
        if (seen.all !== total || seen.left) say(`点开后 ${seen.all} 条，应 ${total}`)
        if (seen.wide) say('单子横着超出')
        if (seen.torn) say(`收起的头像里 ${seen.torn} 个没有自己的裁切形状`)
      }
      await page.close?.()
    }))
    report('介绍、基础档案、先列哪几条、点开后几条，都对', !wrong.length, wrong.join('；'))
    const page = await t.open(open)
    await enter(page, at('塞雷娅', true))
    await page.run(`(() => { const l = document.querySelector('.org .list'); l.scrollTop = 500 })()`)
    await page.size(1300, 860); await sleep(300)
    report('读到一半改窗口大小，还停在那一段附近', await page.run(`document.querySelector('.org .list').scrollTop > 300`))
    await page.run(`document.querySelector('.org .unfold').click()`); await page.size(1440, 900); await sleep(300)
    report('展开以后改窗口大小，还是展开的', await page.run(`!document.querySelector('.org .unfold') && [...document.querySelectorAll('.org .list li')].every(r => !r.hidden)`))
    await enter(page, at('缪尔赛思', true))
    await page.run(`(() => { document.querySelector('.org .unfold').click(); const l = document.querySelector('.org .list'); l.scrollTop = 600; return new Promise(done => setTimeout(() => { l.querySelector('li a').click(); done(1) }, 200)) })()`)
    const moved = await page.until(`document.querySelector('.org .file h2')?.textContent !== '缪尔赛思' && terra.orgs.current.view.clear.value === 1`).then(() => true, () => false)
    const top = await page.run(`document.querySelector('.org .list').scrollTop`)
    await page.run('history.back()')
    await page.until(`document.querySelector('.org .file h2')?.textContent === '缪尔赛思' && terra.orgs.current.view.clear.value === 1`)
    report('点去别人的档案从头看，后退回来还在刚才读到的地方、还是展开的', moved && top === 0 && await page.run(`Math.abs(document.querySelector('.org .list').scrollTop - 600) < 3 && !document.querySelector('.org .unfold')`))
    await enter(page, at('塞雷娅', true))
    const reach = await page.run(`(() => { document.querySelector('.org .list').focus(); return document.activeElement.className })()`)
    const from = await page.run(`(document.querySelector('.org .list').scrollTop = 0)`)
    await page.key('PageDown'); await sleep(500)
    report('介绍能用键盘往下翻', reach === 'list' && from === 0 && await page.run(`document.querySelector('.org .list').scrollTop > 100`))
  },
}
