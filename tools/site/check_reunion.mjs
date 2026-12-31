// 整合运动界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'reunion',
  short: '整合运动',
  people: 17,
  ties: 39,
  hero: '塔露拉',
  partner: '霜星',
  other: '爱国者',
  words: { token: '名条', open: '打开名册' },
  limits: { open: .08, filed: .12, turn: .14 },
  probe: `{
    link: (v, name) => v.tag.get(name).link,
    things: v => v.file ? [] : v.order.map(name => [name, v.layout.tags[name].box, 'fixed']),
    lines: v => v.tie.filter(t => t.drawn.target === 1 && !v.file).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.drawn.value > .99 && t.stitches.length > 0 && t.hit.getTotalLength() > 4, hits: t.hits })),
    filed: (v, name) => v.file && v.person === name && v.content === name && v.filed.value === 1 && v.ink.value === 1,
    rows: v => [...document.querySelectorAll('.reunion .page li a')].map(a => ({ link: a, name: a.querySelector('b').textContent, summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.closest('.beyond') ? a.querySelector('i').textContent : null })),
    list: v => document.querySelector('.reunion .others .list, .reunion .single .list'),
    why: v => document.querySelector('.reunion .about p').textContent,
    progress: v => ({ open: v.open.value, filed: v.filed.value, turn: v.turn.value }),
  }`,
  // 没关系的变淡，名字还要读得出；线和名条之间不脱节
  async perPerson(page, name, lines, { ours, VIEW }) {
    const near = new Set([name, ...lines.flatMap(line => [line.a, line.b])])
    const pale = await page.run(`[...${VIEW}.tag].filter(([, t]) => t.pale.value > .5).map(([name]) => name)`)
    const should = [...ours].filter(other => !near.has(other))
    return pale.sort().join() === should.sort().join() ? [] : [`变淡的不对：${pale}`]
  },
  windowMore: `(v, wrong, name) => {
    const page = [...document.querySelectorAll('.reunion .page .list')]
    for (const list of page) if (list.scrollWidth > list.clientWidth + 1) wrong.push(name + '的名册横着溢出')
    for (const e of document.querySelectorAll('.reunion .page li a, .reunion .place')) { const last = e.lastElementChild.getBoundingClientRect(), box = e.getBoundingClientRect(); if (last.right > box.right + 1) wrong.push(name + '：' + e.textContent.slice(0, 8) + '挤出去了') }
    const book = document.querySelector('.reunion .file').getBoundingClientRect(), word = document.querySelector('.reunion .brand').getBoundingClientRect()
    if (v.layout.mode === 'wide' && probe.hit([book.left, book.top, book.right, book.bottom], [word.left, word.top, word.right, word.bottom])) wrong.push('名册盖住了“整合运动”')
  }`,
}

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '塔露拉', back: '弑君者', box: '.reunion .page .list' }),

  async '整合运动（头像）：该是谁的脸就是谁的脸，看得清'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open, { reducedMotion: true })
    await t.enter(page)
    const seen = await page.run(`[...${t.VIEW}.tag].map(([name, tag]) => ({ name, face: Boolean(tag.face.querySelector('.ember')), foe: Boolean(tag.face.querySelector('.foe')), mark: Boolean(tag.face.querySelector('.dark')), wide: tag.face.getBoundingClientRect().width }))`)
    const faces = seen.filter(s => s.face).map(s => s.name).sort().join()
    report('有头像的正好是那五位', faces === ['塔露拉', '弑君者', '裂响', '霜星', '爱国者'].sort().join(), faces)
    report('只有霜星、爱国者是敌人头像，边框另一种', seen.filter(s => s.foe).map(s => s.name).sort().join() === ['霜星', '爱国者'].sort().join())
    report('其余十二位都是官方标志', seen.filter(s => s.mark && !s.face).length === 12)
    const width = await page.run('innerWidth')
    report('1440 宽时头像不小于 68', seen.filter(s => s.face).every(s => s.wide >= 68 * Math.min(1, width / 1440) - .5), seen.filter(s => s.face).map(s => `${s.name} ${s.wide.toFixed(0)}`).join('、'))
  },

  async '整合运动（旗）：停稳后还在风里，名条跟着布走，吹一整圈也不叠、不出窗口'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open)
    await t.enter(page)
    const look = `(() => { const v = ${t.VIEW}, at = v.layout.tags.浮士德, r = v.tag.get('浮士德').link.getBoundingClientRect(); return { still: !v.frame, air: Boolean(v.air), tip: v.blow.place[(v.blow.cols * 20 + v.blow.cols - 1) * 3 + 2], x: (r.left + r.right) / 2 - at.x, y: (r.top + r.bottom) / 2 - at.y, want: v.blow.moved(v.tag.get('浮士德').pins[0]).map(d => d * v.layout.u) } })()`
    const one = await page.run(look)
    await new Promise(done => setTimeout(done, 700))
    const two = await page.run(look)
    report('风一直在吹，但不算“还在动”', one.still && two.still && one.air && two.air && Math.abs(one.tip - two.tip) > .5, `旗梢 ${one.tip.toFixed(1)} → ${two.tip.toFixed(1)}`)
    report('名条贴着布上的那一点', [one, two].every(at => Math.hypot(at.x - at.want[0], at.y - at.want[1]) < 2.5), [one, two].map(at => `差 ${Math.hypot(at.x - at.want[0], at.y - at.want[1]).toFixed(1)}`).join('，'))
    for (const [width, height] of [[1440, 900], [1280, 720], [820, 1180]]) {
      await page.size(width, height)
      await t.enter(page)
      const { worst, wrong } = await page.run(`(() => {
        const v = ${t.VIEW}, { blow, layout } = v, wrong = new Set(); let worst = 0
        cancelAnimationFrame(v.air); const kept = [blow.phase, blow.settled]; blow.settled = 9
        for (let i = 0; i < 100; i += 1) {
          blow.phase = i / 100 * blow.loop / blow.slow + 2; blow.pose(1.8, 1)
          const boxes = v.order.map(name => { const tag = v.tag.get(name); v.feelCloth(tag); const [x, y] = tag.move; worst = Math.max(worst, Math.hypot(x, y)); const b = layout.tags[name].box; return [name, [b[0] + x, b[1] + y, b[2] + x, b[3] + y]] })
          for (const [name, b] of boxes) if (b[0] < 0 || b[1] < 0 || b[2] > innerWidth || b[3] > innerHeight) wrong.add(name + '出了窗口')
          boxes.forEach(([a, p], i) => boxes.slice(i + 1).forEach(([b, q]) => { if (Math.min(p[2], q[2]) - Math.max(p[0], q[0]) > 1 && Math.min(p[3], q[3]) - Math.max(p[1], q[1]) > 1) wrong.add(a + '和' + b + '叠了') }))
        }
        ;[blow.phase, blow.settled] = kept; v.wake(); return { worst, wrong: [...wrong] }
      })()`)
      report(`${width}×${height}：一整圈里名条最多挪 ${worst.toFixed(0)} 像素`, !wrong.length && worst < 60, wrong.join('；'))
    }
    const calm = await t.open(open, { reducedMotion: true })
    await t.enter(calm)
    const rest = await calm.run(look)
    await new Promise(done => setTimeout(done, 500))
    const later = await calm.run(look)
    report('减少动态效果：布不动', !later.air && rest.tip === later.tip)
  },

  async '整合运动（名册）：身份、下落、按国归拢，和名单一致'(open, report) {
    const t = toolsFor(org)
    const page = await t.open(open, { reducedMotion: true })
    const wrong = []
    for (const name of t.ours) {
      await t.enter(page, t.at(name, true))
      const extra = t.plan.extra[name] ?? {}
      // 关系多的先收起，国名要在全部展开以后看
      await page.run(`document.querySelector('.reunion .unfold')?.click()`)
      const now = await page.run(`({ place: [...document.querySelectorAll('.reunion .place span')].map(e => e.textContent), nations: [...document.querySelectorAll('.reunion .beyond i')].map(e => [e.textContent, !e.classList.contains('quiet')]), more: document.querySelector('.reunion .else')?.getAttribute('href') ?? null })`)
      if (now.place.join() !== [extra.role, extra.now].filter(Boolean).join()) wrong.push(`${name}的身份和下落是“${now.place}”`)
      const order = now.nations.map(([nation]) => nation)
      if (order.some((nation, i) => i && nation !== order[i - 1] && order.indexOf(nation) < i)) wrong.push(`${name}：同一国的没挨着`)
      if (now.nations.some(([nation, shown], i) => shown !== (nation !== '没写' && nation !== order[i - 1]))) wrong.push(`${name}：国名没写在每国第一行`)
      if ((now.more !== null) !== (name === '九')) wrong.push(`${name}：去龙门的入口不对`)
    }
    report('17 份名册', !wrong.length, wrong.join('；'))
  },
}
