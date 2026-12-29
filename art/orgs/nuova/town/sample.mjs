// 小样：把头像、名字、机构名、红线放到底图上，截成 2 倍图。用法：node sample.mjs   读 out/orgs/nuova/town/look_day.png、look_night.png 和 day.json、night.json
import { readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { closeBrowser, openPage, sleep } from '../../../../tools/site/browser.mjs'
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../../../..'), O = join(ROOT, 'out/orgs/nuova/town'), OUT = join(ROOT, 'docs/次级势力/新沃尔西尼/线框/第二轮/法院小样')
const face = pathToFileURL(join(ROOT, 'site/orgs/nuova/people/斥罪.webp')).href, { SIGN } = await import(pathToFileURL(join(ROOT, 'site/orgs/nuova/logos.js')).href)
const HEX = 'polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%)'
const CSS = `*{margin:0;box-sizing:border-box}body{width:1440px;height:900px;overflow:hidden;position:relative;font-family:"Songti SC";color:#f6ecdb;-webkit-font-smoothing:antialiased;background:#000}.bg{position:absolute;inset:0;width:1440px;height:900px}
.t{position:absolute;transform:translate(-50%,-50%)}.h{position:relative;clip-path:${HEX}}.h i{position:absolute;inset:2.4px;clip-path:${HEX};overflow:hidden;background:linear-gradient(#2b2726,#1b1919);display:grid;place-items:center}.h img{width:100%;height:100%;object-fit:cover}.h svg{width:60%;stroke:#e9dcc3;fill:#e9dcc3;stroke-width:0}
.t b{position:absolute;left:50%;top:calc(100% + 5px);transform:translateX(-50%);white-space:nowrap;font-size:16px;font-weight:700;text-align:center;line-height:21px;text-shadow:0 0 4px #000c,0 1px 3px #000,0 0 14px #000}.t b em{display:block;font-style:normal;font-size:14px;color:#ff7468}
.org{position:absolute;transform:translate(-50%,-50%);font-size:17px;font-weight:700;letter-spacing:.14em;white-space:nowrap;text-shadow:0 0 4px #000c,0 1px 3px #000,0 0 14px #000}.name{position:absolute;left:48px;top:34px;display:flex;gap:13px;align-items:center;font-size:26px;font-weight:700;text-shadow:0 1px 3px #000,0 0 16px #000}.name svg{height:40px}.back{position:absolute;left:56px;bottom:42px;font:14px "PingFang SC";text-shadow:0 0 5px #000,0 0 5px #000}`
const BOW = '<svg viewBox="0 0 40 40"><path d="M20 5v30M20 9C10 9 5 15 4 21M20 9c10 0 15 6 16 12M4 21l16-3 16 3" fill="none" stroke-width="2.6"/><path d="M20 2l-3.4 7h6.8zM17.600 27h4.800v9h-4.800z"/></svg>'
const sign = `<svg viewBox="${SIGN.viewBox.join(' ')}"><rect x="4" y="2.600" width="71.500" height="40" fill="#a22521"/><path d="${SIGN.d}" fill="#f5e6cd"/>${SIGN.pin ? `<path d="${SIGN.pin}" fill="#f5e6cd"/>` : ''}</svg>`
const token = (name, [x, y, r], inside, ring, more = '') => { const w = r * 1440 * 2 / 1.0 * Math.cos(Math.PI / 6) / Math.cos(0) * .965, h = w * 1.1547; return `<div class="t" style="left:${x * 1440}px;top:${y * 900}px"><div class="h" style="width:${w}px;height:${h}px;background:${ring}"><i>${inside}</i></div><b>${name}${more}</b></div>` }
const at = name => JSON.parse(readFileSync(join(O, `${name}.json`)))
const html = (name, over) => { const file = join(O, `sample_${name}.html`); writeFileSync(file, `<!doctype html><html lang="zh"><meta charset="utf-8"><style>${CSS}</style><img class="bg" src="look_${name}.png">${over}<div class="name">${sign}新沃尔西尼</div><div class="back">‹ 回到叙拉古</div></html>`); return file }
const day = at('day'), night = at('night'), rose = '#e9a7b4', court = '<div class="org" style="left:454px;top:388px">新沃尔西尼法院</div>'
const [[ax, ay, ar], [bx, by, br]] = [night.斥罪, night.卢娜].map(([x, y, r]) => [x * 1440, y * 900, r * 1440]), [p, q] = [[ax + ar * .84, ay + 4], [bx - br * .84, by - 4]], mid = [(p[0] + q[0]) / 2, Math.max(p[1], q[1]) + 22], d = `M${p}Q${mid} ${q}`
const pin = ([x, y]) => `<circle cx="${x + 1.500}" cy="${y + 3}" r="5.500" fill="#000" opacity=".5"/><circle cx="${x}" cy="${y}" r="5.400" fill="url(#pin)"/>`
const thread = `<svg class="bg" viewBox="0 0 1440 900" fill="none"><defs><radialGradient id="pin" cx=".35" cy=".3" r=".8"><stop stop-color="#ff9a8c"/><stop offset=".4" stop-color="#dc1c22"/><stop offset="1" stop-color="#6d080d"/></radialGradient><filter id="s" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="1.800"/></filter></defs><path d="${d}" transform="translate(6 34)" stroke="#000" stroke-opacity=".55" stroke-width="4" filter="url(#s)"/><path d="${d}" stroke="#6d080d" stroke-width="5.200"/><path d="${d}" stroke="#e3242a" stroke-width="3.800"/><path d="${d}" stroke="#ff9488" stroke-opacity=".6" stroke-width="1.300" stroke-dasharray="3.200 2.600"/>${pin(p)}${pin(q)}</svg>`
const files = { day: html('day', court + token('斥罪', day.斥罪, `<img src="${face}">`, rose) + token('卢娜', day.卢娜, BOW, rose)), night: html('night', court + thread + token('斥罪', night.斥罪, `<img src="${face}">`, '#e3242a', '<em>档案 ›</em>') + token('卢娜', night.卢娜, BOW, rose)) }
const { mkdirSync } = await import('node:fs'); mkdirSync(OUT, { recursive: true })
for (const [name, file] of Object.entries(files)) {   // 一张一张截，同时截会出坏图
  const page = await openPage({ width: 1440, height: 900 }); await page.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 2, mobile: false });   // 直接按 2 倍屏排版；用 clip 放大两倍时出过整张拼成小块的坏图
  await page.send('Page.navigate', { url: pathToFileURL(file).href }); await sleep(2500)
  const { data } = await page.send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: 1440, height: 900, scale: 1 } }); writeFileSync(join(OUT, { day: '小样_白天.png', night: '小样_天黑.png' }[name]), Buffer.from(data, 'base64')); await page.close()
}
await closeBrowser(); console.log('好了', OUT)
