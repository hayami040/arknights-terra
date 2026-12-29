// 人物页的纸和火，用显卡画：一张旧红纸从一条缝往两边烧开，停稳以后边上的炭还一明一暗。照 PV 1:15.25–1:17.5。
// 火线是真的往纸里咬：缺口长在纸上不动，火走到哪、哪里才缺，所以每一刻的边都不一样。
// 停稳后只重画左右两条边和左下角，中间那张纸不动，也不重画。
//
// 坐标都是网页的像素，左上是原点。纸和花纹两张图由 tools/site/orgs/afterglow_textures.py 出。

const PLACE = `#version 300 es
layout(location = 0) in vec2 aPlace;
void main() { gl_Position = vec4(aPlace, 0., 1.); }`

const PAPER = `#version 300 es
precision highp float;
uniform sampler2D uPage, uBurn;
uniform vec2 uView, uFit;                           // 画面多大；纸图铺满时横竖各露出几成
uniform vec4 uGap;                                  // 火线：左边走到哪、右边走到哪、缝的中线、缝竖着张到多高（像素）
uniform float uFrom, uScale, uDensity, uTime, uHeat, uDark, uLive, uMove, uBite;      // 从哪个高度裂开；缩放；屏幕密度；秒；纸还多烫；外面多黑；炭动几成；火走得多猛；缺口咬多深
uniform vec2 uCorner;                               // 左下角烧掉的一块，宽、高
out vec4 colour;

vec3 burnAt(vec2 p, float size) { return texture(uBurn, p / size).rgb; }

/** 炭火的颜色：暗红、朱红、橙、浅黄 */
vec3 ember(float t) {
  vec3 c = mix(vec3(.10, .004, .003), vec3(.58, .034, .018), smoothstep(.02, .36, t));
  c = mix(c, vec3(.90, .115, .045), smoothstep(.34, .66, t));
  c = mix(c, vec3(1., .33, .11), smoothstep(.64, .92, t));
  return mix(c, vec3(1., .72, .40), smoothstep(.92, 1.20, t));
}

/** 离火线多远：正的是纸，负的已经烧掉。第二个数是缺口咬多深：左下角要给按钮和单子让位，咬浅一点 */
vec2 front(vec2 p) {
  float side = min(p.x - uGap.x, uGap.y - p.x);
  float ends = (uGap.w - abs(p.y - uFrom)) * .42;               // 刚裂开时上下两头是尖的
  vec2 q = vec2(max(p.x, 0.), max(uView.y - p.y, 0.)) / max(uCorner, vec2(1.));
  vec2 q2 = q * q, q4 = q2 * q2;
  float corner = (pow(q4.x * q.x + q4.y * q.y, .2) - 1.) * max(min(uCorner.x, uCorner.y), 1.) * .86;
  return vec2(min(min(side, ends), corner), mix(1., .42, smoothstep(50., -50., corner - side)));
}

/** 缺口：大口、小口、毛边 */
float bites(vec2 p) {
  float big = burnAt(p + vec2(37., 211.), 640.).r - .52, small = burnAt(p.yx + 90., 215.).r - .52, hair = burnAt(p, 300.).b - .5;
  return (big * (74. + 60. * uMove) + small * (22. + 26. * uMove) + hair * 5.) * uBite;
}

void main() {
  vec2 at = vec2(gl_FragCoord.x, uView.y * uDensity - gl_FragCoord.y) / uDensity, p = at / uScale;
  vec2 edge = front(at); float f = edge.x / uScale + bites(p) * edge.y;
  vec3 paper = texture(uPage, (at / uView - .5) * uFit + .5).rgb;
  vec2 middle = at / uView - .5; float rim = smoothstep(.08, .34, dot(middle, middle));       // 刚烧开时纸是烫的：正中发红，四周偏焦橙（PV 1:15.42）
  paper = mix(paper, paper * mix(vec3(1.30, 1.05, 1.), vec3(1.15, 1.5, .8), rim) + mix(vec3(.17, .016, .014), vec3(.13, .040, .006), rim), uHeat);
  if (f > 190.) {                                               // 纸的中间，火照不到
    colour = vec4(paper, 1.);
    return;
  }
  vec3 char3 = burnAt(p, 330.); float fine = burnAt(p, 150.).b, slow = burnAt(p + vec2(0., uTime * 5.), 410.).g, quick = burnAt(p * vec2(1., .8) + vec2(uTime * 3., -uTime * 7.), 260.).b;
  float breath = mix(.80, .46 + .62 * slow + .34 * (quick - .5), uLive);       // 炭一明一暗，一段一段的
  float rough = f + (fine - .5) * 9. + (char3.g - .5) * 12.;

  // 纸：离火越近越焦，先发褐、再发黑；最边上卷起来一点，迎着光亮一线
  float scorch = exp(-max(rough, 0.) / 38.), soot = 1. - smoothstep(3., 24., rough);
  paper *= mix(vec3(1.), vec3(.22, .13, .13), scorch);
  paper += vec3(.115, .035, .018) * exp(-pow((rough - 28.) / 7., 2.)) * (.5 + fine) * (1. - uHeat);
  paper = mix(paper, vec3(.022, .010, .010) + .030 * (char3.g - .4), soot);
  paper += ember(.40) * exp(-max(f, 0.) / 11.) * .50 * breath;

  // 炭：龟裂的一块块，朝着火的那一面被照红，离火远了只剩一点灰的反光
  float step_ = 2.2; float hx = burnAt(p + vec2(step_, 0.), 330.).g - char3.g, hy = burnAt(p + vec2(0., step_), 330.).g - char3.g;
  vec2 to = vec2(dFdx(f), -dFdy(f)); to /= max(length(to), 1e-4);
  float facing = clamp(.42 - dot(vec2(hx, hy), to) * 5.2, 0., 1.6), sky = clamp(.24 + hy * 3.6 - hx * 1.2, 0., 1.), depth = max(-f, 0.);
  vec3 coal = vec3(.016, .011, .011) * (.4 + 1.3 * char3.g) + vec3(.060, .050, .050) * sky * smoothstep(.45, .95, char3.g) * (.35 + .65 * fine);
  coal += ember(.34) * facing * exp(-depth / 20.) * .55 * breath;
  float seam = smoothstep(.40, .20, char3.g);                   // 缝里还红着
  coal += ember(.34 + .26 * breath) * seam * exp(-depth / 21.) * (.15 + .75 * breath) * (1. + uMove);
  float lone = smoothstep(.66, .80, burnAt(p + 400., 520.).g * .5 + burnAt(p, 190.).b * .5 + .10 * uMove) * exp(-depth / (60. + 90. * uMove));
  coal += ember(.44 + .3 * quick) * lone * (.25 + .6 * breath) * (.35 + uMove);          // 掉下来的碎屑，零星还烧着

  // 火线：窄窄一道，粗细不匀，有的地方烧透了发黄
  float wide = .9 + 2.3 * slow + 2.6 * uMove, core = exp(-pow(abs(f + 1.2) / wide, 1.5)), hot = .40 + .50 * breath + .34 * (quick - .5) + .22 * uMove;
  float isPaper = smoothstep(-1., 1., f);
  vec3 c = mix(coal, paper, isPaper);
  c = mix(c, ember(hot), clamp(core * (.50 + .62 * breath), 0., 1.));
  c += ember(.42) * exp(-abs(f) / 8.) * .30 * breath + ember(.26) * exp(-abs(f) / 40.) * .15 * breath;

  // 飘起来的火星：一格里一颗，往上走，左右晃
  for (int k = 0; k < 2; k += 1) {
    float s = k == 0 ? 74. : 118.; vec2 g = p / s + vec2(float(k) * .37, uTime * (k == 0 ? .16 : .10)); vec2 i = floor(g); vec3 h = fract(sin(vec3(dot(i, vec2(127.1, 311.7)), dot(i, vec2(269.5, 183.3)), dot(i, vec2(419.2, 371.9)))) * 43758.5);
    vec2 o = vec2(.5 + .32 * sin(uTime * (.5 + h.x) + h.y * 6.3), .2 + .6 * h.z); float d = length((g - i - o) * s), life = max(0., sin(uTime * (.7 + h.x * .9) + h.z * 6.3));
    c += ember(.86) * smoothstep(1.9 + h.y, .2, d) * life * step(.70 - .3 * uMove, h.x) * exp(-abs(f) / (44. + 90. * uMove)) * uLive;
  }

  // 烧掉的地方：离火远的一片是平的黑，刚烧开时底下的舞台还透得出来
  float solid = max(uDark, smoothstep(-120., -34., f));
  c = mix(vec3(.027, .016, .020), c, smoothstep(-190., -60., f));
  colour = vec4(c * solid, solid);
}`

const NAMES = ['uPage', 'uBurn', 'uView', 'uFit', 'uGap', 'uFrom', 'uScale', 'uDensity', 'uTime', 'uHeat', 'uDark', 'uLive', 'uMove', 'uBite', 'uCorner']
const EDGE = 150                       // 停稳后每条边重画多宽（设计稿的像素）
const BEAT = 1000 / 30                 // 停稳后一秒画几遍

export class Burn {
  /** 没有显卡画布就返回 null，用画好的焦边图代替 */
  static on(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: true, powerPreference: 'low-power' })
    if (!gl) return null
    try {
      return new Burn(canvas, gl)
    } catch (error) {
      console.warn(error)
      return null
    }
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl, ready: false, lost: false, state: null, since: performance.now(), timer: 0, frame: 0, drawn: 0 })
    canvas.addEventListener('webglcontextlost', event => {
      event.preventDefault()
      this.lost = true
      this.rest()
    })
    canvas.addEventListener('webglcontextrestored', () => {
      this.lost = false
      this.prepare()
      this.fill()
      if (this.state) this.draw(this.state)
    })
    this.prepare()
  }

  prepare() {
    const { gl } = this
    const program = gl.createProgram()
    for (const [kind, source] of [[gl.VERTEX_SHADER, PLACE], [gl.FRAGMENT_SHADER, PAPER]]) {
      const shader = gl.createShader(kind)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(program))
    gl.useProgram(program)
    this.at = Object.fromEntries(NAMES.map(name => [name, gl.getUniformLocation(program, name)]))
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    gl.uniform1i(this.at.uPage, 0)
    gl.uniform1i(this.at.uBurn, 1)
  }

  /** 两张图。先在别的线程解开，传给显卡时才不卡 */
  async load(page, burn) {
    const open = async url => {
      const answer = await fetch(url)
      if (!answer.ok) throw new Error(`${answer.status} ${url}`)
      return createImageBitmap(await answer.blob(), { colorSpaceConversion: 'none' })
    }
    this.pictures = await Promise.all([open(page), open(burn)])
    this.fill()
  }

  fill() {
    const { gl, pictures } = this
    if (!pictures || this.lost || this.gone) return
    pictures.forEach((picture, i) => {
      gl.activeTexture(gl.TEXTURE0 + i)
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture())
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, picture)
      gl.generateMipmap(gl.TEXTURE_2D)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
      const wrap = i ? gl.REPEAT : gl.CLAMP_TO_EDGE
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap)
    })
    this.ready = true
    if (this.state) this.draw(this.state)
  }

  resize(width, height, density) {
    Object.assign(this, { width, height, density: Math.min(2, density) })
    this.canvas.width = Math.round(width * this.density)
    this.canvas.height = Math.round(height * this.density)
  }

  /** 画一遍。state：left、right 火线走到哪，x、y 从哪裂开，tall 缝张多高，corner 左下角 [宽, 高]，k 缩放，heat、dark、move、bite，still 停稳了没有，calm 不许动 */
  draw(state) {
    this.state = state
    if (!this.ready || this.lost) return
    const { gl, at, width, height, density } = this
    const { drawingBufferWidth: across, drawingBufferHeight: down } = gl
    const [pw, ph] = [this.pictures[0].width, this.pictures[0].height]
    const cover = Math.max(width / pw, height / ph)
    gl.viewport(0, 0, across, down)
    gl.disable(gl.SCISSOR_TEST)
    gl.uniform2f(at.uView, width, height)
    gl.uniform2f(at.uFit, width / (pw * cover), height / (ph * cover))
    gl.uniform4f(at.uGap, state.left, state.right, state.x, state.tall)
    gl.uniform1f(at.uFrom, state.y)
    gl.uniform1f(at.uScale, state.k)
    gl.uniform1f(at.uDensity, density)
    gl.uniform1f(at.uTime, ((performance.now() - this.since) / 1000) % 600)
    gl.uniform1f(at.uHeat, state.heat)
    gl.uniform1f(at.uDark, state.dark)
    gl.uniform1f(at.uLive, state.calm ? 0 : 1)
    gl.uniform1f(at.uMove, state.move)
    gl.uniform1f(at.uBite, state.bite)
    gl.uniform2f(at.uCorner, ...state.corner)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
    this.drawn += 1
    if (state.still && !state.calm) this.glow()
    else this.rest()
  }

  /** 停稳以后：边上的炭慢慢地亮、慢慢地暗 */
  glow() {
    if (this.frame) return
    let last = 0
    const beat = now => {
      this.frame = requestAnimationFrame(beat)
      if (now - last < BEAT - 4 || !this.ready || this.lost) return
      last = now
      const { gl, at, state, density, height } = this
      const { drawingBufferWidth: across, drawingBufferHeight: down } = gl
      const reach = EDGE * state.k
      gl.uniform1f(at.uTime, ((now - this.since) / 1000) % 600)
      gl.enable(gl.SCISSOR_TEST)
      const [l, r] = [Math.ceil((state.left + reach) * density), Math.floor((state.right - reach) * density)]
      for (const [x, y, w, h] of [[0, 0, l, down], [r, 0, across - r, down], [l, 0, Math.ceil((state.corner[0] + reach) * density) - l, Math.ceil((state.corner[1] + reach) * density)]]) {
        if (w <= 0 || h <= 0) continue
        gl.scissor(x, y, w, Math.min(h, height * density))
        gl.drawArrays(gl.TRIANGLES, 0, 3)
      }
      this.drawn += 1
    }
    this.frame = requestAnimationFrame(beat)
  }

  rest() {
    cancelAnimationFrame(this.frame)
    this.frame = 0
  }

  destroy() {
    this.gone = true
    this.rest()
    this.pictures?.forEach(picture => picture.close())
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
