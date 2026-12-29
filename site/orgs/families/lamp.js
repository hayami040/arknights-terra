// 灯照着的城图：一张浅浮雕，一盏灯。灯在哪、多高、多亮由外面给，这里按每个像素的朝向和高低现算明暗和影子。
// 图由 art/orgs/families/citymap.py 出：colour 是本色，form 的红绿是朝向、蓝是高低，stuff 的红是有多反光、绿是接触阴影、蓝是夜里亮着的灯。

import { FRAME } from './city.js'

export const PICTURES = 3
const VERTEX = 'attribute vec2 a; void main() { gl_Position = vec4(a, 0., 1.); }'
const FRAGMENT = `precision highp float;
uniform sampler2D colour, form, stuff;
uniform vec2 screen;            // 画布多大
uniform vec4 axes;              // 屏幕上走一个像素，地图上走多少：横、纵两个方向
uniform vec2 origin;            // 屏幕左上角是地图上哪一点
uniform vec4 frame;             // 图的画幅，地图坐标
uniform vec3 lamp;              // 灯在哪：横、纵、离纸多高
uniform vec2 pool;              // 光圈半径、边有多软
uniform float power, rest;      // 灯多亮；没照到的地方剩多少
uniform float steps;            // 影子走几步：停稳了 18，灯在动时 8
const float TALL = 48.;
float high(vec2 p) { return texture2D(form, (p - frame.xy) / frame.zw).b * TALL; }
float grain(vec2 p) { return fract(sin(dot(floor(p), vec2(12.9898, 78.233))) * 43758.5453); }
float soft(vec2 p) {            // 一格格随机数之间圆滑地过渡，水面的波纹用
  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(grain(i), grain(i + vec2(1., 0.)), f.x), mix(grain(i + vec2(0., 1.)), grain(i + 1.), f.x), f.y);
}
void main() {
  vec2 s = vec2(gl_FragCoord.x, screen.y - gl_FragCoord.y);
  vec2 p = origin + vec2(dot(s, axes.xy), dot(s, axes.zw));
  vec2 uv = (p - frame.xy) / frame.zw;
  vec3 base = texture2D(colour, uv).rgb;
  base *= base;
  vec3 f = texture2D(form, uv).rgb, m = texture2D(stuff, uv).rgb;
  float wet = m.r, open = m.g, water = smoothstep(.72, .95, wet) * step(f.b * TALL, .8);
  vec2 slope = f.rg * 2. - 1.;
  if (water > 0.) slope = water * .62 * (vec2(soft(p * vec2(.05, .16)), soft(p * vec2(.06, .15) + 40.)) + vec2(soft(p * vec2(.14, .42) + 9.), soft(p * vec2(.16, .40) + 70.)) * .7 - .85);
  vec3 n = vec3(slope, sqrt(max(.04, 1. - dot(slope, slope))));
  vec3 to = vec3(lamp.xy - p, lamp.z);
  float far = length(to.xy);
  vec3 l = normalize(to);
  float ring = 1. - smoothstep(pool.x * (1. - pool.y), pool.x, far);
  // 影子：往灯那边走，路上有比光线高的楼就挡住了；离楼越远边越软
  float here = f.b * TALL, climb = l.z / max(length(l.xy), .001) * .62, block = 0.;
  vec2 way = to.xy / max(far, .001);
  float jitter = grain(gl_FragCoord.xy) * .8 + .2;
  for (int i = 0; i < 18; i++) {
    if (ring * power < .02 || float(i) >= steps) break;                     // 灯照不到的地方不用算
    float at = (float(i) + jitter) * 18. / steps, d = at * (1.1 + at * .20);
    if (d > far) break;
    block = max(block, (high(p + way * d) - here - .5 - d * climb) / (.8 + d * .07));
  }
  float clear = 1. - clamp(block, 0., 1.) * .92;
  float fall = ring / (1. + 3.4 * far * far / (pool.x * pool.x));
  float hit = max(dot(n, l), 0.);
  vec3 half_ = normalize(l + vec3(0., 0., 1.));
  float shine = pow(max(dot(n, half_), 0.), mix(mix(22., 90., wet), 420., water)) * mix(.10 + wet * wet * 1.5, 4.2, water);      // 水是一粒粒碎光，不是一片亮
  float rim = pow(max(dot(n, normalize(vec3(l.xy, .25))), 0.), 3.) * (1. - n.z);           // 朝灯那条楼边
  vec3 warm = vec3(1.50, .825, .355) * power * fall;
  // 没有灯的地方也有天光：从左上来的一点冷光，楼还立得住
  float sky = .42 + .95 * max(dot(n, vec3(-.50, -.55, .67)), 0.);
  vec3 cool = vec3(.062, .096, .148) * rest * sky * open;
  vec3 c = base * (warm * (hit * clear * 1.12 * mix(1., open, .45) + .07 * open) + cool);
  c += warm * clear * (shine * .16 + rim * .10 * open);
  c += vec3(.050, .078, .118) * rest * wet * pow(max(dot(n, normalize(vec3(-.30, -.42, 1.))), 0.), 40.) * .22;
  // 离灯远的地方，城里自己的灯还亮着
  float night = (1. - ring * min(1., power) * .92) * clamp(rest * 1.5, 0., 1.);
  c += vec3(1., .50, .17) * m.b * m.b * night * .20;
  c = c / (1. + c * .62);
  c = sqrt(max(c, 0.));
  c += (grain(gl_FragCoord.xy + 7.) - .5) * .012;
  gl_FragColor = vec4(c, 1.);
}`

const shader = (gl, type, source) => {
  const s = gl.createShader(type)
  gl.shaderSource(s, source)
  gl.compileShader(s)
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s))
  return s
}

export class Lamp {
  /** 显卡用不了时返回 null，外面换成两张图加遮罩 */
  static create(canvas, ready, failed) {
    try {
      const options = { alpha: false, antialias: false, powerPreference: 'high-performance' }
      const gl = canvas.getContext('webgl2', options) ?? canvas.getContext('webgl', options)
      return gl ? new Lamp(canvas, gl, ready, failed) : null
    } catch (error) {
      console.warn('城图画不了，换成静态的', error)
      return null
    }
  }

  constructor(canvas, gl, ready, failed) {
    Object.assign(this, { canvas, gl, loaded: 0 })
    const program = gl.createProgram()
    gl.attachShader(program, shader(gl, gl.VERTEX_SHADER, VERTEX))
    gl.attachShader(program, shader(gl, gl.FRAGMENT_SHADER, FRAGMENT))
    gl.bindAttribLocation(program, 0, 'a')
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program))
    gl.useProgram(program)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    this.at = Object.fromEntries(['colour', 'form', 'screen', 'axes', 'origin', 'frame', 'lamp', 'pool', 'power', 'rest', 'steps', 'stuff'].map(name => [name, gl.getUniformLocation(program, name)]))
    gl.uniform4f(this.at.frame, FRAME[0], FRAME[1], FRAME[2] - FRAME[0], FRAME[3] - FRAME[1])
    // 图在后台解码，再趁空一张张交给显卡：三张都很大，挤在一帧里会卡一下
    const idle = window.requestIdleCallback ?? (run => setTimeout(run, 30))
    ;[['colour', 'webp'], ['form', 'avif'], ['stuff', 'webp']].forEach(([name, kind], i) => {
      fetch(new URL(`img/city-${name}.${kind}`, import.meta.url)).then(answer => { if (!answer.ok) throw new Error(answer.status); return answer.blob() })
        .then(blob => createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))
        .then(image => idle(() => this.upload(name, i, image, ready), { timeout: 300 }))
        .catch(error => { if (!this.gone) { console.info('城图取不到或读不了，换成静态的', error); this.gone = true; failed?.() } })
    })
  }

  upload(name, i, image, ready) {
    const { gl } = this
    if (this.gone) return image.close()
    gl.activeTexture(gl.TEXTURE0 + i)
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture())
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image)
    image.close()
    const small = 'texStorage2D' in gl              // 缩小着看时不起麻点，要新一点的显卡接口
    if (small) gl.generateMipmap(gl.TEXTURE_2D)
    for (const [key, value] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, small ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    gl.uniform1i(this.at[name], i)
    this.loaded += 1
    if (this.loaded === PICTURES) ready?.()
  }

  /** map 是 layout.js 里的那张对应关系：屏幕怎么落到地图上 */
  resize(width, height, density, map) {
    Object.assign(this, { width, height, map, best: Math.min(density, 1.5, 2600 / width), scale: 0 })
  }

  /** 灯在动时画得粗一点、省一点，停稳了再画一遍细的 */
  fit(scale) {
    if (scale === this.scale) return
    this.scale = scale
    const { canvas, gl, map } = this
    canvas.width = Math.round(this.width * scale)
    canvas.height = Math.round(this.height * scale)
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.uniform2f(this.at.screen, canvas.width, canvas.height)
    const [o, x, y] = [map.back(0, 0), map.back(1, 0), map.back(0, 1)]
    gl.uniform4f(this.at.axes, (x[0] - o[0]) / scale, (y[0] - o[0]) / scale, (x[1] - o[1]) / scale, (y[1] - o[1]) / scale)
    gl.uniform2f(this.at.origin, ...o)
  }

  draw({ x, y, high, pool, soft, power, rest, moving = false }) {
    if (this.loaded < PICTURES) return
    const { gl, at } = this
    this.fit(moving ? this.best * .7 : this.best)
    gl.uniform1f(at.steps, moving ? 8 : 18)
    gl.uniform3f(at.lamp, x, y, high)
    gl.uniform2f(at.pool, pool, soft)
    gl.uniform1f(at.power, power)
    gl.uniform1f(at.rest, rest)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
