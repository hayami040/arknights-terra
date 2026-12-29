// 没有显卡画布的浏览器用的备用图：从网页里拍一张停稳的旗，只留布，杆子和名条另画。先起本机服务。布的贴图或光改过以后重拍。
// 用法：node art/orgs/reunion/still.mjs      出 site/orgs/reunion/img/{wide,tall}-flag.webp
import { spawnSync } from 'node:child_process'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { closeBrowser, openPage, sleep } from '../../../tools/site/browser.mjs'

const ROOT = fileURLToPath(new URL('../../../', import.meta.url))
for (const [kind, width, height] of [['wide', 1530, 900], ['tall', 820, 1180]]) {
  const page = await openPage({ width, height, density: 2, reducedMotion: true })
  await page.send('Page.navigate', { url: 'http://127.0.0.1:8794/?n=ursus&o=reunion' })
  await page.until('window.terra?.orgs.current?.view.ready === true && terra.orgs.current.view.open.value === 1 && !terra.orgs.current.view.frame', 20000)
  await page.run(`(() => { const v = terra.orgs.current.view; for (const t of v.tag.values()) t.seen = 0; v.applyWind(); document.head.append(Object.assign(document.createElement('style'), { textContent: '.reunion .folk, .reunion .ways { display: none !important }' })); return v.pole.style.display = 'none' })()`)
  await sleep(600); const f = join(tmpdir(), `reunion_still_${kind}.png`); await page.shot(f); await page.close()
  console.log(kind, spawnSync(join(ROOT, 'art/r.sh'), ['-c', `from PIL import Image; import os; p='${ROOT}site/orgs/reunion/img/${kind}-flag.webp'; Image.open('${f}').convert('RGB').save(p, quality=86, method=6); print(os.path.getsize(p)//1024,'KB')`]).stdout.toString().trim())
  spawnSync('trash', [f])
}
await closeBrowser()
