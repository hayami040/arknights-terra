// 建筑档案每段动作的帧数。先起本机服务：node tools/site/places/perf.mjs
// 要在机器空的时候量；最后一行写着量的时候机器有多忙。预期超过 25 毫秒的都是 0 帧
import { loadavg } from 'node:os'
import { closeBrowser, openPage } from '../browser.mjs'

const page = await openPage({ width: 1440, height: 900, density: 2 })
const still = '(!terra.places.id || (terra.places.current.view.loaded && !terra.places.current.view.request))'
const record = action => page.run(`(async () => {
  const times = []; let on = true
  const tick = now => { times.push(now); if (on) requestAnimationFrame(tick) }
  requestAnimationFrame(tick); await new Promise(done => setTimeout(done, 100))
  ${action}
  await new Promise(done => setTimeout(done, 1300)); on = false
  const gaps = times.slice(1).map((t, i) => t - times[i])
  return { 帧: gaps.length, 超过25毫秒: gaps.filter(gap => gap > 25).length, 最长: Math.round(Math.max(...gaps)) } })()`)
const steps = [
  ['?n=kjerag', '打开', `document.querySelector('.spot[href*="huxin"]').click()`],
  [null, '换一座', `document.querySelector('.places .others a:not([hidden])').click()`],
  [null, '收起', `document.querySelector('.places .leave').click()`],
  ['?n=kazdel', '打开一座要提亮的', `document.querySelector('.spot[href*="scar"]').click()`],
  [null, '半路反悔', `history.back(); setTimeout(() => history.forward(), 200)`],
]
for (const [address, name, action] of steps) {
  if (address) { await page.goto(address); await page.until(`document.querySelector('.spot')`) }
  await page.until(still)
  console.log(name, JSON.stringify(await record(action)))
}
await page.close()
await closeBrowser()
console.log(`机器一分钟平均负载 ${loadavg()[0].toFixed(0)}${loadavg()[0] > 20 ? '，太忙，上面的数不作准' : ''}`)
