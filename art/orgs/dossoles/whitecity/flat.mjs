// 没有显卡画布时网页用的那张现成图：把网页自己画的首屏（城、落点、地上的字，没有牌）存下来，横竖各一张。改了画面要重跑。
// 先起本机服务，再在项目文件夹里跑：node art/orgs/dossoles/whitecity/flat.mjs
import { writeFileSync } from 'node:fs'
import { closeBrowser, openPage, SITE, sleep } from '../../../../tools/site/browser.mjs'
for (const [mode, width, height] of [['wide', 1440, 900], ['tall', 820, 1180]]) {
  const page = await openPage({ width, height, density: 1.5, reducedMotion: true })
  await page.send('Page.navigate', { url: `${SITE}?n=bolivar&o=dossoles` })
  await page.until('window.terra && terra.orgs.current?.view.town?.loaded && !terra.orgs.current.view.frame'); await sleep(200)
  const data = await page.run(`(() => { const v = terra.orgs.current.view; v.applyTown(); return v.canvas.toDataURL('image/webp', .86) })()`)
  const bytes = Buffer.from(data.split(',')[1], 'base64')
  writeFileSync(new URL(`../../../../site/orgs/dossoles/img/${mode}-still.webp`, import.meta.url), bytes)
  console.log(mode, Math.round(bytes.length / 1024), 'KB'); await page.close()
}
await closeBrowser()
