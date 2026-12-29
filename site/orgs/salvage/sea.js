// 海面：显卡实时画的活水。底料是 art/orgs/salvage/water.py 出的三张图：海水的颜色、桥的影子和离墩子多远、一块拼得上的浪。
// 每个像素先算水面往哪边斜，再决定它照出天、透出水色还是闪一下太阳；桥的影子、墩子边的浪花、吊缆荡开的水纹都画在这里。
// 画布和窗口一样大，镜头推多近都是现算的，不会糊。没有 WebGL2 时用 sea-still 那张静图。

export const RING = 1.24                       // 影子那张图比版面大多少
export const BODY = 1.6                        // 海色那张

const PLACE = `#version 300 es
layout(location = 0) in vec2 at; out vec2 on;
void main() { on = at * .5 + .5; gl_Position = vec4(at, 0., 1.); }`

const WATER = `#version 300 es
precision highp float;
in vec2 on; out vec4 color;
uniform sampler2D body, marks, waves;
uniform vec2 view, shift, size; uniform float zoom, unit, time, reach, stand;          // reach：朝里的臂伸出几成；stand：桥显出来几成，影子和白沫跟着它

const vec3 SUN = normalize(vec3(.4563, -.5068, .7314));          // 右上来的太阳，和起重机那几张图同一个方向（y 朝下）
vec3 deep(vec3 c) { return c * c * (c * .305306 + .682171) + c * .012523; }
vec3 back(vec3 c) { return max(1.055 * pow(max(c, 0.), vec3(.41667)) - .055, 0.); }
float dice(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
mat2 turn(float a) { float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
// 一层浪：wide 是这块料子铺多宽（版面像素），way 往哪边走。返回斜度和高低
vec3 wave(vec2 p, float wide, float angle, vec2 way) {
  mat2 r = turn(angle); vec3 w = texture(waves, r * (p - way * time) / wide).rgb; return vec3((w.rg - .5) * 6. * r, (w.b - .5) * 8.);
}
float mark(vec2 uv, float row) { return texture(marks, vec2(uv.x, (clamp(uv.y, .004, .996) + row) * .25)).r; }

void main() {
  vec2 screen = vec2(on.x, 1. - on.y) * view, p = ((screen - shift) / zoom - view * .5) / unit;          // 版面像素，从窗口正中量起
  vec2 uv = p / (size * ${RING.toFixed(2)}) + .5;
  // 三种大小的浪，每种两层对着走，水面才会“活”而不是整块平移
  vec3 swell = wave(p, 1130., .35, vec2(-7., 4.)) + wave(p, 870., -.5, vec2(-3., 6.));
  vec3 chop = wave(p, 372., .0, vec2(-9., 6.)) + wave(p, 291., 1.1, vec2(3., -7.));
  vec3 fine = wave(p, 131., .6, vec2(-8., 4.)) + wave(p, 97., -.9, vec2(5., 6.));
  float gust = smoothstep(-.9, 1.3, wave(p, 3300., .9, vec2(-16., 9.)).z + .30 * swell.z);          // 风一阵一阵的：吹到的地方起细浪，没吹到的地方平
  vec2 slope = swell.xy * .050 + chop.xy * mix(.034, .078, gust) + fine.xy * mix(.012, .068, gust);
  float high = swell.z * .34 + chop.z * .30 + fine.z * .10;

  // 墩子、吊缆边上荡开的水纹
  bool inside = all(lessThan(abs(uv - .5), vec2(.495)));
  float near = 1., rope = 1.;
  if (inside) {
    near = mark(uv, 2.); rope = mark(uv, 3.);
    vec2 e = 2.5 / (size * ${RING.toFixed(2)});
    if (near < .75) { vec2 g = vec2(mark(uv + vec2(e.x, 0.), 2.) - mark(uv - vec2(e.x, 0.), 2.), mark(uv + vec2(0., e.y), 2.) - mark(uv - vec2(0., e.y), 2.)) * 18.; float d = near * 90.; slope += g * sin(d * .62 - time * 1.9 + high * 1.6) * exp(-d / 13.) * .20 * stand; }
    if (rope < .60 && reach > .05) { vec2 g = vec2(mark(uv + vec2(e.x, 0.), 3.) - mark(uv - vec2(e.x, 0.), 3.), mark(uv + vec2(0., e.y), 3.) - mark(uv - vec2(0., e.y), 3.)) * 18.; float d = rope * 90.; slope += g * sin(d * .80 - time * 2.6) * exp(-d / 15.) * .26 * reach; }
  }

  // 影子落在起伏的水上，边是碎的
  vec2 bent = uv + slope * 26. / (size * ${RING.toFixed(2)});
  float lit = inside ? mix(1., mark(bent, 0.), stand) * mix(1., mark(bent, 1.), reach) : 1.;
  float sunlit = smoothstep(.45, .92, lit);

  vec3 n = normalize(vec3(-slope, 1.)), eye = normalize(vec3(-p / 1700., 1.)), bounce = reflect(-eye, n);
  // 水里透上来的颜色：迎着光的浪坡亮，浪尖薄、更青
  vec3 c = deep(texture(body, p / (size * ${BODY.toFixed(1)}) + .5 + slope * 9. / (size * ${BODY.toFixed(1)})).rgb);
  float face = dot(-slope, SUN.xy);
  c *= mix(vec3(.13, .24, .31), vec3(1.), mix(lit, sunlit, .6));
  c *= 1. + face * mix(1.1, 2.6, sunlit) + high * .10;
  c += c * vec3(.35, 1., .95) * smoothstep(.35, 1.6, high) * .55 * sunlit;
  // 照出来的天：正上方暗，斜着看出去是云的亮
  float tilt = length(bounce.xy), toward = dot(bounce.xy, SUN.xy) / .68;
  vec3 sky = mix(vec3(.030, .105, .165), vec3(.25, .44, .54), smoothstep(.02, .62, tilt * .62 + toward * .55));
  float fresnel = .045 + .30 * pow(1. - max(dot(n, eye), 0.), 1.6);
  c = mix(c, sky, clamp(fresnel * mix(.75, 1.5, gust), 0., .5) * mix(.55, 1., lit));
  // 太阳：只有斜得正好的那一小片水面会闪
  vec3 half_ = normalize(SUN + eye); vec2 need = -half_.xy / half_.z, off = slope - need;
  float glint = exp(-dot(off, off) / .0085) * smoothstep(.2, .9, fine.z * .5 + .5), sheen = exp(-dot(off, off) / .085);
  c += (vec3(1., .90, .70) * glint * 1.15 + vec3(.55, .66, .62) * sheen * .055) * sunlit * mix(.5, 1.25, gust);

  // 白沫：顺着风拉成细丝。贴着墩子一圈，外面只有浪尖上偶尔一道
  vec3 thread = texture(waves, turn(-.92) * (p - vec2(-7., 5.) * time * .6) / vec2(88., 34.)).rgb, crumb = texture(waves, turn(.4) * (p - vec2(-5., 5.) * time * .6) / 61.).rgb;
  float lace = (thread.b - .5) * 5. + (crumb.b - .5) * 5. + chop.z * .22;          // 大约在 -2.5 到 2.5 之间
  float white = 0.;
  if (inside) {
    float d = near * 90., swash = 11. + 4. * sin(time * .55 + swell.z * 2.), wash = smoothstep(swash, 0., d) * step(d, 60.);
    white = smoothstep(-.1, 2., lace + wash * 3.4 - 1.5) * smoothstep(0., .25, wash) * .85 + smoothstep(3., .4, d) * .5;
    white *= stand;
    white = max(white, smoothstep(9., 1., rope * 90.) * reach * smoothstep(-1.2, .8, lace) * .85);
  }
  float crest = smoothstep(1.15, 2.1, high) * smoothstep(.1, 2.1, lace) * gust;
  c = mix(c, vec3(.58, .73, .76) * mix(.32, 1., sunlit), clamp(white + crest * .55, 0., .9));

  color = vec4(back(c) + (dice(gl_FragCoord.xy) - .5) / 255., 1.);
}`

export class Sea {
  /** 没有 WebGL2 就返回空 */
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' })
    if (!gl) return null
    const sea = new Sea(canvas, gl)
    return sea.program ? sea : null
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl, time: 0, pictures: {}, seat: null, textures: {} })
    this.start()
    canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); this.program = null })
    canvas.addEventListener('webglcontextrestored', () => { this.start(); for (const [name, image] of Object.entries(this.pictures)) this.hand(name, image); this.draw() })
  }

  start() {
    const { gl } = this
    this.textures = {}
    const program = gl.createProgram()
    for (const [type, source] of [[gl.VERTEX_SHADER, PLACE], [gl.FRAGMENT_SHADER, WATER]]) {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    this.program = gl.getProgramParameter(program, gl.LINK_STATUS) ? program : null
    if (!this.program) return
    this.at = Object.fromEntries(['body', 'marks', 'waves', 'view', 'shift', 'size', 'zoom', 'unit', 'time', 'reach', 'stand'].map(name => [name, gl.getUniformLocation(program, name)]))
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
  }

  /** 三张底料的地址。取好、解开、交给显卡以后回一声 */
  load(sources) {
    return this.ready = Promise.all(Object.entries(sources).map(async ([name, src]) => {
      if (this.pictures[name]?.src === src && this.textures[name]) return
      const image = new Image()
      image.src = src
      await image.decode()
      this.hand(name, image)
    })).then(() => { this.draw(); return true }, () => false)
  }

  hand(name, image) {
    const { gl } = this
    this.pictures[name] = image
    const texture = this.textures[name] ??= gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image)
    const tiled = name === 'waves'
    if (tiled) gl.generateMipmap(gl.TEXTURE_2D)
    const edge = tiled ? gl.REPEAT : gl.CLAMP_TO_EDGE
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, tiled ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, edge], [gl.TEXTURE_WRAP_T, edge]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
  }

  get whole() {
    return Boolean(this.program && this.textures.body && this.textures.marks && this.textures.waves)
  }

  resize(width, height, density) {
    const [w, h] = [Math.round(width * density), Math.round(height * density)]
    if (this.canvas.width !== w) this.canvas.width = w
    if (this.canvas.height !== h) this.canvas.height = h
    this.view = [width, height]
    this.density = density
  }

  /** seat：镜头。shift、zoom 和 .world 的一样；size 版面多大，unit 一个版面像素多大，reach 朝里的吊臂伸出几成，stand 桥显出来几成 */
  draw(seat = this.seat, time = this.time) {
    Object.assign(this, { seat, time })
    if (!seat || !this.whole) return
    this.canvas.classList.add('wet')                          // 底料没到手之前画布是黑的，先不露出来
    const { gl, at, canvas } = this
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.useProgram(this.program)
    ;['body', 'marks', 'waves'].forEach((name, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, this.textures[name]); gl.uniform1i(at[name], i) })
    gl.activeTexture(gl.TEXTURE0)
    gl.uniform2f(at.view, ...this.view)
    gl.uniform2f(at.shift, ...seat.shift)
    gl.uniform2f(at.size, ...seat.size)
    gl.uniform1f(at.zoom, seat.zoom)
    gl.uniform1f(at.unit, seat.unit)
    gl.uniform1f(at.time, time)
    gl.uniform1f(at.reach, seat.reach)
    gl.uniform1f(at.stand, seat.stand)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  destroy() {
    this.program = null
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
