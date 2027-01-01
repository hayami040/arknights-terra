// 建筑里面的界面走一遍要多少帧：推进、选人、换人、打开档案、换档案、放回、退出。用法：
//   node tools/site/perf_org.mjs <代号> [--slow 4] [--size 1440x900]
// 点谁照 check_<代号>.mjs 里写的 hero、partner、other。别人在渲染、自测时量不准，所以会自己排队：
// 等机器空下来才开始量，量的时候有别的活插进来，这次的数不算、自动重量（规矩在 line.sh）。
import { cpus, loadavg } from 'node:os'
import { closeBrowser, openPage, sleep } from './browser.mjs'
import { probeSource, toolsFor } from './org_checks.mjs'
import { lineUp } from './line.mjs'

await lineUp('perf')

const flag = (name, normal) => { const i = process.argv.indexOf(`--${name}`); return i < 0 ? normal : process.argv.splice(i, 2)[1] }
const slow = Number(flag('slow', 1))
const [width, height] = flag('size', '1440x900').split('x').map(Number)
const code = process.argv[2]
if (!code) { console.log('写上是哪一家，如 node tools/site/perf_org.mjs rhine'); process.exit(1) }
const { org } = await import(`./check_${code}.mjs`)
const { NEAR, VIEW, link, doorElement } = toolsFor(org)
const page = await openPage({ width, height, density: 2 })
await page.send('Page.addScriptToEvaluateOnNewDocument', { source: probeSource(org) })
await page.goto(NEAR)
await page.run(`terra.stage.fetchPictures('${code}'); terra.orgs.warm('${code}').then(() => 1)`)
await page.until(`[...terra.pictures.entries.values()].every(e => !e.loading)`)
await sleep(600)
if (slow > 1) await page.send('Emulation.setCPUThrottlingRate', { rate: slow })
await page.run(`window.gaps = []; let last = 0; (function beat(now) { if (last) gaps.push(now - last); last = now; requestAnimationFrame(beat) })()`)
const row = name => `probe.rows(${VIEW}).find(r => r.nation === null && r.name === ${JSON.stringify(name)}).link.click()`
let late = 0
for (const [name, action, wait] of [
  ['推进、开场', `${doorElement}.click()`, 4200], [`选${org.hero}`, `${link(org.hero)}.click()`, 1200], [`换成${org.partner}`, `${link(org.partner)}.click()`, 1200],
  ['打开档案', `${link(org.partner)}.click()`, 1700], [`换成${org.other}的档案`, row(org.other), 1700], ['放回', `probe.putBack(${VIEW}).click()`, 1300], ['退出', `probe.leave(${VIEW}).click()`, 2600]]) {
  await page.run(`gaps.length = 0; ${action}; 1`)
  await sleep(wait)
  const gaps = (await page.run('gaps')).slice(1).sort((a, b) => a - b)
  const over = gaps.filter(g => g > 25).length
  late += over
  console.log(`${name}：${gaps.length} 帧，中位 ${gaps[gaps.length >> 1].toFixed(1)} 毫秒，最长 ${gaps.at(-1).toFixed(1)}，超过 25 毫秒的 ${over} 帧`)
}
if (page.problems.length) console.log(page.problems.join('\n'))
if (late) console.log(`有 ${late} 帧超了。机器现在的负荷 ${loadavg()[0].toFixed(1)}，一共 ${cpus().length} 个核${loadavg()[0] > cpus().length * .5 ? '：偏忙，空一点再量一次' : ''}`)
await page.close()
await closeBrowser()
