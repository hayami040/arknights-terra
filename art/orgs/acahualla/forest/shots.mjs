// 拍网页里的样子：node art/orgs/acahualla/forest/shots.mjs 输出文件夹 [宽x高[@清晰度]] 项… ；每一项是 - （首屏）、名字、名字/f（档案）、名字>另一个（指着他俩那条线）
import { resolve } from 'node:path'
import { closeBrowser, openPage, sleep } from '../../../../tools/site/browser.mjs'
const [out, ...rest] = process.argv.slice(2), size = /^\d+x\d+/.test(rest[0]) ? rest.shift() : '1440x900@2', [, w, h, d = 1] = size.match(/^(\d+)x(\d+)(?:@([\d.]+))?/).map(Number), V = 'terra.orgs.current.view'
const p = await openPage({ width: w, height: h, density: d }); await p.send('Page.navigate', { url: 'http://127.0.0.1:8794/?n=sargon&o=acahualla' })
await p.until(`window.terra?.orgs?.current?.view && !terra.stage.moving && !${V}.frame && getComputedStyle(terra.orgs.current.root).opacity === '1'`, 25000).catch(e => console.log(String(e.message).slice(0, 80)))
for (const item of rest) {
  const [name, tail] = item.split(/[/>]/), filed = item.endsWith('/f'); await p.run(`${V}.show(${name === '-' ? '{}' : JSON.stringify({ person: name, file: filed })}, { instant: true }); 1`)
  if (filed) await p.until(`!${V}.forest || ${V}.forest.hung(${V}.sectionOf(${JSON.stringify(name)}), ${V}.layout.mode)`, 8000).catch(() => console.log('旗没到'))
  if (tail && !filed) await p.run(`${V}.heatUp(${V}.tiesOf(${JSON.stringify(name)}).find(t => [t.a, t.b].includes(${JSON.stringify(tail)}))); 1`)
  await p.until(`!${V}.frame`, 8000).catch(() => {}); await sleep(350); await p.shot(resolve(out, `${size.replace('@', '_')}_${item.replace(/[/>]/g, '_')}.png`))
}
if (p.problems.length) console.log(p.problems.join('\n').slice(0, 1500)); await p.close(); await closeBrowser(); console.log('好了')
