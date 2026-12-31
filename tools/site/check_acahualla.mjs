// 阿卡胡拉界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

const EVERYONE = ['嘉维尔', '特米米', '燧石', '森蚺', '尤塔', '大祭司', '依娜姆', '鸿雪', '至简', '克罗绮·砖石', '黛柯绮·银币', '卡奇·叙光', '芬奇·画布', '耶奇·地心']
export const org = {
  id: 'acahualla',
  short: '阿卡胡拉',
  people: 14,
  ties: 26,
  hero: '嘉维尔',
  partner: '依娜姆',
  other: '嘉维尔',          // 要选依娜姆那页里没被收起的人
  first: EVERYONE,
  touch: ['至简', '嘉维尔'],
  limits: { open: .08, filed: .08, shade: .10, page: .20, hoist: .10 },
  words: { token: '头像', building: '阿卡胡拉', open: '走到旗跟前', half: '走到一半退回、退到一半又走近，最后停在旗跟前', smooth: '走近、换旗、换字、云影都没有跳' },
  probe: `{
    link: (v, name) => v.linkOf(name),
    things: v => [...[...v.face.keys()].map(name => [name, v.faceBox(name), 'fixed']), ...[...v.tribe.keys()].map(id => [v.data.sections[id].name + '这几个字', v.tribeBox(id), 'fixed']), ['标题', v.boxOf(v.brand), 'fixed']],
    filed: (v, name) => v.file === true && v.person === name && v.content === name && v.filed.value === 1 && v.page.value === 1 && v.hoist.value === 1 && v.flags[0] === v.sectionOf(name),
    covered: (v, box) => [...v.face].filter(([name, f]) => f.pale.target === 0 && probe.hit(box, v.faceBox(name), 2)).map(([name]) => name),
    why: v => document.querySelector('.org .why')?.textContent,
    // 档案没有一个框：横着算旗和单子合起来，竖着算到字和单子的底（退回按钮在它们底下）
    file: v => { const a = [...document.querySelectorAll('.org .who, .org .why')].map(probe.boxOf), b = probe.boxOf(document.querySelector('.org .scroll')); return [Math.min(...a.map(q => q[0]), b[0]), Math.min(...a.map(q => q[1]), b[1]), Math.max(...a.map(q => q[2]), b[2]), Math.max(...a.map(q => q[3]), v.layout.tall ? b[3] : 0)] },
    titled: v => probe.boxOf(document.querySelector('.org .who')),
    progress: v => ({ open: v.open.value, filed: v.filed.value, shade: v.shade.value, page: v.page.value, hoist: v.hoist.value }),
  }`,
  /** 谁变淡了；和他有关系的几处亮着，别处沉在云影里 */
  async perPerson(page, name, lines, { inside, of, plan, VIEW }) {
    const wrong = []
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    const seen = await page.run(`(() => { const v = ${VIEW}; return { pale: [...v.face].filter(([, f]) => f.pale.value === 1).map(([n]) => n), lit: v.lit.map(s => s.value), shade: v.shade.value } })()`)
    const sectionOf = person => plan.members[person] ?? Object.entries(plan.sections).find(([, s]) => s.head === person)[0]
    const lit = new Set([...near].map(sectionOf))
    if (seen.pale.sort().join() !== EVERYONE.filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的是${seen.pale}`)
    if (seen.shade !== 1 || ['gwill', 'flint', 'senran', 'inam', 'durin'].some((key, i) => seen.lit[i] !== (lit.has(key) ? 1 : 0))) wrong.push(`照着太阳的不对：${seen.lit}`)
    return wrong
  },
  /** 每条线的概括都放得下；旗上的字不出布；单子不压旗、不压按钮 */
  windowMore: `(v, wrong, name) => {
    v.show({ person: name }, { instant: true })
    for (const tie of v.tiesOf(name)) {
      v.heatUp(tie)
      const say = document.querySelector('.org .say.shown'), b = probe.boxOf(say)
      for (const other of probe.covered(v, b)) wrong.push(name + '：' + tie.a + '和' + tie.b + '的概括压住了' + other)
      if (b[0] < 0 || b[1] < 0 || b[2] > innerWidth || b[3] > innerHeight) wrong.push(name + '：' + tie.a + '和' + tie.b + '的概括出了窗口')
    }
    v.heatUp(null)
    v.show({ person: name, file: true }, { instant: true })
    const cloth = v.layout.file.cloth, list = probe.boxOf(document.querySelector('.org .scroll')), [x, y, r] = v.layout.file.face
    if (list[0] < cloth[2] + 6 && !v.layout.tall) wrong.push(name + '：单子压到旗上')
    if (x - r < cloth[0] + 4 || x + r > cloth[2] - 4 || y + r > cloth[3] - 4) wrong.push(name + '：头像出了旗')
    const words = [...document.querySelectorAll('.org .who h2, .org .post span, .org .why')].map(e => { const range = document.createRange(); range.selectNodeContents(e); const q = range.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom] })
    for (const q of words) {
      if (!v.layout.tall && (q[0] < cloth[0] + 8 || q[2] > cloth[2] - 8 || q[3] > cloth[3] - 80 * v.layout.file.k)) wrong.push(name + '：旗上的字出了布或压到花边')
      if (v.layout.tall && (q[0] < cloth[2] + 4 || q[3] > list[1])) wrong.push(name + '：旁边的字压到旗或单子')
      if (q[2] > innerWidth) wrong.push(name + '：字出了窗口')
    }
    for (const e of [probe.leave(v), probe.putBack(v)]) { const b = probe.boxOf(e); if (probe.hit(b, list, 0)) wrong.push('按钮压住了单子'); if (probe.hit(b, cloth, 2)) wrong.push('按钮压到旗上') }
  }`,
  withoutWebgl: `v => !v.forest && document.querySelector('.acahualla .still').checkVisibility() && v.root.hasAttribute('data-plain') && getComputedStyle(document.querySelector('.acahualla .banner')).backgroundImage.includes('flag-')`,
}

const { enter, still, show, VIEW, HOME } = toolsFor(org)
export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '嘉维尔', back: '森蚺' }),
  async '阿卡胡拉（特有）：首屏没有关系线，写明城已毁；旗跟着人换；停稳了瀑布还在流'(open, report) {
    const page = await toolsFor(org).open(open)
    await enter(page, HOME)
    report('首屏一条关系线都没有', await page.run(`probe.lines(${VIEW}).length === 0`))
    const note = await page.run(`${VIEW}.tribe.get('durin').element.textContent`)
    report('际崖城写着已毁、迁到地面', note.includes('已毁') && note.includes('地面'), note)
    const moving = await page.run(`(async () => { const v = ${VIEW}; if (v.frame) return 'frame'; const before = v.time; await new Promise(done => setTimeout(done, 600)); return v.time > before && !v.frame })()`)
    report('停稳以后瀑布、云、旗接着动，又不算“还在动”', moving === true, String(moving))
    const flags = []
    for (const name of EVERYONE) {
      await show(page, name, true)
      flags.push(await page.run(`(async () => { const v = ${VIEW}, key = v.sectionOf(${JSON.stringify(name)}); for (let i = 0; i < 60 && !v.forest.hung(key, v.layout.mode); i += 1) await new Promise(done => setTimeout(done, 50)); return v.flags[0] === key && v.forest.hung(key, v.layout.mode) })()`))
    }
    await still(page)
    report('14 个人的档案，挂的都是他那一族的旗', flags.every(Boolean), flags.map((ok, i) => !ok && EVERYONE[i]).filter(Boolean).join('、'))
    const calm = await toolsFor(org).open(open, { reducedMotion: true })
    await enter(calm, HOME)
    report('减少动态效果时全停着', await calm.run(`(async () => { const v = ${VIEW}, before = v.time; await new Promise(done => setTimeout(done, 400)); return v.time === before && !v.breath })()`))
    report('没有报错', !page.problems.length && !calm.problems.length, [...page.problems, ...calm.problems].join('；'))
  },
}
