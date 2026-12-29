// 16 个人逐个点开，各种窗口各拼一张总表，给眼睛看。1440 那张连每个人的档案都有。先起本机服务。
// 用法：node tools/site/orgs/milliarium_everyone.mjs      出 docs/次级势力/深海猎人和弥利亚留姆/检查/每个人点开_*.jpg
import { spawnSync } from 'node:child_process'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { closeBrowser, openPage, SITE } from '../browser.mjs'
const OUT = join(dirname(fileURLToPath(import.meta.url)), '../../../docs/次级势力/深海猎人和弥利亚留姆/检查')
for (const [name, width, height] of [['1440', 1440, 900], ['1280', 1280, 720], ['1920', 1920, 1080], ['竖窗', 820, 1180]]) {
  const page = await openPage({ width, height, reducedMotion: true })
  await page.send('Page.navigate', { url: SITE + '?n=aegir&o=milliarium' })
  await page.until('window.terra && terra.orgs.current?.view?.chart?.ready && !terra.stage.moving && !terra.orgs.current.view.frame', 20000)
  const files = []
  for (const who of [null, ...await page.run('terra.orgs.current.view.order')]) for (const file of who && (name === '1440' || who === '斯卡蒂' || who === '布兰都斯') ? [false, true] : [false]) {
    await page.run(`(() => { const v = terra.orgs.current.view; v.show({ person: ${JSON.stringify(who)}, file: ${file} }, { instant: true }); if (v.person && !v.file) v.heatUp(v.tiesOf(v.person)[0]) })()`)
    await page.until('!terra.orgs.current.view.frame')
    await new Promise(done => setTimeout(done, 350))
    files.push(await page.shot(join(OUT, `.${name}_${files.length}.png`)))
  }
  if (page.problems.length) console.log(page.problems.join('\n'))
  await page.close()
  spawnSync('art/r.sh', ['-c', `
import sys, os
from PIL import Image
a = [Image.open(f).convert('RGB') for f in sys.argv[2:]]; w = 720 if a[0].width > a[0].height else 480; h = a[0].height * w // a[0].width; c = 4 if w > 500 else 5; s = Image.new('RGB', (c * w, -(-len(a) // c) * h))
for i, x in enumerate(a): s.paste(x.resize((w, h), 1), (i % c * w, i // c * h))
s.save(sys.argv[1], quality=88)
for f in sys.argv[2:]: os.remove(f)`, join(OUT, `每个人点开_${name}.jpg`), ...files], { stdio: 'inherit' })
  console.log(name, files.length)
}
await closeBrowser()
