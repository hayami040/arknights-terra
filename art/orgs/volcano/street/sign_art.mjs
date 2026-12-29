// 把描好的店招（site/orgs/volcano/logos.js 的 bar）印成透明底的图，给灯牌贴面用。node art/orgs/volcano/street/sign_art.mjs
import { writeFileSync } from 'node:fs'
import { closeBrowser, openPage } from '../../../../tools/site/browser.mjs'
import { LOGOS } from '../../../../site/orgs/volcano/logos.js'
const { box, body } = LOGOS.bar, page = await openPage({ width: 1024, height: 1024, density: 1 })
await page.send('Page.navigate', { url: 'data:text/html,<title>x</title>' })
const data = await page.run(`(async () => { const i = new Image(); i.src = 'data:image/svg+xml,' + encodeURIComponent(${JSON.stringify(`<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1536" viewBox="${box.join(' ')}">${body}</svg>`)}); await i.decode(); const c = document.createElement('canvas'); c.width = c.height = 1536; c.getContext('2d').drawImage(i, 0, 0, 1536, 1536); return c.toDataURL('image/png') })()`)
writeFileSync(new URL('../../../../out/orgs/volcano/street/sign_bar.png', import.meta.url), Buffer.from(data.split(',')[1], 'base64')); await page.close(); await closeBrowser(); console.log('好了')
