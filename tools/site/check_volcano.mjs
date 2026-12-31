// 新汐斯塔界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'volcano',
  short: '新汐斯塔',
  people: 18,
  ties: 27,
  hero: '苍苔',
  partner: '锡兰',
  other: '赫尔曼',
  quiet: '哈莉',
  touch: ['锡兰', '青枳'],
  roads: [['锡兰', '博士'], ['锡兰', '艾雅法拉'], ['青枳', '青枳的爷爷']],
  limits: { open: .08, filed: .12, dusk: .12 },
  words: { token: '路牌', open: '走到牌子跟前', partner: '她', other: '他', half: '走到一半退回街上、退到一半又走近，最后停在牌子跟前', smooth: '走近、退回、天色都没有跳', quick: '在档案里飞快地换人，写的是最后点的那个人' },
  probe: `{
    filed: (v, name) => v.file === true && v.sheet?.person === name && v.sheet.run.value === 1 && v.sheets.length === 1,
    things: v => [...v.seat.keys()].flatMap(name => v.boxesOf(name).map((box, i) => [name + (i ? '的字板' : '的头像'), box, 'fixed'])),
    rows: v => [...document.querySelectorAll('.volcano .file .list a')].map(a => ({ link: a, name: a.querySelector('b').textContent, summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.closest('.beyond') ? a.querySelector('i')?.textContent ?? '' : null })),
    list: v => document.querySelector('.volcano .file .list'),
    why: v => document.querySelector('.volcano .file .why')?.textContent,
    file: v => { const b = probe.boxOf(document.querySelector('.volcano .file .board')), rim = v.layout.sign.rim; return [b[0] - rim, b[1] - rim, b[2] + rim, b[3] + rim] },
    titled: v => probe.boxOf(document.querySelector('.volcano .file .who')),
    progress: v => ({ open: v.open.value, filed: v.closeness ?? 0, dusk: v.dusk.value }),
  }`,
  /** 没关系的灯灭掉、字变暗，有关系的亮着 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`[...${VIEW}.seat.keys()].map(n => [n, ${VIEW}.lamps.get(n).value, ${VIEW}.seat.get(n).link.classList.contains('off')])`)
    const wrong = seen.filter(([n, lamp, off]) => lamp !== (near.has(n) ? 1 : 0) || off === near.has(n)).map(([n]) => n)
    return seen.length === ours.size && !wrong.length ? [] : [`灯亮错的是${wrong}`]
  },
  /** 每串灯的概括都挂得下：不压人、不出窗口、绳子不从人身上过；牌子上的字不顶边；档案的头牌不压名单、不压按钮，字不出头牌 */
  windowMore: `(v, wrong, name) => {
    v.show({ person: name }, { instant: true })
    for (const tie of v.tiesOf(name)) {
      v.point(tie)
      const say = document.querySelector('.volcano .say.shown'), b = probe.boxOf(say)
      for (const [other, box] of probe.things(v)) if (probe.hit(b, box, 1)) wrong.push(name + '：' + tie.a + '和' + tie.b + '的概括压住了' + other)
      if (b[0] < 0 || b[1] < 0 || b[2] > innerWidth || b[3] > innerHeight) wrong.push(name + '：' + tie.a + '和' + tie.b + '的概括出了窗口')
      for (const line of [...say.querySelectorAll('i')].filter(i => !i.hidden)) {
        const long = parseFloat(line.style.height), turn = parseFloat(line.style.transform.slice(7)), x = parseFloat(say.style.left) + parseFloat(line.style.left), y = parseFloat(say.style.top) + parseFloat(line.style.top)
        const over = new Set(Array.from({ length: 60 }, (_, i) => [x - Math.sin(turn) * long * i / 59, y + Math.cos(turn) * long * i / 59]).flatMap(([a, c]) => probe.things(v).filter(([, q]) => a > q[0] + 3 && a < q[2] - 3 && c > q[1] + 3 && c < q[3] - 3).map(([other]) => other)))
        if (over.size) wrong.push(name + '：' + tie.a + '和' + tie.b + '那块牌的绳子从' + [...over].join('、') + '身上过')
      }
      const text = say.querySelector('span'); if (text.getBoundingClientRect().right > b[2] - 8) wrong.push(name + '：' + tie.summary + '放不下')
    }
    v.point(null)
    for (const [who, seat] of v.seat) { const own = probe.boxOf(seat.words); for (const e of seat.words.children) { const r = document.createRange(); r.selectNodeContents(e); const t = r.getBoundingClientRect(); if (t.left < own[0] + 1 || t.right > own[2] - 1 || t.bottom > own[3] + 2) wrong.push(who + '的字顶到牌边：' + e.textContent) } }
    v.show({ person: name, file: true }, { instant: true })
    const who = document.querySelector('.volcano .file .who'), plate = probe.boxOf(document.querySelector('.volcano .file .plate')), k = v.layout.sign.k
    const words = [...who.children].map(probe.boxOf), low = Math.max(...words.map(b => b[3])), wide = [Math.min(...words.map(b => b[0])), Math.max(...words.map(b => b[2]))]
    if (low > (v.layout.tall ? plate[1] + 280 * k : plate[1] + 572 * k)) wrong.push(name + '：介绍伸出头牌，低了 ' + Math.round(low - plate[1] - 572 * k))
    if (who.scrollWidth > who.clientWidth + 1) wrong.push(name + '：头牌上的字横着放不下')
    for (const a of document.querySelectorAll('.volcano .file .list li:not([hidden]) a .hex')) if (!v.layout.tall && a.getBoundingClientRect().left < plate[0] + 456 * k) wrong.push(name + '：头牌压住名单')
    const list = document.querySelector('.volcano .file .list'), body = probe.boxOf(list)
    if (!v.layout.tall && body[0] < plate[0] + 456 * k) wrong.push(name + '：头牌压住介绍')
    if (list.scrollWidth > list.clientWidth + 1) wrong.push(name + '：字板上的字横着放不下')
    for (const e of [probe.leave(v), probe.putBack(v)]) if (probe.hit(probe.boxOf(e), [plate[0], plate[1], plate[0] + 456 * k, plate[1] + (v.layout.tall ? 300 : 600) * k])) wrong.push(name + '：按钮压住头牌')
  }`,
  withoutWebgl: `v => !v.street && document.querySelector('.volcano .still').checkVisibility() && v.root.hasAttribute('data-plain')`,
}

const t = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '锡兰', back: '苍苔' }),

  async '新汐斯塔（手机）：街滑开以后再打开档案，两块牌和按钮都在窗口里，单子展开也放得下'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    await page.size(390, 844)
    await t.enter(page)
    const wrong = []
    for (const slid of [0, 220]) {
      for (const name of t.names ?? (await page.run(`[...${t.VIEW}.seat.keys()]`))) {
        await page.run(`(() => { const v = ${t.VIEW}; v.show({ person: ${JSON.stringify(name)} }, { instant: true }); v.root.scrollLeft = ${slid}; v.show({ person: ${JSON.stringify(name)}, file: true }, { instant: true }); document.querySelector('.volcano .file .unfold')?.click() })()`)
        await sleep(30)
        const seen = await page.run(`(() => { const box = q => { const b = document.querySelector(q).getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom] }, file = '.volcano .file ', list = document.querySelector(file + '.list')
          const rows = [...document.querySelectorAll(file + '.list li')].filter(row => { const line = row.querySelector('a > span'); return line.scrollWidth > line.clientWidth + 1 || line.getBoundingClientRect().height > 40 || row.querySelector('b').getBoundingClientRect().right > row.getBoundingClientRect().right }).length
          return { board: box(file + '.board'), who: box(file + '.who'), face: box(file + '.face'), ways: box('.volcano .ways'), rows, wide: list.scrollWidth > list.clientWidth + 1, words: Math.max(...[...document.querySelector(file + '.who').children].map(e => e.getBoundingClientRect().bottom)), plate: box(file + '.plate') } })()`)
        const out = Object.entries({ board: seen.board, who: seen.who, face: seen.face, ways: seen.ways }).filter(([, b]) => b[0] < 0 || b[2] > 390 || b[3] > 844).map(([key]) => key)
        if (out.length) wrong.push(`${name}（滑开 ${slid}）：${out}出了窗口`)
        if (seen.board[3] > seen.ways[1] - 4) wrong.push(`${name}：字板压住按钮`)
        if (seen.rows || seen.wide) wrong.push(`${name}：单子有 ${seen.rows} 行放不下`)
        if (seen.words > seen.board[1] - 30) wrong.push(`${name}：头牌上的字太长`)
        await page.run(`${t.VIEW}.show({ person: ${JSON.stringify(name)} }, { instant: true })`)
      }
    }
    report('18 个人、街滑开和没滑开，都放得下', !wrong.length, wrong.slice(0, 6).join('；'))
    report('回到街上以后还能左右滑', await page.run(`(() => { const r = ${t.VIEW}.root; r.scrollLeft = 150; return r.scrollLeft === 150 && getComputedStyle(r).overflowX === 'auto' })()`))
    report('没有报错', !page.problems.length, page.problems.join('；'))
  },

  async '新汐斯塔（特有）：标志和身份跟着名单走，灯停了水还在动'(open, report) {
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page)
    const seen = await page.run(`[...${t.VIEW}.seat].map(([name, seat]) => ({ name, face: Boolean(seat.link.querySelector('image')), mark: ${t.VIEW}.markOf(${t.VIEW}.people.get(name)), role: seat.role.textContent }))`)
    const { plan } = t
    const where = name => plan.members[name] ?? Object.keys(plan.sections).find(key => plan.sections[key].head === name)
    const wrong = seen.filter(s => s.mark !== plan.sections[where(s.name)].mark || s.role !== plan.extra[s.name].role || s.face !== Boolean(t.person(s.name).avatar))
    report('18 块路牌的标志、身份、有没有头像', seen.length === 18 && !wrong.length, wrong.map(w => w.name).join('、'))
    report('已故的两位首屏写着', ['芭芭拉', '知更鸟爷爷'].every(name => seen.find(s => s.name === name).role.startsWith('已故')))
    const calm = await page.run(`(async () => { const v = ${t.VIEW}, before = v.time; await new Promise(done => setTimeout(done, 400)); return v.time === before && !v.breath })()`)
    report('减少动态效果时水和灯都停着', calm)

    const live = await t.open(open)
    await t.enter(live)
    const moving = await live.run(`(async () => { const v = ${t.VIEW}; if (v.frame) return 'frame'; const before = v.time; await new Promise(done => setTimeout(done, 600)); return v.time > before && !v.frame })()`)
    report('平时停稳以后水和灯接着动，又不算“还在动”', moving === true, String(moving))
    await live.run(`terra.orgs.current.view.exit(); 1`)
    report('没有报错', !live.problems.length && !page.problems.length, [...live.problems, ...page.problems].join('；'))
  },
}
