// 台面上嵌的星和细槽：和壁画同一套图形，画成一张黑白图（白 = 嵌了暗石头）。铺的范围是设计像素 x −1080..2520、y −675..1575。
// node art/orgs/athenus/mural/inlay.mjs  → art/orgs/athenus/mural/floor_inlay.png（给推进图）和 site/orgs/athenus/img/inlay.webp（给网页）
import { writeFileSync } from 'node:fs'
import { closeBrowser, openPage } from '../../../../tools/site/browser.mjs'
const { SPIKES, RAYS } = await import(process.env.SCENERY ?? '../../../../site/orgs/athenus/scenery.js')
const { WIDE, HUB } = await import((process.env.SCENERY ?? '../../../../site/orgs/athenus/scenery.js').replace('scenery', 'layout'))
const [hx, hy, h] = WIDE.hero
const hub = [hx + HUB[0] * h, hy + HUB[1] * h]
const page = await openPage({ width: 400, height: 300 })
const draw = (W, type) => page.run(`(() => {
  const c = document.createElement('canvas'); c.width = ${W}; c.height = ${W} * 2250 / 3600; const g = c.getContext('2d'), k = c.width / 3600
  g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height); g.setTransform(k, 0, 0, k, 1080 * k, 675 * k); g.lineJoin = 'round'; g.lineCap = 'round'
  const line = (r, w, a) => { g.strokeStyle = 'rgb(255 255 255 / ' + a + ')'; g.lineWidth = w; g.beginPath(); g.arc(720, ${WIDE.ring[0]}, r, 0, 7); g.stroke() }
  line(501, 92, .30); for (const [r, w, a] of [[455, 3, .9], [547, 3, .9], [205, 7, .5], [262, 10, .45], [330, 3, .7], [392, 6, .45], [582, 2.5, .7], [622, 5, .5], [670, 2.5, .7], [780, 9, .4], [905, 3, .6], [1060, 12, .35], [1300, 3, .5], [1560, 12, .35], [1900, 3, .5]]) line(r, w, a)
  g.translate(${hub}); g.scale(${h / 480}, ${h / 480})
  const spikes = ${JSON.stringify(SPIKES)}, rays = ${JSON.stringify(RAYS)}
  const poly = (p, close) => { g.beginPath(); p.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); close && g.closePath() }
  const body = []; spikes.forEach(([x, y], i) => { const [p, q] = spikes[(i + 1) % 6], a = (x + p) / 2, b = (y + q) / 2, m = 51 / Math.hypot(a, b); body.push([x, y], [a * m, b * m]) })
  for (const r of rays) { poly(r); g.fillStyle = '#000'; g.globalAlpha = .6; g.fill(); g.globalAlpha = 1; g.strokeStyle = '#fff'; g.lineWidth = 5; g.stroke() }
  poly(body, true); g.strokeStyle = '#000'; g.lineWidth = 14; g.stroke(); g.fillStyle = '#fff'; g.fill()
  return c.toDataURL('${type}', .82) })()`)
for (const [w, type, file] of [[4096, 'image/png', new URL('floor_inlay.png', import.meta.url)], [2048, 'image/webp', process.env.WEB ?? new URL('../../../../site/orgs/athenus/img/inlay.webp', import.meta.url)]]) {
  const data = Buffer.from((await draw(w, type)).split(',')[1], 'base64'); writeFileSync(file, data); console.log(String(file).split('/').at(-1), data.length)
}
console.log('星心在图上', ((hub[0] + 1080) / 3600).toFixed(5), ((hub[1] + 675) / 2250).toFixed(5))
await page.close(); await closeBrowser(); process.exit(0)
