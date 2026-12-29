// 把“走近”那一下定格成一排图，看对位和化入。
// 用法：node tools/site/film.mjs yan,victoria,kazdel [--steps 8] [--from terra] [--size 1440x900] [--out film.jpg]
// 每国一行，从左到右是同一段飞行里均匀取的几个时刻；最后一格是停稳。结果在 tools/site/_tmp/
import { execFileSync } from 'node:child_process'
import { join } from 'node:path'
import { closeBrowser, openPage, TMP } from './browser.mjs'

const args = process.argv.slice(2)
const flag = (name, fallback) => (args.includes(`--${name}`) ? args[args.indexOf(`--${name}`) + 1] : fallback)
const places = args[0].split(',')
const steps = Number(flag('steps', 8))
const from = flag('from', 'terra')
const [width, height] = flag('size', '1440x900').split('x').map(Number)
const out = flag('out', 'film.jpg')
const scale = 460 / width

const page = await openPage({ width, height })
let shots = 0
try {
  for (const place of places) {
    await page.goto(from === 'terra' ? '' : `?n=${from}`)
    await page.run(`terra.stage.fetchPictures('${place}')`)
    await page.until(`terra.pictures.entries.get('${place}')?.base`)
    await page.settled()
    // 停掉自动走的时钟，自己一格一格往前推
    await page.run(`(() => { const { stage, marks } = terra; stage.wake = () => {}; marks.clear(); stage.travel('${place}') })()`)
    const duration = await page.run('terra.stage.flight.duration')
    for (let i = 1; i <= steps; i += 1) {
      await page.run(`(() => { const { stage } = terra; const slice = ${duration / steps} / 12; for (let k = 0; k < 12; k += 1) stage.advance(slice + 1e-6); stage.paint() })()`)
      await page.shot(`film/${String(shots).padStart(3, '0')}.jpg`, scale)
      shots += 1
    }
    console.log(place, `${duration.toFixed(2)} 秒`)
  }
  if (page.problems.length) console.log('页面报错', page.problems)
} finally {
  await page.close()
  await closeBrowser()
}
execFileSync('ffmpeg', ['-v', 'error', '-y', '-start_number', '0', '-i', join(TMP, 'film/%03d.jpg'), '-frames:v', '1', '-vf', `trim=end_frame=${shots},tile=${steps}x${places.length}:padding=4`, '-q:v', '3', join(TMP, out)])
console.log(join(TMP, out))
