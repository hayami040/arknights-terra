// 瀑布：每一团水从湖面流到沿口，翻下去，照真的抛落轨迹越落越快，中间不跳回。
// 水贴在几层抛物面上（沿口在 fall_lip.js）。面上每一点记着“离开沿口几秒了”，花纹按“这团水是什么时候离开沿口的”取，所以同一团水从头走到尾是同一团。
// 先画到一张透明底的图里：红 太阳照的，绿 天光照的，蓝 有多像透亮的水（青绿），透明度 有多厚；forest.js 再把它盖到没有水的崖上，云影、水雾、调色都和别处一样算。

import { LIP } from './fall_lip.js'

const LAYERS = 3
const UPSTREAM = 5                     // 从沿口往上游画几秒的路
const LOWEST = 5.3                     // 落到第几秒为止，再往下全在雾里

const LIP_TO_SCREEN = `#version 300 es
precision highp float; in vec4 lip; in vec4 more; in vec4 run; uniform vec4 view, lens; out vec4 way; out vec3 sun, sky; out vec2 spot; out float thick;
const vec3 SUN = vec3(-.613, .326, .719); const float G = 9.8, END = 38.;                  // END：空气拦着，最快落这么快
void main() {
  float t = run.x, layer = more.w, q = more.z, go = (3.3 + 2.4 * q + 1.5 * layer) * run.w, far = t < 0. ? t * 4. : go * t, x = clamp(G * t / END, 0., 9.), drop = t > 0. ? END * END / G * log(cosh(x)) : 0., fast = t > 0. ? END * tanh(x) : 0.;
  vec3 p = vec3(lip.xy + lip.zw * far, .25 - drop), down = normalize(vec3(lip.zw * go, -fast)), along = vec3(run.yz, 0.), out_ = normalize(vec3(lip.zw * fast, go));
  sun = vec3(dot(SUN, along), dot(SUN, down), dot(SUN, out_)); sky = vec3(0., down.z, out_.z); way = vec4(more.x, t, layer, more.y); thick = q;
  spot = vec2(lens.w + lens.x * p.x / p.y, lens.z + lens.x * (lens.y - p.z) / p.y); vec2 at = (spot - view.xy) / view.zw * 2. - 1.; gl_Position = vec4(at.x, -at.y, 0., 1.) * p.y;
}`

const WATER = `#version 300 es
precision highp float; in vec4 way; in vec3 sun, sky; in vec2 spot; in float thick; out vec4 colour; uniform sampler2D foam, blur, noise, light; uniform vec4 frame; uniform float time, dusk;
float ss(float a, float b, float x) { float t = clamp((x - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
void main() {
  vec3 F = texture(light, (spot - frame.xy) / frame.zw).rgb; if (F.b < .01) discard;
  float t = way.y, layer = way.z, side = way.w, u = way.x + layer * 23.7, born = t - time, top = float(layer < .5);                  // born：这团水什么时候离开沿口的（负的）
  // 缕和缕之间慢慢扭，落得越久扭得越开
  float bend = (texture(noise, vec2(u / 90., born / 13.)).r - .5) * 6. * ss(0., 3.2, t) + (texture(noise, vec2(u / 31., born / 4.7)).g - .5) * 2.2 * ss(.2, 2., t);
  vec2 c = vec2((u + bend) / 64., born / 5.);
  // 三种粗细的水团，落得越快团被拉得越长，就换更碎的一种接上；最粗的一种是一股股水柱
  vec4 rope = texture(foam, c * vec2(.62, .15) + .71, 1.), a = texture(foam, c * vec2(1.35, .36) + .13), b = texture(blur, c * vec2(1.05, .95)), d = texture(blur, c * vec2(1.6, 1.45) + .41), m = mix(mix(b, a, 1. - ss(.5, 2.0, t)), d, .75 * ss(1.9, 4., t)); float loose = float(layer > 1.5);
  if (loose > .5) m = mix(m, texture(foam, c * vec2(.9, .55) + .57, 3.2), .72);                                                      // 最外面一层是被风扯散的水花，没有硬边
  // 哪一股水大：沿口的石头定的，几乎不动；水势自己也一阵大一阵小，跟着水往下走
  float gush = thick * .75 + (texture(noise, vec2((u + bend) / 34., born / 7.)).r - .5) * .8 + (texture(noise, vec2((u + bend) / 11., born / 2.6)).g - .5) * .4 + (rope.r - .45) * .8, thread = texture(foam, c * vec2(3.3, .24) + .83).r - .44 + (texture(foam, c * vec2(6.1, .42) + .31).r - .44) * .6, body = gush + (m.r - .42) * 1.0 + thread * .45;                    // thread：一根根往下拉的水丝
  float need = layer < .5 ? mix(-1.1, -.34, ss(.8, 4.5, t)) : layer < 1.5 ? mix(.66, .42, ss(.4, 2.6, t)) : mix(.86, .38, ss(.6, 3., t)), wide = .20 + .16 * ss(1., 4.5, t) + .40 * loose, full = ss(need, need + wide, body);
  float rim = min(side / (3.4 + 1.5 * max(t, 0.)), 1.), torn = ss(0., .34, rim - 1.3 * (1. - rim) * (1. - m.r)); full *= (1. - .42 * loose) * torn * (layer < .5 ? 1. : ss(.10, .9, t));
  // 刚翻过沿口的水是整片透亮的青绿，落一会儿才碎成白的
  float clear = top * (1. - ss(-.25, .55, t * .95 - .25 + (a.r - .42) * 1.3 + (gush - .4) * .7)), white = 1. - clear; vec4 z = texture(foam, c * vec2(3.4, .22) + vec2(.27 + (texture(noise, vec2(u / 26., t * .11)).g - .5) * .05, .27), 1.2);
  float streak = ss(.48, .95, z.r + (texture(noise, vec2(u / 40., born / 9.)).g - .5) * .6 + .16 * ss(-1.6, 0., t)) * .50, over = ss(-.05, .45, t); white = mix(streak, white, over) ; clear = top * (1. - white);
  if (t < 0.) { full = max(streak * ss(-3.6, -.6, t), ss(-.9, .05, t)) * torn * top; m = mix(m, z, .7); }
  float soft = (1. - .5 * ss(2.4, 5., t)) * (1. - .25 * dusk); vec2 tip = ((m.gb * 2. - 1.) * .68 + (rope.gb * 2. - 1.) * .50) * mix(.35, 1., white); vec3 n = normalize(vec3(tip, .95));               // 越往下雾越重，凹凸越看不清
  float mote = 1. + (texture(blur, c * vec2(4.7, .9) + .19).r - .44) * .38 * white * soft;                    // 细水珠
  float facing = dot(n, sun), plain = max(sun.z, .12), pit = mix(1., (.20 + .80 * m.a) * (.25 + .75 * rope.a) * 1.34 * (1. + thread * .52 * white), soft) * mote, s = pow(F.r, 2.2) * 1.2, k = pow(F.g, 2.2) * .6;
  float day = s * mix(1., clamp(facing / plain, 0., 2.), .7 * soft) * mix(1., pit, .7) + max(-sun.z + .25, 0.) * ss(2.6, .3, t) * .62 * (.45 + .55 * m.r) * pit * (.35 + .65 * white);              // 后一半：太阳在瀑布背后，刚落下来的水透光
  float shade = k * 3.3 * (.74 + .50 * max(dot(n, sky), 0.) - .20 * tip.x) * pit * (1. + .14 * layer);
  colour = vec4(sqrt(clamp(day / 2.2, 0., 1.)), sqrt(clamp(shade / 1.4, 0., 1.)), max(clear, .62 * ss(.78, .30, pit) * soft), 1.) * full * F.b;
}`

// 把一张高低图烤成：红 高低，绿蓝 朝向，透明度 凹处有多暗
const PLAIN = `#version 300 es
in vec2 at; out vec2 u; void main() { u = at; gl_Position = vec4(at * 2. - 1., 0., 1.); }`
const RELIEF = `#version 300 es
precision highp float; in vec2 u; out vec4 colour; uniform sampler2D height; uniform float drag; const float e = 1. / 1024.;                       // drag：拖影多长（像素）。网页一秒画三十格，落得快的水一格走七八个像素，不拖一下会一闪一闪
float h(vec2 p) { if (drag < .5) return texture(height, p).r; float s = 0.; for (int i = -4; i <= 4; i++) s += texture(height, p + vec2(0., float(i) / 8. * drag * e)).r; return s / 9.; }
void main() {
  float c = h(u), x = h(u + vec2(e, 0.)) - h(u - vec2(e, 0.)), y = h(u + vec2(0., e)) - h(u - vec2(0., e)), X = textureLod(height, u + vec2(6. * e, 0.), 2.).r - textureLod(height, u - vec2(6. * e, 0.), 2.).r, Y = textureLod(height, u + vec2(0., 6. * e), 2.).r - textureLod(height, u - vec2(0., 6. * e), 2.).r;
  vec2 n = -vec2(x, y) * 11. - vec2(X, Y) * 3.2; n /= sqrt(1. + dot(n, n)); float low = textureLod(height, u, 4.).r * .5 + textureLod(height, u, 5.5).r * .5;
  colour = vec4(c, n * .5 + .5, clamp(.80 + (c - low) * 1.5, .18, 1.));
}`

const wave = (x, seed) => { const i = Math.floor(x), f = x - i, h = k => { const s = Math.sin(k * 127.1 + seed * 311.7) * 43758.5453; return s - Math.floor(s) }, w = f * f * (3 - 2 * f); return h(i) * (1 - w) + h(i + 1) * w }

export class Fall {
  constructor(gl, build) {
    this.gl = gl
    this.water = build(gl, LIP_TO_SCREEN, WATER)
    this.relief = build(gl, PLAIN, RELIEF)
    this.weave()
    this.target = gl.createFramebuffer()
  }

  /** 搭那几层面。远的先画、近的后画；一处里面先画贴崖的一层 */
  weave() {
    const { gl } = this
    const times = []
    for (let t = -UPSTREAM; t < -.01; t += .5) times.push(t)
    for (let t = 0; t < .5; t += .05) times.push(t)
    for (let t = .5; t <= LOWEST; t += .1) times.push(t)
    const [values, strips] = [[], []]
    let count = 0
    LIP.forEach(({ from, points }, part) => {
      const last = points.length - 1
      const narrow = points.length < 40
      for (let layer = 0; layer < LAYERS; layer += 1) {
        const first = count
        points.forEach(([x, y, nx, ny, deep], i) => {
          const [a, b] = [points[Math.max(0, i - 1)], points[Math.min(last, i + 1)]]
          const long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1
          const u = from + i * .8
          const thick = Math.min(1, Math.max(0, .22 + .30 * wave(u / 13, 1) + .34 * wave(u / 5.2, 2) + .22 * wave(u / 2.3, 3) - .12 + .10 * Math.min(1, deep / 12)))
          for (const t of times) values.push(x, y, nx, ny, u, Math.min(i, last - i) * (narrow ? 2.4 : .8), narrow ? .55 + thick * .5 : thick, layer, t, (b[0] - a[0]) / long, (b[1] - a[1]) / long, narrow ? 1.45 : 1)          // 两道窄的甩得远一点，和后面的大瀑布分得开
          count += times.length
        })
        for (let i = 0; i < last; i += 1) strips.push({ y: points[i][1] + (part === 0 || part === 3 ? -1000 : 0), layer, from: first + i * times.length })
      }
    })
    strips.sort((a, b) => b.y - a.y || a.layer - b.layer)
    const faces = []
    for (const { from } of strips) for (let j = 0; j < times.length - 1; j += 1) { const [a, b] = [from + j, from + times.length + j]; faces.push(a, b, a + 1, b, b + 1, a + 1) }
    this.count = faces.length
    this.sheet = gl.createVertexArray()
    gl.bindVertexArray(this.sheet)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(values), gl.STATIC_DRAW)
    for (const [name, size, from] of [['lip', 4, 0], ['more', 4, 4], ['run', 4, 8]]) {
      const at = gl.getAttribLocation(this.water.made, name)
      gl.enableVertexAttribArray(at)
      gl.vertexAttribPointer(at, size, gl.FLOAT, false, 48, from * 4)
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(faces), gl.STATIC_DRAW)
    this.square = gl.createVertexArray()
    gl.bindVertexArray(this.square)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW)
    const at = gl.getAttribLocation(this.relief.made, 'at')
    gl.enableVertexAttribArray(at)
    gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0)
    gl.bindVertexArray(null)
  }

  blank(width, height, mip) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, width, height, 0, gl.RGBA, gl.UNSIGNED_BYTE, null)
    const edge = mip ? gl.REPEAT : gl.CLAMP_TO_EDGE
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, edge], [gl.TEXTURE_WRAP_T, edge]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    return texture
  }

  aim(texture, width, height) {
    const { gl } = this
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.target)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0)
    gl.viewport(0, 0, width, height)
  }

  bind(program, textures) {
    const { gl } = this
    gl.useProgram(program.made)
    Object.entries(textures).forEach(([key, texture], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, texture); gl.uniform1i(program.at[key], i) })
    return program.at
  }

  /** 高低图到了：烤两份凹凸，一份清楚的给沿口，一份带拖影的给落得快的 */
  bake(height) {
    const { gl } = this
    const sharp = gl.getExtension('EXT_texture_filter_anisotropic')
    const make = drag => {
      const texture = this.blank(1024, 1024, true)
      this.aim(texture, 1024, 1024)
      gl.disable(gl.BLEND)
      const at = this.bind(this.relief, { height })
      gl.uniform1f(at.drag, drag)
      gl.bindVertexArray(this.square)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
      gl.bindFramebuffer(gl.FRAMEBUFFER, null)
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.generateMipmap(gl.TEXTURE_2D)
      if (sharp) gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 4)
      return texture
    }
    this.foam = make(0)
    this.blur = make(8)
    gl.deleteTexture(height)
  }

  /** 画一帧水，返回那张图。dusk 云影盖过来几成（暗下来时凹凸也跟着变软）；light 是 <窗>-f，noise 是 forest.js 那份软噪声 */
  draw({ view, frame, lens, time, dusk, light, noise, width, height }) {
    const { gl } = this
    if (!this.picture || this.size[0] !== width || this.size[1] !== height) {
      if (this.picture) gl.deleteTexture(this.picture)
      this.picture = this.blank(width, height, false)
      this.size = [width, height]
    }
    this.aim(this.picture, width, height)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    const at = this.bind(this.water, { foam: this.foam, blur: this.blur, noise, light })
    gl.uniform4f(at.view, ...view)
    gl.uniform4f(at.frame, ...frame)
    gl.uniform4f(at.lens, ...lens)
    gl.uniform1f(at.time, time)
    gl.uniform1f(at.dusk, dusk)
    gl.bindVertexArray(this.sheet)
    gl.drawElements(gl.TRIANGLES, this.count, gl.UNSIGNED_INT, 0)
    gl.disable(gl.BLEND)
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    return this.picture
  }
}
