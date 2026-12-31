// 零号公路界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { HERE, sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'routezero',
  short: '零号公路',
  people: 12,
  ties: 15,
  hero: '嘉辛塔',
  partner: '珊比',
  other: '伊娜拉',
  quiet: '乌露露',
  touch: ['珊比', '伊娜拉'],
  roads: [['时隙', '可露希尔'], ['时隙', '诗怀雅'], ['嘉辛塔', '莱伊'], ['时隙', '时隙的母亲']],
  limits: { open: .05, filed: .06 },
  words: { building: '终极大铁屯', token: '贴纸', open: '抽出信', partner: '她', other: '她', half: '信抽到一半收起、收到一半又抽，最后是打开的', smooth: '抽信、换信都没有跳', quick: '信里飞快地换人，写的是最后点的那个人' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    things: v => [...[...v.face.keys()].map(name => [name, v.faceBox(name), 'fixed']), ...v.tapes.map(([name, box]) => ['胶带“' + name + '”', box, 'fixed']), ['标题', v.boxOf(v.brand), 'fixed']],
    filed: (v, name) => v.file && v.person === name && v.content === name && v.filed.value === 1 && v.turned.value === 1 && !v.old,
    progress: v => ({ open: v.open.value, filed: v.filed.value }),
  }`,
  /** 谁变淡、哪几张照片变淡，和关系文件比 */
  async perPerson(page, name, lines, { inside, of, ours, plan, VIEW }) {
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.face].filter(([, f]) => f.pale.value === 1).map(([n]) => n), prints: [...v.print].filter(([, p]) => p.pale.value === 1).map(([k]) => k) } })()`)
    const wrong = []
    if (seen.pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的人是${seen.pale}`)
    const lit = new Set([...near].map(n => plan.members[n]))
    if (seen.prints.sort().join() !== [...Object.keys(plan.sections), 'south'].filter(k => !lit.has(k)).sort().join()) wrong.push(`变淡的照片是${seen.prints}`)
    return wrong
  },
  windowMore: `(v, wrong, name) => {
    const list = document.querySelector('.org .file .list'), sheet = probe.file(v)
    if (list.clientHeight < 200) wrong.push(name + '的信只露出 ' + list.clientHeight + ' 像素')
    const pitch = parseFloat(getComputedStyle(list.querySelector('.story')).lineHeight), first = list.firstChild.getBoundingClientRect().top
    for (const part of list.querySelectorAll('.story > *, li')) { const off = (part.getBoundingClientRect().top - first) % pitch; if (Math.min(off, pitch - off) > 1) { wrong.push(name + '的信里“' + part.textContent.slice(0, 6) + '”没写在横格上'); break } }
    if (sheet[0] < 0 || sheet[1] < 0 || sheet[2] > innerWidth || sheet[3] > innerHeight) wrong.push(name + '的信纸出了窗口')
    for (const q of list.querySelectorAll('q')) if (q.scrollWidth > q.clientWidth + 1) wrong.push(name + '的信里有一句原话放不下')
    const who = document.querySelector('.org .file .who').getBoundingClientRect(); if (who.bottom > sheet[3] + 1) wrong.push(name + '的介绍出了信纸')
  }`,
}

const t = toolsFor(org)
const PROJECT = join(HERE, '../..')
const read = path => readFileSync(join(PROJECT, path), 'utf8')
// 剧情原文里这几位用的是另一个称呼；利亚姆那句在嘉辛塔的档案里，是他写来的信
const CALLED = { 珊比: ['塔妮'], 时隙: ['阿梅利亚'], 亨特: ['塔妮父亲', 'From爸爸'], 麦迪森: ['塔妮母亲', 'From妈妈'], '利亚姆·坎贝尔': ['严厉的先生', '档案'], '米娅·坎贝尔': ['优雅的夫人'] }

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '珊比', back: '时隙' }),

  async '零号公路（原话）：信里每一句都在原文里，说话的人也对'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    const wrong = []
    let count = 0
    let skippedRaw = 0
    for (const name of t.ours) {
      await t.enter(page, t.at(name, true))
      const rows = await page.run(`[...document.querySelectorAll('.org .file .list li')].map(li => { const q = li.querySelector('q'), cite = q?.querySelector('cite')?.textContent ?? ''; return { name: li.querySelector('b').textContent, beyond: Boolean(li.closest('.beyond')), cite, text: q ? q.textContent.slice(cite.length) : null, font: q ? parseFloat(getComputedStyle(q).fontSize) : 99 } })`)
      for (const row of rows) {
        if (row.beyond) { if (row.text !== null) wrong.push(`${name}：以外的人不该有原话`); continue }
        const tie = t.inside.find(x => [x.a, x.b].includes(name) && [x.a, x.b].includes(row.name))
        const proof = tie.ev.find(e => e.q === row.text)
        count += 1
        if (!proof) { wrong.push(`${name}和${row.name}：“${row.text}”不在关系文件的摘录里`); continue }
        const rawPath = join(PROJECT, `research/raw/${proof.src}`)
        if (existsSync(rawPath)) {
          const line = read(`research/raw/${proof.src}`).split('\n').find(l => l.includes(row.text))
          if (!line) { wrong.push(`${name}和${row.name}：“${row.text}”不在 ${proof.src} 里`); continue }
        } else {
          skippedRaw += 1
        }
        const who = row.cite.split('对')[0]
        if (![name, row.name].includes(who)) wrong.push(`“${row.text}”写成${who}说的，他不是这两个人`)
        if (![who, ...(CALLED[who] ?? [])].includes(proof.who)) wrong.push(`“${row.text}”摘录里是${proof.who}说的，信上写${who}`)
        if (row.font < 13) wrong.push(`原话的字 ${row.font} 像素，太小`)
      }
    }
    const note = skippedRaw ? `本机无 research/raw/，跳过 ${skippedRaw} 处剧情原文对照` : ''
    report(`${count} 处原话（${t.inside.length} 段关系各两头）`, count === t.inside.length * 2 && !wrong.length, [...wrong, note].filter(Boolean).join('；'))
  },

  async '零号公路（另外几人）：键盘按开，焦点落在新露出来的人上，再按就换成他的信'(open, report) {
    const page = await t.open(open)
    await t.enter(page, t.at('珊比', true))
    const found = await t.tabTo(page, `e => e.classList.contains('unfold')`)
    await page.key('Enter')
    const first = await page.run(`document.activeElement.querySelector('b')?.textContent`)
    report('Tab 到“另外几人”，Enter 展开', found && first === '时隙' && await page.run(`!document.querySelector('.org .unfold') && [...document.querySelectorAll('.org .list li')].every(li => !li.hidden)`), first)
    await page.key('Enter')
    report('再按 Enter，换成时隙的信，焦点落在名字上', await t.reached(page, t.at('时隙', true)) && await t.focused(page) === '时隙', await t.focused(page))
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },

  async '零号公路（公路）：线和概括都不进公路，车停在南境跟前'(open, report) {
    const page = await t.open(open)
    const wrong = []
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.size(width, height); await t.enter(page)
      wrong.push(...await page.run(`(() => { const v = ${t.VIEW}, bad = []; for (const name of v.people.keys()) { v.show({ person: name }, { instant: true }); for (const line of v.tie.filter(t => !t.button.hidden)) { const n = line.core.getTotalLength(); for (let i = 0; i <= 20; i += 1) if (line.core.getPointAtLength(n * i / 20).y > v.foot) { bad.push('${width}：' + line.a + '和' + line.b + '的线进了公路'); break } } } v.show({}, { instant: true }); const car = v.jeep.getBoundingClientRect(), south = v.print.get('south').element.getBoundingClientRect(); if (car.right < south.left || car.left > south.right) bad.push('${width}：车没停在南境跟前'); return bad })()`))
    }
    report('四种窗口', !wrong.length, wrong.join('；'))
  },

  async '零号公路（小车）：真开进来，半路退出和打开信都停在原地，直接打开就是停好的'(open, report) {
    const page = await t.open(open)
    const DRIVE = `${t.VIEW}.drive`
    await page.run(`${t.doorElement}.click(); 1`)
    await page.until(`terra.orgs.current && ${DRIVE}.state === 'moving' && ${DRIVE}.time > .55`, 15000)
    const going = await page.run(`(() => { const d = ${DRIVE}; return { smoke: d.puffs.length, hidden: d.car.style.visibility, images: Boolean(d.images) } })()`)
    report('半路上：在放序列，冒着烟，停好的那张图还没露出来', going.smoke > 3 && going.hidden === 'hidden' && going.images, JSON.stringify(going))
    await page.run(`probe.leave(${t.VIEW}).click(); window.cut = ${DRIVE}.time; window.kept = ${DRIVE}; 1`)
    await sleep(400)
    const cut = await page.run('({ at: cut, now: kept.time, state: kept.state, smoke: kept.puffs.length })')
    report('半路退出：车停在当时的位置，不倒放也不往前，烟散了', cut.state === 'held' && Math.abs(cut.now - cut.at) < .05 && cut.smoke === 0, JSON.stringify(cut))
    await page.until('!terra.stage.moving && terra.orgs.current?.view.drive !== kept', 8000)      // 旧的那份拆了；焦点落回建筑时会提前搭一份新的，所以不能等“什么都没有”
    await page.run(`${t.doorElement}.click(); 1`)
    await page.until(`terra.orgs.current && ${DRIVE}.state === 'moving' && ${DRIVE}.time > .55`, 15000)
    await page.run(`${t.VIEW}.show({ person: '珊比', file: true }); window.cut = ${DRIVE}.time; 1`)
    await page.until(`${t.VIEW}.filed.value === 1`, 5000)
    const read = await page.run(`({ gone: ${DRIVE}.images === null, at: cut, now: ${DRIVE}.time })`)
    report('半路打开信：停住，沉下去以后才摆成停好的', read.gone && read.now - read.at < .05, JSON.stringify(read))
    await page.run(`${t.VIEW}.show({ person: null, file: false }); 1`)
    await page.until(`!${t.VIEW}.frame`, 8000)
    report('收起信：车停好了，没有烟，画面不再一直转', await page.run(`(() => { const d = ${DRIVE}; return d.state === 'parked' && !d.puffs.length && d.car.style.visibility === '' && !${t.VIEW}.frame })()`))
    const calm = await t.open(open, { reducedMotion: true })
    await t.enter(calm)
    const still = await calm.run(`(() => { const d = ${DRIVE}, box = d.car.getBoundingClientRect(); return { state: d.state, smoke: d.puffs.length, time: d.time, wide: box.width } })()`)
    report('减少动态效果：一打开就停好，没有烟', still.state === 'parked' && !still.smoke && still.time === 0 && still.wide > 100, JSON.stringify(still))
    report('页面没有报错', !page.problems.length && !calm.problems.length, [...page.problems, ...calm.problems].join('；'))
  },
}
