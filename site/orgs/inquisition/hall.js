// 灯塔内壁那面墙，用显卡画。一张没点灯的底，加上每盏灯各自照出来的光，按它这时的亮度乘上去再加起来；再加三样活的：灯周围的雾气、飘着的灰、台沿下面水里的倒影。
// 灯光图是灰度的，三盏一张，放在红绿蓝里，存之前开过平方；料子的颜色另有一张小图。怎么拍、怎么存见 art/orgs/inquisition/hall.py、export.py；light、tone 和 art/orgs/inquisition/tone.py 是同一份算式。

const VERTEX = `#version 300 es
in vec2 at; out vec2 u; void main() { u = at; gl_Position = vec4(at.x * 2. - 1., 1. - at.y * 2., 0., 1.); }`
const FRAGMENT = `#version 300 es
precision highp float; in vec2 u; out vec4 colour;
uniform sampler2D base, a, b, c, fire, hue, noise; uniform vec4 shot; uniform vec2 size; uniform vec3 seats[9]; uniform float lamps[9], flames, dark, time, shore, scale;
const vec3 GREY = vec3(.3, .59, .11);
vec3 light(float s, float w) {
  float e = s * s * 1.75 * w, k = smoothstep(-4.4228, .0953, log(max(e, 1e-5)));
  return e * mix(vec3(1.75, .56, .54), mix(vec3(.66, .52, 1.10), vec3(1.19, .78, 1.00), k), clamp((w - .10) / .5, 0., 1.));
}
vec3 wall(vec2 q, float blur) {
  vec3 s = texture(base, q, blur).rgb, x = texture(a, q, blur).rgb, y = texture(b, q, blur).rgb, z = texture(c, q, blur).rgb;
  vec3 l = light(x.r, lamps[0]) + light(x.g, lamps[1]) + light(x.b, lamps[2]) + light(y.r, lamps[3]) + light(y.g, lamps[4]) + light(y.b, lamps[5]) + light(z.r, lamps[6]) + light(z.g, lamps[7]) + light(z.b, lamps[8]);
  float f = texture(fire, q, blur).r;
  return s * s * .5 + l * texture(hue, q).rgb * 2. + f * f * 3. * vec3(1., .62, .74) * flames;
}
void main() {
  vec2 p = u * size, q = (p - shot.xy) / shot.zw;
  float deep = (p.y - shore) / scale;                                   // 过了台沿多少（设计像素）
  vec3 l;
  if (deep < 0.) l = wall(clamp(q, 0., 1.), 0.);
  else {                                                                // 水：把墙倒过来，越往下越散，被慢慢推着走的波纹扯歪
    vec2 w = vec2(p.x / scale, deep);
    float far = 1. / (1. + deep * .02), n1 = texture(noise, vec2(w.x * .0016 + time * .006, w.y * .011 - time * .011)).r, n2 = texture(noise, vec2(w.x * .0043 - time * .009, w.y * .034 - time * .017)).g;
    float swell = (n1 + n2 - 1.) * (5. + deep * .22);
    vec2 back = vec2(p.x + swell * scale * .7, shore - (deep * 1.12 + swell * .8 + 3.) * scale);
    float murk = texture(noise, vec2(w.x * .0021, w.y * .009)).b;
    l = wall(clamp((back - shot.xy) / shot.zw, 0., 1.), 1.2 + deep * .022) * mix(1.05, .62, smoothstep(0., 90., deep)) * mix(.55, 1.15, murk) + vec3(.0012, .0016, .0024);
    l += l * smoothstep(.60, .86, n2) * .9 * far;                       // 波峰上碎碎的亮
    l *= smoothstep(-1., 3., deep) * .85 + .15;
  }
  // 雾气：光在湿空气里散开，离灯越近越浓，被两层慢慢飘的雾打散
  vec2 v = p / scale; float mist = texture(noise, v * vec2(.00085, .0011) + vec2(time * .0045, -time * .0021)).r * .65 + texture(noise, v * vec2(.0021, .0026) + vec2(-time * .0060, -time * .0052)).g * .35;
  mist = mix(.30, 1.5, smoothstep(.28, .74, mist));
  vec3 air = vec3(0.);
  for (int i = 0; i < 9; i++) {
    vec2 d = (p - seats[i].xy) / scale; float r = length(d * vec2(1., .92)), near = 26. / (r + 26.);
    float w = lamps[i]; air += w * (near * near * .10 + near * exp(-r * .0062) * .062 * mist) * mix(vec3(1.5, .42, .40), mix(vec3(.62, .46, 1.05), vec3(1.10, .74, .98), near), clamp((w - .10) / .5, 0., 1.));
  }
  l += air * (deep > 0. ? .35 : 1.);
  l *= dark;
  float edge = length((u - vec2(.5, .47)) * vec2(1.04, .98)); l *= 1. - .42 * smoothstep(.42, .78, edge);
  float raw = dot(l, GREY); l *= 1.72 * raw / (raw + .055);                 // 暗处再压一把，黑的才是黑的
  float lum = dot(l, GREY);
  l *= (1. - exp(-lum * 1.5)) / max(lum, 1e-5);
  l = mix(l, vec3(1., .95, .98), clamp((lum - .9) / 3.4, 0., 1.));
  l = clamp(l, 0., 1.);
  l = pow(l, vec3(1. / 2.1)) * (.92 + .08 * l);
  l += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255.;          // 暗处的过渡不起一道道的边
  colour = vec4(l, 1.);
}`
// 灰：每一粒慢慢飘，飘进哪盏灯的光里就亮起来
const DUST = 150
const DUST_VERTEX = `#version 300 es
in vec4 seed; uniform vec2 size; uniform vec3 seats[9]; uniform float lamps[9], time, scale, dark, density, shore; out vec4 tint;
void main() {
  vec2 area = size / scale + 80.;
  vec2 p = fract(seed.xy + vec2(time * (.0035 + .006 * seed.z) * (seed.w > .5 ? 1. : -1.), -time * (.002 + .007 * seed.w)) + .012 * vec2(sin(time * .31 + seed.z * 40.), cos(time * .23 + seed.w * 40.))) * area - 40.;
  vec3 l = vec3(0.);
  for (int i = 0; i < 9; i++) { float r = length(p - seats[i].xy / scale), n = 1. / (1. + r * r * .00042); l += lamps[i] * n * n * mix(vec3(1.2, .5, .5), vec3(1., .82, 1.), clamp((lamps[i] - .1) * 2., 0., 1.)); }
  float glint = .45 + .55 * sin(time * (.6 + seed.z) + seed.w * 50.);
  tint = vec4(l * glint * dark * .62 * step(p.y * scale, shore), 1.);
  gl_Position = vec4(p * scale / size * 2. * vec2(1., -1.) + vec2(-1., 1.), 0., 1.);
  gl_PointSize = (1.6 + 3.4 * seed.z * seed.z) * scale * density;
}`
const DUST_FRAGMENT = `#version 300 es
precision highp float; in vec4 tint; out vec4 colour;
void main() { float r = length(gl_PointCoord - .5) * 2.; colour = vec4(tint.rgb * smoothstep(1., .1, r), 0.); }`

export const program = (gl, vertex, fragment) => {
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

/** 从网址取一张图做成贴图。wrap 时四边接得上，可以铺开 */
export async function textureFrom(gl, url, { wrap = false, format = gl.RGB } = {}) {
  const answer = await fetch(url)
  if (!answer.ok) throw new Error(`${answer.status} ${url}`)
  const picture = await createImageBitmap(await answer.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })
  const texture = gl.createTexture()
  gl.bindTexture(gl.TEXTURE_2D, texture)
  gl.texImage2D(gl.TEXTURE_2D, 0, format, format, gl.UNSIGNED_BYTE, picture)
  gl.generateMipmap(gl.TEXTURE_2D)
  const edge = wrap ? gl.REPEAT : gl.CLAMP_TO_EDGE
  for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, edge], [gl.TEXTURE_WRAP_T, edge]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
  picture.close()
  return texture
}

const LAYERS = ['base', 'a', 'b', 'c', 'fire', 'hue']

export class Hall {
  /** 没有显卡画布就返回 null，界面改用一张九盏灯都摆好的现成图。ready 在图取到以后叫 */
  static create(canvas, ready) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false })
    return gl ? new Hall(canvas, gl, ready) : null
  }

  constructor(canvas, gl, ready) {
    Object.assign(this, { canvas, gl, ready, sets: new Map() })
    this.program = program(gl, VERTEX, FRAGMENT)
    this.dust = program(gl, DUST_VERTEX, DUST_FRAGMENT)
    this.quad = this.points(this.program.made, 'at', 2, [0, 0, 1, 0, 0, 1, 1, 1])
    let roll = 7
    const random = () => (roll = roll * 16807 % 2147483647) / 2147483647          // 每次打开灰都在同样的地方，截图才对得上
    this.specks = this.points(this.dust.made, 'seed', 4, Array.from({ length: DUST * 4 }, random))
  }

  points(made, name, width, values) {
    const { gl } = this
    const array = gl.createVertexArray()
    gl.bindVertexArray(array)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(values), gl.STATIC_DRAW)
    const at = gl.getAttribLocation(made, name)
    gl.enableVertexAttribArray(at)
    gl.vertexAttribPointer(at, width, gl.FLOAT, false, 0, 0)
    return array
  }

  /** seats 每盏灯的火在哪（窗口像素），次序和 layout.js 的 seat 一样；shore 台沿在多高；scale 设计稿放大几倍 */
  resize(width, height, density, { mode, shot, seats, shore, scale }) {
    Object.assign(this, { mode, shot: [shot[0], shot[1], shot[2], shot[3]], size: [width, height], seats: new Float32Array(seats.flatMap(([x, y]) => [x, y, 0])), shore, scale, density })
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
    if (!this.sets.has(mode)) this.fetch(mode).catch(error => { if (!this.gone) console.error('审判庭的图没取到', error) })
  }

  async fetch(mode) {
    const { gl } = this
    const set = { done: false }
    this.sets.set(mode, set)
    this.noise ??= textureFrom(gl, new URL('img/noise.webp', import.meta.url), { wrap: true })
    set.textures = await Promise.all([...LAYERS.map(key => textureFrom(gl, new URL(`img/hall-${mode}-${key}.webp`, import.meta.url))), this.noise])
    if (this.gone) return
    set.done = true
    this.ready()
  }

  get loaded() {
    return Boolean(this.sets.get(this.mode)?.done)
  }

  /** lamps 九盏灯的亮度；flames 火苗；dark 整面墙乘多少；time 雾、灰、水走到第几秒 */
  draw({ lamps, flames, dark, time = 0 }) {
    if (!this.loaded) return
    const { gl, program: { made, at }, dust } = this
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    gl.disable(gl.BLEND)
    gl.useProgram(made)
    gl.bindVertexArray(this.quad)
    this.sets.get(this.mode).textures.forEach((texture, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, texture); gl.uniform1i(at[LAYERS[i] ?? 'noise'], i) })
    gl.uniform4fv(at.shot, this.shot)
    const share = where => {
      gl.uniform2fv(where.size, this.size)
      gl.uniform3fv(where.seats, this.seats)
      gl.uniform1fv(where.lamps, lamps)
      for (const [key, value] of Object.entries({ dark, time, shore: this.shore, scale: this.scale })) gl.uniform1f(where[key], value)
    }
    share(at)
    gl.uniform1f(at.flames, flames)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    gl.useProgram(dust.made)
    gl.bindVertexArray(this.specks)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE)
    share(dust.at)
    gl.uniform1f(dust.at.density, this.density)
    gl.drawArrays(gl.POINTS, 0, DUST)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
