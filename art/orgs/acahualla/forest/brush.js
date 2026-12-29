// 关系线：干笔刷出来的一道红，照部族地图 Avg_ac12_11 上的红。路线避开别人的头像、名字和部族名。
const box = (n, s, R, w = 92) => [s[0] - Math.max(R + 6, w / 2), s[1] - R - 6, s[0] + Math.max(R + 6, w / 2), s[1] + R + 46]
const hit = ([x, y], b) => x > b[0] && x < b[2] && y > b[1] && y < b[3]
export function route(a, b, others, R) {
  let best = null
  for (const bow of [0, .05, -.05, .1, -.1, .15, -.15, .2, -.2, .26, -.26, .32, -.32, .38, -.38, .45, -.45, .56, -.56, .7, -.7]) for (const lean of [0, .12, -.12, .24, -.24]) {
    const dx = b[0] - a[0], dy = b[1] - a[1], c1 = [a[0] + dx * (.33 + lean) - dy * bow * (1 - lean), a[1] + dy * (.33 + lean) + dx * bow * (1 - lean)], c2 = [a[0] + dx * (.67 + lean) - dy * bow * (1 + lean), a[1] + dy * (.67 + lean) + dx * bow * (1 + lean)], P = []
    for (let i = 0; i <= 140; i++) { const t = i / 140, u = 1 - t, k = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t]; P.push([0, 1].map(j => k[0] * a[j] + k[1] * c1[j] + k[2] * c2[j] + k[3] * b[j])) }
    const clear = (p, c) => Math.hypot(p[0] - c[0], p[1] - c[1]) > R + 8 && !(Math.abs(p[0] - c[0]) < 48 && p[1] > c[1] + R && p[1] < c[1] + R + 44), Q = P.filter(p => clear(p, a) && clear(p, b)); let bad = 0, out = 0
    for (const p of Q) { for (const o of others) if (hit(p, o)) bad++; if (p[1] < 26 || p[1] > 874 || p[0] < 26 || p[0] > 1414 || (p[0] < 250 && p[1] < 100)) out++ }
    const cost = Math.abs(bow) * 60 + Math.abs(lean) * 14 + bad * 40 + out * 20; if (!best || cost < best.cost) best = { cost, bad, Q }
  }
  return best
}
const noise = k => { const x = Math.sin(k * 127.1) * 43758.5453; return x - Math.floor(x) }, soft = x => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return noise(i) * (1 - u) + noise(i + 1) * u }
/** 干笔：几十根毛各走各的，中间断断续续，收笔的地方散开 */
export function dry(g, Q, W, seed) {
  const D = [0]; for (let i = 1; i < Q.length; i++) D.push(D[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1])); const L = D[Q.length - 1], n = Math.round(W * 2.6), step = 3
  const at = d => { let k = 1; while (k < Q.length - 1 && D[k] < d) k++; const f = (d - D[k - 1]) / (D[k] - D[k - 1] || 1), p = Q[k - 1], q = Q[k], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, -(q[1] - p[1]) / l, (q[0] - p[0]) / l] }, M = []; for (let d = 0; d <= L; d += step) M.push(at(d))
  const wide = d => W * (.80 + .34 * soft(d / 46 + seed * 9)) * Math.min(1, .45 + d / 26) * (1 - .30 * Math.max(0, (d - L + 60) / 60))
  for (let j = 0; j < n; j++) {
    const o = (j + .5) / n * 2 - 1, edge = Math.abs(o), start = noise(seed + j * 3.3) * 10 * (1 + edge), stop = L - noise(seed + j * 5.9) * (10 + 26 * edge); g.beginPath(); let on = false
    for (let i = 0; i < M.length; i++) { const d = i * step, dryness = .10 + .30 * edge ** 2 + .34 * (d / L) ** 2, ink = soft(d / 24 + j * 13.7 + seed) * .55 + soft(d / 90 + Math.floor(j / 3) * 7.1 + seed * 3) * .45; if (d < start || d > stop || ink < dryness) { on = false; continue } const w = o * wide(d) * .5 + (soft(d / 14 + j * 2.1) - .5) * .7, x = M[i][0] + M[i][2] * w, y = M[i][1] + M[i][3] * w; on ? g.lineTo(x, y) : g.moveTo(x, y); on = true }
    const c = noise(seed * 7 + j * 1.9); g.strokeStyle = c < .22 ? '#b8160a' : c > .80 ? '#ff6a45' : c > .5 ? '#f03a1e' : '#e02a12'; g.lineWidth = W / n * (1.1 + .9 * noise(j * 4.4 + seed)); g.stroke()
  }
  for (let k = 0; k < W * 1.4; k++) { const d = noise(seed + k * 9.1) * L, m = M[Math.min(M.length - 1, Math.round(d / step))], s = (noise(seed + k * 2.7) < .5 ? -1 : 1) * W * (.62 + .75 * noise(seed + k * 6.3) ** 2), r = .4 + 1.1 * noise(seed + k * 8.8) ** 3; g.beginPath(); g.arc(m[0] + m[2] * s, m[1] + m[3] * s, r, 0, 7); g.fillStyle = '#e8331a'; g.fill() }
}
export function stroke(g, { seats, names, who, other, ties, R, document }) {
  const tags = names.map(n => [n.at[0] - (n.note ? 62 : 48), n.at[1] - 5, n.at[0] + (n.note ? 62 : 48), n.at[1] + (n.note ? 44 : 27)]), of = skip => Object.entries(seats).filter(([n]) => !skip.includes(n)).map(([n, s]) => box(n, s, R)); let bad = 0; g.lineCap = 'butt'; g.lineJoin = 'round'
  for (const [k, t] of [...ties].sort((p, q) => q.strength - p.strength).entries()) {
    const to = t.a === who ? t.b : t.a, r = route(seats[who], seats[to], [...of([who, to]), ...tags], R), Q = r.Q, hot = !other || other === to, W = t.strength === 1 ? 10 : 5; bad += r.bad > 0
    g.globalAlpha = hot ? 1 : .42; g.save(); g.shadowColor = 'rgba(0,16,14,.7)'; g.shadowBlur = 16; g.globalAlpha *= .45; g.beginPath(); Q.slice(8, -11).forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.strokeStyle = 'rgba(2,22,20,.75)'; g.lineWidth = W * 1.05; g.stroke(); g.restore(); dry(g, Q, W, k * 3.7 + 1)
    if (other === to) { const e = document.createElement('div'); e.className = 'say'; e.textContent = t.summary; document.body.append(e); const w = e.offsetWidth, h = e.offsetHeight, all = [...of([]), ...tags]; let best = null; for (let i = 10; i < Q.length - 10; i += 3) for (const s of [-1, 1]) { const x = Q[i][0], y = Q[i][1] + s * (h / 2 + 16), b = [x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 6]; let c = Math.abs(i - Q.length / 2) * .3 + (b[0] < 20 || b[2] > 1420 || b[1] < 20 || b[3] > 880 ? 9999 : 0); for (const o of all) c += Math.max(0, Math.min(b[2], o[2]) - Math.max(b[0], o[0])) * Math.max(0, Math.min(b[3], o[3]) - Math.max(b[1], o[1])); for (const p of Q) if (hit(p, b)) c += 30; if (!best || c < best.c) best = { c, x, y } } e.style.left = best.x + 'px'; e.style.top = best.y + 'px' }
  }
  g.globalAlpha = 1; if (bad) console.error('有 ' + bad + ' 条线压到别人')
}
