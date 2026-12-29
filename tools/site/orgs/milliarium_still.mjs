// 没有显卡画布时用的两张静止海图：在浏览器里把真的那张画出来存下。海图、屋子的样子改了就重跑一遍（先起本机服务，换端口在前面加 SITE=…）。
// 用法：node tools/site/orgs/milliarium_still.mjs [存到哪]      出 site/orgs/milliarium/img/still-up.webp、still-down.webp
import { writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { closeBrowser, openPage } from '../browser.mjs'
const OUT = process.argv[2] ?? join(dirname(fileURLToPath(import.meta.url)), '../../../site/orgs/milliarium/img')
const page = await openPage({ width: 1440, height: 900, density: 1 })
await page.goto('?n=aegir')
for (const [name, filed, state] of [
  ['still-up', 0, { place: [720, 474, 505, .574], lens: .10, rise: [505 * .62, 505, 1, 1], level: [1, 1, 0] }],
  ['still-down', 1, { place: [372, 690, 236, .1643], lens: .1986, rise: [236 * .62, 236, 1, 1], level: [1, 1, 1] }],
]) {
  const data = await page.run(`(async () => {
    const { Chart } = await import('/orgs/milliarium/chart.js'), base = new URL('/orgs/milliarium/img/', location.href), rooms = await (await fetch(new URL('rooms.json', base))).json()
    const c = document.createElement('canvas'), chart = Chart.create(c)
    await chart.load(base)
    await chart.dress({ high: rooms.high, low: rooms.low }, base)
    chart.resize(1440, 900, 1.5)
    chart.draw({ ...${JSON.stringify(state)}, hush: [] })
    chart.flow({ time: 0, room: [${filed}, 1, 1, ${filed ? .8 : .62}], ground: [11 / 255, 21 / 255, 26 / 255] })
    const d = c.toDataURL('image/webp', .80)
    chart.destroy()
    return d
  })()`)
  const bytes = Buffer.from(data.split(',')[1], 'base64')
  writeFileSync(join(OUT, `${name}.webp`), bytes)
  console.log(name, Math.round(bytes.length / 1024), 'KB')
}
await page.close()
await closeBrowser()
