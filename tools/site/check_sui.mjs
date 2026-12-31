// 岁家和司岁台界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { existsSync, readFileSync } from 'node:fs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

const HUNG = ['重岳', '望', '令', '均', '颉', '黍', '绩', '易', '年', '方', '夕', '余']

export const org = {
  id: 'sui',
  short: '岁家',
  people: 19,
  ties: 45,
  hero: '望',
  partner: '左乐',
  other: '夕',          // 要在左乐先列出来的那几行里，自己的关系又多到要收起
  roads: [['望', '陈'], ['夕', '嵯峨']],
  limits: { open: .08, filed: .12 },
  words: { token: '幅字', open: '拨开那幅字', partner: '他', other: '她' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    things: v => [...v.face.values()].flatMap(({ spot }) => { const { x, y, r, words, name } = spot; return [[name, [x - r * .92, y - r * .8, x + r * .92, y + r * .8], 'fixed'], [name + '的字', words, 'fixed']] }),
    filed: (v, name) => v.file && v.person === name && v.sheetOf === name && v.filed.value === 1 && v.turn.value === 1,
    file: v => probe.boxOf(document.querySelector('.org .file .paper')),
    titled: v => probe.boxOf(document.querySelector('.org .file .strip')),          // 大字写在左边那幅布上，不在右边的纸上
    covered: (v, box) => [...v.face.values()].filter(f => f.pale.target === 0 && v.boxesOf(f.spot).some(b => probe.hit(box, b, 2))).map(f => f.name),
    progress: v => ({ open: v.open.value, filed: v.filed.value }),
  }`,
  /** 没关系的人和幅都暗了，有关系的都亮着 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.face].filter(([, f]) => f.pale.value === 1).map(([n]) => n), lit: [...v.cloth].filter(([, c]) => c.on.value === 1).map(([n]) => n) } })()`)
    if (seen.pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的人是${seen.pale}`)
    if (seen.lit.sort().join() !== HUNG.filter(n => near.has(n)).sort().join()) wrong.push(`亮着的幅是${seen.lit}`)
    return wrong
  },
  resized: `v => v.canvas.width === Math.round(v.paper.offsetWidth * Math.min(2, devicePixelRatio)) && Math.abs(v.board.size[0] - innerWidth) < 1
    && [['.strip', 'h2'], ['.paper', '.list']].every(([box, inner]) => { const [a, b] = [box, inner].map(c => document.querySelector('.org .file ' + c).getBoundingClientRect()); return b.left >= a.left - 1 && b.right <= a.right + 1 && b.top >= a.top - 1 && b.bottom <= a.bottom + 1 })`,          // 大字在布里，行在纸里
  withoutWebgl: `v => v.ink === null && getComputedStyle(document.querySelector('.org .file')).visibility === 'visible'`,
}

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '左乐', back: '望' }),

  async '岁家（幅和人）：次序、碑文、离没离开、头像大小照名单'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page)
    const V = t.VIEW
    const extra = t.plan.extra
    const across = await page.run(`${JSON.stringify(HUNG)}.map(n => { const r = ${V}.face.get(n).picture.getBoundingClientRect(); return r.left + r.width / 2 })`)
    report('十二幅从左到右照碑文的次序站', across.every((x, i) => !i || x > across[i - 1]) && HUNG.every((n, i) => extra[n].rank === i + 1))
    const wrong = []
    let checked = 0
    for (const [name, about] of Object.entries(extra)) {
      if (!about.stele) continue
      const wiki = new URL(`../../research/raw/ops2/${name}.wiki`, import.meta.url)
      if (!existsSync(wiki)) continue
      checked += 1
      const text = readFileSync(wiki, 'utf8')
      for (const line of about.stele) if (!text.includes(line)) wrong.push(`${name}：${line}`)
    }
    report('碑文每一句都在干员档案原文里', !wrong.length, wrong.join('；') || (checked ? '' : '本机无 research/raw/，跳过原文核对'))
    const lamps = await page.run(`[...${V}.face].filter(([, f]) => f.lamp).map(([n, f]) => [n, f.lamp.classList.contains('out')])`)
    report('离开了的灯是灭的，还在的亮着', lamps.length === 4 && lamps.every(([n, out]) => out === extra[n].role.startsWith('曾')), lamps.map(([n, out]) => n + (out ? '灭' : '亮')).join('、'))
    const small = []
    for (const [w, h] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) {
      await page.size(w, h)
      await page.until(`${V}.size[0] === ${w} && ${V}.size[1] === ${h}`)
      small.push(...await page.run(`(async () => { const { touching } = await import('./orgs/sui/layout.js'), v = ${V}, out = [], list = [...v.face.values()]
        for (const f of list) if (f.person.face && f.picture.getBoundingClientRect().width < 67.5) out.push('${w}×${h} ' + f.name + '的头像太小')
        list.forEach((a, i) => list.slice(i + 1).forEach(b => touching(a.spot, b.spot) && out.push('${w}×${h} ' + a.name + '和' + b.name + '压着')))
        return out })()`))
    }
    report('四种窗口：头像不小于 68，谁也不压谁（按六边形算）', !small.length, small.join('；'))
  },

  async '岁家（离开的人）：已故、已离任、本名，档案里都写明'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page)
    const read = async name => { await t.show(page, name, true); return page.run(`({ title: document.querySelector('.org .file h2').textContent, note: document.querySelector('.org .file .where')?.textContent ?? '' })`) }
    for (const [name, words] of [['颉', '已故'], ['重岳', '已从玉门卸任'], ['椿', '曾任监正'], ['荣晚晴', '曾是秉烛人'], ['录武官', '本名云青萍']]) {
      const { title, note } = await read(name)
      report(`${name}：${words}`, title === name && note.includes(words), `${title} ${note}`)
    }
  },

  async '岁家（换档案）：连着换人，最后只剩一份，写的是最后那个'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open)
    await t.enter(page, t.at('望', true))
    for (const name of ['颉', '余', '年', '左乐']) { await page.run(`${t.VIEW}.show({ person: '${name}', file: true })`); await new Promise(done => setTimeout(done, 130)) }
    await page.until(`!${t.VIEW}.frame`)
    const seen = await page.run(`({ name: document.querySelector('.org .file h2').textContent, left: document.querySelectorAll('.org .gone').length, ruled: document.querySelector('.org .file').classList.contains('ruled'), rows: document.querySelectorAll('.org .file .list a').length })`)
    report('左乐，朱栏纸，23 行，没有剩下旧的', seen.name === '左乐' && !seen.left && seen.ruled && seen.rows === 23, JSON.stringify(seen))
  },
}
