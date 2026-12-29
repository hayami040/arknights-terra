// 量推镜头时的帧率：node tools/site/perf.mjs [--density 2] [--size 1440x900] [--slow 6]（--slow 是把处理器放慢几倍）
// 每一国飞进去再退出来，记下每一帧隔了多久。“图已备好”是平常的样子（鼠标停上去就开始取图）；
// “现取”是一点没停、直接点下去，图在半路上才到。
import { loadavg } from 'node:os'
import { closeBrowser, openPage, sleep } from './browser.mjs'

const args = process.argv.slice(2)
const flag = (name, fallback) => (args.includes(`--${name}`) ? args[args.indexOf(`--${name}`) + 1] : fallback)
const [width, height] = flag('size', '1440x900').split('x').map(Number)
const density = Number(flag('density', 2))
const slow = Number(flag('slow', 1))
const page = await openPage({ width, height, density })
const RECORD = `(() => { const { stage } = terra; window.frames = []; window.costs = []
  const tick = stage.tick.bind(stage); let last = 0
  stage.tick = time => {
    const start = performance.now()
    if (stage.moving && last) frames.push(time - last)
    tick(time)
    last = stage.moving ? time : 0          // 停稳以后不再有下一帧，别把歇着的时间算进去
    costs.push(performance.now() - start)
  } })()`

function summary(frames, costs) {
  const sorted = [...frames].sort((a, b) => a - b)
  const at = share => sorted[Math.floor((sorted.length - 1) * share)].toFixed(1)
  const mean = frames.reduce((a, b) => a + b, 0) / frames.length
  return `${frames.length} 帧，平均 ${(1000 / mean).toFixed(1)} 帧/秒，间隔中位 ${at(.5)}、九成五 ${at(.95)}、最长 ${at(1)} 毫秒，超过 25 毫秒的 ${frames.filter(f => f > 25).length} 帧；每帧脚本中位 ${[...costs].sort((a, b) => a - b)[costs.length >> 1].toFixed(2)} 毫秒`
}

try {
  if (slow > 1) await page.send('Emulation.setCPUThrottlingRate', { rate: slow })
  const NEAR = (await (async () => { await page.goto(''); return page.run(`Object.keys(terra.atlas.places).filter(p => p !== 'terra')`) })())

  console.log(`${width}×${height}，${density} 倍屏${slow > 1 ? `，处理器放慢 ${slow} 倍` : ''}；这台机器一分钟平均负载 ${loadavg()[0].toFixed(1)}`)
  for (const ready of [true, false]) {
    await page.goto('')
    await page.run(RECORD)
    for (const place of NEAR) {
      if (ready) { await page.run(`terra.stage.fetchPictures('${place}')`); await page.settled() }
      for (const to of [place, 'terra']) {
        await page.run(`document.querySelector('${to === 'terra' ? '.back' : `.nation[href="?n=${place}"]`}').click()`)
        await page.until(`terra.stage.place === '${to}' && !terra.stage.moving`)
        await page.settled()
        await sleep(60)
      }
    }
    console.log(ready ? '图已备好' : '现取    ', summary(await page.run('frames'), await page.run('costs')))
  }
} finally {
  await page.close()
  await closeBrowser()
}
