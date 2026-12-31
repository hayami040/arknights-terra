// 金石会界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'kinseki',
  short: '金石会',
  people: 15,
  ties: 28,
  hero: '星熊',
  partner: '遥',
  other: '吉星',
  quiet: '铁斋',
  touch: ['三船光平', '星熊'],
  roads: [['遥', '调香师'], ['吉星', '休谟斯'], ['松桐', '宫司']],
  // near 是档案电视迎面走到几成，看得见的就是它；每台的明暗、换台的雪花本来就是一闪一闪的，不查跳没跳
  limits: { open: .08, near: .2 },
  words: { token: '电视', open: '换到他的台', smooth: '档案电视过来、回去都没有跳', half: '档案电视迎面过来到一半放回、放到一半又打开，最后是打开的' },
  probe: `{
    link: (v, name) => v.tv.get(name).link,
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1'), drawn: t.core.getTotalLength() > 4 && parseFloat(getComputedStyle(t.core).strokeWidth) > (t.strength === 1 ? 4 : 1), hits: t.hits })),
    things: v => [...[...v.tv.keys()].map(name => [name, v.boxOf(name), 'fixed']), ['金石会三个字', probe.boxOf(v.brand), 'fixed'], ['御机两个字', probe.boxOf(v.second), 'fixed']],
    filed: (v, name) => v.file && v.content === name && v.filed.value === 1 && v.veil.value === 0,
    progress: v => ({ open: v.open.value, near: v.filed.value ? v.there : 0 }),
  }`,
  /** 没关系的关掉，有关系的亮着；线的两头正好在两台的机壳边上 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const lit = await page.run(`[...${VIEW}.tv].filter(([, s]) => s.lit.value === 1).map(([n]) => n)`)
    if (lit.sort().join() !== [...ours].filter(n => near.has(n)).sort().join()) wrong.push(`亮着的是${lit}`)
    const loose = await page.run(`(() => { const v = ${VIEW}, away = ([x, y], [l, t, r, b]) => { const dx = Math.max(l - x, 0, x - r), dy = Math.max(t - y, 0, y - b); return dx || dy ? Math.hypot(dx, dy) : Math.min(x - l, r - x, y - t, b - y) }
      return v.tie.filter(t => !t.button.hidden).filter(t => { const n = t.core.getTotalLength(), ends = [t.core.getPointAtLength(0), t.core.getPointAtLength(n)].map(p => [p.x, p.y]); return away(ends[0], v.boxOf(t.a)) > 5 || away(ends[1], v.boxOf(t.b)) > 5 }).map(t => t.a + '和' + t.b) })()`)
    if (loose.length) wrong.push(`没接到机壳上：${loose}`)
    return wrong
  },
  windowMore: `(v, wrong, name) => { const list = v.list.getBoundingClientRect(), page = v.page.getBoundingClientRect(); if (v.list.scrollWidth > v.list.clientWidth + 1) wrong.push(name + '的单子横着超出'); if (list.height < 240) wrong.push(name + '的单子只剩 ' + Math.round(list.height) + ' 高'); for (const e of v.inner.querySelectorAll('.words, .words > *, .portrait')) { const r = e.getBoundingClientRect(); if (r.bottom > page.bottom - 8 || r.right > page.right) wrong.push(name + '的左栏出了屏幕'); if (r.right > list.left + 1 && r.bottom > list.top + 1 && r.left < list.right && r.top < list.bottom) wrong.push(name + '的左栏压住单子') } }`,
  resized: `v => Math.abs(document.querySelector('.org .file').getBoundingClientRect().left - v.slot[0]) < 1 && document.querySelector('canvas.wall').width === Math.round(innerWidth * Math.min(2, devicePixelRatio))`,
  withoutWebgl: `v => v.wall === null && getComputedStyle(document.querySelector('.org .file')).visibility === 'visible'`,
}

const t = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '星熊', back: '遥' }),
  async '金石会（特有）：没有头像的一律雪花，雪花停稳了还走、要求少动时不走，两间不混'(open, report) {
    const page = await t.open(open)
    await t.enter(page)
    const seen = await page.run(`(() => { const v = ${t.VIEW}; return { snow: [...v.tv].filter(([, s]) => !s.tint).map(([n]) => n), blank: v.data.people.filter(p => !p.face).map(p => p.name), words: v.data.people.filter(p => !p.face && v.tv.get(p.name).glass.querySelector('.word path')).length } })()`)
    report('十一位没有头像的人是雪花，名字写在屏幕上', seen.snow.length === 11 && seen.snow.join() === seen.blank.join() && seen.words === 11, seen.snow.join('、'))
    const wall = await page.run(`(() => { const v = ${t.VIEW}, bay = v.place.bays, box = n => v.place.sets[n].box; return v.data.people.filter(p => { const b = box(p.name), [i, j] = p.section === 'kai' ? [bay[0], bay[1]] : [bay[1], bay[0]]; return v.mode === 'wide' ? b[0] < i.x0 || b[2] > i.x1 : b[3] > i.floor + 1 || b[1] < i.top }).map(p => p.name) })()`)
    report('金石会八位都在柱子左边，御机七位都在右边', !wall.length, wall.join('、'))
    const moves = () => page.run(`new Promise(done => { const v = ${t.VIEW}, from = v.snowTime; setTimeout(() => done(v.snowTime - from), 700) })`)
    const going = await moves()
    await t.enter(page, t.at('铁斋', true))
    const filed = await moves()
    const calm = await t.open(open, { reducedMotion: true })
    await t.enter(calm)
    const still = await calm.run(`new Promise(done => { const v = ${t.VIEW}, from = v.snowTime; setTimeout(() => done(v.snowTime - from), 700) })`)
    report('雪花在走，不算没停稳；打开档案、要求少动时不走', going > .2 && filed === 0 && still === 0, `${going}、${filed}、${still}`)
  },
}
