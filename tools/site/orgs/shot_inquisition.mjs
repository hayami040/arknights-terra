// 审判庭看图用：首屏、点人、档案各截一张。node tools/site/orgs/shot_inquisition.mjs 输出文件夹 [宽x高,…] [清晰度] [哪几张 home,pick,file,…]
import { openPage, closeBrowser, sleep } from '../browser.mjs'
const [, , out, sizes = '1440x900', density = '2', which = 'home,pick,file'] = process.argv
const q = (who, file) => `?n=iberia&o=inquisition${who ? '&p=' + encodeURIComponent(who) : ''}${file ? '&f=1' : ''}`
const at = { home: q(), pick: q('圣徒卡门'), pick2: q('艾丽妮'), file: q('艾丽妮', 1), file2: q('圣徒卡门', 1), file3: q('西尔弗', 1) }
const one = async (size, name) => {
  const [width, height] = size.split('x').map(Number)
  const page = await openPage({ width, height, density: Number(density) })
  try {
    await page.send('Page.navigate', { url: new URL(at[name], process.env.SITE ?? 'http://127.0.0.1:8794/').href })
    await page.until('window.terra && terra.orgs?.current?.view?.layout && (!terra.orgs.current.view.hall || terra.orgs.current.view.hall.loaded) && !terra.orgs.current.view.frame && [...document.images].every(i => i.complete)', 40000)
    await sleep(500)
    console.log(await page.shot(`${out}/${name}_${size}.png`), page.problems.join(' | '))
  } catch (error) { console.log(name, size, '没截成', error.message, page.problems.join(' | ')) }
  await page.close()
}
for (const size of sizes.split(',')) for (const name of which.split(',')) await one(size, name)          // 停稳以后画面还在动，几页同时截会截出重复的小格
await closeBrowser()
