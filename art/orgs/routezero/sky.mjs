// 照片里的天：用显卡着色器在三维云层里一步步走光线，算出真的有厚度、有受光面的云，存成柱面展开的线性图。
// 用法（在项目文件夹里）：node art/orgs/routezero/sky.mjs 公路|大铁屯|大涌泉镇|红砂镇|南境 [--w 4400]
// 出在 art/orgs/routezero/out/sky/<名字>.f32（宽、高写在 .json），photos.py 用之前由 sky_hdr.py 转成 HDR。
// 朝 +Y 看是方位 0，往右为正；图的左右是 ±60 度，上下是仰角 62 到 -3 度。
import { mkdirSync, writeFileSync } from 'node:fs'
import { closeBrowser, openPage } from '../../../tools/site/browser.mjs'

const [,, name, ...rest] = process.argv
const W = Number(rest[rest.indexOf('--w') + 1] || 4400)
const H = Math.round(W * 65 / 120)
const rgb = h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255) ** 2.2)
// rise 离开地平线多快变蓝；sun 方位、仰角（度）；top、mid、low 天顶到地平线三个颜色；light 太阳的颜色；layers 每层 [底, 顶, 花纹粗细, 盖几成, 浓, 横向拉长, 种子, 边上多碎]，单位公里；thin 高处的薄云 [浓, 粗细, 拉长, 种子]
const SKIES = {
  公路: { sun: [150, 46], top: '#3f78ad', mid: '#86b2cf', low: '#dfe8ea', light: [3.1, 2.9, 2.6], shade: '#93a8bd', layers: [[1.5, 2.45, .58, .60, 20, 1.6, 6.4, .62]], thin: [.55, .5, 3.4, 5.1], far: 26 },
  大铁屯: { rise: 11, sun: [236, 40], top: '#37689f', mid: '#6394bd', low: '#c6d5dd', light: [3.1, 2.8, 2.4], shade: '#9fb4c2', layers: [], thin: [.26, .30, 1.7, 3.6], far: 26 },
  大涌泉镇: { rise: 24, sun: [214, 40], top: '#2c54a6', mid: '#4d75c2', low: '#e6d6de', light: [3.2, 2.9, 2.6], shade: '#a9b0d2', layers: [[1.9, 2.5, .50, .17, 13, 2.6, 17.4, .66]], thin: [.34, .40, 3.0, 2.7], far: 24 },
  红砂镇: { rise: 9, sun: [236, 30], top: '#3f8299', mid: '#86b0b4', low: '#efdcc0', light: [3.2, 2.7, 2.1], shade: '#a3b0ae', layers: [[1.7, 2.7, .46, .26, 13, 1.9, 41.7, .62]], thin: [.42, .40, 4.2, 12.9], far: 20 },
  南境: { sun: [24, 7], top: '#4f74a6', mid: '#8fa6c4', low: '#eec28c', light: [4.2, 2.9, 1.7], shade: '#64789a', layers: [[1.0, 3.5, .36, .46, 20, 1.3, 27.3, .60]], thin: [.6, .36, 3.6, 7.7], far: 30, glow: '#ffd9a0' },
}
const q = SKIES[name]
const layers = q.layers.map((l, i) => `march(${l.map(v => v.toFixed(4)).join(', ')}, rd, col, seed + ${i}.);`).join('\n')
const vec = a => `vec3(${a.map(v => v.toFixed(5)).join(', ')})`
const [az, el] = q.sun.map(v => v * Math.PI / 180)
const FRAG = `#version 300 es
precision highp float; precision highp int;
uniform vec4 tile; uniform float seed; out vec4 o;
const vec3 SUN = ${vec([Math.sin(az) * Math.cos(el), Math.cos(az) * Math.cos(el), Math.sin(el)])}, TOP = ${vec(rgb(q.top))}, MID = ${vec(rgb(q.mid))}, LOW = ${vec(rgb(q.low))}, LIGHT = ${vec(q.light)}, SHADE = ${vec(rgb(q.shade))}, GLOW = ${vec(rgb(q.glow ?? '#fff3dc'))};
uint h3(ivec3 p) { uvec3 q = uvec3(p) * uvec3(1597334677u, 3812015801u, 2798796415u); uint n = q.x ^ q.y ^ q.z; n = (n ^ (n >> 15)) * 2246822519u; n = (n ^ (n >> 13)) * 3266489917u; return n ^ (n >> 16); }
vec3 gr(ivec3 p) { uint n = h3(p); return normalize(vec3(n & 1023u, (n >> 10) & 1023u, (n >> 20) & 1023u) / 511.5 - 1. + 1e-4); }
float gn(vec3 p) { ivec3 i = ivec3(floor(p)); vec3 f = fract(p), u = f * f * f * (f * (f * 6. - 15.) + 10.); float v[8]; for (int k = 0; k < 8; k++) { ivec3 c = ivec3(k & 1, (k >> 1) & 1, k >> 2); v[k] = dot(gr(i + c), f - vec3(c)); } return mix(mix(mix(v[0], v[1], u.x), mix(v[2], v[3], u.x), u.y), mix(mix(v[4], v[5], u.x), mix(v[6], v[7], u.x), u.y), u.z) * 1.5; }
float worley(vec3 p) { ivec3 i = ivec3(floor(p)); vec3 f = fract(p); float d = 1.; for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) { ivec3 c = ivec3(x, y, z); uint n = h3(i + c); vec3 r = vec3(c) + vec3(n & 1023u, (n >> 10) & 1023u, (n >> 20) & 1023u) / 1023. - f; d = min(d, dot(r, r)); } return 1. - sqrt(d); }
float fbm(vec3 p, int n) { float s = 0., a = .5; for (int i = 0; i < n; i++) { s += a * gn(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
float rnd(vec2 p) { return fract(sin(dot(p + seed * 17.13, vec2(12.9898, 78.233))) * 43758.5453); }
float dens(vec3 p, float lo, float hi, float sz, float cover, float str, float sd, float rough, bool fine) {
  float f = (p.z - lo) / (hi - lo); if (f <= 0. || f >= 1.) return 0.;
  vec3 s = vec3(p.x / str, p.y, p.z * 1.15) * sz + sd * vec3(3.17, 1.93, .71);
  float big = fbm(s, 3) + .16 * fbm(s * .31 + 40., 2) * 2.;
  float puff = worley(s * 2.6) * .55 + worley(s * 5.3) * .28 + (fine ? worley(s * 11.) * .14 + worley(s * 23.) * .07 : .10);
  float shape = big + (puff - .56) * rough * .9 + (fine ? (fbm(s * 7., 5) * .30 + (worley(s * 41.) - .5) * .06) * rough : 0.);
  float need = .30 - cover * .62 + pow(max(f - .12, 0.), 1.5) * .46;
  return clamp((shape - need) * 7., 0., 1.) * smoothstep(0., .07, f) * smoothstep(1., .8, f);
}
vec3 sky(vec3 rd) { float e = max(rd.z, 0.); vec3 c = mix(LOW, MID, 1. - exp(-e * ${(q.rise ?? 7).toFixed(1)})); c = mix(c, TOP, smoothstep(.12, .85, e)); float m = max(dot(rd, SUN), 0.); return c + GLOW * (pow(m, 8.) * .16 + pow(m, 60.) * .5 + pow(m, 900.) * 5.) * step(0., rd.y * SUN.y); }
void march(float lo, float hi, float sz, float cover, float thick, float str, float sd, float rough, vec3 rd, inout vec3 col, float s2) {
  if (rd.z < .006) return;
  float a = lo / rd.z, b = min(hi / rd.z, a + 26.); float far = ${q.far.toFixed(1)}; if (a > far * 2.6) return;
  const int N = 150; float dt = (b - a) / float(N), t = a + dt * rnd(gl_FragCoord.xy + s2), T = 1.; vec3 L = vec3(0.); float mu = dot(rd, SUN), depth = 0., got = 0.;
  float ph = mix(.62 / (1. + .5 * .5 - 2. * .5 * mu) / 1.6, 1., .45) + .9 * pow(max(mu, 0.), 12.);
  for (int i = 0; i < N; i++) {
    vec3 p = rd * t; float d = dens(p, lo, hi, sz, cover, str, sd, rough, true);
    if (d > .002) {
      float od = 0., st = (hi - lo) * .05; vec3 lp = p; for (int k = 0; k < 7; k++) { lp += SUN * st; od += dens(lp, lo, hi, sz, cover, str, sd, rough, k < 3) * st; st *= 1.55; }
      float f = clamp((p.z - lo) / (hi - lo), 0., 1.), tau = od * thick, e = d * thick;
      float lit = exp(-tau) * .62 + exp(-tau * .28) * .30 + exp(-tau * .07) * .13; lit *= mix(1., 1. - exp(-e * .35 - tau * .8), .38);
      vec3 S = LIGHT * lit * ph * .56 + mix(SHADE * .62, MID * 1.0, f) * (.34 + .56 * f);
      float dT = exp(-e * dt); L += T * (1. - dT) * S; got += T * (1. - dT) * t; depth += T * (1. - dT); T *= dT; if (T < .006) break;
    }
    t += dt;
  }
  if (depth > .001) { float dist = got / depth; float haze = 1. - exp(-pow(dist / far, 1.6)); L = mix(L, sky(rd) * depth, haze); }
  col = col * T + L;
}
void main() {
  vec2 px = gl_FragCoord.xy + tile.xy + vec2(rnd(gl_FragCoord.xy * 1.7), rnd(gl_FragCoord.yx * 2.3 + 5.)) - .5; float lon = radians(px.x / tile.z * 120. - 60.), lat = radians(px.y / tile.w * 65. - 3.);
  vec3 rd = vec3(sin(lon) * cos(lat), cos(lon) * cos(lat), sin(lat)); vec3 col = sky(rd);
  { float z = max(rd.z, .012); vec2 p = rd.xy / z; vec2 s = vec2(p.x / ${q.thin[2].toFixed(2)}, p.y) * ${q.thin[1].toFixed(3)} + ${q.thin[3].toFixed(2)}; vec2 w = vec2(fbm(vec3(s * .7, 3.), 4), fbm(vec3(s * .7 + 9., 8.), 4)); float c = fbm(vec3(s + w * 1.3, 1.), 7) + .5 * fbm(vec3(s.x * 2.2, s.y * 9., 2.) + vec3(w, 0.) * 2., 5) + .12; c = smoothstep(.02, .75, c) * ${q.thin[0].toFixed(2)} * smoothstep(.0, .16, rd.z); float m = max(dot(rd, SUN), 0.); col = mix(col, mix(SHADE * 1.5, LIGHT * .33, .72) * (1. + pow(m, 6.) * 1.2), c); }
  ${layers}
  o = vec4(col, 1.);
}`
const page = await openPage({ width: 200, height: 200 })
const script = `(() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('webgl2'); if (!g.getExtension('EXT_color_buffer_float')) throw Error('没有浮点画布'); g.getExtension('EXT_float_blend')
  const sh = (t, s) => { const x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(x)); return x }
  const p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, '#version 300 es\\nvoid main(){vec2 v=vec2(gl_VertexID%2,gl_VertexID/2)*4.-1.;gl_Position=vec4(v,0,1);}')); g.attachShader(p, sh(g.FRAGMENT_SHADER, ${JSON.stringify(FRAG)})); g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw Error(g.getProgramInfoLog(p)); g.useProgram(p); g.bindVertexArray(g.createVertexArray())
  const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.texStorage2D(g.TEXTURE_2D, 1, g.RGBA32F, 256, 256); g.bindFramebuffer(g.FRAMEBUFFER, g.createFramebuffer()); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE)
  const tile = g.getUniformLocation(p, 'tile'), seed = g.getUniformLocation(p, 'seed')
  window.shoot = (x, y, n) => { g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); g.uniform4f(tile, x, y, ${W}, ${H}); for (let i = 0; i < n; i++) { g.uniform1f(seed, i * 1.37 + .5); g.drawArrays(g.TRIANGLES, 0, 3); g.flush() } const f = new Float32Array(256 * 256 * 4); g.readPixels(0, 0, 256, 256, g.RGBA, g.FLOAT, f); const u = new Uint8Array(f.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s) }; return 1 })()`
await page.run(script)
const all = new Float32Array(W * H * 3)
for (let y = 0; y < H; y += 256) for (let x = 0; x < W; x += 256) {
  const f = new Float32Array(new Uint8Array(Buffer.from(await page.run(`shoot(${x}, ${y}, 6)`), 'base64')).buffer)
  for (let j = 0; j < Math.min(256, H - y); j += 1) for (let i = 0; i < Math.min(256, W - x); i += 1) { const a = (j * 256 + i) * 4, b = ((H - 1 - y - j) * W + x + i) * 3; for (let k = 0; k < 3; k += 1) all[b + k] = f[a + k] / f[a + 3] }
}
await page.close(); await closeBrowser()
const out = new URL('./out/sky/', import.meta.url).pathname
const folder = decodeURIComponent(out); mkdirSync(folder, { recursive: true })
writeFileSync(`${folder}${name}.f32`, Buffer.from(all.buffer)); writeFileSync(`${folder}${name}.json`, JSON.stringify({ w: W, h: H })); console.log('天', name, W, H)
