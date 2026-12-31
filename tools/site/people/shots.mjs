// 把人物档案一份份打开截图。先起本机服务，在项目文件夹里：
//   node tools/site/people/shots.mjs 输出文件夹 莱茵的代号 1440x900 [人名…]      不写人名就全部；加 --end 再截一张滚到底、展开以后的；有“另外几人”的，再截一张收着的
import { readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { closeBrowser, HERE, openPage, SITE, sleep } from '../browser.mjs'

const end = process.argv.includes('--end')
const [out, code, size, ...only] = process.argv.slice(2).filter(word => word !== '--end')
const [width, height] = size.split('x').map(Number)
const data = JSON.parse(readFileSync(join(HERE, `../../site/data/orgs/${code}.json`)))
const names = data.people.map(p => p.name).filter(name => !only.length || only.includes(name))
/** 等页面停稳；页面自己报错了就马上停，不等满时间 */
async function ready(page, condition) {
  for (let i = 0; i < 24; i += 1) {
    if (await page.until(condition, 500).then(() => true, () => false)) return
    if (page.problems.length) { names.length = 0; throw new Error('页面报错') }
  }
  throw new Error('12 秒还没停稳')
}
/** 无头浏览器偶尔把窗口左上角重复铺满一整张，网页没事。连拍两张一样才算数 */
async function steadyShot(page, file) {
  let before = null
  for (let i = 0; i < 6; i += 1) {
    await page.shot(file)
    const now = readFileSync(file)
    if (before?.equals(now)) return
    before = now
    await sleep(120)
  }
}
await Promise.all(Array.from({ length: Math.min(4, names.length) }, async () => {
  const page = await openPage({ width, height })
  while (names.length) {
    const name = names.shift()
    try {
      await page.send('Page.navigate', { url: 'about:blank' })
      await page.send('Page.navigate', { url: new URL(`?n=${data.place}&o=${code}&p=${encodeURIComponent(name)}&f=1`, SITE).href })
      await ready(page, `window.terra && terra.stage.place==='${code}' && !terra.stage.moving && terra.orgs.current?.id==='${code}' && getComputedStyle(terra.orgs.current.root).opacity==='1'`)
      await sleep(1600)
      await steadyShot(page, resolve(out, `${name}_${size}.jpg`))
      // 哪里不对：字超出盒子、段落末行只剩一两个字、单子横着超出
      console.log(name, await page.run(`(() => { const s = document.querySelector('.org .file'), l = s.querySelector('.list'), w = s.querySelector('.who'), wrong = []
        if (l.scrollWidth > l.clientWidth + 1) wrong.push('单子横着超出')
        const low = Math.max(...[...w.children].map(e => e.getBoundingClientRect().bottom)); if (low > s.getBoundingClientRect().bottom - 8) wrong.push('左栏超出')
        for (const p of l.querySelectorAll('.story p')) { const r = document.createRange(); r.selectNodeContents(p); const em = parseFloat(getComputedStyle(p).fontSize), rows = {}; for (const b of r.getClientRects()) { const y = Math.round(b.top / 8); rows[y] = Math.max(rows[y] ?? 0, b.right) } const last = Object.entries(rows).sort((a, b) => a[0] - b[0]).at(-1)[1] - p.getBoundingClientRect().left; if (last < em * 3.2) wrong.push('末行太短：' + p.textContent.slice(-8)) }
        for (const w of l.querySelectorAll('.whole')) if (getComputedStyle(w).whiteSpaceCollapse && getComputedStyle(w).textWrapMode === 'nowrap' && w.getClientRects().length > 1) wrong.push('名字拆开：' + w.textContent)
        // 两端对齐把一行撑得多松：同一行里相邻两个汉字的间隔，比字宽多出七分以上就算
        for (const p of l.querySelectorAll('.story p')) { const em = parseFloat(getComputedStyle(p).fontSize), walk = document.createTreeWalker(p, 4), r = document.createRange(), rows = {}; let last = null
          for (let n; (n = walk.nextNode());) for (let i = 0; i < n.length; i += 1) { r.setStart(n, i); r.setEnd(n, i + 1); const b = r.getBoundingClientRect(), han = /\\p{Script=Han}/u.test(n.data[i]); if (last && han && last.han && Math.abs(last.y - b.top) < 4) (rows[Math.round(b.top)] ??= { gaps: [], text: '' }).gaps.push(b.left - last.x); if (rows[Math.round(b.top)]) rows[Math.round(b.top)].text += n.data[i]; last = { x: b.left, y: b.top, han } }
          for (const row of Object.values(rows)) { const step = row.gaps.sort((a, b) => a - b)[row.gaps.length >> 1]; if (step > em * 1.07) wrong.push('行太松 ' + (step / em).toFixed(2) + '：' + row.text.slice(0, 8)) } }
        return [l.scrollHeight + '/' + l.clientHeight, ...wrong].join('；') })()`))
      if (end) {
        if (await page.run(`Boolean(document.querySelector('.org .unfold')?.scrollIntoView({ block: 'end' }) ?? document.querySelector('.org .unfold'))`)) { await sleep(300); await steadyShot(page, resolve(out, `${name}_${size}_收着.jpg`)) }
        await page.run(`(() => { document.querySelector('.org .unfold')?.click(); const l = document.querySelector('.org .list'); l.scrollTop = 1e5 })()`); await sleep(300)
        await steadyShot(page, resolve(out, `${name}_${size}_底.jpg`))
      }
    } catch (error) { console.log(name, '失败', error.message.slice(0, 160)) }
  }
  if (page.problems.length) console.log('页面报错：', [...new Set(page.problems)].join('\n'))
  await page.close()
}))
await closeBrowser()
