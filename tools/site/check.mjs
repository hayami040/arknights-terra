// 从头到尾自测一遍，全部用真的鼠标、键盘、触摸去操作。用法（先起本机服务）：
//   node tools/site/check.mjs            全跑，几项同时跑
//   node tools/site/check.mjs 数量 键盘   只跑名字里带这些字的；写一家的代号（如 rhine）就跑那一家的全部
//   node tools/site/check.mjs --map      只跑地图自己的，不跑各家建筑里面的
//   node tools/site/check.mjs --serial   一项一项跑，查问题时用（可以和名字一起写）
// 会自己排队：全机同时最多 2 份自测，前面有人就等（规矩在 line.sh）。
// 每项打一行“过”或“没过”，不管谁先跑完都按固定的顺序打；有没过的，退出码是 1。
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { closeBrowser, HERE, openPage, SITE, sleep } from './browser.mjs'
import { lineUp } from './line.mjs'

await lineUp('test')

const PROJECT = join(HERE, '../..')
const atlas = JSON.parse(readFileSync(join(PROJECT, 'site/data/atlas.json')))
const WIDTHS = [1600, 2400, 3200]        // 和 site/js/pictures.js、build_images.sh 里的三档一样
const NEAR = Object.keys(atlas.places).filter(id => id !== 'terra')
const only = process.argv.slice(2).filter(word => !word.startsWith('--'))
const flags = process.argv.slice(2).filter(word => word.startsWith('--'))
const AT_ONCE = flags.includes('--serial') ? 1 : 6         // 几项同时跑

/** 每项自测有自己的一份记录：说的话先攒着，report.failed 是这一项到现在有几个没过 */
function newReport() {
  const report = (name, ok, detail = '') => {
    if (!ok) report.failed += 1
    report.note(`${ok ? '  过  ' : '没过 '} ${name}${detail ? `：${detail}` : ''}`)
  }
  return Object.assign(report, { failed: 0, lines: [], note: line => report.lines.push(line) })
}

// ---------- 页面里用的小工具 ----------

const HELPERS = `window.check = {
  marks: test => [...terra.marks.marks.values()].filter(test),
  /** 屏幕上真的点得到这个热点的一个位置；点不到返回 null */
  spot(mark) {
    const { scale, left, top } = terra.stage.frame(terra.stage.place)
    const toScreen = (x, y) => [x * scale + left, y * scale + top]
    const candidates = []
    if (mark.kind === 'tie') {
      const line = mark.element.querySelector('.hit'), length = line.getTotalLength()
      for (let i = 1; i < 60; i += 1) { const p = line.getPointAtLength(length * i / 60); candidates.push(toScreen(p.x, p.y)) }
      candidates.sort((a, b) => Math.hypot(a[0] - innerWidth / 2, a[1] - innerHeight / 2) - Math.hypot(b[0] - innerWidth / 2, b[1] - innerHeight / 2))
    } else if (mark.kind === 'nation') {
      const box = mark.element.querySelector('.area').getBBox()
      for (let i = 1; i < 24; i += 1) for (let j = 1; j < 24; j += 1) candidates.push(toScreen(box.x + box.width * i / 24, box.y + box.height * j / 24))
    } else {
      const box = mark.element.getBoundingClientRect(); candidates.push([box.x + box.width / 2, box.y + box.height * .4])
    }
    return candidates.find(([x, y]) => x > 0 && y > 0 && x < innerWidth && y < innerHeight && mark.element.contains(document.elementFromPoint(x, y))) ?? null
  },
  place: () => terra.stage.place + (terra.stage.moving ? '（在路上）' : ''),
  focused: () => { const it = document.activeElement; return it.getAttribute('aria-label') ?? (it.tagName === 'H1' ? it.textContent : it.tagName) },
}`

/** 开一页。opened 记着这一项自测开过哪些页，跑完或跑到一半出错都由它来关 */
const openIn = opened => async (address = '', options = {}) => {
  const page = await openPage(options)
  opened.push(page)
  await page.send('Page.addScriptToEvaluateOnNewDocument', { source: `addEventListener('DOMContentLoaded', () => { ${HELPERS} })` })
  if (options.inject) await page.send('Page.addScriptToEvaluateOnNewDocument', { source: options.inject })
  await page.goto(address)
  return page
}
const spotOf = (page, test) => page.run(`check.spot(check.marks(m => ${test})[0])`)
const middleOf = (page, selector) => page.run(`(() => { const r = document.querySelector('${selector}').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] })()`)
const mouse = (page, type, [x, y], more = {}) => page.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', buttons: type === 'mouseReleased' ? 0 : 1, clickCount: 1, ...more })
async function doubleClick(page, spot, gap = 120) {
  await page.click(...spot)
  await sleep(gap)
  for (const type of ['mousePressed', 'mouseReleased']) await mouse(page, type, spot, { clickCount: 2 })
}
const tabTo = async (page, label, limit = 120) => {
  for (let i = 0; i < limit; i += 1) {
    await page.key('Tab')
    if ((await page.run('check.focused()')).startsWith(label)) return true
  }
  return false
}
const captionShown = page => page.run(`Boolean(document.querySelector('.caption.shown'))`)
const arriveAt = async (page, place) => { await page.until(`terra.stage.place === '${place}' && !terra.stage.moving`); await page.settled() }
const stopped = async page => { await page.until('!terra.stage.moving'); await sleep(200) }

// ---------- 各项 ----------

const tests = {
  async '数量：势力、人、线、概括'(open, report) {
    const page = await open()
    report('远景能点的势力', await page.run(`check.marks(m => m.kind === 'nation').length`) === 20, '20 个')
    const unreachable = await page.run(`check.marks(m => m.kind === 'nation' && !check.spot(m)).map(m => m.place)`)
    report('每个势力都有真点得到的地方', !unreachable.length, unreachable.join('、'))
    const farPeople = await page.run(`check.marks(m => m.kind === 'person' && check.spot(m)).length`)
    const farTies = await page.run(`check.marks(m => m.kind === 'tie').length`)
    report('远景的人和线', farPeople === 32 && farTies === 20, `${farPeople} 人，${farTies} 条线`)
    let people = 0
    let ties = 0
    let checkedBoxes = 0
    const before = report.failed
    for (const place of NEAR) {
      const boxFile = join(PROJECT, `out/near/${place}/boxes.json`)
      const source = existsSync(boxFile) ? JSON.parse(readFileSync(boxFile)) : null
      const own = atlas.places[place]
      const heads = source ? source.box.filter(b => b.kind === '头像').map(b => b.name) : own.people.map(p => p.name)
      const expectedLines = source ? source.line : own.ties
      if (source) checkedBoxes += 1
      await page.goto(`?n=${place}`)
      const shown = await page.run(`({
        people: check.marks(m => m.kind === 'person' && check.spot(m)).map(m => m.name),
        ties: check.marks(m => m.kind === 'tie').map(m => ({ a: m.tie.a, b: m.tie.b, summary: m.tie.summary, path: m.element.querySelector('.hit').getAttribute('d'), lit: m.element.querySelector('.core').getAttribute('d').length > 20, reachable: Boolean(check.spot(m)) })),
      })`)
      const wrong = []
      if ([...shown.people].sort().join() !== [...heads].sort().join()) wrong.push(`人对不上 ${shown.people.length}/${heads.length}`)
      if (shown.ties.length !== expectedLines.length) wrong.push(`线对不上 ${shown.ties.length}/${expectedLines.length}`)
      for (const line of expectedLines) {
        const tie = shown.ties.find(t => t.a === line.a && t.b === line.b)
        if (source) {
          const drawn = tie?.path.slice(1).split('L').map(p => p.split(' ').map(Number)) ?? []
          const off = drawn.length === line.points.length ? Math.max(...drawn.map(([x, y], i) => Math.hypot(x - line.points[i][0], y - line.points[i][1]))) : Infinity
          if (off > 1) wrong.push(`${line.a}和${line.b}走向差 ${off}`)
        }
        if (!tie?.summary) wrong.push(`${line.a}和${line.b}没有概括`)
        if (!tie?.lit) wrong.push(`${line.a}和${line.b}亮不起来`)
        if (!tie?.reachable) wrong.push(`${line.a}和${line.b}鼠标指不到`)
      }
      people += shown.people.length
      ties += shown.ties.length
      if (wrong.length) report(atlas.places[place].name, false, wrong.join('；'))
    }
    const basis = checkedBoxes === NEAR.length
      ? '和 boxes.json 逐条对过，走向最多差不到 1 个图上像素（取整）'
      : '和 atlas.json 逐条对过（本机无 out/，跳过 boxes.json 走向对照）'
    report('二十国近景', report.failed === before, `共 ${people} 人、${ties} 条线，${basis}`)
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },

  async '图：每一张都取得到、解得开、尺寸对'(open, report) {
    const page = await open()
    const files = ['terra', ...NEAR].flatMap(place => ['final', 'base'].flatMap(kind => WIDTHS.map(width => ({ address: `img/${place}/${kind}-${width}.webp`, width }))))
    const bad = await page.run(`(async () => {
      const bad = []
      for (const { address, width } of ${JSON.stringify(files)}) {
        try {
          const response = await fetch(address, { cache: 'no-store' })
          if (!response.ok) throw new Error(response.status)
          const bitmap = await createImageBitmap(await response.blob())
          const height = Math.round(width * terra.atlas.size[1] / terra.atlas.size[0])
          if (bitmap.width !== width || bitmap.height !== height) bad.push(address + ' 是 ' + bitmap.width + '×' + bitmap.height)
          bitmap.close()
        } catch (error) { bad.push(address + ' ' + error.message) }
      }
      return bad
    })()`)
    report(`${files.length} 张图`, files.length === 126 && !bad.length, bad.join('；'))
  },

  async '进出：二十国逐个用鼠标点进去、按 Esc 退出来'(open, report) {
    const page = await open()
    const before = report.failed
    for (const place of NEAR) {
      const spot = await spotOf(page, `m.kind === 'nation' && m.place === '${place}'`)
      await page.click(...spot)
      await arriveAt(page, place)
      const inside = await page.run(`[location.search, document.title].join(' ')`)
      await page.key('Escape')
      await arriveAt(page, 'terra')
      const home = await page.run('location.search')
      if (inside !== `?n=${place} ${atlas.places[place].name}，泰拉` || home) report(atlas.places[place].name, false, `${inside} → ${home}`)
    }
    report('二十国都进得去、退得出，地址和标题跟着变', report.failed === before && !page.problems.length, page.problems.join('；'))
  },

  async '地址：后退、前进、刷新、不认识的国名'(open, report) {
    const page = await open('?n=yan')
    await page.key('Escape'); await arriveAt(page, 'terra')
    await page.click(...await spotOf(page, `m.kind === 'nation' && m.place === 'sami'`)); await arriveAt(page, 'sami')
    await page.run('history.back()'); await arriveAt(page, 'terra')
    await page.run('history.back()'); await arriveAt(page, 'yan')
    await page.run('history.forward()'); await arriveAt(page, 'terra')
    await page.run('history.forward()'); await arriveAt(page, 'sami')
    report('后退两步、前进两步都对得上', await page.run('location.search') === '?n=sami')
    await page.send('Page.reload'); await sleep(300); await page.until('window.check && window.terra'); await page.settled()
    report('刷新后还在那一国', await page.run('check.place()') === 'sami')
    await page.goto('?n=siracusa&p=' + encodeURIComponent('拉普兰德')); await sleep(300)
    report('直接打开带人的地址，他亮着', await page.run(`document.querySelectorAll('.tie.lit').length`) === atlas.places.siracusa.ties.filter(t => [t.a, t.b].includes('拉普兰德')).length)
    await page.goto('?n=nowhere')
    report('不认识的国名当泰拉', await page.run('check.place()') === 'terra')
  },

  async '等图（建筑）：里面的图没到齐，先停在近景写着正在打开，中途可以不去'(open, report) {
    const page = await open('?n=yan')
    const click = () => page.run(`document.querySelector('.building[href*="o=lungmen"]').click()`)
    const hint = `document.querySelector('.opening.shown')?.firstElementChild.textContent`
    await page.send('Fetch.enable', { patterns: [{ urlPattern: '*/orgs/lungmen/img/street-*' }] })      // 街景那张扣着不给
    await click()
    await page.until(hint)
    await sleep(1500)
    report('停在近景，写着正在打开哪一家', await page.run(`terra.stage.place === 'yan' && !terra.stage.moving && ${hint}`) === '正在打开龙门')
    report('提示在画面里，几个到了几个写得出来', await page.run(`(() => { const e = document.querySelector('.opening'), r = e.getBoundingClientRect(); return r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && /^\\d+\\/\\d+$/.test(e.lastElementChild.textContent) })()`))
    await sleep(13000)
    report('图一直不到就一直等，不推进去看空画面', await page.run(`terra.stage.place === 'yan' && !terra.stage.moving && ${hint}`) === '正在打开龙门')
    await page.key('Escape')
    await sleep(300)
    report('按 Esc 就不去了，近景照旧', await page.run(`location.search === '?n=yan' && !(${hint}) && document.querySelectorAll('.building').length > 0 && !document.querySelector('.back').hidden`))
    await click()
    await page.until(hint)
    await page.send('Fetch.disable')     // 放行
    await page.until(`terra.stage.place === 'lungmen' && !terra.stage.moving && terra.orgs.current && getComputedStyle(terra.orgs.current.root).opacity === '1'`)
    report('图一到就推进去，提示收起', !await page.run(hint))
  },

  async '直接打开（建筑）：焦点不落在里面，不多一圈框'(open, report) {
    const orgs = JSON.parse(readFileSync(join(PROJECT, 'site/data/orgs.json')))
    const page = await open()
    const wrong = []
    for (const [id, { place }] of Object.entries(orgs)) {
      await page.send('Page.navigate', { url: new URL(`?n=${place}&o=${id}`, SITE).href })
      await page.until(`window.terra && terra.stage.place === '${id}'`)
      await page.until(`terra.orgs.current?.id === '${id}' && getComputedStyle(terra.orgs.current.root).opacity === '1' && !terra.orgs.current.view.frame`)
      const at = await page.run('check.focused()')
      if (at !== 'BODY') wrong.push(`${orgs[id].city}落在${at}`)
    }
    report(`${Object.keys(orgs).length} 家逐个直接打开`, !wrong.length, wrong.join('；'))
  },

  async '地址（翻张）：一份档案分好几张时，翻到哪张写进地址，后退直接离开档案'(open, report) {
    // 莱茵的档案只有一张，借它的壳试：看地址、历史和交给画面的 sheet 对不对
    const page = await open('?n=columbia')
    const file = '?n=columbia&o=rhine&p=赫默&f=1'
    const still = () => page.until(`terra.stage.place === 'rhine' && !terra.stage.moving && terra.orgs.id === 'rhine' && !terra.orgs.current.view.frame`)
    const now = () => page.run(`[decodeURIComponent(location.search), history.length, terra.orgs.state?.sheet ?? null]`)
    const click = sheet => page.run(`{ const a = document.createElement('a'); a.href = terra.orgs.current.view.href({ person: '赫默', file: true${sheet ? `, sheet: '${sheet}'` : ''} }); terra.orgs.current.root.append(a); a.click(); a.remove() }`)
    const visit = async address => { await page.run(`history.pushState(null, '', ${JSON.stringify(address)}); dispatchEvent(new PopStateEvent('popstate'))`); await still() }
    await visit('?n=columbia&o=rhine&p=赫默')
    await click(); await still()
    const [first, length] = await now()
    await click('乌萨斯'); await click('炎'); await still()
    const turned = await now()
    report('翻两张：地址跟着变，历史一条没多，画面收到的是最后那张', first === file && turned[0] === `${file}&s=炎` && turned[1] === length && turned[2] === '炎', turned.join('，'))
    await page.send('Page.reload'); await sleep(300); await page.until('window.terra'); await still()
    report('刷新后还是那一张', (await now())[2] === '炎')
    await page.run('history.back()'); await still()
    const back = await now()
    report('后退一步就离开档案', back[0] === '?n=columbia&o=rhine&p=赫默' && back[2] === null, back[0])
    await page.run('history.forward()'); await still(); await page.key('Escape'); await still()
    report('Esc 照旧退一层', (await now())[0] === '?n=columbia&o=rhine&p=赫默' && !page.problems.length, page.problems.join('；'))
  },

  async '串起来（线）：从一国顺着线走到另一国'(open, report) {
    const page = await open()
    const before = report.failed
    const roads = NEAR.flatMap(from => atlas.places[from].ties.filter(t => t.home).map(t => ({ from, ...t })))
    for (const { from, a, b, home } of roads) {
      await page.goto(`?n=${from}`)
      await page.click(...await spotOf(page, `m.kind === 'tie' && m.tie.a === '${a}' && m.tie.b === '${b}'`))
      await arriveAt(page, home)
      const focused = await page.run('check.focused()')
      const lit = await page.run(`document.querySelectorAll('.tie.lit').length`)
      const expected = atlas.places[home].ties.filter(t => t.a === b || t.b === b).length
      if (focused !== b || lit !== expected) report(`${a} → ${b}`, false, `焦点在${focused}，亮 ${lit} 条，应 ${expected} 条`)
    }
    report(`${roads.length} 条朝画外的线都走得到，到了以后那个人亮着`, report.failed === before && !page.problems.length, page.problems.join('；'))
  },

  async '串起来（人）：从远景点人进去，再退回来'(open, report) {
    const page = await open()
    const before = report.failed
    for (const { name, home } of atlas.places.terra.people) {
      await page.goto('')
      await page.click(...await spotOf(page, `m.kind === 'person' && m.name === '${name}'`))
      await arriveAt(page, home)
      if (await page.run('check.focused()') !== name) report(name, false)
      await page.key('Escape'); await arriveAt(page, 'terra')
      const back = await page.run('check.focused()')
      if (!back.startsWith(name)) report(`${name}退回来`, false, back)
    }
    report('远景 32 个人点了都进到他那一国，退回来焦点还在他身上', report.failed === before && !page.problems.length, page.problems.join('；'))
  },

  async '键盘：只用 Tab、Enter、Esc'(open, report) {
    const page = await open()
    const seen = []
    const tabUntil = (label, limit) => tabTo(page, label, limit)
    for (const [place, person, line] of [['victoria', '风笛', '风笛和'], ['kazdel', 'W', 'W和'], ['ursus', '塔露拉', '塔露拉和']]) {
      const { name } = atlas.places[place]
      if (!await tabUntil(name)) return report(`Tab 到${name}`, false)
      await page.key('Enter'); await arriveAt(page, place)
      const landed = await page.run('check.focused()')
      if (!await tabUntil(person)) return report(`Tab 到${person}`, false)
      const lit = await page.run(`document.querySelectorAll('.tie.lit').length`)
      const reachedLine = await tabUntil(line, 12)
      const caption = await page.run(`[document.querySelector('.caption.shown span')?.textContent, check.focused()]`)
      seen.push(`${name}（进去后焦点在“${landed}”）${person}亮 ${lit} 条，读到“${caption[1]}”`)
      report(`${name}：到人、到线、出字`, landed === name && lit > 0 && reachedLine && caption[1].includes(caption[0]), seen.at(-1))
      await page.key('Escape'); await arriveAt(page, 'terra')
      const back = await page.run('check.focused()')
      report(`从${name}退回来焦点在它上面`, back === name, back)
    }
    await page.goto('')
    const order = []
    for (let i = 0; i < 74; i += 1) { await page.key('Tab'); order.push(await page.run('check.focused()')) }
    report('远景 Tab 走得到 20 个势力、32 个人、20 条线', new Set(order.slice(0, 72)).size === 72, `${new Set(order.slice(0, 72)).size} 个不重样`)
    await tabUntil('炎'); await page.key('Enter'); await arriveAt(page, 'yan')
    await page.key('Tab', 8)
    report('近景里 Shift+Tab 到得了“回到泰拉”', (await page.run('document.activeElement.className')).includes('back'))
  },

  async '中途改主意：镜头接着走，不跳'(open, report) {
    const page = await open()
    // 每一帧记下镜头，算相邻两帧画面动了多少；改主意那一刻不能比平时动得更猛
    // 时间记画面自己用的那一格（浏览器给的帧时间），不看钟：机器忙的时候两者能差几十毫秒，好好的也会算成跳
    await page.run(`(() => { const { stage } = terra; const tick = stage.tick.bind(stage); window.trace = []
      stage.tick = time => { tick(time); const c = stage.camera; trace.push([time, c.h, c.x, c.y]) } })()`)
    const biggestStep = `(() => { let most = 0; for (let i = 1; i < trace.length; i += 1) { const gone = trace[i][0] - trace[i - 1][0]; if (gone <= 0) continue; const dt = Math.max(8, Math.min(42, gone)); const [a, b] = [trace[i - 1], trace[i]];
      most = Math.max(most, (Math.abs(Math.log(b[1] / a[1])) + Math.hypot(b[2] - a[2], b[3] - a[3]) / b[1]) / dt * 16.7) } return most })()`
    await page.run(`for (const id of ['yan', 'victoria', 'ursus', 'sargon', 'leithanien']) terra.stage.fetchPictures(id)`); await page.settled()
    await page.click(...await spotOf(page, `m.kind === 'nation' && m.place === 'yan'`)); await arriveAt(page, 'yan')
    const plain = await page.run(biggestStep)
    await page.key('Escape'); await arriveAt(page, 'terra')
    await page.run('trace.length = 0')
    await page.click(...await spotOf(page, `m.kind === 'nation' && m.place === 'yan'`))
    await sleep(650); await page.key('Escape'); await sleep(350)
    await page.run('history.back()'); await sleep(300); await page.key('Escape'); await sleep(450)
    // 半路上点另一国：点远景里萨尔贡现在所在的位置
    // 这时镜头还在动：挑画面里露得最多的那一国（炎以外），点它正中间
    const target = await page.run(`(() => {
      const probe = document.createElement('canvas').getContext('2d')
      const areas = terra.atlas.places.terra.nations.filter(n => n.id !== 'yan').map(n => ({ id: n.id, path: new Path2D(n.area), inside: [] }))
      for (let y = 10; y < innerHeight; y += 12) for (let x = 10; x < innerWidth; x += 12) {
        const at = terra.stage.screenToFar(x, y)
        if (at) for (const area of areas) if (probe.isPointInPath(area.path, ...at)) area.inside.push([x, y])
      }
      const { id, inside } = areas.sort((a, b) => b.inside.length - a.inside.length)[0]
      return { id, at: inside[Math.floor(inside.length / 2)] }
    })()`)
    await page.click(...target.at)
    const redirected = await page.run('terra.stage.place')
    await arriveAt(page, redirected)
    const changed = await page.run(biggestStep)
    report('改了四次主意，最后停在后点的那一国', redirected === target.id, redirected)
    report('改主意时每帧动的幅度', changed < plain * 1.6 + .02, `直接飞最大 ${plain.toFixed(3)}，改主意最大 ${changed.toFixed(3)}（对数高度加平移，每 16.7 毫秒）`)
  },

  async '双击（人）：第二下不算，不会走错地方'(open, report) {
    const page = await open()
    const before = report.failed
    for (const { name, home } of atlas.places.terra.people) {
      await page.goto('')
      await doubleClick(page, await spotOf(page, `m.kind === 'person' && m.name === '${name}'`)); await stopped(page)
      const ended = await page.run(`terra.stage.place + ' ' + check.focused()`)
      if (ended !== `${home} ${name}`) report(`双击${name}`, false, ended)
    }
    report('远景 32 个人', report.failed === before && !page.problems.length, page.problems.join('；'))
  },

  async '双击（线、按钮）：第二下不算，不会走错地方'(open, report) {
    const page = await open()
    let before = report.failed
    for (const from of NEAR) {
      for (const { a, b, home } of atlas.places[from].ties.filter(t => t.home)) {
        await page.goto(`?n=${from}`)
        await doubleClick(page, await spotOf(page, `m.kind === 'tie' && m.tie.a === '${a}' && m.tie.b === '${b}'`)); await stopped(page)
        const ended = await page.run(`terra.stage.place + ' ' + check.focused()`)
        if (ended !== `${home} ${b}`) report(`双击${a} → ${b}`, false, ended)
      }
    }
    report('朝画外的线', report.failed === before)
    before = report.failed
    for (const place of NEAR) {
      await page.goto(`?n=${place}`)
      await doubleClick(page, await middleOf(page, '.back')); await stopped(page)
      const ended = await page.run('terra.stage.place')
      if (ended !== 'terra') report(`${atlas.places[place].name}双击“回到泰拉”`, false, ended)
    }
    report('二十国的“回到泰拉”', report.failed === before && !page.problems.length, page.problems.join('；'))
  },

  async '早点：头像刚看得清、镜头还没停稳就点，停稳后他亮着'(open, report) {
    const page = await open()
    const before = report.failed
    let tried = 0
    for (const place of ['laterano', 'kjerag', 'victoria']) {
      for (const { name, head } of atlas.places[place].people) {
        // 要点中的是停稳前那一百来毫秒。机器忙的时候脚本来不及，等看到时已经停稳了，那就重来一趟，不算网页的错
        for (let round = 1; ; round += 1) {
          await page.goto('')
          await page.run(`terra.stage.fetchPictures('${place}')`); await page.settled()
          const at = await page.run(`(() => { const { scale, left, top } = terra.stage.frame('${place}'); return [${(head[0] + head[2]) / 2} * scale + left, ${(head[1] + head[3]) / 2} * scale + top] })()`)
          await page.click(...await spotOf(page, `m.kind === 'nation' && m.place === '${place}'`))
          await page.until(`!terra.stage.moving || Math.log(terra.stage.camera.h / terra.atlas.places['${place}'].camera.h) < .05`)
          if (round > 6) throw new Error('试了 6 趟都没赶上“快停稳”那一下，机器太忙，空一点再跑')
          if (!await page.run('terra.stage.moving')) continue
          await page.run(`window.early = null; addEventListener('click', () => { early = terra.stage.moving }, { capture: true, once: true })`)
          await page.click(...at)
          if (await page.run('early') === true) break
        }
        await page.until('!terra.stage.moving'); await sleep(200)
        tried += 1
        const ended = await page.run(`[terra.stage.place, check.focused(), terra.marks.active?.name].join(' ')`)
        if (ended !== `${place} ${name} ${name}`) report(`${atlas.places[place].name}早点${name}`, false, ended)
      }
    }
    report(`三国 ${tried} 个头像`, report.failed === before && !page.problems.length, page.problems.join('；'))

    // 刚按 Esc，近景还盖着：点它的头像，不能按底下看不见的远景飞去别国
    const leaving = report.failed
    for (const place of ['laterano', 'rhodes']) {
      for (const { name, head } of atlas.places[place].people) {
        await page.goto(`?n=${place}`)
        const at = await page.run(`(() => { const { scale, left, top } = terra.stage.frame('${place}'); return [${(head[0] + head[2]) / 2} * scale + left, ${(head[1] + head[3]) / 2} * scale + top] })()`)
        await page.key('Escape'); await sleep(100)
        await page.click(...at); await page.until('!terra.stage.moving')
        const ended = await page.run('terra.stage.place')
        if (ended !== 'terra') report(`${atlas.places[place].name}按 Esc 后马上点${name}`, false, ended)
      }
    }
    report('按 Esc 后马上点头像，照样回到泰拉', report.failed === leaving)

    // 早点一下，停稳前窗口又变了：记着的位置对不上，不补，也不能补错人
    await page.goto('')
    await page.run(`terra.stage.fetchPictures('kjerag')`); await page.settled()
    const [first] = atlas.places.kjerag.people
    const early = await page.run(`(() => { const { scale, left, top } = terra.stage.frame('kjerag'); return [${(first.head[0] + first.head[2]) / 2} * scale + left, ${(first.head[1] + first.head[3]) / 2} * scale + top] })()`)
    await page.click(...await spotOf(page, `m.kind === 'nation' && m.place === 'kjerag'`))
    await page.until('terra.stage.moving && terra.stage.nearCovers')
    await page.click(...early); await page.size(1400, 880)
    await page.until('!terra.stage.moving'); await sleep(200)
    report('早点之后窗口变了，不补到别人身上', await page.run('terra.stage.place') === 'kjerag' && await page.run('terra.marks.active') === null)
  },

  async '指着和聚焦：谁最后动听谁的；概括不会自己没了'(open, report) {
    const page = await open('?n=siracusa')
    const active = () => page.run(`(m => m && (m.name ?? m.tie.a + '和' + m.tie.b))(terra.marks.active)`)
    const road = atlas.places.siracusa.ties.find(t => t.home)
    const label = `${road.a}和${road.b}`
    const onRoad = async () => { await page.goto('?n=siracusa'); await page.move(5, 450); await tabTo(page, label); await sleep(300) }

    const [first, second] = atlas.places.siracusa.people
    const at = await spotOf(page, `m.kind === 'person' && m.name === '${second.name}'`)
    await page.move(...at); await sleep(300)
    const pointed = await active()
    await tabTo(page, first.name); await sleep(300)
    const tabbed = await active()
    await tabTo(page, label); await sleep(300)
    report('鼠标停着时按 Tab，亮的跟着焦点走，线也出字', pointed === second.name && tabbed === first.name && await active() === label && await captionShown(page), [pointed, tabbed, await active()].join(' → '))
    await page.move(at[0] + 2, at[1]); await sleep(300)
    report('鼠标再动一下，又听鼠标的', await active() === second.name)

    await onRoad()
    await page.size(1300, 800); await sleep(300)
    const kept = await captionShown(page)
    const inside = await page.run(`(() => { const r = document.querySelector('.caption').getBoundingClientRect(); return r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight })()`)
    await page.size(1440, 900)
    report('改窗口大小，概括还在，也没出窗口', kept && inside)

    await onRoad()
    await page.click(...await middleOf(page, '.caption span')); await sleep(300)
    report('点一下概括那句话，字还在', await captionShown(page) && await active() === label)
    const link = await middleOf(page, '.caption a')
    await page.move(...link); await sleep(300)
    await mouse(page, 'mousePressed', link); await sleep(450); await mouse(page, 'mouseReleased', link)
    await sleep(100)
    report('慢慢按“去某国找某人”，照样走', await page.run('terra.stage.place') === road.home)

    await page.goto('')
    await page.run(`window.dragged = 0; addEventListener('dragstart', event => { if (!event.defaultPrevented) dragged += 1 })`)
    const [x, y] = await spotOf(page, `m.kind === 'nation' && m.place === 'ursus'`)
    await page.move(x, y); await mouse(page, 'mousePressed', [x, y])
    for (let i = 1; i < 8; i += 1) { await mouse(page, 'mouseMoved', [x + i * 6, y]); await sleep(20) }
    report('在画上拖，不会拖出链接', await page.run('dragged') === 0)
    await mouse(page, 'mouseReleased', [x + 42, y]); await page.until('!terra.stage.moving')

    await page.goto(''); await page.size(1440, 900, 2)
    // 只模拟换清晰度时，无头 Chrome 不会自己通知页面；换一下别的模拟条件，它才重查一遍
    await page.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] }); await sleep(300)
    report('窗口大小不变、换到 2 倍屏，画布跟着变', await page.run(`document.querySelector('canvas').width`) === 2880)
  },

  async '减少动态效果：不推镜头，只淡入淡出'(open, report) {
    const page = await open('', { reducedMotion: true })
    await page.run(`window.cameras = new Set(); { const { stage } = terra; const paint = stage.paint.bind(stage); stage.paint = () => { cameras.add(Boolean(stage.flight)); paint() } }`)
    for (const place of ['yan', 'kazdel', 'aegir']) {
      await page.click(...await spotOf(page, `m.kind === 'nation' && m.place === '${place}'`))
      const from = Date.now(); await page.until(`!terra.stage.moving && terra.stage.place === '${place}'`)
      const took = Date.now() - from
      await page.key('Escape'); await arriveAt(page, 'terra')
      report(atlas.places[place].name, took < 900, `${took} 毫秒内到（含取图）`)
    }
    report('全程没有起飞过', await page.run('!cameras.has(true)') && !page.problems.length, page.problems.join('；'))

    const before = report.failed
    for (const { name, home } of atlas.places.terra.people) {
      await page.goto('')
      await page.run(`terra.stage.fetchPictures('${home}')`); await page.until(`terra.pictures.entries.get('${home}')?.base`)
      await doubleClick(page, await spotOf(page, `m.kind === 'person' && m.name === '${name}'`), 380)
      await page.until('!terra.stage.moving'); await sleep(200)
      const ended = await page.run(`[terra.stage.place, check.focused(), terra.marks.active?.name].join(' ')`)
      if (ended !== `${home} ${name} ${name}`) report(`慢慢双击${name}`, false, ended)
    }
    report('远景 32 个人慢慢双击（隔 0.38 秒），到了都亮着', report.failed === before)
  },

  async '触屏：点一下就进；线点第一下出字，第二下才走'(open, report) {
    const page = await open('', { touch: true })
    await page.tap(...await spotOf(page, `m.kind === 'nation' && m.place === 'siracusa'`)); await arriveAt(page, 'siracusa')
    report('点一下进叙拉古', true)
    const spot = await spotOf(page, `m.kind === 'tie' && m.tie.home`)
    await page.tap(...spot); await sleep(400)
    report('第一下出字、不走', await page.run(`check.place() === 'siracusa' && Boolean(document.querySelector('.caption.shown'))`), await page.run(`[...document.querySelector('.caption').children].filter(e => !e.hidden).map(e => e.textContent).join('　')`))
    await page.tap(...spot); await arriveAt(page, 'yan')
    report('第二下走到炎', true)

    await page.until(`!document.querySelector('.back').classList.contains('shown')`); await sleep(300)
    const corner = await middleOf(page, '.back')
    await page.tap(...corner); await sleep(300)
    report('“回到泰拉”隐去时点它的位置，只是让它出现', await page.run(`check.place() === 'yan' && document.querySelector('.back').classList.contains('shown')`))
    await page.tap(...corner); await arriveAt(page, 'terra')
    report('出现以后再点，回到泰拉', true)

    // 远景的线：落在海上的点了出字，落在国土上的照旧进那一国
    const [sea, land] = await page.run(`(() => {
      const probe = document.createElement('canvas').getContext('2d')
      const areas = terra.atlas.places.terra.nations.map(n => ({ id: n.id, path: new Path2D(n.area) }))
      const { scale, left, top } = terra.stage.frame('terra')
      const found = [null, null]           // 落在海上的一点和那条线的概括；落在国土上的一点和那一国
      for (const mark of check.marks(m => m.kind === 'tie')) {
        const line = mark.element.querySelector('.hit'), length = line.getTotalLength()
        for (let i = 1; i < 80; i += 1) {
          const p = line.getPointAtLength(length * i / 80), x = p.x * scale + left, y = p.y * scale + top
          if (!mark.element.contains(document.elementFromPoint(x, y))) continue
          const at = terra.stage.screenToFar(x, y)
          const nation = areas.find(area => probe.isPointInPath(area.path, ...at))?.id
          found[nation ? 1 : 0] = { at: [x, y], expected: nation ?? mark.tie.summary }      // 取最后找到的，不取第一条线
        }
      }
      return found
    })()`)
    await page.tap(...sea.at); await sleep(400)
    const words = await page.run(`document.querySelector('.caption span').textContent`)
    report('远景里点落在海上的线，出的是这条线的字、不走', await page.run('check.place()') === 'terra' && await captionShown(page) && words === sea.expected, words)
    await page.tap(720, 40); await sleep(400)
    report('点别处，字就没了', !await captionShown(page))
    await page.tap(...land.at); await arriveAt(page, land.expected)
    report('点落在国土上的线，照旧进那一国', true, land.expected)
  },

  async '窗口：国家、人、字都在画面里，概括不挡脸不挡城'(open, report) {
    const page = await open()
    for (const [width, height] of [[1440, 900], [1920, 1080], [820, 1180]]) {
      await page.size(width, height)
      const cut = []
      const blocked = []
      const covered = { face: [], word: [], city: 0, total: 0 }
      for (const place of ['terra', ...NEAR]) {
        await page.goto(place === 'terra' ? '' : `?n=${place}`)
        const result = await page.run(`(async () => {
          const own = terra.atlas.places['${place}'], { scale, left, top } = terra.stage.frame('${place}')
          const toScreen = b => [b[0] * scale + left, b[1] * scale + top, b[2] * scale + left, b[3] * scale + top]
          const must = [...own.texts, ...own.people.flatMap(p => [p.head, p.label])].map(toScreen)
          const cut = must.filter(b => b[0] < 0 || b[1] < 0 || b[2] > innerWidth || b[3] > innerHeight).length
          const hits = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1])) > 12
          const lines = []
          for (const mark of check.marks(m => m.kind === 'tie')) {
            for (const point of [undefined, check.spot(mark) ?? undefined]) {
              terra.marks.activate(null); terra.marks.activate(mark, point)
              const r = document.querySelector('.caption').getBoundingClientRect(), box = [r.left + 6, r.top + 4, r.right - 6, r.bottom - 4]
              lines.push({ name: mark.tie.a + '–' + mark.tie.b, face: own.people.some(p => hits(box, toScreen(p.head))), word: [...own.texts, ...own.people.map(p => p.label)].some(b => hits(box, toScreen(b))), city: own.cities.some(b => hits(box, toScreen(b))), out: r.left < 0 || r.top < 0 || r.right > innerWidth || r.bottom > innerHeight })
            }
          }
          terra.marks.activate(null)
          const b = document.querySelector('.back'), r = b.getBoundingClientRect()
          const crossed = own.ties.some(t => t.path.slice(1).split('L').some(p => { const [x, y] = p.split(' ').map(Number), X = x * scale + left, Y = y * scale + top; return X > r.left && X < r.right && Y > r.top && Y < r.bottom }))
          const back = !b.hidden && (crossed || must.some(box => hits([r.left, r.top, r.right, r.bottom], box)))
          return { cut, lines, back }
        })()`)
        if (result.back) blocked.push(atlas.places[place].name)
        if (result.cut) cut.push(`${atlas.places[place].name} ${result.cut} 处`)
        covered.total += result.lines.length
        for (const line of result.lines) {
          if (line.face) covered.face.push(line.name)
          if (line.word || line.out) covered.word.push(line.name)
          if (line.city) covered.city += 1
        }
      }
      report(`${width}×${height} 没有头像、人名、国名、标题被裁`, !cut.length, cut.join('、'))
      report(`${width}×${height} “回到泰拉”不压头像、人名、标题、关系线`, !blocked.length, blocked.join('、'))
      report(`${width}×${height} 概括不压头像`, !covered.face.length, [...new Set(covered.face)].join('、'))
      report(`${width}×${height} 概括不压人名、地名、标题，不出窗口`, !covered.word.length, [...new Set(covered.word)].join('、'))
      report.note(`       ${width}×${height} 试了 ${covered.total} 次，其中 ${covered.city} 次和城的外框有重叠`)
    }
  },

  async '断网：只连本机'(open, report) {
    const page = await open('?n=yan')
    await page.key('Escape'); await arriveAt(page, 'terra')
    const outside = page.requests.filter(url => !url.startsWith(SITE) && !url.startsWith('data:') && !url.startsWith('blob:'))
    report('别的域名一律连不上的情况下页面照常，也没有往外要过东西', !outside.length && !page.problems.length, [...outside, ...page.problems].join('；'))
  },
}

// 建筑里面的界面、普通建筑的简单档案：同一个文件夹里叫 check_<代号>.mjs 的都自己找来，导出 tests 就行，不用改这里
const owner = new Map()                      // 自测的名字 → 哪一家的
for (const file of flags.includes('--map') ? [] : readdirSync(HERE).filter(name => /^check_[a-z][a-z0-9_-]*\.mjs$/.test(name)).sort()) {
  const code = file.slice(6, -4)
  let own
  try {
    own = (await import(`./${file}`)).tests
    if (!own || !Object.keys(own).length) throw new Error('没有导出 tests')
  } catch (error) {
    own = { [`${code}：自测文件打不开`]: async (open, report) => report(file, false, error.message) }       // 一家写坏了，不连累别家
  }
  for (const [name, run] of Object.entries(own)) {
    if (tests[name]) throw new Error(`两份自测用了同一个名字“${name}”，其中一份在 ${file}：把 short 改得不一样`)
    tests[name] = run
    owner.set(name, code)
  }
}
const chosen = Object.entries(tests).filter(([name]) => !only.length || only.some(word => name.includes(word) || owner.get(name) === word))
const unknown = flags.filter(flag => !['--serial', '--map'].includes(flag))
if (!chosen.length || unknown.length) {
  if (unknown.length) console.log(`不认识 ${unknown.join('、')}，只有 --serial 和 --map`)
  else console.log(`没有名字里带“${only.join('、')}”的自测。可选的有：\n${Object.keys(tests).map(name => `  ${name}`).join('\n')}`)
  process.exit(1)
}

const started = Date.now()
const LONG = /^(串起来|双击|早点|进出)|（(数|指线)）/                   // 要飞很多趟的先开始，免得最后只剩它一项在跑
const ALONE = /^中途|（改主意）/                                   // 量每一帧动多少，别人都跑完了再单独跑
const jobs = chosen.map(([name, run]) => ({ name, run, report: newReport(), done: false }))
let printed = 0

/** 前面的都打完了才轮到后面的，读起来和一项一项跑时一样 */
function printReady() {
  for (; jobs[printed]?.done; printed += 1) console.log([`\n${jobs[printed].name}`, ...jobs[printed].report.lines].join('\n'))
}

async function perform(job) {
  const opened = []
  try { await job.run(openIn(opened), job.report) } catch (error) { job.report('跑到一半出错', false, error.message) }
  for (const page of opened) await page.close()
  job.done = true
  printReady()
}

async function performAll(queue, atOnce) {
  const worker = async () => { while (queue.length) await perform(queue.shift()) }
  await Promise.all(Array.from({ length: atOnce }, worker))
}

if (AT_ONCE === 1) {
  await performAll([...jobs], 1)
} else {
  const together = jobs.filter(job => !ALONE.test(job.name))
  await performAll([...together.filter(job => LONG.test(job.name)), ...together.filter(job => !LONG.test(job.name))], AT_ONCE)
  await performAll(jobs.filter(job => ALONE.test(job.name)), 1)
}
await closeBrowser()

const failed = jobs.reduce((sum, job) => sum + job.report.failed, 0)
const seconds = Math.round((Date.now() - started) / 1000)
console.log(`\n${failed ? `没过 ${failed} 项` : '全部通过'}，用了 ${Math.floor(seconds / 60)} 分 ${seconds % 60} 秒`)
process.exit(failed ? 1 : 0)
