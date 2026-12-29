// 把牌、标题、地上的字叠到 still.py 出的底上，截成静帧。字和头像都用网页里现成的，样子就是以后网页里的样子。
// 用法：node art/orgs/dossoles/whitecity/still.mjs <底所在的文件夹> <首屏|人名…>
import { readFileSync, writeFileSync } from 'node:fs'
import { closeBrowser, openPage, sleep } from '../../../../tools/site/browser.mjs'
import { ANCHOR, WORD } from '../../../../site/orgs/dossoles/marks.js'
const SITE = new URL('../../../../site/', import.meta.url), [dir, ...names] = process.argv.slice(2), people = Object.fromEntries(JSON.parse(readFileSync(new URL('data/orgs/dossoles.json', SITE))).people.map(p => [p.name, p]))
const b64 = (f, t) => `data:image/${t};base64,${readFileSync(f).toString('base64')}`
const hexagon = r => [0, 1, 2, 3, 4, 5].map(i => [Math.sin(i * Math.PI / 3) * r, -Math.cos(i * Math.PI / 3) * r].map(v => v.toFixed(2)).join(',')).join(' ')
const anchor = (r, fill) => { const [x, y, w, h] = ANCHOR.viewBox, k = r * 1.30 / Math.max(w, h); return `<g transform="scale(${k}) translate(${-(x + w / 2)} ${-(y + h / 2)})"><path d="${ANCHOR.d}" fill="${fill}" fill-rule="evenodd"/></g>` }
/** 牌：名牌、棋盘边、头像、伸到落点的尖角。没关系的人整枚变成白模的样子 */
function pin(name, { at, lean, r, w, grow }, state) {
  const TAG = 34, cx = at[0] + lean[0], bottom = at[1] + lean[1], more = state === 'chosen' ? 62 : 0, left = cx - w / 2 - (grow < 0 ? more : 0), wide = w + more, top = bottom - TAG
  const [ink, word, check] = { chosen: ['#d3121b', '#fff', '#fff'], live: ['#0b0b0b', '#ffd004', '#ffd004'], rest: ['#efebe2', '#6b6457', '#d3cdbf'] }[state], rest = state === 'rest'
  const root = Math.max(left + 14, Math.min(left + wide - 14, at[0] + (cx - at[0]) * .55)), side = lean[1] > -20 && Math.abs(lean[0]) > 60
  const tail = side ? `M${lean[0] < 0 ? left + wide - 1 : left + 1} ${top + 8}V${top + 25}L${at[0]} ${at[1]}Z` : `M${root - 8} ${bottom - 1}H${root + 8}L${at[0]} ${at[1]}Z`
  const cells = Array.from({ length: Math.round(wide / 8) }, (_, i) => i).map(i => `<rect x="${left + i * 8}" y="${bottom - 8 + (i % 2) * 4}" width="${Math.min(8, wide - i * 8)}" height="4" fill="${check}"/>`).join(''), id = `c${[...name].map(c => c.charCodeAt(0)).join('')}`
  const face = people[name].face ? `<clipPath id="${id}"><polygon points="${hexagon(r - 2)}"/></clipPath><polygon points="${hexagon(r - 1)}" fill="${rest ? '#dcd7cb' : '#22c4de'}"/><image href="${b64(new URL(`orgs/dossoles/people/${name}.webp`, SITE), 'webp')}" x="${-r}" y="${-r}" width="${2 * r}" height="${2 * r}" clip-path="url(#${id})" ${rest ? 'style="filter:grayscale(1) contrast(.62) brightness(1.28)"' : ''}/>` : `<polygon points="${hexagon(r - 1)}" fill="${rest ? '#efebe2' : '#0b0b0b'}"/>${anchor(r, rest ? '#a39c90' : '#ffd004')}`
  return `<g><path d="${tail}" fill="${ink}"/><g transform="translate(${cx} ${top - r * .76})">${face}<polygon points="${hexagon(r - 1)}" fill="none" stroke="${rest ? '#fffdf6' : '#74ab82'}" stroke-width="3"/></g><clipPath id="t${id}"><rect x="${left}" y="${top}" width="${wide}" height="${TAG}" rx="4"/></clipPath><g clip-path="url(#t${id})"><rect x="${left}" y="${top}" width="${wide}" height="${TAG}" fill="${ink}"/>${cells}</g>
    <text x="${left + w / 2}" y="${top + 13.5}" fill="${word}" font-size="16">${name}</text>${more ? `<text x="${left + wide - 38}" y="${top + 13.5}" fill="#fff" font-size="15">档案</text><path d="M${left + wide - 17} ${top + 8.5}l4.5 5-4.5 5" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>` : ''}</g>`
}
/** 把一块平的字铺到地上：四个角对四个角 */
function onto(w, h, [a, b, c, d]) {
  const s = [a[0] - b[0] + c[0] - d[0], a[1] - b[1] + c[1] - d[1]], p = [b[0] - c[0], b[1] - c[1]], q = [d[0] - c[0], d[1] - c[1]], k = p[0] * q[1] - q[0] * p[1], g = (s[0] * q[1] - q[0] * s[1]) / k, n = (p[0] * s[1] - s[0] * p[1]) / k
  const m = [b[0] - a[0] + g * b[0], d[0] - a[0] + n * d[0], a[0], b[1] - a[1] + g * b[1], d[1] - a[1] + n * d[1], a[1]]
  return `matrix3d(${[m[0] / w, m[3] / w, 0, g / w, m[1] / h, m[4] / h, 0, n / h, 0, 0, 1, 0, m[2], m[5], 0, 1].join(',')})`
}
const page = await openPage({ width: 1440, height: 900, density: 2 })
for (const name of names) {
  const { who, pins, labels, strength } = JSON.parse(readFileSync(`${dir}/摆位_${name}.json`)), order = Object.entries(pins).sort((a, b) => a[1].at[1] + a[1].lean[1] - b[1].at[1] - b[1].lean[1]), stateOf = n => !who ? 'live' : n === who ? 'chosen' : n in strength ? 'live' : 'rest'
  const html = `<!doctype html><html lang="zh"><meta charset="utf-8"><style>body{margin:0;width:1440px;height:900px;overflow:hidden;font-family:"PingFang SC";background:url(${b64(`${dir}/底_${name}.png`, 'png')}) 0 0/1440px 900px}svg{position:absolute;left:0;top:0;overflow:visible}svg text{font-weight:600;text-anchor:middle;dominant-baseline:central}
  .on{position:absolute;left:0;top:0;transform-origin:0 0;font-size:32px;line-height:38px;font-weight:600;color:#0b0b0b;white-space:nowrap;opacity:.86}.brand{position:absolute;left:44px;top:32px;display:flex;align-items:center;gap:13px;height:52px;padding:0 15px 0 12px;background:#0b0b0b}.brand svg{position:static;height:29px;width:auto;fill:#ffd004}
  .leave{position:absolute;left:44px;bottom:32px;font-size:15px;font-weight:600;color:#0b0b0b;display:flex;gap:6px;align-items:center}.leave svg{position:static;fill:none;stroke:#0b0b0b;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}</style>
  ${labels.map(l => `<div class="on" style="width:${l.w}px;height:${l.h}px;transform:${onto(l.w, l.h, l.quad)}">${l.text.join('<br>')}</div>`).join('')}
  <img src="${b64(`${dir}/路_${name}.png`, 'png')}" style="position:absolute;left:0;top:0;width:1440px;height:900px">
  <svg width="1440" height="900">${['rest', 'live', 'chosen'].flatMap(s => order.filter(([n]) => stateOf(n) === s)).map(([n, p]) => pin(n, p, stateOf(n))).join('')}</svg>
  <div class="brand"><svg viewBox="${ANCHOR.viewBox.join(' ')}"><path d="${ANCHOR.d}" fill-rule="evenodd"/></svg><svg viewBox="${WORD.viewBox.join(' ')}"><path d="${WORD.d}" fill-rule="evenodd"/></svg></div>
  <div class="leave"><svg width="16" height="16" viewBox="0 0 16 16"><path d="M10 3 5 8l5 5"/></svg>回到玻利瓦尔</div></html>`
  const file = `${dir}/页_${name}.html`; writeFileSync(file, html); await page.send('Page.navigate', { url: 'file://' + encodeURI(file) }); await sleep(900); await page.shot(`${dir}/静帧_${name}.png`)
}
console.log(page.problems.join('\n')); await page.close(); await closeBrowser()
