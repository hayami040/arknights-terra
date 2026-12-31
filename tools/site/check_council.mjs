// 三族议会界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

const LATE = ['前任大长老', '奥拉维尔·希瓦艾什', '伊丽莎白·希瓦艾什', '卢卡·布朗陶']          // 已故的四位，有关时才露面
const FIRST = ['初雪', '阿德颂', '耶拉', '银灰', '崖心', '切斯特', '菈塔托丝', '休露丝', '尤卡坦', '莫希', '阿克托斯', '佩尔罗契家老家主', '古罗', '瓦莱丝', '雪猎', '灵知', '锏', '角峰', '讯使']

export const org = {
  id: 'council',
  short: '三族议会',
  people: 23,
  ties: 54,
  hero: '银灰',
  partner: '初雪',
  other: '崖心',
  first: FIRST,
  limits: { open: .08, filed: .08, leaf: .32 },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    things: v => [...v.face].filter(([, f]) => f.here.target).map(([name, f]) => [name, v.faceBox(name, name === v.person), f.late ? 'extra' : 'fixed']),
    filed: (v, name) => v.file && v.content === name && v.filed.value === 1 && v.leaf.value === 1 && v.stamp.value === 1,
    file: v => { const [a, b] = [...v.sheet.children].map(probe.boxOf); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), a[3]] },          // 名字和介绍那一条；单子另有一项查
    covered: (v, box) => { const lit = new Set(v.tiesOf(v.person).flatMap(t => [t.a, t.b])); return [...v.face.keys()].filter(name => lit.has(name) && probe.hit(box, v.faceBox(name, name === v.person), 2)) },
    progress: v => ({ open: v.open.value, filed: v.filed.value, leaf: v.leaf.value }),
  }`,
  /** 露出来的已故者、变淡的人、退掉的家名 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`(() => { const v = ${VIEW}, all = [...v.face]; return { late: all.filter(([, f]) => f.late && getComputedStyle(f.link).visibility === 'visible').map(([n]) => n), pale: all.filter(([, f]) => f.pale.value === 1 && getComputedStyle(f.link).visibility === 'visible').map(([n]) => n), titles: +getComputedStyle(v.titles).opacity } })()`)
    const same = (a, b) => [...a].sort().join() === [...b].sort().join()
    if (!same(seen.late, LATE.filter(n => near.has(n)))) wrong.push(`露出来的已故者是${seen.late}`)
    if (!same(seen.pale, [...ours].filter(n => !near.has(n) && !LATE.includes(n)))) wrong.push(`变淡的是${seen.pale}`)
    if (seen.titles !== 0) wrong.push('家名没有退掉')
    return wrong
  },
  resized: `v => { const c = document.querySelector('canvas.scene'); return c.width === Math.round(innerWidth * devicePixelRatio) && Math.abs(v.sheet.children[1].getBoundingClientRect().left - parseFloat(v.sheet.children[1].style.left)) < 1 }`,
  withoutWebgl: `v => v.scene === null && document.querySelector('.org .plain img').naturalWidth > 0 && getComputedStyle(document.querySelector('.org .file')).visibility === 'visible'`,
}

const tools = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '银灰', back: '初雪' }),
  async '三族议会（特有）：大殿、家徽、没有头像的人'(open, report) {
    const { VIEW, HOME, at, enter } = tools
    const page = await tools.open(open)
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.resize?.(width, height)
      await page.send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false })
      await enter(page, HOME)
      const hall = await page.run(`(() => { const [x, y, w, h] = ${VIEW}.layout.hall; return x <= .5 && y <= .5 && x + w >= innerWidth - .5 && y + h >= innerHeight - .5 })()`)
      report(`${width}×${height}：大殿铺满窗口`, hall)
      const titles = await page.run(`(() => { const v = ${VIEW}, t = [...v.title.values()].map(probe.boxOf), fixed = [probe.boxOf(v.brand), probe.boxOf(v.leave)]; const bad = []; t.forEach((a, i) => { for (const b of [...t.slice(i + 1), ...fixed, ...[...v.face].filter(([, f]) => f.here.target).map(([n]) => v.faceBox(n))]) if (probe.hit(a, b)) bad.push(i) }); return bad.length })()`)
      report(`${width}×${height}：家名不压人、不压按钮`, titles === 0, titles)
      let hidden = ''
      for (const name of ['银灰', '尤卡坦', '休露丝', '卢卡·布朗陶']) {
        await enter(page, at(name, true))
        hidden += await page.run(`(() => { const v = ${VIEW}, s = [...v.sheet.children].map(probe.boxOf), n = [v.putBack, v.leave].map(probe.boxOf); return s.some(a => n.some(b => probe.hit(a, b))) || probe.hit(s[0], s[1]) || s.some(a => a[2] > innerWidth || a[3] > innerHeight) ? ${JSON.stringify(name)} + ' ' : '' })()`)
      }
      report(`${width}×${height}：档案的字、单子、退回按钮互不相压，也不出窗口`, hidden === '', hidden)
    }
    await enter(page, at('菈塔托丝', true))
    report('没有头像的人，档案里没有另放头像', await page.run(`getComputedStyle(${VIEW}.face.get('菈塔托丝').link).visibility === 'hidden' && !document.querySelector('.org .who .hex')`))
    await enter(page, at('银灰', true))
    report('有头像的人，头像停在名字旁边', await page.run(`(() => { const v = ${VIEW}, a = probe.boxOf(v.face.get('银灰').hex), b = probe.boxOf(v.sheet.children[0]); return getComputedStyle(v.face.get('银灰').link).opacity === '1' && !probe.hit(a, b) && b[0] - a[2] < 60 })()`))
  },
}
