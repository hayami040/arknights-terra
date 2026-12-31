// 大厅，用显卡把几张渲好的图合在一起：白天没有人的、白天有人的、夜里全灭的、夜里全亮的。
// 谁在、谁亮着，靠一张“每处归哪个人”的小图：先把 16 个人的份量按现在的样子加成一张，再拿它去混。
// 停稳以后窗外的水光、油灯、地上的碎光、水晶里的闪还在动，时间由外面给。
// 图怎么来的：art/orgs/menat/hall/pack.py；每个人的次序就是 seats.js 里的次序。

const VERTEX = `#version 300 es
void main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }`

const PRESENCE = `#version 300 es
precision highp float;
uniform sampler2D atlas; uniform vec2 cell; uniform vec3 who[16]; out vec4 sum;
void main() {
  vec2 uv = clamp(gl_FragCoord.xy, vec2(.5), cell - .5) / cell; vec3 s = vec3(0.);
  for (int i = 0; i < 16; i++) s += textureLod(atlas, (vec2(i % 4, i / 4) + uv) * .25, 0.).r * who[i];
  sum = vec4(min(s, 1.), 1.);
}`

const FRAGMENT = `#version 300 es
precision highp float;
uniform sampler2D bare, day, off, lit, zones, who;
uniform vec4 frame, pool; uniform vec2 view, tip;
uniform float density, unit, time, alive, open, warm, night, flash;
uniform vec3 flatTone, focus; uniform vec4 nearer; uniform float zoom;
out vec4 colour;

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1., 0.)), f.x), mix(hash(i + vec2(0., 1.)), hash(i + 1.), f.x), f.y); }
vec3 look(sampler2D t, vec2 uv) { return pow(texture(t, uv).rgb, vec3(2.2)); }
float soft(vec2 q) { float r = length(q); return max(0., exp(-r * r * 9.) + .30 * exp(-r * r * 2.2) - .035); }

void main() {
  vec2 page = (vec2(gl_FragCoord.x, view.y * density - gl_FragCoord.y) / density - nearer.zw) / zoom + nearer.xy;      // 走向谁，就绕着他放大
  vec2 uv = (page - frame.xy) / frame.zw, d = (page - tip) / unit;
  vec3 z = texture(zones, uv).rgb;
  float puddle = exp(-dot((page - pool.xy) / pool.zw, (page - pool.xy) / pool.zw) * 1.3);

  // 窗外的水、地上的碎光：把取图的位置轻轻推来推去
  vec2 w = vec2(noise(d * .030 + vec2(time * .35, time * .11)), noise(d * .030 + vec2(7. - time * .22, time * .31))) - .5;
  vec2 r = vec2(noise(d * .055 + vec2(time * .5, 3.)), noise(d * vec2(.055, .12) + vec2(9., time * .6))) - .5;
  uv += alive * unit * (w * z.r * z.r * 2.5 + r * puddle * vec2(11., 4.)) / frame.zw;

  vec4 k = texture(who, uv);
  vec3 bright = mix(look(bare, uv), look(day, uv), k.g), dark = bright, glow = vec3(0.);
  if (night > 0. || k.b > 0.) { vec3 a = look(off, uv), b = look(lit, uv); dark = mix(a, b, k.r); glow = max(b - a, 0.) * k.b; }
  float far = min(length(d * vec2(1., 1.2)) / 900., 1.);
  float n = smoothstep(0., 1., clamp(night * 1.6 - (1. - far) * .6, 0., 1.));      // 从四周暗到中间，光收到水晶尖上
  vec3 c = mix(bright + glow * .35, dark + glow * .30 * (1. - k.r), n);

  float shimmer = noise(d * .045 + vec2(time * .28, -time * .17)) - .5, spark = noise(d * vec2(.10, .22) + vec2(-time * .4, time * .7)) - .5;
  c *= 1. + alive * (z.r * shimmer * .9 + puddle * spark * .7);
  float lamp = floor((page.x - frame.x) / unit / 30.), order = abs(d.x) / 760.;
  float kindled = smoothstep(0., .16, open - .30 - (1. - min(order, 1.)) * .34);      // 油灯从近到远一盏盏亮
  c *= mix(1., mix(.25, 1., kindled) * (1. + alive * .34 * (noise(vec2(time * 5.5, lamp * 7.3)) - .5)), z.g);
  float band = fract(dot(d, vec2(.0011, .0017)) - time * .035);
  c *= 1. + alive * z.b * (.30 * smoothstep(.0, .06, band) * smoothstep(.16, .06, band) + .10 * (noise(d * .012 + time * .12) - .5));

  float star = soft(d / 165.) * .62 + soft(d / vec2(300., 7.)) * .5 + soft(d / vec2(5.5, 130.)) * .45;
  c += star * flash * n * vec3(.42, .95, .80);
  c *= mix(1., smoothstep(3.6, .9, length((page - focus.xy) / vec2(1.25, 1.)) / (unit * 90.)) * .92 + .04, focus.z);          // 走向谁，别处暗下去
  c = mix(c * (1. + warm * 1.8), flatTone, smoothstep(.05, .95, warm));
  vec3 shown = pow(clamp(c, 0., 1.), vec3(1. / 2.2));
  colour = vec4(shown + (hash(gl_FragCoord.xy) - .5) / 255., 1.);
}`

// 光柱里、水晶底下的浮尘
const MOTE = `#version 300 es
precision highp float;
uniform vec2 view, tip; uniform float density, unit, time, night, shown, zoom; uniform vec4 nearer; out float a;
float h(float n) { return fract(sin(n * 91.7 + 4.1) * 47453.5453); }
void main() {
  float i = float(gl_VertexID), life = fract(h(i) + time * (.018 + .022 * h(i + 50.)));
  vec2 q = vec2((h(i + 9.) - .5) * 1250. + 60. * sin(time * .16 + i), mix(330., -430., life) + 24. * sin(time * .23 + i * 2.));
  float beam = exp(-pow((q.y + 300. - (730. - q.x) * .42) / 90., 2.)), under = exp(-dot(q / vec2(190., 260.), q / vec2(190., 260.)));
  a = shown * smoothstep(0., .15, life) * smoothstep(1., .8, life) * mix(.10 + beam * .7 + under * .35, .05 + under * .7, night);
  vec2 page = (tip + q * unit - nearer.xy) * zoom + nearer.zw; gl_Position = vec4(page / view * vec2(2., -2.) + vec2(-1., 1.), 0., 1.); gl_PointSize = (1.6 + 2.4 * h(i + 20.)) * unit * density * 1.6;
}`
const MOTE_INK = `#version 300 es
precision highp float; in float a; uniform float night; out vec4 colour;
void main() { float r = length(gl_PointCoord - .5) * 2.; colour = vec4(mix(vec3(1., .95, .84), vec3(.55, 1., .88), night) * a * exp(-r * r * 4.) * step(r, 1.), 0.); }`

const MOTES = 70
const LAYERS = ['bare', 'day', 'zones', 'atlas', 'off', 'lit']      // 先取开场要用的
const EARLY = 4
const at = name => new URL(`img/${name}`, import.meta.url).href

export class Hall {
  /** 没有显卡画布就给 null。changed：图到了叫一声，请外面重画 */
  static create(canvas, changed) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' })
    return gl ? new Hall(canvas, gl, changed) : null
  }

  constructor(canvas, gl, changed) {
    Object.assign(this, { canvas, gl, changed, sets: new Map(), size: [0, 0] })
    // 先交给显卡编译，不马上问好了没有：一问就要在这里干等
    this.shaders = Object.fromEntries([['hall', VERTEX, FRAGMENT], ['who', VERTEX, PRESENCE], ['mote', MOTE, MOTE_INK]].map(([name, vertex, fragment]) => [name, this.compile(vertex, fragment)]))
    this.empty = gl.createVertexArray()
    this.presence = this.texture(null, [128, 128])
    this.target = gl.createFramebuffer()
    this.blank = this.texture(null, [1, 1])
  }

  compile(vertex, fragment) {
    const { gl } = this
    const program = gl.createProgram()
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    const places = new Map()
    return { program, at: name => places.get(name) ?? (places.set(name, gl.getUniformLocation(program, name)), places.get(name)) }
  }

  texture(source, size, mipmaps = false) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.activeTexture(gl.TEXTURE7)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    if (source) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source)
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, ...size, 0, gl.RGBA, gl.UNSIGNED_BYTE, null)
    if (mipmaps) gl.generateMipmap(gl.TEXTURE_2D)
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, mipmaps ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    return texture
  }

  /** 这一套镜头的图。一张张取，隔一帧送一张进显卡，不在同一帧里挤 */
  want(mode) {
    let set = this.sets.get(mode)
    if (set) return set
    set = { pictures: {}, cell: null, early: false, all: false }
    this.sets.set(mode, set)
    let arrived = 0
    for (const [i, name] of LAYERS.entries()) {
      fetch(at(`${mode}-${name}.webp`)).then(answer => { if (!answer.ok) throw new Error(answer.status); return answer.blob() }).then(blob => createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then(bitmap => this.turn(() => {
        if (this.gone || this.gl.isContextLost()) return
        set.pictures[name] = this.texture(bitmap, null, i < 2 || i > 3)
        if (name === 'atlas') { set.cell = [bitmap.width / 4, bitmap.height / 4]; this.fitPresence(set) }
        bitmap.close()
        arrived += 1
        set.early = LAYERS.slice(0, EARLY).every(layer => set.pictures[layer])
        set.all = arrived === LAYERS.length
        this.changed()
      })).catch(error => console.error('大厅的图没取到', mode, name, error))
    }
    return set
  }

  turn(run) {
    this.queue = (this.queue ?? Promise.resolve()).then(() => {
      if (this.frameStart && performance.now() - this.frameStart < 6) return run()
      return new Promise(done => {
        const go = () => { this.frameStart = performance.now(); run(); done() }
        if (document.hidden) setTimeout(go, 0)
        else requestAnimationFrame(go)
      })
    })
    return this.queue
  }

  fitPresence({ cell }) {
    const { gl } = this
    gl.activeTexture(gl.TEXTURE7)
    gl.bindTexture(gl.TEXTURE_2D, this.presence)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, ...cell, 0, gl.RGBA, gl.UNSIGNED_BYTE, null)
    this.counted = null
  }

  /** 开场要用的几张到了没有 */
  get ready() {
    return Boolean(this.set?.early)
  }

  resize(layout, density) {
    this.layout = layout
    this.density = Math.min(density, 2)
    this.canvas.width = Math.round(layout.width * this.density)
    this.canvas.height = Math.round(layout.height * this.density)
    if (this.set !== this.want(layout.mode)) { this.set = this.want(layout.mode); if (this.set.cell) this.fitPresence(this.set) }
  }

  /**
   * open 开场走了几成；sink 镜头还要往下沉多少；warm 屋顶的亮还剩多少；night 暗下去几成；flash 水晶尖多亮；
   * focus 正走向哪里、别处暗下去几成；nearer 图上哪一点（前两个数）挪到窗口哪里（后两个数），zoom 放大几倍；who 每人三个数：夜里亮几成、白天在不在、指着他几成；time 秒；alive 会动的东西动多大
   */
  draw({ open, sink, warm, night, flash, who, flat, focus, nearer = [0, 0, 0, 0], zoom = 1, time = 0, alive = 0 }) {
    const { gl, layout, set, density } = this
    if (gl.isContextLost()) return
    const { u, x0, y0, plan: { size: [w, h], pad: [left, top, right, bottom], horizon }, tip } = layout
    if (set.cell && this.counted !== `${layout.mode}${who}`) {
      this.counted = `${layout.mode}${who}`
      const shader = this.use('who')
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.target)
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.presence, 0)
      gl.viewport(0, 0, ...set.cell)
      this.bind(shader, 'atlas', set.pictures.atlas, 0)
      gl.uniform2f(shader.at('cell'), ...set.cell)
      gl.uniform3fv(shader.at('who'), who)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
      gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    }
    const shader = this.use('hall')
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    for (const [i, name] of ['bare', 'day', 'off', 'lit', 'zones'].entries()) this.bind(shader, name, set.pictures[name] ?? this.blank, i)
    this.bind(shader, 'who', this.presence, 5)
    // 开场时镜头从高处沉下来：图先大一点、低一点
    const grow = 1 + sink * .16
    const [cx, cy] = [tip[0], y0 + horizon * u]
    const frame = [cx + (x0 - left * u - cx) * grow, cy + (y0 - top * u - cy) * grow + sink * 90 * u, (w + left + right) * u * grow, (h + top + bottom) * u * grow]
    const floor = y0 + (horizon + 6750 / 26) * u
    gl.uniform4f(shader.at('frame'), ...frame)
    gl.uniform4f(shader.at('pool'), tip[0], floor, 175 * u, 26 * u)
    gl.uniform2f(shader.at('view'), layout.width, this.canvas.height / density)
    gl.uniform2f(shader.at('tip'), ...tip)
    gl.uniform3f(shader.at('focus'), ...focus)
    gl.uniform4f(shader.at('nearer'), ...nearer)
    gl.uniform3f(shader.at('flatTone'), ...flat.map(v => v ** 2.2))
    const away = set.early ? warm : 1                              // 图还没到，先是一片屋顶的颜色
    for (const [name, value] of Object.entries({ density, zoom, unit: u, time, alive, open, warm: away, night: set.all ? night : 0, flash })) gl.uniform1f(shader.at(name), value)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
    if (alive > 0 && away < .5) {
      const mote = this.use('mote')
      gl.enable(gl.BLEND)
      gl.blendFunc(gl.ONE, gl.ONE)
      gl.uniform2f(mote.at('view'), layout.width, layout.height)
      gl.uniform2f(mote.at('tip'), ...tip)
      gl.uniform4f(mote.at('nearer'), ...nearer)
      for (const [name, value] of Object.entries({ density, zoom, unit: u, time, night, shown: alive })) gl.uniform1f(mote.at(name), value)
      gl.drawArrays(gl.POINTS, 0, MOTES)
      gl.disable(gl.BLEND)
    }
  }

  use(name) {
    const { gl } = this
    const shader = this.shaders[name]
    if (!shader.checked) {
      shader.checked = true
      if (!gl.getProgramParameter(shader.program, gl.LINK_STATUS)) throw new Error(`${name}：${gl.getProgramInfoLog(shader.program)}${gl.getAttachedShaders(shader.program).map(s => gl.getShaderInfoLog(s)).join('')}`)
    }
    gl.useProgram(shader.program)
    gl.bindVertexArray(this.empty)
    return shader
  }

  bind(shader, name, texture, slot) {
    const { gl } = this
    gl.activeTexture(gl.TEXTURE0 + slot)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.uniform1i(shader.at(name), slot)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
