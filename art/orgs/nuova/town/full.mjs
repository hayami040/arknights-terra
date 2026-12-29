// 整座城的样图：二十个人、八块机构名放到底图上，夜里那张按真数据拉出一个人的红线。用法：node full.mjs [选谁，默认斥罪] [--small 用 t_day/t_night 试]
// 读 out/orgs/nuova/town/look_day.png、look_night.png 和 day.json、night.json；关系读 site/data/orgs/nuova.json；绕线用 site/js/wires.js。顺手查谁压着谁
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { closeBrowser, openPage, sleep } from '../../../../tools/site/browser.mjs'
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../../../..'), O = join(ROOT, 'out/orgs/nuova/town'), OUT = join(ROOT, 'docs/次级势力/新沃尔西尼/线框/第二轮/整城'), url = p => pathToFileURL(join(ROOT, p)).href
const small = process.argv.includes('--small'); let hero = process.argv.slice(2).find(a => !a.startsWith('--')) ?? '斥罪'; const pre = small ? 't_' : ''
const { SIGN, SALUZZO } = await import(url('site/orgs/nuova/logos.js')), { route } = await import(url('site/js/wires.js')), data = JSON.parse(readFileSync(join(ROOT, 'site/data/orgs/nuova.json')))
for (const list of [data.people, data.ties]) for (const item of list) for (const key of ['name', 'a', 'b']) if (item[key]) item[key] = item[key].replace(/（.*）$/, '')   // “卡尔（威尼斯家族）”显示成“卡尔”
const at = JSON.parse(readFileSync(join(O, `${pre}day.json`))), people = data.people.map(p => p.name), faces = new Set(data.people.filter(p => p.face).map(p => p.name)), orgs = Object.values(data.sections).map(s => s.name)
const line = d => `<path d="${d}" fill="none" stroke-width="3"/>`, cut = 'class="cut"', thin = 'class="line"'
const ICON = {                                                                  // 信物，还是草图
  卢娜: '<path d="M20 5v30M20 9C10 9 5 15 4 21M20 9c10 0 15 6 16 12M4 21l16-3 16 3" fill="none" stroke-width="2.600"/><path d="M20 2l-3.400 7h6.800zM17.600 27h4.800v9h-4.800z"/>',
  伊雷妮: `<path d="M8 8h24v19H8zM5 27h30v6H5zM8 33h6v4H8zM26 33h6v4h-6z"/><path d="M11 11h18v8H11z" ${cut}/><path d="M10 22h5v3h-5zM25 22h5v3h-5z" ${cut}/>`,
  索默尔: '<circle cx="20" cy="20" r="14" fill="none" stroke-width="4"/><path d="M8 18h24v4H8zM18 20h4v13h-4z"/><circle cx="20" cy="20" r="4.400"/>',
  埃里奥: `<path d="M5 22h30l-3 13H8z"/><circle cx="12" cy="17" r="5.200"/><circle cx="21" cy="13.500" r="5.800"/><circle cx="29.500" cy="17.500" r="4.600"/><path d="M8.500 26h23M9.500 30h21" ${thin}/>`,
  翁贝托: '<path d="M11 4l12 21M29 4L17 25" fill="none" stroke-width="3.400"/><circle cx="13" cy="30" r="5" fill="none" stroke-width="3"/><circle cx="27" cy="30" r="5" fill="none" stroke-width="3"/>',
  露彼娜: '<circle cx="12" cy="15" r="4.600"/><circle cx="20" cy="15" r="4.600"/><circle cx="28" cy="15" r="4.600"/><circle cx="16" cy="22.500" r="4.600"/><circle cx="24" cy="22.500" r="4.600"/><circle cx="20" cy="30" r="4.600"/><path d="M20 11c0-5 3-7 7-8" fill="none" stroke-width="2.600"/>',
  老威尼斯: '<path d="M23 37V13a6.500 6.500 0 0 0-13 0v2" fill="none" stroke-width="4"/><path d="M20 24h6v2.600h-6z"/>',
  安东尼奥: `<circle cx="20" cy="20" r="12" fill="none" stroke-width="8"/><circle cx="20" cy="20" r="3.400"/><path d="M20 2v5M20 33v5M2 20h5M33 20h5M7.300 7.300l3.500 3.500M29.200 29.200l3.500 3.500M7.300 32.700l3.500-3.500M29.200 10.800l3.500-3.500" ${thin}/>`,
  卡尔: '<path d="M12.500 27.500L27 13" fill="none" stroke-width="5.400"/><path d="M34 10l-6 5.500-4-4L29.500 5.500A9 9 0 1 0 34 10zM6 30l6-5.500 4 4L10.500 34.500A9 9 0 0 0 6 30z"/>',
  甘比诺: `<path d="M14 8h12v5H14zM10 13h20l4 9v11h-6v-4H12v4H6V22z"/><path d="M12 16h16l2 6H10z" ${cut}/><circle cx="11" cy="26" r="1.800" ${cut}/><circle cx="29" cy="26" r="1.800" ${cut}/>`,
  卡彭: `<path d="M5 10q15-8 30 0L20 37z"/><circle cx="15" cy="15" r="2.800" ${cut}/><circle cx="24.500" cy="16" r="2.800" ${cut}/><circle cx="19.500" cy="24" r="2.500" ${cut}/>`,
}
const inside = name => faces.has(name) ? `<img src="${url(`site/orgs/nuova/people/${name}.webp`)}">` : name === '阿尔贝托' ? `<svg viewBox="${SALUZZO.viewBox.join(' ')}" class="crest"><path d="${SALUZZO.d}"/></svg>` : `<svg viewBox="0 0 40 40">${ICON[name]}</svg>`
const HEX = 'polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%)', glow = '0 0 4px #000d,0 1px 3px #000,0 0 14px #000'
const CSS = `*{margin:0;box-sizing:border-box}body{width:1440px;height:900px;overflow:hidden;position:relative;font-family:"Songti SC";color:#f6ecdb;-webkit-font-smoothing:antialiased;background:#000}.bg{position:absolute;inset:0;width:1440px;height:900px}
.t{position:absolute;transform:translate(-50%,-50%)}.pale .h{opacity:.42;filter:saturate(.5) brightness(.8)}.pale b{opacity:.45}.h{position:relative;clip-path:${HEX}}.h i{position:absolute;inset:2.4px;clip-path:${HEX};overflow:hidden;background:linear-gradient(#2b2726,#1b1919);display:grid;place-items:center}.h img{width:100%;height:100%;object-fit:cover}.h svg{width:60%;stroke:#e9dcc3;fill:#e9dcc3;stroke-width:0}.h svg.crest{width:66%}.cut{fill:#221f1f!important;stroke:none!important}.line{stroke:#221f1f!important;stroke-width:1.6;fill:none!important}
.t b{position:absolute;left:50%;top:calc(100% + 4px);transform:translateX(-50%);white-space:nowrap;font-size:15px;font-weight:700;text-align:center;line-height:20px;text-shadow:${glow}}.t b em{display:block;font-style:normal;font-size:14px;color:#ff7468}
.org{position:absolute;transform:translate(-50%,-50%);font-size:16px;font-weight:700;letter-spacing:.14em;margin-left:.07em;white-space:nowrap;text-shadow:${glow}}.org.pale{opacity:.4}.name{position:absolute;left:48px;top:34px;display:flex;gap:13px;align-items:center;font-size:26px;font-weight:700;text-shadow:0 1px 3px #000,0 0 16px #000}.name svg{height:40px}.back{position:absolute;left:56px;bottom:42px;font:14px "PingFang SC";text-shadow:0 0 5px #000,0 0 5px #000}`
const sign = `<svg viewBox="${SIGN.viewBox.join(' ')}"><rect x="4" y="2.600" width="71.500" height="40" fill="#a22521"/><path d="${SIGN.d}" fill="#f5e6cd"/>${SIGN.pin ? `<path d="${SIGN.pin}" fill="#f5e6cd"/>` : ''}</svg>`
const spot = name => { const [x, y, r] = at[name]; return [x * 1440, y * 900, r * 1440 * .965] }
const orgAt = name => name === '新沃尔西尼法院' ? [454, 388] : [at[name][0] * 1440, at[name][1] * 900]
const token = (name, { pale = false, ring = '#e9a7b4', more = '' } = {}) => { const [x, y, r] = spot(name), w = r * Math.sqrt(3); return `<div class="t${pale ? ' pale' : ''}" data-n="${name}" style="left:${x}px;top:${y}px"><div class="h" style="width:${w}px;height:${r * 2}px;background:${ring}"><i>${inside(name)}</i></div><b>${name}${more}</b></div>` }
const org = (name, pale) => `<div class="org${pale ? ' pale' : ''}" style="left:${orgAt(name)[0]}px;top:${orgAt(name)[1]}px">${name}</div>`
const write = (name, over) => { const file = join(O, `full_${name}.html`); writeFileSync(file, `<!doctype html><html lang="zh"><meta charset="utf-8"><style>${CSS}</style><img class="bg" src="${pre}look_${name}.png">${over}<div class="name">${sign}新沃尔西尼</div><div class="back">‹ 回到叙拉古</div></html>`); return file }
const ties = data.ties.filter(t => t.a === hero || t.b === hero).map(t => ({ who: t.a === hero ? t.b : t.a, strong: t.strength === 1 })), near = new Set([hero, ...ties.map(t => t.who)])
// 绕线：别人的头像、名字、机构名都不能压；没关系的人已经淡了，压到算轻的
const half = (text, size, gap = 0) => [...text].length * (size + gap) / 2, blocks = who => [...people.filter(n => n !== hero && n !== who).flatMap(n => { const [x, y, r] = spot(n), c = near.has(n) ? 3 : 1.2; return [{ box: [x, y, r * .92], cost: c }, { box: [x - half(n, 15), y + r + 3, x + half(n, 15), y + r + 24], cost: c }] }), ...[hero, who].map(n => { const [x, y, r] = spot(n); return { box: [x - half(n, 15), y + r + 3, x + half(n, 15), y + r + (n === hero ? 45 : 24)], cost: 2 } }), ...orgs.map(n => { const [x, y] = orgAt(n); return { box: [x - half(n, 16, 2.2), y - 11, x + half(n, 16, 2.2), y + 11], cost: 1.5 } }), { box: [40, 26, 270, 82], cost: 3 }]
if (process.argv.includes('--check')) {                                          // 只算二十个人的线压不压东西，不出图
  let all = 0, bad = 0
  for (hero of people) { const drawn = []; for (const { who } of data.ties.filter(t => t.a === hero || t.b === hero).map(t => ({ who: t.a === hero ? t.b : t.a }))) { near.clear(); for (const t of data.ties) if (t.a === hero || t.b === hero) near.add(t.a).add(t.b); const f = route(spot(hero).slice(0, 2), spot(who).slice(0, 2), { blocks: blocks(who), view: [10, 10, 1430, 890], others: drawn, ends: [spot(hero), spot(who)] }); drawn.push(f.curve); all += 1; if (f.hits) { bad += 1; console.log('  压到：', hero, '→', who) } } }
  console.log(`二十个人共 ${all} 根线，压到东西的 ${bad} 根`); process.exit(0)
}
const done = []; let hits = 0
const threads = ties.sort((a, b) => Math.hypot(spot(a.who)[0] - spot(hero)[0], spot(a.who)[1] - spot(hero)[1]) - Math.hypot(spot(b.who)[0] - spot(hero)[0], spot(b.who)[1] - spot(hero)[1])).map(({ who, strong }) => {
  const a = spot(hero), z = spot(who), found = route(a.slice(0, 2), z.slice(0, 2), { blocks: blocks(who), view: [10, 10, 1430, 890], others: done, ends: [a, z] }); done.push(found.curve); hits += found.hits; if (found.hits) console.log('压到东西的线：', who, found.hits)
  const [p, q, e] = found.curve, on = (c, r, from) => { let t = from ? 0 : 1; const P = t => { const u = 1 - t; return [u * u * p[0] + 2 * u * t * q[0] + t * t * e[0], u * u * p[1] + 2 * u * t * q[1] + t * t * e[1]] }; while (Math.hypot(P(t)[0] - c[0], P(t)[1] - c[1]) < r * .93 && t >= 0 && t <= 1) t += from ? .002 : -.002; return P(t) }
  return { strong, d: `M${p}Q${q} ${e}`, p: on(a, a[2], true), q: on(z, z[2], false) }
})
const pin = ([x, y]) => `<circle cx="${x + 1.500}" cy="${y + 3}" r="5" fill="#000" opacity=".5"/><circle cx="${x}" cy="${y}" r="4.800" fill="url(#pin)"/>`
const red = `<svg class="bg" viewBox="0 0 1440 900" fill="none"><defs><radialGradient id="pin" cx=".35" cy=".3" r=".8"><stop stop-color="#ff9a8c"/><stop offset=".4" stop-color="#dc1c22"/><stop offset="1" stop-color="#6d080d"/></radialGradient><filter id="s" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="1.900"/></filter></defs>${threads.map(({ d, strong }) => `<path d="${d}" transform="translate(6 30)" stroke="#000" stroke-opacity=".5" stroke-width="${strong ? 4 : 2.4}" filter="url(#s)"/>`).join('')}${threads.map(({ d, strong }) => { const w = strong ? 3.8 : 1.9; return `<path d="${d}" stroke="#6d080d" stroke-width="${w + 1.3}"/><path d="${d}" stroke="#e3242a" stroke-width="${w}"/><path d="${d}" stroke="#ff9488" stroke-opacity=".55" stroke-width="${w * .34}" stroke-dasharray="3.200 2.600"/>` }).join('')}</svg>`
const pins = `<svg class="bg" viewBox="0 0 1440 900">${threads.map(t => pin(t.p) + pin(t.q)).join('')}</svg>`, homes = new Set(data.people.filter(p => near.has(p.name) && p.section).map(p => data.sections[p.section].name))
const files = { day: write('day', orgs.map(n => org(n)).join('') + people.map(n => token(n)).join('')), night: write('night', orgs.map(n => org(n, !homes.has(n))).join('') + people.filter(n => !near.has(n)).map(n => token(n, { pale: true })).join('') + red + [...near].map(n => token(n, n === hero ? { ring: '#e3242a', more: '<em>档案 ›</em>' } : {})).join('') + pins) }
mkdirSync(OUT, { recursive: true })
for (const [name, file] of Object.entries(files)) {   // 一张一张来：两页同时截 2880 宽的大图，后一张会被拼成重复的小块
  const page = await openPage({ width: 1440, height: 900 }); await page.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: small ? 1 : 2, mobile: false });  
  await page.send('Page.navigate', { url: pathToFileURL(file).href }); await sleep(2500)
  // 谁压着谁：名字、机构名、标题、按钮两两比，名字和别人的头像也比
  const bad = await page.run(`(() => { const B = [...document.querySelectorAll('.t')].flatMap(t => { const h = t.querySelector('.h').getBoundingClientRect(), b = t.querySelector('b').getBoundingClientRect(), n = t.dataset.n; return [[n, n + '的头像', h.x + 4, h.y + 8, h.right - 4, h.bottom - 8], [n, n + '的名字', b.x, b.y + 2, b.right, b.bottom - 2]] }).concat([...document.querySelectorAll('.org,.name,.back')].map(e => { const r = e.getBoundingClientRect(); return [e.textContent, e.textContent, r.x, r.y + 2, r.right, r.bottom - 2] })); const out = []; for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) { const [p, q] = [B[i], B[j]]; if (p[0] !== q[0] && p[2] < q[4] && p[4] > q[2] && p[3] < q[5] && p[5] > q[3]) out.push(p[1] + ' × ' + q[1]) } for (const b of B) if (b[2] < 0 || b[3] < 0 || b[4] > 1440 || b[5] > 900) out.push(b[1] + ' 出画面'); return out })()`)
  console.log(name, bad.length ? '重叠：' + bad.join('；') : '没有重叠，没有出画面')
  const { data: png } = await page.send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: 1440, height: 900, scale: 1 } }); writeFileSync(small ? join(O, `t_full_${name}.png`) : join(OUT, { day: '整城_白天.png', night: `整城_天黑_${hero}.png` }[name]), Buffer.from(png, 'base64')); await page.close()
}
await closeBrowser(); console.log(`${hero}：${ties.length} 条线，压到东西 ${hits} 处`)
