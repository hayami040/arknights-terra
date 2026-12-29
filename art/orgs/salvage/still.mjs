// 海的静图：没有 WebGL2 的浏览器用。就用网页里那支着色程序画一张存下来。用法：node art/orgs/salvage/still.mjs（先起网页服务）
import { writeFileSync } from 'node:fs'
import { closeBrowser, openPage, SITE } from '../../../tools/site/browser.mjs'
const page = await openPage({ width: 600, height: 400, density: 1 }), img = new URL('../../../site/orgs/salvage/img/', import.meta.url)
await page.send('Page.navigate', { url: SITE }); await page.until('document.readyState === "complete"')
for (const mode of ['wide', 'long', 'tall']) {
  await page.run(`window.shot = null; (async () => {
    const { Sea, BODY } = await import('${SITE}orgs/salvage/sea.js'), { STAGES } = await import('${SITE}orgs/salvage/layout.js'), size = STAGES['${mode}'].size, at = name => '${SITE}orgs/salvage/img/' + name
    const canvas = document.createElement('canvas'), sea = Sea.create(canvas), [w, h] = size.map(v => v * BODY); sea.resize(w, h, 1)
    await sea.load({ body: at('sea-body-${mode}.webp'), marks: at('sea-marks-${mode}.webp'), waves: at('waves.png') })
    sea.draw({ shift: [0, 0], zoom: 1, unit: 1, size, reach: 1, stand: 1 }, 20); shot = canvas.toDataURL('image/webp', .86); sea.destroy() })().catch(e => { shot = 'bad ' + e }); 1`)
  await page.until('window.shot', 20000); const shot = await page.run('shot'); if (shot.startsWith('bad')) { console.log(shot); continue }
  const bytes = Buffer.from(shot.split(',')[1], 'base64'); writeFileSync(new URL(`sea-still-${mode}.webp`, img), bytes); console.log(mode, Math.round(bytes.length / 1024), 'KB')
}
await page.close(); await closeBrowser()
