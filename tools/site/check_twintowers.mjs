// 崔林特尔梅（双塔广场）界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { HERE } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'twintowers',
  short: '崔林特尔梅',
  people: 20,
  ties: 46,
  hero: '薇薇安娜',
  partner: '塑心',
  other: '巫王',
  touch: ['黑键', '止颂'],
  limits: { open: .08, filed: .12, dusk: .16, turn: .16 },
  words: {
    token: '石座', open: '翻到他的人物页', building: '崔林特尔梅', partner: '她', other: '他', numbers: '20 个人', all: '20 个人', pointing: '20 个人', reach: '20 座石座都 Tab 得到',
    half: '人物页打开到一半合上、合到一半又打开，最后是打开的', smooth: '天光、白纸、横幅都没有跳', quick: '人物页里飞快地换人，名字、横幅、六边形写的是同一个人',
  },
  probe: `{
    link: (v, name) => v.figure.get(name).link,
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.core.getTotalLength() > 8, hits: t.hits })),
    filed: (v, name) => v.file === true && v.person === name && v.content === name && v.filed.value === 1 && v.turn.value === 1 && v.page.querySelector('h2').textContent === name && v.bannerText.textContent === v.people.get(name).why,
    file: v => { const [a, b] = [v.page.querySelector('.scroll'), v.page.querySelector('.who')].map(e => e.getBoundingClientRect()); return [Math.min(a.left, b.left), Math.min(a.top, b.top), Math.max(a.right, b.right), a.bottom] },
    things: v => [...[...v.figure.keys()].flatMap(name => [[name, v.stage.places.get(name).hex, 'fixed'], [name + '的石座', v.stage.places.get(name).base, 'fixed']]), ...(v.person && !v.file ? [['“档案”', v.figure.get(v.person).tagBox, 'extra']] : [])],
    progress: v => ({ open: v.open.value, filed: v.filed.value, dusk: v.dusk.value, turn: v.turn.value === 1 ? 1 : v.turn.value }),
  }`,
  /** 变淡的人、亮着的圈 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.figure].filter(([, f]) => f.pale.value === 1).map(([n]) => n), big: [...v.figure].filter(([, f]) => f.lit.value === 1).map(([n]) => n), small: [...v.figure].filter(([n]) => v.nearRing(n) > .99).map(([n]) => n) } })()`)
    const near = of(inside, name).map(tie => otherOf(tie, name)).sort()
    if (seen.pale.sort().join() !== [...ours].filter(n => n !== name && !near.includes(n)).sort().join()) wrong.push(`变淡的是${seen.pale}`)
    if (seen.big.join() !== name) wrong.push(`脚下大圈亮在${seen.big}`)
    if (seen.small.sort().join() !== near.join()) wrong.push(`细圈亮在${seen.small}`)
    return wrong
  },
  windowMore: `(v, wrong, name) => {
    const line = v.bannerText.getBoundingClientRect(), hex = v.flyer.getBoundingClientRect()
    if (line.right > hex.left) wrong.push(name + '的横幅里那句话被六边形压住')
    const full = v.page.querySelector('.full'); if (full && full.getBoundingClientRect().right > innerWidth) wrong.push(name + '的全名出了窗口')
    const cut = v.figure.get(name), word = cut.base.firstChild.getBoundingClientRect(), stone = cut.base.getBoundingClientRect()
    if (word.width > stone.width) wrong.push(name + '的名字比石座宽')
    for (const span of v.page.querySelectorAll('.list a > span')) if (span.scrollWidth > span.clientWidth + 1) wrong.push(name + '有一句概括被截断：' + span.textContent.slice(0, 6))
  }`,
  resized: `v => { const p = v.portrait(), r = v.flyer.getBoundingClientRect(); return Math.abs(r.left + r.width / 2 - p.x) < 1 && Math.abs(r.top + r.height / 2 - p.y) < 1 }`,
}

const t = toolsFor(org)
/** 改完窗口大小，等界面照新窗口重新排过再量：页面要到下一帧才重排，马上量，量到的是上一个窗口的比例（时过时不过） */
const sized = async (page, width, height) => {
  await page.size(width, height)
  await page.until(`(() => { const { container } = terra.orgs, [w, h] = ${t.VIEW}.size; return w === container.clientWidth && h === container.clientHeight })()`)
}
export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '薇薇安娜', back: '塑心' }),

  async '崔林特尔梅（双塔）：横窗里介绍和基础档案不压在画的双塔上，手机里横幅那句话写得全'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page, t.at('薇薇安娜', true))
    const wrong = []
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [2100, 900]]) {
      await sized(page, width, height)
      for (const name of t.ours) {
        await t.show(page, name, true)
        // 设计稿 1440×900 里量的：白塔塔脚最左 668，黑塔塔身最右 1072，塔脚的尖刺从 620 往下才伸出去
        const seen = await page.run(`(() => { const { u } = ${t.VIEW}.stage, from = innerWidth / 2 - 720 * u, box = q => document.querySelector(q)?.getBoundingClientRect(), list = box('.twintowers .page:not(.ghost) .list'), basics = box('.twintowers .page:not(.ghost) > .basics'); return { list: (list.right - from) / u, basics: basics && [(basics.left - from) / u, basics.bottom / u] } })()`)
        if (seen.list > 668) wrong.push(`${name} ${width}：字到 ${Math.round(seen.list)}`)
        if (seen.basics && (seen.basics[0] < 1072 || seen.basics[1] > 620)) wrong.push(`${name} ${width}：基础档案 ${seen.basics.map(Math.round)}`)
      }
    }
    report('20 个人、四种横窗都没有压着', !wrong.length, wrong.slice(0, 6).join('；'))
    const cut = []
    await sized(page, 390, 844)
    for (const name of t.ours) {
      await t.show(page, name, true)
      const seen = await page.run(`(() => { const box = q => document.querySelector(q).getBoundingClientRect(), line = box('.twintowers .banner .line'), banner = box('.twintowers .banner'), face = box('.twintowers .flyer:not(.ghost *)'); return line.right <= face.left && line.top >= banner.top && line.bottom <= banner.bottom })()`)
      if (!seen) cut.push(name)
    }
    report('390 宽的手机里，横幅那句话不出横幅，也不压在头像底下', !cut.length, cut.join('、'))
  },

  async '崔林特尔梅（特有）：头像不小于莱茵的，线都在广场的石板上'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    // 莱茵的头像多大：它自己的 layout.js 算的
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.size(width, height)
      await t.enter(page)
      const seen = await page.run(`(async () => { const { layoutFor } = await import('/orgs/rhine/layout.js'); const v = ${t.VIEW}
        const rhine = Math.min(...Object.values(layoutFor(innerWidth, innerHeight).guests).map(g => g.r * 2)); const mine = Math.min(...[...v.figure.values()].map(f => f.picture.getBoundingClientRect().width)); return [rhine, mine] })()`)
      report(`${width}×${height} 最小的头像`, seen[1] >= seen[0] - .5, `宽 ${seen[1].toFixed(1)}，莱茵 ${seen[0].toFixed(1)}`)
      const bad = []
      for (const name of t.ours) { await t.show(page, name); bad.push(...await page.run(`${t.VIEW}.tiesOf(${JSON.stringify(name)}).filter(x => x.hits).map(x => x.a + '和' + x.b)`)) }
      report(`${width}×${height} 线不上墙、不过喷泉台阶、不压任何人的头像名字圈`, !bad.length, bad.join('、'))
    }
    const camera = JSON.parse(readFileSync(join(HERE, '../../site/orgs/twintowers/camera.json')))
    const same = await page.run(`(async () => { const { SHOTS } = await import('/orgs/twintowers/stage.js'); return JSON.stringify(Object.fromEntries(Object.entries(SHOTS).map(([k, { base, pad, sky, f, h }]) => [k, [base, pad, sky, f, h]]))) })()`)
    report('网页的镜头和渲底图的镜头是同一组数', same === JSON.stringify(Object.fromEntries(['wide', 'tall'].map(k => { const { base, pad, sky, f, h } = camera[k]; return [k, [base, pad, sky, f, h]] }))))
  },
}
