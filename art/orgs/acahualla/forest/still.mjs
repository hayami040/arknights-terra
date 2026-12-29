// 静帧：底图上叠头像、名字、部族名、关系线，和网页里将来的样子一样。用法：
//   node art/orgs/acahualla/forest/still.mjs 底图 输出.png                 首屏
//   node art/orgs/acahualla/forest/still.mjs 底图 输出.png 至简 [森蚺]      点了至简；再写一个名字，就是指着他俩那条线，出那句话
import { readFileSync, writeFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { closeBrowser, openPage } from '../../../../tools/site/browser.mjs'
import { EMBLEMS } from '../../../../site/orgs/acahualla/emblems.js'
const here = new URL('./', import.meta.url), site = new URL('../../../../site/', import.meta.url), json = f => JSON.parse(readFileSync(f)), [,, back, out, who, other] = process.argv
const { seats, names } = json(new URL('seats.json', here)), data = json(new URL('data/orgs/acahualla.json', site)), people = Object.fromEntries(data.people.map(p => [p.name, p]))
const mine = data.ties.filter(t => t.a === who || t.b === who), near = new Set(who ? [who, ...mine.flatMap(t => [t.a, t.b])] : Object.keys(seats)), uri = f => `data:image/webp;base64,${readFileSync(f).toString('base64')}`
const R = 36, H = 'M50 0 100 28.8V86.2L50 115 0 86.2V28.8Z', INK = { senran: { body: '#f2c500', head: '#a9a494' }, inam: { squares: '#f6f6f4', gold: '#f2a31f', holes: '#23252a' } }, BLANK = { senran: '#16120a', inam: '#23252a', durin: '#1c2c7c' }
const mark = k => { if (k === 'durin') { let s = ''; for (let r = 0; r < 5; r++) for (let c = -1; c < 5; c++) { const x = c * 26 + (r % 2 ? 13 : 0) - 3, y = r * 23 + 1; s += `<path d="M${x} ${y + 20}L${x + 12} ${y}L${x + 24} ${y + 20}Z" fill="#ffd21f"/>` } return s }
  const e = EMBLEMS[k], w = 74, q = w / e.size[0]; return `<g transform="translate(${50 - w / 2} ${57.5 - e.size[1] * q / 2}) scale(${q})">${e.parts.map(p => `<path d="${p.d}" fill="${INK[k][p.role]}" fill-rule="evenodd"/>`).join('')}</g>` }
const face = (n, i) => { const p = people[n], [x, y] = seats[n], s = R / 57.5, me = n === who
  return `<div class="man ${near.has(n) ? '' : 'off'} ${me ? 'me' : ''}" style="left:${x}px;top:${y}px"><svg viewBox="-6 -6 112 127" width="${112 * s}" height="${127 * s}"><clipPath id="c${i}"><path d="${H}"/></clipPath><path d="${H}" fill="#0a1a16"/><g clip-path="url(#c${i})"><rect width="100" height="115" fill="${p.face ? '#28302c' : BLANK[p.section]}"/>${p.face ? `<image href="${uri(new URL(`orgs/acahualla/people/${n}.webp`, site))}" x="-4" y="3.5" width="108" height="108"/>` : mark(p.section)}</g><path d="${H}" fill="none" stroke="${me ? '#e0261a' : '#a9608c'}" stroke-width="${me ? 9 : 5}" stroke-linejoin="round"/></svg><p><b>${n}</b>${me ? '<span class="go">档案 ›</span>' : p.role ? `<span>${p.role}</span>` : ''}</p></div>` }
const page = await openPage({ width: 1440, height: 900, density: 2 }), lit = new Set([...near].map(n => people[n].section))
const file = new URL(`../../../../out/orgs/acahualla/forest/still_${process.pid}.html`, import.meta.url)
writeFileSync(file, `<!doctype html><html lang="zh"><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}body{width:1440px;height:900px;overflow:hidden;font:400 14px/1.5 "PingFang SC",sans-serif;-webkit-font-smoothing:antialiased;color:#fff;position:relative;background:url("${pathToFileURL(resolve(back))}") 0 0/1440px 900px;--soft:0 0 2px rgba(4,22,20,.95),0 1px 5px rgba(4,22,20,.85),0 0 16px rgba(4,22,20,.6)}
.man{position:absolute}.man svg{position:absolute;transform:translate(-50%,-50%);display:block;filter:drop-shadow(0 3px 6px rgba(4,20,18,.55))}.man p{position:absolute;top:${R * 1.0 + 6}px;transform:translateX(-50%);text-align:center;text-shadow:var(--soft)}.man b{display:block;font-size:15px;line-height:19px;font-weight:600;white-space:nowrap}.man span{display:block;font-size:12px;line-height:16px;white-space:nowrap;color:#eef6ee}.man .go{color:#fff;font-weight:600}
.off{opacity:.42}.off svg{filter:saturate(.35) brightness(.7)}
h2{position:absolute;transform:translateX(-50%);font-size:16px;line-height:20px;font-weight:700;white-space:nowrap;text-shadow:var(--soft);letter-spacing:.04em;text-align:center}h2 span{display:block;font-size:12px;line-height:17px;font-weight:400;text-align:center;letter-spacing:0}
h1{position:absolute;left:44px;top:34px;font-size:34px;font-weight:700;line-height:1.1;text-shadow:0 1px 3px rgba(8,36,80,.5),0 2px 18px rgba(8,36,80,.5)}
.leave{position:absolute;left:36px;top:860px;font-size:14px;line-height:24px;text-shadow:var(--soft)}canvas{position:absolute;inset:0;width:1440px;height:900px}
.say{position:absolute;transform:translate(-50%,-50%);padding:7px 14px;background:#f6f3e6;color:#1a211c;font-size:14px;line-height:22px;box-shadow:0 6px 20px rgba(0,16,14,.45);white-space:nowrap}
</style><h1>阿卡胡拉</h1>${names.map(q => `<h2 style="left:${q.at[0]}px;top:${q.at[1]}px;${who && !lit.has(q.id) ? 'opacity:.4' : ''}">${q.name}${q.note ? `<span>${q.note}</span>` : ''}</h2>`).join('')}<canvas width="2880" height="1800"></canvas>${Object.keys(seats).map(face).join('')}<div class="leave">‹ 回到萨尔贡</div>
<script>const seats=${JSON.stringify(seats)},names=${JSON.stringify(names)},who=${JSON.stringify(who ?? null)},other=${JSON.stringify(other ?? null)},ties=${JSON.stringify(who ? mine : [])},R=${R}</script><script>${readFileSync(new URL('brush.js', here), 'utf8').replace(/^export /gm, '')}
if(who){const g=document.querySelector('canvas').getContext('2d');g.scale(2,2);stroke(g,{seats,names,who,other,ties,R,document})}window.ready=1</script></html>`)
await page.send('Page.navigate', { url: file.href }); await new Promise(d => setTimeout(d, 1100)); await page.shot(resolve(out)); await new Promise(d => setTimeout(d, 250)); await page.shot(resolve(out)); if (page.problems.length) console.log(page.problems.join('\n')); await page.close(); await closeBrowser(); console.log('好了', out)
