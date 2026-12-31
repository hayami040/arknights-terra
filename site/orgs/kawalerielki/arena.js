// 赛馆，用显卡画。渲好的光图（亮场、暗场、看台打白光）按灯开多少加起来；大屏、灯带、手机光、光柱、彩纸是现画的，所以能走字、换内容、一处处开关。
// 先按真实亮度画进一张大范围的底，再抽出最亮的糊开当泛光，最后压成屏幕颜色。光图怎么渲、怎么存见 art/orgs/kawalerielki/arena/arena.py、pack.py，压颜色那条曲线和 finish.py 是同一份算式。

import { placesFor } from './place.js'
import { SPOTS } from './spots.js'

const POOLS = 18                       // 同时照着几个人：选中的一位加和他有关的
const BEAMS = 16                       // 亮场十道，追光三道，换人时旧的三道还没灭完
const VIEW = 'uniform vec4 view; vec4 put(vec2 q, float w) { vec2 p = (q - view.xy) / view.zw * 2. - 1.; return vec4(vec2(p.x, -p.y) * w, 0., w); }'
const FLAT = `#version 300 es
in vec2 at; out vec2 u; void main() { u = at; gl_Position = vec4(at * 2. - 1., 0., 1.); }`

const HALL = `#version 300 es
precision highp float; in vec2 u; out vec4 colour;
uniform sampler2D on, off, white, mask, swap, seed, map, spots, beams;
uniform vec4 view, frame; uniform float clock, bright, dark, time, stir, blur;
vec3 cube(vec3 s) { return s * s * s; }
vec3 soft(sampler2D t, vec2 p) {                                           // 推近以后背景虚掉：一圈取样，越近虚得越开
  if (blur < .01) return cube(texture(t, p).rgb);
  vec3 sum = vec3(0.); vec2 r = blur * 13. / frame.zw;
  for (int i = 0; i < 12; i++) { float a = float(i) * 2.399963, d = sqrt((float(i) + .5) / 12.); sum += cube(textureLod(t, p + vec2(cos(a), sin(a)) * d * r, blur * 2.6).rgb); }
  return sum / 12.;
}
void main() {
  vec2 q = view.xy + vec2(u.x, 1. - u.y) * view.zw, p = (q - frame.xy) / frame.zw;
  vec3 m = texture(map, p).rgb;
  // 旗：越往下摆得越开，褶子的明暗跟着走
  float cloth = m.r * stir, fold = sin(q.x * .20 + time * 1.3 + m.r * 2.6) + .6 * sin(q.x * .41 - time * 1.9 + m.r * 4.);
  vec2 w = p + vec2(cloth * fold * 1.5, cloth * abs(fold) * -.5) / frame.zw;
  // 开场：一处处亮，亮起来的那一下过冲一点
  float turn = clock - m.g, lit = smoothstep(0., .035, turn), flash = lit * exp(-max(turn, 0.) * 11.) * .55;
  vec3 b = soft(off, w) * .5, a = soft(on, w) * 2.;
  float house = lit * bright;
  // 观众：每个人自己的快慢，在两种站姿之间来回
  float crowd = texture(mask, p).b, one = texture(seed, p).r;
  float sway = .5 + .5 * sin(time * (1.5 + 3. * fract(one * 7.31)) + one * 211.), change = exp2((texture(swap, p).r - .5) * 4. * smoothstep(.3, .7, sway) * stir * (1. - blur));
  vec3 l = b * max(lit, clock > 0. ? .25 * smoothstep(0., .5, clock) : 0.) * dark + max(a - b, 0.) * house * (1. + flash);
  // 追光照到谁，就从“打白光”那张里取
  vec3 pale = cube(texture(white, w).rgb); l += pale / (1. + pale * 3.2) * texture(spots, u).rgb * 7.2 * lit;          // 白石碑压一压，别过曝
  l *= change;
  l += texture(beams, u).rgb;
  l *= 1. - .62 * blur;
  colour = vec4(l, 1.);
}`

// 软的光：追光的光斑和光柱。边都是虚的，在四分之一大的小图里算，省显卡
const SOFT = `#version 300 es
precision highp float; in vec2 u; layout(location = 0) out vec4 spots; layout(location = 1) out vec4 beams;
uniform sampler2D noise; uniform vec4 view; uniform float time;
uniform vec4 pools[${POOLS}]; uniform vec4 ends[${BEAMS}]; uniform vec4 tints[${BEAMS}]; uniform vec2 widths[${BEAMS}]; uniform int count;
void main() {
  vec2 q = view.xy + vec2(u.x, 1. - u.y) * view.zw; vec3 l = vec3(0.);
  vec3 pool = vec3(0.);
  for (int i = 0; i < ${POOLS}; i++) {
    vec4 s = pools[i]; if (s.w <= 0.) continue;
    vec2 d = (q - s.xy) / vec2(s.z, s.z * .66); float r = dot(d, d); if (r > 5.) continue;
    pool += mix(vec3(.80, .92, 1.), vec3(1., .93, .78), step(.75, s.w)) * s.w * (exp(-r * 1.7) + .55 * smoothstep(1.12, .72, sqrt(r)));
  }
  // 光柱：灯前最亮，被慢慢飘的烟打散
  vec2 v = q * vec2(.0011, .0017); float smoke = texture(noise, v + vec2(time * .006, -time * .004)).r * .6 + texture(noise, v * 2.3 + vec2(-time * .009, -time * .006)).g * .4; smoke = mix(.42, 1.5, smoothstep(.25, .78, smoke));
  for (int i = 0; i < count; i++) {
    vec3 c = tints[i].rgb * tints[i].a; if (c.r + c.g + c.b <= 0.) continue;
    vec2 d = ends[i].zw - ends[i].xy; float n = length(d); d /= n; vec2 e = q - ends[i].xy; float t = dot(e, d) / n; if (t < 0. || t > 1.12) continue;
    float across = abs(e.y * d.x - e.x * d.y) / mix(widths[i].x, widths[i].y, t);
    if (across < 2.2) l += c * exp(-pow(across * 1.22, 2.4)) * min(t * 16., 1.) * clamp((1.06 - t) * 4., 0., 1.) * (.18 + .82 * pow(1. - min(t, 1.), 1.5)) * smoke;
  }
  spots = vec4(pool, 1.); beams = vec4(l, 1.);
}`

const LIT = `#version 300 es
in vec3 at; in vec2 uv; out vec2 u; out vec2 q; ${VIEW}
void main() { u = uv; q = at.xy; gl_Position = put(at.xy, at.z); }`
// 灯带和四家的大屏：图乘上“这里看得见多少”。带子上下两边、屏的缝都在图里
const LED = `#version 300 es
precision highp float; in vec2 u, q; out vec4 colour;
uniform sampler2D face, mask, map; uniform vec4 frame, channel; uniform float slide, power, clock, near, order;
void main() {
  vec2 p = (q - frame.xy) / frame.zw; float seen = mix(dot(texture(mask, p), channel), 1., near);
  float turn = clock - (order < 0. ? texture(map, p).g : order), lit = smoothstep(0., .03, turn) * (turn < .16 ? step(.3, fract(turn * 31.)) * .6 + .4 : 1.);      // 屏通电时闪两下
  vec3 c = texture(face, vec2(u.x + slide, u.y)).rgb; c = pow(c, vec3(2.2));
  colour = vec4(c * power * seen * lit, 0.);
}`
// 吊屏的主屏：城徽、点了谁就是谁；推近以后看得见一颗颗灯珠，再暗下去让位给档案的字
const MAIN = `#version 300 es
precision highp float; in vec2 u, q; out vec4 colour;
uniform sampler2D face, before, mask; uniform vec4 frame; uniform float power, clock, near, swapped, file, order;
void main() {
  vec2 p = (q - frame.xy) / frame.zw; float seen = mix(texture(mask, p).g, 1., near);
  float turn = clock - order, lit = smoothstep(0., .03, turn) * (turn < .16 ? step(.3, fract(turn * 31.)) * .6 + .4 : 1.);
  float wipe = smoothstep(0., .10, swapped * 1.10 - u.y), edge = wipe * (1. - wipe) * 4. * step(.001, swapped) * step(swapped, .999);          // 换画面：一道亮线从上往下刷
  vec3 c = mix(texture(before, u).rgb, texture(face, u).rgb, wipe); c = pow(c, vec3(2.2));
  float side = abs(u.x - .5) * 2.; vec3 page = vec3(.0062, .0060, .0052) + mix(vec3(.060, .002, .004), vec3(.001, .022, .052), step(.5, u.x)) * pow(side, 3.2) * .8;
  c = mix(c * power, page, file) + edge * vec3(.5, .7, .9) * (1. - file);
  vec2 cells = u * vec2(600., 408.), wide = fwidth(cells); float shown = smoothstep(.42, .20, max(wide.x, wide.y)); vec2 g = fract(cells) - .5;
  c *= mix(1., .55 + 1.25 * smoothstep(.46, .22, length(g)), shown * mix(.75, .9, file));
  colour = vec4(c * seen * lit, 0.);
}`
// 吊屏的近景：推近以后盖在首屏那张上，同一个镜头渲的，位置正好对上
const SHELL = `#version 300 es
precision highp float; in vec2 u, q; out vec4 colour; uniform sampler2D face; uniform float amount, power;
void main() { vec4 s = texture(face, u); colour = vec4(s.rgb * s.rgb * s.rgb * power * mix(vec3(1.), vec3(.62, 1.05, 1.35), smoothstep(.93, .99, s.g)), 1.) * s.a * amount; }`

const DOTS = `#version 300 es
in vec4 seed; uniform float time, scale, clock, amount; out float glow; ${VIEW}
void main() {                                                              // 手机：大多亮一会儿灭一会儿，少数是闪光灯，一下就没
  float beat = fract(time * (.05 + .13 * seed.z) + seed.w), flash = step(.86, seed.z);
  glow = mix(smoothstep(0., .06, beat) * smoothstep(.62, .52, beat) * (.45 + .4 * seed.w), exp(-beat * 46.) * 5., flash) * amount * smoothstep(.0, .1, clock - .45 - .3 * seed.w);
  gl_Position = put(seed.xy, 1.); gl_PointSize = max(1.5, scale * mix(3.2, 7., flash));
}`
const DOT = `#version 300 es
precision highp float; in float glow; out vec4 colour;
void main() { float r = length(gl_PointCoord - .5) * 2.; colour = vec4(vec3(.80, .93, 1.) * glow * (exp(-r * r * 5.) * 1.5), 0.); }`

const FLARE = `#version 300 es
in vec2 at; in vec4 lamp; uniform float clock, amount; out vec2 u; out float glow; ${VIEW}
void main() {                                                              // 灯架：光晕和横着拉开的一道
  float turn = clock - lamp.w, lit = smoothstep(0., .02, turn); glow = amount * lit * (1. + 1.6 * exp(-max(turn, 0.) * 9.));
  u = at; gl_Position = put(lamp.xy + at * vec2(190., 58.), 1.);
}`
const FLARED = `#version 300 es
precision highp float; in vec2 u; in float glow; out vec4 colour;
void main() { vec2 p = u * vec2(190., 58.); float r = length(p * vec2(.42, 1.)); vec3 c = vec3(.74, .90, 1.) * (.55 * exp(-r * .17) + .10 * exp(-r * .055)) + vec3(.40, .74, 1.) * .34 * exp(-abs(p.y) * .62) * exp(-abs(p.x) * .021); colour = vec4(c * glow * (1. - smoothstep(.7, 1., max(abs(u.x), abs(u.y)))), 0.); }`

const PAPER = `#version 300 es
in vec2 at; in vec4 seed; in vec4 look; uniform float time, burst, bright; uniform vec4 frame; out vec3 tint; out vec2 u; out float soft, there; ${VIEW}
void main() {                                                              // 彩纸：一张张翻着往下飘；近的少、大、虚
  float close = step(.90, look.w), pace = mix(.030, .055, seed.z) * mix(1., 1.7, close), t = seed.y + time * pace;
  float y = fract(t), turn = floor(t), x = fract(seed.x + turn * .371 + .016 * sin(time * (.5 + seed.w) + seed.z * 40.));
  vec2 c = frame.xy + vec2(x, y * 1.08 - .04) * frame.zw; float spin = time * (1.6 + 3. * seed.w) + seed.x * 60., roll = time * (.7 + seed.z) + seed.y * 40.;
  float big = mix(mix(2., 3.8, seed.w), 11., close); vec2 e = at * vec2(big, big * .62) * vec2(1., abs(cos(spin)) * .9 + .1); e = mat2(cos(roll), sin(roll), -sin(roll), cos(roll)) * e;
  u = at; soft = close; there = burst * mix(.9, .5, close) * smoothstep(0., .06, y) * smoothstep(1., .9, y); tint = look.rgb * (.42 + .75 * abs(sin(spin))) * mix(.10, 1., bright) * mix(1., .55, smoothstep(.35, .9, y));
  gl_Position = put(c + e, 1.);
}`
const PAPERED = `#version 300 es
precision highp float; in vec3 tint; in vec2 u; in float soft, there; out vec4 colour;
void main() { vec2 e = 1. - abs(u); float a = there * mix(smoothstep(0., .12, min(e.x, e.y)), smoothstep(0., .9, min(e.x, e.y)), soft); colour = vec4(tint * a, a); }`

const SPREAD = `#version 300 es
precision highp float; in vec2 u; out vec4 colour; uniform sampler2D from; uniform vec2 step1; uniform float floor1;
void main() { vec3 s = texture(from, u).rgb * .1964; vec2 d = step1; s += (texture(from, u + d * 1.41).rgb + texture(from, u - d * 1.41).rgb) * .2969 + (texture(from, u + d * 3.29).rgb + texture(from, u - d * 3.29).rgb) * .0945 + (texture(from, u + d * 5.18).rgb + texture(from, u - d * 5.18).rgb) * .0104; colour = vec4(min(max(s - floor1, 0.), 9.), 1.); }`
const TONE = `#version 300 es
precision highp float; in vec2 u; out vec4 colour; uniform sampler2D scene, one, two, three; uniform float seen, time; uniform vec3 ground;
vec3 f(vec3 x) { return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
void main() {
  vec3 x = (texture(scene, u).rgb + texture(one, u).rgb * .20 + texture(two, u).rgb * .13 + texture(three, u).rgb * .075) * .72;
  float l = dot(x, vec3(.2126, .7152, .0722)); vec3 y = f(x) * .62 + clamp(x * f(vec3(l)).r / max(l, 1e-5), 0., 1.) * .38;
  y = mix(y * 12.92, 1.055 * pow(max(y, 1e-6), vec3(1. / 2.4)) - .055, step(.0031308, y));
  float m = dot(y, vec3(.30, .59, .11)), k = (m - .042 * sin(6.28318 * (m - .02)) * min(m * 6., 1.)) / max(m, 1e-3); y *= clamp(k, .55, 1.25);
  m = dot(y, vec3(.30, .59, .11)); y = m + (y - m) * 1.05; y += vec3(.004, .008, .016) * clamp(1. - m / .25, 0., 1.);
  vec2 c = (vec2(u.x, 1. - u.y) - vec2(.5, .45)) / vec2(.74, .80); y *= 1. - .26 * clamp(length(c) - .58, 0., 1.);
  y += (fract(sin(dot(gl_FragCoord.xy + fract(time) * 61., vec2(12.9898, 78.233))) * 43758.5453) - .5) * .016;
  colour = vec4(mix(ground, y, seen), 1.);
}`

const build = (gl, vertex, fragment) => {
  const made = gl.createProgram()
  for (const [kind, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(kind)
    gl.shaderSource(shader, source)
    gl.compileShader(shader)
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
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
const FRAME = [1, .955, .88]
const RED = [1, .20, .16]
const BLUE = [.16, .52, 1]
/** 亮场的光柱：从第几架灯、打到哪、多宽、颜色、多亮、晃多大。左右对称 */
const SHAFTS = {
  wide: [[2, [560, 690], 64, FRAME, .15, 26], [3, [660, 760], 84, FRAME, .07, 14], [2, [230, 640], 44, RED, .22, 40], [1, [400, 640], 52, RED, .34, 46], [1, [520, 560], 34, RED, .16, 60]],
  tall: [[2, [330, 700], 60, FRAME, .15, 22], [3, [380, 760], 80, FRAME, .08, 12], [2, [90, 640], 44, RED, .24, 34], [1, [180, 760], 50, RED, .26, 40], [1, [30, 560], 34, RED, .16, 40]],
}
const PAPERS = [[1, .50, .06], [1, .72, .10], [.92, .10, .10], [.12, .42, .92], [.95, .95, .92]]
const LAYERS = ['on', 'off', 'white', 'mask', 'swap', 'seed', 'map']

export class Hall {
  /** 没有显卡画布，或画布存不了大范围的亮度，就返回 null，界面改用一张现成图。ready 在图取到以后叫 */
  static create(canvas, ready) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' })
    return gl?.getExtension('EXT_color_buffer_float') ? new Hall(canvas, gl, ready) : null
  }

  constructor(canvas, gl, ready) {
    Object.assign(this, { canvas, gl, ready, sets: new Map(), buffers: {}, faces: {} })
    gl.getExtension('OES_texture_float_linear')
    this.sharp = gl.getExtension('EXT_texture_filter_anisotropic')
    this.programs = Object.fromEntries(Object.entries({ hall: [FLAT, HALL], soft: [FLAT, SOFT], led: [LIT, LED], main: [LIT, MAIN], shell: [LIT, SHELL], dots: [DOTS, DOT], flare: [FLARE, FLARED], paper: [PAPER, PAPERED], spread: [FLAT, SPREAD], tone: [FLAT, TONE] }).map(([name, [v, f]]) => [name, build(gl, v, f)]))
    this.quad = this.array(this.programs.hall, { at: [2, [0, 0, 1, 0, 0, 1, 1, 1]] })
    canvas.addEventListener('webglcontextlost', () => this.gone || location.reload())
  }

  /** 一组顶点。parts：{ 名字: [几个数一组, 数, 每个实例走一格吗] } */
  array({ made }, parts) {
    const { gl } = this
    const array = gl.createVertexArray()
    gl.bindVertexArray(array)
    for (const [name, [width, values, each]] of Object.entries(parts)) {
      const at = gl.getAttribLocation(made, name)
      if (at < 0) continue
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(values), gl.STATIC_DRAW)
      gl.enableVertexAttribArray(at)
      gl.vertexAttribPointer(at, width, gl.FLOAT, false, 0, 0)
      if (each) gl.vertexAttribDivisor(at, 1)
    }
    return array
  }

  /** 顶点排成的面：[x, y, 远近, u, v] 一个 */
  surface(points) {
    return { array: this.array(this.programs.led, { at: [3, points.flatMap(p => p.slice(0, 3))], uv: [2, points.flatMap(p => p.slice(3))] }), count: points.length }
  }

  texture(source, { grey = false, nearest = false, wrap = false, into = null } = {}) {
    const { gl } = this
    const texture = into ?? gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1)
    gl.texImage2D(gl.TEXTURE_2D, 0, grey ? gl.R8 : gl.RGBA8, grey ? gl.RED : gl.RGBA, gl.UNSIGNED_BYTE, source)
    if (!nearest) gl.generateMipmap(gl.TEXTURE_2D)
    const edge = wrap ? gl.REPEAT : gl.CLAMP_TO_EDGE
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, nearest ? gl.NEAREST : gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, nearest ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_WRAP_S, edge], [gl.TEXTURE_WRAP_T, edge]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    if (this.sharp && !nearest) gl.texParameterf(gl.TEXTURE_2D, this.sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8)
    return texture
  }

  /** 排队：每帧按 6 毫秒预算分批往显卡里装，既不卡动画，也不白等整帧 */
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
    await this.turn()
    if (this.gone) return null
    const texture = this.texture(picture, options)
    picture.close()
    return texture
  }

  /** mode 横窗或竖窗；view 不推近时窗口里看得见设计稿的哪一块 [左, 上, 宽, 高]；end 推到吊屏跟前以后的那一块 */
  resize(width, height, density, { mode, view, end }) {
    const { gl } = this
    const limit = Math.min(density, Math.sqrt(6.2e6 / (width * height)))          // 很大的窗口降一点清晰度，别拖慢
    Object.assign(this, { mode, view, end, scale: width * limit / view[2] })
    const [w, h] = [Math.round(width * limit), Math.round(height * limit)]
    if (this.canvas.width !== w || this.canvas.height !== h) {
      this.canvas.width = w
      this.canvas.height = h
      for (const buffer of Object.values(this.buffers)) { gl.deleteFramebuffer(buffer.frame); gl.deleteTexture(buffer.texture) }
      const make = (bw, bh) => {
        const texture = gl.createTexture()
        gl.bindTexture(gl.TEXTURE_2D, texture)
        gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, Math.max(1, bw), Math.max(1, bh))
        for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
        const frame = gl.createFramebuffer()
        gl.bindFramebuffer(gl.FRAMEBUFFER, frame)
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0)
        return { texture, frame, size: [Math.max(1, bw), Math.max(1, bh)] }
      }
      this.buffers = { scene: make(w, h), light: make(Math.round(w / 4), Math.round(h / 4)) }
      const second = make(Math.round(w / 4), Math.round(h / 4))          // 光斑和光柱一遍画完，分在两张里
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.buffers.light.frame)
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, second.texture, 0)
      gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1])
      this.buffers.beams = second
      for (const [name, part] of [['one', 4], ['two', 12], ['three', 36]]) for (const way of ['a', 'b']) this.buffers[name + way] = make(Math.round(w / part), Math.round(h / part))
    }
    if (!this.sets.has(mode)) this.fetch(mode).catch(error => { if (!this.gone) console.error('卡瓦莱利亚基的图没取到', error) })
  }

  async fetch(mode) {
    const set = { done: false }
    this.sets.set(mode, set)
    const { far, near } = placesFor(mode)
    const { frame } = placesFor(mode).shot
    Object.assign(set, {
      frame: [frame[0], frame[1], frame[2] - frame[0], frame[3] - frame[1]],
      ribbons: far.ribbon.map(([points, pace]) => ({ ...this.surface(points), pace })), blocks: this.surface(far.blocks),
      screens: Object.fromEntries(Object.entries(far.screens).map(([key, points]) => [key, this.surface(points)])),
      near: Object.fromEntries(Object.entries(near).map(([key, points]) => [key, this.surface(points)])),
    })
    const { lamps, phones, shell } = SPOTS[mode]
    set.lamps = lamps
    set.shell = this.surface([[0, 3], [2, 3], [0, 1], [0, 1], [2, 3], [2, 1]].map(([x, y]) => [shell[x], shell[y], 1, x ? 1 : 0, y === 3 ? 1 : 0]))
    let roll = 11
    const random = () => (roll = roll * 16807 % 2147483647) / 2147483647          // 每次打开都一样，截图才对得上
    set.phones = { array: this.array(this.programs.dots, { seed: [4, phones.flatMap(([x, y]) => [x, y, random(), random()])] }), count: phones.length }
    set.flares = { array: this.array(this.programs.flare, { at: [2, [-1, -1, 1, -1, -1, 1, 1, 1]], lamp: [4, lamps.flatMap(([x, y, , wide]) => [x, y, wide, .08 + .30 * Math.abs(x - frame[0] - (frame[2] - frame[0]) / 2) / (frame[2] - frame[0])]), true] }), count: lamps.length }
    const papers = Array.from({ length: 170 }, () => [...PAPERS[Math.floor(random() * PAPERS.length)], random()])
    set.papers = { array: this.array(this.programs.paper, { at: [2, [-1, -1, 1, -1, -1, 1, 1, 1]], seed: [4, papers.flatMap(() => [random(), random(), random(), random()]), true], look: [4, papers.flat(), true] }), count: papers.length }
    this.shared ??= Promise.all([this.take('noise', { wrap: true }), this.take('ribbon', { wrap: true }), this.take('blocks', { wrap: true }), this.take('collar'), this.take('small')])
    const [layers, shared, close] = await Promise.all([Promise.all(LAYERS.map(key => this.take(`${mode}-${key}`, { grey: ['swap', 'seed'].includes(key), nearest: key === 'seed' }))), this.shared, this.take(`${mode}-jumbo`)])
    if (this.gone) return
    Object.assign(set, { layers, close, done: true })
    ;[this.noise, this.ribbon, this.blocks, this.collar, this.small] = shared
    this.ready()
  }

  get loaded() {
    return Boolean(this.sets.get(this.mode)?.done && this.faces.main)
  }

  /** 一块屏上放什么：name 是哪一家或 main；picture 是画好的画布 */
  put(name, picture) {
    if (name === 'main' && this.faces.main) [this.faces.main, this.faces.before] = [this.faces.before, this.faces.main]
    this.faces[name] = this.texture(picture, { into: this.faces[name] ?? null })
    if (name === 'main') this.faces.before ??= this.texture(picture)
  }

  /** 推到几成时窗口里是哪一块。放大是匀着来的，中心一路奔着吊屏去 */
  window(zoom) {
    const [x0, y0, w0, h0] = this.view
    const [x1, y1, w1, h1] = this.end
    const most = w0 / w1
    const now = most ** zoom
    const way = (1 - 1 / now) / (1 - 1 / most)
    const [w, h] = [w0 / now, h0 / now]
    return [x0 + w0 / 2 + (x1 + w1 / 2 - x0 - w0 / 2) * way - w / 2, y0 + h0 / 2 + (y1 + h1 / 2 - y0 - h0 / 2) * way - h / 2, w, h]
  }

  use(name, values, textures = {}) {
    const { gl } = this
    const { made, at } = this.programs[name]
    gl.useProgram(made)
    let slot = 0
    for (const [key, texture] of Object.entries(textures)) {
      gl.activeTexture(gl.TEXTURE0 + slot)
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.uniform1i(at[key], slot)
      slot += 1
    }
    for (const [key, value] of Object.entries(values)) {
      if (!at[key]) continue
      if (key === 'count') gl.uniform1i(at[key], value)
      else if (typeof value === 'number') gl.uniform1f(at[key], value)
      else if (['pools', 'ends', 'tints'].includes(key)) gl.uniform4fv(at[key], value)
      else if (key === 'widths') gl.uniform2fv(at[key], value)
      else gl[`uniform${value.length}fv`](at[key], value)
    }
  }

  /**
   * clock 开场走到第几秒（0 到 1.2 之间一处处亮）；seen 整张显出来几成；bright 场灯；dark 暗场的底光；time 走字、烟、观众走到第几秒；
   * zoom 往吊屏推了几成；file 主屏让位给档案几成；swapped 主屏换画面换了几成；houses 四家的屏各多亮；pools、chase 追光照着谁
   */
  draw({ clock, seen, bright, dark, time, stir, zoom, file, swapped, houses, pools, chase, papers }) {
    if (!this.loaded) return
    const { gl, buffers, faces, mode } = this
    const set = this.sets.get(mode)
    const { frame, lamps } = set
    const view = this.window(zoom)
    const [on, off, white, mask, swap, seed, map] = set.layers
    const near = Math.min(1, Math.max(0, (zoom - .30) / .25))
    const fill = new Float32Array(POOLS * 4)
    pools.slice(0, POOLS).forEach((pool, i) => fill.set(pool, i * 4))
    // 光柱：亮场十道慢慢晃，暗场三道都奔着选中的人
    const [ends, tints, widths] = [[], [], []]
    const half = lamps.length / 2
    for (const [lamp, [x, y], wide, colour, power, swing] of SHAFTS[mode]) for (const side of [1, -1]) {
      const middle = placesMiddle[mode]
      const from = lamps.filter(([lx]) => (lx - middle) * side < 0).sort((a, b) => side * (a[0] - b[0]))[Math.min(half, lamp) - 1]
      const phase = time * .23 + lamp * 2.1 + wide
      const reach = middle + side * (x - middle) + Math.sin(phase) * swing * stir
      ends.push(from[0], from[1], reach, y + Math.cos(phase * .7) * swing * .3 * stir)
      tints.push(...(colour === RED && side < 0 ? BLUE : colour), power * bright * Math.min(1, Math.max(0, (clock - .75) / .3)) * (1 - zoom))
      widths.push(5, wide)
    }
    for (const [x0, y0, x1, y1, wide, power] of chase) { ends.push(x0, y0, x1, y1); tints.push(1, .94, .80, power); widths.push(4, wide) }

    gl.disable(gl.BLEND)
    gl.bindVertexArray(this.quad)
    gl.bindFramebuffer(gl.FRAMEBUFFER, buffers.light.frame)
    gl.viewport(0, 0, ...buffers.light.size)
    this.use('soft', { view, time, pools: fill, ends: new Float32Array(ends), tints: new Float32Array(tints), widths: new Float32Array(widths), count: tints.length / 4 }, { noise: this.noise })
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    gl.bindFramebuffer(gl.FRAMEBUFFER, buffers.scene.frame)
    gl.viewport(0, 0, ...buffers.scene.size)
    this.use('hall', { view, frame, clock, bright, dark, time, stir, blur: near * .9 }, { on, off, white, mask, swap, seed, map, spots: buffers.light.texture, beams: buffers.beams.texture })
    gl.bindVertexArray(this.quad)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)

    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE)
    const shine = (part, face, power, { slide = 0, channel = [1, 0, 0, 0], order = -1, close = 0 } = {}) => {
      if (power <= 0) return
      this.use('led', { view, frame, channel, slide, power, clock, near: close, order }, { face, mask, map })
      gl.bindVertexArray(part.array)
      gl.drawArrays(gl.TRIANGLES, 0, part.count)
    }
    const away = 1 - near * .72
    for (const part of set.ribbons) shine(part, this.ribbon, (.20 + 1.12 * bright) * away, { slide: time * part.pace * .0085 })
    shine(set.blocks, this.blocks, (.12 + .78 * bright) * away)
    for (const [key, part] of Object.entries(set.screens)) if (faces[key]) shine(part, faces[key], 1.55 * houses[key] * away)
    if (near < 1) {
      this.use('flare', { view, clock, amount: bright * (1 - near) }, {})
      gl.bindVertexArray(set.flares.array)
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, set.flares.count)
      this.use('dots', { view, time, scale: this.scale, clock, amount: (1 - near) * (.8 + .5 * (1 - bright)) }, {})
      gl.bindVertexArray(set.phones.array)
      gl.drawArrays(gl.POINTS, 0, set.phones.count)
    }
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    if (near > 0) {
      this.use('shell', { view, amount: near, power: 1.6 }, { face: set.close })
      gl.bindVertexArray(set.shell.array)
      gl.drawArrays(gl.TRIANGLES, 0, 6)
    }
    gl.blendFunc(gl.ONE, gl.ONE)
    const own = { channel: [0, 1, 0, 0], close: near }
    shine(set.near.collar, this.collar, 1.45, { ...own, order: .02 })
    shine(set.near.lower, this.ribbon, 1.2, { ...own, order: .05 })
    shine(set.near.small, this.small, 1.2, { ...own, order: .0 })
    this.use('main', { view, frame, power: 1.6, clock, near, swapped, file, order: .03 }, { face: faces.main, before: faces.before, mask })
    gl.bindVertexArray(set.near.main.array)
    gl.drawArrays(gl.TRIANGLES, 0, 6)
    if (papers > 0) {
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
      this.use('paper', { view, time, burst: papers, bright, frame }, {})
      gl.bindVertexArray(set.papers.array)
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, set.papers.count)
    }

    // 泛光：缩小、横着糊、竖着糊，三档大小
    gl.disable(gl.BLEND)
    gl.bindVertexArray(this.quad)
    let from = buffers.scene
    for (const [name, floor] of [['one', .72], ['two', 0], ['three', 0]]) for (const [way, dx, dy] of [['a', 1, 0], ['b', 0, 1]]) {
      const to = buffers[name + way]
      gl.bindFramebuffer(gl.FRAMEBUFFER, to.frame)
      gl.viewport(0, 0, ...to.size)
      this.use('spread', { step1: [dx / to.size[0], dy / to.size[1]], floor1: way === 'a' ? floor : 0 }, { from: from.texture })
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
      from = to
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    this.use('tone', { seen, time: stir ? time : 0, ground: [16 / 255, 18 / 255, 20 / 255] }, { scene: buffers.scene.texture, one: buffers.oneb.texture, two: buffers.twob.texture, three: buffers.threeb.texture })
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}

const placesMiddle = { wide: 720, tall: 410 }
