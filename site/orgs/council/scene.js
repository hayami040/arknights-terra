// 大殿和雪，用显卡画在一张画布上。图都是渲好的（art/orgs/council/hall.py、snow.py），这里管它们怎么换：
// 雪白里显出大殿（open）、点了人殿里从暖光转成冷光（dim）、风雪从右往左盖过来（gust）、雪地里显出家徽（settled、press）。
// 每件事都只由一个数决定，走到一半往回走，画面原样退回去。停稳以后还活着的三样：天窗的光柱随云慢慢明暗、窗外落雪、雪地上贴地吹过的雪雾；系统要求少动时不动。
const BEAT = 1000 / 30                 // 停稳以后一秒画三十遍
const VERTEX = '#version 300 es\nin vec2 at;void main(){gl_Position=vec4(at*2.-1.,0,1);}'
const FRAGMENT = `#version 300 es
precision highp float;
uniform vec2 view; uniform float density, unit, open, dim, gust, press, settled, time, alive;
uniform vec4 hall, page, seal; uniform sampler2D warm, cold, live, field, crest;
out vec4 colour;
const vec3 WHITE = vec3(.969, .969, .980), DARK = vec3(.040, .042, .046), GREY = vec3(.3, .55, .15);

float hash(vec2 p) { p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float cloud(vec2 p) { return noise(p) * .5 + noise(p * 2.03 + 7.) * .27 + noise(p * 4.1 + 3.) * .15 + noise(p * 8.3) * .08; }

vec3 room(vec2 p) {
  vec2 h = (p - hall.xy) / hall.zw;
  if (h.x < 0. || h.x > 1. || h.y < 0. || h.y > 1.) return DARK;
  vec3 c = mix(texture(warm, h).rgb, texture(cold, h).rgb, dim);
  if (alive > 0.) {
    vec3 m = texture(live, h).rgb; vec2 q = h * hall.zw / unit;
    float beam = noise(vec2(q.x / 34. + time * .035, time * .11)) * .6 + noise(vec2(q.x / 90. - time * .02, time * .07 + 5.)) * .4;      // 一道一道各自明暗，再加整片云影
    c += m.g * .5 * (beam - .5) * 1.15 * alive * (1. - dim * .8) * vec3(1., .86, .66);
    float flake = smoothstep(.74, .93, noise(vec2(q.x / 1.5 + sin(q.y / 40. + time * .6) * .9, q.y / 2.3 - time * 9.))) + smoothstep(.72, .92, noise(vec2(q.x / 2.4 + sin(q.y / 52. - time * .5) * .9 + 40., q.y / 3.6 - time * 8.4))) * .8;          // 逆着光的雪片：细、淡，落得不快
    c *= 1. - m.r * alive * flake * vec3(.10, .13, .16);
  }
  return c;
}

vec3 ground(vec2 p) {
  vec2 k = (p - page.xy) / page.zw;
  vec3 c = mix(WHITE, texture(field, k).rgb, settled);
  vec2 s = (p - seal.xy) / seal.zw;
  if (press > 0. && s.x > 0. && s.x < 1. && s.y > 0. && s.y < 1.) {                  // 最深的影子先出来，再是边，最后整个变清（片子 0:41.50–0:42.10）
    vec3 e = textureLod(crest, s, mix(4.5, 0., smoothstep(.0, .75, press))).rgb;
    if (press >= 1.) e = texture(crest, s).rgb;
    float deep = clamp((1. - dot(e, GREY)) / .40, 0., 1.);
    vec2 rim = smoothstep(vec2(0.), vec2(.07), 1. - s);                                // 右边、下边和雪地软接，压缩过的图边上差一点点也看不出线
    c = mix(c, e, smoothstep(0., .42, press * 1.42 - (1. - deep)) * rim.x * rim.y);
  }
  if (alive > 0.) {                                                                   // 贴着雪面吹过去的雪雾，只在低处、右边，字底下很淡
    vec2 g = p / unit; float low = smoothstep(.30, .95, g.y / 900.) * .8 + .2;
    float veil = noise(vec2(g.x / 210. + time * .55, g.y / 12. + sin(g.x / 160. + time * .3))) * noise(vec2(g.x / 520. + time * .34, g.y / 58. + 9.));
    c = mix(c, vec3(.975, .981, .991), smoothstep(.26, .62, veil) * .55 * low * alive * settled);
  }
  return c;
}

void main() {
  vec2 p = vec2(gl_FragCoord.x, view.y * density - gl_FragCoord.y) / density;
  if (gust <= 0. && open >= 1.) { colour = vec4(room(p), 1.); return; }                // 平时只有大殿
  if (gust >= 1.) { colour = vec4(ground(p), 1.); return; }                            // 平时只有雪
  vec3 c = vec3(0.);
  float front = mix(view.x * 1.30, -view.x * .30, gust);
  vec2 g = p / unit;
  float ragged = (cloud(vec2(g.x / 260., g.y / 34.)) - .5) * .34 * view.x;
  float white = gust <= 0. ? 0. : smoothstep(front - view.x * .16, front + view.x * .10, p.x + ragged);
  if (white < 1.) {
    vec2 h = (p - hall.xy) / hall.zw;
    float order = dot(textureLod(warm, clamp(h, 0., 1.), 2.5).rgb, GREY);                                    // 暗的先显，亮的最后
    float gone = smoothstep(order * .92, order * .92 + .22 , open * 1.16 + (noise(g / 26.) - .5) * .10 * (1. - open));
    c = mix(WHITE, room(p), open >= 1. ? 1. : open <= 0. ? 0. : gone);
    if (gust > 0.) {                                                                                         // 白到之前，先有横着飞的雪粒
      float ahead = smoothstep(.0, .10, gust) * smoothstep(front - view.x * .95, front, p.x);
      float grain = smoothstep(.80, .97, noise(vec2(g.x / 46. + gust * 46., g.y / 1.7))) * .65 + smoothstep(.70, .95, noise(vec2(g.x / 120. + gust * 30., g.y / 7.))) * .4;
      c = mix(c, WHITE, clamp(ahead * (grain + ahead * .28), 0., 1.));
    }
  }
  if (white > 0.) c = mix(c, ground(p), white);
  colour = vec4(c, 1.);
}`

const NAMES = ['view', 'density', 'unit', 'open', 'dim', 'gust', 'press', 'settled', 'time', 'alive', 'hall', 'page', 'seal']
const UNITS = ['warm', 'cold', 'live', 'field', 'crest']

export class Scene {
  static create(canvas, reducedMotion) {
    try {
      const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' })
      return gl ? new Scene(canvas, gl, reducedMotion) : null
    } catch (error) {
      console.warn('大殿改用普通图片', error)
      return null
    }
  }

  constructor(canvas, gl, reducedMotion) {
    Object.assign(this, { canvas, gl, reducedMotion, pictures: new Map(), on: {}, ready: false, last: '', loop: 0, drawn: 0, since: performance.now() })
    const program = gl.createProgram()
    for (const [kind, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(kind)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program))
    gl.useProgram(program)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 2, 0, 0, 2]), gl.STATIC_DRAW)
    const at = gl.getAttribLocation(program, 'at')
    gl.enableVertexAttribArray(at)
    gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0)
    this.at = Object.fromEntries(NAMES.map(name => [name, gl.getUniformLocation(program, name)]))
    UNITS.forEach((name, i) => gl.uniform1i(gl.getUniformLocation(program, name), i))
    this.blank = this.texture(new ImageData(new Uint8ClampedArray([247, 247, 250, 255]), 1, 1))              // 图还没到时先垫一片雪白
  }

  texture(source) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.activeTexture(gl.TEXTURE0)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source)
    gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
    return texture
  }

  /** 取一张图、变成显卡能用的；在别的线程里解开，不卡动画。取过的记着 */
  picture(url) {
    if (!this.pictures.has(url)) this.pictures.set(url, fetch(url).then(reply => (reply.ok ? reply.blob() : Promise.reject(new Error(`${reply.status} ${url}`)))).then(blob => createImageBitmap(blob)).then(bitmap => {
      if (this.gone) return null
      const texture = this.texture(bitmap)
      bitmap.close()
      return texture
    }).catch(error => { this.pictures.delete(url); throw error }))
    return this.pictures.get(url)
  }

  /** 换成这一套：room 大殿暖、冷、哪里会动三张，snow 雪地一张，crests 五枚家徽。大殿齐了就开场，雪趁空再取 */
  async use({ room, snow, crests }, done, failed) {
    const wanted = this.wanted = room[0]
    const mine = () => this.wanted === wanted && !this.gone
    const got = await Promise.all(room.map(url => this.picture(url))).catch(() => null)
    if (!mine()) return
    if (!got) return this.ready ? undefined : failed()
    Object.assign(this.on, { warm: got[0], cold: got[1], live: got[2], field: null, crests: {} })
    this.ready = true
    this.last = ''
    this.canvas.style.opacity = 1
    done()
    for (const [name, url] of [['field', snow], ...Object.entries(crests)]) {                                  // 一张一张来，不挤在同一帧
      const texture = await this.picture(url).catch(() => null)
      if (!mine()) return
      if (name === 'field') this.on.field = texture
      else this.on.crests[name] = texture
      this.last = ''
      if (this.state) this.render(this.state)
    }
  }

  resize(width, height, density) {
    this.size = [width, height]
    this.density = density
    Object.assign(this.canvas, { width: Math.round(width * density), height: Math.round(height * density) })
    this.last = ''
  }

  /** open 大殿显出几成；dim 转成冷光几成；gust 风雪盖到几成；press 家徽显出几成；settled 雪面显出几成；crest 是哪一家；hall、page、seal 三张图各铺在哪（左 上 宽 高） */
  render(state) {
    if (!this.ready || this.gone) return
    this.state = state
    const { open, dim, gust, press, settled, crest } = state
    const now = [open, dim, gust, press, settled, crest].join()
    if (now !== this.last) {
      this.last = now
      this.draw(performance.now())
    }
    if (!this.loop && !this.reducedMotion?.matches) this.loop = requestAnimationFrame(time => this.beat(time))
  }

  beat(now) {
    this.loop = 0
    if (this.gone || this.reducedMotion?.matches) return
    if (now - this.drawn > BEAT - 4) this.draw(now)
    this.loop = requestAnimationFrame(time => this.beat(time))
  }

  draw(now) {
    const { gl, at, on, blank, state } = this
    this.drawn = now
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    const seal = on.crests[state.crest]
    ;[on.warm, on.cold, on.live, on.field ?? blank, seal ?? blank].forEach((texture, i) => {
      gl.activeTexture(gl.TEXTURE0 + i)
      gl.bindTexture(gl.TEXTURE_2D, texture)
    })
    gl.uniform2f(at.view, ...this.size)
    for (const name of ['hall', 'page', 'seal']) gl.uniform4f(at[name], ...state[name])
    const numbers = { ...state, density: this.density, press: seal ? state.press : 0, time: ((now - this.since) / 1000) % 3600, alive: this.reducedMotion?.matches ? 0 : 1 }
    for (const name of ['density', 'unit', 'open', 'dim', 'gust', 'press', 'settled', 'time', 'alive']) gl.uniform1f(at[name], numbers[name])
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  destroy() {
    this.gone = true
    cancelAnimationFrame(this.loop)
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
