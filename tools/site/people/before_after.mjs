// 改档案前后对照：同一家的首屏、选中一个人时的样子，新旧两版逐点比（预期几乎没有差别）；几个人的档案新旧并排，拼成一张给人看。
// 先起两个本机服务：新版 8794，旧版 8795（改之前把 site/ 整个复制一份，在复制品上起）。在项目文件夹里：
//   node tools/site/people/before_after.mjs 输出文件夹 代号 [1440x900] [人名…]     不写人名就取关系最多和最少的两位
import { spawnSync } from 'node:child_process'
import { mkdirSync, readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { closeBrowser, HERE, openPage, SITE, sleep } from '../browser.mjs'

const OLD = process.env.OLD ?? 'http://127.0.0.1:8795/'
const words = process.argv.slice(2)
const size = words.find(w => /^\d+x\d+$/.test(w)) ?? '1440x900'
const [out, code, ...only] = words.filter(w => w !== size)
const [width, height] = size.split('x').map(Number)
const data = JSON.parse(readFileSync(join(HERE, `../../site/data/orgs/${code}.json`)))
const count = name => [...data.ties, ...data.outside].filter(t => t.a === name || t.b === name).length
const sorted = data.people.map(p => p.name).sort((a, b) => count(b) - count(a))
const people = only.length ? only : [sorted[0], sorted.at(-1)]
mkdirSync(out, { recursive: true })
const home = `?n=${data.place}&o=${code}`
const states = [['首屏', home], ['选中', `${home}&p=${encodeURIComponent(sorted[0])}`], ...people.map(name => [`档案_${name}`, `${home}&p=${encodeURIComponent(name)}&f=1`])]
const shots = []
await Promise.all([['旧', OLD], ['新', SITE]].map(async ([which, site]) => {
  const page = await openPage({ width, height, reducedMotion: true })      // 系统要求少动时画面是停住的，才比得了
  for (const [name, address] of states) {
    const file = resolve(out, `${code}_${name}_${size}_${which}.png`)
    await page.send('Page.navigate', { url: 'about:blank' })
    await page.move(1, 1)
    await page.send('Page.navigate', { url: new URL(address, site).href })
    await page.until(`window.terra && terra.stage.place==='${code}' && !terra.stage.moving && terra.orgs.current?.id==='${code}' && getComputedStyle(terra.orgs.current.root).opacity==='1' && !terra.orgs.current.view.frame`, 60000).catch(() => console.log(`${which} ${name}：没等到停稳，照拍`))
    await sleep(1500)
    await page.shot(file)
    shots.push(file)
  }
  if (page.problems.length) console.log(`${which}版页面报错：${[...new Set(page.problems)].join('；')}`)
  await page.close()
}))
await closeBrowser()
const pairs = states.map(([name]) => ['旧', '新'].map(which => resolve(out, `${code}_${name}_${size}_${which}.png`)))
const run = spawnSync(join(HERE, '../../art/r.sh'), [join(HERE, 'people/before_after.py'), resolve(out, `${code}_新旧对照_${size}.jpg`), ...pairs.flat()], { encoding: 'utf-8' })
console.log((run.stdout + (run.status ? run.stderr : '')).trim())
