// 把线框里定好的位置（docs/…/线框/src/位.js）变成 Blender 用的 scene.json：每台电视的壳、屏幕开口、旋钮条，和别的机器。node art/orgs/kinseki/scene.mjs
import fs from 'node:fs'
const src = new URL('../../../docs/次级势力/金石会和锻冶町/线框/src/', import.meta.url); globalThis.window = globalThis; (0, eval)(fs.readFileSync(new URL('位.js', src), 'utf8'))
const out = {}
for (const [mode, M] of Object.entries(POS)) {
  const k = M.k, pad = mode === 'wide' ? [230, 90] : [170, 130], gear = [...M.gear]; let seed = 23; const rnd = (a, b) => { seed = seed * 16807 % 2147483647; return a + (b - a) * seed / 2147483647 }
  // 画面左右两边多摞几列别的机器：宽一点的窗口会露出来
  for (const bay of M.bays) for (const [x0, x1] of [[-pad[0] - 40, bay.x0 === 0 ? 0 : null], [bay.x1 === M.W ? M.W + 4 : null, M.W + pad[0] + 40]]) { if (x0 === null || x1 === null) continue
    for (let x = x0; x < x1 - 50 * k;) { const w = Math.min(rnd(84, 140) * k, x1 - x), top = bay.top + rnd(20, 130) * k; for (let y = bay.floor; ;) { const t = rnd(0, 1), kind = t < .35 ? 'amp' : t < .6 ? 'vcr' : 'speaker', h = (kind === 'amp' ? rnd(40, 56) : kind === 'vcr' ? rnd(28, 38) : rnd(74, 128)) * k; if (y - h < top) break; gear.push({ kind, box: [x + 1, y - h, x + w - 1, y] }); y -= h } x += w } }
  const lip = Math.max(25, 30 * k), m = 9 * k
  out[mode] = { W: M.W, H: M.H, k, bays: M.bays, pad, gear, tvs: Object.entries(M.people).map(([name, b]) => { const q = TV[name], side = q.panel * k; return { name, box: b, screen: [b[0] + m, b[1] + m, b[2] - m - side, b[3] - lip].map(v => Math.round(v * 10) / 10), side, body: q.body } }) }
}
// 档案那台大电视，单独一张：左上角是 0,0，尺寸照线框
out.file = { W: 1084, H: 716, k: 1.9, tvs: [{ name: '档案', box: [0, 0, 1084, 716], screen: [24, 24, 934, 692], side: 126, body: 'black' }], gear: [], bays: [] }
out.fileTall = { W: 788, H: 840, k: 1.7, tvs: [{ name: '档案', box: [0, 0, 788, 840], screen: [20, 20, 768, 752], side: 0, foot: 88, body: 'black' }], gear: [], bays: [] }
fs.writeFileSync(new URL('scene.json', import.meta.url), JSON.stringify(out, null, 1))
