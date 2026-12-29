// 推进建筑的开头有没有空洞（高楼旁边闪的黑块）：一格一格往里推，每一格都把最底下的远景涂成红的、上面几层涂成绿的，还露着红的就是没画到。先起本机服务。用法：
//   node tools/site/push_holes.mjs                     全部，约 20 秒
//   node tools/site/push_holes.mjs lungmen wetland     只查这几家
// 应该每家都是 0。改过 painter.js、stage.js，或者重出过 depth-0.png 以后跑一遍。退出来走的是同一条镜头路线，画法一样，不另查
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { closeBrowser, HERE, openPage, SITE, sleep } from './browser.mjs'
import { probeSource, toolsFor } from './org_checks.mjs'

const FRAMES = 75                       // 头 1.25 秒，近景到这时早被盖住了
const orgs = JSON.parse(readFileSync(join(HERE, '../../site/data/orgs.json')))
const queue = process.argv.length > 2 ? process.argv.slice(2) : Object.keys(orgs)
const TOOLS = `
  const real = window.requestAnimationFrame.bind(window); let held = []; window.hold = false; window.clock = 0
  window.requestAnimationFrame = run => hold ? held.push(run) : real(run)
  window.freeze = () => { hold = true; clock = performance.now() }
  window.step = async () => { clock += 1000 / 60; const now = held; held = []; for (const run of now) run(clock); await 0 }
  /** 每个像素还露着几成远景。useDepth 为假时近景不用高度图：那样画没有空洞，当作对照，图外面本来就该露远景的地方就不会算进来 */
  const bare = useDepth => {
    const { stage } = terra, { painter, diving } = stage, { gl, canvas } = painter, saved = diving.nearDepth
    if (!useDepth) diving.nearDepth = null
    const layers = stage.layersByCamera().filter(Boolean)
    diving.nearDepth = saved
    layers.forEach((layer, i) => Object.assign(layer, { melt: i === 0 && layer.picture === stage.pictures.entries.get('terra') ? [1, 0, 0, 3] : [0, 1, 0, 3], meltDark: false }))
    painter.paint(layers)
    const pixels = new Uint8Array(canvas.width * canvas.height * 4)
    gl.readPixels(0, 0, canvas.width, canvas.height, gl.RGBA, gl.UNSIGNED_BYTE, pixels)
    return pixels
  }
  window.holes = () => { const now = bare(true), whole = bare(false); let sum = 0; for (let i = 0; i < now.length; i += 4) sum += now[i] - whole[i] > 60; return sum }`

let failed = 0
async function look(code) {
  const { NEAR, doorElement } = toolsFor((await import(`./check_${code}.mjs`)).org)
  const page = await openPage()
  try {
    await page.send('Page.addScriptToEvaluateOnNewDocument', { source: probeSource((await import(`./check_${code}.mjs`)).org) })
    await page.send('Page.addScriptToEvaluateOnNewDocument', { source: TOOLS })
    await page.send('Page.navigate', { url: new URL(NEAR, SITE).href })
    await page.until('window.terra && !terra.stage.moving && !terra.stage.frameRequested', 20000)
    await sleep(300)
    await page.until('!terra.stage.frameRequested && !terra.stage.moving')       // 还有一帧没画完就按住，镜头会一直不动，量出来是假的 0
    await page.run(`freeze(); ${doorElement}.click(); 1`)
    // 图和高度图全到齐才走：没到齐时近景用的是另一种画法，量出来也是假的 0
    await page.until(`(() => { const { pictures: { entries }, diving } = terra.stage; return diving && diving.levels.every(l => entries.get(l.id)?.final && !entries.get(l.id).loading && (!l.depth || entries.get(l.id).depth)) && (!diving.nearDepth || entries.get(diving.id + '/0')?.depth) })()`, 20000)
    const { most, at, moved } = await page.run(`(async () => { const { stage } = terra, from = stage.camera.h; let most = 0, at = 0; for (let i = 1; i <= ${FRAMES}; i += 1) { await step(); const n = holes(); if (n > most) [most, at] = [n, i / 60] } return { most, at, moved: stage.camera.h < from * .9 } })()`)
    if (!moved || most) failed += 1
    console.log(`${!moved ? '作废：镜头没动，再跑一次' : most ? `没过  最多 ${most} 个像素，在 ${at.toFixed(2)} 秒` : '  过  '}  ${orgs[code].name}（${code}）${orgs[code].push.nearDepth ? '' : '，近景不用高度图'}`)
  } finally { await page.close() }
}
await Promise.all(Array.from({ length: 6 }, async () => { while (queue.length) await look(queue.shift()) }))
await closeBrowser()
process.exit(failed ? 1 : 0)
