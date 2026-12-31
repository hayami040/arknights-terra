// 弥利亚留姆界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'milliarium',
  short: '弥利亚留姆',
  people: 16,
  ties: 32,
  hero: '斯卡蒂',
  partner: '乌尔比安',
  other: '歌蕾蒂娅',
  limits: { open: .08, filed: .12, page: .16 },
  words: { token: '头像', building: '城' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    things: v => v.order.flatMap(name => [[name, v.faceBox(name), 'fixed'], [name + '的名字', v.nameBox(name), 'fixed']]),
    filed: (v, name) => v.file && v.content === name && v.page.value === 1 && v.filed.value === 1,
    covered: (v, box) => v.order.filter(name => v.face.get(name).pale.target === 0 && (probe.hit(box, v.faceBox(name), 2) || probe.hit(box, v.nameBox(name), 2))),
    rows: v => [...document.querySelectorAll('.org .list a')].map(a => ({ link: a, name: a.querySelector('b').textContent, summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.dataset.nation ?? null })),
    progress: v => ({ open: v.open.value, filed: v.filed.value, page: v.page.value }),
  }`,
}

const t = toolsFor(org)
const { VIEW, HOME, at, enter, still } = t

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '斯卡蒂', back: '歌蕾蒂娅' }),

  async '弥利亚留姆（特有）：状态、头像、档案里换人以后收起来选中谁'(open, report) {
    const page = await t.open(open)
    await enter(page)
    // 身份和状态照名单逐个比；已故的四位是灰的
    const { extra } = t.plan
    const seen = await page.run(`${VIEW}.order.map(name => { const { link } = ${VIEW}.face.get(name), hex = link.querySelector('.hex'), r = hex.getBoundingClientRect(); return { name, line: link.querySelector('i').textContent, gone: hex.classList.contains('gone'), wide: r.width, face: Boolean(hex.querySelector('image')) } })`)
    const line = ({ unit, state }) => (unit && state ? `${unit}（${state}）` : unit || state)
    const wrong = seen.filter(p => p.line !== line(extra[p.name]) || p.gone !== (extra[p.name].state === '已故') || p.face !== Boolean(t.person(p.name).avatar))
    report('16 个人的身份、状态、有没有头像都和名单一致，已故的 4 位是灰的', !wrong.length && seen.filter(p => p.gone).length === 4, wrong.map(p => p.name).join('、'))
    report('首屏头像不比莱茵的小（68 宽）', seen.every(p => p.wide >= 68), `最小 ${Math.min(...seen.map(p => p.wide)).toFixed(1)}`)
    report('首屏没有画关系线', await page.run(`probe.lines(${VIEW}).length === 0`))
    // 档案里点另一个自己人，再收起来：选中的是新的这个人
    await enter(page, at(org.hero, true))
    await page.run(`probe.rows(${VIEW}).find(r => r.nation === null && r.name === ${JSON.stringify(org.partner)}).link.click()`)
    const swapped = await t.reached(page, at(org.partner, true))
    await page.run(`probe.putBack(${VIEW}).click()`)
    const back = await t.reached(page, at(org.partner))
    report('档案里换了人再收起，选中的是新的这个人，线也是他的', swapped && back && await page.run(`${VIEW}.face.get(${JSON.stringify(org.partner)}).link.classList.contains('chosen') && probe.lines(${VIEW}).every(l => [l.a, l.b].includes(${JSON.stringify(org.partner)}))`))
    // 键盘打开档案，焦点在档案里的名字上；Esc 收起来，焦点回到他
    await page.run(`${t.link(org.partner)}.focus()`); await page.key('Enter'); await t.reached(page, at(org.partner, true))
    const onName = await page.run(`document.activeElement === probe.name(${VIEW})`)
    await page.key('Escape'); await t.reached(page, at(org.partner))
    report('键盘打开档案，焦点在名字上；收起来，焦点回到他', onName && await page.run(`document.activeElement === ${t.link(org.partner)}`))
    // 原文没写哪一国的，不写国名，也不能点
    await enter(page, at('斯卡蒂', true))
    report('没写哪一国的两位没有链接、不写国名', await page.run(`probe.rows(${VIEW}).filter(r => r.nation === '没写').length === 2 && probe.rows(${VIEW}).filter(r => r.nation === '没写').every(r => !r.link.hasAttribute('href') && !r.link.querySelector('i').textContent)`))
    // 1280×720 里斯卡蒂的档案要滚，有向下的箭头；收起来以后不许还露在外面
    await page.size(1280, 720)
    await enter(page, at('斯卡蒂', true))
    const arrow = `(() => { const e = document.querySelector('.org .more.down'); return Boolean(e) && e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) })()`
    const inFile = await page.run(arrow)
    await page.run(`probe.putBack(${VIEW}).click()`); await still(page)
    report('档案要滚时有箭头，收起来以后箭头也没了', inFile && !await page.run(arrow))
    await page.size(1440, 900)
    // 海图停下来就不再画
    await enter(page, HOME)
    const idle = await page.run(`(async () => { const c = ${VIEW}.chart; if (!c) return 'none'; let n = 0; const real = c.draw; c.draw = (...a) => { n += 1; return real.apply(c, a) }; await new Promise(r => setTimeout(r, 500)); delete c.draw; return n })()`)
    report('停稳以后海图不再重画', idle === 0, `${idle}`)
    // 水一直很慢地动，但只重画合成那一步，一秒最多 30 来次；山背后的线挡得住、屋子的图都取到
    const flows = seconds => `(async () => { const c = ${VIEW}.chart; if (!c) return -1; let n = 0; const real = c.flow; c.flow = (...a) => { n += 1; return real.apply(c, a) }; await new Promise(r => setTimeout(r, ${seconds * 1000})); delete c.flow; return n / ${seconds} })()`
    const pace = await page.run(flows(1))
    report('停着的时候水面在动，一秒不超过 32 次', pace > 4 && pace <= 32, `${pace} 次`)
    report('屋子的图、海图的数据都进了显卡，显卡没有报错', await page.run(`(() => { const c = ${VIEW}.chart; return Boolean(c?.ready && c.plates.high && c.plates.low && c.plan.blocks > 2000) && c.gl.getError() === 0 })()`))
    const quiet = await t.open(open, { reducedMotion: true })
    await enter(quiet, HOME)
    report('系统要求减少动态时，水面完全不动', await quiet.run(flows(1)) === 0)
  },
}
