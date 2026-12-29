// 没有显卡画布的浏览器用的现成图：让网页自己画一张亮场，存成 site/orgs/kawalerielki/img/wide-still.webp、tall-still.webp。先起本机服务。用法：node still.mjs
import { writeFileSync } from 'node:fs'
import { closeBrowser, openPage } from '../../../../tools/site/browser.mjs'
for (const [mode, width, height] of [['wide', 1440, 900], ['tall', 820, 1180]]) {
  const page = await openPage({ width, height })
  await page.send('Page.navigate', { url: 'http://127.0.0.1:8794/?n=kazimierz&o=kawalerielki' })
  await page.until('window.terra && terra.orgs.current?.view?.hall?.loaded && !terra.stage.moving && !terra.orgs.current.view.frame', 40000)
  const data = await page.run(`(async () => { const v = terra.orgs.current.view, { SPOTS } = await import('./orgs/kawalerielki/spots.js'), { placesFor } = await import('./orgs/kawalerielki/place.js'), [x0, y0, x1, y1] = placesFor('${mode}').shot.frame, all = [x0, y0, x1 - x0, y1 - y0]
    v.rest(); v.hall.resize(all[2], all[3], 1.25, { mode: '${mode}', view: all, end: v.layout.end }); v.hall.draw({ clock: 1.5, seen: 1, bright: 1, dark: .8, time: 40, stir: 0, zoom: 0, file: 0, swapped: 1, houses: { nearl: 1, union: 1, armorless: 1, pinus: 1, board: 1 }, pools: [], chase: [], papers: 0 }); return v.canvas.toDataURL('image/webp', .86) })()`)
  const file = new URL(`../../../../site/orgs/kawalerielki/img/${mode}-still.webp`, import.meta.url)
  writeFileSync(file, Buffer.from(data.split(',')[1], 'base64')); console.log(mode, page.problems.join() || '好了')
  await page.close()
}
await closeBrowser()
