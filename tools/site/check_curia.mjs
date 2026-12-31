// 拉特兰城（教皇厅和公证所）界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

// 照 docs/次级势力/教皇厅和公证所/光环和信物_原文.md 另抄一份，不从网页代码里读：网页写错了才查得出来
const FEELS = ['教宗', '薇尔丽芙', '蕾缪安', '空构', '见行者', '隐现', '奥伦', '信仰搅拌机', '安多恩']
const THING = { 教宗: 'pope', 薇尔丽芙: 'velliv', 蕾缪安: 'lemuen', 空构: 'spuria', 阿摩斯: 'amos', 送葬人: 'executor', 菲亚梅塔: 'fiammetta', 见行者: 'enforcer', 隐现: 'insider', 莫斯提马: 'mostima', 奥伦: 'oren', 信仰搅拌机: 'mixer', 安多恩: 'andoain', 吉亚洛夫妇: 'parents', 贝托尼: 'bettoni' }
const RARE = ['吉亚洛夫妇', '贝托尼']                 // 平时不露面，和选中的人有关才出来
export const org = {
  id: 'curia',
  short: '教皇厅',
  people: 15,
  ties: 36,
  hero: '送葬人',
  partner: '蕾缪安',
  other: '菲亚梅塔',
  first: ['教宗', '薇尔丽芙', '蕾缪安', '空构', '阿摩斯', '送葬人', '菲亚梅塔', '见行者', '隐现', '莫斯提马', '奥伦', '信仰搅拌机', '安多恩'],
  limits: { open: .08, filed: .12, clear: .16, lead: .26 },
  words: { name: '拉特兰城', token: '头像', building: '拉特兰', all: '十三位常驻和两位不常驻的' },
  probe: `{
    // 一人两行：第一行名字和哪国，第二行概括
    rows: v => [...document.querySelectorAll('.org .list a')].map(a => ({ link: a, name: a.querySelector('b').textContent, summary: a.querySelector('.what').textContent, strong: a.classList.contains('strong'), nation: a.closest('.beyond') ? a.querySelector('i')?.textContent ?? '' : null })),
    link: (v, name) => { const f = v.face.get(name); return f.link.hidden ? null : f.link },
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: parseFloat(t.core.style.strokeWidth) > 2.2, drawn: t.core.getTotalLength() > 4, hits: t.hits })),
    filed: (v, name) => v.file === true && v.content === name && v.clear.value === 1 && v.filed.value === 1,
    things: v => [...v.face].filter(([, f]) => f.show.target).map(([name, f]) => [name, v.faceBox(name), f.extra ? 'extra' : 'fixed']),
    // 档案页是 L 形：左列短、单子长，按钮在左列底下。这里报上面那一截，按钮和单子、名字分开查，见 windowMore
    file: v => { const a = probe.boxOf(document.querySelector('.org .who')), b = probe.boxOf(document.querySelector('.org .scroll')); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), a[3]] },
    covered: (v, box) => [...v.face].filter(([name, f]) => f.show.target && !f.pale.target && probe.hit(box, v.faceBox(name), 2)).map(([name]) => name),
    progress: v => ({ open: v.open.value * v.lit.value, filed: v.filed.value, clear: v.clear.value, lead: v.lead.value }),
  }`,
  /** 档案页左边那一列：按钮不压名字和介绍，名字不出列、不碰到单子；全名、概括都放得下 */
  windowMore: `(v, wrong, name) => {
    if (!v.file) return
    const words = probe.boxOf(document.querySelector('.org .words')), list = probe.boxOf(document.querySelector('.org .scroll')), title = document.querySelector('.org h2')
    if (probe.hit(probe.boxOf(document.querySelector('.org .ways')), list)) wrong.push(name + '：按钮压住单子')
    if (probe.hit(probe.boxOf(document.querySelector('.org .ways')), words)) wrong.push(name + '：按钮压住名字或介绍')
    if (probe.hit(words, list) || title.scrollWidth > title.clientWidth + 1) wrong.push(name + '：名字出了自己那一列')
    if ([...document.querySelectorAll('.org .list a, .org .list .what')].some(a => a.scrollWidth > a.clientWidth + 1)) wrong.push(name + '：有一行放不下')
    const text = probe.boxOf(document.querySelector('.org .list')), basics = document.querySelector('.org .basics'), p = probe.boxOf(v.sketch), c = v.core, core = [p[0] + (p[2] - p[0]) * c[0], p[1] + (p[3] - p[1]) * c[1], p[0] + (p[2] - p[0]) * c[2], p[1] + (p[3] - p[1]) * c[3]]
    if (basics && basics.closest('.who') && probe.hit(probe.boxOf(document.querySelector('.org .ways')), probe.boxOf(basics), -8)) wrong.push(name + '：按钮挨着基础档案')
    if (probe.hit(text, core, -4) || probe.hit(words, core) || probe.hit(probe.boxOf(document.querySelector('.org .ways')), core)) wrong.push(name + '：手稿压住字')
    if (core[0] < 0 || core[1] < 0 || core[3] > innerHeight + 1 || (core[2] - innerWidth) / (core[2] - core[0]) > .2) wrong.push(name + '：手稿出了窗口')
    if (core[2] - core[0] < 150 && core[3] - core[1] < 150) wrong.push(name + '：手稿太小')
  }`,
  /** 露出来的两位、变淡的人、引线收干净没有 */
  async perPerson(page, name, lines, { inside, of, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}; return { rare: [...v.face].filter(([, f]) => f.extra && !f.link.hidden).map(([n]) => n), pale: [...v.face].filter(([, f]) => f.pale.value === 1).map(([n]) => n), leaders: [...v.face.values()].filter(f => f.line && f.line.style.visibility === 'visible').length, aura: v.aura.value, lines: v.tie.filter(t => !t.button.hidden).map(t => [t.a, t.b, getComputedStyle(t.core).stroke]), halo: [...v.face].filter(([, f]) => f.glow && Number(f.glow.style.opacity) === 1).map(([n]) => n) } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const same = (a, b) => [...a].sort().join() === [...b].sort().join()
    if (!same(seen.rare, RARE.filter(n => near.has(n)))) wrong.push(`不常驻的露出来的是${seen.rare}`)
    if (!same(seen.pale, [...org.first, ...RARE].filter(n => !near.has(n)))) wrong.push(`变淡的是${seen.pale}`)
    if (seen.leaders) wrong.push(`还有 ${seen.leaders} 根引线和关系线同时在`)
    const both = (a, b) => FEELS.includes(a) && FEELS.includes(b)
    if (seen.aura !== Number(FEELS.includes(name))) wrong.push(`像头顶的光环是 ${seen.aura}`)
    if (!same(seen.halo, FEELS.includes(name) ? [...near].filter(n => FEELS.includes(n)) : [])) wrong.push(`亮着光环的是${seen.halo}`)
    for (const [a, b, colour] of seen.lines) if ((colour === 'rgb(240, 191, 102)') !== both(a, b)) wrong.push(`${a}和${b}的线颜色不对`)
    return wrong
  },
}

const { open: openNear, enter, still, spotOf, VIEW, HOME, at } = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '送葬人', back: '蕾缪安' }),
  async '教皇厅（特有）：引线和关系线从不同时在，手稿画的是他自己那件'(open, report) {
    const page = await openNear(open)
    await enter(page)
    const first = await page.run(`(() => { const v = ${VIEW}; return { leaders: [...v.face.values()].filter(f => f.line?.style.visibility === 'visible').length, ties: v.tie.filter(t => !t.button.hidden).length } })()`)
    report(`首屏十三根引线、没有关系线（${first.leaders}、${first.ties}）`, first.leaders === 13 && first.ties === 0)
    await page.run(`(() => { window.both = 0; window.seen = 0; const v = ${VIEW}, apply = v.apply; v.apply = function () { apply.call(this); const l = [...v.face.values()].some(f => f.line?.style.visibility === 'visible'), t = v.tie.some(t => !t.button.hidden && t.drawn.value > 0); window.seen += 1; if (l && t) window.both += 1 } })()`)
    for (const name of ['送葬人', '蕾缪安', '安多恩']) { await page.click(...await spotOf(page, name)); await still(page) }
    await page.key('Escape')
    await still(page)
    const during = await page.run('[window.seen, window.both]')
    report(`选人、换人、退回，${during[0]} 帧里两样同时在的有 ${during[1]} 帧`, during[0] > 30 && during[1] === 0)
    const gold = await page.run(`(() => { const v = ${VIEW}; return [...v.face].filter(([, f]) => !f.extra && Number(f.ring.style.opacity) === 1).map(([n]) => n).sort().join() })()`)
    report(`首屏金框只给能共感的九个人（${gold}）`, gold === [...FEELS].sort().join())
    // 数一数画布上有墨的点：首屏有针有字，选了人就收干净
    const ink = () => page.run(`(() => { const c = ${VIEW}.marks, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 0; return n })()`)
    const home = await ink()
    const asked = await page.run(`${VIEW}.asked`)
    await enter(page, at('蕾缪安'))
    const picked = await ink()
    const left = await page.run(`${VIEW}.asked`)
    report(`首屏铳底下写着那句问句，选了人删干净（“${asked}”、“${left}”）`, asked === 'How do angels connect?' && left === '')
    report(`石像身上的针和字母首屏画着、选了人收干净（${home}、${picked}）`, home > 4000 && picked === 0)
    const across = await page.run(`(() => { const v = ${VIEW}, [a, b] = [v.layout.point([926, 176]), v.layout.point([994, 262])], bad = []; for (const name of v.people.keys()) for (const [tie, { curve, from, to }] of v.pathsOf(name)) for (let i = 0; i <= 200; i += 1) { const t = from + (to - from) * i / 200, u = 1 - t, [p, q, r] = curve, x = u * u * p[0] + 2 * u * t * q[0] + t * t * r[0], y = u * u * p[1] + 2 * u * t * q[1] + t * t * r[1]; if (x > a[0] && x < b[0] && y > a[1] && y < b[1]) { bad.push(name + '：' + tie.a + '和' + tie.b); break } } return bad })()`)
    report(`没有一条关系线横在像的脸上${across.length ? `：${across}` : ''}`, !across.length)
    const wrong = []
    for (const name of Object.keys(THING)) {
      await enter(page, at(name, true))
      const got = await page.run(`(() => { const v = ${VIEW}; return [v.sketch.src.split('/').pop(), v.black.src.split('/').pop(), v.sketch.naturalWidth > 0, getComputedStyle(v.sketch).visibility, v.sketch.style.clipPath] })()`)
      if (got[0] !== `${THING[name]}.webp` || got[1] !== `${THING[name]}-shape.webp` || !got[2] || got[3] !== 'visible' || got[4]) wrong.push(`${name} 是“${got}”`)
    }
    report(`十五个人的手稿各是自己那件，都画全了${wrong.length ? `：${wrong}` : ''}`, !wrong.length)
  },
}
