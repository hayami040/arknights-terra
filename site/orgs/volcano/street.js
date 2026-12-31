// 风情街，用显卡画。底图拆成几层（天、火山烟、街的三种光、说明图），这里叠起来，再加上会动的：水、喷泉、烟、小羊、灯串、树叶。
// 每层怎么来见 art/orgs/volcano/street/layers.py；颜色的算式和静帧同一套，画面以 docs/次级势力/市长家和风情街/静帧/ 为准。
// 位置都用设计稿像素；view 是窗口里看得见设计稿的哪一块，推近就是把这一块变小。

import { SCENE } from './scene.js'

const LAMPS = 18
const SHEEP = [[742, 92, 30], [838, 168, 19], [996, 52, 23], [318, 116, 22], [468, 78, 15], [886, 36, 14], [1190, 66, 17], [690, 44, 13], [1322, 122, 19], [590, 60, 16]]          // 横窗镜头里的位置和大小；竖窗按同一个方向折算
const { fountain: SPRAY } = SCENE

const FLAT = `#version 300 es
in vec2 at; out vec2 u; void main() { u = vec2(at.x, 1. - at.y); gl_Position = vec4(at * 2. - 1., 0., 1.); }`

const SCENERY = `#version 300 es
precision highp float; in vec2 u; out vec4 colour;
uniform sampler2D day, dusk0, dusk1, skyDay, skyDusk, plumeDay, plumeDusk, map, glow, lamps, spray, noise;
uniform vec4 view, frame, lens; uniform vec2 crater; uniform vec3 deep; uniform float sky, unit, dusk, erupt, time, stir, veil, bias;
vec2 at(vec2 q) { return (q - frame.xy) / frame.zw; }
vec2 wind(vec2 p) { return texture(noise, p).rg - .5; }
float net(vec2 p, float t) {                                               // 水底晃的光网
  vec2 q = mod(p, 6.28318) - 250., i = q; float c = 1.;
  for (int n = 0; n < 4; n++) { float s = t * (1. - 3.5 / float(n + 1)); i = q + vec2(cos(s - i.x) + sin(s + i.y), sin(s - i.y) + cos(s + i.x)); c += 1. / length(vec2(q.x / (sin(i.x + s) / .005), q.y / (cos(i.y + s) / .005))); }
  return pow(abs(1.17 - pow(c / 4., 1.4)), 8.);
}
vec4 puff(sampler2D t, vec2 q) { vec2 p = vec2((q.x - frame.x) / frame.z, (q.y - frame.y) / sky); p.y = abs(p.y); vec4 c = texture(t, min(p, vec2(1., .998))); return vec4(c.rgb * c.a, c.a); }
vec4 smoke(sampler2D t, vec2 q, float speed, float far) {                  // 烟往上翻：两份错开半拍，一份走到头时另一份正显着，看不出循环
  vec2 c = (q - crater) / unit; float up = smoothstep(4., 90., -c.y); vec2 way = normalize(vec2(c.x * .9 / (60. + abs(c.y) * .55), -1.)) + wind(q * .0016 / unit + time * .004) * 1.3;
  float a = fract(time * speed), b = fract(a + .5); vec2 go = way * far * unit * up * stir;
  return mix(puff(t, q - go * (a - .5)), puff(t, q - go * (b - .5)), abs(1. - 2. * a));
}
void main() {
  vec2 q = view.xy + u * view.zw, p = at(q); vec3 m = texture(map, p).rgb;
  // 天色从火山口往外漫：离得近的先变
  float far = length((q - crater) * vec2(1., 1.2)) / (max(frame.z, frame.w) * .86), d = smoothstep(0., 1., (dusk * 1.36 - far) / .36), edge = d * (1. - d) * 4. * step(dusk, .999);
  vec2 drift = vec2(sin(time * .021) * 5. * unit * stir, 0.);
  vec3 back = mix(texture(skyDay, at(q + drift)).rgb, texture(skyDusk, at(q + drift)).rgb, d);
  vec4 white = smoke(plumeDay, q, .085, 15.) * (1. - d); back = back * (1. - white.a) + white.rgb;
  if (erupt > 0.) {
    float grown = mix(.42, 1., 1. - pow(1. - erupt, 2.4)), high = clamp((crater.y - q.y) / (crater.y - frame.y) + (texture(noise, q * .004 / unit).r - .5) * .30, 0., 1.);
    vec4 pink = smoke(plumeDusk, crater + (q - crater) / grown, .070, 20.) * smoothstep(high * .8, high * .8 + .2, erupt); back = back * (1. - pink.a) + pink.rgb;
    float hot = exp(-dot((q - crater) / unit / vec2(64., 46.), (q - crater) / unit / vec2(64., 46.))); back += vec3(.42, .20, .16) * hot * sin(min(erupt, 1.) * 3.14159) * .9;
  }
  // 树叶被风吹着，水面晃着：都是挪一点去取原来的图
  vec2 to = q + m.b * stir * unit * vec2(1.5 * sin(time * 1.25 + q.x * .030 + q.y * .016) + .7 * sin(time * 2.2 + q.y * .05), .55 * sin(time * 1.6 + q.x * .041)); float ripple = 0., gleam = 0.;
  if (m.g > .02) {
    float Y = lens.x * (lens.y + 1.) / max(q.y - lens.z, 1.), px = lens.x / Y; vec2 g = vec2((q.x - lens.w) / px, Y);
    vec2 n = wind(g * .052 + time * vec2(.0060, .0095)) * 1.15 + wind(g * .137 - time * vec2(.0105, .0070)) * .75; vec2 s = n * vec2(px * .34, px * .13) * stir; to = q + s * smoothstep(.45, 1., texture(map, at(q + s)).g) * m.g;          // 挪过了岸边、救生圈的，慢慢收回来，边上不起锯齿
    ripple = net(g * .86 + n * 1.3, time * .62 + 11.) * (.25 + .75 * smoothstep(-.10, .22, n.x + n.y)) * m.g * stir; gleam = pow(texture(noise, g * vec2(1.10, .34) + n * .5 + time * vec2(.017, .026)).r * texture(noise, g * vec2(.83, .27) - time * vec2(.021, .013)).g, 5.) * 3.2 * m.g * stir;          // 水面上一粒粒的碎光
  }
  vec2 t = at(to); vec4 sun = texture(day, t, bias); float on = texture(lamps, p).r; vec3 eve = mix(texture(dusk0, t, bias).rgb, texture(dusk1, t, bias).rgb, on), land = mix(sun.rgb, eve, d);
  land += ripple * mix(vec3(.10, .17, .13), vec3(.03, .13, .12), d) + gleam * mix(vec3(.30, .32, .28), vec3(.26, .13, .17), d);
  vec3 c = mix(back, land, sun.a);
  // 喷泉：一格格的循环，前后两格化着走
  float w = lens.x / ${SPRAY.at[1].toFixed(2)}; vec2 f = vec2(((q.x - lens.w) / w - (${SPRAY.at[0].toFixed(2)}) + ${(SPRAY.size[0] / 2).toFixed(2)}) / ${SPRAY.size[0].toFixed(2)}, (${SPRAY.size[1].toFixed(2)} - (lens.y - (q.y - lens.z) / w)) / ${SPRAY.size[1].toFixed(2)});
  if (f == clamp(f, .004, .996)) {
    float k = fract(time / ${SPRAY.span.toFixed(2)}) * ${SPRAY.frames}.; vec2 cell = vec2(${SPRAY.cols}., ${SPRAY.rows}.); vec2 a = vec2(mod(floor(k), cell.x), floor(floor(k) / cell.x)); float l = mod(floor(k) + 1., ${SPRAY.frames}.); vec2 b = vec2(mod(l, cell.x), floor(l / cell.x));
    float wet = mix(texture(spray, (a + f) / cell).r, texture(spray, (b + f) / cell).r, fract(k)) * m.r; c = mix(c, mix(vec3(.933, .969, .988), vec3(.918, .714, .824), d), wet);
  }
  c += edge * vec3(.17, .06, .07);                                         // 天色漫过去的那道边亮一下
  vec2 h = vec2(p.x, clamp(p.y, .003, .997) / 3.); vec3 halo = mix(texture(glow, h).rgb, mix(texture(glow, h + vec2(0., 1. / 3.)).rgb, texture(glow, h + vec2(0., 2. / 3.)).rgb, on), d); c = 1. - (1. - clamp(c, 0., 1.)) * (1. - halo);
  float v = max(length((u - vec2(.5, .49)) / vec2(.70, .733)) - .55, 0.); c *= 1. - .40 * v * sqrt(v);
  c += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 160.;
  colour = vec4(mix(c, deep, veil), 1.);
}`

// 哪几块牌亮着：先在一张很小的图里画软块，上面取来用，牌边上的光自然化开
const LIT = `#version 300 es
in vec2 at; in vec4 box; in vec2 more; uniform vec4 frame; uniform float amount[${LAMPS}]; out vec2 d, own; flat out vec4 shape; flat out vec4 size; flat out float on;
void main() { vec2 half_ = vec2(max(box.z, more.x) + 40., box.z + 20. + more.y * .5 + 40.); vec2 mid = box.xy + vec2(0., more.y * .5 + 3.); d = (at * 2. - 1.) * half_; size = vec4(half_ - 40., 0., 0.); own = mid + d - box.xy; shape = vec4(box.z, more, 0.); on = amount[gl_InstanceID]; vec2 p = (mid + d - frame.xy) / frame.zw; gl_Position = vec4(p.x * 2. - 1., p.y * 2. - 1., 0., 1.); }`
const LAMP = `#version 300 es
precision highp float; in vec2 d, own; flat in vec4 size, shape; flat in float on; uniform float mine; out vec4 colour;
void main() {
  if (mine < .5) { vec2 e = max(abs(d) - size.xy, 0.); colour = vec4(smoothstep(40., 8., length(e)) * on); return; }
  // 第二遍：牌子自己那一块只认自己的灯，旁边亮着的染不上来
  vec2 a = abs(own); float r = shape.x + 5., six = max(a.x - .866 * r, (a.y + a.x * .577 - r) * .866), plate = max(a.x - shape.y - 3., abs(own.y - shape.x - 6. - shape.z * .5) - shape.z * .5 - 3.);
  colour = vec4(on, 0., 0., 1. - smoothstep(-1., 1.5, min(six, plate)));
}`

const PLACE = `uniform vec4 view; vec4 put(vec2 q) { vec2 p = (q - view.xy) / view.zw * 2. - 1.; return vec4(p.x, -p.y, 0., 1.); }
uniform vec4 rope; uniform vec2 sag; uniform float time, stir; vec2 hang(float t) { float b = 4. * t * (1. - t); return mix(rope.xy, rope.zw, t) + vec2(sin(time * .7 + sag.y) * 2.2 * stir * b, b * sag.x * (1. + .012 * stir * sin(time * 1.1 + sag.y * 1.7))); }`
const WIRE = `#version 300 es
in vec2 at; ${PLACE} uniform float wide; uniform vec2 reach; out float side, go;
void main() { float t = mix(reach.x, reach.y, at.x); vec2 a = hang(t), k = normalize(hang(min(t + .01, 1.)) - hang(max(t - .01, 0.)) + 1e-5); side = at.y; go = at.x; gl_Position = put(a + vec2(-k.y, k.x) * at.y * (wide + 1.)); }`
const WIRED = `#version 300 es
precision highp float; in float side, go; uniform float wide, alpha; out vec4 colour;
void main() { float a = (1. - smoothstep(wide / (wide + 1.) - .15, 1., abs(side))) * alpha; colour = vec4(vec3(.133, .071, .122) * a, a); }`
// 一颗灯泡：灯座、玻璃、外面一团晕；mirror 是池水里的倒影，只画在水面上
const BULB = `#version 300 es
in vec2 at; in vec2 own; ${PLACE} uniform vec4 lens; uniform vec2 depth, reach; uniform float size, mirror; out vec2 d, q; out float on;
void main() {
  float t = own.x; vec2 c = hang(t) + vec2(0., size + 1.6); on = smoothstep(0., .012, min(t - reach.x, reach.y - t)) * (.90 + .10 * stir * sin(time * (1.3 + own.y) + own.y * 40.));
  vec2 big = vec2(size * 5.4); if (mirror > 0.) { float Y = mix(depth.x, depth.y, t), z = lens.y - (c.y - lens.z) * Y / lens.x; c.y = lens.z + lens.x * (lens.y + 2.3 + z) / Y; big = vec2(size * 4., size * 9.); }
  d = at * big; q = c + d; gl_Position = put(q);
}`
const LIGHT = `#version 300 es
precision highp float; in vec2 d, q; in float on; out vec4 colour; uniform sampler2D map, noise; uniform vec4 frame; uniform float size, mirror, alpha, time, stir;
void main() {
  float k = on * alpha; if (k <= .002) discard;
  if (mirror > 0.) { vec2 p = (q - frame.xy) / frame.zw; float w = texture(map, p).g; if (w < .02) discard; vec2 r = vec2(q.x * .0052, q.y * .026) + time * vec2(.004, .019) * stir; float n = texture(noise, r).r - .5, x = (d.x + n * size * 5.) / (size * 1.9), y = d.y / (size * 5.), cut = smoothstep(.38, .66, texture(noise, r * vec2(2.6, 1.7) + .31).g); colour = vec4(vec3(1., .66, .36) * exp(-x * x - y * y) * .34 * cut * w * k, 0.); return; }
  float r = length(d) / (size * 5.4), halo = pow(max(1. - r, 0.), 2.4); vec3 c = vec3(1., .62, .30) * halo * .62 * k; float a = 0., e = .8;
  float cap = (1. - smoothstep(1. - e * .5, 1. + e * .5, abs(d.x))) * step(-size - 1.8, d.y) * step(d.y, -size * .6); a = cap * k; c = mix(c, vec3(.133, .071, .122), cap) ;
  float glass = 1. - smoothstep(size - e * .6, size + e * .6, length(d / vec2(.86, 1.08))), core = 1. - smoothstep(size * .56 - e, size * .56 + e, length(d - vec2(0., size * .1)));
  c = mix(c, vec3(1., .824, .478) * k, glass); c = mix(c, vec3(1., .98, .94) * k, core); a = max(a, glass * k); colour = vec4(c, a);
}`
const FLOCK = `#version 300 es
in vec2 at; in vec4 spot; in float which; uniform vec4 view; out vec2 uv; out float a;
void main() { uv = vec2((which + at.x * .5 + .5) / 3., at.y * .5 + .5); a = spot.w; vec2 q = spot.xy + at * spot.z * .5, p = (q - view.xy) / view.zw * 2. - 1.; gl_Position = vec4(p.x, -p.y, 0., 1.); }`
const WOOL = `#version 300 es
precision highp float; in vec2 uv; in float a; uniform sampler2D sheep; out vec4 colour; void main() { vec4 c = texture(sheep, uv); float k = c.a * a; colour = vec4((c.rgb * .86 + vec3(.13, .05, .10)) * k, k); }`
// 走到一块路牌跟前，后面的街虚掉，亮点散成圆斑
const SOFT = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D scene; uniform vec2 texel; uniform float blur, shade; out vec4 colour;
void main() {
  vec2 p = vec2(u.x, 1. - u.y); if (blur < .004) { colour = texture(scene, p); return; }
  vec3 sum = vec3(0.); float all = 0., lod = max(0., log2(blur * 15. * .34));
  for (int i = 0; i < 40; i++) { float a = float(i) * 2.399963, r = sqrt((float(i) + .5) / 40.); vec3 c = textureLod(scene, p + vec2(cos(a), sin(a)) * r * blur * 15. * texel, lod).rgb; c = pow(c, vec3(2.4)); c += max(c - .55, 0.) * 2.2; sum += c; all += 1.; }
  colour = vec4(pow(sum / all, vec3(1. / 2.4)) * mix(1., .80, blur * shade), 1.);
}`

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

export class Street {
  /** 没有显卡画布就返回 null，界面改用整张现成图。ready 在图取到以后叫 */
  static create(canvas, names, ready) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' })
    return gl ? new Street(canvas, gl, names, ready) : null
  }

  constructor(canvas, gl, names, ready) {
    Object.assign(this, { canvas, gl, names, ready, sets: new Map(), mode: null })
    this.programs = Object.fromEntries(Object.entries({ scene: [FLAT, SCENERY], lamp: [LIT, LAMP], wire: [WIRE, WIRED], bulb: [BULB, LIGHT], flock: [FLOCK, WOOL], soft: [FLAT, SOFT] }).map(([name, [v, f]]) => [name, build(gl, v, f)]))
    const box = [0, 0, 1, 0, 0, 1, 1, 1]
    const wide = [-1, -1, 1, -1, -1, 1, 1, 1]
    this.box = this.buffer(box)
    this.wide = this.buffer(wide)
    this.strip = this.buffer(Array.from({ length: 65 }, (_, i) => [i / 64, -1, i / 64, 1]).flat())
    this.flat = { scene: this.array('scene', { at: [this.box, 2] }), soft: this.array('soft', { at: [this.box, 2] }), wire: this.array('wire', { at: [this.strip, 2] }) }
    this.herd = this.buffer(null)
    this.flat.flock = this.array('flock', { at: [this.wide, 2], spot: [this.herd, 4, 20, 0, 1], which: [this.herd, 1, 20, 16, 1] })
    this.noise = this.grain()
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

  /** 接得上边的软噪声：水波、烟、倒影都从它取。种子固定，每次打开一样 */
  grain(size = 128) {
    let seed = 7
    const next = () => (seed = (seed * 16807) % 2147483647) / 2147483647
    const layer = cells => {
      const grid = Array.from({ length: cells * cells }, next)
      return (x, y) => {
        const [u, v] = [x / size * cells, y / size * cells]
        const [i, j] = [Math.floor(u), Math.floor(v)]
        const soft = t => t * t * (3 - 2 * t)
        const [a, b] = [soft(u - i), soft(v - j)]
        const g = (p, q) => grid[(q % cells) * cells + (p % cells)]
        return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b
      }
    }
    const [one, two] = [0, 1].map(() => [[8, .5], [16, .3], [32, .2]].map(([cells, much]) => [layer(cells), much]))
    const data = new Uint8Array(size * size * 2)
    for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) [one, two].forEach((all, k) => { data[(y * size + x) * 2 + k] = 255 * Math.min(1, Math.max(0, (all.reduce((sum, [f, much]) => sum + f(x, y) * much, 0) - .5) * 1.7 + .5)) })
    return this.texture(data, { size: [size, size], format: 'RG8', layout: 'RG', tile: true, mip: true })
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
    if (this.gone || this.lost) return null
    const texture = this.texture(picture, options)
    picture.close()
    return texture
  }

  resize(width, height, density, mode) {
    const { gl } = this
    const limit = Math.min(density, Math.sqrt(6.6e6 / (width * height)))          // 很大的窗口降一点清晰度，别拖慢
    const [w, h] = [Math.round(width * limit), Math.round(height * limit)]
    this.mode = mode
    if (this.canvas.width !== w || this.canvas.height !== h || !this.far) {
      Object.assign(this.canvas, { width: w, height: h })
      if (this.far) { gl.deleteFramebuffer(this.far.frame); gl.deleteTexture(this.far.texture) }
      this.far = null                  // 虚掉时才用得上的那张，用到再建
    }
    const { size: [W], frame } = SCENE[mode]
    this.fine = w / width * (width / W) > 1.12 || density > 1 ? '2x' : '1x'
    if (this.sets.get(mode)?.fine !== '2x' && this.sets.get(mode)?.fine !== this.fine) this.fetch(mode, this.fine).catch(error => { if (!this.gone) { console.error('新汐斯塔的图没取到', error); this.onLost?.() } })
    return frame
  }

  target(w, h, format = 'RGBA8', layout = 'RGBA', mip = false) {
    const { gl } = this
    const texture = this.texture(null, { size: [w, h], format, layout, mip })
    const frame = gl.createFramebuffer()
    gl.bindFramebuffer(gl.FRAMEBUFFER, frame)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0)
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    return { texture, frame, size: [w, h] }
  }

  async fetch(mode, fine) {
    const plan = SCENE[mode]
    const set = { ...(this.sets.get(mode) ?? {}), fine }
    this.sets.set(mode, set)
    const big = { mip: true }
    const grey = { format: 'R8', layout: 'RED' }
    this.shared ??= Promise.all([this.take('fountain', grey), this.take('sheep', big)])
    const names = ['day', 'dusk0', 'dusk1'].map(name => `${mode}-${name}-${fine}`)
    const rest = ['sky-day', 'sky-dusk', 'plume-day', 'plume-dusk', 'map', 'glow'].map(name => `${mode}-${name}`)
    const [shared, ...layers] = await Promise.all([this.shared, ...names.map(name => this.take(name, big)), ...rest.map(name => this.take(name))])
    if (this.gone || this.lost || set.fine !== fine) return
    ;[this.spray, this.sheep] = shared
    const { gl } = this
    ;['day', 'dusk0', 'dusk1', 'skyDay', 'skyDusk', 'plumeDay', 'plumeDusk', 'map', 'glow'].forEach((name, i) => { if (set[name]) gl.deleteTexture(set[name]); set[name] = layers[i] })
    const [f, high, horizon, cx] = plan.lens
    const [, , W, H] = plan.frame
    const [X, Y, Z] = SCENE.crater
    set.crater ??= [cx + f * X / Y, horizon + f * (high - Z) / Y]
    set.unit ??= f / SCENE.wide.lens[0]
    set.lamps ??= this.target(W >> 1, H >> 1, 'R8', 'RED')
    set.where ??= this.array('lamp', { at: [this.box, 2], box: [this.buffer(this.names.flatMap(name => { const s = plan.seats[name]; return [...s.at, s.r, 0] })), 4, 0, 0, 1], more: [this.buffer(this.names.flatMap(name => { const s = plan.seats[name]; return [s.w / 2, s.h] })), 2, 0, 0, 1] })
    set.flock ??= SHEEP.map(([x, y, size]) => [cx + (x - 720) * set.unit, horizon + (y - 360) * set.unit, size * (mode === 'tall' ? .82 : 1)])
    set.done = true
    this.ready()
  }

  /** 每串灯上灯泡挂在哪几处：按弧长匀着排。返回这一串自己的顶点组 */
  string({ p, q, sag, strong }) {
    const length = Math.hypot(q[0] - p[0], q[1] - p[1])
    const at = t => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + sag * length * 4 * t * (1 - t)]
    const walked = [0]
    const points = Array.from({ length: 121 }, (_, i) => at(i / 120))
    for (let i = 1; i <= 120; i += 1) walked.push(walked[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]))
    const total = walked[120]
    const count = Math.max(2, Math.round(total / (strong ? 12 : 15)))
    const spots = []
    for (let i = 0, k = 0; i < count; i += 1) {
      const want = (i + .5) * total / count
      while (walked[k + 1] < want) k += 1
      spots.push((k + (want - walked[k]) / (walked[k + 1] - walked[k])) / 120, (i * .618) % 1)
    }
    const bulbs = this.buffer(spots)
    return { count, bulbs, array: this.array('bulb', { at: [this.wide, 2], own: [bulbs, 2, 0, 0, 1] }) }
  }

  drop(string) {
    const { gl } = this
    gl.deleteVertexArray(string.array)
    gl.deleteBuffer(string.bulbs)
  }

  get loaded() {
    return Boolean(this.sets.get(this.mode)?.done)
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
   * 画一帧。view 看得见哪一块；dusk 天色变了几成，erupt 火山喷起来几成；lamps 每块牌亮几成；time、stir 动到第几秒、动得几成；
   * ropes 每串灯 { string, p, q, sag, strong, depth, reach: [从哪亮到哪], alpha }；veil 盖上底色几成；blur 虚掉几成
   */
  draw({ view, dusk, erupt, lamps, time, stir, ropes, veil, blur, deep }) {
    const { gl } = this
    const set = this.sets.get(this.mode)
    if (!set?.done || this.lost) return
    const plan = SCENE[this.mode]
    const { width, height } = this.canvas
    gl.disable(gl.BLEND)
    // 哪几块牌亮着
    gl.bindFramebuffer(gl.FRAMEBUFFER, set.lamps.frame)
    gl.viewport(0, 0, ...set.lamps.size)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    if (dusk > 0 && lamps.some(Boolean)) {
      const at = this.use('lamp')
      gl.enable(gl.BLEND)
      gl.blendEquation(gl.MAX)
      gl.uniform4f(at.frame, ...plan.frame)
      gl.uniform1fv(at.amount, lamps)
      gl.uniform1f(at.mine, 0)
      gl.bindVertexArray(set.where)
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, LAMPS)
      gl.blendEquation(gl.FUNC_ADD)
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
      gl.uniform1f(at.mine, 1)
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, LAMPS)
      gl.disable(gl.BLEND)
    }
    const soft = blur > 0
    if (soft && !this.far) this.far = this.target(width, height, 'RGBA8', 'RGBA', true)
    gl.bindFramebuffer(gl.FRAMEBUFFER, soft ? this.far.frame : null)
    gl.viewport(0, 0, width, height)
    {
      const at = this.use('scene', { day: set.day, dusk0: set.dusk0, dusk1: set.dusk1, skyDay: set.skyDay, skyDusk: set.skyDusk, plumeDay: set.plumeDay, plumeDusk: set.plumeDusk, map: set.map, glow: set.glow, lamps: set.lamps.texture, spray: this.spray, noise: this.noise })
      gl.uniform4f(at.view, ...view)
      gl.uniform4f(at.frame, ...plan.frame)
      gl.uniform4f(at.lens, ...plan.lens)
      gl.uniform2f(at.crater, ...set.crater)
      gl.uniform3f(at.deep, ...deep)
      for (const [key, value] of Object.entries({ sky: plan.sky, unit: set.unit, dusk, erupt, time, stir, veil, bias: -.6 })) gl.uniform1f(at[key], value)
      gl.bindVertexArray(this.flat.scene)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    if (erupt > .3 && veil < 1) this.sheepUp(set, view, erupt, time, stir, veil)
    const shown = ropes.filter(rope => rope.alpha > 0 && rope.reach[1] > rope.reach[0])
    if (shown.length && veil < 1) this.lights(shown, set, plan, view, time, stir, 1 - veil)
    gl.disable(gl.BLEND)
    if (!soft) return
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    gl.bindTexture(gl.TEXTURE_2D, this.far.texture)
    gl.generateMipmap(gl.TEXTURE_2D)
    const at = this.use('soft', { scene: this.far.texture })
    gl.uniform2f(at.texel, 1 / plan.size[0], width / height / plan.size[0])
    gl.uniform1f(at.blur, blur)
    gl.uniform1f(at.shade, 1 - veil)
    gl.bindVertexArray(this.flat.soft)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  /** 小羊：火山喷起来以后从远处飘上来，慢慢往上走，走出去再从下面来 */
  sheepUp(set, view, erupt, time, stir, veil) {
    const { gl } = this
    const spots = []
    set.flock.forEach(([x, y, size], i) => {
      const up = Math.min(1, Math.max(0, (erupt - .42 - (i * .37 % 1) * .3) / .28))
      const ease = 1 - (1 - up) ** 3
      const bob = Math.sin(time * .5 + i * 2.1) * 5 * stir
      spots.push(x + Math.sin(time * .16 + i * 1.7) * 9 * stir, y + (1 - ease) * 90 + bob, size * (.6 + .4 * ease), Math.min(1, up * 2) * (1 - veil), i % 3)
    })
    const at = this.use('flock', { sheep: this.sheep })
    gl.uniform4f(at.view, ...view)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.herd)
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(spots), gl.DYNAMIC_DRAW)
    gl.bindVertexArray(this.flat.flock)
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, set.flock.length)
  }

  lights(ropes, set, plan, view, time, stir, seen) {
    const { gl } = this
    const common = (at, rope) => {
      gl.uniform4f(at.rope, ...rope.p, ...rope.q)
      gl.uniform2f(at.sag, rope.sag * Math.hypot(rope.q[0] - rope.p[0], rope.q[1] - rope.p[1]), rope.seed)
      gl.uniform2f(at.reach, ...rope.reach)
      gl.uniform1f(at.alpha, rope.alpha * seen)
    }
    const wire = this.use('wire')
    gl.uniform4f(wire.view, ...view)
    gl.uniform1f(wire.time, time)
    gl.uniform1f(wire.stir, stir)
    gl.bindVertexArray(this.flat.wire)
    for (const rope of ropes) {
      common(wire, rope)
      gl.uniform1f(wire.wide, rope.strong ? 1.1 : .8)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 130)
    }
    const bulb = this.use('bulb', { map: set.map, noise: this.noise })
    gl.uniform4f(bulb.view, ...view)
    gl.uniform4f(bulb.frame, ...plan.frame)
    gl.uniform4f(bulb.lens, ...plan.lens)
    gl.uniform1f(bulb.time, time)
    gl.uniform1f(bulb.stir, stir)
    for (const mirror of [1, 0]) {
      gl.uniform1f(bulb.mirror, mirror)
      for (const rope of ropes) {
        common(bulb, rope)
        gl.uniform2f(bulb.depth, ...rope.depth)
        gl.uniform1f(bulb.size, (rope.strong ? 3.1 : 2.1) * (1 + .18 * rope.lit))
        gl.bindVertexArray(rope.string.array)
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, rope.string.count)
      }
    }
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
