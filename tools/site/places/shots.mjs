// 把建筑档案一座座打开截图，拼成总表给眼睛看。先起本机服务，在项目文件夹里：
//   node tools/site/places/shots.mjs 输出.jpg 1440x900              二十国全部
//   node tools/site/places/shots.mjs 输出.jpg 820x1180 --one        每国一座（自己挑，尽量挑没登记成次级势力的）
//   node tools/site/places/shots.mjs 输出.jpg 1440x900 yan kazdel/scar      只拍这几国、这几座
//   加 --columns 6 --cell 560 改总表几列、每格多宽
import { spawnSync } from 'node:child_process'
import { mkdirSync, readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { closeBrowser, HERE, openPage, sleep } from '../browser.mjs'

const PROJECT = join(HERE, '../..')
const flag = (name, normal) => { const i = process.argv.indexOf(`--${name}`); return i < 0 ? normal : process.argv.splice(i, 2)[1] }
const columns = flag('columns', '6')
const cell = flag('cell', '560')
const one = process.argv.includes('--one')
const [out, size, ...only] = process.argv.slice(2).filter(word => word !== '--one')
const [width, height] = size.split('x').map(Number)
const nations = JSON.parse(readFileSync(join(PROJECT, 'site/data/places.json')))
const orgs = Object.values(JSON.parse(readFileSync(join(PROJECT, 'site/data/orgs.json'))))
const wanted = nations.flatMap((nation, n) => {
  const free = JSON.parse(readFileSync(join(PROJECT, `site/data/places/${nation}.json`))).places.filter(p => !orgs.some(o => o.place === nation && (o.building === p.id || o.city === p.name)))
  if (one) return [free[(n * 7 + 1) % free.length]].filter(Boolean).map(p => [nation, p.id])
  return free.filter(p => !only.length || only.includes(nation) || only.includes(`${nation}/${p.id}`)).map(p => [nation, p.id])
})

const folder = join(PROJECT, 'docs/建筑档案/_tmp', `shots_${Date.now()}`)
mkdirSync(folder, { recursive: true })
/** 机器很忙时，截图偶尔把窗口左上角重复铺满一整张（网页本身没事）。连拍两张一样才算数 */
async function steadyShot(page, file) {
  let before = null
  for (let i = 0; i < 8; i += 1) {
    await page.shot(file)
    const now = readFileSync(file)
    if (before?.equals(now)) break
    before = now
    await sleep(150)
  }
  return file
}

const files = []
const queue = wanted.map((it, i) => [i, ...it])
await Promise.all(Array.from({ length: Math.min(4, queue.length) }, async () => {
  const page = await openPage({ width, height })
  while (queue.length) {
    const [i, nation, spot] = queue.shift()
    for (let attempt = 1; ; attempt += 1) {
      try {
        await page.goto(`?n=${nation}&b=${spot}`)
        await page.until(`terra.places.id === '${spot}' && terra.places.current.view.loaded && !terra.places.current.view.request && terra.places.current.view.words.value === 1`, 40000)
        break
      } catch (error) {
        if (attempt === 4) throw error             // 机器很忙时一页十几秒都载不完，多等几回
      }
    }
    await sleep(200)
    files[i] = await steadyShot(page, join(folder, `${i}.jpg`))
  }
  if (page.problems.length) console.log('页面报错：', page.problems.join('\n'))
  await page.close()
}))
await closeBrowser()
mkdirSync(dirname(resolve(out)), { recursive: true })
spawnSync(join(PROJECT, 'art/r.sh'), [join(HERE, 'sheet.py'), resolve(out), columns, cell, ...files], { stdio: 'inherit' })
spawnSync('trash', [folder])
console.log(`${files.length} 座，看 ${out}`)
