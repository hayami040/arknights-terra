// 把描好的官方红星和街名画成路面漆的两张蒙版（白的地方有漆）。用法：node decal.mjs   产物 out/orgs/nuova/town/decal_star.png、decal_word.png
// 蒙版盖住的范围是 x -56..56、y -14..14（米），每米 40 像素
import { writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { closeBrowser, openPage, sleep } from '../../../../tools/site/browser.mjs'
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../../../..'), OUT = join(ROOT, 'out/orgs/nuova/town')
const { STAR } = await import(pathToFileURL(join(ROOT, 'site/orgs/nuova/logos.js')).href)
// 街名：官方原字只有 11 像素高，描出来放到这么大笔画会抖；American Typewriter 和它骨架最像（对比图里挑的），用真字体
const word = (text, at) => `<text transform="translate(${at} 2.15) scale(1 1.22)" text-anchor="middle" style="font:500 5.3px 'American Typewriter';letter-spacing:1.15px">${text}</text>`
const page = await openPage({ width: 1120, height: 280 })
const shot = async (name, body) => {
  const file = join(OUT, `${name}.html`); writeFileSync(file, `<meta charset=utf-8><style>*{margin:0}body{background:#000}</style><svg width="1120" height="280" viewBox="-56 -14 112 28" fill="#fff">${body}</svg>`)
  await page.send('Page.navigate', { url: pathToFileURL(file).href }); await sleep(500)
  const { data } = await page.send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: 1120, height: 280, scale: 4 } }); writeFileSync(join(OUT, `${name}.png`), Buffer.from(data, 'base64'))
}
await shot('decal_star', `<g transform="translate(0 -.4) scale(.165 .185)"><path d="${STAR.body}"/><path d="${STAR.bar}"/><path d="${STAR.drop}"/></g>`)
await shot('decal_word', word('NUOVA', -30.5) + word('VOLSINII', 35))
await page.close(); await closeBrowser()
