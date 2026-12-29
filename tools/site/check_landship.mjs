// 罗德岛本舰界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里写这一家是谁、东西怎么找，和它特有的：分张、签、没地方去的行。
import { readFileSync } from 'node:fs'
import { sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'

export const org = {
  id: 'landship',
  short: '本舰',
  people: 26,
  ties: 62,
  hero: '凯尔希',
  partner: '迷迭香',
  other: '电弧',
  quiet: '华法琳',
  touch: ['阿斯卡纶', '凯尔希'],
  roads: [['逻各斯', '魔王'], ['迷迭香', '洛肯'], ['迷迭香', '多萝西']],
  limits: { open: .08, filed: .1, turn: .4 },
  words: { token: '头像', building: '本舰', numbers: '26 个人', smooth: '船缩小、夹子、封面、换纸都没有跳' },
  probe: `{
    link: (v, name) => v.face.get(name)?.link ?? null,
    things: v => [...v.face.keys()].map(name => [name, v.faceBox(name), 'fixed']),
    rows: v => [...v.pages.querySelectorAll('.row')].map(e => ({ link: e, name: e.querySelector('b').textContent, summary: e.querySelector('span').textContent, strong: e.classList.contains('strong'), nation: e.dataset.nation ?? null })),
    list: v => v.pages.querySelector('.front .list'),
    filed: (v, name) => v.file && v.content === name && v.filed.value === 1 && v.turn.value === 1,
    file: v => { const r = v.folder.getBoundingClientRect(); return [r.left, r.top - 8, r.right, r.bottom + 8] },
    progress: v => ({ open: v.open.value, filed: v.filed.value, turn: v.turn.value }),
  }`,
}

const tools = toolsFor(org)
const { VIEW, at, still, enter, reached, inside, outside, ours, person, of } = tools
const FELLOWS = '其他同僚'
const UNKNOWN = '来处不明'
const places = Object.values(JSON.parse(readFileSync(new URL('../../site/data/atlas.json', import.meta.url))).places)
const near = new Set(places.flatMap(place => place.people.map(p => `${place.name}/${p.name}`)))          // 近景上站着的人
const known = new Set(places.map(place => place.name))
const total = name => of(inside, name).length + of(outside, name).length

export const tests = {
  ...standardTests(org),

  async '本舰（分张）：超过 18 条的按国分张，次序和条数对，没有地方去的行点不了'(open, report) {
    const page = await tools.open(open, { reducedMotion: true })
    const people = [...ours]
    const wrong = []
    let dead = 0
    for (const name of people) {
      await enter(page, at(name, true))
      const seen = await page.run(`({ split: !${VIEW}.tabs.hidden, tabs: [...${VIEW}.tabs.children].map(t => [t.dataset.sheet, Number(t.querySelector('i').textContent)]), sheets: [...${VIEW}.pages.children].map(s => [s.dataset.sheet, [...s.querySelectorAll('.row')].map(r => ({ name: r.querySelector('b').textContent, link: r.matches('a[href]'), arrow: Boolean(r.querySelector('.arrow')) }))]), scrolls: [...${VIEW}.pages.children].filter(s => { const l = s.querySelector('.list'); return l.scrollHeight > l.clientHeight + 1 }).map(s => s.dataset.sheet) })`)
      if (seen.split !== total(name) > 18) wrong.push(`${name} ${total(name)} 条，分没分张不对`)
      if (seen.scrolls.length) wrong.push(`${name} 的${seen.scrolls}要滚动`)
      const titleOf = stranger => { const { nation } = person(stranger); return nation === '罗德岛' ? FELLOWS : known.has(nation) ? nation : UNKNOWN }
      const strangers = of(outside, name).map(tie => otherOf(tie, name))
      for (const [title, rows] of seen.sheets) {
        for (const row of rows) {
          if (!strangers.includes(row.name)) { if (!row.link) wrong.push(`${name} → ${row.name} 是舰上的人却点不了`); continue }
          const goes = titleOf(row.name) !== UNKNOWN && (titleOf(row.name) !== FELLOWS || near.has(`罗德岛/${row.name}`))
          if (!goes) dead += 1
          if (row.link !== goes || row.arrow !== goes) wrong.push(`${name} → ${row.name} ${goes ? '该能点' : '不该能点'}`)
          if (seen.split && title !== titleOf(row.name)) wrong.push(`${name} → ${row.name} 放在了${title}`)
        }
      }
      if (!seen.split) continue
      const counts = seen.sheets.map(([title, rows]) => [title, rows.length])
      if (JSON.stringify(counts) !== JSON.stringify(seen.tabs)) wrong.push(`${name} 的签和张对不上`)
      const nations = seen.tabs.slice(1).filter(([title]) => ![FELLOWS, UNKNOWN].includes(title))
      if (nations.some(([, count], i) => i && count > nations[i - 1][1])) wrong.push(`${name} 的签没按条数排`)
      if (seen.tabs.slice(1 + nations.length).some(([title]) => ![FELLOWS, UNKNOWN].includes(title))) wrong.push(`${name} 的签最后几枚不对`)
    }
    report(`26 份档案逐份看过，没有地方去的 ${dead} 行`, !wrong.length && dead === 37, wrong.join('；'))
  },

  async '本舰（翻签）：地址记得翻到哪张，去别国再后退、刷新都还在；键盘翻得动'(open, report) {
    const page = await tools.open(open)
    const front = `${VIEW}.pages.querySelector('.front').dataset.sheet`
    const tab = title => `[...${VIEW}.tabs.children].find(t => t.dataset.sheet === '${title}')`
    const press = async element => page.click(...await page.run(`(() => { const r = (${element}).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] })()`))
    await enter(page, at('凯尔希')); await page.run(`${VIEW}.face.get('凯尔希').link.click()`); await still(page)
    const length = await page.run('history.length')
    await press(tab('卡兹戴尔')); await still(page); await press(tab('乌萨斯'))
    const there = `${at('凯尔希', true)}&s=${encodeURIComponent('乌萨斯')}`
    report('点签翻过去，地址跟着变，历史不变长', await reached(page, there) && await page.run(front) === '乌萨斯' && await page.run('history.length') === length)
    await page.send('Page.reload'); await sleep(300); await page.until('window.terra')
    report('刷新还在那张', await reached(page, there) && await page.run(front) === '乌萨斯')
    await press(`${VIEW}.pages.querySelector('.front a.row')`)
    await page.until(`terra.stage.place === 'ursus' && !terra.stage.moving`); await page.settled()
    await page.run('history.back()')
    report('去了乌萨斯再后退，还在那张', await reached(page, there) && await page.run(front) === '乌萨斯')
    await page.run(`${tab('乌萨斯')}.focus()`); await page.key('ArrowDown'); await still(page)
    const next = await page.run(`[${front}, document.activeElement === ${VIEW}.tabs.children[2], document.activeElement.getAttribute('aria-selected')]`)
    report('方向键翻到下一枚，焦点跟着', next[0] === '卡兹戴尔' && next[1] && next[2] === 'true', next.join())
    await page.key('Escape')
    report('翻过几张，一次 Esc 就收起档案', await reached(page, at('凯尔希')))
    await enter(page, `${at('凯尔希', true)}&s=${encodeURIComponent('没有这张')}`)
    report('不认识的张名，算第一张', await page.run(front) === '舰上')
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },

  async '本舰（灯）：选谁亮谁的舱，别处关灯；退回全图都开着；宽窗竖窗每张图都取得到'(open, report) {
    const page = await tools.open(open, { reducedMotion: true })
    const state = `[...${VIEW}.layer.values()].map(l => ({ name: l.name, on: Number(l.on.canvas.style.opacity), lit: [...l.lit].map(([room, p]) => [room, Number(p.canvas.style.opacity), getComputedStyle(p.canvas).visibility]) }))`
    const missing = `[...${VIEW}.layer.values()].flatMap(l => [l.off, l.on, ...l.lit.values(), ...l.live]).filter(p => p && !p.canvas.dataset.src).map(p => p.image)`
    const wrong = []
    for (const [width, height] of [[1440, 900], [820, 1180]]) {
      await page.size(width, height)
      await enter(page)
      await page.until(`!${missing}.length`, 8000).catch(() => {})
      const lost = await page.run(missing)
      if (lost.length) wrong.push(`${width} 宽没取到 ${lost.join('、')}`)
      const home = await page.run(state)
      if (home.some(l => l.on < .99 || l.lit.some(([, power]) => power > .01))) wrong.push(`${width} 宽全图的灯没全开`)
      for (const name of ours) {
        await tools.show(page, name)
        await still(page)
        const [layers, section] = await page.run(`[${state}, ${VIEW}.people.get(${JSON.stringify(name)}).section]`)
        const lit = layers.flatMap(l => l.lit).filter(([, power, seen]) => power > .99 && seen === 'visible').map(([room]) => room)
        const spill = layers.flatMap(l => l.lit).filter(([room, power]) => room !== section && power > .01)
        if (lit.join() !== section || spill.length) wrong.push(`${width} 宽点${name}亮的是 ${lit.join('、') || '没有'}`)
        if (layers.some(l => l.on > .5 && l.lit.length)) wrong.push(`${width} 宽点${name}别处没关灯`)
      }
    }
    report(`26 个人各看一遍，两种窗口`, !wrong.length, [...new Set(wrong)].join('；'))
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },
}
