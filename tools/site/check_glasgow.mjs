// 格拉斯哥帮界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { sleep } from './browser.mjs'
import { standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'glasgow',
  short: '格拉斯哥帮',
  people: 7,                             // 和 名单.md 不同：只做格拉斯哥帮，加戴菲恩，见 docs/次级势力/格拉斯哥帮和自救军/进度.md
  ties: 18,
  hero: '推进之王',
  partner: '贝尔德',
  other: '因陀罗',
  first: ['摩根', '推进之王', '达格达', '因陀罗', '戴菲恩', '贝尔德', '卡铎尔'],
  limits: { open: .08, lifted: .12 },
  words: { token: '头像', open: '翻到她那一页', partner: '她', other: '她', half: '翻到一半退回来、退到一半又翻，最后是翻开的', smooth: '翻页没有跳', quick: '翻开以后飞快地换人，停下来是最后点的那个人' },
  probe: `{
    link: (v, name) => v.sitter.get(name)?.link ?? null,
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: parseFloat(t.core.style.strokeWidth) > 4.5, drawn: t.core.getTotalLength() > 40, hits: t.hits })),
    things: v => [...v.order.map(name => [name, v.sitterBox(name), 'fixed'])],
    filed: (v, name) => v.file && v.shown === name && !v.turning,
    file: v => { const p = v.layout.page; return [p.x, p.y, p.x + p.w, p.y + p.h] },
    progress: v => ({ open: v.open.value, lifted: v.lifted }),
  }`,
  /** 没关系的人变淡，别的人不淡；强的线够长，看得出是一条粗线 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const near = new Set([name, ...of(inside, name).flatMap(tie => [tie.a, tie.b])])
    const pale = await page.run(`[...${VIEW}.sitter.values()].filter(s => parseFloat(s.link.style.opacity) < .5).map(s => s.name)`)
    if (pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的是${pale}`)
    return wrong
  },
  windowMore: `(v, wrong, name) => {
    v.show({ person: name }, { instant: true })
    for (const t of v.tie) if (!t.button.hidden && t.core.getTotalLength() < 70) wrong.push(name + '：' + t.a + '和' + t.b + '的线只露出 ' + Math.round(t.core.getTotalLength()) + ' 像素')
    v.show({ person: name, file: true }, { instant: true })
    for (const a of document.querySelectorAll('.glasgow .list li:not([hidden]) a')) { const [s, i] = [a.querySelector('span'), a.querySelector('i')].map(e => e && e.getBoundingClientRect()); if (i && s.right > i.left && s.top < i.bottom && i.top < s.bottom) wrong.push(name + '的单子里句子压着国名'); if (s.right > a.getBoundingClientRect().right) wrong.push(name + '的句子出了书页') }
  }`,
  resized: `v => document.querySelector('.glasgow .leaf').width === innerWidth * Math.min(2, devicePixelRatio)`,
  withoutWebgl: `v => v.leaf === null && getComputedStyle(document.querySelector('.glasgow .file')).visibility === 'visible'`,
}

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '推进之王', back: '戴菲恩' }),

  async '格拉斯哥帮（画着的东西）：字不压在右页画的东西上，左页的字不出纸'(open, report) {
    const t = toolsFor(org)
    const { VIEW, at } = t
    const page = await t.open(open)
    await t.enter(page, at('摩根', true))
    const tops = { 摩根: 430, 因陀罗: 458, 贝尔德: 500, 卡铎尔: 414 }          // 画从哪一行开始，书页的单位，从 img/p*-wide.webp 上量的
    const wrong = []
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720]]) {
      await page.size(width, height); await sleep(200)
      for (const name of org.first) {
        await t.show(page, name, true); await t.still(page)
        const seen = await page.run(`(() => { const v = ${VIEW}, { page, u } = v.layout, bottom = q => document.querySelector(q).getBoundingClientRect().bottom; return { list: (bottom('.glasgow .list') - page.y) / u, who: bottom('.glasgow .who') - page.y - page.h, right: (document.querySelector('.glasgow .who .basics')?.getBoundingClientRect().right ?? 0) - page.x - 490 * u } })()`)
        if (seen.list > (tops[name] ?? 735)) wrong.push(`${name} ${width}：字到 ${Math.round(seen.list)}`)
        if (seen.who > -20) wrong.push(`${name} ${width}：左页的字出了纸`)
        if (seen.right > 0) wrong.push(`${name} ${width}：基础档案碰到左页的画`)
      }
    }
    report('七个人、三种窗口都没有压着', !wrong.length, wrong.join('；'))
  },

  async '格拉斯哥帮（翻页）：翻的是整页的贴图，落平换回真字，前后对得上'(open, report) {
    const t = toolsFor(org)
    const { VIEW, HOME, at } = t
    const page = await t.open(open)
    await t.enter(page, at('推进之王'))
    await page.run(`window.seen = []; { const v = ${VIEW}, apply = v.apply.bind(v); v.apply = () => { apply(); seen.push({ leaf: getComputedStyle(v.canvas).visibility, home: getComputedStyle(v.home).visibility, sheet: getComputedStyle(v.sheet).visibility, step: v.turning?.step ?? -1, value: v.turning?.run.value ?? null }) } }`)
    await page.click(...await t.spotOf(page, '推进之王')); await t.still(page)
    const frames = await page.run('seen')
    const moving = frames.filter(f => f.step === 5)
    report('翻着的时候只看得见贴图，网页藏着', moving.length > 2 && moving.every(f => f.leaf === 'visible' && f.home === 'hidden' && f.sheet === 'hidden'), `${moving.length} 帧`)
    report('落平以后是真的字，贴图收走', frames.at(-1).leaf === 'hidden' && frames.at(-1).sheet === 'visible')
    const missing = await page.run(`(() => { const v = ${VIEW}, words = []; const real = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (text, ...rest) { words.push(text); return real.call(this, text, ...rest) }; v.snapSpread(v.shown); CanvasRenderingContext2D.prototype.fillText = real
      const all = words.join(''), box = v.list.getBoundingClientRect(); return [...document.querySelectorAll('.glasgow .who h2, .glasgow .who p, .glasgow .who dd, .glasgow .list :is(h3, p, blockquote), .glasgow .list span, .glasgow .list b')].filter(e => { const r = e.getBoundingClientRect(); return e.closest('.who') || (r.top > box.top && r.bottom < box.bottom) }).map(e => e.textContent).filter(text => !all.includes(text)) })()`)
    report('看得见的每一句都画进了贴图', !missing.length, missing.join('、'))
    // 往后坐的人往后翻，往前坐的人往回翻
    const ways = []
    for (const [from, to] of [['推进之王', '贝尔德'], ['贝尔德', '摩根']]) {
      await t.show(page, from, true); await t.still(page)
      await page.run(`${VIEW}.show({ person: ${JSON.stringify(to)}, file: true })`); await page.until(`${VIEW}.turning`)
      ways.push(await page.run(`${VIEW}.turning.back`)); await t.still(page)
    }
    report('坐在后面的往后翻，坐在前面的往回翻', ways[0] === false && ways[1] === true)
    await t.show(page, null); await t.still(page)
    report('名字、身份照关系文件写，戴菲恩没有写成格拉斯哥帮的人', await page.run(`(() => { const p = ${VIEW}.data.people; return p.every(q => q.from) && !p.find(q => q.name === '戴菲恩').from.includes('格拉斯哥帮') && p.filter(q => q.section === 'gang').length === 6 })()`))
    await sleep(50)
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },
}
