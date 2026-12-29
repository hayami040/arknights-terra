// 用显卡画的两样：翻过去的那张纸，和开场（黄昏的钢梁 → 五根竖条一条条换成画 → 闪白 → 整本书）。书的贴图都是 snap.js 把网页画成的图。

const SEGMENTS = 48
const ROWS = 8
const LEAD = .55                        // 外侧那条边比书脊那边早动多少
// 开场各在第几秒：先是真的钢梁，镜头慢慢往前；竖条一条条换；闪；书落稳。界面那边（写名字、显按钮）也照它排
export const TIMES = { strips: 1.05, flash: 1.51, book: 1.63, settled: 2.25, names: 2.12, all: 2.85 }
const ORDER = [.2, 0, .4, .3, .09]      // 五根竖条各晚多少开始换：照宣传 PV 0:29.5，先第 2 条，再 5、1、4、3
const DUSK = { w: 1600, h: 1000, x: 800, y: 640, thick: 77 }        // 黄昏那张：多大，上弦正中在哪、多厚，见 art/orgs/glasgow/dusk.py
const clamp01 = v => Math.min(1, Math.max(0, v))
const ease = v => { const t = clamp01(v); return t * t * (3 - 2 * t) }

const PAGE_VERTEX = `#version 300 es
in vec2 at; in vec2 uv; in float turn; in float high; uniform vec2 size; out vec2 u; out float lean;
void main() { u = uv; lean = turn; gl_Position = vec4(at.x / size.x * 2. - 1., 1. - at.y / size.y * 2., -high, 1.); }`
const PAGE_FRAGMENT = `#version 300 es
precision highp float; in vec2 u; in float lean; uniform sampler2D front, back; uniform vec4 frontAt, backAt; uniform float dark, reach; uniform int kind; uniform vec2 along; out vec4 colour;
void main() {
  if (kind == 0) {                                  // 平躺着的半页，上面有影子
    colour = texture(front, frontAt.xy + u * frontAt.zw);
    float d = dot(u, along) + (along.x + along.y < 0. ? 1. : 0.);
    colour.rgb *= 1. - dark * (1. - smoothstep(0., reach, d));
    return;
  }
  float s = sin(lean);
  if (gl_FrontFacing == (along.x > 0.)) { colour = texture(front, frontAt.xy + u * frontAt.zw); colour.rgb *= 1. + .07 * s - .20 * s * s; }
  else { colour = texture(back, backAt.xy + u * backAt.zw); colour.rgb *= 1. - .40 * s; }
}`
const SCREEN_VERTEX = `#version 300 es
in vec2 at; out vec2 u; void main() { u = at; gl_Position = vec4(at.x * 2. - 1., 1. - at.y * 2., 0., 1.); }`
const SCREEN_FRAGMENT = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D page, back, front; uniform float strips[5]; uniform float glow, whole, grow, soft, zoom, scale, ahead; uniform vec2 size, middle; out vec4 colour;
vec2 dusk(float near) { return (vec2(${DUSK.x}., ${DUSK.y}.) + (u - middle) * size / (scale * near)) / vec2(${DUSK.w}., ${DUSK.h}.); }
void main() {
  if (whole > .5) { vec2 q = middle + (u - middle) / grow; colour = vec4(textureLod(page, q, soft).rgb, 1.); }
  else {
    // 真的钢梁：镜头往后退着停稳。天和城远，退得慢；梁近，退得快。停下来的时候梁正好和书上画的那根叠着
    vec4 beam = texture(front, dusk(1. - .16 * ahead));
    vec3 real = texture(back, dusk(.88 - .04 * ahead)).rgb * (1. - beam.a) + beam.rgb;
    int i = int(min(4., floor(u.x * 5.)));
    vec3 near = textureLod(page, middle + (u - middle) / zoom, 0.).rgb;
    float p = strips[i];
    vec2 cell = mat2(.707, .707, -.707, .707) * (u * size) / 7.;                // 印刷的网点：变实之前先是一粒粒的
    float dot_ = length(fract(cell) - .5) * 1.42;
    float grey = dot(near, vec3(.3, .59, .11));
    vec3 printed = mix(real, near * vec3(1., .93, .80), smoothstep(dot_ - .15, dot_ + .15, p * 1.5 + (grey - .5) * .5));
    colour = vec4(p <= 0. ? real : mix(printed, near, smoothstep(.55, 1., p)), 1.);
  }
  float light = dot(colour.rgb, vec3(.3, .59, .11));
  colour.rgb = mix(colour.rgb, vec3(1., .953, .769), clamp(glow * (whole > .5 ? smoothstep(.12, .62, light) * 1.15 + glow * .22 : 1.), 0., 1.));
  colour.rgb += vec3(.30, .16, .04) * glow * (1. - glow) * light;
}`

const compile = (gl, vertex, fragment) => {
  const program = gl.createProgram()
  for (const [kind, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(kind)
    gl.shaderSource(shader, source)
    gl.compileShader(shader)
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
    gl.attachShader(program, shader)
  }
  gl.linkProgram(program)
  const uniforms = {}
  for (let i = gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i -= 1) {
    const { name } = gl.getActiveUniform(program, i)
    uniforms[name.replace('[0]', '')] = gl.getUniformLocation(program, name)
  }
  return { program, uniforms }
}

export class Leaf {
  /** 没有显卡画布就返回 null，界面改用淡入淡出 */
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, preserveDrawingBuffer: false })
    return gl ? new Leaf(canvas, gl) : null
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl, textures: new Map() })
    this.pageProgram = compile(gl, PAGE_VERTEX, PAGE_FRAGMENT)
    this.screenProgram = compile(gl, SCREEN_VERTEX, SCREEN_FRAGMENT)
    this.points = gl.createBuffer()
    this.order = gl.createBuffer()
    const index = []
    for (let r = 0; r < ROWS; r += 1) for (let s = 0; s < SEGMENTS; s += 1) { const a = r * (SEGMENTS + 1) + s; const b = a + SEGMENTS + 1; index.push(a, a + 1, b, b, a + 1, b + 1) }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.order)
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(index), gl.STATIC_DRAW)
    this.count = index.length
    this.mesh = new Float32Array((ROWS + 1) * (SEGMENTS + 1) * 6)
    this.quad = new Float32Array(4 * 6)
  }

  resize(width, height, density) {
    Object.assign(this, { width, height, density })
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
  }

  /** 收下一张画布当贴图。soft：要虚化就多做几档缩小的 */
  keep(name, source, soft = false) {
    const { gl } = this
    let texture = this.textures.get(name)
    if (!texture) this.textures.set(name, texture = gl.createTexture())
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source)
    if (soft) gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, soft ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
  }

  drop(name) {
    this.gl.deleteTexture(this.textures.get(name) ?? null)
    this.textures.delete(name)
  }

  begin({ program }) {
    const { gl } = this
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.useProgram(program)
  }

  attributes({ program }, list, stride) {
    const { gl } = this
    let offset = 0
    for (const [name, size] of list) {
      const at = gl.getAttribLocation(program, name)
      if (at >= 0) { gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, size, gl.FLOAT, false, stride * 4, offset * 4) }
      offset += size
    }
  }

  /**
   * 翻页的一刻。page 书页在窗口里的框；tall 书脊横着；value 从 0 到 1，纸从后半页翻到前半页；back 是往回翻（纸从前半页来）；
   * before、after 是两张整跨页贴图的名字：翻之前的和翻之后的
   */
  turn({ page, tall, value, back, before, after }) {
    const { gl, pageProgram, mesh } = this
    const { uniforms } = pageProgram
    const over = back ? 1 - value : value                             // 纸走到哪了：0 躺在后半页，1 躺在前半页
    const lift = Math.sin(Math.PI * over)
    this.begin(pageProgram)
    gl.uniform2f(uniforms.size, this.width, this.height)
    gl.uniform1i(uniforms.front, 0)
    gl.uniform1i(uniforms.back, 1)
    const bind = (unit, name) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, this.textures.get(name)) }
    const first = tall ? [0, 0, 1, .5] : [0, 0, .5, 1]
    const second = tall ? [0, .5, 1, .5] : [.5, 0, .5, 1]
    const half = tall ? [page.w, page.h / 2] : [page.w / 2, page.h]
    gl.disable(gl.DEPTH_TEST)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.points)
    const lay = (part, name, dark, reach, along) => {
      const [x, y] = [page.x + part[0] * page.w, page.y + part[1] * page.h]
      this.quad.set([[0, 0], [1, 0], [0, 1], [1, 1]].flatMap(([a, b]) => [x + a * half[0], y + b * half[1], a, b, 0, 0]))
      gl.bufferData(gl.ARRAY_BUFFER, this.quad, gl.DYNAMIC_DRAW)
      this.attributes(pageProgram, [['at', 2], ['uv', 2], ['turn', 1], ['high', 1]], 6)
      bind(0, name)
      gl.uniform1i(uniforms.kind, 0)
      gl.uniform4f(uniforms.frontAt, ...part)
      gl.uniform1f(uniforms.dark, dark)
      gl.uniform1f(uniforms.reach, reach)
      gl.uniform2f(uniforms.along, ...along)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    // 影子从书脊往外：纸立在哪半边，哪半边暗得多
    lay(first, back ? after : before, .42 * lift * ease((over - .3) / .6), .25 + .9 * clamp01(over), tall ? [0, -1] : [-1, 0])
    lay(second, back ? before : after, .46 * lift * ease((1.05 - over) / .7), .3 + .9 * clamp01(1 - over), tall ? [0, 1] : [1, 0])

    // 纸：外侧先动，书脊那边后动，所以是弯着过去的；靠近眼睛的地方大一点
    const eye = Math.max(page.w, page.h) * 1.7
    const [long, wide] = tall ? [page.h / 2, page.w] : [page.w / 2, page.h]
    const spine = tall ? page.y + page.h / 2 : page.x + page.w / 2
    const [cx, cy] = [page.x + page.w / 2, page.y + page.h / 2]
    let n = 0
    for (let r = 0; r <= ROWS; r += 1) {
      const v = r / ROWS
      const go = clamp01(value + .05 * Math.sin(Math.PI * value) * (v * 2 - 1))        // 靠近人的那个角先翘
      let along = 0
      let high = 0
      let angle = 0
      for (let i = 0; i <= SEGMENTS; i += 1) {
        const s = i / SEGMENTS
        const here = ease(go * (1 + LEAD) - LEAD * (1 - s))
        const next = Math.PI * (back ? 1 - here : here)
        if (i) {
          const mean = (angle + next) / 2
          along += Math.cos(mean) / SEGMENTS
          high += Math.sin(mean) / SEGMENTS
        }
        angle = next
        const near = eye / (eye - high * long)
        const flat = spine + along * long
        const across = (tall ? page.x : page.y) + v * wide
        const [x, y] = tall ? [across, flat] : [flat, across]
        mesh[n++] = cx + (x - cx) * near
        mesh[n++] = cy + (y - cy) * near
        mesh[n++] = tall ? v : s
        mesh[n++] = tall ? s : v
        mesh[n++] = angle
        mesh[n++] = high * .9 + s * .0005
      }
    }
    gl.enable(gl.DEPTH_TEST)
    gl.bufferData(gl.ARRAY_BUFFER, mesh, gl.DYNAMIC_DRAW)
    this.attributes(pageProgram, [['at', 2], ['uv', 2], ['turn', 1], ['high', 1]], 6)
    bind(0, back ? after : before)
    bind(1, back ? before : after)
    gl.uniform1i(uniforms.kind, 1)
    gl.uniform4f(uniforms.frontAt, ...second)
    // 背面印的是前半页，左右（竖窗是上下）反过来贴
    gl.uniform4f(uniforms.backAt, ...(tall ? [0, .5, 1, -.5] : [.5, 0, -.5, 1]))
    gl.uniform2f(uniforms.along, tall ? 1 : -1, 0)           // 横窗的三角形是顺时针的，竖窗反过来
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.order)
    gl.drawElements(gl.TRIANGLES, this.count, gl.UNSIGNED_SHORT, 0)
  }

  /** 开场的一刻，seconds 是第几秒。screen 是整个窗口的贴图；beam 是书上那根梁在窗口里的正中和厚；page 书页的框 */
  opening({ seconds, beam, page }) {
    const { gl, screenProgram, width, height } = this
    const { uniforms } = screenProgram
    this.begin(screenProgram)
    gl.disable(gl.DEPTH_TEST)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.points)
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.DYNAMIC_DRAW)
    this.attributes(screenProgram, [['at', 2]], 2)
    for (const [unit, name] of ['screen', 'dusk-back', 'dusk-front'].entries()) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, this.textures.get(name)) }
    gl.uniform1i(uniforms.page, 0)
    gl.uniform1i(uniforms.back, 1)
    gl.uniform1i(uniforms.front, 2)
    // 竖条里的那一页放大到铺满窗口；真的钢梁也缩放到和它一样粗，窗口的形状太怪、盖不满时再放大
    const zoom = Math.max(1.35, width / page.w * 1.03)
    const scale = Math.max(beam.thick * zoom / DUSK.thick, width / DUSK.w, beam.y / DUSK.y, (height - beam.y) / (DUSK.h - DUSK.y))
    gl.uniform1f(uniforms.zoom, zoom)
    gl.uniform1f(uniforms.scale, scale * 1.19)
    gl.uniform1f(uniforms.ahead, (1 - (1 - clamp01(seconds / 1.5)) ** 2.2))
    gl.uniform1fv(uniforms.strips, ORDER.map(from => clamp01((seconds - TIMES.strips - from) / .1)))
    const whole = seconds >= TIMES.book
    const fall = clamp01((seconds - TIMES.book) / (TIMES.settled - TIMES.book))
    gl.uniform1f(uniforms.whole, whole ? 1 : 0)
    gl.uniform1f(uniforms.glow, whole ? (1 - fall) ** 2.6 : clamp01((seconds - TIMES.flash) / (TIMES.book - TIMES.flash)) ** 2)
    gl.uniform1f(uniforms.grow, 1 + .06 * (1 - fall) ** 3)
    gl.uniform1f(uniforms.soft, 4.2 * (1 - fall) ** 3)
    gl.uniform2f(uniforms.size, width, height)
    gl.uniform2f(uniforms.middle, beam.x / width, beam.y / height)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  destroy() {
    for (const name of [...this.textures.keys()]) this.drop(name)
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
