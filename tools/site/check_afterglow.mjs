// 夕照区界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写夕照区是谁、画面上的东西怎么找，和它自己特有的几样。
import { sleep } from './browser.mjs'
import { otherOf, standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'afterglow',
  short: '夕照区',
  people: 9,
  ties: 13,
  hero: '黑键',
  partner: '车尔尼',
  other: '格特鲁德',          // 要在两人的单子里都先列出来，没被收进“另外几人”
  quiet: '芙蓉',
  touch: ['车尔尼', '白垩'],
  limits: { open: .08, burn: .1, night: .16, read: .28 },
  words: { token: '谱架', building: '维谢海姆', open: '烧开人物页', all: '九个人', half: '人物页烧到一半合上、合到一半又开，最后是开着的', smooth: '烧开、场灯、换字都没有跳' },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    lines: v => v.tie.filter(t => !t.button.hidden).map(t => ({ a: t.a, b: t.b, button: t.button, hit: t.hit, said: t.button.getAttribute('aria-label'), strong: t.button.classList.contains('s1') && t.strength === 1, drawn: t.there.value === 1 && t.hit.getTotalLength() > 4, hits: t.hits })),
    things: v => Object.entries(v.layout.seats).map(([name, seat]) => [name, seat.box, 'fixed']),
    filed: (v, name) => v.file === true && v.burn.value === 1 && v.read.value === 1 && v.content === name,
    progress: v => ({ open: v.open.value, burn: v.burn.value, night: v.night.value, read: Math.min(v.read.value, Math.max(0, v.burn.value * 1.1 - .5) / .6) })          /* 字看得见几成：烧得不够开时本来就看不见 */,
  }`,
  /** 谁变淡、光落在谁身上、章和头像用得对不对 */
  async perPerson(page, name, lines, { inside, of, ours, VIEW }) {
    const wrong = []
    const seen = await page.run(`(() => { const v = ${VIEW}, f = [...v.face.values()]; return { pale: f.filter(x => x.pale.value === 1).map(x => x.name), beam: f.filter(x => x.beam.style.visibility === 'visible' && +x.beam.style.opacity > .9).map(x => x.name), ring: v.tie.filter(t => t.ringing.value === 1).length, medal: f.filter(x => x.link.querySelector('.light')).map(x => x.name), face: f.filter(x => x.link.querySelector('image:not(.light)')).map(x => x.name) } })()`)
    const near = new Set([name, ...of(inside, name).map(tie => otherOf(tie, name))])
    if (seen.pale.sort().join() !== [...ours].filter(n => !near.has(n)).sort().join()) wrong.push(`变淡的是${seen.pale}`)
    if (seen.beam.join() !== name) wrong.push(`光落在${seen.beam}身上`)
    if (seen.ring !== lines.length) wrong.push(`响着 ${seen.ring} 根`)
    if (seen.face.sort().join() !== ['车尔尼', '芙蓉', '黑键'].sort().join() || seen.medal.length !== 6) wrong.push('头像和章用错了')
    return wrong
  },
  resized: `v => document.querySelector('canvas.strings').width === innerWidth * devicePixelRatio && v.paper.list.left >= v.navBox[2]`,
  /** 每种窗口：脚落在台上；人物页的字不压按钮、不出烧焦的边；最后一行看得到或滚得到 */
  windowMore: `(v, wrong, name) => {
    const b = probe.boxOf, p = v.paper, [left, right] = p.edges, h = b(document.querySelector('.org .file h2')), l = b(document.querySelector('.org .list'))
    if (h[0] < left + 30 || h[2] > right || l[0] < left + 30 || l[2] > right - 20) wrong.push(name + '的字压到焦边')
    const face = b(document.querySelector('.org .portrait')); if (probe.hit(face, h, 1) || probe.hit(face, b(document.querySelector('.org .who p')), 1) || probe.hit(face, l, 1)) wrong.push(name + '的头像压住字')
    if (face[1] < 0 || face[2] > innerWidth) wrong.push(name + '的头像出了窗口')
    const list = v.part.list, last = list.querySelector('li:last-child'); if (list.scrollHeight > list.clientHeight + 2 && !list.hasAttribute('data-more-below')) wrong.push(name + '的单子放不下又没有提示')
  }`,
}

const { VIEW, HOME, at, open: near, enter, still, show } = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '车尔尼', back: '黑键' }),

  async '夕照区（特有）：十三根弦一开始就在，点人只剩他的，回来又都在'(open, report) {
    const page = await near(open)
    await enter(page)
    const count = () => page.run(`${VIEW}.tie.filter(t => t.there.value === 1 && !t.button.hidden).length`)
    const all = await count()
    // 真的画出来了没有：每根弦中段取一小块，看画布上有没有颜色
    const drawn = () => page.run(`(() => { const v = ${VIEW}, d = v.density; return v.tie.filter(t => t.there.value === 1).filter(t => { const [p, q, z] = t.curve, x = (p[0] + 2 * q[0] + z[0]) / 4, y = (p[1] + 2 * q[1] + z[1]) / 4, a = v.pen.getImageData((x - 4) * d, (y - 4) * d, 8 * d, 8 * d).data; for (let i = 3; i < a.length; i += 4) if (a[i] > 180) return true; return false }).length })()`)
    const seen = await drawn()
    await show(page, '芙蓉'); await still(page)
    const mine = [await count(), await drawn()]
    await show(page, null); await still(page)
    report('全图 13 根、芙蓉 3 根、回来 13 根，画布上都真的有', all === 13 && seen === 13 && mine.join() === '3,3' && await count() === 13 && await drawn() === 13, `${all}/${seen}，${mine}`)
    const width = await page.run(`(() => { const v = ${VIEW}, d = v.density, across = t => { const [p, q, z] = t.curve, x = (p[0] + 2 * q[0] + z[0]) / 4, y = (p[1] + 2 * q[1] + z[1]) / 4, l = Math.hypot(z[0] - p[0], z[1] - p[1]), nx = -(z[1] - p[1]) / l, ny = (z[0] - p[0]) / l; let n = 0; for (let i = -10; i <= 10; i += .25) { const a = v.pen.getImageData((x + nx * i) * d, (y + ny * i) * d, 1, 1).data; if (a[3] > 200 && a[0] > 180) n += .25 } return n }; const list = s => v.tie.filter(t => (t.strength === 1) === s).map(across); return [Math.min(...list(true)), Math.max(...list(false))] })()`)
    report('画出来强的粗、弱的细', width[0] > width[1], width.join(' > '))
  },

  async '夕照区（特有）：标题、结局、首屏头像大小，进出十次不留东西'(open, report) {
    const page = await near(open)
    for (const [name, big, small, fate] of [['车尔尼', '车尔尼', '威廉·菲赫特·车尔尼', null], ['格特鲁德', '格特鲁德', '格特鲁德·斯特罗洛', '结局：被别格勒刺死'], ['白垩的爷爷', '白垩的爷爷', null, '结局：事后被别格勒找到带走']]) {
      await enter(page, at(name, true))
      const seen = await page.run(`(() => { const h = document.querySelector('.org .file h2'), s = h.querySelector('small'); return [h.firstChild.data, s?.textContent ?? null, document.querySelector('.org .fate')?.textContent ?? null, !s || parseFloat(getComputedStyle(s).fontSize) < parseFloat(getComputedStyle(h).fontSize) / 2] })()`)
      report(`${name}：名字在前、大，全名在后、小，结局写了没有`, seen.join('|') === [big, small, fate, true].join('|'), seen.join(' '))
    }
    const widths = []
    for (const [w, h] of [[1440, 900], [1920, 1080], [1280, 720], [820, 1180]]) { await page.size(w, h); await enter(page); widths.push(Math.round(await page.run(`Math.min(...[...${VIEW}.face.values()].filter(f => f.link.querySelector('image:not(.light)')).map(f => f.hex.getBoundingClientRect().width))`))) }
    report('首屏有头像的人，头像宽都不小于 68', Math.min(...widths) >= 68, widths.join('、'))
    await page.size(1440, 900); await page.send('Performance.enable')
    const count = async () => { await page.send('HeapProfiler.collectGarbage'); const { metrics } = await page.send('Performance.getMetrics'); return ['Nodes', 'JSEventListeners'].map(n => metrics.find(m => m.name === n).value) }
    const around = async times => { for (let i = 0; i < times; i += 1) { await page.run(`terra.orgs.open('afterglow', { person: '黑键', file: true }, true)`); await sleep(500); await page.run(`terra.orgs.close(); terra.orgs.remove()`); await sleep(120) } }
    await enter(page); await around(2); const before = await count(); await around(10); const after = await count()
    report('搭好、拆掉十次，节点和监听不涨', after[0] - before[0] < 200 && after[1] - before[1] < 20, `节点 ${before[0]} → ${after[0]}，监听 ${before[1]} → ${after[1]}`)
  },

  async '夕照区（特有）：停稳以后人、弦、字都不再动，只有炭火和浮尘；看不见的那一边不画'(open, report) {
    const page = await near(open)
    for (const address of [HOME, at('黑键'), at('黑键', true)]) {
      await enter(page, address)
      const quiet = await page.run(`(async () => { const v = ${VIEW}; let n = 0; const draw = v.drawStrings.bind(v); v.drawStrings = t => { n += 1; draw(t) }; await new Promise(d => setTimeout(d, 600)); return n === 0 && !v.frame })()`)
      report(decodeURIComponent(address), quiet)
    }
    report('舞台收起来了', await page.run(`getComputedStyle(${VIEW}.stage).visibility`) === 'hidden')
    const moving = () => page.run(`(async () => { const v = ${VIEW}, before = v.flame.drawn; await new Promise(d => setTimeout(d, 700)); return [v.flame.drawn - before, v.dust.frame !== 0] })()`)
    const reading = await moving()
    report('人物页开着：炭火在动，一秒不超过三十来遍，浮尘停了', reading[0] > 4 && reading[0] < 28 && !reading[1], reading.join())
    await page.key('Escape'); await sleep(1600); await still(page)
    report('合上以后舞台回来', await page.run(`getComputedStyle(${VIEW}.stage).visibility`) === 'visible')
    const left = await page.run(`(() => { const v = ${VIEW}; v.show({ person: '黑键', file: true }, { instant: true }); v.show({ person: '黑键' }, { instant: true }); return [...v.fire.querySelectorAll('*')].filter(e => getComputedStyle(e).visibility !== 'hidden').map(e => e.className) })()`)
    report('不演、直接合上：纸、火、版画都不留在舞台上', left.length === 0, left.join())
    const watching = await moving()
    report('舞台上：炭火停了，浮尘在动', watching[0] === 0 && watching[1], watching.join())
  },

  async '夕照区（特有）：合上比烧开慢，两边缓缓起步、缓缓停，不是最后撞上'(open, report) {
    const page = await near(open)
    await enter(page, at('黑键', true))
    // 一格一格地走，不受机器快慢影响：wide 是两边张开了几成，和 afterglow.js 里 applyFire 的算法一样
    const [seconds, steps] = await page.run(`(() => { const run = new (${VIEW}.burn.constructor)(${VIEW}.burn.there, ${VIEW}.burn.back); run.set(1).to(0); const wide = () => 1 - (1 - Math.min(1, Math.max(0, (run.value * run.there - .18) / .48))) ** 3; let n = 0, last = wide(); const steps = []; while (run.step(1 / 60) && n < 400) { n += 1; const w = wide(); steps.push(last - w); last = w } return [n / 60, steps] })()`)
    const [moving, top] = [steps.filter(s => s > 1e-4), Math.max(...steps)]
    report('整段 1.2 到 1.35 秒，两边合拢这一段不少于 .7 秒', seconds > 1.19 && seconds < 1.35 && moving.length / 60 > .7, `${seconds.toFixed(2)} 秒，合拢 ${(moving.length / 60).toFixed(2)} 秒`)
    report('起步和碰上那几下都慢，最快的在中间', moving[0] < top * .2 && moving.at(-1) < top * .2 && Math.abs(steps.indexOf(top) / steps.length - .5) < .15, `最快一格 ${(top * 100).toFixed(1)}%`)
  },
}
