// 新沃尔西尼界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'nuova',
  short: '新沃尔西尼',
  people: 20,
  ties: 47,
  hero: '斥罪',
  partner: '贝洛内',
  other: '伺夜',
  limits: { open: .08, tear: .12, away: .16, dark: .16 },
  probe: `{
    link: (v, name) => v.token.get(name)?.link ?? null,
    lines: v => v.file ? [] : v.tie.filter(t => t.drawn.target === 1).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.core.getAttribute('d') !== null && t.core.getTotalLength() > 4, hits: t.hits })),
    things: v => [...[...v.token.keys()].map(name => [name, v.faceBox(name), 'fixed']), ...[...v.place.values()].map(p => [p.name, v.titleBox(p), 'fixed'])],
    filed: (v, name) => v.file && v.person === name && v.tear.value === 1 && v.away.value === 0 && v.pages.length === 1 && v.pages[0].name === name,
    file: v => { const r = v.pages[0].element.getBoundingClientRect(), all = v.paper.getBoundingClientRect(), k = v.box.inset - 30; return [r.left, r.top + k, r.right, Math.min(r.bottom, all.bottom - k)] },
    covered: (v, box) => [...v.token.values()].filter(t => t.pale.target === 0 && probe.hit(box, v.faceBox(t.name), 2)).map(t => t.name),
    progress: v => ({ open: v.open.value, tear: v.tear.value, away: v.away.value, dark: v.dark.value }),
  }`,
  /** 变淡的正好是没关系的人；亮灯的正好是有关系的那几家，别家的名字也变淡 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`({ pale: [...${VIEW}.token.values()].filter(t => t.pale.value === 1).map(t => t.name), lit: [...${VIEW}.lamp.values()].filter(l => getComputedStyle(l.element).visibility === 'visible' && +l.element.style.opacity > .99).map(l => l.key), dull: [...${VIEW}.place.values()].filter(p => +p.element.style.opacity < .5).map(p => p.key), dark: ${VIEW}.dark.value })`)
    const wrong = []
    if (seen.pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的是${seen.pale}`)
    const homes = [...new Set([...near].map(who => plan.members[who]).filter(Boolean))].sort().join()
    if (seen.lit.sort().join() !== homes) wrong.push(`亮灯的是${seen.lit}，该是${homes}`)
    if (seen.dull.sort().join() !== Object.keys(plan.sections).filter(key => !homes.split(',').includes(key)).sort().join()) wrong.push(`变淡的机构名是${seen.dull}`)
    if (seen.dark !== 1) wrong.push('天没黑透')
    return wrong
  },
  resized: `v => v.layout.width === innerWidth && v.layout.height === innerHeight && v.canvas.height === innerHeight * Math.min(2, devicePixelRatio)`,
  withoutWebgl: `v => getComputedStyle(document.querySelector('.org .file')).visibility === 'visible' && v.pages.length === 1`,
}

const t = toolsFor(org)
const { at, VIEW, plan } = t
const short = name => name.replace(/（.*/, '')

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '斥罪', back: '伺夜' }),
  async '新沃尔西尼（特有）：招牌、机构名、天黑亮灯、信物'(open, report) {
    const page = await t.open(open)
    const names = Object.values(plan.sections).map(s => s.name)
    const TOWN = await page.run(`import(new URL('orgs/nuova/town.js', location.href)).then(m => m.TOWN)`)          // 渲染写出来的位置：牌子该在哪以它为准，不信网页自己算的
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.size(width, height)
      await t.enter(page)
      const seen = await page.run(`(() => { const v = ${VIEW}, day = v.day.getBoundingClientRect(), mid = e => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2, r.width] }
        return { day: [day.x, day.y, day.width, day.height], heads: [...v.token.values()].map(t => [t.name, ...mid(t.body.querySelector('.hex .ground'))]),
          titles: [...v.place.values()].filter(p => +p.element.style.opacity > .99).map(p => p.element.textContent), small: [...document.querySelectorAll('.nuova .called, .nuova .names span, .nuova .token em')].filter(e => parseFloat(getComputedStyle(e).fontSize) < 12).length,
          out: v.token.size - [...v.token.values()].filter(t => { const [a, b, c, d] = v.faceBox(t.name); return a >= 0 && b >= 0 && c <= innerWidth && d <= innerHeight }).length } })()`)
      const town = TOWN[height > width ? 'tall' : 'wide']
      const off = seen.heads.filter(([name, x, y, w]) => { const [sx, sy, r] = town.seats[short(name)]; return Math.hypot(x - seen.day[0] - sx * seen.day[2], y - seen.day[1] - sy * seen.day[3]) > 1.5 || w < r * seen.day[2] * 1.5 }).map(([name]) => name)
      report(`${width}×${height}：二十个头像都正好贴在底图里自己那块牌子上，没有一个出画面`, seen.heads.length === 20 && !off.length && !seen.out, off.join('、'))
      report(`${width}×${height}：八家机构名和名单一致，字不小于 12`, seen.titles.sort().join() === [...names].sort().join() && !seen.small)
      report(`${width}×${height}：城铺满窗口，四周没有露底`, seen.day[0] <= .5 && seen.day[1] <= .5 && seen.day[0] + seen.day[2] >= width - .5 && seen.day[1] + seen.day[3] >= height - .5, seen.day.map(Math.round).join())
    }
    await page.size(1440, 900)
    await t.enter(page)
    report('首屏是白天，一盏灯都没亮', await page.run(`[${VIEW}.night, ...[...${VIEW}.lamp.values()].map(l => l.element)].every(e => +e.style.opacity < .004 || getComputedStyle(e).visibility === 'hidden')`))
    const blank = await page.run(`[...${VIEW}.token.values()].filter(t => !t.person.face).filter(t => t.body.querySelectorAll('.hex path, .hex circle, .hex ellipse').length < 4).map(t => t.name)`)
    report('没有头像的十二个人都有信物或家徽，没有空格子', !blank.length, blank.join('、'))
    const loaded = await page.run(`Promise.all([...document.querySelectorAll('.nuova img')].map(i => i.decode().then(() => null, () => i.src))).then(all => all.filter(Boolean))`)
    report('城的图、灯都取得到', !loaded.length, loaded.join('、'))
    for (const [width, height] of [[1440, 900], [1280, 720], [820, 1180]]) {
      await page.size(width, height)
      await t.enter(page, at(org.hero, true))
      await page.until(`${VIEW}.photo.halves`)
      // 按钮的框比字高出一圈，量的是里面的字：离撕口至少一行字的空
      const spot = await page.run(`(() => { const v = ${VIEW}, H = v.layout.height, [near] = v.box.strip, words = e => { const r = document.createRange(); r.selectNodeContents(e); const b = [...r.getClientRects()].filter(q => q.width > 20).at(-1); return [b.top, b.bottom] }; return { torn: H - near, put: words(v.putBack), leave: words(v.leave), hidden: getComputedStyle(v.scene).visibility === 'hidden' } })()`)
      const clear = ([top, bottom]) => bottom < spot.torn - 26 || top > spot.torn + 6
      report(`${width}×${height}：打开文件，城收在照片底下，“收起文件”“回到叙拉古”都不骑在撕口上`, spot.hidden && clear(spot.put) && clear(spot.leave), JSON.stringify(spot))
    }
  },
}
