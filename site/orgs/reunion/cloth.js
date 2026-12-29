// 画旗和贴在旗上的白布名条。布的形状在 blow.js；这里只管颜色和光：每一帧按布现在的朝向打光，褶走到哪，明暗就跟到哪。
import { FLOATS, LIGHT } from './blow.js'

const num = v => v.toFixed(4)
const LIT = `
const vec3 KEY = vec3(${LIGHT.map(num).join()});
vec3 deep(vec3 c) { return c * c * (c * .305306 + .682171) + c * .012523; }        // 屏幕上的颜色换成真的光量，算完再换回去
vec3 back(vec3 c) { return max(1.055 * pow(max(c, 0.), vec3(.41667)) - .055, 0.); }
// 平着的布亮度是 1。shade 照到多少主光，pit 褶沟里多亮
float lightOn(vec3 n, float shade, float pit) {
  float key = max(dot(n, KEY), 0.) / KEY.z, sky = .5 + .5 * dot(n, normalize(vec3(.35, -.45, .82)));
  float l = .23 * sky * pit + .72 * pow(key, 1.25) * shade * mix(.75, 1., pit); return l < .9 ? l : .9 + (l - .9) * .62;
}
// 橘红布的影子发红发深：光在褶里来回弹，每弹一次都染一层橘红
vec3 dye(vec3 c, float light) { return pow(c, vec3(1. + .42 * clamp(1. - light, 0., 1.))) * light * mix(vec3(.94, .98, 1.12), vec3(1., 1., 1.), smoothstep(.2, 1., light)); }`

const FLAG = [`#version 300 es
layout(location = 0) in vec3 at; layout(location = 1) in vec3 facing; layout(location = 2) in vec2 lit; layout(location = 3) in vec2 on;
uniform vec2 view; out vec3 n; out vec2 uv; out vec2 light;
void main() { gl_Position = vec4(at.xy / view * vec2(2., -2.) + vec2(-1., 1.), -at.z / 1200., 1.); n = facing; uv = on; light = lit; }`, `#version 300 es
precision highp float;
in vec3 n; in vec2 uv; in vec2 light; out vec4 color;
uniform sampler2D cloth, relief, wrinkle, weave; uniform vec2 size; uniform float wide;
${LIT}
float high(vec2 p) { return texture(relief, p).r; }
float yarn(vec2 p) { return texture(weave, p).r; }
float dice(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// 第 i 根线在 s 这个地方的深浅：一根和一根不同，同一根也慢慢变
float dyed(float i, float s) { float k = floor(s), f = fract(s); f = f * f * (3. - 2. * f); return mix(dice(vec2(i, k)), dice(vec2(i, k + 1.)), f); }
void main() {
  vec4 c = texture(cloth, uv);
  if (c.a < .02) discard;
  vec3 m = normalize(n); bool behind = m.z < 0.; if (behind) m = -m;
  vec3 base = behind ? mix(c.rgb, vec3(.82, .33, .10), .9) : c.rgb;          // 翻过来的那面没有标志
  // 细的高低：缝边、补上去的白布、针脚，再加布纹
  vec2 e = .75 / size; float h = high(uv);
  vec2 slope = vec2(high(uv + vec2(e.x, 0.)) - high(uv - vec2(e.x, 0.)), high(uv + vec2(0., e.y)) - high(uv - vec2(0., e.y))) * 3.4;
  vec2 w = uv * size * vec2(wide, 1.) / 192.; vec2 d = vec2(1. / 1024., 0.);
  float thread = 1. / (length(fwidth(w)) * 80.);          // 一根线占屏幕上几个像素：太细就不画经纬，免得起条纹
  float fine = smoothstep(1.1, 2.9, thread), y = yarn(w);
  slope += vec2(yarn(w + d.xy) - yarn(w - d.xy), yarn(w + d.yx) - yarn(w - d.yx)) * .78 * fine;
  vec3 small = texture(wrinkle, uv).rgb; slope += (small.rg - .5) * 1.5;
  vec2 g = w * 80., i = floor(g); bool warp = mod(i.x + i.y, 2.) > .5;
  float shade = warp ? dyed(i.x, g.y / 21.) : dyed(i.y + 911., g.x / 27.);          // 露在上面的是经线还是纬线
  base *= 1. + (shade - .5) * .105 * mix(.4, 1., fine) + pow(shade, 14.) * .06 * fine;
  m = normalize(vec3(m.xy - slope * m.z, m.z));
  float l = lightOn(m, light.x, light.y * small.b) * mix(1., .80 + .345 * smoothstep(.02, .72, y), fine * .85);          // 线和线之间的缝是暗的
  // 毛边迎着光的一圈绒
  l += .10 * pow(1. - m.z, 2.5) * light.y;
  l *= mix(.62, 1., smoothstep(0., 30., uv.x * size.x)) * (behind ? .72 : 1.);          // 杆子挡住的一道
  color = vec4(back(dye(deep(base), l)) * c.a, c.a);
}`]

const STRIP = [`#version 300 es
layout(location = 0) in vec4 at; layout(location = 1) in vec3 facing; layout(location = 2) in vec2 lit; layout(location = 3) in vec4 look; layout(location = 4) in vec3 cap;
uniform vec2 view; uniform vec2 slip; out vec3 n; out vec2 uv; out vec2 light; out vec4 state; out vec3 head;
void main() { vec2 p = at.xy + slip * (1. + look.z); gl_Position = vec4(p / view * vec2(2., -2.) + vec2(-1., 1.), 0., 1.); n = facing; uv = at.zw; light = lit; state = look; head = cap; }`, `#version 300 es
precision highp float;
in vec3 n; in vec2 uv; in vec2 light; in vec4 state; in vec3 head; out vec4 color;
uniform sampler2D strips; uniform float shadow;
${LIT}
void main() {
  vec2 q = abs(head.xy); float inside = max(q.x, q.x * .5 + q.y * .8660254) - head.z;          // 头像底下挖掉，变淡的时候两层才不会叠出一道缝
  float hole = smoothstep(-1., 0., inside);
  // look：看得见几成，选中几成，抬起来多少，哪一种布条（0～2）
  vec2 place = vec2(uv.x, (uv.y + state.w) / 6.), dark = place + vec2(0., .5);
  if (shadow > 0.) { float a = mix(textureLod(strips, place, 3.6).a, textureLod(strips, dark, 3.6).a, state.y) * state.x * state.x * shadow * hole; color = vec4(vec3(.16, .035, .008) * a, a); return; }
  vec4 c = mix(texture(strips, place), texture(strips, dark), state.y); vec3 rgb = c.rgb / max(c.a, .001);
  float a = c.a * state.x * hole;
  if (a < .004) discard;
  float l = mix(1.02, lightOn(normalize(n), light.x, light.y), .74);
  color = vec4(back(dye(deep(rgb), l)) * a, a);
}`]
export const STRIP_FLOATS = 16
export const STRIP_GRID = [9, 2]                                   // 一条名条横着竖着各分几格，好跟着布弯

export class Cloth {
  constructor(canvas) {
    this.canvas = canvas
    const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: true, powerPreference: 'high-performance' })
    if (!gl) return
    const build = sources => {
      const program = gl.createProgram()
      sources.forEach((source, i) => {
        const shader = gl.createShader(i ? gl.FRAGMENT_SHADER : gl.VERTEX_SHADER)
        gl.shaderSource(shader, source)
        gl.compileShader(shader)
        if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) console.warn(gl.getShaderInfoLog(shader))
        gl.attachShader(program, shader)
      })
      gl.linkProgram(program)
      const spots = {}
      return { program, spot: name => (spots[name] ??= gl.getUniformLocation(program, name)) }
    }
    this.flag = build(FLAG)
    this.strip = build(STRIP)
    this.textures = {}
    this.gl = gl
    const layout = (sizes, buffer) => {
      const stride = sizes.reduce((a, b) => a + b, 0) * 4
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
      let from = 0
      sizes.forEach((size, i) => {
        gl.enableVertexAttribArray(i)
        gl.vertexAttribPointer(i, size, gl.FLOAT, false, stride, from * 4)
        from += size
      })
    }
    this.mesh = { box: gl.createVertexArray(), points: gl.createBuffer(), on: gl.createBuffer(), order: gl.createBuffer() }
    gl.bindVertexArray(this.mesh.box)
    layout([3, 3, 2], this.mesh.points)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.mesh.on)
    gl.enableVertexAttribArray(3)
    gl.vertexAttribPointer(3, 2, gl.FLOAT, false, 0, 0)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.mesh.order)
    this.bands = { box: gl.createVertexArray(), points: gl.createBuffer(), order: gl.createBuffer() }
    gl.bindVertexArray(this.bands.box)
    layout([4, 3, 2, 4, 3], this.bands.points)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.bands.order)
    gl.bindVertexArray(null)
  }

  /** 换一套布（宽窗、竖窗）：格子怎么连，和布上的位置 */
  weaveMesh({ cols, rows, size }) {
    const { gl } = this
    const on = [], order = []
    for (let j = 0; j < rows; j += 1) for (let i = 0; i < cols; i += 1) on.push(i / (cols - 1), j / (rows - 1))
    for (let j = 0; j < rows - 1; j += 1) for (let i = 0; i < cols - 1; i += 1) { const k = j * cols + i; order.push(k, k + 1, k + cols, k + 1, k + cols + 1, k + cols) }
    gl.bindVertexArray(null)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.mesh.on)
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(on), gl.STATIC_DRAW)
    gl.bindVertexArray(this.mesh.box)
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(order), gl.STATIC_DRAW)
    gl.bindVertexArray(null)
    Object.assign(this, { size, total: order.length })
  }

  /** 一张图交给显卡 */
  picture(name, image, repeat = false) {
    const { gl } = this
    const texture = this.textures[name] ??= gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, name === 'strips')
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image)
    gl.generateMipmap(gl.TEXTURE_2D)
    const edge = repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, edge], [gl.TEXTURE_WRAP_T, edge]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    const sharp = gl.getExtension('EXT_texture_filter_anisotropic')
    if (sharp) gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 4)
  }

  bind(program, names) {
    const { gl } = this
    names.forEach((name, i) => {
      gl.activeTexture(gl.TEXTURE0 + i)
      gl.bindTexture(gl.TEXTURE_2D, this.textures[name])
      gl.uniform1i(program.spot(name), i)
    })
  }

  resize(width, height, density) {
    Object.assign(this.canvas, { width: Math.round(width * density), height: Math.round(height * density) })
    this.view = [width, height]
  }

  /**
   * points 布的每个点（blow.js 算的）；wide 布横着拉长了几倍；
   * strips 名条的点，一条接一条，count 一共几条，u 一个设计稿像素多大
   */
  draw({ points, wide, strips, count, u }) {
    const { gl, mesh, bands, view } = this
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    gl.clearColor(0, 0, 0, 0)
    gl.enable(gl.DEPTH_TEST)
    gl.depthMask(true)
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    gl.useProgram(this.flag.program)
    this.bind(this.flag, ['cloth', 'relief', 'wrinkle', 'weave'])
    gl.uniform2f(this.flag.spot('view'), ...view)
    gl.uniform2f(this.flag.spot('size'), ...this.size)
    gl.uniform1f(this.flag.spot('wide'), wide)
    gl.bindVertexArray(mesh.box)
    gl.bindBuffer(gl.ARRAY_BUFFER, mesh.points)
    gl.bufferData(gl.ARRAY_BUFFER, points, gl.DYNAMIC_DRAW)
    gl.drawElements(gl.TRIANGLES, this.total, gl.UNSIGNED_SHORT, 0)
    if (count) {
      gl.disable(gl.DEPTH_TEST)
      gl.useProgram(this.strip.program)
      this.bind(this.strip, ['strips'])
      gl.uniform2f(this.strip.spot('view'), ...view)
      gl.bindVertexArray(bands.box)
      const [across, down] = STRIP_GRID
      const each = (across + 1) * (down + 1)
      if ((bands.count ?? 0) < count) {
        const order = []
        for (let n = 0; n < count; n += 1) for (let j = 0; j < down; j += 1) for (let i = 0; i < across; i += 1) { const k = n * each + j * (across + 1) + i; order.push(k, k + 1, k + across + 1, k + 1, k + across + 2, k + across + 1) }
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(order), gl.STATIC_DRAW)
        bands.count = count
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, bands.points)
      gl.bufferData(gl.ARRAY_BUFFER, strips, gl.DYNAMIC_DRAW)
      const pass = (shadow, x, y) => {
        gl.uniform1f(this.strip.spot('shadow'), shadow)
        gl.uniform2f(this.strip.spot('slip'), x, y)
        gl.drawElements(gl.TRIANGLES, count * across * down * 6, gl.UNSIGNED_SHORT, 0)
      }
      pass(.62, 1.8 * u, 2.6 * u)
      pass(0, 0, 0)
    }
    gl.bindVertexArray(null)
  }

  destroy() {
    this.gl?.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
