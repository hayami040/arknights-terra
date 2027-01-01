// 米纳特哈玛仪界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

const PAST = ['路加萨尔古斯', '祖拜尔', '祖拜尔的姐姐']
const LOOSE = ['娜仁图亚', '缇缇的父亲', '贝赫努']              // 原文没写归哪一方的

export const org = {
  id: 'menat',
  short: '米纳特',
  people: 16,
  ties: 27,
  hero: '佩佩',
  partner: '祖拜尔',
  other: '米奥',
  quiet: '缇缇',
  touch: ['缇缇', '佩佩'],
  roads: [['缇缇', '帕拉斯'], ['缇缇', '里底娅'], ['佩佩', '现任万王之王']],
  first: ['缇缇', '莎草', '阿雅吉', '阿雅妮', '佩佩', '塞尼德', '佩佩的父亲', '祖拜尔的姐姐', '路加萨尔古斯', '祖拜尔', '衡沙', '米奥', '沃奥', '娜仁图亚', '贝赫努', '缇缇的父亲'],
  limits: { open: .08, filed: .08, paste: .20, night: .12 },
  words: {
    name: '米纳特哈玛仪', building: '城', token: '水晶', open: '走到跟前，放下导览页', partner: '他', other: '它', numbers: '16 个人', all: '16 个人', pointing: '16 个人',
    half: '走到一半退回、退到一半又走过去，最后是纸放下来的', smooth: '镜头、纸、明暗都没有跳', quick: '导览页里飞快地换人，写的是最后点的那个人',
  },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    filed: (v, name) => v.file === true && v.person === name && v.content === name && v.shown === name && v.filed.value === 1 && v.paste.value === 1,
    name: v => document.querySelector('.org .booth h2'),
    why: v => document.querySelector('.org .print .why')?.textContent,
    rows: v => [...document.querySelectorAll('.org .list .row')].map(a => ({ link: a, name: a.querySelector('b').textContent, summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.closest('.beyond') ? a.dataset.nation : null })),
    // 纸露出来的那一块；名字刻在石墩正面
    file: v => { const { paper: [x, , wide] } = v.layout.booth; return [x, v.hang, x + wide, v.hang + v.long.value * v.paste.value] },
    titled: v => { const [x, y, r] = v.layout.booth.crystal; return [x - r * 1.12, y + r, x + r * 1.12, v.layout.height] },
    boxes: (v, name) => [v.faceBox(name), probe.boxOf(v.face.get(name).name)],
    things: v => [...[...v.face.keys()].flatMap(name => { const [hex, label] = probe.boxes(v, name); return [[name + '的水晶', hex, 'fixed'], [name + '的名字', label, 'fixed']] }), ...[...v.groups.children].map(e => [e.textContent, probe.boxOf(e), 'fixed']), ['标题', probe.boxOf(v.brand), 'fixed']],
    covered: (v, box) => [...v.face.keys()].filter(name => v.face.get(name).pale.target === 0 && probe.boxes(v, name).some(b => probe.hit(box, b, 2))),
    progress: v => ({ open: v.open.value, filed: v.filed.value, paste: v.paste.value, night: v.night.value }),
  }`,
  /** 和他没关系的人变淡，有关系的不淡；大厅里亮着的正好是有关系的那几块 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const pale = await page.run(`[...${VIEW}.face].filter(([, f]) => f.pale.value === 1).map(([name]) => name)`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const should = [...ours].filter(n => !near.has(n))
    return pale.sort().join() === should.sort().join() ? [] : [`变淡的是${pale}`]
  },
  windowMore: `(v, wrong, name) => {
    const sheet = probe.file(v), list = probe.list(v), tall = v.layout.mode === 'tall', crystal = v.layout.booth.crystal
    if (sheet[1] < 0 || sheet[3] > innerHeight || sheet[0] < 0 || sheet[2] > innerWidth) wrong.push(name + '的导览页出了窗口')
    if (probe.hit(sheet, probe.boxOf(v.brand))) wrong.push(name + '的导览页压住标题')
    if (probe.hit(sheet, probe.boxOf(probe.name(v)))) wrong.push(name + '的导览页压住石墩上的名字')
    if (probe.hit(sheet, [crystal[0] - crystal[2] * .87, crystal[1] - crystal[2], crystal[0] + crystal[2] * .87, crystal[1] + crystal[2]])) wrong.push(name + '的导览页压住水晶')
    if (probe.hit(sheet, probe.boxOf(document.querySelector('.org .ways')))) wrong.push(name + '的导览页压住回去的路')
    const top = list.scrollTop; list.scrollTop = 1e6
    if (Math.max(...[...list.querySelectorAll('li:not([hidden]), .unfold')].map(e => e.getBoundingClientRect().bottom)) > sheet[3] - 8) wrong.push(name + '翻到底，最后一行贴到铜杆')
    list.scrollTop = top
    for (const { link } of probe.rows(v).filter(({ link }) => !link.parentElement.hidden)) if (!tall && link.querySelector('span').offsetHeight > parseFloat(getComputedStyle(link).fontSize) * 2) wrong.push(name + '的单子有折行：' + link.querySelector('b').textContent)
  }`,
  resized: `v => { const [x, , wide] = v.layout.booth.paper, r = v.print.getBoundingClientRect(); return Math.abs(r.left - x) < 1 && Math.abs(r.width - wide) < 1 && Math.abs(r.bottom - v.bottom) < 1.5 && document.querySelector('canvas.hall').width === Math.round(innerWidth * Math.min(2, devicePixelRatio)) }`,
  withoutWebgl: `v => v.hall === null && !v.plain.hidden && v.canvas.hidden && v.root.classList.contains('bare')`,
}

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '缇缇', back: '佩佩' }),
  async '米纳特（特有）：古今分得开，没写归属的不说归属'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open)
    await t.enter(page)
    for (const [width, height] of [[1440, 900], [820, 1180]]) {
      await page.size(width, height); await sleep(250); await t.still(page)
      const seen = await page.run(`(() => { const v = ${t.VIEW}, [x, y] = v.layout.tip; return Object.fromEntries(Object.entries(v.layout.people).map(([name, at]) => [name, Math.abs(at.x - x) < (y - at.y) * .66])) })()`)
      const wrong = Object.entries(seen).filter(([name, inside]) => inside !== PAST.includes(name)).map(([name]) => name)
      report(`${width}×${height}：倒悬的水晶里正好是千年前的三位`, !wrong.length, wrong.join('、'))
    }
    await page.size(1440, 900); await sleep(250); await t.still(page)      // 不等就量，下面量头像时版面可能还是上一个窗口的
    const said = []
    for (const name of LOOSE) { await t.show(page, name, true); if (await page.run(`Object.values(${t.VIEW}.data.sections).some(s => document.querySelector('.org .print .side')?.textContent.includes(s.name))`)) said.push(name) }
    report('娜仁图亚、缇缇的父亲、贝赫努的导览页上不写归哪一方', !said.length, said.join('、'))
    const fates = { 祖拜尔: '已故', 祖拜尔的姐姐: '已故', 缇缇的父亲: '已故', 路加萨尔古斯: '失踪', 莎草: '已离开', 衡沙: '已离开', 米奥: '已离开' }
    const silent = []
    for (const [name, fate] of Object.entries(fates)) { await t.show(page, name, true); if (!(await page.run(`document.querySelector('.org .print .side')?.textContent ?? ''`)).endsWith(fate)) silent.push(name) }
    report('已故、失踪、离开的七位，导览页上写明了', !silent.length, silent.join('、'))
    const small = await page.run(`Object.entries(${t.VIEW}.layout.people).filter(([name]) => ${t.VIEW}.people.get(name).face).map(([name, at]) => [name, at.r * Math.sqrt(3)]).sort((a, b) => a[1] - b[1])[0]`)
    report('有头像的人，头像不窄于 68 像素', small[1] >= 68, `最小的是${small[0]}，${small[1].toFixed(1)}`)
    const blank = []
    for (const name of ['路加萨尔古斯', '娜仁图亚']) {
      await t.show(page, name, true)
      const row = await page.run(`(() => { const r = probe.rows(${t.VIEW}).find(r => r.name === '哈兰杜汗'); return r && { link: r.link.tagName, text: r.link.textContent } })()`)
      if (row?.link !== 'DIV' || /没写|萨尔贡/.test(row.text)) blank.push(name)
    }
    report('哈兰杜汗没写是哪国人：不写国名，也点不了', !blank.length, blank.join('、'))
    const faces = await page.run(`(async () => { const v = ${t.VIEW}, bad = []; for (const p of v.data.people) { const src = v.hex(p).querySelector('image').getAttribute('href'); if (p.face ? !src.includes('/people/') : !/img\\/gem-\\d+\\.webp$/.test(src)) bad.push(p.name); if (!(await fetch(src)).ok) bad.push(p.name + '的图'); for (const mode of ['wide', 'tall']) if (!(await fetch('orgs/menat/img/' + mode + '-stand-' + v.numbers.get(p.name) + '.webp')).ok) bad.push(p.name + mode + '跟前那块水晶') } return bad })()`)
    report('单子里有干员头像的用头像，没有的用水晶里刻的东西；每个人跟前那块水晶都有图', !faces.length, faces.join('、'))
    // 大厅的图：点了谁，谁那块水晶真的比没关系的亮（看画出来的像素，不看数据）
    await t.show(page, null); await page.until(`${t.VIEW}.hall.set.all`, 15000); await t.show(page, '佩佩'); await sleep(300)
    const glow = await page.run(`(() => { const v = ${t.VIEW}, { canvas, layout, hall } = v; v.applyHall(); const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = canvas.width; c.height = canvas.height; g.drawImage(canvas, 0, 0); const k = hall.density; return Object.fromEntries(Object.entries(layout.people).filter(([, p]) => !p.past).map(([name, { x, y, r }]) => { const d = g.getImageData((x - r * .5) * k, (y - r * .5) * k, r * k, r * k).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i] + d[i + 1] + d[i + 2]; return [name, s / d.length / .75] })) })()`)
    const near = new Set(['佩佩', ...t.of(t.inside, '佩佩').map(tie => otherOf(tie, '佩佩'))]), on = Object.entries(glow).filter(([n]) => near.has(n)).map(([, v]) => v), off = Object.entries(glow).filter(([n]) => !near.has(n)).map(([, v]) => v)
    report('点佩佩：有关系的水晶亮着，没关系的暗着', Math.min(...on) > Math.max(...off) * 1.5, `亮着的最暗 ${Math.min(...on).toFixed(0)}，暗着的最亮 ${Math.max(...off).toFixed(0)}`)
  },
}
