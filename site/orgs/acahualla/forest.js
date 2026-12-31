// 阿卡胡拉的画面，用显卡画：俯瞰的雨林、关系线、白鸟，走近以后的旗和林子。
// 底图拆成太阳、天光、天空三层，再加几张说明图；光照到哪、雾、水、瀑布都在这里当场合成。每层怎么来见 art/orgs/acahualla/forest/layers.py，算式和静帧的 comp.py 同一套。
// 位置都用设计稿像素；view 是窗口里看得见设计稿的哪一块，走近就是把这一块变小。

import { SCENE } from './scene.js'
import { Fall } from './fall.js'

const STRIP = 600                      // 大图分成一条条装，一条多高
export const TRIBES = ['gwill', 'flint', 'senran', 'inam', 'durin']

const FLAT = `#version 300 es
in vec2 at; out vec2 u; void main() { u = vec2(at.x, 1. - at.y); gl_Position = vec4(at * 2. - 1., 0., 1.); }`

const SCENERY = `#version 300 es
precision highp float; in vec2 u; out vec4 colour;
uniform sampler2D sunT, skyT, airT, mapA, mapB, mapC, mapD, mapE, noise, fallT;
uniform vec2 size; uniform vec4 view, frame, lens; uniform vec3 lip, deep; uniform float airH, time, stir, shade, veil, bias; uniform float lit[5], rays[5]; uniform vec4 ray[5]; uniform vec2 beam[5];
float ss(float a, float b, float x) { float t = clamp((x - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
vec2 at(vec2 q) { return (q - frame.xy) / frame.zw; }
float fb(vec2 p) { return texture(noise, p).r * .62 + texture(noise, p * 2.7 + .31).g * .38; }
vec3 lin(vec3 c) { return pow(c, vec3(2.2)) * 2.2; }
vec3 tone(vec3 c) {
  c = max(c, 0.); float L = dot(c, vec3(.21, .72, .07)); c = L + (c - L) * 1.10; vec3 x = max(c, 0.) * 1.18; c = pow(clamp(x * (1. + x / 5.5) / (1. + x * .82), 0., 1.), vec3(1. / 2.2)); c += (c * c * (3. - 2. * c) - c) * .34;
  return c + vec3(-.020, .012, .030) * (1. - ss(0., .55, dot(c, vec3(.3, .6, .1))));
}
void main() {
  vec2 q = view.xy + u * view.zw, p = at(q); float k = lip.z; vec3 A = texture(mapA, p).rgb, B = texture(mapB, p).rgb, C = texture(mapC, p).rgb, D = texture(mapD, p).rgb, E = texture(mapE, p).rgb;
  vec2 W = (q - lip.xy) / k + vec2(790., 600.);                               // 折算成横窗里瀑布跟前的位置
  float Y = max(q.y - lens.z, 3.), d = lens.x * (lens.y - 6.) / Y, m = lens.x / d; vec2 g = vec2((q.x - lens.w) / m, d);          // 这一点落在地上哪里（米）
  // 树叶、旗、湖水：都是挪一点去取原来的图
  vec2 to = q + stir * k * (B.g * vec2(1.5 * sin(time * 1.1 + W.x * .030 + W.y * .017) + .7 * sin(time * 2.1 + W.y * .05), .6 * sin(time * 1.5 + W.x * .041)) + B.b * vec2(1.7 * sin(time * 1.5 - W.y * .085) + .6 * sin(time * 2.6 + W.y * .05), 0.));
  float glint = 0.;
  if (B.r > .02) {
    vec2 n = (texture(noise, g * .016 + time * vec2(.0060, .0095)).rg - .5) * 1.1 + (texture(noise, g * .043 - time * vec2(.0105, .0070)).rg - .5) * .7, s = n * vec2(m * 1.5, m * .55) * stir; to += s * B.r * ss(.45, 1., texture(mapB, at(q + s)).r);
    glint = pow(texture(noise, g * vec2(.36, .13) + n * .35 + time * vec2(.017, .026)).r * texture(noise, g * vec2(.27, .105) - time * vec2(.021, .013)).g, 6.) * 2.6 * B.r * stir * ss(1200., 380., d);
  }
  vec2 t = at(to); vec3 S = texture(sunT, t, bias).rgb; vec4 K = texture(skyT, t, bias);
  S = lin(S); K.rgb = lin(K.rgb);
  vec4 water = texture(fallT, gl_FragCoord.xy / size);                          // 瀑布：fall.js 画好的水盖在崖上
  if (water.a > .004) { vec3 w = water.rgb / water.a, tint = mix(vec3(1.), vec3(.34, .80, .82), w.b); S = mix(S, mix(vec3(1.03, .99, .90), vec3(.74, .84, .90), shade) * tint * w.r * w.r * 2.2, water.a); K.rgb = mix(K.rgb, mix(vec3(.86, 1.01, 1.13), vec3(.80, 1.04, 1.26), shade) * tint * w.g * w.g * 1.4, water.a); }
  // 云影：平时一片片慢慢走；点了人，从右上角盖过来，只留下和他有关的几处
  float clear = 1. - ss(.54, .68, fb((g + time * vec2(7., -2.) * stir) / 2640.)), calm = max(clear * (1. - .85 * C.b), D.r), kept = max(max(D.g * lit[0], D.b * lit[1]), max(E.r * lit[2], max(E.g * lit[3], E.b * lit[4])));
  float sw = ss(0., 1., (shade * 1.75 - (1. - p.x) * .72 - p.y * .28 - .16 - (fb(W / 5200.) - .5) * .3) / .36), sun = mix(calm, kept, sw);
  vec3 im = S * (mix(.10, .03, sw) + mix(.90, .97, sw) * sun) + K.rgb * (.80 + .20 * sun) * mix(1., mix(.46, 1., sun), sw); im += glint * vec3(1., .98, .90) * (.12 + .88 * sun) * mix(1., .5, sw);
  im = mix(im, vec3(.367, .674, .823) * mix(vec3(1.), vec3(.24, .32, .38), sw), A.r);
  // 峡谷里的水雾：水砸到底激起来的，一团团往上翻，迎着天光的一面亮、背面沉；瀑布口溅起来的一层薄雾
  vec2 M = W / vec2(760., 640.); float s1 = texture(noise, M * .55 + vec2(.0012, .0085) * time).r; vec2 roll = vec2(s1 - .5, .5 - s1) * .07, q2 = M * 1.25 + roll + vec2(-.0025, .024) * time, q3 = M * 2.9 + roll * 2.4 + vec2(.006, .072) * time;
  float s2 = texture(noise, q2).g, s3 = texture(noise, q3).r, n = s1 * .46 + s2 * .34 + s3 * .20, relief = (s2 - texture(noise, q2 + vec2(-.018, -.030)).g) * 1.5 + (s3 - texture(noise, q3 + vec2(-.022, -.036)).r) * .8;
  float mist = max(ss(.10, .76, A.g + (n - .5) * .50), exp(-pow((W.x - 770.) / 290., 2.) - pow((W.y - 930.) / 170., 2.)) * ss(.20, .55, n + .1)) * ss(.0, .10, A.g + .10 * ss(800., 900., W.y));
  im = mix(im, mix(vec3(.52, .67, .76), vec3(.99, 1.06, 1.07), clamp(.50 + relief * .55 + (n - .5) * .75 + .30 * ss(.45, .95, A.g), 0., 1.)) * mix(vec3(.92), vec3(.30, .38, .44), sw) * (1. - .34 * exp(-pow((W.x - 727.) / 150., 2.) - pow((W.y - 806.) / 74., 2.))), .93 * mist);          // 石柱背后的雾照不到光，沉一点，“际崖城”那两行字也就托得住
  float spray = exp(-pow((W.x - 790.) / 260., 2.) - pow((W.y - 585.) / 60., 2.)) * ss(.34, .92, fb(vec2(W.x / 980. + time * .004, W.y / 700. + time * .014 * stir))) * .40 * K.a; im = mix(im, vec3(1.0, 1.06, 1.06) * mix(1.1, .55, sw), spray);
  vec3 air = lin(texture(airT, vec2((q.x + sin(time * .013) * 10. * k * stir * ss(6., 90., lens.z - q.y) - frame.x) / frame.z, clamp((q.y - frame.y) / airH, .002, .998))).rgb); float L = dot(air, vec3(.3333));
  air *= mix(vec3(1.), vec3(.105, .155, .205) + .15 * ss(.75, 1.45, L), sw); im = mix(air, im, K.a);
  float R = length(W - vec2(860.)), b = clamp((R - 172.) / 26., 0., 1.); vec3 hue = vec3(ss(.35, 1., b) + .35 * ss(.18, 0., b), exp(-pow((b - .5) / .26, 2.)), ss(.62, .05, b)); im += hue * exp(-pow((R - 185.) / 9.5, 2.)) * ss(860., 780., W.y) * ss(640., 720., W.y) * ss(1010., 960., W.x) * mix(.20, .04, sw) * sun;
  im += vec3(1., .888, .624) * exp(-pow((u.x * 1440. + 60.) / 900., 2.) - pow((u.y * 900. + 40.) / 560., 2.)) * .16 * mix(1., .21, sw);
  float light = 0.;                                                           // 光柱：落在有关系的那几处
  for (int i = 0; i < 5; i++) { if (rays[i] <= 0.) continue; vec2 o = q - ray[i].xy; float al = dot(o, ray[i].zw), ac = dot(o, vec2(-ray[i].w, ray[i].z)), wd = beam[i].y * (1. - .28 * clamp(al / beam[i].x, 0., 1.6)); light += exp(-pow(abs(ac / wd), 3.)) * ss(-26. * k, 60. * k, al) * ss(300. * k, 40. * k, al) * (.35 + .95 * ss(.38, .66, fb(vec2(ac / k / 104. + float(i) * .37, al / k / 7200. + time * .004 * stir)))) * rays[i]; }
  im += vec3(1., .855, .540) * min(light, .62) * .52 * sw;
  im *= 1. - .20 * ss(.55, 1.15, length((u - vec2(.5, .46)) * vec2(1.25, 1.1)) * 1.5);
  vec3 c = tone(im); c += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 200.; colour = vec4(mix(c, deep, veil), 1.);
}`

// 一条关系线：干笔刷过去，几十根毛各走各的，断断续续，收笔散开
const STROKE = `#version 300 es
in vec4 way; in vec2 more; uniform vec4 view; uniform float wide; out float d, o; void main() { d = more.x; o = more.y * wide * 1.9; vec2 q = way.xy + way.zw * o, p = (q - view.xy) / view.zw * 2. - 1.; gl_Position = vec4(p.x, -p.y, 0., 1.); }`
const DRY = `#version 300 es
precision highp float; in float d, o; out vec4 colour; uniform float wide, size, seed, alpha; uniform vec2 reach;
float h(float k) { return fract(sin(k * 127.1) * 43758.5453); } float soft(float x) { float i = floor(x), f = x - i; return mix(h(i), h(i + 1.), f * f * (3. - 2. * f)); }
void main() {
  float W = wide * (.80 + .34 * soft(d / 46. + seed * 9.)) * min(1., .45 + d / 26.) * (1. - .30 * max(0., (d - size + min(60., size * .4)) / min(60., size * .4))), n = floor(wide * 1.6 + .5), x = o / (W * .5), j = clamp(floor((x * .5 + .5) * n), 0., n - 1.), edge = abs((j + .5) / n * 2. - 1.);
  float dry = .17 + .30 * edge * edge + .30 * (d / size) * (d / size), ink = soft(d / 24. + j * 13.7 + seed) * .55 + soft(d / 90. + floor(j / 3.) * 7.1 + seed * 3.) * .45, tip = h(seed + j * 5.9) * min(10. + 26. * edge, size * .16);
  float head = h(seed + j * 3.3) * min(10. * (1. + edge), size * .10), a = smoothstep(-.07, .05, ink - dry) * smoothstep(1., 1. - 1.6 / W, abs(x)) * smoothstep(0., 3., d - reach.x - head) * smoothstep(0., 3., reach.y - tip - d);
  float cell = floor(d / 9.), r = h(cell * 3.7 + seed); if (r < .30) { vec2 dot_ = vec2((cell + .2 + .6 * h(cell + seed * 2.)) * 9., (h(cell * 1.9 + seed) < .5 ? -1. : 1.) * wide * (.60 + .30 * h(cell * 5.1 + seed))); float big = .4 + 1.0 * pow(h(cell * 8.8 + seed), 3.); a = max(a, smoothstep(big + .5, big - .3, length(vec2(d, o) - dot_)) * step(reach.x + 12., dot_.x) * step(dot_.x, reach.y - 20.)); }
  float c = h(seed * 7. + j * 1.9); vec3 red = c < .22 ? vec3(.72, .086, .039) : c > .80 ? vec3(1., .416, .271) : c > .5 ? vec3(.941, .227, .118) : vec3(.878, .165, .071);
  float shadow = exp(-pow(o / (wide * .95), 2.)) * .40 * smoothstep(0., 26., d - reach.x - 6.) * smoothstep(0., 30., reach.y - 10. - d); float all = a + shadow * (1. - a); colour = vec4(red * a + vec3(.01, .08, .07) * shadow * (1. - a), all) * alpha;
}`

const FLOCK = `#version 300 es
in vec2 at; in vec4 spot; in vec2 more; uniform vec4 view; out vec2 q; out float flap, seen; void main() { q = at; flap = more.x; seen = more.y; float c = cos(spot.w), s = sin(spot.w); vec2 w = spot.xy + mat2(c, s, -s, c) * at * spot.z, p = (w - view.xy) / view.zw * 2. - 1.; gl_Position = vec4(p.x, -p.y, 0., 1.); }`
const BIRD = `#version 300 es
precision highp float; in vec2 q; in float flap, seen; out vec4 colour; uniform float dim;
float line(vec2 p, vec2 a, vec2 b, float r, float e) { vec2 v = b - a; float t = clamp(dot(p - a, v) / dot(v, v), 0., 1.); return length(p - a - v * t) - mix(r, e, t); }
void main() { vec2 p = vec2(abs(q.x), q.y); vec2 elbow = vec2(.40, -.34 * flap - .05), tip = vec2(.93, .30 * flap - .02); float d = min(line(p, vec2(0.), elbow, .085, .065), line(p, elbow, tip, .065, .012)); d = min(d, line(p, vec2(0., -.05), vec2(0., .20), .075, .03)); float a = smoothstep(.045, -.02, d) * seen; colour = vec4(mix(vec3(.96, .98, .98), vec3(.40, .52, .60), dim) * a, a); }`

const PICTURE = `#version 300 es
in vec2 at; uniform vec4 rect; out vec2 u; void main() { u = at; vec2 p = (rect.xy + at * rect.zw) * 2. - 1.; gl_Position = vec4(p.x, -p.y, 0., 1.); }`
const SHOWN = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D picture; uniform float alpha, solid; out vec4 colour; void main() { vec4 c = texture(picture, u); float a = mix(c.a, 1., solid) * alpha; colour = vec4(c.rgb * a, a); }`
// 挂着的旗：越往下晃得越开，树影在布上慢慢挪。杆子那一截不动
const CLOTH = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D picture, noise; uniform float alpha, time, stir, gust; out vec4 colour;
void main() {
  vec2 p = u * vec2(700., 812.); float A = smoothstep(64., 780., p.y) * stir; A = A * (1. + 2.2 * gust) + smoothstep(64., 800., p.y) * gust * .6;
  vec2 s = A * vec2(4.6 * sin(p.y * .0105 - time * 1.05) + 2.0 * sin(p.y * .024 + p.x * .007 - time * 1.8), 1.6 * sin(p.x * .019 + time * 1.2)); vec4 c = texture(picture, (p - s) / vec2(700., 812.));
  float fold = cos(p.x * .021 + p.y * .0075 - time * 1.35) * .045 * A, leaf = (texture(noise, p / 1900. + vec2(sin(time * .55), cos(time * .43)) * .010 + .4).r - .5) * .26 * smoothstep(60., 110., p.y) * stir;
  c.rgb *= 1. + fold + leaf; float a = c.a * alpha; colour = vec4(c.rgb * a, a);
}`
const VEIL = `#version 300 es
precision highp float; uniform vec4 paint; out vec4 colour; void main() { colour = vec4(paint.rgb * paint.a, paint.a); }`

function build(gl, vertex, fragment) {
  const made = gl.createProgram()
  for (const [kind, text] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(kind)
    gl.shaderSource(shader, text)
    gl.compileShader(shader)
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(shader))
    gl.attachShader(made, shader)
  }
  gl.linkProgram(made)
  const at = {}
  for (let i = gl.getProgramParameter(made, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i -= 1) {
    const { name } = gl.getActiveUniform(made, i)
    at[name.replace('[0]', '')] = gl.getUniformLocation(made, name)
  }
  return { made, at }
}

/** 两份四层叠起来的噪声，左右上下都接得上。种子固定，每次打开一样；一行一行算，只算一次 */
let noise = null
function speckle(size) {
  let seed = 11
  const next = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  const soft = t => t * t * (3 - 2 * t)
  const data = new Uint8Array(size * size * 2)
  for (let part = 0; part < 2; part += 1) {
    const total = new Float32Array(size * size)
    for (const [cells, much] of [[8, .5], [16, .26], [32, .15], [64, .09]]) {
      const grid = Float32Array.from({ length: cells * cells }, next)
      const span = size / cells
      const ramp = Float32Array.from({ length: span }, (_, i) => soft(i / span))
      const row = new Float32Array(cells + 1)
      for (let y = 0; y < size; y += 1) {
        const [top, down, b] = [Math.floor(y / span) * cells, (Math.floor(y / span) + 1) % cells * cells, ramp[y % span]]
        for (let i = 0; i <= cells; i += 1) row[i] = (grid[top + i % cells] * (1 - b) + grid[down + i % cells] * b) * much
        for (let i = 0, at = y * size; i < cells; i += 1) for (let x = 0; x < span; x += 1, at += 1) total[at] += row[i] + (row[i + 1] - row[i]) * ramp[x]
      }
    }
    for (let i = 0; i < total.length; i += 1) data[i * 2 + part] = 255 * Math.min(1, Math.max(0, (total[i] - .5) * 1.6 + .5))
  }
  return data
}

export class Forest {
  /** 没有显卡画布就返回 null，界面改用整张现成图。ready 在图取到以后叫 */
  static create(canvas, ready) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' })
    return gl ? new Forest(canvas, gl, ready) : null
  }

  constructor(canvas, gl, ready) {
    Object.assign(this, { canvas, gl, ready, sets: new Map(), mode: null, cloth: new Map() })
    this.programs = Object.fromEntries(Object.entries({ scene: [FLAT, SCENERY], stroke: [STROKE, DRY], flock: [FLOCK, BIRD], picture: [PICTURE, SHOWN], cloth: [PICTURE, CLOTH], veil: [PICTURE, VEIL] }).map(([name, [v, f]]) => [name, build(gl, v, f)]))
    this.box = this.buffer([0, 0, 1, 0, 0, 1, 1, 1])
    this.wide = this.buffer([-1, -1, 1, -1, -1, 1, 1, 1])
    this.herd = this.buffer(null)
    this.flat = Object.fromEntries(['scene', 'picture', 'cloth', 'veil'].map(name => [name, this.array(name, { at: [this.box, 2] })]))
    this.flat.flock = this.array('flock', { at: [this.wide, 2], spot: [this.herd, 4, 24, 0, 1], more: [this.herd, 2, 24, 16, 1] })
    this.noise = this.grain()
    this.fall = new Fall(gl, build)
    canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); this.lost = true; if (!this.gone) this.onLost?.() })
  }

  buffer(values) {
    const { gl } = this
    const buffer = gl.createBuffer()
    if (values) {
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(values), gl.STATIC_DRAW)
    }
    return buffer
  }

  /** 一组顶点。parts：{ 名字: [缓冲, 几个数一组, 隔多少字节, 从哪开始, 每个实例走一格吗] } */
  array(program, parts) {
    const { gl } = this
    const array = gl.createVertexArray()
    gl.bindVertexArray(array)
    for (const [name, [buffer, size, stride = 0, from = 0, each = 0]] of Object.entries(parts)) {
      const at = gl.getAttribLocation(this.programs[program].made, name)
      if (at < 0) continue
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
      gl.enableVertexAttribArray(at)
      gl.vertexAttribPointer(at, size, gl.FLOAT, false, stride, from)
      gl.vertexAttribDivisor(at, each)
    }
    gl.bindVertexArray(null)
    return array
  }

  texture(source, { mip = false, tile = false, format = 'RGBA8', layout = 'RGBA', size = null } = {}) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1)
    if (size) gl.texImage2D(gl.TEXTURE_2D, 0, gl[format], ...size, 0, gl[layout], gl.UNSIGNED_BYTE, source)
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl[format], gl[layout], gl.UNSIGNED_BYTE, source)
    if (mip) gl.generateMipmap(gl.TEXTURE_2D)
    const edge = tile ? gl.REPEAT : gl.CLAMP_TO_EDGE
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, edge], [gl.TEXTURE_WRAP_T, edge]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    return texture
  }

  /** 接得上边的软噪声：云影、水雾、水波、树影都从它取 */
  grain() {
    noise ??= speckle(256)
    return this.texture(noise, { size: [256, 256], format: 'RG8', layout: 'RG', tile: true, mip: true })
  }

  /** 排队：每帧按 6 毫秒预算分批往显卡里装，既不卡动画，也不把几十条硬拖成半秒 */
  turn() {
    return (this.queue = (this.queue ?? Promise.resolve()).then(() => {
      if (this.frameStart && performance.now() - this.frameStart < 6) return
      return new Promise(done => {
        const go = () => { this.frameStart = performance.now(); done() }
        if (document.hidden) setTimeout(go, 0)
        else requestAnimationFrame(go)
      })
    }))
  }

  async take(name, options) {
    const answer = await fetch(new URL(`img/${name}.webp`, import.meta.url))
    if (!answer.ok) throw new Error(`${answer.status} ${name}`)
    const picture = await createImageBitmap(await answer.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })
    const { gl } = this
    const { width, height } = picture
    let texture = null
    for (let y = 0; y < height; y += STRIP) {
      await this.turn()
      if (this.gone || this.lost) return null
      if (!texture) {
        if (height <= STRIP) { texture = this.texture(picture, options); break }
        texture = this.texture(null, { ...options, mip: false, size: [width, height] })
      }
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.pixelStorei(gl.UNPACK_SKIP_ROWS, y)
      gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, width, Math.min(STRIP, height - y), gl.RGBA, gl.UNSIGNED_BYTE, picture)
      gl.pixelStorei(gl.UNPACK_SKIP_ROWS, 0)
    }
    if (height > STRIP && options?.mip) {
      await this.turn()
      if (this.gone || this.lost) return null
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.generateMipmap(gl.TEXTURE_2D)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    }
    picture.close()
    return texture
  }

  resize(width, height, density, mode) {
    const limit = Math.min(density, Math.sqrt(6.2e6 / (width * height)))          // 很大的窗口降一点清晰度，别拖慢
    const [w, h] = [Math.round(width * limit), Math.round(height * limit)]
    this.mode = mode
    if (this.canvas.width !== w || this.canvas.height !== h) Object.assign(this.canvas, { width: w, height: h })
    const fine = w / SCENE[mode].size[0] > 1.15 ? '2x' : '1x'
    const have = this.sets.get(mode)?.fine
    if (have !== '2x' && have !== fine) this.fetch(mode, fine).catch(error => { if (!this.gone) { console.error('阿卡胡拉的图没取到', error); this.onLost?.() } })
  }

  async fetch(mode, fine) {
    const set = { ...(this.sets.get(mode) ?? {}), fine }
    this.sets.set(mode, set)
    this.leafy ??= this.take('leaves', { mip: true })
    this.foamy ??= this.take('foam', { mip: true, tile: true }).then(height => { if (height) this.fall.bake(height) })
    const old = set.done
    const names = ['sunT', 'skyT', ...(old ? [] : ['airT', 'mapA', 'mapB', 'mapC', 'mapD', 'mapE', 'mapF'])]
    const file = { sunT: `sun-${fine}`, skyT: `sky-${fine}`, airT: 'air', mapA: 'a', mapB: 'b', mapC: 'c', mapD: 'd', mapE: 'e', mapF: 'f' }
    const [leaves, , ...layers] = await Promise.all([this.leafy, this.foamy, ...names.map(name => this.take(`${mode}-${file[name]}`, { mip: name === 'sunT' || name === 'skyT' }))])
    if (this.gone || this.lost || this.sets.get(mode) !== set) return
    this.leaves = leaves
    names.forEach((name, i) => { if (set[name]) this.gl.deleteTexture(set[name]); set[name] = layers[i] })
    set.done = true
    this.ready()
  }

  /** 档案用的：林子的底、他那一族的旗。用到才取 */
  hang(key, mode) {
    for (const name of [`flag-${key}`, `jungle-${mode}`]) {
      if (this.cloth.has(name)) continue
      this.cloth.set(name, null)
      this.take(name, { mip: true }).then(texture => { if (texture) { this.cloth.set(name, texture); this.ready() } }).catch(error => { this.cloth.delete(name); if (!this.gone) console.error('旗没取到', error) })
    }
  }

  /** 五面旗一面接一面取，不和别的抢 */
  stock(mode) {
    this.stocked ??= TRIBES.reduce((before, key) => before.then(() => (this.gone ? null : new Promise(done => { this.hang(key, mode); setTimeout(done, 350) }))), Promise.resolve())
  }

  hung(key, mode) {
    return Boolean(this.cloth.get(`flag-${key}`) && this.cloth.get(`jungle-${mode}`))
  }

  get loaded() {
    return Boolean(this.sets.get(this.mode)?.done)
  }

  /** 一条线的走法：points 是设计稿像素。返回这一条自己的顶点 */
  thread(points) {
    const values = []
    let walked = 0
    points.forEach(([x, y], i) => {
      const [a, b] = [points[Math.max(0, i - 1)], points[Math.min(points.length - 1, i + 1)]]
      const long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1
      if (i) walked += Math.hypot(x - points[i - 1][0], y - points[i - 1][1])
      for (const side of [-1, 1]) values.push(x, y, -(b[1] - a[1]) / long, (b[0] - a[0]) / long, walked, side)
    })
    const buffer = this.buffer(values)
    return { buffer, count: points.length * 2, long: walked, array: this.array('stroke', { way: [buffer, 4, 24, 0], more: [buffer, 2, 24, 16] }) }
  }

  cut(thread) {
    this.gl.deleteVertexArray(thread.array)
    this.gl.deleteBuffer(thread.buffer)
  }

  use(name, textures = {}) {
    const { gl } = this
    const program = this.programs[name]
    gl.useProgram(program.made)
    Object.entries(textures).forEach(([key, texture], i) => {
      gl.activeTexture(gl.TEXTURE0 + i)
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.uniform1i(program.at[key], i)
    })
    return program.at
  }

  /**
   * 画一帧。view 看得见哪一块；shade 云影盖过来几成，lit 五拨人的地方各亮几成，chosen 是谁那一拨；time、stir 动到第几秒、动得几成；
   * lines 每条关系线 { thread, wide, seed, reach, alpha }；veil 盖上底色几成；leaves 开场那圈近叶 { grow, alpha }；
   * file 档案 { seen 林子显出来几成, jungle 林子摆哪, mode, flags: [{ key, rect, alpha, gust }] }，没打开是 null
   */
  draw({ view, shade, lit, chosen, lines, time, stir, veil, leaves, file, deep }) {
    const { gl } = this
    const set = this.sets.get(this.mode)
    if (!set?.done || this.lost) return
    const plan = SCENE[this.mode]
    const covered = file?.seen >= 1 && this.cloth.get(`jungle-${file.mode}`)
    const { width, height } = this.canvas
    const soft = Math.min(1, 1.5 * view[2] / width)                            // 水是软的，画到设计稿的 1.5 倍清楚就够，省显卡
    const fallT = covered ? null : this.fall.draw({ view, frame: plan.frame, lens: plan.lens, time, dusk: shade, light: set.mapF, noise: this.noise, width: Math.round(width * soft), height: Math.round(height * soft) })
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    gl.viewport(0, 0, width, height)
    gl.disable(gl.BLEND)
    if (!covered) {
      const at = this.use('scene', { fallT, sunT: set.sunT, skyT: set.skyT, airT: set.airT, mapA: set.mapA, mapB: set.mapB, mapC: set.mapC, mapD: set.mapD, mapE: set.mapE, noise: this.noise })
      gl.uniform2f(at.size, width, height)
      gl.uniform4f(at.view, ...view)
      gl.uniform4f(at.frame, ...plan.frame)
      gl.uniform4f(at.lens, ...plan.lens)
      gl.uniform3f(at.lip, ...plan.lip)
      gl.uniform3f(at.deep, ...deep)
      const many = lit.reduce((sum, v) => sum + v, 0)
      gl.uniform1fv(at.lit, lit)
      gl.uniform1fv(at.rays, lit.map((v, i) => v * (i === chosen ? .42 : .20) * (many < 2.5 ? 1.25 : 1)))
      gl.uniform4fv(at.ray, plan.rays.flatMap(r => r.slice(0, 4)))
      gl.uniform2fv(at.beam, plan.rays.flatMap(r => r.slice(4)))
      for (const [key, value] of Object.entries({ airH: plan.air, time, stir, shade, veil, bias: -.6 })) gl.uniform1f(at[key], value)
      gl.bindVertexArray(this.flat.scene)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    if (!covered && veil < 1) {
      this.birds(plan, view, time, stir, shade, 1 - veil)
      const shown = lines.filter(line => line.alpha > 0 && line.reach[1] > line.reach[0])
      if (shown.length) {
        const at = this.use('stroke')
        gl.uniform4f(at.view, ...view)
        for (const { thread, wide, seed, reach, alpha } of shown) {
          gl.uniform1f(at.wide, wide)
          gl.uniform1f(at.size, thread.long)
          gl.uniform1f(at.seed, seed)
          gl.uniform1f(at.alpha, alpha * (1 - veil))
          gl.uniform2f(at.reach, reach[0] * thread.long, reach[1] * thread.long)
          gl.bindVertexArray(thread.array)
          gl.drawArrays(gl.TRIANGLE_STRIP, 0, thread.count)
        }
      }
    }
    if (file?.seen > 0) this.near(file, time, stir)
    if (leaves?.alpha > 0 && this.leaves) this.picture(this.leaves, [.5 - leaves.grow / 2, .5 - leaves.grow / 2, leaves.grow, leaves.grow], leaves.alpha)
    if (veil > 0 && (covered || leaves?.alpha > 0)) {
      const at = this.use('veil')
      gl.uniform4f(at.rect, 0, 0, 1, 1)
      gl.uniform4f(at.paint, ...deep, veil)
      gl.bindVertexArray(this.flat.veil)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    gl.disable(gl.BLEND)
  }

  picture(texture, rect, alpha, solid = 0) {
    const { gl } = this
    const at = this.use('picture', { picture: texture })
    gl.uniform4f(at.rect, ...rect)
    gl.uniform1f(at.alpha, alpha)
    gl.uniform1f(at.solid, solid)
    gl.bindVertexArray(this.flat.picture)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  near({ seen, jungle, mode, flags }, time, stir) {
    const { gl } = this
    const back = this.cloth.get(`jungle-${mode}`)
    if (back) this.picture(back, jungle, seen, 1)
    for (const { key, rect, alpha, gust } of flags) {
      const texture = this.cloth.get(`flag-${key}`)
      if (!texture || alpha <= 0) continue
      const at = this.use('cloth', { picture: texture, noise: this.noise })
      gl.uniform4f(at.rect, ...rect)
      for (const [name, value] of Object.entries({ alpha, time, stir, gust })) gl.uniform1f(at[name], value)
      gl.bindVertexArray(this.flat.cloth)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
  }

  /** 白鸟在瀑布前面绕圈：振几下翅，滑一段 */
  birds(plan, view, time, stir, shade, seen) {
    const { gl } = this
    const [x0, y0, k] = plan.lip
    const spots = []
    for (let i = 0; i < 11; i += 1) {
      const far = i > 8
      const a = time * (.10 + .013 * i) * stir * (i % 3 === 1 ? -1 : 1) + i * 2.4
      const out = .72 + (i * .31 % 1) * .6
      const [cx, cy, rx, ry] = far ? [270, -132, 92, 12] : [[96, 74, 150, 34], [-122, 104, 86, 26], [60, 120, 210, 46]][i % 3]
      const beat = time * (5.2 + i * .37) + i * 1.7
      const glide = Math.min(1, Math.max(0, Math.sin(time * .55 + i * 2.1) * 2 + .6))
      const back = Math.sin(a)                                                  // 绕到后面的小一点
      spots.push(x0 + (cx + Math.cos(a) * rx * out) * k, y0 + (cy + (i * .47 % 1 - .5) * 44 + back * ry * out + Math.sin(time * .7 + i) * 5 * stir) * k, (far ? 6.5 : 9.5 + (i % 3) * 1.6) * (1 + .16 * back) * k ** .7, Math.sin(a) * -.22, .35 + .65 * Math.sin(beat) * glide * stir, seen * (far ? .8 : .95))
    }
    const at = this.use('flock')
    gl.uniform4f(at.view, ...view)
    gl.uniform1f(at.dim, shade)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.herd)
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(spots), gl.DYNAMIC_DRAW)
    gl.bindVertexArray(this.flat.flock)
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, spots.length / 6)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
