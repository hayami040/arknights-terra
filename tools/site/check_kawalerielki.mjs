// 大骑士领界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'kawalerielki',
  short: '大骑士领',
  people: 26,
  ties: 71,
  hero: '临光',
  partner: '焰尾',
  other: '灰毫',
  quiet: '野鬃',
  touch: ['玛恩纳', '临光'],
  roads: [['临光', '闪灵'], ['临光', '流星'], ['临光', '塔露拉']],
  first: ['玛恩纳', '临光', '瑕光', '鞭刃', '马克维茨', '焰尾', '灰毫', '远牙', '野鬃', '正义骑士号', '白金', '罗伊', '莫妮克', '砾', '罗素'],
  limits: { open: .08, filed: .12, dim: .12 },
  words: { token: '头像', building: '大骑士领', open: '镜头推到吊屏跟前', half: '推到一半收起、收到一半又推近，最后停在吊屏跟前' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.core.getTotalLength() > 4, hits: t.hits })),
    things: v => [...v.face].filter(([, f]) => f.show.target).map(([name, f]) => [name, v.faceBox(name), f.resident ? 'fixed' : 'extra']),
    filed: (v, name) => v.file && v.person === name && v.filed.value === 1 && v.pages.length === 1 && v.pages[0].person === name,
    name: v => v.page.side.querySelector('h2'),
    why: v => v.page.side.querySelector('p').textContent,
    list: v => v.page.list,
    rows: v => [...v.page.list.querySelectorAll('.row')].map(a => ({ link: a, name: probe.whole(v, a), summary: a.querySelector('span').textContent, strong: a.classList.contains('strong'), nation: a.closest('.beyond') ? a.querySelector('i').textContent : null })),
    whole: (v, a) => { const said = a.querySelector('b').textContent; return a.closest('.beyond') ? said : [...v.people.keys()].find(n => n === said || n.startsWith(said + '·')) },
    file: v => { const f = v.layout.file; return [f.left, f.top, f.left + f.width, f.top + f.height] },
    progress: v => ({ open: v?.open.value ?? 0, filed: v?.filed.value ?? 0, dim: v?.dim.value ?? 0 }),
  }`,
  /** 露出来的人、变淡的人、灭掉的大屏；追光照着的正好是他和他有关的人；吊屏上播的是他 */
  async perPerson(page, name, lines, { inside, of, VIEW, plan }) {
    const seen = await page.run(`(() => { const v = ${VIEW}; return { here: [...v.face].filter(([, f]) => !f.link.hidden).map(([n]) => n), pale: [...v.face].filter(([, f]) => f.pale.value === 1 && !f.link.hidden).map(([n]) => n), far: [...v.team].filter(([, t]) => t.far.value === 1).map(([k]) => k), lamp: [...v.face].filter(([, f]) => f.lamp.value > 0).map(([n]) => n), card: v.card, aim: Math.hypot(...v.aim.map((s, i) => s.value - v.layout.design.seats[v.person][i])) } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const house = who => plan.members[who] ?? Object.entries(plan.sections).find(([, s]) => s.head === who)[0]
    const lit = new Set([...near].map(house))
    const same = (a, b) => [...a].sort().join() === [...b].sort().join()
    const wrong = []
    if (!same(seen.here, new Set([...near, ...org.first]))) wrong.push(`在场的是${seen.here}`)
    if (!same(seen.pale, org.first.filter(n => !near.has(n)))) wrong.push(`变淡的是${seen.pale}`)
    if (!same(seen.far, Object.keys(plan.sections).filter(k => !lit.has(k)))) wrong.push(`灭掉的是${seen.far}`)
    if (!same(seen.lamp, near)) wrong.push(`追光照着${seen.lamp}`)
    if (seen.card !== name) wrong.push(`吊屏上是${seen.card}`)
    if (seen.aim > 14) wrong.push(`追光偏了 ${seen.aim.toFixed(0)}`)
    return wrong
  },
  resized: `v => v.canvas.width > 0 && v.hall.loaded && Math.abs(document.querySelector('.org .file').getBoundingClientRect().left - v.layout.file.left) < 1`,
}

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '临光', back: '玛恩纳' }),
  async '大骑士领（线和字）：六种窗口，每人点一遍，线不压任何名字，露出来的够长'(open, report) {
    const { enter, HOME, VIEW } = toolsFor(org)
    const page = await toolsFor(org).open(open, { reducedMotion: true })
    await enter(page, HOME)
    const wrong = []
    const shortest = []
    for (const [width, height] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180], [2560, 1440], [1024, 768]]) {
      const found = await page.run(`(() => { const v = ${VIEW}, real = v.size, out = { bad: [], least: 1e9 }; v.resize(${width}, ${height}, 1)
        for (const name of v.people.keys()) for (const { tie, other, shape: s } of v.pathsOf(name)) {
          const at = t => { const u = 1 - t, [a, q, z] = s.curve; return [u * u * a[0] + 2 * u * t * q[0] + t * t * z[0], u * u * a[1] + 2 * u * t * q[1] + t * t * z[1]] }
          let long = 0; for (let i = 0; i < 40; i += 1) { const [a, z] = [i, i + 1].map(k => at(s.from + (s.to - s.from) * k / 40)); long += Math.hypot(a[0] - z[0], a[1] - z[1]) / v.layout.u }
          out.least = Math.min(out.least, long)
          if (s.pressed.length) out.bad.push(name + '→' + other + '压' + s.pressed)
          if (long < (tie.strength === 1 ? 34 : 28)) out.bad.push(name + '→' + other + '只露' + long.toFixed(0))
        }
        v.resize(...real, devicePixelRatio); return out })()`)
      wrong.push(...found.bad.map(what => `${width}×${height} ${what}`))
      shortest.push(`${width}×${height} 最短 ${found.least.toFixed(0)}`)
    }
    report('142 条次都不压字，粗细看得出', !wrong.length, wrong.length ? wrong.slice(0, 8).join('；') : shortest.join('，'))
  },
  async '大骑士领（赛馆）：灯、屏、追光真的画在屏幕上，停稳以后还在动，推近看字时停下'(open, report) {
    const { enter, HOME, at, VIEW, still } = toolsFor(org)
    const page = await toolsFor(org).open(open)
    await enter(page, HOME)
    // 从画布上取一小块的平均亮度；画布不留底，先画一帧再马上读
    const look = (x, y, w, h) => page.run(`(() => { const v = ${VIEW}, c = v.canvas, k = c.width / innerWidth, g = new OffscreenCanvas(24, 24).getContext('2d'); v.applyHall(); g.drawImage(c, ${x} * k, ${y} * k, ${w} * k, ${h} * k, 0, 0, 24, 24); const d = g.getImageData(0, 0, 24, 24).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11; return s / 576 })()`)
    const seat = await page.run(`${VIEW}.layout.seats['临光']`)
    const [beside, field, board] = [[seat[0] + 46, seat[1] - 26, 40, 44], [560, 560, 320, 160], [640, 165, 160, 110]]
    const bright = [await look(...beside), await look(...field), await look(...board)]
    await page.run(`${VIEW}.show({ person: '临光' })`); await still(page)
    const dark = [await look(...beside), await look(...field), await look(...board)]
    report('点了临光：场地暗下去，她旁边的看台反而亮起来，吊屏一直亮着', dark[1] < bright[1] * .45 && dark[0] > bright[0] * 1.15 && dark[2] > 40, `她旁边 ${bright[0].toFixed(0)} → ${dark[0].toFixed(0)}，场地 ${bright[1].toFixed(0)} → ${dark[1].toFixed(0)}，吊屏 ${bright[2].toFixed(0)} → ${dark[2].toFixed(0)}`)
    await page.run(`${VIEW}.show({})`); await still(page)
    const moves = `(async () => { const v = ${VIEW}, from = v.time; await new Promise(done => setTimeout(done, 700)); return v.time - from })()`
    report('停稳以后观众、灯带还在动', await page.run(moves) > .3)
    await page.run(`${VIEW}.show({ person: '临光', file: true })`); await still(page); await page.run('new Promise(done => setTimeout(done, 200))')
    report('推到吊屏跟前看字的时候停下，不费电', await page.run(moves) === 0)
    report('页面没有报错', !page.problems.length, page.problems.join('；'))
  },
}
