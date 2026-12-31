// 雅赛努斯界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'athenus',
  short: '雅赛努斯',
  people: 10,
  ties: 21,
  hero: '摆渡人',
  partner: '帕拉斯',
  other: '调香师',
  limits: { open: .08, filed: .12, ink: .25 },
  words: { token: '陶片', building: '雅赛努斯', open: '陶片翻到背面', half: '陶片翻到一半放回、放到一半又翻，最后是翻开的', smooth: '翻、放、显字都没有跳', quick: '背面飞快地换人，写的是最后点的那个人' },
  probe: `{
    link: (v, name) => v.shard.get(name)?.link ?? null,
    filed: (v, name) => v.file === true && v.person === name && v.content === name && v.filed.value === 1 && v.ink.value === 1,
    things: v => Object.entries(v.layout.people).flatMap(([name, p]) => [[name, v.box(p), 'fixed'], [name + '的名字', p.name, 'fixed']]),
    file: v => { const [a, b] = ['.who', '.list'].map(s => document.querySelector('.athenus .file ' + s).getBoundingClientRect()); return [Math.min(a.left, b.left), Math.min(a.top, b.top), Math.max(a.right, b.right), Math.max(a.bottom, b.bottom)] },
    progress: v => ({ open: v.open.value, filed: v.filed.value, ink: v.ink.value }),
  }`,
  /** 没关系的褪色，有关系的不褪；没有头像的露出刻字，不放图 */
  async perPerson(page, name, lines, { inside, of, ours, person, VIEW }) {
    const seen = await page.run(`[...${VIEW}.shard.values()].map(s => [s.person, s.pale.value, Boolean(s.body.querySelector('image'))])`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    return seen.flatMap(([who, pale, face]) => [...(pale === (near.has(who) ? 0 : 1) ? [] : [`${who}该${near.has(who) ? '亮着' : '褪色'}`]), ...(face === Boolean(person(who).avatar) ? [] : [`${who}的头像不对`])])
  },
  resized: `v => document.querySelector('canvas.air').width === Math.round(innerWidth * devicePixelRatio) && Math.abs(document.querySelector('.athenus .who').getBoundingClientRect().left + document.querySelector('.athenus .who').getBoundingClientRect().width / 2 - v.layout.file.x) < 1`,
  withoutWebgl: `v => v.disc === null && v.mural === null && document.querySelector('.athenus .file').classList.contains('bare')`,
}

const { inside, ours, VIEW, enter, open: openNear } = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '调香师', back: '摆渡人' }),
  async '雅赛努斯（陶背画）：每个人翻开都有自己的一幅，换人跟着换'(open, report) {
    const page = await openNear(open)
    await enter(page)
    const inked = []
    for (const name of ours) {
      await page.run(`${VIEW}.show({ person: ${JSON.stringify(name)}, file: true }, { instant: true })`)
      await page.until(`${VIEW}.content === ${JSON.stringify(name)} && !${VIEW}.frame`)
      inked.push(await page.run(`(() => { const c = ${VIEW}.drawing, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0, sum = 0; for (let i = 0; i < d.length; i += 64) if (d[i] > 128) { n += 1; sum = (sum * 31 + i) % 1000003 } return [n, sum] })()`))
    }
    report(`十幅都画上了，各不相同`, inked.length === 10 && inked.every(([n]) => n > 1500) && new Set(inked.map(([, sum]) => sum)).size === 10, JSON.stringify(inked))
  },
  async '雅赛努斯（首屏）：21 条线全画着，粗细对，不从别人的陶片和名字上过'(open, report) {
    const page = await openNear(open)
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.size(width, height)
      await enter(page)
      const lines = await page.run(`${VIEW}.tie.map(t => ({ a: t.a, b: t.b, strong: t.button.classList.contains('s1'), shown: !t.button.hidden && t.hit.getTotalLength() > 20, hits: t.hits,
        over: (() => { const n = t.hit.getTotalLength(), bad = new Set(); for (let i = 0; i <= 80; i += 1) { const p = t.hit.getPointAtLength(n * i / 80); for (const [who, s] of Object.entries(${VIEW}.layout.people)) { if (who !== t.a && who !== t.b && Math.hypot(p.x - s.x, p.y - s.y) < s.r) bad.add(who); const [l, u, r, d] = s.name; if (p.x > l && p.x < r && p.y > u && p.y < d) bad.add(who + '的名字') } } return [...bad] })() }))`)
      const wrong = lines.flatMap(line => {
        const real = inside.find(t => [t.a, t.b].sort().join() === [line.a, line.b].sort().join())
        return [...(real && line.strong === (real.strength === 1) && line.shown ? [] : [`${line.a}和${line.b}没画对`]), ...(line.over.length ? [`${line.a}和${line.b}压着${line.over}`] : [])]
      })
      report(`${width}×${height}：${lines.length} 条`, lines.length === inside.length && !wrong.length, wrong.join('；'))
    }
    for (const [width, height] of [[1440, 900], [1920, 1080], [820, 1180]]) {
      await page.size(width, height); await enter(page)
      const bad = await page.run(`(() => { const v = ${VIEW}, L = v.layout, out = []
        const meet = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]
        const people = Object.entries(L.people).flatMap(([n, p]) => [[n, v.box(p)], [n + '的名字', p.name]])
        const painted = [['弹琴的人像', L.hero.box], ...L.pipers.map((p, i) => ['吹笛人' + i, [p.x - p.h * .45, p.y - p.h * .45, p.x + p.h * .45, p.y + p.h * .45]]), ...v.mural.birds.map(([x, y, s], i) => ['鸟' + i, [x - s * .5, y - s * .4, x + s * .5, y + s * .4]])]
        for (const [a, b] of painted) { for (const [n, q] of people) if (meet(b, q)) out.push(a + '碰着' + n); for (const t of v.tie) if (t.points.some(([x, y]) => x > b[0] && x < b[2] && y > b[1] && y < b[3])) out.push(a + '碰着' + t.a + '和' + t.b + '的线') }
        return out })()`)
      report(`${width}×${height}：画里的人像和鸟不碰人、字、线`, !bad.length, bad.join('；'))
    }
    await page.size(1440, 900); await enter(page)
    report('十个人都连着线', [...ours].every(name => inside.some(t => t.a === name || t.b === name)))
  },
}
