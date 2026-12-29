// 水面和冰：都用显卡画在同一张画布上。
// 夜里那幅画是分开拍的：底光一张、六处灯光各一张，这里按各自的亮度加起来，灭一盏灯连它的倒影一起灭。
// 冰那层：霜从一点铺开，再照“先后图”裂出一个洞。做法和素材见 docs/次级势力/泽地部族/设计卡.md 第 7 节。

const LIGHTS = ['far', 'ty', 'mg', 'la', 'si', 'ek']
const picture = name => new URL(`img/${name}.webp`, import.meta.url).href
export const still = tall => picture(`night-${tall ? 'tall' : 'wide'}-still`)

const VERTEX = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const COMMON = `precision highp float;
uniform vec2 view; uniform float time; uniform sampler2D noise;
float grain(vec2 q) { return texture2D(noise, q).r; }`

const NIGHT = `${COMMON}
uniform sampler2D base, mask, far, ty, mg, la, si, ek;
uniform vec4 frame; uniform vec3 ground; uniform float show, wave, calm, rune, edge, light[6]; uniform vec4 ring;
vec3 light_of(vec3 c) { vec3 l = mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); return -log(1. - clamp((l - .003) / .98, 0., .996)); }
vec3 screen_of(vec3 x) { vec3 y = (1. - exp(-max(x, 0.))) * .98 + .003; return mix(y * 12.92, 1.055 * pow(y, vec3(1. / 2.4)) - .055, step(.0031308, y)); }
void main() {
  vec2 p = vec2(gl_FragCoord.x, view.y - gl_FragCoord.y), uv = (p - frame.xy) / frame.zw;
  float unit = frame.w / 900.;
  vec2 q = p / unit;
  float water = texture2D(mask, uv).r;
  float a = grain(q * vec2(.0011, .0046) + vec2(time * .006, time * .011)), b = grain(q * vec2(.0031, .0150) - vec2(time * .010, time * .017));
  vec2 push = vec2((a - .5) * 6. + (b - .5) * 5., (b - .5) * 2.4) * water * calm;                    // 停着的时候：水面轻轻动
  float bands = sin(q.y * .115 + (a - .5) * 9. + time * 9.) * .62 + sin(q.y * .31 - time * 13. + b * 6.) * .38;
  push += vec2(bands * 46. + (b - .5) * 60., bands * 9.) * wave;                                       // 进来的时候：一道道横的水纹
  vec2 away = p - ring.xy; float far_ = length(away * vec2(1., 2.7)) / unit, front = ring.z * 300.;
  float ripple = sin((far_ - front) * .16) * exp(-pow((far_ - front) / 34., 2.)) * ring.w;
  push += normalize(away + .001) * ripple * 7. * water;
  uv += push * unit / frame.zw;
  vec2 at = clamp(uv, .0005, .9995);
  vec3 x = light_of(texture2D(base, at).rgb);
  x += light_of(texture2D(far, at).rgb) * light[0] + light_of(texture2D(ty, at).rgb) * light[1] + light_of(texture2D(mg, at).rgb) * light[2];
  x += light_of(texture2D(la, at).rgb) * light[3] + light_of(texture2D(si, at).rgb) * light[4] + light_of(texture2D(ek, at).rgb) * light[5];
  x += vec3(.20, .34, .42) * texture2D(mask, at).g * exp(-pow((at.y - mix(.06, .70, rune)) / .13, 2.)) * step(.001, rune) * step(rune, .999) * 1.6;
  x += vec3(.05, .055, .05) * max(ripple, 0.) * water;
  x = mix(x, vec3(.0085, .0108, .0105), smoothstep(.955, 1.03, uv.y) * edge);                            // 画比窗口矮：下沿接着草的暗色
  gl_FragColor = vec4(mix(ground, screen_of(x), show), 1.);
}`

const ICE = `${COMMON}
uniform sampler2D frost, crack;
uniform vec4 cover, hole; uniform vec2 from; uniform float freeze, open, turn;
void main() {
  vec2 p = vec2(gl_FragCoord.x, view.y - gl_FragCoord.y);
  vec3 ice = texture2D(frost, (p - cover.xy) / cover.zw).rgb;
  float reach = max(length(max(from, view - from)), 1.), d = length(p - from) / reach;
  float n = grain(p / view.y * 1.7) * .6 + grain(p / view.y * 5.3) * .4, lum = dot(ice, vec3(.33));
  float edge = freeze * 1.42 - d + (n - .5) * .46 + (lum - .62) * .5 - .16 * (1. - freeze);
  float cold = smoothstep(0., .10, edge);
  ice += vec3(.16, .18, .19) * (1. - smoothstep(.05, .30, edge)) * step(freeze, .999);
  vec2 h = (p - hole.xy) / hole.zw; vec2 at = h / 1.3 * .5 + .5;
  float t = all(lessThan(abs(at - .5), vec2(.499))) ? texture2D(crack, at).r * 1.4 : 1.4;
  float gone = open * 1.02, wet = smoothstep(-.010, .012, gone - t) * step(.001, open);
  float near = t - gone;
  ice += vec3(.24, .26, .27) * exp(-max(near, 0.) * mix(42., 15., smoothstep(.8, 1., open))) * (.55 + .9 * n) * step(.001, open);                             // 断口：一圈亮的碎冰
  
  float slow = grain(p / view.y * vec2(.5, 1.2) + vec2(time * .004, 0.)), fine = grain(p / view.y * vec2(1.1, 3.1) - vec2(time * .006, 0.));
  float rows = sin(p.y / view.y * 86. + slow * 12. - time * 10.) * .5 + .5;
  vec3 deep = vec3(.078, .106, .137) * (.88 + .22 * slow + .06 * fine) + vec3(.030, .042, .052) * smoothstep(.88, 1.02, t) + vec3(.05, .068, .078) * pow(rows, 3.) * turn;
  float a = cold; vec3 c = mix(ice, deep, wet);
  gl_FragColor = vec4(c * a, a);
}`

export class Water {
  /** 没有显卡画布时返回 null，由界面自己换成静止的图 */
  static on(canvas, colour) {
    const gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'high-performance' })
    return gl ? new Water(gl, canvas, colour) : null
  }

  constructor(gl, canvas, colour) {
    Object.assign(this, { gl, canvas, colour, textures: new Map(), sizes: new Map(), ready: { wide: false, tall: false, ice: false } })
    this.night = this.program(NIGHT)
    this.ice = this.program(ICE)
    const quad = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, quad)
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    this.grain()
  }

  program(fragment) {
    const { gl } = this
    const program = gl.createProgram()
    for (const [kind, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, fragment]]) {
      const shader = gl.createShader(kind)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.bindAttribLocation(program, 0, 'p')
    gl.linkProgram(program)
    const at = {}
    for (let i = gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i -= 1) { const { name } = gl.getActiveUniform(program, i); at[name.replace('[0]', '')] = gl.getUniformLocation(program, name) }
    return { program, at }
  }

  /** 一小块接得上头尾的花纹，水纹、霜都用它 */
  grain() {
    const { gl } = this
    const N = 256
    const total = new Float32Array(N * N)
    let seed = 7
    const random = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646
    for (let cells = 8, weight = 1; cells <= 128; cells *= 2, weight *= .55) {
      const dots = Float32Array.from({ length: cells * cells }, random)
      const soft = v => v * v * (3 - 2 * v)
      for (let y = 0; y < N; y += 1) for (let x = 0; x < N; x += 1) {
        const [u, v] = [x / N * cells, y / N * cells]
        const [i, j] = [Math.floor(u), Math.floor(v)]
        const [s, t] = [soft(u - i), soft(v - j)]
        const [k, l] = [(i + 1) % cells, (j + 1) % cells]
        total[y * N + x] += weight * ((dots[j * cells + i] * (1 - s) + dots[j * cells + k] * s) * (1 - t) + (dots[l * cells + i] * (1 - s) + dots[l * cells + k] * s) * t)
      }
    }
    const [low, high] = total.reduce(([a, b], v) => [Math.min(a, v), Math.max(b, v)], [9, -9])
    const bytes = Uint8Array.from(total, v => (v - low) / (high - low) * 255)
    this.textures.set('noise', this.texture(() => gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, N, N, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, bytes), gl.REPEAT))
  }

  texture(fill, wrap) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    fill()
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, wrap], [gl.TEXTURE_WRAP_T, wrap]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    return texture
  }

  async load(name) {
    if (this.textures.has(name)) return
    const image = new Image()
    image.src = picture(name)
    await image.decode()
    if (this.gone || this.textures.has(name)) return
    const { gl } = this
    this.sizes.set(name, [image.naturalWidth, image.naturalHeight])
    this.textures.set(name, this.texture(() => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image), gl.CLAMP_TO_EDGE))
  }

  /** 取夜里那幅画（横的或竖的）；冰趁空取 */
  async fetch(tall) {
    const shape = tall ? 'tall' : 'wide'
    await Promise.all(['base', 'mask', ...LIGHTS].map(name => this.load(`night-${shape}-${name}`)))
    this.ready[shape] = true
  }

  async fetchIce() {
    await Promise.all(['ice', 'crack-wide', 'crack-tall'].map(name => this.load(name)))
    this.ready.ice = true
  }

  resize(width, height, density) {
    Object.assign(this.canvas, { width: Math.round(width * density), height: Math.round(height * density) })
    Object.assign(this, { density, size: [this.canvas.width, this.canvas.height] })
    this.gl.viewport(0, 0, ...this.size)
  }

  use({ program, at }, pictures) {
    const { gl } = this
    gl.useProgram(program)
    let unit = 0
    for (const [name, file] of Object.entries(pictures)) {
      gl.activeTexture(gl.TEXTURE0 + unit)
      gl.bindTexture(gl.TEXTURE_2D, this.textures.get(file))
      gl.uniform1i(at[name], unit)
      unit += 1
    }
    gl.uniform2f(at.view, ...this.size)
    return at
  }

  /** 画一帧。scene 里的长度都是页面像素 */
  draw({ tall, picture: frame, time, show, wave, calm, rune, lights, ring, freeze, from, open, turn, hole, stacked }) {
    const { gl, density: k } = this
    const shape = tall ? 'tall' : 'wide'
    gl.disable(gl.BLEND)
    if (!this.ready[shape] || !show) {
      gl.clearColor(...this.colour, 1)
      gl.clear(gl.COLOR_BUFFER_BIT)
    } else if (freeze < 1 || !this.ready.ice) {
      const at = this.use(this.night, { noise: 'noise', base: `night-${shape}-base`, mask: `night-${shape}-mask`, ...Object.fromEntries(LIGHTS.map(name => [name, `night-${shape}-${name}`])) })
      gl.uniform1f(at.time, time)
      gl.uniform4f(at.frame, frame.left * k, frame.top * k, frame.width * k, frame.height * k)
      gl.uniform3f(at.ground, ...this.colour)
      gl.uniform1f(at.show, show)
      gl.uniform1f(at.wave, wave)
      gl.uniform1f(at.calm, calm)
      gl.uniform1f(at.rune, rune)
      gl.uniform1f(at.edge, frame.top + frame.height < this.size[1] / k - 1 ? 1 : 0)
      gl.uniform1fv(at.light, lights)
      gl.uniform4f(at.ring, ring[0] * k, ring[1] * k, ring[2], ring[3])
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    }
    if (!freeze || !this.ready.ice) return
    const at = this.use(this.ice, { noise: 'noise', frost: 'ice', crack: stacked ? 'crack-tall' : 'crack-wide' })
    const [w, h] = this.sizes.get('ice')
    const fit = Math.max(this.size[0] / w, this.size[1] / h)
    gl.enable(gl.BLEND)
    gl.uniform1f(at.time, time)
    gl.uniform4f(at.cover, (this.size[0] - w * fit) / 2, (this.size[1] - h * fit) / 2, w * fit, h * fit)
    gl.uniform4f(at.hole, hole.x * k, hole.y * k, hole.rx * k, hole.ry * k)
    gl.uniform2f(at.from, from[0] * k, from[1] * k)
    gl.uniform1f(at.freeze, freeze)
    gl.uniform1f(at.open, open)
    gl.uniform1f(at.turn, turn)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
