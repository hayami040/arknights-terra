// 炉心的火，用显卡画：一团团翻着的白热、往炉壁上舔的火舌、飘起来的火星。
// 火压下去（press 从 0 到 1）时，面上结成一块块黑炭，只剩缝里透红。照巴别塔 PV 0:06.3 和还魂记 PV 0:08.6–0:09.6。
//
// 坐标：炉心是原点，火盘的边正好是 1，往上为正。画布比火盘大一圈，多出来的地方给火舌和火星。

/** 画布往四边各伸出几个火盘半径：左右、上、下 */
export const REACH = { side: 3.1, up: 4.4, down: 2.3 }

const PLACE = `#version 300 es
layout(location = 0) in vec2 aPlace;
uniform vec4 uFrame;                                // 左、下、宽、高，单位是火盘半径
out vec2 vAt;
void main() { gl_Position = vec4(aPlace, 0., 1.); vAt = uFrame.xy + (aPlace * .5 + .5) * uFrame.zw; }`

const FIRE = `#version 300 es
precision highp float;
in vec2 vAt;
uniform float uTime, uPress, uFull;
out vec4 colour;

vec3 hash3(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
float hash(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float noise(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float fbm(vec3 p, int n) { float v = 0., a = .5; for (int i = 0; i < n; i += 1) { v += a * noise(p); p = p * 2.03 + vec3(17.1, 9.2, 3.7); a *= .5; } return v; }
/** 离最近的一团中心多远；第二个数是离两团之间那道缝多远；第三个是这一团的编号 */
vec3 lumps(vec2 p, float t) {
  vec2 i = floor(p), f = fract(p); float a = 9., b = 9., k = 0.;
  for (int y = -1; y <= 1; y += 1) for (int x = -1; x <= 1; x += 1) {
    vec2 g = vec2(x, y); vec3 h = hash3(vec3(i + g, 7.)); vec2 o = g + .5 + .42 * sin(t * (.5 + h.z) + h.xy * 6.283) - f; float d = dot(o, o);
    if (d < a) { b = a; a = d; k = h.z; } else if (d < b) b = d;
  }
  return vec3(sqrt(a), sqrt(b) - sqrt(a), k);
}
/** 温度到颜色：暗红、橙、金、白 */
vec3 heat(float t) {
  vec3 c = mix(vec3(.16, .020, .004), vec3(.80, .17, .015), smoothstep(.05, .32, t));
  c = mix(c, vec3(1., .47, .07), smoothstep(.28, .50, t)); c = mix(c, vec3(1., .77, .29), smoothstep(.46, .68, t)); c = mix(c, vec3(1., .95, .78), smoothstep(.64, .88, t));
  return mix(c, vec3(1., .995, .96), smoothstep(.86, 1.05, t));
}

void main() {
  vec2 q = vAt; float r = length(q), t = uTime; vec3 c = vec3(0.); float cover = 0.;
  float inside = uFull > .5 ? 1. : 1. - smoothstep(.985, 1.005, r);
  if (inside > 0.) {
    // 一团团白热的火从底下拱上来，团与团之间是金的；只有靠边零星几处烧得慢，发红
    vec2 flow = vec2(fbm(vec3(q * 2.6, t * .20), 3), fbm(vec3(q * 2.6 + 9., t * .20 + 4.), 3)) - .47;
    vec2 p = q + flow * .34;
    vec3 a = lumps(p * 4.6 + vec2(t * .05, -t * .10), t * .9), b = lumps(p * 10. - vec2(t * .12, t * .05) + 4., t * 1.4);
    float body = fbm(vec3(p * 3.4, t * .26), 5), puff = 1. - smoothstep(.05, .62, a.x), crumb = 1. - smoothstep(.05, .60, b.x);
    float hot = .50 + .30 * puff + .20 * crumb * (.4 + .6 * puff) + .62 * (body - .47) - .13 * r * r;
    hot = mix(max(.47, hot), hot - .16, smoothstep(.60, .74, noise(vec3(q * 2.7 + 5., t * .12))) * smoothstep(.45, .9, r));
    vec3 blaze = heat(hot + .11) * (1.02 + .08 * sin(t * 2.3 + body * 9.));
    blaze = mix(blaze, vec3(1., .86, .46), smoothstep(.945, .975, r) * (1. - smoothstep(.985, 1.0, r)) * .9 * (1. - uFull));     // 贴着炉唇的一圈亮边
    // 压下去：结成炭。几块大的、几块小的，缝里透红，慢慢一明一暗
    vec2 w = q + (vec2(noise(vec3(q * 5., 1.)), noise(vec3(q * 5., 8.))) - .5) * .16;
    vec3 big = lumps(w * 3.4 + 2., 0.), small = lumps(w * 8.5 + 5., 0.); float grain = fbm(vec3(q * 13., 3.), 4), breath = .72 + .28 * sin(t * .9 + big.z * 6.3) * .8 + .22 * (noise(vec3(q * 2., t * .5)) - .5);
    float crack = max((1. - smoothstep(0., .20, big.y)), .55 * (1. - smoothstep(0., .13, small.y))), glow = (crack * .62 + .30 * smoothstep(.50, .74, fbm(vec3(q * 2.2 + 3., t * .10), 4)) + .10 * (1. - r)) * breath;
    vec3 coal = mix(vec3(.030, .019, .016), vec3(.105, .080, .072), grain * smoothstep(.10, .5, big.y) * .9) + heat(glow * .80) * smoothstep(.10, .55, glow) * .92;
    float when = clamp(uPress * 1.5 - .5 * noise(vec3(q * 3., 2.)), 0., 1.);                           // 不是一起黑下去，一块一块地结
    c = mix(blaze, coal, smoothstep(0., 1., when)); cover = inside;
  }
  if (uFull < .5) {
    // 火舌和被照亮的热气：从炉唇往外舔，越远越薄
    float out_ = max(0., r - .96), far = 1. - smoothstep(0., 1.9, out_);
    if (far > 0.) {
      vec2 d = q / max(r, .001); float lick = fbm(vec3(d * 2.1, r * 1.25 - t * .55), 4), fine = fbm(vec3(d * 5.5 + 3., r * 2.6 - t * 1.05), 3);
      float tongue = smoothstep(.36 + out_ * .20, .84 + out_ * .16, lick * .66 + fine * .46) * far * far; float rise = .72 + .28 * smoothstep(-1., 1.6, q.y);
      float halo = exp(-out_ * 3.4) * .20 + exp(-out_ * 1.25) * .055;
      vec3 light = vec3(1., .40, .075) * tongue * .62 * rise + vec3(1., .74, .30) * pow(tongue, 3.) * .55 + vec3(1., .43, .10) * halo * (.86 + .14 * sin(t * 3.1 + lick * 7.));
      c = c * cover + light * (1. - cover) * mix(1., .13, uPress);
    } else c *= cover;
  }
  colour = vec4(c, cover);                                                                      // 火盘是实的，外面那圈只加光
}`

const SPARK = `#version 300 es
uniform vec4 uFrame; uniform float uTime, uPress, uDot;
out float vLife; out float vHeat;
float h(float n) { return fract(sin(n * 127.1 + 3.7) * 43758.5453); }
void main() {
  float id = float(gl_VertexID), speed = .16 + .26 * h(id + 1.), turn = uTime * speed + h(id) * 9., n = floor(turn), life = fract(turn);
  float a = h(id * 3.1 + n) * 6.2832, r = sqrt(h(id * 5.7 + n * 1.3)) * .95, up = .9 + 3.1 * h(id * 7.3 + n);
  vec2 p = vec2(cos(a), sin(a)) * r * (1. + life * .55);
  float ease = 1. - pow(1. - life, 1.7);
  p += vec2((h(id * 2.3 + n) - .5) * 1.5 * life + .13 * sin(life * 9. + a) + .06 * sin(life * 23. + a * 3.), up * ease);
  vLife = smoothstep(0., .06, life) * (1. - smoothstep(.55, 1., life)) * (.75 + .25 * sin(uTime * 17. + id)); vHeat = 1. - life;
  if (h(id * 9.1) < uPress * .82) vLife = 0.;
  gl_Position = vec4((p - uFrame.xy) / uFrame.zw * 2. - 1., 0., 1.);
  gl_PointSize = uDot * (1.6 + 3.4 * pow(h(id * 4.9), 4.)) * (.6 + .4 * vHeat) * 2.4;
}`

const DOT = `#version 300 es
precision highp float;
in float vLife; in float vHeat;
out vec4 colour;
void main() {
  float d = length(gl_PointCoord - .5) * 2.; float core = smoothstep(.46, .22, d), glow = pow(max(0., 1. - d), 2.2);
  vec3 c = mix(vec3(1., .33, .05), vec3(1., .86, .52), vHeat); colour = vec4((c * core * 1.1 + vec3(1., .40, .08) * glow * .42) * vLife, 0.);
}`

const SPARKS = 46

export class Fire {
  /** 没有 WebGL2 就返回空，底图里画好的那团火顶上 */
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: false })
    if (!gl) return null
    const fire = new Fire(canvas, gl)
    return fire.disc ? fire : null
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl, time: 0, press: 0 })
    this.start()
    canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); this.disc = null })
    canvas.addEventListener('webglcontextrestored', () => { this.start(); this.draw(this.time, this.press) })
  }

  start() {
    const { gl } = this
    const build = (vertex, fragment, names) => {
      const program = gl.createProgram()
      for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
        const shader = gl.createShader(type)
        gl.shaderSource(shader, source)
        gl.compileShader(shader)
        if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error(gl.getShaderInfoLog(shader))
        gl.attachShader(program, shader)
      }
      gl.linkProgram(program)
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null
      return { program, at: Object.fromEntries(names.map(name => [name, gl.getUniformLocation(program, name)])) }
    }
    this.disc = build(PLACE, FIRE, ['uFrame', 'uTime', 'uPress', 'uFull'])
    this.spark = build(SPARK, DOT, ['uFrame', 'uTime', 'uPress', 'uDot'])
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
  }

  /** 宽高是画布在页面上的大小。火本来就柔，一倍半就够清楚 */
  resize(width, height, density) {
    const scale = Math.min(1.5, density)
    this.scale = scale
    this.unit = height / (REACH.up + REACH.down)
    this.canvas.width = Math.round(width * scale)
    this.canvas.height = Math.round(height * scale)
  }

  draw(time, press) {
    Object.assign(this, { time, press })
    const { gl, canvas, disc, spark } = this
    if (!disc) return
    const frame = [-REACH.side, -REACH.down, REACH.side * 2, REACH.up + REACH.down]
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.useProgram(disc.program)
    gl.uniform4f(disc.at.uFrame, ...frame)
    gl.uniform1f(disc.at.uTime, time)
    gl.uniform1f(disc.at.uPress, press)
    gl.uniform1f(disc.at.uFull, 0)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    if (!spark) return
    gl.useProgram(spark.program)
    gl.uniform4f(spark.at.uFrame, ...frame)
    gl.uniform1f(spark.at.uTime, time)
    gl.uniform1f(spark.at.uPress, press)
    gl.uniform1f(spark.at.uDot, this.scale * Math.max(.8, this.unit / 66))
    gl.drawArrays(gl.POINTS, 0, SPARKS)
  }

  /** 开场满屏的那团火：把火面单独画一张，抄到一块普通画布上 */
  still(target, time) {
    const { gl, canvas, disc } = this
    if (!disc) return
    const kept = [canvas.width, canvas.height]
    canvas.width = target.width
    canvas.height = target.height
    gl.viewport(0, 0, target.width, target.height)
    gl.useProgram(disc.program)
    gl.uniform4f(disc.at.uFrame, -1, -1, 2, 2)
    gl.uniform1f(disc.at.uTime, time)
    gl.uniform1f(disc.at.uPress, 0)
    gl.uniform1f(disc.at.uFull, 1)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    target.getContext('2d').drawImage(canvas, 0, 0)
    ;[canvas.width, canvas.height] = kept
  }

  destroy() {
    this.disc = null
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
