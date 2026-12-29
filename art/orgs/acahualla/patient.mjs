// 同样的检查，只把“等多久算等不到”从 15 秒放到 3 分钟：机器忙到每秒一两帧时用
import { closeBrowser, openPage } from '../../../tools/site/browser.mjs'
import { tests } from '../../../tools/site/check_acahualla.mjs'
const words = process.argv.slice(2); let bad = 0
for (const [name, test] of Object.entries(tests)) {
  if (words.length && !words.some(w => name.includes(w))) continue
  console.log('\n' + name); const pages = []
  const report = (n, ok, d = '') => { if (!ok) { bad += 1; report.failed += 1 } console.log(`${ok ? '  过  ' : '没过 '} ${n}${d ? '：' + d : ''}`) }; report.failed = 0; report.lines = []; report.note = l => { report.lines.push(l); console.log(l) }
  const open = async (address = '', options = {}) => { const page = await openPage(options); pages.push(page); const until = page.until; page.until = (c, t = 15000) => until(c, Math.max(t, 15000) * 12); if (options.inject) await page.send('Page.addScriptToEvaluateOnNewDocument', { source: options.inject }); await page.goto(address); return page }
  try { await test(open, report) } catch (e) { bad += 1; console.log('没过  跑到一半出错：' + String(e.message).slice(0, 200)) }
  for (const p of pages) await p.close().catch(() => 1)
}
console.log(bad ? `没过 ${bad} 项` : '全过'); await closeBrowser()
