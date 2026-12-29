// 静帧：打开真网页，页面停稳后在那一页里把街和四块牌照出来的光换成 out/orgs/lungmen/night/web/ 里的新图，再截图。site/ 一个字不改。
// 用法：node art/orgs/lungmen/night/still.mjs 输出文件夹 [名字=地址后缀 …]，如 首屏= '点陈=&p=陈'；名字以“竖”开头的用 820×1180 的竖窗和 tall 那套图
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { openPage, closeBrowser, sleep, SITE } from '../../../../tools/site/browser.mjs'
const DIR = fileURLToPath(new URL('../../../../out/orgs/lungmen/night/web/', import.meta.url)), [out, ...jobs] = process.argv.slice(2)
const data = f => `data:image/webp;base64,${readFileSync(DIR + f).toString('base64')}`, glows = JSON.parse(readFileSync(DIR + 'glows.json', 'utf8'))
await Promise.all((jobs.length ? jobs : ['首屏=']).map(async job => {
  const cut = job.indexOf('='), name = job.slice(0, cut), side = name.startsWith('竖') ? 'tall' : 'wide', [width, height] = side === 'tall' ? [820, 1180] : [1440, 900], p = await openPage({ width, height, density: 2 })
  try {
    await p.send('Page.navigate', { url: new URL(`?n=yan&o=lungmen${job.slice(cut + 1)}`, SITE).href })
    await p.until("window.terra?.orgs?.current?.id==='lungmen' && !terra.stage.moving && getComputedStyle(terra.orgs.current.root).opacity==='1' && !terra.orgs.current.view.frame", 25000)
    const swapped = await p.run(`(async () => { const v = terra.orgs.current.view, { GLOWS } = await import('/orgs/lungmen/glows.js'), pics = ${JSON.stringify(Object.fromEntries(Object.keys(glows[side]).map(k => [k, data(`glow-${side}-${k}.webp`)])))}
      const same = [...v.sign.values()].filter(s => s.glow).length; Object.assign(GLOWS.${side}, ${JSON.stringify(glows[side])}); v.street.src = ${JSON.stringify(data(`street-${side}.webp`))}; await v.street.decode()
      for (const s of v.sign.values()) if (s.glow && pics[s.key]) { s.glow.src = pics[s.key]; await s.glow.decode() }
      v.resize(...v.size); return same + 1 })()`)
    await sleep(700); await p.shot(`${out}/${name}.png`); console.log(name, `换了 ${swapped} 张`, JSON.stringify(p.problems))
  } catch (e) { console.log(name, '出错', String(e).slice(0, 300)) }
  await p.close()
}))
await closeBrowser()
