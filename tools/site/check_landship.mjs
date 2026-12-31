// 罗德岛本舰界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里写这一家是谁、东西怎么找，和它特有的：分张、签、没地方去的行、介绍自成一张（共用的 story_checks.mjs 假定超过 6 条就收起，这一家不收，所以介绍那一组也自己写）。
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
const STORY = '介绍'
const bios = JSON.parse(readFileSync(new URL('../../research/people/landship.json', import.meta.url)))
const places = Object.values(JSON.parse(readFileSync(new URL('../../site/data/atlas.json', import.meta.url))).places)
const near = new Set(places.flatMap(place => place.people.map(p => `${place.name}/${p.name}`)))          // 近景上站着的人
const known = new Set(places.map(place => place.name))
/** 以外的人该放在哪一张 */
const sheetOf = stranger => { const { nation } = person(stranger); return nation === '罗德岛' ? FELLOWS : known.has(nation) ? nation : UNKNOWN }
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
      const seen = await page.run(`({ split: !${VIEW}.tabs.hidden, tabs: [...${VIEW}.tabs.children].map(t => [t.dataset.sheet, Number(t.querySelector('i')?.textContent ?? 0)]), sheets: [...${VIEW}.pages.children].map(s => [s.dataset.sheet, [...s.querySelectorAll('.row')].map(r => ({ name: r.querySelector('b').textContent, link: r.matches('a[href]'), arrow: Boolean(r.querySelector('.arrow')) }))]), scrolls: [...${VIEW}.pages.children].filter(s => !s.querySelector('.story')).filter(s => { const l = s.querySelector('.list'); return l.scrollHeight > l.clientHeight + 1 }).map(s => s.dataset.sheet) })`)
      if (seen.split !== total(name) > 18) wrong.push(`${name} ${total(name)} 条，分没分张不对`)
      if (seen.scrolls.length) wrong.push(`${name} 的${seen.scrolls}要滚动`)
      const strangers = of(outside, name).map(tie => otherOf(tie, name))
      for (const [title, rows] of seen.sheets) {
        for (const row of rows) {
          if (!strangers.includes(row.name)) { if (!row.link) wrong.push(`${name} → ${row.name} 是舰上的人却点不了`); continue }
          const goes = sheetOf(row.name) !== UNKNOWN && (sheetOf(row.name) !== FELLOWS || near.has(`罗德岛/${row.name}`))
          if (!goes) dead += 1
          if (row.link !== goes || row.arrow !== goes) wrong.push(`${name} → ${row.name} ${goes ? '该能点' : '不该能点'}`)
          if (seen.split && title !== sheetOf(row.name)) wrong.push(`${name} → ${row.name} 放在了${title}`)
        }
      }
      if (!seen.split) continue
      const counts = seen.sheets.map(([title, rows]) => [title, rows.length])
      if (JSON.stringify(counts) !== JSON.stringify(seen.tabs)) wrong.push(`${name} 的签和张对不上`)
      if (seen.tabs[0].join() !== `${STORY},0` || seen.tabs[1][0] !== '舰上') wrong.push(`${name} 的头两枚签不是介绍和舰上`)
      const nations = seen.tabs.slice(2).filter(([title]) => ![FELLOWS, UNKNOWN].includes(title))
      if (nations.some(([, count], i) => i && count > nations[i - 1][1])) wrong.push(`${name} 的签没按条数排`)
      if (seen.tabs.slice(2 + nations.length).some(([title]) => ![FELLOWS, UNKNOWN].includes(title))) wrong.push(`${name} 的签最后几枚不对`)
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
    const next = await page.run(`[${front}, document.activeElement === ${VIEW}.tabs.children[3], document.activeElement.getAttribute('aria-selected')]`)
    report('方向键翻到下一枚，焦点跟着', next[0] === '卡兹戴尔' && next[1] && next[2] === 'true', next.join())
    await page.key('Escape')
    report('翻过几张，一次 Esc 就收起档案', await reached(page, at('凯尔希')))
    await enter(page, `${at('凯尔希', true)}&s=${encodeURIComponent('没有这张')}`)
    report('不认识的张名，算第一张', await page.run(front) === STORY)
    await enter(page, `${at('凯尔希', true)}&s=${encodeURIComponent('舰上')}`)
    report('写着“舰上”的地址，打开的是舰上那张', await page.run(front) === '舰上')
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

  async '本舰（介绍）：每人的介绍、基础档案和原稿一字不差，每张签里的行和关系文件一样；左边一列在五种窗口里不压笔、不出夹子'(open, report) {
    const names = [...ours]
    report('26 个人都写了介绍和依据', names.length === 26 && names.every(name => bios[name]?.bio.length && bios[name].basis.length), names.filter(name => !bios[name]).join('、'))
    const queue = [...names]
    const wrong = []
    await Promise.all([0, 1].map(async () => {
      const page = await tools.open(open, { reducedMotion: true })
      while (queue.length) {
        const name = queue.shift(), bio = bios[name], split = total(name) > 18
        const say = what => wrong.push(`${name}：${what}`)
        await enter(page, at(name, true))
        const seen = await page.run(`(() => { const v = ${VIEW}, text = (root, q) => [...root.querySelectorAll(q)].map(e => e.textContent)
          return { front: v.pages.querySelector('.front').dataset.sheet, story: text(v.pages, '.story > *'), facts: text(v.inside, '.basics dt, .basics dd'), folded: Boolean(v.root.querySelector('.unfold')), selected: v.tabs.querySelector('[aria-selected="true"]')?.dataset.sheet ?? null,
            sheets: [...v.pages.children].map(s => ({ title: s.dataset.sheet, story: Boolean(s.querySelector('.story')), first: s.querySelector('.list').firstElementChild.className, wide: s.querySelector('.list').scrollWidth > s.querySelector('.list').clientWidth + 1, rows: [...s.querySelectorAll('.row')].map(r => r.querySelector('b').textContent + '|' + r.querySelector('span').textContent).sort() })) } })()`)
        if (seen.front !== STORY || seen.selected !== (split ? STORY : null)) say(`打开停在${seen.front}`)
        if (seen.story.join('|') !== [...bio.bio.flat(), ...(bio.quote ? [`“${bio.quote}”`] : [])].join('|')) say('介绍和原稿不一样')
        if (seen.facts.join('|') !== (bio.facts ?? []).flat().join('|')) say('基础档案和原稿不一样')
        if (seen.folded) say('有收起来的人')
        if (seen.sheets.some(s => s.wide)) say('有一张横着超出')
        if (seen.sheets.map(s => s.story).join() !== seen.sheets.map((_, i) => i === 0).join() || seen.sheets[0].first !== 'story') say('介绍不在第一张最前面')
        const line = tie => `${otherOf(tie, name)}|${tie.summary}`
        const expect = split ? { [STORY]: [], 舰上: of(inside, name).map(line) } : { [STORY]: [...of(inside, name), ...of(outside, name)].map(line) }
        if (split) for (const tie of of(outside, name)) (expect[sheetOf(otherOf(tie, name))] ??= []).push(line(tie))
        const got = Object.fromEntries(seen.sheets.map(s => [s.title, s.rows]))
        if (Object.keys(got).sort().join() !== Object.keys(expect).sort().join()) say(`签是 ${Object.keys(got)}`)
        for (const [title, rows] of Object.entries(expect)) if (got[title]?.join('\n') !== rows.sort().join('\n')) say(`${title}那张 ${got[title]?.length} 行，应 ${rows.length} 行，或者字不一样`)
      }
      await page.close?.()
    }))
    report('每个人打开停在介绍，介绍、基础档案、每张的行都对', !wrong.length, wrong.join('；'))

    const page = await tools.open(open, { reducedMotion: true })
    const bad = []
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180], [390, 844]]) {
      await page.size(width, height)
      await enter(page)
      const found = await page.run(`(async () => { const v = ${VIEW}, wrong = []
        const boxes = e => { const r = document.createRange(); r.selectNodeContents(e); return [...r.getClientRects()] }
        const hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 0 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0
        for (const name of ${JSON.stringify(names)}) {
          v.show({ person: name, file: true }, { instant: true })
          await new Promise(requestAnimationFrame)
          const page = v.inside.getBoundingClientRect(), pen = v.inside.querySelector('.pen').getBoundingClientRect(), photo = v.inside.querySelector('.card').getBoundingClientRect()
          const words = [...v.inside.querySelectorAll('p, .fate, dt, dd')].map(e => [e.textContent, boxes(e)])
          // 笔是斜着放的，外框四个角空着，左边放掉三成
          const body = { left: pen.left + pen.width * .3, right: pen.right, top: pen.top, bottom: pen.bottom }
          for (const [text, list] of words) for (const box of list) { if (hit(box, body)) wrong.push(name + '“' + text + '”压着笔'); if (hit(box, photo)) wrong.push(name + '“' + text + '”压着照片'); if (box.bottom > page.bottom - 8 || box.right > page.right - 4) wrong.push(name + '“' + text + '”出了夹子') }
          for (const dd of v.inside.querySelectorAll('dd')) if (dd.offsetHeight > parseFloat(getComputedStyle(dd).fontSize) * 2.2) wrong.push(name + '的“' + dd.textContent + '”折成两行')
          for (const sheet of v.pages.children) {
            const list = sheet.querySelector('.list'), row = sheet.querySelector('li')
            if (row && row.offsetHeight < 30) wrong.push(name + '的行挤到 ' + row.offsetHeight)
            if (!sheet.querySelector('.story') && ${width > 560} && list.scrollHeight > list.clientHeight + 1) wrong.push(name + '的' + sheet.dataset.sheet + '要滚动')
            if (list.scrollWidth > list.clientWidth + 1) wrong.push(name + '的' + sheet.dataset.sheet + '横着超出')
          }
          const front = v.pages.querySelector('.front .list')
          if (front.hasAttribute('data-more-below') !== (front.scrollHeight > front.clientHeight + 2) || front.hasAttribute('data-more-above')) wrong.push(name + '的边缘淡出不对')
        }
        return [...new Set(wrong)] })()`)
      bad.push(...found.map(what => `${width}×${height} ${what}`))
    }
    report('五种窗口里左边一列、每张的行高和淡出都对', !bad.length, bad.join('；'))
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },

  async '本舰（读到哪）：改窗口、点去别人再后退、收起再打开，都停在该停的地方；键盘翻得动'(open, report) {
    const page = await tools.open(open, { reducedMotion: true })
    const LIST = `${VIEW}.pages.querySelector('.front .list')`
    const front = `${VIEW}.pages.querySelector('.front').dataset.sheet`
    const top = `Math.round(${LIST}.scrollTop)`
    const tab = title => `[...${VIEW}.tabs.children].find(t => t.dataset.sheet === '${title}')`
    const filed = name => page.until(`probe.filed(${VIEW}, ${JSON.stringify(name)}) && !${VIEW}.frame`).then(() => true, () => false)
    const read = async y => { await page.run(`(${LIST}.scrollTop = ${y})`); await sleep(150) }
    /** 现在最上面是哪一段 */
    const part = `(() => { const l = ${LIST}; return [...l.querySelectorAll('.story > *, li')].findIndex(e => e.offsetTop + e.offsetHeight > l.scrollTop) })()`

    for (const name of ['凯尔希', '迷迭香']) {
      await page.size(1440, 900)
      await enter(page, at(name, true))
      await read(420)
      const before = await page.run(part)
      const after = []
      for (const [width, height] of [[1300, 860], [820, 1180], [390, 844], [1440, 900]]) { await page.size(width, height); await sleep(300); await still(page); after.push(await page.run(part)) }
      report(`${name}读到一半，窗口改四次，还在那一段`, before > 0 && after.every(now => now === before), `原来第 ${before} 段，后来 ${after}`)
    }

    // 一张纸的人：行就在介绍下面
    await enter(page, at('迷迭香', true))
    await read(600)
    await page.run(`${LIST}.querySelector('a.row[href*="f=1"]').click()`)
    const other = await page.until(`${VIEW}.person !== '迷迭香' && probe.filed(${VIEW}, ${VIEW}.person)`).then(() => true, () => false)
    const fresh = await page.run(`[${top}, ${front}]`)
    await page.run('history.back()')
    report('点去别人那里从头看，后退回来还在刚才读到的地方', other && fresh[0] === 0 && fresh[1] === STORY && await filed('迷迭香') && Math.abs(await page.run(top) - 600) < 3, `${fresh}；回来在 ${await page.run(top)}`)

    // 分张的人：从舰上那张走出去，回来还是那张，介绍也还停在读到的地方
    await enter(page, at('凯尔希', true))
    await read(360)
    await page.run(`${tab('舰上')}.click()`); await still(page)
    const address = await page.run('decodeURIComponent(location.search)')
    await page.run(`${LIST}.querySelector('a.row').click()`)
    const gone = await page.until(`${VIEW}.person !== '凯尔希' && probe.filed(${VIEW}, ${VIEW}.person)`).then(() => true, () => false)
    const newcomer = await page.run(`[${top}, ${front}]`)
    await page.run('history.back()')
    const back = await filed('凯尔希') && await page.run(front)
    await page.run(`${tab(STORY)}.click()`); await still(page)
    report('从“舰上”点去别人再后退，还是舰上那张；翻回介绍，还在读到的地方', address.endsWith('&s=舰上') && gone && newcomer.join() === `0,${STORY}` && back === '舰上' && Math.abs(await page.run(top) - 360) < 3 && !(await page.run('location.search')).includes('&s='), `${address}；${newcomer}；${back}；${await page.run(top)}`)

    await page.run(`${tab('乌萨斯')}.click()`); await still(page)
    const shut = async () => { await page.key('Escape'); await page.until(`!${VIEW}.file && !${VIEW}.frame`) }
    await shut()
    await page.run('history.back()'); const reopened = await filed('凯尔希')
    const again = await page.run(front)
    await shut()
    await page.run(`${VIEW}.face.get('凯尔希').link.click()`); await filed('凯尔希')
    report('按 Esc 收起以后再后退，还是乌萨斯那张；重新点开，回到介绍开头', reopened && again === '乌萨斯' && await page.run(front) === STORY && await page.run(top) === 0, `${again}、${await page.run(front)}、${await page.run(top)}`)

    for (const [name, steps] of [['凯尔希', 2], ['布丁', 1]]) {
      await page.size(1280, 720)
      await enter(page, at(name))
      await page.run(`${VIEW}.face.get(${JSON.stringify(name)}).link.focus()`)
      await page.key('Enter'); await filed(name); await sleep(200)
      const named = await page.run(`document.activeElement === ${VIEW}.inside.querySelector('h2')`)
      for (let i = 0; i < steps; i += 1) await page.key('Tab')
      const held = await page.run(`document.activeElement === ${LIST}`)
      await page.key('PageDown'); await sleep(500)
      report(`${name}：打开后焦点在名字上，再按 ${steps} 下 Tab 就到介绍，PageDown 往下翻`, named && held && await page.run(top) > 100, `${named}、${held}、${await page.run(top)}`)
    }
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },
}
