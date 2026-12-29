// 那面电视墙：底下是渲好的两张图（全关、全亮），每台电视自己多亮，就在它周围掺进多少“全亮”；屏幕里的雪花和底色当场算。
// 坐标用“一倍时的画面像素”（places.js 里那套），换到窗口上只差一个缩放和平移。

const MOST = 16                          // 着色器里留了几台的位子
export const SNOW = 1 / 8                       // 雪花多久换一次（秒）

const VERTEX = `#version 300 es
void main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }`

const FRAGMENT = `#version 300 es
precision highp float;
uniform sampler2D uOff, uOn;
uniform vec2 uView, uShift, uSize, uPad;     // 窗口多大（设备像素），画面左上角在哪，画面一倍时多大，图四周多渲的
uniform float uScale, uTime, uDim, uUnit;
uniform int uCount;
uniform vec4 uScreen[${MOST}];               // 每台屏幕 [左, 上, 右, 下]
uniform vec4 uTint[${MOST}];                 // 底色；第四个数是 1 就是雪花
uniform vec2 uLevel[${MOST}];                // 亮几成，白闪几成
out vec4 colour;

float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float boxAway(vec2 p, vec4 b, float r) { vec2 q = abs(p - (b.xy + b.zw) * .5) - (b.zw - b.xy) * .5 + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }

/** 雪花：一粒一粒横着略长，几道慢慢往下走的宽纹。kind 换一换，三种不一样 */
vec3 snow(vec2 p, vec4 b, float seed) {
  vec2 cell = floor((p - b.xy) / vec2(1.45, 1.1) / uUnit);
  float tick = floor(uTime / ${SNOW.toFixed(4)});
  float fine = hash(cell + vec2(tick * 17.3 + seed * 7.1, tick * 5.7)), wide = hash(vec2(floor(cell.x / 3.), cell.y) + vec2(tick * 3.1, seed + tick * 9.3));
  float grain = pow(fine * .7 + wide * .3, 2.1) * 1.45;
  float y = (p.y - b.y) / (b.w - b.y), kind = mod(seed, 3.), roll = fract(y * (kind < .5 ? 1.1 : 1.6) - tick * .012 * (1. + kind) + seed * .37);
  float band = kind < 1.5 ? .72 + .5 * smoothstep(.0, .25, roll) * (1. - smoothstep(.45, .8, roll)) : .92;
  band *= .86 + .28 * hash(vec2(cell.y, tick + seed));
  if (kind > .5 && kind < 1.5) band += .45 * (1. - smoothstep(.0, .045, abs(roll - .62)));
  // 正中压暗一些，名字才读得清；四角也暗，是鼓起来的玻璃
  vec2 c = (p - (b.xy + b.zw) * .5) / (b.zw - b.xy) * 2.;
  float calm = 1. - .42 * (1. - smoothstep(.35, 1.05, length(c * vec2(.86, 1.35))));
  return (vec3(.055, .078, .086) + grain * vec3(.40, .52, .555)) * band * calm;
}

void main() {
  vec2 p = (vec2(gl_FragCoord.x, uView.y - gl_FragCoord.y) - uShift) / uScale;
  // 窗口比图还高、还宽时，图外面照镜子接一截，不拿最边上那一行拉长（木纹会拉成竖条）
  vec2 q = clamp(1. - abs(1. - abs((p + uPad) / (uSize + 2. * uPad))), .0005, .9995);
  vec3 off = texture(uOff, q).rgb, on = texture(uOn, q).rgb;
  // 图外面再远的地方慢慢没进黑里
  vec2 past = max(max(-uPad - p, p - uSize - uPad) + 24., 0.) / 62.;
  float lost = exp(-dot(past, past));
  vec3 light = off, glow = vec3(0.);
  int inside = -1; float edge = 1e3, whole = 0., share = 0.; vec3 lit = vec3(0.);
  for (int i = 0; i < uCount; i += 1) {
    float d = boxAway(p, uScreen[i], 13. * uUnit), power = uLevel[i].x + uLevel[i].y * .8;
    if (d < edge) edge = d;
    if (d < 0.) inside = i;
    float near = exp(-max(d, 0.) / (9. * uUnit));
    vec3 tint = uTint[i].a > .5 ? vec3(.50, .66, .72) : uTint[i].rgb * 1.5 + .06;
    tint = mix(tint, vec3(.95, .98, 1.), uLevel[i].y * .6);
    whole += near; lit += near * power * tint;
    // 光散进空气和旁边的机器：近处亮，远处一层薄的
    float size = (uScreen[i].z - uScreen[i].x) / 200.;
    glow += power * tint * size * (.10 * exp(-max(d, 0.) / (26. * uUnit)) + .040 * exp(-max(d, 0.) / (90. * uUnit)));
  }
  light += (on - off) * lit / max(whole, .001) * step(.001, whole) * .36;
  light += glow * (.16 + off * 5.);
  if (inside >= 0) {
    vec4 b = uScreen[inside], tint = uTint[inside]; vec2 lv = uLevel[inside], c = (p - (b.xy + b.zw) * .5) / (b.zw - b.xy) * 2.;
    float bulge = 1. - .34 * pow(clamp(length(c * vec2(.80, .84)), 0., 1.3), 3.2);
    vec3 show = tint.a > .5 ? snow(p, b, tint.r * 31. + float(inside)) : tint.rgb * (.90 + .10 * sin(p.y / uUnit * 2.1)) * 1.04;
    show = mix(show, vec3(.875, .902, .886), lv.y) * bulge;
    // 关着的玻璃上，屋里那盏灯留下淡淡一片暖的反光
    float lamp = smoothstep(.55, .0, length((c - vec2(-.42, -.40)) * vec2(1.1, 1.7))) * .5 + smoothstep(.05, .0, abs(c.x * .3 + c.y + .45)) * smoothstep(.9, .2, abs(c.x)) * .5;
    vec3 glass = off + lamp * vec3(.042, .030, .019);
    float rim = smoothstep(0., -2.6 * uUnit, edge);
    light = mix(light, mix(glass, show + off * .5, clamp(lv.x + lv.y, 0., 1.)), rim);
  }
  light = mix(vec3(.030, .016, .011), light, lost) * mix(1., .34, uDim);
  light += (hash(gl_FragCoord.xy) - .5) / 255.;
  colour = vec4(light, 1.);
}`

export class Wall {
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false })
    return gl ? new Wall(canvas, gl) : null
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl, pictures: new Map(), mode: null })
    const program = this.program = gl.createProgram()
    for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program))
    gl.useProgram(program)
    const places = new Map()
    this.at = name => places.get(name) ?? (places.set(name, gl.getUniformLocation(program, name)), places.get(name))
    gl.bindVertexArray(gl.createVertexArray())
    gl.uniform1i(this.at('uOff'), 0)
    gl.uniform1i(this.at('uOn'), 1)
    canvas.addEventListener('webglcontextlost', () => this.gone || location.reload())
  }

  /** 横窗、竖窗各一套图，用到才取。取好了叫一声 */
  use(mode, address, ready) {
    this.mode = mode
    if (this.pictures.has(mode)) return
    const { gl } = this
    const entry = { ready: false }
    this.pictures.set(mode, entry)
    Promise.all(['off', 'on'].map(async state => {
      const answer = await fetch(address(mode, state))
      if (!answer.ok) throw new Error(`${answer.status} ${mode}-${state}`)
      const bitmap = await createImageBitmap(await answer.blob(), { colorSpaceConversion: 'none' })
      if (this.gone) return []
      const texture = gl.createTexture()
      gl.activeTexture(gl.TEXTURE2)
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, bitmap)
      gl.generateMipmap(gl.TEXTURE_2D)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
      bitmap.close()
      return [state, texture]
    })).then(textures => {
      if (this.gone) return
      Object.assign(entry, Object.fromEntries(textures), { ready: true })
      ready()
    })
  }

  resize(width, height, density) {
    this.density = density
    const [w, h] = [Math.round(width * density), Math.round(height * density)]
    if (this.canvas.width !== w || this.canvas.height !== h) Object.assign(this.canvas, { width: w, height: h })
    this.gl.viewport(0, 0, w, h)
  }

  /**
   * place 是 places.js 里的一套；frame 是它摆到窗口上的样子 { scale, left, top }；
   * screens 是 [{ box, tint: [红, 绿, 蓝] 或 null（雪花）, level, flash }]；time 只管雪花走到哪一张
   */
  draw({ place, frame, screens, time, dim }) {
    const { gl, at, density } = this
    const picture = this.pictures.get(this.mode)
    if (!picture?.ready) {
      gl.clearColor(21 / 255, 9 / 255, 8 / 255, 1)
      return gl.clear(gl.COLOR_BUFFER_BIT)
    }
    for (const [i, state] of ['off', 'on'].entries()) {
      gl.activeTexture(gl.TEXTURE0 + i)
      gl.bindTexture(gl.TEXTURE_2D, picture[state])
    }
    gl.uniform2f(at('uView'), this.canvas.width, this.canvas.height)
    gl.uniform2f(at('uShift'), frame.left * density, frame.top * density)
    gl.uniform1f(at('uScale'), frame.scale * density)
    gl.uniform2f(at('uSize'), ...place.size)
    gl.uniform2f(at('uPad'), ...place.pad)
    gl.uniform1f(at('uUnit'), place.k)
    gl.uniform1f(at('uTime'), time)
    gl.uniform1f(at('uDim'), dim)
    gl.uniform1i(at('uCount'), screens.length)
    gl.uniform4fv(at('uScreen'), screens.flatMap(s => s.box))
    gl.uniform4fv(at('uTint'), screens.flatMap(s => (s.tint ? [...s.tint, 0] : [s.seed, 0, 0, 1])))
    gl.uniform2fv(at('uLevel'), screens.flatMap(s => [s.level, s.flash]))
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  destroy() {
    this.gone = true                     // 自己不要了的，不算显卡出错
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
