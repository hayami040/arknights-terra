// 每个人点一遍，数关系线有没有压到别人的头像、名字、部族名；头像、字、旗互相有没有叠。node art/orgs/acahualla/forest/lines_check.mjs   预期两个 0
import { readFileSync } from 'node:fs'
import { route } from './brush.js'
const R = 36, { seats, names } = JSON.parse(readFileSync(new URL('seats.json', import.meta.url))), data = JSON.parse(readFileSync(new URL('../../../../site/data/orgs/acahualla.json', import.meta.url)))
const role = Object.fromEntries(data.people.map(p => [p.name, p.role ?? ''])), text = (s, k) => [...s].reduce((w, c) => w + (c === '·' ? .4 : 1), 0) * k
const face = n => [seats[n][0] - 31, seats[n][1] - R, seats[n][0] + 31, seats[n][1] + R], word = n => { const w = Math.max(text(n, 15), text(role[n], 12)) / 2, [x, y] = seats[n]; return [x - w, y + R + 6, x + w, y + R + (role[n] ? 41 : 25)] }
const tag = q => { const w = Math.max(text(q.name, 16.6), text(q.note ?? '', 12)) / 2; return [q.at[0] - w, q.at[1], q.at[0] + w, q.at[1] + (q.note ? 37 : 20)] }, cut = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]
const all = [...Object.keys(seats).flatMap(n => [[n, face(n)], [n, word(n)]]), ...names.map(q => [q.name, tag(q)])]; let over = 0; for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) if (all[i][0] !== all[j][0] && cut(all[i][1], all[j][1])) { over++; console.log('叠了', all[i][0], all[j][0]) }
let n = 0, bad = 0; for (const who of Object.keys(seats)) for (const t of data.ties.filter(t => t.a === who || t.b === who)) { const to = t.a === who ? t.b : t.a, others = [...all.filter(([k]) => k !== who && k !== to).map(([, b]) => [b[0] - 3, b[1] - 3, b[2] + 3, b[3] + 3])], q = route(seats[who], seats[to], others, R); n++; if (q.bad) { bad++; console.log('压到别人', who, '→', to, q.bad) } }
console.log(`${Object.keys(seats).length} 人，点了 ${n} 条线：压到别人的 ${bad}，头像和字互相叠的 ${over}`)
