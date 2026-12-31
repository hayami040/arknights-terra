// 审判庭界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写审判庭是谁、画面上的东西怎么找，和它自己特有的几样。
import { standardTests, toolsFor } from './org_checks.mjs'
import { storyTests } from './story_checks.mjs'

export const org = {
  id: 'inquisition',
  short: '审判庭',
  people: 9,
  ties: 12,
  hero: '圣徒卡门',
  partner: '斐戴拉',
  other: '瓦列里奥',
  limits: { open: .09, filed: .10, ink: .40 },
  words: { token: '灯', partner: '她', other: '他' },
  probe: `{
    link: (v, name) => v.seat.get(name).link,
    things: v => [...v.seat].flatMap(([name, s]) => [[name + '的灯', v.layout.seats[name].lamp, 'fixed'], [name + '的名字', name === v.person ? [Math.min(s.box[0], s.more[0]), s.box[1], Math.max(s.box[2], s.more[2]), s.box[3]] : s.box, 'fixed']]),
    filed: (v, name) => v.file === true && v.person === name && v.content === name && v.filed.value === 1 && v.ink.value === 1,
    file: v => { const f = v.layout.file; return [f.left, f.top, f.left + f.width, f.top + f.height] },
    progress: v => ({ open: v.open.value, filed: v.filed.value, ink: v.ink.value }),
  }`,
  /** 灯亮不亮：选中的最亮，有关系的亮着，没关系的只剩一点火 */
  async perPerson(page, name, lines, { inside, of, VIEW }) {
    const near = new Set(of(inside, name).flatMap(tie => [tie.a, tie.b]))
    const seen = await page.run(`[...${VIEW}.seat].map(([name, s]) => [name, s.light.value])`)
    return seen.filter(([who, light]) => (who === name ? light < 1.5 : near.has(who) ? light !== 1 : light > .05)).map(([who, light]) => `${who}的灯亮度不对：${light}`)
  },
  windowMore: `(v, wrong, name) => {
    for (const a of document.querySelectorAll('.org .list a')) { const b = a.querySelector('b'); if (b.scrollWidth > b.clientWidth + 1 && getComputedStyle(b).display !== 'inline') wrong.push(name + '的单子里名字放不下') ; const s = a.querySelector('span').getBoundingClientRect(), t = a.querySelector('strong').getBoundingClientRect(); if (t.right > s.left + 1 && t.bottom > s.top + 1) wrong.push(name + '的单子里名字压住概括') }
    for (const hex of document.querySelectorAll('.org .seat .hex')) if (hex.getBoundingClientRect().width < 67.9) wrong.push('首屏头像小于 68')
  }`,
  withoutWebgl: `v => v.hall === null && v.leaf === null && getComputedStyle(document.querySelector('.org .file')).visibility === 'visible' && getComputedStyle(document.querySelector('.org .hall')).backgroundImage.includes('still')`,
}

const { VIEW, HOME, at, open: openPage, enter, still } = toolsFor(org)

export const tests = {
  ...standardTests(org),
  ...storyTests(org, { long: '艾丽妮', back: '圣徒卡门' }),
  async '审判庭（特有）：谁在楼梯上、谁吊着、谁在地上，灯真的能单独亮灭'(open, report) {
    const page = await openPage(open)
    await enter(page)
    const where = await page.run(`Object.fromEntries(Object.entries(${VIEW}.layout.seats).map(([name, s]) => [name, s.kind]))`)
    const plan = await page.run(`${VIEW}.data.people.map(p => [p.name, p.section, Boolean(p.dead)])`)
    const wrong = plan.filter(([name, section, dead]) => where[name] !== (dead ? 'floor' : ['saint', 'grand', 'judge'].includes(section) ? 'stair' : 'chain'))
    report('已故的在地上，三级里的在楼梯上，其余吊着', !wrong.length, wrong.join('；'))
    report('已故的写明“已故”，瓦列里奥写“曾经的圣徒”', await page.run(`[...${VIEW}.seat].every(([name, s]) => s.tag.querySelector('i').textContent.startsWith('已故') === Boolean(${VIEW}.people.get(name).dead)) && ${VIEW}.seat.get('瓦列里奥').tag.textContent.includes('曾经的圣徒')`))
    // 从画出来的像素上量：点了卡门以后，德鲁莎灯旁边的墙要暗下去，达里奥的要亮起来
    const wall = () => page.run(`(() => { const v = ${VIEW}; v.apply(); const gl = v.hall.gl, k = v.canvas.width / innerWidth, one = new Uint8Array(4), at = name => { const s = v.layout.seats[name]; gl.readPixels(Math.round((s.x - 40) * k), Math.round(v.canvas.height - (s.y - 30) * k), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, one); return one[0] + one[1] + one[2] }; return [at('德鲁莎'), at('达里奥')] })()`)
    await page.until(`${VIEW}.hall.loaded`)
    const before = await wall()
    await page.run(`${VIEW}.show({ person: '圣徒卡门' })`)
    await still(page)
    const after = await wall()
    report('没关系的那盏灭了，墙跟着黑；已故但有关系的烧亮，墙跟着亮', after[0] < before[0] * .6 && after[1] > before[1] * 1.3, `德鲁莎 ${before[0]}→${after[0]}，达里奥 ${before[1]}→${after[1]}`)
  },
  async '审判庭（特有）：停稳以后火光、雾还在动，减少动态时不动'(open, report) {
    // 从画出来的像素上量：隔半秒看两次灯旁边的墙和提到跟前那盏的火苗，变没变
    const wall = `(() => { const v = ${VIEW}; v.shine(); const { gl, canvas } = v.hall, k = canvas.width / innerWidth, s = v.layout.seats.流明, p = new Uint8Array(40 * 40 * 4); gl.readPixels(Math.round((s.x - 60) * k), Math.round(canvas.height - (s.y + 20) * k), 40, 40, gl.RGBA, gl.UNSIGNED_BYTE, p); return p.reduce((a, b) => a + b, 0) })()`
    const flame = `(() => { const v = ${VIEW}; v.shine(true); const { gl, canvas } = v.lamp, w = Math.round(canvas.width * .3), h = Math.round(canvas.height * .2), p = new Uint8Array(w * h * 4); gl.readPixels(Math.round(canvas.width * .35), Math.round(canvas.height * .24), w, h, gl.RGBA, gl.UNSIGNED_BYTE, p); return p.reduce((a, b, i) => (a * 31 + b * (i % 97 + 1)) % 1000003, 0) })()`
    for (const reducedMotion of [false, true]) {
      const page = await openPage(open, { reducedMotion })
      const moved = async source => { const seen = []; for (let i = 0; i < 3; i += 1) { seen.push(await page.run(source)); await new Promise(done => setTimeout(done, 450)) } return new Set(seen).size > 1 }
      await enter(page)
      await page.until(`${VIEW}.hall.loaded`)
      const hall = await moved(wall)
      await enter(page, at('艾丽妮', true))
      await page.until(`${VIEW}.lamp.textures`)
      const lamp = await moved(flame)
      const quiet = await page.run(`${VIEW}.living === 0`)
      report(reducedMotion ? '减少动态：墙上的光、跟前的火苗都不动' : '墙上的光、跟前的火苗都在动', reducedMotion ? !hall && !lamp && quiet : hall && lamp && !quiet, `墙${hall ? '动' : '不动'}，火苗${lamp ? '动' : '不动'}`)
    }
  },
  async '审判庭（特有）：经卷上是真的字，合上以后灯挂回现在这个人'(open, report) {
    const page = await openPage(open)
    await enter(page, at('艾丽妮', true))
    report('纸停稳以后翻页的画布收起来，读得到的是网页上的字', await page.run(`getComputedStyle(document.querySelector('.org .leaves')).visibility === 'hidden' && document.querySelector('.org .file').innerText.includes('从废墟里救出她的老师')`))
    await page.run(`probe.rows(${VIEW}).find(r => r.name === '流明').link.click()`)
    await page.until(`probe.filed(${VIEW}, '流明')`)
    report('流明的档案上两个名字都在', await page.run(`(t => t.includes('流明') && t.includes('乔迪·方塔纳罗萨'))(document.querySelector('.org .who').innerText)`))
    await page.run(`probe.putBack(${VIEW}).click()`)
    await page.until(`${VIEW}.filed.value > .02 && ${VIEW}.filed.value < .2`)
    report('灯往流明那里回', await page.run(`(() => { const v = ${VIEW}, r = document.querySelector('.org .held img').getBoundingClientRect(), s = v.layout.seats.流明; return Math.hypot(r.x + r.width / 2 - s.x, r.y + r.height / 2 - s.y) < 260 })()`))
    await still(page)
    report('合上以后看的是流明', await page.run('location.search') === at('流明'))
    void HOME
  },
}
