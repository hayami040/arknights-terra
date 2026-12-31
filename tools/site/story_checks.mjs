// 人物档案的介绍：各家共用的自测。在 check_<代号>.mjs 里写
//   import { storyTests } from './story_checks.mjs'
//   export const tests = { ...standardTests(org), ...storyTests(org, { long: '介绍最长、关系超过 6 条的人', back: '另一个关系超过 6 条、里面有自己人的人' }) }
// box 是装介绍、会滚动的那个盒子，不写就是 .org .list。规矩照 docs/人物档案/做法.md：关系不超过 6 条全列，超过的先列最要紧的，最多 6 条，一条最要紧的都没有就列 3 条
import { readFileSync } from 'node:fs'
import { sleep } from './browser.mjs'
import { toolsFor } from './org_checks.mjs'

export function storyTests(org, { long, back, box = '.org .list' }) {
  const bios = JSON.parse(readFileSync(new URL(`../../research/people/${org.id}.json`, import.meta.url)))
  const facts = JSON.parse(readFileSync(new URL(`../../site/data/orgs/${org.id}.json`, import.meta.url)))
  return {
    [`${org.short}（介绍）：每个人都有介绍，和原稿一字不差；关系多的先收起，点开一个不少`]: async (open, report) => {
      const t = toolsFor(org)
      const { at, enter, inside, of, outside, VIEW } = t
      const names = facts.people.map(p => p.name)
      report(`${org.people} 个人都写了介绍和依据`, names.length === org.people && names.every(name => bios[name]?.bio.length && bios[name].basis.length), names.filter(name => !bios[name]).join('、'))
      const queue = [...names]
      const wrong = []
      await Promise.all([0, 1, 2].map(async () => {
        const page = await t.open(open)
        while (queue.length) {
          const name = queue.shift(), bio = bios[name]
          if (!bio) continue
          await enter(page, at(name, true))
          const seen = await page.run(`(() => { const s = document.querySelector('.org .file'), text = q => [...s.querySelectorAll(q)].map(e => e.textContent), rows = [...s.querySelectorAll('.list li')], l = document.querySelector('${box}')
            const before = { story: text('.story > *'), facts: text('.basics dt, .basics dd'), shown: rows.filter(r => !r.hidden).length, strong: rows.filter(r => !r.hidden).every(r => r.querySelector('.strong')), said: s.querySelector('.unfold span')?.textContent ?? '', wide: l.scrollWidth > l.clientWidth + 1, torn: [...s.querySelectorAll('.unfold image')].filter(i => { const cut = i.closest('[clip-path]'); return cut && !i.closest('svg').querySelector(cut.getAttribute('clip-path').slice(4, -1)) }).length }
            s.querySelector('.unfold')?.click()
            return { ...before, all: rows.filter(r => !r.hidden).length, left: Boolean(s.querySelector('.unfold')) } })()`)
          const total = of(inside, name).length + of(outside, name).length
          const strong = [...of(inside, name), ...of(outside, name)].filter(tie => tie.strength === 1).length
          const shown = total <= 6 ? total : Math.min(6, strong) || 3
          const say = what => wrong.push(`${name}：${what}`)
          if (seen.story.join('|') !== [...bio.bio.flat(), ...(bio.quote ? [`“${bio.quote}”`] : [])].join('|')) say('介绍和原稿不一样')
          if (seen.facts.join('|') !== (bio.facts ?? []).flat().join('|')) say('基础档案和原稿不一样')
          if (seen.shown !== shown || (total > 6 && strong && !seen.strong)) say(`先列了 ${seen.shown} 条，应 ${shown}`)
          if (seen.said !== (total > shown ? `另外\u202F${total - shown}\u202F人` : '')) say(`写着“${seen.said}”`)
          if (seen.all !== total || seen.left) say(`点开后 ${seen.all} 条，应 ${total}`)
          if (seen.wide) say('单子横着超出')
          if (seen.torn) say(`收起的头像里 ${seen.torn} 个没有自己的裁切形状`)
        }
        await page.close?.()
      }))
      report('介绍、基础档案、先列哪几条、点开后几条，都对', !wrong.length, wrong.join('；'))
      const page = await t.open(open)
      await enter(page, at(long, true))
      await page.run(`(() => { const l = document.querySelector('${box}'); l.scrollTop = 500 })()`)
      await page.size(1300, 860); await sleep(300)
      report('读到一半改窗口大小，还停在那一段附近', await page.run(`document.querySelector('${box}').scrollTop > 300`))
      await page.run(`document.querySelector('.org .unfold').click()`); await page.size(1440, 900); await sleep(300)
      report('展开以后改窗口大小，还是展开的', await page.run(`!document.querySelector('.org .unfold') && [...document.querySelectorAll('.org .list li')].every(r => !r.hidden)`))
      await enter(page, at(back, true))
      await page.run(`(() => { document.querySelector('.org .unfold').click(); const l = document.querySelector('${box}'); l.scrollTop = 600; return new Promise(done => setTimeout(() => { document.querySelector('.org .list li:not([hidden]) a[href*="f=1"]').click(); done(1) }, 200)) })()`)
      const moved = await page.until(`${VIEW}.person !== ${JSON.stringify(back)} && probe.filed(${VIEW}, ${VIEW}.person)`).then(() => true, () => false)
      const top = await page.run(`document.querySelector('${box}').scrollTop`)
      await page.run('history.back()')
      await page.until(`probe.filed(${VIEW}, ${JSON.stringify(back)})`)
      report('点去别人的档案从头看，后退回来还在刚才读到的地方、还是展开的', moved && top === 0 && await page.run(`Math.abs(document.querySelector('${box}').scrollTop - 600) < 3 && !document.querySelector('.org .unfold')`))
      await enter(page, at(long, true))
      const reach = await page.run(`(() => { document.querySelector('${box}').focus(); return document.activeElement === document.querySelector('${box}') })()`)
      const from = await page.run(`(document.querySelector('${box}').scrollTop = 0)`)
      await page.key('PageDown'); await sleep(500)
      report('介绍能用键盘往下翻', reach && from === 0 && await page.run(`document.querySelector('${box}').scrollTop > 100`))
    },
  }
}
