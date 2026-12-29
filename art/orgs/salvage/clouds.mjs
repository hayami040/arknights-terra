// 云，第二版（2026-12-29）：团块和洞的位置照旧用 fields.py 算好的高低图，换成显卡一步步往下走着算体积光，边上看得清一团一团的。
// Blender 的体积渲染一张要十来分钟，放大还是糊；这个十来秒一张。先跑 fields.py 和 puffs.py。
// 用法：node art/orgs/salvage/clouds.mjs <wide|tall> <cloud_a|cloud_b> 输出.png [宽，默认 4320] [x0,y0,x1,y1 只画一块，0 到 1]
import { createServer } from 'node:http'
import { readFileSync, writeFileSync } from 'node:fs'
import { closeBrowser, openPage } from '../../../tools/site/browser.mjs'
const here = new URL('./', import.meta.url), [,, mode, name, out, wide = 4320, part = '0,0,1,1'] = process.argv
const { cover: [W, H] } = JSON.parse(readFileSync(new URL('stage.json', here)))[mode]
const npy = readFileSync(new URL(`out/${mode}_${name}.npy`, here)), head = npy.readUInt16LE(8) + 10, [rows, cols] = npy.subarray(10, head).toString('latin1').match(/\((\d+), (\d+)\)/).slice(1).map(Number)
const field = new Float32Array(npy.buffer.slice(npy.byteOffset + head)), top = field.reduce((a, b) => Math.max(a, b), 0) * 1.12 + .55
const w = Number(wide), h = Math.round(w * H / W), box = part.split(',').map(Number)
const SHADER = `#version 300 es
precision highp float; precision highp sampler3D;
uniform sampler2D high; uniform sampler3D puffs; uniform vec2 sheet, pixels, from; out vec4 color;
const vec3 SUN = normalize(vec3(.530, .512, .676));
float tall(vec2 p) { return texture(high, vec2(p.x / sheet.x + .5, .5 - p.y / sheet.y)).r; }
float dense(vec3 p, float fine) {
  float h = tall(p.xy), d = h * 1.12 - p.z; if (d < -.42 || p.z < -.05) return 0.;
  vec3 q = p * mat3(.86, .50, .0, -.50, .86, .0, 0., 0., 1.); float body = smoothstep(-.05, .55, h);
  d += (texture(puffs, q / 3.4).r - .42) * mix(.30, .62, body) + (texture(puffs, q / 1.25 + .37).r - .42) * mix(.22, .30, body);
  if (fine > 0.) d += (texture(puffs, q.yzx / .46 + .71).r - .42) * .135 + (texture(puffs, q.zxy / .17 + .13).r - .42) * .050;
  d = min(d, (p.z + .05) * 3.);
  return clamp(d * mix(5., 13., body), 0., 1.);
}
float dice(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
void main() {
  vec2 px = from + vec2(gl_FragCoord.x, gl_FragCoord.y), p = (px / pixels - .5) * sheet;
  const float TOP = ${top.toFixed(2)}, STEP = .024, THICK = 17.; float seen = 1., z = TOP - STEP * dice(px); vec3 sum = vec3(0.);
  for (int i = 0; i < ${Math.ceil((top + .1) / .024)} && seen > .012; i++, z -= STEP) {
    vec3 at = vec3(p, z); float d = dense(at, 1.); if (d < .003) continue;
    float sun = 0., gone = 0.; for (int k = 0; k < 11; k++) { float len = .018 * pow(1.46, float(k)); gone += len; sun += dense(at + SUN * gone, k < 5 ? 1. : 0.) * len; }
    sun *= THICK;
    // 光在云里弹来弹去：一次比一次弱、比一次散，厚的地方才不会死黑
    float lit = .355 * exp(-sun) + .125 * exp(-sun * .30) + .055 * exp(-sun * .085);
    float open = clamp(1. - (tall(at.xy) * 1.12 - z) * .55, .12, 1.), up = 0.;                                          // 天光：上面和四周有多少云挡着，背光的地方才有深浅
    for (int k = 0; k < 5; k++) { float e = float(k) * 1.2566; up += dense(at + vec3(cos(e) * .13, sin(e) * .13, .10), 1.) * .13 + dense(at + vec3(cos(e + .6) * .34, sin(e + .6) * .34, .22), 0.) * .07; }
    vec3 light = vec3(1.10, 1.03, .92) * lit * (1. - .35 * exp(-d * 6.)) + vec3(.120, .245, .440) * (.40 + .60 * open) * (1. - .72 * up);
    float hide = 1. - exp(-d * THICK * STEP); sum += light * hide * seen; seen *= 1. - hide;
  }
  float a = 1. - seen; vec3 c = sum / max(a, .001); c = c / (1. + c * .16) * 1.05;                                      // 最亮的地方慢慢压住，不冲成死白
  c = max(1.055 * pow(max(c, 0.), vec3(.41667)) - .055, 0.) + (dice(px.yx + 7.) - .5) / 255.; color = vec4(c, smoothstep(.0, .97, a));
}`
const page = `<!doctype html><meta charset="utf-8"><canvas></canvas><script>
window.paint = async () => {
  const [w, h, x0, y0, x1, y1] = ${JSON.stringify([w, h, Math.round(box[0] * w), Math.round(box[1] * h), Math.round(box[2] * w), Math.round(box[3] * h)])}, canvas = document.querySelector('canvas'); canvas.width = x1 - x0; canvas.height = y1 - y0
  const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true, antialias: false }); gl.getExtension('OES_texture_float_linear')
  const program = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, '#version 300 es\\nin vec2 at; void main() { gl_Position = vec4(at, 0., 1.); }'], [gl.FRAGMENT_SHADER, ${JSON.stringify(SHADER)}]]) { const q = gl.createShader(t); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) return 'bad ' + gl.getShaderInfoLog(q); gl.attachShader(program, q) }
  gl.linkProgram(program); gl.useProgram(program); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(gl.getAttribLocation(program, 'at'), 2, gl.FLOAT, false, 0, 0)
  const bytes = async f => (await fetch(f)).arrayBuffer(), u = n => gl.getUniformLocation(program, n), soft = (t, wrap) => { for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(t, k, gl.LINEAR); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T, gl.TEXTURE_WRAP_R]) gl.texParameteri(t, k, wrap) }
  gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R32F, ${cols}, ${rows}, 0, gl.RED, gl.FLOAT, new Float32Array(await bytes('high'))); soft(gl.TEXTURE_2D, gl.CLAMP_TO_EDGE); gl.uniform1i(u('high'), 0)
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_3D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage3D(gl.TEXTURE_3D, 0, gl.R8, 96, 96, 96, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array(await bytes('puffs'))); soft(gl.TEXTURE_3D, gl.REPEAT); gl.uniform1i(u('puffs'), 1)
  gl.uniform2f(u('sheet'), ${W}, ${H}); gl.uniform2f(u('pixels'), w, h); gl.uniform2f(u('from'), x0, h - y1); gl.viewport(0, 0, canvas.width, canvas.height); gl.enable(gl.SCISSOR_TEST)
  for (let y = 0; y < canvas.height; y += 240) for (let x = 0; x < canvas.width; x += 240) { gl.scissor(x, y, 240, 240); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.finish(); if (x % 960 === 0) await new Promise(done => setTimeout(done, 0)) }
  const blob = await new Promise(done => canvas.toBlob(done, 'image/png')); await fetch('done', { method: 'POST', body: blob }); return 'ok ' + gl.getError() }
</script>`
const server = createServer((ask, reply) => {
  if (ask.url === '/done') { const all = []; ask.on('data', d => all.push(d)); ask.on('end', () => { writeFileSync(out, Buffer.concat(all)); reply.end() }); return }
  reply.setHeader('content-type', ask.url === '/' ? 'text/html' : 'application/octet-stream'); reply.end(ask.url === '/high' ? npy.subarray(head) : ask.url === '/puffs' ? readFileSync(new URL('out/puffs.bin', here)) : page)
}).listen(0, '127.0.0.1', async () => {
  const tab = await openPage({ width: 400, height: 300, density: 1 }); await tab.send('Page.navigate', { url: `http://127.0.0.1:${server.address().port}/` }); await tab.until('window.paint')
  const began = Date.now(); await tab.run('window.state = null; paint().then(r => { state = r }, e => { state = String(e) }); 1'); await tab.until('window.state', 300000); console.log(await tab.run('state'), out, w, h, (Date.now() - began) / 1000, '秒', tab.problems.join('\n')); await tab.close(); await closeBrowser(); server.close(); server.closeAllConnections()
})
