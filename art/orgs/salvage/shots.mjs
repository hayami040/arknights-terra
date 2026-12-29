// 每个人点开一张、档案一张，拼总表用；另外拍四种窗口。node all.mjs 输出文件夹
import { openPage, closeBrowser, sleep } from '../../../tools/site/browser.mjs'
const out = process.argv[2], page = await openPage({ width: 1440, height: 900, density: 1 })
await page.send('Page.navigate', { url: 'http://127.0.0.1:8794/?n=iberia&o=salvage' }); await page.until('window.terra'); const V = 'terra.orgs.current.view'
await page.until(`${'terra.orgs.current?.view'} && !${V}.frame`); await sleep(4000)
await page.shot(`${out}/home.png`)
const names = await page.run(`${V}.data.people.map(p => p.name)`)
for (const n of names) for (const f of [false, true]) { await page.run(`${V}.show({ person: ${JSON.stringify(n)}, file: ${f} }, { instant: true }); document.activeElement.blur(); 1`); await sleep(700); await page.shot(`${out}/${f ? 'f' : 'p'}_${names.indexOf(n)}.png`) }
for (const [w, h] of [[1920, 1080], [1280, 720], [820, 1180]]) for (const [k, s] of [['home', {}], ['pick', { person: '圣徒卡门' }], ['file', { person: '艾丽妮', file: true }]]) { await page.size(w, h); await sleep(900); await page.run(`${V}.show(${JSON.stringify(s)}, { instant: true }); document.activeElement.blur(); 1`); await sleep(1800); await page.shot(`${out}/w${w}_${k}.png`) }
console.log(names.join(' '), page.problems.join('\n')); await page.close(); await closeBrowser()
