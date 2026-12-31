// 乌萨斯学生自治团界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'autonomy',
  short: '自治团',
  people: 8,
  ties: 13,
  hero: '凛冬',
  partner: '苦艾',
  other: '早露',          // 要在苦艾先列出来的那几行里，自己的关系又多到要收起
  quiet: '烈夏',
  touch: ['早露', '苦艾'],
  limits: { open: .13, filed: .08, side: .08, lift: .16 },
  words: { token: '纸片', open: '打开档案', partner: '她', other: '她' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    lines: v => v.tie.filter(t => t.lit.target === 1 && !v.file).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.paths[2].getTotalLength() > 4 && getComputedStyle(t.cord).opacity === '1', hits: t.hits })),
    things: v => [...v.face.keys()].map(name => [name, v.faceBox(name), 'fixed']),
    filed: (v, name) => v.file && v.page?.person === name && v.filed.value === 1 && v.page.side.value === 1 && !v.leaving.length,
    list: v => v.page.list,
    file: v => { const boxes = [v.page.card, v.page.sheet].map(probe.boxOf), ways = [...v.nav.children].filter(e => !e.hidden).map(probe.boxOf); return boxes.find(b => ways.some(w => probe.hit(w, b))) ?? boxes[0] },
    progress: v => ({ open: v.open.value, filed: v.filed.value, side: v.page?.side.value ?? 1, lift: Math.max(...[...v.face.values()].map(f => f.lift.value)) }),
  }`,
  /** 没关系的人和线褪了没有；褪了的线还看得见 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.face].filter(([, f]) => Number(getComputedStyle(f.veil).opacity) > .6).map(([n]) => n), dull: v.tie.filter(t => getComputedStyle(t.paths[1]).opacity === '1' && getComputedStyle(t.cord).opacity === '0' && t.paths[1].getTotalLength() > 4).length } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    if (seen.pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`褪淡的人是${seen.pale}`)
    if (seen.dull !== inside.length - of(inside, name).length) wrong.push(`褪淡的线 ${seen.dull} 根`)
    return wrong
  },
  resized: `v => v.room.width === Math.round(innerWidth * Math.min(2, devicePixelRatio)) && v.layout.width === innerWidth`,
  windowMore: `(v, wrong, name) => { const p = v.page, inside = b => b[0] >= 0 && b[1] >= 0 && b[2] <= innerWidth && b[3] <= innerHeight; for (const e of [p.card, p.sheet]) if (!inside(probe.boxOf(e))) wrong.push(name + '的档案出了窗口'); const w = probe.boxOf(p.who), c = probe.boxOf(p.card); if (w[3] > c[3] - 4) wrong.push(name + '的介绍出了纸'); if (parseFloat(getComputedStyle(p.list.querySelector('span')).fontSize) < 14) wrong.push('档案正文小于 14') }`,
}

const t = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '凛冬', back: '真理' }),

  async '自治团（特有）：首屏十三根红线全在，粗细对，没有多的'(open, report) {
    const page = await t.open(open)
    await t.enter(page)
    const seen = await page.run(`${t.VIEW}.tie.map(t => ({ a: t.a, b: t.b, wide: parseFloat(getComputedStyle(t.paths[2]).strokeWidth), long: t.paths[2].getTotalLength(), red: getComputedStyle(t.cord).opacity, hits: t.hits }))`)
    const key = tie => [tie.a, tie.b].sort().join()
    report('每根对得上关系文件里的一条', seen.map(key).sort().join('|') === t.inside.map(key).sort().join('|') && seen.length === 13)
    report('强度 1 的粗，别的细，差一倍以上', seen.every(s => (s.wide > 4) === (t.inside.find(tie => key(tie) === key(s)).strength === 1)) && Math.min(...seen.filter(s => s.wide > 4).map(s => s.wide)) > 2 * Math.max(...seen.filter(s => s.wide <= 4).map(s => s.wide)))
    report('都画出来了，没有从别人身上过', seen.every(s => s.long > 10 && s.red === '1' && !s.hits))
    const faces = await page.run(`[...document.querySelectorAll('.org .face .hex')].map(e => e.getBoundingClientRect().height)`)
    report('八个人的头像一样大', faces.length === 8 && Math.max(...faces) - Math.min(...faces) < 4, faces.map(h => h.toFixed(0)).join('、'))
    const nobody = await page.run(`${t.VIEW}.data.people.filter(p => !p.face).map(p => [p.name, Boolean(${t.VIEW}.face.get(p.name).link.querySelector('.sign'))])`)
    report('没有干员头像的两位用官方团徽', nobody.map(([n]) => n).sort().join() === ['薇卡', '丹尼尔'].sort().join() && nobody.every(([, sign]) => sign))
  },

  async '自治团（特有）：炉火停在屋里时才烧，看档案、减少动态时不烧'(open, report) {
    const page = await t.open(open)
    await t.enter(page)
    const V = t.VIEW
    const looks = `(() => { const v = ${V}, c = v.flame.getContext('2d').getImageData(0, 0, v.flame.width, v.flame.height).data; let n = 0; for (let i = 0; i < c.length; i += 397) n = (n * 31 + c[i]) % 1e9; return n })()`
    await page.until(`${V}.flame.classList.contains('lit') && ${V}.flame.width > 300`, 3000)
    const first = await page.run(looks)
    await page.until(`${looks} !== ${first}`, 1000)
    report('进来以后火在动', true)
    const [flame, hearth] = await page.run(`(() => { const v = ${V}, r = v.flame.getBoundingClientRect(), f = v.layout.fire.box; return [[r.left, r.top, r.right, r.bottom], f] })()`)
    report('火正好盖在炉口上', flame.every((n, i) => Math.abs(n - hearth[i]) < 1))
    await page.run(`${V}.show({ person: '凛冬', file: true }); 0`)
    await page.until(`!${V}.frame`)
    report('看档案时停了', await page.run(`!${V}.burning && !${V}.flame.classList.contains('lit')`))
    await page.run(`${V}.show({}); 0`)
    await page.until(`!${V}.frame`)
    report('放回墙上又烧起来', await page.run(`Boolean(${V}.burning) && ${V}.flame.classList.contains('lit')`))
    const calm = await t.open(open, { reducedMotion: true })
    await t.enter(calm)
    report('减少动态效果时一直静止', await calm.run(`!terra.orgs.current.view.burning && !terra.orgs.current.view.flame.classList.contains('lit')`))
  },

  async '自治团（特有）：选人时线原地不断开，全图里指线也出字'(open, report) {
    const page = await t.open(open)
    await t.enter(page)
    const spot = await page.run(`(() => { const t = ${t.VIEW}.tie.find(t => [t.a, t.b].includes('早露') && [t.a, t.b].includes('苦艾')), q = t.hit.getPointAtLength(t.hit.getTotalLength() / 2); return [q.x, q.y] })()`)
    await page.move(20, 450); await page.move(...spot)
    await page.until(`probe.said(${t.VIEW})`, 900).catch(() => {})
    report('没选人时指到线，也出那一句', (await t.said(page))?.text === t.inside.find(tie => [tie.a, tie.b].sort().join() === ['早露', '苦艾'].sort().join()).summary)
    await page.move(20, 450)
    const least = await page.run(`new Promise(done => { const v = ${t.VIEW}, mine = v.tiesOf('凛冬'), full = mine.map(t => t.paths[2].getTotalLength()); let least = 1; v.show({ person: '凛冬' }); const look = () => { mine.forEach((t, i) => { least = Math.min(least, t.paths[2].getTotalLength() / full[i], Number(getComputedStyle(t.cord).opacity)) }); v.frame ? requestAnimationFrame(look) : done(least) }; requestAnimationFrame(look) })`)
    report('凛冬的线从头到尾都在', least > .98, `最短时还有 ${(least * 100).toFixed(0)}%`)
  },
}
