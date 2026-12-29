// 翻过去的那几张纸：会弯，根部先走、边上跟着。纸上是淡淡的墨痕，不是字；停稳以后露出来的是下面真的那一页。
// 动作照昨日海宣传 PV 0:25.6 到 0:28.1。
import { program, textureFrom } from './hall.js'

const SEGMENTS = 40
const VERTEX = `#version 300 es
in vec2 at; uniform vec4 page; uniform vec2 size; uniform float turn; out vec2 u; out float lean;
void main() {
  // at.x 离书脊多远（0 到 1），at.y 上下。整张纸从右边（0 度）翻到左边（180 度），离书脊越远慢得越多
  float x = 0., z = 0.;
  const int N = 12; float step_ = at.x / float(N);
  for (int i = 0; i < N; i++) {
    float s = (float(i) + .5) * step_, a = 3.1416 * clamp(turn - (s - .35) * .34 * sin(3.1416 * turn), 0., 1.);
    x += cos(a) * step_; z += sin(a) * step_;
    lean = a;
  }
  float grow = 1. + z * .16; vec2 mid = page.xy + vec2(0., page.w * .5);
  vec2 p = vec2(page.x + x * page.z * grow, mid.y + (at.y - .5) * page.w * grow);
  u = at; gl_Position = vec4(p.x / size.x * 2. - 1., 1. - p.y / size.y * 2., 0., 1.);
}`
const FRAGMENT = `#version 300 es
precision highp float; in vec2 u; in float lean; out vec4 colour; uniform float lit, seed, turn; uniform sampler2D sheet;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void main() {
  float side = cos(lean);                                    // 正面朝右时受不到左边的灯，翻过来以后受得到
  vec2 q = vec2(side > 0. ? u.x : 1. - u.x, u.y);
  vec3 paper = texture(sheet, q).rgb * vec3(.98, .945, .93) * mix(1.08, .62, smoothstep(-.9, .75, side)) * (1. - .25 * exp(-u.x * 14.));
  float column = step(.09, q.x) * step(q.x, .47) + step(.53, q.x) * step(q.x, .91), line = q.y * 64., row = floor(line);
  float word = step(.22, hash(vec2(floor(q.x * 132. + hash(vec2(row, seed)) * 9.), row + seed)));
  float ink = column * word * step(.08, q.y) * step(q.y, .93) * smoothstep(.26, .42, fract(line)) * smoothstep(.74, .58, fract(line)) * (.55 + .45 * hash(vec2(floor(q.x * 420.), row)));
  paper = mix(paper, vec3(.33, .25, .24), ink * .40);
  float edge = smoothstep(0., .05, turn) * smoothstep(1., .95, turn);
  colour = vec4(paper * lit, 1.) * edge;
}`

export class Leaf {
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true })
    return gl ? new Leaf(canvas, gl) : null
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl, clean: true })
    this.program = program(gl, VERTEX, FRAGMENT)
    const points = []
    for (let i = 0; i <= SEGMENTS; i += 1) points.push(i / SEGMENTS, 0, i / SEGMENTS, 1)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(points), gl.STATIC_DRAW)
    const at = gl.getAttribLocation(this.program.made, 'at')
    gl.enableVertexAttribArray(at)
    gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0)
    textureFrom(gl, new URL('img/leaf.webp', import.meta.url)).then(texture => { this.sheet = texture })
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
  }

  resize(width, height, density) {
    Object.assign(this, { width, height })
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
    this.clean = true
  }

  /** page 是右边那一页 [书脊 x, 上, 宽, 高]；leaves 每张翻到几成；lit 光亮多少 */
  draw(page, leaves, lit) {
    const live = leaves.map((turn, i) => ({ turn, i })).filter(({ turn }) => turn > 0 && turn < 1)
    if (!live.length && this.clean) return
    const { gl, program: { made, at } } = this
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    this.clean = !live.length
    this.canvas.style.visibility = live.length ? 'visible' : 'hidden'
    if (!live.length || !this.sheet) return
    gl.useProgram(made)
    gl.activeTexture(gl.TEXTURE0)
    gl.bindTexture(gl.TEXTURE_2D, this.sheet)
    gl.uniform1i(at.sheet, 0)
    gl.uniform4fv(at.page, page)
    gl.uniform2f(at.size, this.width, this.height)
    gl.uniform1f(at.lit, lit)
    // 还在右半边的，先翻的盖在上面；过了中线的，后翻的盖在上面
    const right = live.filter(({ turn }) => turn < .5).reverse()
    const left = live.filter(({ turn }) => turn >= .5)
    for (const { turn, i } of [...right, ...left]) {
      gl.uniform1f(at.turn, turn)
      gl.uniform1f(at.seed, i * 17 + 3)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, (SEGMENTS + 1) * 2)
    }
  }

  destroy() {
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
