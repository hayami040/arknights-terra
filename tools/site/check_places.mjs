// 其余建筑的简单档案的自测，由 check.mjs 一起跑。全部用真的鼠标、键盘、触摸。
// 介绍不信网页自己的数据：回到 research/buildings/介绍/ 的原稿逐字比；依据另由 tools/site/places/check_sources.py 核对。
import { spawnSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { HERE, SITE, sleep } from './browser.mjs'

const PROJECT = join(HERE, '../..')
const SHAPES_FILE = join(PROJECT, 'research/buildings/_shapes.json')
const HAS_DRAFTS = existsSync(SHAPES_FILE)
const shapes = HAS_DRAFTS ? JSON.parse(readFileSync(SHAPES_FILE)) : null
const NATIONS = shapes ? Object.keys(shapes) : JSON.parse(readFileSync(join(PROJECT, 'site/data/places.json')))

/** 原稿：代号 → { what, text }，去掉每句后面的依据编号（开源仓库不含原始设定稿，不存在时为 null） */
const drafts = HAS_DRAFTS ? Object.fromEntries(NATIONS.map(nation => [nation, Object.fromEntries(
  readFileSync(join(PROJECT, `research/buildings/介绍/${nation}.txt`), 'utf8').split(/^== */m).slice(1).map(block => {
    const [code, what, ...body] = block.split('\n')
    return [code.trim(), { what: what.trim(), text: body.join('\n').trim().split(/\n\s*\n/).map(p => p.replace(/\s*\[[\d,无]+\]\s*/g, '')) }]
  }))])) : null
const plain = text => text.replaceAll('\u202f', '')

const VIEW = 'terra.places.current?.view'
/** 档案开着，镜头和字都停稳了，底图也到了。等不到时说清楚卡在哪，好分清是图慢还是真的卡住 */
const opened = async page => {
  try {
    await page.until(`terra.places.id && ${VIEW}?.id && !${VIEW}.request && ${VIEW}.open.value === 1 && ${VIEW}.words.value === 1`)
    await page.until(`${VIEW}.loaded`, 60000)
  } catch (error) {
    if (error.disconnected) throw error
    throw new Error(`档案没有停稳：${await page.run(`JSON.stringify({ 地址: location.search, 开着: terra.places.id, 底图到了: ${VIEW}?.loaded, 打开: ${VIEW}?.open.value, 字: ${VIEW}?.words.value, 还在动: Boolean(${VIEW}?.request) })`)}`)
  }
}
const closed = page => page.until('!terra.places.id && !terra.places.current && !terra.stage.moving')
const search = page => page.run('location.search')
const focused = page => page.run(`document.activeElement.getAttribute('aria-label') ?? document.activeElement.textContent.trim()`)
/** 近景上这座建筑真的点得到的一点 */
const spotOf = (page, id) => page.run(`(() => { const mark = [...terra.marks.marks.values()].find(m => m.kind === 'spot' && m.spot === '${id}'); if (!mark) return null
  const { scale, left, top } = terra.stage.frame(terra.stage.place), box = mark.element.querySelector('.outline').getBBox()
  for (let i = 0; i < 400; i += 1) { const x = (box.x + box.width * ((.5 + i * .618) % 1)) * scale + left, y = (box.y + box.height * ((.55 + i * .755) % 1)) * scale + top
    if (x > 0 && y > 0 && x < innerWidth && y < innerHeight && mark.element.contains(document.elementFromPoint(x, y))) return [x, y] } return null })()`)
const tabTo = async (page, test, limit = 60) => {
  for (let i = 0; i < limit; i += 1) { await page.key('Tab'); if (test(await focused(page))) return true }
  return false
}
/** 打开一个地址。机器很忙时一页十几秒都载不完，只有这一种情况重来，最多三回 */
const visit = async (page, address) => {
  for (let attempt = 1; ; attempt += 1) {
    try { return await page.goto(address) } catch (error) { if (attempt === 3 || !error.message.startsWith('等不到：window.terra')) throw error }
  }
}
const start = async (open, address, options) => {
  for (let attempt = 1; ; attempt += 1) {
    try { return await open(address, options) } catch (error) { if (attempt === 3 || !error.message.startsWith('等不到：window.terra')) throw error }
  }
}
const spotsOf = (page, nation) => page.run(`terra.places.data.get('${nation}').places.map(s => s.id)`)

export const tests = {
  async '建筑档案（进出）：点一座，换一座，收起来'(open, report) {
    const page = await start(open, '?n=kjerag')
    const at = await spotOf(page, 'huxin')
    await page.move(...at); await sleep(350)
    report('指到一座建筑，轮廓亮起来', await page.run(`document.querySelector('.spot.lit')?.getAttribute('aria-label').startsWith('银心湖')`))
    await page.click(...at); await opened(page)
    report('点一下打开，地址跟着变', await search(page) === '?n=kjerag&b=huxin' && await page.run('document.title') === '银心湖，泰拉')
    report('近景的人和线点不到了，“回到泰拉”收起来', await page.run(`document.querySelector('.marks').inert && document.querySelector('.back').hidden`))
    const other = await page.run(`(() => { const a = [...document.querySelectorAll('.places .others a:not([hidden])')].find(a => document.elementFromPoint(...(r => [r.x + r.width / 2, r.y + r.height / 2])(a.getBoundingClientRect())) === a), r = a?.getBoundingClientRect(); return a && [r.x + r.width / 2, r.y + r.height / 2, a.textContent] })()`)
    await page.click(other[0], other[1]); await sleep(80); await opened(page)
    report('点画面里别处的地名，直接换过去', await page.run(`document.querySelector('.places h2').textContent`) === other[2], other[2])
    await page.run('history.back()'); await sleep(80); await opened(page)
    const back = await search(page) === '?n=kjerag&b=huxin' && await page.run(`document.querySelector('.places h2').textContent`) === '银心湖'
    await page.run('history.back()'); await closed(page)
    const out = await search(page) === '?n=kjerag'
    await page.run('history.forward()'); await sleep(80); await opened(page)
    report('后退、前进都对得上', back && out && await search(page) === '?n=kjerag&b=huxin')
    await page.send('Page.reload'); await sleep(300); await page.until('window.terra'); await opened(page)
    report('刷新后还开着', await page.run(`document.querySelector('.places h2').textContent`) === '银心湖')
    await page.key('Escape'); await closed(page)
    report('Esc 收起，焦点回到那座建筑上', await search(page) === '?n=kjerag' && (await focused(page)).startsWith('银心湖'))
    await page.click(...await spotOf(page, 'huxin')); await opened(page)
    await page.click(...await page.run(`(r => [r.x + r.width / 2, r.y + r.height / 2])(document.querySelector('.places .leave').getBoundingClientRect())`)); await closed(page)
    await page.click(...await spotOf(page, 'huxin')); await opened(page)
    await page.click(...await page.run(`(r => [r.x + 40, r.y + r.height - 20])(document.querySelector('.places .text').getBoundingClientRect())`)); await sleep(200)
    const kept = await page.run('Boolean(terra.places.id)')
    await page.click(1400, 860); await closed(page)
    report('“回到谢拉格”和点空白处都能收，点在正文上不收', kept && await search(page) === '?n=kjerag')
    await page.key('Escape'); await page.until(`terra.stage.place === 'terra' && !terra.stage.moving`)
    report('再按一次 Esc 回到泰拉', await search(page) === '')
    const strange = page.requests.filter(url => !url.startsWith(SITE) && !/^(data|blob):/.test(url))
    report('没有往外要过东西，页面没有报错', !strange.length && !page.problems.length, [...strange, ...page.problems].join('；'))
  },

  async '建筑档案（数）：每座都点得开，字和原稿一样'(open, report) {
    if (HAS_DRAFTS) {
      const sources = spawnSync('python3', ['-I', join(PROJECT, 'tools/site/places/check_sources.py')], { encoding: 'utf8' })
      report('依据：摘录逐字对得上，每句都标了依据', sources.status === 0, sources.stdout.trim().split('\n').at(-1))
    } else {
      report('依据：跳过原稿核对（本机无 research/buildings/）', true)
    }
    const wrong = []
    const queue = [...NATIONS]
    let count = 0
    /** 一页接一页地领国家，领到的那一国逐座点开、逐字比 */
    const walk = async () => {
      const page = await start(open, '?n=yan', { reducedMotion: true })
      while (queue.length) {
        const nation = queue.shift()
        await visit(page, `?n=${nation}`)
        const mine = await spotsOf(page, nation)
        const given = await page.run(`Object.values(terra.orgs.orgs).filter(o => o.place === '${nation}').flatMap(o => [o.city, o.building])`)
        const siteSpots = Object.fromEntries(JSON.parse(readFileSync(join(PROJECT, `site/data/places/${nation}.json`))).places.map(p => [p.id, p]))
        const lost = shapes
          ? Object.entries(shapes[nation]).filter(([id, s]) => s.name && !mine.includes(id) && !given.includes(s.name) && !given.includes(id)).map(([, s]) => s.name)
          : Object.values(siteSpots).filter(s => !mine.includes(s.id) && !given.includes(s.name) && !given.includes(s.id)).map(s => s.name)
        if (lost.length) wrong.push(`${nation} 点不开：${lost.join('、')}`)
        for (const id of mine) {
          count += 1
          const at = await spotOf(page, id)
          if (!at) { wrong.push(`${nation}/${id} 在近景上点不到`); continue }
          await page.click(...at); await opened(page)
          const seen = await page.run(`({ search: location.search, name: document.querySelector('.places h2').textContent, what: document.querySelector('.places .what').textContent, text: [...document.querySelectorAll('.places .text p')].map(p => p.textContent), fits: (t => t.scrollHeight <= t.clientHeight + 1)(document.querySelector('.places .text')) })`)
          const expectedName = shapes ? shapes[nation][id].name : siteSpots[id]?.name
          if (seen.search !== `?n=${nation}&b=${id}` || seen.name !== expectedName) wrong.push(`${nation}/${id} 开成了 ${seen.name}`)
          if (drafts) {
            const draft = drafts[nation][id]
            if (seen.what !== draft?.what || plain(seen.text.join('\n')) !== draft.text.join('\n')) wrong.push(`${nation}/${id} 和原稿不一样`)
          } else if (seen.what !== siteSpots[id]?.what || seen.text.join('\n') !== siteSpots[id]?.text.join('\n')) {
            wrong.push(`${nation}/${id} 和数据文件不一样`)
          }
          if (!seen.fits) wrong.push(`${nation}/${id} 字放不下`)
          await page.key('Escape'); await page.until('!terra.places.id && !document.querySelector(".marks").inert')
        }
      }
      wrong.push(...page.problems)
    }
    await Promise.all(Array.from({ length: 4 }, walk))
    report('二十国每座其余的建筑', !wrong.length, `${count} 座逐座点开比过${wrong.length ? `；${wrong.join('；')}` : ''}`)
  },

  async '建筑档案（键盘）'(open, report) {
    const page = await start(open, '?n=siracusa')
    report('Tab 走得到建筑，读得出它是什么', await tabTo(page, name => name.startsWith('蒙特卢佩，')), await focused(page))
    report('焦点在它上面时轮廓亮着', await page.run(`document.activeElement.classList.contains('lit')`))
    await page.key('Enter'); await opened(page)
    report('回车打开，焦点到标题上', await focused(page) === '蒙特卢佩')
    const walked = []
    for (let i = 0; i < 8; i += 1) { await page.key('Tab'); walked.push(await page.run(`Boolean(document.activeElement.closest('.marks'))`)) }
    report('Tab 不会跑到底下的近景里', !walked.some(Boolean))
    await page.key('Escape'); await closed(page)
    report('Esc 收起，焦点回到蒙特卢佩', (await focused(page)).startsWith('蒙特卢佩，'))
  },

  async '建筑档案（触屏）：点一下就开'(open, report) {
    const page = await start(open, '?n=sargon', { touch: true, width: 820, height: 1180 })
    await page.tap(...await spotOf(page, 'chijiao')); await opened(page)
    report('点一下打开', await search(page) === '?n=sargon&b=chijiao')
    await page.tap(410, 200); await closed(page)
    report('点空白处收起', await search(page) === '?n=sargon')
  },

  async '建筑档案（减少动态效果）：只淡入淡出'(open, report) {
    const page = await start(open, '?n=iberia', { reducedMotion: true })
    // 页面自己从头到尾逐帧记镜头在哪。只记画面露出来以后的：底图没到、还透明着的时候看不见
    await page.run(`(() => { const poses = window.poses = new Set(); let frames = window.seenFrames = { count: 0 }
      const look = () => { const scene = document.querySelector('.places .scene'); if (scene && +scene.style.opacity > 0) { poses.add(scene.style.transform); frames.count += 1 } requestAnimationFrame(look) }; look() })()`)
    await page.click(...await spotOf(page, 'yanmo')); await opened(page); await page.until('window.seenFrames.count > 12')
    const seen = await page.run('({ poses: window.poses.size, frames: window.seenFrames.count })')
    report('镜头不推，直接是停稳的样子', seen.poses === 1 && seen.frames > 3, `记了 ${seen.frames} 帧，镜头 ${seen.poses} 个位置`)
    await page.key('Escape'); await closed(page)
    report('收起时也不动', await page.run('window.poses.size') === 1)
  },

  async '建筑档案（反悔）：半路收起、半路换，都接着走'(open, report) {
    const page = await start(open, '?n=yan')
    await page.click(...await spotOf(page, 'shangshu')); await page.until(`${VIEW}?.open.value > .3`)
    const jumps = await page.run(`(async () => { const view = ${VIEW}, seen = []; const look = () => seen.push(view.camera.value.scale)
      const frame = () => new Promise(done => requestAnimationFrame(() => { look(); done() })); for (let i = 0; i < 4; i += 1) await frame()
      history.back(); for (let i = 0; i < 10; i += 1) await frame(); history.forward(); for (let i = 0; i < 20; i += 1) await frame()
      return Math.max(...seen.slice(1).map((v, i) => Math.abs(v / seen[i] - 1))) })()`)
    await opened(page)
    report('每一帧放大的变化都不到一成', jumps < .1, `最大 ${(jumps * 100).toFixed(1)}%`)
    report('最后停在打开的样子', await search(page) === '?n=yan&b=shangshu')
  },

  async '建筑档案（图慢）：底图来得慢、取不到，字照样先出来'(open, report) {
    const page = await start(open, '?n=yan')
    const at = await spotOf(page, 'dahuang')
    await page.run(`(() => { const real = window.fetch; window.fetch = (file, options) => (String(file).includes('/base-') ? new Promise(done => setTimeout(done, 3500)).then(() => real(file, options)) : real(file, options)) })()`)
    await page.click(...at)
    await page.until(`+document.querySelector('.places .text')?.style.opacity === 1`)
    report('底图还没到，字已经出来了', await page.run(`!${VIEW}.loaded && getComputedStyle(document.querySelector('.places .pictures')).opacity === '0'`))
    await page.until(`getComputedStyle(document.querySelector('.places .pictures')).opacity === '1'`)
    report('底图到了再淡进来', true)
    await page.key('Escape'); await closed(page)
    await page.run(`window.fetch = () => Promise.reject(new Error('断了'))`)
    await page.click(...at); await opened(page)
    report('底图取不到，字也看得到，收得起来', await page.run(`document.querySelector('.places h2').textContent === '大荒城' && +document.querySelector('.places .text').style.opacity === 1`))
    await page.key('Escape'); await closed(page)
  },

  async '建筑档案（窗口）：四种大小，字不出框、不压按钮'(open, report) {
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      const page = await start(open, '?n=bolivar', { width, height })
      const wrong = []
      for (const [nation, spot] of [['bolivar', 'laounida'], ['kjerag', 'huxin'], ['yan', 'yumen'], ['iberia', 'granfaro'], ['minos', 'ferry']]) {
        await visit(page, `?n=${nation}&b=${spot}`); await opened(page)
        const bad = await page.run(`(() => { const box = s => document.querySelector(s).getBoundingClientRect(), hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom
          const entry = box('.places .entry'), leave = box('.places .leave'), bad = []
          if (entry.left < 16 || entry.top < 0 || entry.right > innerWidth - 16 || entry.bottom > innerHeight) bad.push('字出了窗口')
          if (hit(entry, leave)) bad.push('字压着按钮')
          for (const a of document.querySelectorAll('.places .others a:not([hidden])')) if (hit(a.getBoundingClientRect(), entry) || hit(a.getBoundingClientRect(), leave)) bad.push(a.textContent + '压着字')
          const [l, t, r, b] = terra.places.find('${nation}', '${spot}').box, { scale, left, top } = ${VIEW}.camera.value
          const middle = [(l + r) / 2 * scale + left, (t + b) / 2 * scale + top]
          if (middle[0] < 60 || middle[0] > innerWidth - 60 || middle[1] < 60 || middle[1] > innerHeight - 60) bad.push('建筑跑到边上了')
          if (middle[0] > entry.left && middle[0] < entry.right && middle[1] > entry.top && middle[1] < entry.bottom) bad.push('字压着建筑')
          return bad })()`)
        if (bad.length) wrong.push(`${spot}：${bad.join('、')}`)
      }
      report(`${width}×${height}`, !wrong.length, wrong.join('；'))
    }
  },
}
