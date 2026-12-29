// 改了共用代码以后，拿旧版和新版的同一批静止画面逐像素比：差一个像素都报。先起两个服务，旧版那份从 site/versions/ 复制（图要一起接上）。用法：
//   node tools/site/same.mjs http://127.0.0.1:8795/            全部画面，1440×900 和 820×1180 各一张
//   node tools/site/same.mjs http://127.0.0.1:8795/ 莱茵 炎     只比名字里带这些字的
// 新版默认是 http://127.0.0.1:8794/，用环境变量 SITE 换。不一样的两张图留在 tools/site/_tmp/same/，看完自己清。
import { spawnSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { closeBrowser, HERE, openPage, SITE, sleep, TMP } from './browser.mjs'

const [old, ...only] = process.argv.slice(2)
if (!/^http/.test(old ?? '')) { console.log('第一个参数写旧版的网址，如 http://127.0.0.1:8795/'); process.exit(1) }

const inOrg = `terra.orgs.current && getComputedStyle(terra.orgs.current.root).opacity === '1' && !terra.orgs.current.view.frame`
/** 名字、地址、到了以后指着谁 */
const STATES = [
  ['远景', ''], ['远景指着萨尔贡', '', { nation: 'sargon' }], ['远景指着塔露拉', '', { person: '塔露拉' }],
  ['炎', '?n=yan'], ['乌萨斯', '?n=ursus'], ['谢拉格', '?n=kjerag'], ['哥伦比亚', '?n=columbia'],
  ['哥伦比亚指着塞雷娅', '?n=columbia', { person: '塞雷娅' }], ['哥伦比亚指着总部', '?n=columbia', { building: 'rhine' }],
  ['叙拉古点着拉普兰德', '?n=siracusa&p=拉普兰德'], ['炎指着陈', '?n=yan', { person: '陈' }],
  ['莱茵首屏', '?n=columbia&o=rhine'], ['莱茵选缪尔赛思', '?n=columbia&o=rhine&p=缪尔赛思'], ['莱茵选赫默', '?n=columbia&o=rhine&p=赫默'],
  ['莱茵档案缪尔赛思', '?n=columbia&o=rhine&p=缪尔赛思&f=1'], ['莱茵档案克丽斯腾', '?n=columbia&o=rhine&p=克丽斯腾&f=1'],
].filter(([name]) => !only.length || only.some(word => name.includes(word)))

async function shoot(page, site, [name, address, point], file) {
  await page.send('Page.navigate', { url: 'about:blank' }); await sleep(50)
  await page.move(1, 1)
  await page.send('Page.navigate', { url: new URL(address, site).href })
  if (address.includes('&o=')) await page.until(`window.terra && !terra.stage.moving && ${inOrg} && [...terra.pictures.entries.values()].every(entry => !entry.loading)`, 90000)
  else { await page.until('window.terra'); await page.settled(90000) }
  if (point) {
    const spot = await page.run(`(() => { const [kind, key] = ${JSON.stringify(Object.entries(point)[0])}
      const mark = [...terra.marks.marks.values()].find(m => m.kind === kind && (m.name === key || m.place === key)), shape = mark.element.querySelector('.area') ?? mark.element, r = shape.getBoundingClientRect()
      for (let i = 1; i < 20; i += 1) for (let j = 1; j < 20; j += 1) { const x = r.x + r.width * ((.45 + i * .37) % 1), y = r.y + r.height * ((.4 + j * .29) % 1); if (mark.element.contains(document.elementFromPoint(x, y))) return [x, y] } })()`)
    await page.move(...spot)
  }
  await sleep(700)
  await page.until(`!document.querySelector('.back.shown') && !terra.stage.frameRequested`)      // “回到泰拉”自己隐去以后才算静止
  if (address.includes('&f=1')) {
    // 档案刚从小放大到停稳，Chrome 会留着放大途中栅格化的那一份图，每次不一样（同一份代码连拍两次也差几百个像素）；换一下窗口大小让它按停稳的样子重画
    const [w, h] = await page.run('[innerWidth, innerHeight]')
    await page.size(w - 40, h - 40); await sleep(300); await page.size(w, h); await sleep(600)
    await page.until(`!terra.stage.frameRequested && ${inOrg}`)
  }
  await sleep(300)
  await page.shot(file)
  return readFileSync(file)
}

let different = 0
for (const [width, height] of [[1440, 900], [820, 1180]]) {
  const page = await openPage({ width, height })
  for (const state of STATES) {
    const files = ['旧', '新'].map(which => join(TMP, 'same', `${state[0]}_${width}_${which}.png`))
    // Chrome 画头像的裁切边时，同一份代码连拍也会有一两个像素差一级，在两三种结果之间跳。所以不一样时两边各多拍几次，拍得出同一张才算一样
    const seen = [[], []]
    let same = false
    let rounds = 0
    for (; rounds < 6 && !same; rounds += 1) {
      seen[0].push(await shoot(page, old, state, files[0]))
      seen[1].push(await shoot(page, SITE, state, files[1]))
      same = seen[0].some(a => seen[1].some(b => a.equals(b)))
    }
    if (same) spawnSync('trash', files)
    else different += 1
    console.log(`${same ? '一样  ' : '不一样'} ${state[0]} ${width}×${height}${same ? (rounds > 1 ? `（第 ${rounds} 轮拍出同一张）` : '') : `：看 ${files.join(' 和 ')}`}`)
  }
  if (page.problems.length) console.log(`页面报错：${page.problems.join('；')}`)
  await page.close()
}
await closeBrowser()
console.log(different ? `不一样的 ${different} 张` : `全部相同，共 ${STATES.length * 2} 张`)
process.exit(different ? 1 : 0)
