// 建筑里面的界面，各家都要过的自测。一家的 check_<代号>.mjs 写明自己是谁、几个人几条线、画面上的东西怎么找，就能直接用；只有自己特有的才另写。
// 样板是 check_rhine.mjs。
// 每一项还是真的鼠标、键盘、触摸。数字不信网页自己的数据，回到 research/factions/<国>.json 重新数一遍再比。
import { readFileSync } from 'node:fs'
import { cpus, loadavg } from 'node:os'
import { join } from 'node:path'
import { HERE, SITE, sleep } from './browser.mjs'

const PROJECT = join(HERE, '../..')
const read = path => JSON.parse(readFileSync(join(PROJECT, path)))
export const otherOf = (tie, name) => (tie.a === name ? tie.b : tie.a)
const pair = tie => [tie.a, tie.b].sort().join()

/**
 * 画面上的东西怎么找。v 是这一家 mount 交出来的那个对象。下面是默认的找法，照莱茵的类名写的；一家不一样的，在自己的 probe 里只改不一样的那几样。
 *   link(v, 名字)     点一下选中他、再点一下打开档案的那个链接；没有就是 null
 *   lines(v)          现在画着的关系线：{ a, b, button 那条线的按钮, hit 点得到的那条路径, said 读屏念的, strong 画粗了没有, drawn 真画出来了没有, hits 从几个人底下过 }
 *   said(v)           现在显着的那句概括 { title 谁和谁, text, box }；没有是 null
 *   filed(v, 名字)    档案完全打开了，写的是他
 *   name(v)           档案里他的名字那个元素；why(v) 他的介绍
 *   rows(v)           档案里每一行：{ link, name, summary, strong, nation 以外的人写着他是哪国的，自己人是 null }
 *   list(v)           会滚动的那个单子；putBack(v)、leave(v) 收起档案、退出去的按钮
 *   things(v)         现在看得见、不许互相压住的东西：[[叫什么, [左, 上, 右, 下], 'fixed' 或 'extra'], …]，fixed 是一直摆着的
 *   file(v)           档案占的框
 *   titled(v)         他的名字写在哪个框里；就写在档案那个框里的不用填
 *   covered(v, 框)    这句概括压住了哪几个不该压的人，返回名字
 *   progress(v)       每段动效走到几成：{ open: 0～1, … }，“改主意”那项逐帧看它跳没跳
 */
const PROBE = `{
  view: () => terra.orgs.current?.view ?? null,
  link: (v, name) => v.linkOf?.(name) ?? null,
  lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.hit.getTotalLength() > 4, hits: t.hits ?? 0 })),
  said: v => { const e = document.querySelector('.org .say.shown'); if (!e) return null; const r = e.getBoundingClientRect(); return { title: e.querySelector('b')?.textContent, text: e.querySelector('span')?.textContent, box: [r.left, r.top, r.right, r.bottom] } },
  filed: (v, name) => v.file === true && v.person === name && !v.frame,
  name: v => document.querySelector('.org .file h2'),
  why: v => document.querySelector('.org .who p')?.textContent,
  rows: v => [...document.querySelectorAll('.org .list a')].map(a => ({ link: a, name: a.querySelector('b').textContent, summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.closest('.beyond') ? a.querySelector('i')?.textContent ?? '' : null })),
  list: v => document.querySelector('.org .list'),
  putBack: v => document.querySelector('.org .ways a'),
  leave: v => document.querySelector('.org .ways a:last-child'),
  things: v => [],
  file: v => { const r = document.querySelector('.org .file').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] },
  covered: (v, box) => probe.things(v).filter(([, b]) => probe.hit(box, b, 2)).map(([name]) => name),
  progress: v => ({ open: v?.open?.value ?? 0 }),
  hit: (a, b, by = 0) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > by && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > by,
  boxOf: e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] },
}`

/** 注进页面的那一段：默认的找法，再盖上这一家自己的。自测、量帧率、定格都用它 */
export const probeSource = org => `window.probe = { ...(${PROBE}), ...(${org.probe ?? '{}'}) }`

/** 这一家的人和线，从关系文件里重新数的 */
export function factsOf(org) {
  const plan = read(`tools/site/orgs/${org.id}.json`)
  const source = read(`research/factions/${plan.place}.json`)
  const heads = Object.values(plan.sections ?? {}).map(s => s.head).filter(Boolean)
  const ours = new Set([...heads, ...Object.keys(plan.members ?? {})])
  const person = name => source.people.find(p => p.name === name)
  return {
    plan, source, heads, ours, person,
    placeName: read('site/data/atlas.json').places[plan.place].name,
    inside: source.ties.filter(t => ours.has(t.a) && ours.has(t.b)),
    outside: source.ties.filter(t => ours.has(t.a) !== ours.has(t.b)),
    of: (list, name) => list.filter(t => t.a === name || t.b === name),
  }
}

/** 一家自己写的自测也用得上的小工具 */
export function toolsFor(org) {
  const facts = factsOf(org)
  const { id, place } = facts.plan
  const HOME = `?n=${place}&o=${id}`
  const NEAR = `?n=${place}`
  const at = (name, file) => `${HOME}&p=${encodeURIComponent(name)}${file ? '&f=1' : ''}`
  const VIEW = 'terra.orgs.current.view'
  const still = page => page.until(`terra.stage.place === '${id}' && !terra.stage.moving && terra.orgs.current?.id === '${id}' && getComputedStyle(terra.orgs.current.root).opacity === '1' && !${VIEW}.frame`)
  const focused = page => page.run(`document.activeElement.getAttribute('aria-label') ?? document.activeElement.textContent`)
  const middle = (page, element) => page.run(`(() => { const e = ${element}, r = (e.querySelector('.hex') ?? e).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height * .4] })()`)
  const link = name => `probe.link(${VIEW}, ${JSON.stringify(name)})`
  return {
    ...facts, HOME, NEAR, VIEW, at, still, focused, middle, link,
    /** 从近景开一页；options 照 browser.mjs */
    open: (open, options = {}) => open(NEAR, { ...options, inject: probeSource(org) }),
    /** 直接打开这一家的某个地址，等它停稳 */
    async enter(page, address = HOME) {
      await page.send('Page.navigate', { url: 'about:blank' })
      await page.send('Page.navigate', { url: new URL(address, SITE).href })
      await page.until('window.terra')
      await still(page)
    },
    /** 近景停稳了，已经从里面退出来 */
    outsideAgain: page => page.until(`terra.stage.place === '${place}' && !terra.stage.moving`),
    /** 近景上这座建筑，真的点得到的一处 */
    door: page => page.run(`(() => { const e = [...terra.marks.marks.values()].find(m => m.kind === 'building' && m.place === '${id}').element, r = e.querySelector('.outline').getBoundingClientRect()
      for (let i = 0; i < 400; i += 1) { const x = r.x + r.width * ((.45 + i * .618) % 1), y = r.y + r.height * ((.45 + i * .383) % 1); if (e.contains(document.elementFromPoint(x, y))) return [x, y] } return null })()`),
    doorElement: `[...terra.marks.marks.values()].find(m => m.kind === 'building' && m.place === '${id}').element`,
    spotOf: (page, name) => middle(page, link(name)),
    /** 线上一点：真的点得到这条线的地方；点不到是 null */
    bondSpot: (page, a, b) => page.run(`(() => { const t = probe.lines(${VIEW}).find(t => [t.a, t.b].includes(${JSON.stringify(a)}) && [t.a, t.b].includes(${JSON.stringify(b)})), n = t.hit.getTotalLength(), box = t.hit.getScreenCTM()
      for (let i = 0; i < 40; i += 1) { const q = t.hit.getPointAtLength(n * ((.5 + i * .618) % 1)), p = new DOMPoint(q.x, q.y).matrixTransform(box); if (t.button.contains(document.elementFromPoint(p.x, p.y))) return [p.x, p.y] } return null })()`),
    show: (page, name, file = false) => page.run(`${VIEW}.show({ person: ${JSON.stringify(name)}, file: ${file} }, { instant: true })`),
    reached: async (page, address) => { await still(page); return decodeURIComponent(await page.run('location.search')) === decodeURIComponent(address) },
    async tabTo(page, test, limit = 80 + (org.first?.length ?? facts.ours.size)) {
      for (let i = 0; i < limit; i += 1) { await page.key('Tab'); if (await page.run(`Boolean((${test})(document.activeElement))`)) return true }
      return false
    },
    said: page => page.run(`probe.said(${VIEW})`),
  }
}

/**
 * 各家都要过的那几项。org 是：
 *   id 代号；short 打在每一项前面的短名；people、ties 应有几人、互相几条线（自己照名单写死，防着名单和数据一起错）
 *   hero 主要拿谁来试：有内部线、有以外的人；partner 和他有线、首屏点得到；other 和 partner 有线（键盘在档案里换成他）
 *   first 首屏就摆着、Tab 得到的人，不写就是全部；pointing 逐条指线时试哪几位，不写就是 first
 *   limits 每段动效一帧最多走几成，超了算跳：{ open: .08, … }，和 progress 的名字对应
 *   probe 见上；words 换几个字（人叫什么、建筑叫什么、档案怎么打开）
 *   quiet 减少动态那项点谁，touch 触屏那项 [点谁, 点他和谁的线]，roads 往外走哪几条 [[自己人, 外面的人], …]：都可以不写，自己挑
 *   resized、withoutWebgl 改完窗口、没有显卡画布时还要查什么，页面里的一段函数 v => 对不对
 *   perPerson(page, 名字, 画着的线, 工具) 逐个人看的时候这一家还要查什么，返回哪里不对；windowMore 每种窗口里还要查什么，页面里的一段函数 (v, wrong, name) => {}
 * 返回 { 名字: 自测 }，直接摊进自己的 tests。
 */
export function standardTests(org) {
  const t = toolsFor(org)
  const { VIEW, HOME, at, still, enter, reached, inside, outside, of, ours, plan, person, spotOf, focused } = t
  const words = { token: '牌', building: plan.city, open: '打开档案', numbers: `${org.people} 个人`, all: '每个人', partner: '他', other: '他', name: plan.name, ...org.words }
  const first = org.first ?? [...ours]
  const pointing = org.pointing ?? first
  const { hero, partner, other } = org
  for (const name of [hero, partner, other, ...first, ...pointing]) if (!ours.has(name)) throw new Error(`check_${org.id}.mjs 里写的“${name}”不在名单里`)
  const linked = (a, b) => inside.some(tie => pair(tie) === [a, b].sort().join())
  if (!linked(hero, partner) || !linked(partner, other)) throw new Error(`check_${org.id}.mjs：partner 要和 hero、other 都有线`)

  /** 逐个人点开，线、概括、档案和关系文件比。names 是比哪几位 */
  async function compare(page, names, report) {
    let bonds = 0
    let rows = 0
    for (const name of names) {
      const wrong = []
      await enter(page, at(name))
      const mine = of(inside, name)
      const lines = await page.run(`probe.lines(${VIEW}).map(({ button, hit, ...line }) => line)`)
      if (lines.map(pair).sort().join('|') !== mine.map(pair).sort().join('|')) wrong.push(`线 ${lines.length} 条，应 ${mine.length}`)
      for (const line of lines) {
        const real = mine.find(tie => pair(tie) === pair(line))
        if (!real || line.said !== `${line.a}和${line.b}：${real.summary}` || line.strong !== (real.strength === 1)) wrong.push(`${line.a}和${line.b}的概括或粗细不对`)
        if (!line.drawn) wrong.push(`${line.a}和${line.b}没画出来`)
        if (line.hits) wrong.push(`${line.a}和${line.b}从别人底下过`)
      }
      if (org.perPerson) wrong.push(...await org.perPerson(page, name, lines, t))
      await enter(page, at(name, true))
      const file = await page.run(`({ rows: probe.rows(${VIEW}).map(({ link, ...row }) => row), why: probe.why(${VIEW}) })`)
      const text = row => [row.name, row.summary, row.strong, row.nation ?? ''].join('|')
      const expect = (list, beyond) => of(list, name).map(tie => text({ name: otherOf(tie, name), summary: tie.summary, strong: tie.strength === 1, nation: beyond ? person(otherOf(tie, name)).nation : null })).sort().join('\n')
      if (file.rows.filter(r => r.nation === null).map(text).sort().join('\n') !== expect(inside)) wrong.push('档案上半截对不上')
      if (file.rows.filter(r => r.nation !== null).map(text).sort().join('\n') !== expect(outside, true)) wrong.push('档案下半截对不上')
      if (file.why !== person(name).why) wrong.push('介绍对不上')
      bonds += lines.length
      rows += file.rows.length
      if (wrong.length) report(name, false, wrong.join('；'))
    }
    return { bonds, rows }
  }

  /** 四种窗口里排版对不对。返回每种窗口哪里不对 */
  const layoutWrong = (page, names) => page.run(`(async () => {
    const v = ${VIEW}, wrong = [], hit = probe.hit
    const outside = b => b[0] < 0 || b[1] < 0 || b[2] > innerWidth || b[3] > innerHeight
    const button = (e, when, others) => { const own = probe.boxOf(e); if (own[0] < 0 || own[3] > innerHeight) wrong.push(when + '按钮出了窗口'); for (const [k, box] of others) if (hit(own, box)) wrong.push(when + '按钮压住' + k) }
    const apart = (when, list) => list.forEach(([k, b, kind], i) => { if (outside(b)) wrong.push(when + k + '出了窗口'); for (const [m, c, other] of list.slice(i + 1)) if ((when === '' || kind === 'extra' || other === 'extra') && hit(b, c)) wrong.push(when + k + '和' + m + '叠住') })
    v.show({}, { instant: true })
    for (const e of [probe.leave(v), probe.putBack(v)]) { const s = getComputedStyle(e); if (parseFloat(s.borderTopWidth) > 0 || (s.backgroundColor && s.backgroundColor !== 'rgba(0, 0, 0, 0)' && s.backgroundColor !== 'transparent')) wrong.push(e.textContent + '带了边框或底色') }
    apart('', probe.things(v)); button(probe.leave(v), '首屏', probe.things(v))
    for (const name of ${JSON.stringify(names)}) {
      v.show({ person: name }, { instant: true })
      const list = probe.things(v)
      apart(name + '：', list); button(probe.leave(v), name + '：', list)
      for (const line of probe.lines(v)) if (line.hits) wrong.push(name + '：' + line.a + '和' + line.b + '的线从别人底下过')
      v.show({ person: name, file: true }, { instant: true })
      for (const e of [probe.leave(v), probe.putBack(v)]) button(e, name + '的档案：', [['档案', probe.file(v)]])
      const h = probe.name(v); if (h.getBoundingClientRect().right > innerWidth || h.scrollWidth > h.clientWidth + 1) wrong.push(name + '的名字放不下')
      for (const { link } of probe.rows(v)) if (link.scrollWidth > link.clientWidth + 1) wrong.push(name + '的单子横着溢出')
      ;(${org.windowMore ?? '() => {}'})(v, wrong, name)
    }
    const small = new Set(); for (const e of v.root.querySelectorAll('b, i, em, span, a, p, h2, h3, li, button')) if (e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) && parseFloat(getComputedStyle(e).fontSize) < 12) small.add(e.textContent.slice(0, 8))
    if (small.size) wrong.push('字小于 12：' + [...small].join('、'))
    return [...new Set(wrong)]
  })()`)

  const click = async (page, element) => page.click(...await page.run(`(() => { const r = (${element}).getBoundingClientRect(); return [r.x + Math.min(20, r.width / 2), r.y + r.height / 2] })()`))

  return {
    async [`${org.short}（进出）：从${words.building}推进去，一层一层走，原路退出来`](open, report) {
      const page = await t.open(open)
      const door = await t.door(page)
      await page.move(...door); await sleep(350)
      report(`指到${words.building}，轮廓亮起来`, await page.run(`${t.doorElement}.classList.contains('lit')`))
      report('链接自己的框就是名字那一块', await page.run(`(() => { const r = ${t.doorElement}.getBoundingClientRect(), { scale, left, top } = terra.stage.frame('${plan.place}'), l = terra.orgs.orgs['${org.id}'].label; return Math.abs(r.left - l[0] * scale - left) < 1 && Math.abs(r.bottom - l[3] * scale - top) < 1 })()`))
      await page.click(...door)
      await still(page)
      report('点一下推进去', await reached(page, HOME) && await page.run('document.title') === `${plan.name}，泰拉`)
      await page.click(...await spotOf(page, hero))
      report(`点一块${words.token}，看他的关系`, await reached(page, at(hero)))
      await page.click(...await spotOf(page, hero))
      report(`再点一次，${words.open}`, await reached(page, at(hero, true)) && await page.run(`probe.filed(${VIEW}, ${JSON.stringify(hero)})`))
      await page.run('history.back()'); const one = await reached(page, at(hero))
      await page.run('history.back()'); const two = await reached(page, HOME)
      await page.run('history.forward()'); const three = await reached(page, at(hero))
      await page.run('history.forward()'); const four = await reached(page, at(hero, true))
      report('后退两步、前进两步都对得上', one && two && three && four)
      for (const [address, what] of [[at(hero, true), `${org.short} ${hero} 档案`], [at(hero), `${org.short} ${hero}`], [HOME, org.short]]) {
        await page.send('Page.reload'); await sleep(300); await page.until('window.terra')
        report(`刷新后还在：${what}`, await reached(page, address))
        await page.key('Escape'); if (address !== HOME) await still(page)
      }
      await t.outsideAgain(page); await sleep(150)
      report(`一次 Esc 退一层，最后回到${t.placeName}，焦点在${words.building}上`, await page.run('location.search') === t.NEAR && await focused(page) === `进入${plan.city}`)
      await sleep(800)
      report('退出来以后里面的画面看不见、点不到', await page.run(`[...document.querySelectorAll('.org')].every(o => o.inert && getComputedStyle(o).opacity === '0')`))
      await page.key('Enter'); await still(page)
      await click(page, `probe.leave(${VIEW})`)
      await t.outsideAgain(page)
      report(`“回到${t.placeName}”也退得出来`, true)
      const strange = page.requests.filter(url => !url.startsWith(SITE) && !/^(data|blob|about):/.test(url))
      report('没有往外要过东西，页面没有报错', !strange.length && !page.problems.length, [...strange, ...page.problems].join('；'))
    },

    async [`${org.short}（数）：${words.numbers}的线、概括、档案都和关系文件一致`](open, report) {
      const page = await t.open(open, { reducedMotion: true })
      await enter(page)
      const seen = await page.run(`[${VIEW}.data.people.length, ${VIEW}.data.ties.length]`)
      report('人和线', ours.size === org.people && inside.length === org.ties && seen[0] === org.people && seen[1] === org.ties, `关系文件里 ${ours.size} 人、${inside.length} 条，外面 ${outside.length} 条`)
      const pictures = await page.run(`(async () => { const bad = []; let count = 0; for (const level of terra.stage.inners.get('${org.id}').levels) for (const width of [1600, 2400, 3200]) { count += 1; try { const answer = await fetch(level.file + '-' + width + '.webp', { cache: 'no-store' }), bitmap = await createImageBitmap(await answer.blob()); if (bitmap.width !== width || bitmap.height !== width * .625) bad.push(level.file + width); bitmap.close() } catch (error) { bad.push(level.file + width + error.message) } } return { bad, count } })()`)
      report(`推进用的 ${pictures.count} 张图都打得开、尺寸对`, pictures.count >= 3 && !pictures.bad.length, pictures.bad.join('、'))
      const before = report.failed
      const { bonds, rows } = await compare(page, ours, report)
      report(words.all, report.failed === before && !page.problems.length, `线共 ${bonds} 条次，档案 ${rows} 行，逐条比过；${page.problems.join('；')}`)
    },

    async [`${org.short}（弄坏）：数据、线、按钮故意弄错一处，上面几项都报得出来`](open, report) {
      const [mine] = of(inside, hero)
      const [far] = of(outside, hero)
      const breaks = {
        一句概括换了字: `d => { d.ties.find(same).summary += '。' }`,
        少一条线: `d => { d.ties = d.ties.filter(t => !same(t)) }`,
        粗细反了: `d => { const t = d.ties.find(same); t.strength = t.strength === 1 ? 2 : 1 }`,
        ...(far ? { 以外的人少一行: `d => { d.outside = d.outside.filter(t => !(t.a === ${JSON.stringify(hero)} && t.b === ${JSON.stringify(otherOf(far, hero))})) }` } : {}),
      }
      const missed = []
      for (const [what, change] of Object.entries(breaks)) {
        const page = await t.open(open, { reducedMotion: true })
        await page.send('Page.addScriptToEvaluateOnNewDocument', { source: `{ const real = window.fetch, same = t => [t.a, t.b].sort().join() === ${JSON.stringify(pair(mine))}
          window.fetch = async (address, ...rest) => { const answer = await real(address, ...rest); if (!String(address).endsWith('data/orgs/${org.id}.json')) return answer; const d = await answer.json(); (${change})(d); return new Response(JSON.stringify(d)) } }` })
        let caught = 0
        await compare(page, [hero], (name, ok) => { if (!ok) caught += 1 })
        if (!caught) missed.push(what)
      }
      const page = await t.open(open)
      await enter(page)
      await page.run(`document.head.append(Object.assign(document.createElement('style'), { textContent: '.org .leave { border: 1px solid #fff !important; font-size: 9px !important }' }))`)
      const layout = await layoutWrong(page, [hero])
      if (!layout.some(w => w.includes('带了边框或底色')) || !layout.some(w => w.includes('字小于 12'))) missed.push('退回按钮带了边框、字太小')
      report(`弄坏 ${Object.keys(breaks).length + 1} 处，都报出来了`, !missed.length, missed.length ? `没报出来的：${missed.join('、')}` : [...Object.keys(breaks), '按钮带边框、字太小'].join('、'))
    },

    async [`${org.short}（指线）：指到线出那一句，不压牌不压脸`](open, report) {
      const page = await t.open(open)
      await enter(page)
      let tried = 0
      const wrong = []
      const away = await page.run(`[20, innerHeight / 2]`)
      for (const name of pointing) {
        await t.show(page, name); await still(page)
        for (const tie of of(inside, name)) {
          const spot = await t.bondSpot(page, tie.a, tie.b)
          tried += 1
          if (!spot) { wrong.push(`${tie.a}和${tie.b}指不到`); continue }
          await page.move(...away); await page.move(...spot)
          await page.until(`probe.said(${VIEW})?.text === ${JSON.stringify(tie.summary)}`, 900).catch(() => {})
          const said = await page.run(`(() => { const v = ${VIEW}, s = probe.said(v); if (!s) return null; const b = s.box; return { ...s, over: probe.covered(v, b), out: b[0] < 0 || b[1] < 0 || b[2] > innerWidth || b[3] > innerHeight } })()`)
          if (said?.text !== tie.summary) wrong.push(`${name}：${tie.a}和${tie.b}出的是“${said?.text}”`)
          if (said?.over.length || said?.out) wrong.push(`${name}：${tie.a}和${tie.b}的字压住${said.over}${said.out ? '出了窗口' : ''}`)
        }
      }
      report(`${words.pointing ?? `${pointing.length} 个人`}的 ${tried} 条线`, tried > 0 && !wrong.length, wrong.join('；'))
      await t.show(page, hero); await still(page)
      await page.move(...away); await page.move(...await spotOf(page, partner)); await sleep(300)
      report(`指着另一个人的${words.token}，也出两人之间那一句`, [`${hero}和${partner}`, `${partner}和${hero}`].includes((await t.said(page))?.title))
      await page.move(...away); await sleep(350)
      report('移开以后字没了', !await t.said(page))
      const blank = await page.run(`(() => { for (let x = .39; x < 1.35; x += .07) for (let y = .95; y > .1; y -= .023) { const at = [innerWidth * (x % 1), innerHeight * y], e = document.elementFromPoint(...at); if (e && terra.orgs.current.root.contains(e) && !e.closest('a, button')) return at } return null })()`)
      await page.click(...blank)
      report('点空处回到全图', await reached(page, HOME))
    },

    async [`${org.short}（键盘）：只用 Tab、Enter、Esc 走完全程`](open, report) {
      const page = await t.open(open)
      const isLink = name => `e => e === ${t.link(name)}`
      const toBuilding = await t.tabTo(page, `e => e === ${t.doorElement}`)
      await page.key('Enter'); await still(page)
      report(`Tab 到${words.building}，Enter 进去，焦点在${plan.name}上`, toBuilding && (await focused(page)).trim() === plan.name, await focused(page))
      const seen = new Set()
      const labels = []
      for (let i = 0; i < first.length + 4; i += 1) {
        await page.key('Tab')
        const name = await page.run(`${JSON.stringify(first)}.find(name => probe.link(${VIEW}, name) === document.activeElement) ?? null`)
        if (name) { seen.add(name); labels.push((await focused(page)).trim().slice(0, 20)) }
      }
      report(words.reach ?? `首屏 ${first.length} 个人都 Tab 得到`, first.every(name => seen.has(name)) && labels.every((label, i) => label.startsWith([...seen][i] ?? label)), labels.join('、'))
      const found = await t.tabTo(page, isLink(partner))
      await page.key('Enter'); const picked = await reached(page, at(partner))
      report(`Enter 选中${partner}，焦点还在${words.partner}身上`, found && picked && await page.run(`document.activeElement === ${t.link(partner)}`) && (await focused(page)).startsWith(partner))
      const line = await t.tabTo(page, `e => probe.lines(${VIEW}).some(t => t.button === e && [t.a, t.b].includes(${JSON.stringify(partner)}))`)
      const label = await focused(page); await sleep(200)
      const said = (await t.said(page))?.text
      report('Tab 到线，出概括', line && Boolean(said) && label.endsWith(said), label)
      await page.key('Escape'); await reached(page, HOME)
      await t.tabTo(page, isLink(partner)); await page.key('Enter'); await reached(page, at(partner))
      await page.key('Enter')
      const full = name => plan.fullNames?.[name] ?? name
      report(`再按 Enter ${words.open}，焦点落在名字上`, await reached(page, at(partner, true)) && await focused(page) === full(partner), await focused(page))
      const row = await t.tabTo(page, `e => probe.rows(${VIEW}).some(r => r.link === e && r.nation === null && r.name === ${JSON.stringify(other)})`, 4 + await page.run(`probe.rows(${VIEW}).findIndex(r => r.nation === null && r.name === ${JSON.stringify(other)})`))
      await page.key('Enter')
      report(`在单子里 Tab 到${other}，Enter 换成${words.other}的档案`, row && await reached(page, at(other, true)) && await focused(page) === full(other), await focused(page))
      // 关系太多、先收成“另外几人”的那几家：Tab 到它、按 Enter 展开，再往下走
      if (await page.run(`Boolean(document.querySelector('.org .unfold'))`)) {
        const folded = await t.tabTo(page, `e => e.classList.contains('unfold')`)
        await page.key('Enter')
        report('Tab 到“另外几人”，Enter 展开，焦点落在新露出来的人上', folded && await page.run(`!document.querySelector('.org .unfold') && probe.rows(${VIEW}).every(r => !r.link.parentElement.hidden) && probe.rows(${VIEW}).some(r => r.link === document.activeElement)`))
      }
      const count = await page.run(`probe.rows(${VIEW}).length`)
      let last = ''
      for (let i = 0; i < count + 3; i += 1) {
        await page.key('Tab')
        const now = await page.run(`probe.rows(${VIEW}).find(r => r.link === document.activeElement)?.name ?? ''`); if (now) last = now
        if (await page.run(`probe.rows(${VIEW}).at(-1).link === document.activeElement`)) break       // 到底了就停，不然会绕回开头
      }
      report('Tab 走到最后一行，单子跟着滚', await page.run(`(() => { const last = probe.rows(${VIEW}).at(-1), r = last.link.getBoundingClientRect(), b = probe.list(${VIEW}).getBoundingClientRect(); return last.name === ${JSON.stringify(last)} && r.bottom <= b.bottom + 1 && r.top >= b.top - 1 })()`), last)
      await page.key('Escape'); const relation = await reached(page, at(other))
      await page.key('Escape'); const home = await reached(page, HOME)
      await page.key('Escape'); await t.outsideAgain(page)
      report(`三次 Esc 退回${t.placeName}`, relation && home)
    },

    async [`${org.short}（改主意）：每段动到一半反悔，都从当前位置接着走`](open, report) {
      const page = await t.open(open)
      const limits = { open: .08, ...org.limits }
      const others = Object.keys(limits).filter(key => key !== 'open')
      await page.run(`terra.stage.fetchPictures('${org.id}'); terra.orgs.fetch('${org.id}').then(() => 1)`); await page.settled()
      // 记下每一帧：镜头离屋顶多高、每段动效走到几成。相邻两帧差太多就是跳了
      await page.run(`window.trace = []; (function look(time = 0) { requestAnimationFrame(look); const s = terra.stage, v = probe.view(); trace.push({ time, camera: s.inners.get('${org.id}').closeness(s.camera), ...(v ? probe.progress(v) : {}) }) })()`)
      const biggest = keys => page.run(`(() => { const most = {}; for (const key of ${JSON.stringify(keys)}) { most[key] = 0; for (let i = 2; i < trace.length; i += 1) { const dt = Math.max(1, Math.min(3, Math.max(trace[i].time - trace[i - 1].time, trace[i - 1].time - trace[i - 2].time) / 16.7)); most[key] = Math.max(most[key], Math.abs((trace[i][key] ?? 0) - (trace[i - 1][key] ?? 0)) / dt) } } return most })()`)
      const push = `${t.doorElement}.click()`
      await page.run(push); await still(page)
      const plain = await biggest(['camera', 'open'])
      await page.key('Escape'); await t.outsideAgain(page)
      await page.run('trace.length = 0')
      await page.run(push); await sleep(1100)
      await page.key('Escape'); await sleep(300)
      await page.run('history.back()'); await sleep(900); await page.run('history.forward()'); await sleep(250); await page.run('history.back()')
      await still(page)
      const changed = await biggest(['camera', 'open'])
      report('推到一半退、退到一半又进，来回三次，最后停在里面', await page.run('terra.stage.place') === org.id)
      report('镜头没有跳', changed.camera < plain.camera * 1.7 + .02, `每帧最多：直接推 ${plain.camera.toFixed(3)}，来回改 ${changed.camera.toFixed(3)}（对数高度）`)
      report('开场没有跳', plain.open > 0 && changed.open < limits.open, changed.open.toFixed(3))
      await page.click(...await spotOf(page, hero)); await still(page)
      await page.run('trace.length = 0')
      await page.click(...await spotOf(page, hero)); await sleep(350)
      await page.key('Escape'); await sleep(200)
      await page.run('history.back()'); await sleep(420)
      await page.run(`probe.putBack(${VIEW}).click()`); await sleep(120); await page.run('history.back()')
      await still(page)
      const files = await biggest(others)
      report(words.half ?? '档案打开到一半收起、收到一半又打开，最后是打开的', await page.run(`probe.filed(${VIEW}, ${JSON.stringify(hero)})`))
      report(words.smooth ?? '打开、收起都没有跳', others.length > 0 && Math.max(...others.map(key => files[key])) > 0 && others.every(key => files[key] < limits[key]), others.map(key => `${key} ${files[key].toFixed(3)}`).join('，'))
      // 每次换成现在这份单子里的某个人，不等它停稳
      for (const step of [0, 1, 0, 2, 1]) { await page.run(`(() => { const rows = probe.rows(${VIEW}).filter(r => r.nation === null); rows[${step} % rows.length]?.link.click() })()`); await sleep(180) }
      await still(page)
      const end = await page.run(`({ search: decodeURIComponent(location.search), person: ${VIEW}.person, filed: probe.filed(${VIEW}, ${VIEW}.person) })`)
      report(words.quick ?? '档案里飞快地换人，写的是最后点的那个人', end.filed && end.search.includes(`&p=${end.person}`), end.person)
      report('页面没有报错', !page.problems.length, page.problems.join('；'))
    },

    async [`${org.short}（去别国）：从档案走到${words.name}以外的人，再退回来`](open, report) {
      const page = await t.open(open)
      const places = read('site/data/atlas.json').places
      const idOf = Object.fromEntries(Object.entries(places).map(([id, p]) => [p.name, id]))
      const roads = org.roads ?? pickRoads({ outside, ours, person, places, idOf, place: plan.place })
      if (!roads.length) report('没有以外的人可以走', true, '名单里谁都没有外面的线')
      for (const [name, stranger] of roads) {
        const place = idOf[person(stranger).nation]
        const lit = places[place].people.some(p => p.name === stranger)
        await enter(page, at(name, true))
        const row = `probe.rows(${VIEW}).find(r => r.nation !== null && r.name === ${JSON.stringify(stranger)}).link`
        await page.run(`document.querySelector('.org .unfold')?.click()`)      // 收起来的先展开
        await page.run(`${row}.scrollIntoView({ block: 'center' })`); await sleep(120)
        await page.click(...await page.run(`(() => { const r = ${row}.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] })()`))
        await page.until(`terra.stage.place === '${place}' && !terra.stage.moving`); await page.settled(); await sleep(150)
        report(`${name}的档案 → ${stranger}`, !lit || await page.run(`terra.marks.active?.name`) === stranger, `${place}${lit ? '，他亮着' : ''}`)
        await page.run('history.back()')
        report('后退回到那份档案', await reached(page, at(name, true)) && await page.run(`probe.filed(${VIEW}, ${JSON.stringify(name)})`))
      }
      report('页面没有报错', !page.problems.length, page.problems.join('；'))
    },

    async [`${org.short}（减少动态、触屏、没有显卡画布）`](open, report) {
      const calm = await t.open(open, { reducedMotion: true })
      await calm.run(`window.flown = false; { const { stage } = terra, paint = stage.paint.bind(stage); stage.paint = () => { flown ||= Boolean(stage.flight); paint() } }`)
      const from = Date.now(); await calm.run(`${t.doorElement}.click()`); await still(calm)
      const took = Date.now() - from, busy = loadavg()[0] > cpus().length * .5, limit = busy ? 6000 : 1500      // 机器忙时取图和画都慢，1.5 秒会误报；空的时候 28 家都不到 1.3 秒。放宽是用户 2026-12-31 定的
      const quiet = org.quiet ?? partner
      await calm.click(...await spotOf(calm, quiet)); const picked = await reached(calm, at(quiet))
      await calm.click(...await spotOf(calm, quiet)); const filed = await reached(calm, at(quiet, true))
      report('减少动态效果：不推镜头，淡入进去，三层都到得了', !await calm.run('flown') && picked && filed && took < limit, `进去用了 ${took} 毫秒（含取图）${busy && took >= 1500 ? '；机器忙，按 6 秒算，要准数等空了单独跑' : ''}`)
      await calm.key('Escape'); await still(calm); await calm.key('Escape'); await still(calm); await calm.key('Escape')
      await t.outsideAgain(calm); await sleep(1000)
      report('减少动态效果：退得出来', await calm.run(`[...document.querySelectorAll('.org')].every(o => o.inert && getComputedStyle(o).opacity === '0')`) && !calm.problems.length, calm.problems.join('；'))

      const touch = await t.open(open, { touch: true })
      const [finger, toward] = org.touch ?? [partner, hero]
      await touch.tap(...await t.door(touch)); await still(touch)
      await touch.tap(...await spotOf(touch, finger)); const once = await reached(touch, at(finger))
      await touch.tap(...await t.bondSpot(touch, finger, toward)); await sleep(300)
      const said = (await t.said(touch))?.text
      await touch.tap(...await spotOf(touch, finger)); const twice = await reached(touch, at(finger, true))
      report(`触屏：点${words.building}、点${words.token}、点线出字、再点${words.token}${words.open}`, once && twice && said === of(inside, finger).find(tie => otherOf(tie, finger) === toward).summary, said)

      const plain = await t.open(open)
      await plain.send('Page.addScriptToEvaluateOnNewDocument', { source: `const get = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (kind, ...rest) { return kind.startsWith('webgl') ? null : get.call(this, kind, ...rest) }` })
      await enter(plain, at(hero, true))
      report('没有 WebGL：档案照样读得到', await plain.run(`probe.name(${VIEW}).checkVisibility({ opacityProperty: true, visibilityProperty: true }) && probe.rows(${VIEW}).length`) === of(inside, hero).length + of(outside, hero).length && await plain.run(`(${org.withoutWebgl ?? '() => true'})(${VIEW})`) && !plain.problems.length, plain.problems.join('；'))
    },

    async [`${org.short}（窗口）：${words.token}不叠、不出窗口，线不从别人底下过，字不小于 12`](open, report) {
      const page = await t.open(open)
      for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
        await page.size(width, height)
        await enter(page)
        const wrong = await layoutWrong(page, [...ours])
        report(`${width}×${height}`, !wrong.length, wrong.join('；'))
      }
      await page.size(1440, 900); await enter(page, at(partner, true)); await page.size(1200, 800); await sleep(250); await still(page)
      report('开着档案改窗口大小，字和盒子还对得上', await page.run(`(() => { const v = ${VIEW}, b = probe.file(v), h = probe.titled?.(v) ?? b, n = probe.boxOf(probe.name(v)); return b[2] <= innerWidth && b[0] >= 0 && n[0] >= h[0] - 1 && n[2] <= h[2] + 1 && (${org.resized ?? '() => true'})(v) })()`))
    },
  }
}

/** 挑三条往外走的路：一个别国、在那国近景里有头像的；一个别国、没有头像的；一个就在本国的。没有的就少几条 */
function pickRoads({ outside, ours, person, places, idOf, place }) {
  const kinds = [
    (home, shown) => home !== place && shown, (home, shown) => home !== place && !shown, (home, shown) => home === place && shown,
  ]
  return kinds.map(fits => {
    for (const tie of outside) {
      const [me, stranger] = ours.has(tie.a) ? [tie.a, tie.b] : [tie.b, tie.a]
      const home = idOf[person(stranger).nation]
      if (home && fits(home, places[home].people.some(p => p.name === stranger))) return [me, stranger]
    }
    return null
  }).filter(Boolean)
}
