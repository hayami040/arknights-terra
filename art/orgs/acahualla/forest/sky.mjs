// 天上的云，一步步走光线算的体积云；镜头和 world.py 同一个。照 art/orgs/volcano/street/sky.mjs 改的。先跑 clouds.py。
// 用法：node art/orgs/acahualla/forest/sky.mjs 输出.png bank day [宽 1440]
import { createServer } from 'node:http'
import { readFileSync, writeFileSync } from 'node:fs'
import { closeBrowser, openPage } from '../../../../tools/site/browser.mjs'
const ROOT = new URL('../../../../', import.meta.url), DATA = new URL('out/orgs/acahualla/forest/', ROOT), [,, out, name, when, wide = 1440, view = null] = process.argv
const { box: [lo, hi], dims } = JSON.parse(readFileSync(new URL(`cloud_${name}.json`, DATA))), VIEW = { wide: { size: [1440, 900], f: 1247.0765814, height: 105, horizon: 250, cx: 720, over: [-160, -130, 1760, 1160] }, tall: { size: [820, 1180], f: 776, height: 262, horizon: 232, cx: 391, over: [-70, -60, 960, 1300] } }[view] ?? { size: [1440, 900], f: 1247.0765814, height: 105, horizon: 250, cx: 720, over: [0, 0, 1440, 900] }, K = Number(wide) / VIEW.size[0], w = Math.round(VIEW.over[2] * K), h = Math.round((VIEW.horizon - VIEW.over[1] + 40) * K)
const v3 = a => `vec3(${a.map(x => Number(x).toFixed(4)).join(',')})`, plume = name.startsWith('plume')
const LOOK = { // 太阳朝向、阳光、天光（上、下）、云多密、细节多大
  day: { sun: [-.70, .10, .70], beam: [1.30, 1.22, 1.08], up: [.46, .62, .86], down: [.55, .66, .80], thick: plume ? 26 : 9, detail: plume ? .62 : 1.7, bite: plume ? .115 : .30 },
  dusk: { sun: [.62, .10, .30], beam: [1.75, .98, .92], up: [.62, .36, .74], down: [1.20, .56, .72], thick: plume ? 15 : 8, detail: plume ? .80 : 1.7, bite: plume ? .150 : .30 },
}[when]
const SHADER = `#version 300 es
precision highp float; precision highp sampler3D;
uniform sampler3D shape, puffs; uniform vec2 pixels; out vec4 color;
const vec3 LO = ${v3(lo)}, HI = ${v3(hi)}, SUN = normalize(${v3(LOOK.sun)}); const float D = ${LOOK.detail.toFixed(3)}, BITE = ${LOOK.bite.toFixed(3)}, THICK = ${LOOK.thick.toFixed(1)};
float dense(vec3 p, int fine) {
  vec3 q = (p - LO) / (HI - LO); if (any(lessThan(q, vec3(.002))) || any(greaterThan(q, vec3(.998)))) return 0.;
  float d = -texture(shape, q).r * .5; if (d < -BITE * 1.6) return 0.;
  vec3 e = p / D; d += (texture(puffs, e).r - .46) * BITE * 1.5 + (texture(puffs, e * 2.3 + .37).r - .46) * BITE * .85;
  if (fine > 0) d += (texture(puffs, e.yzx * 5.1 + .71).r - .46) * BITE * .46 + (texture(puffs, e.zxy * 11. + .13).r - .46) * BITE * .22;
  return clamp(d * ${plume ? '26.' : '9.'}, 0., 1.);
}
float dice(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
void main() {
  vec2 px = gl_FragCoord.xy; float F = ${(VIEW.f * K).toFixed(3)}; vec3 ray = normalize(vec3((px.x - ${((VIEW.cx - VIEW.over[0]) * K).toFixed(3)}) / F, 1., (px.y - (pixels.y - ${((VIEW.horizon - VIEW.over[1]) * K).toFixed(3)})) / F));
  vec3 a = (LO - vec3(0., 0., ${(VIEW.height / 1000).toFixed(4)})) / ray, b = (HI - vec3(0., 0., ${(VIEW.height / 1000).toFixed(4)})) / ray, n = min(a, b), f = max(a, b); float t0 = max(max(n.x, n.y), max(n.z, 0.)), t1 = min(f.x, min(f.y, f.z)); if (t1 <= t0) { color = vec4(0.); return; }
  const int N = 230; float st = (t1 - t0) / float(N), t = t0 + st * dice(px), seen = 1.; vec3 sum = vec3(0.); float mu = dot(ray, SUN), glow = .55 + 1.6 * pow(max(mu, 0.), 6.);
  for (int i = 0; i < N && seen > .01; i++, t += st) {
    vec3 at = vec3(0., 0., ${(VIEW.height / 1000).toFixed(4)}) + ray * t; float d = dense(at, 1); if (d < .004) continue;
    float sun = 0., gone = 0.; for (int k = 0; k < 9; k++) { float len = ${(plume ? .010 : .03).toFixed(3)} * pow(1.55, float(k)); gone += len; sun += dense(at + SUN * gone, k < 4 ? 1 : 0) * len; } sun *= THICK * 1.4;
    float up = 0.; for (int k = 0; k < 4; k++) { float len = ${(plume ? .022 : .07).toFixed(3)} * pow(1.8, float(k)); up += dense(at + vec3(0., 0., 1.) * len, 0) * .25; }
    float lit = .78 * exp(-sun) + .30 * exp(-sun * .28) + .12 * exp(-sun * .07); vec3 light = ${v3(LOOK.beam)} * lit * (1. - .30 * exp(-d * 5.)) * (${when === 'dusk' ? 'glow' : '1.'}) + mix(${v3(LOOK.down)} * .42, ${v3(LOOK.up)} * .62, 1. - up) ;
    float hide = 1. - exp(-d * THICK * st * 1.6); sum += light * hide * seen; seen *= 1. - hide;
  }
  float al = 1. - seen; vec3 c = sum / max(al, .001); c = c / (1. + c * .10); c = pow(max(c, 0.), vec3(1. / 2.2)) + (dice(px.yx + 7.) - .5) / 255.; color = vec4(c, al);
}`
const page = `<!doctype html><meta charset="utf-8"><canvas></canvas><script>
window.paint = async () => { const c = document.querySelector('canvas'); c.width = ${w}; c.height = ${h}; const gl = c.getContext('webgl2', { alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true, antialias: false }); gl.getExtension('OES_texture_float_linear')
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, '#version 300 es\\nin vec2 at; void main() { gl_Position = vec4(at, 0., 1.); }'], [gl.FRAGMENT_SHADER, ${JSON.stringify(SHADER)}]]) { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); const bad = gl.getShaderInfoLog(q); if (bad) return bad; gl.attachShader(p, q) }
  gl.linkProgram(p); gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); const at = gl.getAttribLocation(p, 'at'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0)
  const bytes = async f => (await fetch(f)).arrayBuffer(), u = n => gl.getUniformLocation(p, n), set = wrap => { for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_3D, k, gl.LINEAR); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T, gl.TEXTURE_WRAP_R]) gl.texParameteri(gl.TEXTURE_3D, k, wrap) }; gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1)
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_3D, gl.createTexture()); gl.texImage3D(gl.TEXTURE_3D, 0, gl.R16F, ${dims.join(', ')}, 0, gl.RED, gl.FLOAT, new Float32Array(await bytes('shape'))); set(gl.CLAMP_TO_EDGE); gl.uniform1i(u('shape'), 0)
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_3D, gl.createTexture()); gl.texImage3D(gl.TEXTURE_3D, 0, gl.R8, 96, 96, 96, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array(await bytes('puffs'))); set(gl.REPEAT); gl.uniform1i(u('puffs'), 1)
  gl.uniform2f(u('pixels'), ${w}, ${h}); gl.viewport(0, 0, ${w}, ${h}); gl.enable(gl.SCISSOR_TEST); const S = 160; for (let y = 0; y < ${h}; y += S) for (let x = 0; x < ${w}; x += S) { gl.scissor(x, y, S, S); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.finish(); if (x % 640 === 0) await new Promise(d => setTimeout(d, 0)) }
  await fetch('done', { method: 'POST', body: await new Promise(d => c.toBlob(d, 'image/png')) }); return 'ok ' + gl.getError() }
</script>`
const server = createServer((ask, reply) => {
  if (ask.url === '/done') { const all = []; ask.on('data', d => all.push(d)); ask.on('end', () => { writeFileSync(out, Buffer.concat(all)); reply.end() }); return }
  reply.setHeader('content-type', ask.url === '/' ? 'text/html' : 'application/octet-stream'); reply.end(ask.url === '/shape' ? readFileSync(new URL(`cloud_${name}.bin`, DATA)) : ask.url === '/puffs' ? readFileSync(new URL('art/orgs/salvage/out/puffs.bin', ROOT)) : page)
}).listen(0, '127.0.0.1', async () => { const tab = await openPage({ width: 400, height: 300, density: 1 }); await tab.send('Page.navigate', { url: `http://127.0.0.1:${server.address().port}/` }); await tab.until('window.paint'); console.log(name, when, await tab.run('paint()')); await tab.close(); await closeBrowser(); server.close(); process.exit(0) })
