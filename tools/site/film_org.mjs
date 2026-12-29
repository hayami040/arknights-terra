// 建筑里面的界面，把一段动效定格成一排图，看先后和接缝。先起本机服务。用法：
//   node tools/site/film_org.mjs <代号> <哪一段> [时刻,时刻,…] [--columns 4] [--size 1440x900] [--out 文件夹]
//   现成的几段：in 推进去  out 退出来  pick 选一个人  swap 换一个人  file 打开档案  turn 在档案里换人  back 收起档案
//   node tools/site/film_org.mjs <代号> 名字 地址 动作 时刻,时刻,…          自己指定：动作是页面里的一句话，在这个地址停稳以后做
// 时刻是动作之后第几秒。图在 tools/site/_tmp/film/<代号>_<哪一段>.png，--out 换文件夹。点谁照 check_<代号>.mjs 里的 hero、partner、other。
// 例：node tools/site/film_org.mjs rhine in 0.3,0.6,0.9,1.2,1.5,1.8,2.2,3
//     node tools/site/film_org.mjs rhine 换两次 "?n=columbia&o=rhine&p=缪尔赛思" "document.querySelector('.plate.chosen').click()" 0.1,0.3,0.5
// 时间由脚本一格一格往前拨，不受这台电脑快慢影响，所以只看画面对不对；顺不顺要在浏览器里看，或者跑 perf_org.mjs
import { spawnSync } from 'node:child_process'
import { mkdirSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { closeBrowser, HERE, openPage, sleep, TMP } from './browser.mjs'
import { probeSource, toolsFor } from './org_checks.mjs'

const flag = (name, normal) => { const i = process.argv.indexOf(`--${name}`); return i < 0 ? normal : process.argv.splice(i, 2)[1] }
const columns = flag('columns', '4')
const [width, height] = flag('size', '1440x900').split('x').map(Number)
const folder = resolve(flag('out', join(TMP, 'film')))
const [,, code, name, ...rest] = process.argv
if (!code || !name) { console.log('写上是哪一家、哪一段，如 node tools/site/film_org.mjs rhine in'); process.exit(1) }
const { org } = await import(`./check_${code}.mjs`)
const { HOME, NEAR, VIEW, at, link, doorElement } = toolsFor(org)
const row = who => `probe.rows(${VIEW}).find(r => r.nation === null && r.name === ${JSON.stringify(who)}).link.click()`
const READY = {
  in: [NEAR, `${doorElement}.click()`, '0.3,0.6,0.9,1.2,1.5,1.8,2.2,3'],
  out: [HOME, `probe.leave(${VIEW}).click()`, '0.1,0.3,0.5,0.7,0.9,1.2,1.6,2.1'],
  pick: [HOME, `${link(org.hero)}.click()`, '0.05,0.1,0.2,0.3,0.4,0.5,0.6,0.8'],
  swap: [at(org.hero), `${link(org.partner)}.click()`, '0.05,0.1,0.2,0.3,0.4,0.5,0.6,0.8'],
  file: [at(org.hero), `${link(org.hero)}.click()`, '0.1,0.2,0.3,0.5,0.7,0.9,1.1,1.4'],
  turn: [at(org.partner, true), row(org.other), '0.1,0.2,0.3,0.5,0.7,0.9,1.1,1.4'],
  back: [at(org.hero, true), `probe.putBack(${VIEW}).click()`, '0.1,0.2,0.3,0.4,0.5,0.7,0.9,1.2'],
}
if (rest.length < 3 && !READY[name]) { console.log(`没有叫“${name}”的现成一段，有：${Object.keys(READY).join('、')}；自己指定要写全 地址 动作 时刻`); process.exit(1) }
const [address, action, times] = rest.length >= 3 ? rest : [READY[name][0], READY[name][1], rest[0] ?? READY[name][2]]
mkdirSync(folder, { recursive: true })
const page = await openPage({ width, height })
await page.send('Page.addScriptToEvaluateOnNewDocument', { source: probeSource(org) })
await page.send('Page.addScriptToEvaluateOnNewDocument', { source: `
  const real = window.requestAnimationFrame.bind(window); let held = []; window.hold = false; window.clock = 0
  window.requestAnimationFrame = run => hold ? held.push(run) : real(run)
  window.walk = async seconds => { for (let i = 0; i < Math.round(seconds * 60); i += 1) { clock += 1000 / 60; const now = held; held = []; for (const run of now) run(clock); await 0 } await new Promise(done => real(() => real(done))) }
  window.freeze = () => { hold = true; clock = performance.now() }` })
await page.send('Page.navigate', { url: new URL(address, process.env.SITE ?? 'http://127.0.0.1:8794/').href })
await page.until('window.terra && !terra.stage.moving && !terra.stage.frameRequested', 12000)
await page.run(`terra.stage.fetchPictures('${code}'); terra.orgs.warm('${code}').then(() => 1)`)
await page.until('[...terra.pictures.entries.values()].every(entry => !entry.loading)', 12000)
await page.until('!terra.orgs.current || !terra.orgs.current.view.frame')
await sleep(500)
await page.run(`freeze(); ${action}; 1`)
const files = []
let now = 0
for (const time of times.split(',').map(Number)) {
  await page.run(`walk(${time - now})`)
  now = time
  files.push(await page.shot(join(folder, `.${code}_${name}_${files.length}.png`)))
}
if (page.problems.length) console.log(page.problems.join('\n'))
await page.close()
await closeBrowser()
const out = join(folder, `${code}_${name}.png`)
spawnSync(join(HERE, '../../art/r.sh'), [join(HERE, 'sheet.py'), out, columns, '640', ...files], { stdio: 'inherit' })
spawnSync('trash', files)
console.log('看', out)
