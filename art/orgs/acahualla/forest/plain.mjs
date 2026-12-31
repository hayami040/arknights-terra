// 没有显卡画布时用的整张图：从网页自己的画布里导出来，所以和平时看到的一样。改过底图、光以后跑：node art/orgs/acahualla/forest/plain.mjs
// 写 site/orgs/acahualla/img/<wide|tall>-still-<day|shade>.webp
import { writeFileSync } from 'node:fs'
import { closeBrowser, openPage, SITE } from '../../../../tools/site/browser.mjs'
const IMG = process.argv[2] ?? new URL('../../../../site/orgs/acahualla/img', import.meta.url).pathname      // 网址用环境变量 SITE 换，图放哪写在后面
const V = 'terra.orgs.current.view'
for (const [mode, w, h] of [['wide', 1440, 900], ['tall', 820, 1180]]) {
  const p = await openPage({ width: w, height: h, density: 1, reducedMotion: true }); await p.send('Page.navigate', { url: SITE + '?n=sargon&o=acahualla' }); await p.until(`window.terra?.orgs?.current?.view?.forest?.loaded && !${V}.frame`, 25000)
  for (const [name, shade] of [['day', 0], ['shade', 1]]) {
    const data = await p.run(`(async () => { const { SCENE } = await import('/orgs/acahualla/scene.js'), f = ${V}.forest, plan = SCENE['${mode}'], [, , W, H] = plan.frame, c = f.canvas, was = [c.width, c.height]; c.width = W; c.height = H; f.draw({ view: plan.frame, shade: ${shade}, lit: [.7, .7, .7, .7, .7].map(v => v * ${shade}), chosen: -1, lines: [], time: 40, stir: 0, veil: 0, leaves: null, file: null, deep: [0, 0, 0] }); const d = c.toDataURL('image/webp', .84); [c.width, c.height] = was; return d })()`)
    const file = `${decodeURI(IMG)}/${mode}-still-${name}.webp`, bytes = Buffer.from(data.split(',')[1], 'base64'); writeFileSync(file, bytes); console.log(mode, name, bytes.length >> 10, 'KB')
  }
  await p.close()
}
await closeBrowser()
