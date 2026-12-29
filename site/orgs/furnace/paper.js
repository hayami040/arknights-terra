// 那页纸：从火里还原出来，换人时从点中的那一行烧穿、露出底下一页，收起时从四边往里烧完。用显卡画。
//
// 每个点有一个“几时轮到它”的数（0～1），进度走过去它就变。同一个数决定洞的边在哪、焦痕有多深，所以边缘永远对得上。
// 坐标用页面像素。一页：{ box: [左, 上, 宽, 高], at 进度 0 没有～1 完整, way 'grow' 从几处长开 或 'edge' 从四边烧, from: [横, 纵] 从哪烧起, seed }

const VERTEX = `#version 300 es
layout(location = 0) in vec2 aPlace;
uniform vec2 uView; uniform vec4 uBox; uniform vec3 uTurn; uniform float uPad;
out vec2 vAt;
void main() {
  vec2 p = aPlace * (uBox.zw * .5 + uPad);                            // 四边多画一点，毛边、火星和影子才不被切掉
  float c = cos(uTurn.x), s = sin(uTurn.x);
  vec2 q = vec2(p.x * c - p.y * s, p.x * s + p.y * c) * uTurn.y + uBox.xy + uBox.zw * .5;
  gl_Position = vec4(q.x / uView.x * 2. - 1., 1. - q.y / uView.y * 2., 0., 1.);
  vAt = p;
}`

const FRAGMENT = `#version 300 es
precision highp float;
in vec2 vAt;
uniform vec2 uSize;        // 纸的宽高
uniform float uUnit, uAt, uSeed, uKind, uFire, uFlake;
uniform vec2 uFrom;
out vec4 colour;

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float v = 0., a = .5; for (int i = 0; i < 5; i += 1) { v += a * noise(p); p = p * 2.03 + 17.1; a *= .5; } return v; }

/** 离纸边多远，边是撕出来的：左边最毛，别的三边是烧过的 */
float rim(vec2 p) {
  vec2 h = uSize * .5; float u = uUnit;
  float left = p.x + h.x - (fbm(vec2(p.y / (13. * u), uSeed)) * 9. + fbm(vec2(p.y / (3.2 * u), uSeed + 4.)) * 3.6 - 1.) * u;
  float right = h.x - p.x - (fbm(vec2(p.y / (46. * u), uSeed + 9.)) * 11. + fbm(vec2(p.y / (6. * u), uSeed + 2.)) * 2.4 - 3.) * u;
  float top = p.y + h.y - (fbm(vec2(p.x / (60. * u), uSeed + 5.)) * 9. + fbm(vec2(p.x / (5. * u), uSeed + 7.)) * 2. - 2.) * u;
  float down = h.y - p.y - (fbm(vec2(p.x / (52. * u), uSeed + 12.)) * 14. + fbm(vec2(p.x / (6. * u), uSeed + 1.)) * 2.6 - 3.) * u;
  vec2 q = h - abs(p); float corner = length(max(vec2(0.), 34. * u - q)); corner = 34. * u - corner - (fbm(p / (9. * u) + uSeed) * 22. - 9. + 9. * hash(vec2(sign(p.x) + uSeed, sign(p.y)))) * u * smoothstep(60. * u, 20. * u, q.x + q.y);
  return min(min(min(left, right), min(top, down)), corner);
}
/** 几时轮到这一点 */
float turn(vec2 p) {
  vec2 q = p / uSize.y; float wide = uSize.x / uSize.y, far;
  if (uKind > 1.5) {                                                  // 从四边往里
    vec2 e = .5 - abs(p / uSize); far = min(e.x * 1.25, e.y) * 2.; far = 1. - far;
  } else if (uKind > .5) far = 1. - length((p / uSize - uFrom) * vec2(wide, 1.)) / length(vec2(wide, 1.) * (abs(uFrom) + .5));          // 离点中的地方越近越先烧
  else {                                                              // 从几处长开
    far = 9.; for (int i = 0; i < 5; i += 1) { float k = float(i); vec2 s = vec2((fract(k * .618 + .21) - .5) * .80 * wide, (fract(k * .382 + .33) - .5) * .66); far = min(far, length(q - s) / (.30 + .26 * hash(vec2(k, 3.))) + k * .05); }
    far = far / (1.05 + wide * .62);
  }
  float rough = (fbm(q * 5. + uSeed) - .5) * .42 + (fbm(q * 21. + uSeed * 2.) - .5) * .13 + (noise(vec2(q.x * 210., q.y * 60.)) - .5) * .030;
  return clamp(far * .80 + rough + .10, 0., 1.);
}

void main() {
  float u = uUnit;
  if (uFlake > 0.) {                                                  // 飞着的纸灰
    vec2 q = vAt / uSize; float d = .42 - length(q * vec2(1., 1.5)) - (fbm(q * 5. + uSeed) - .5) * .42; float a = smoothstep(0., .035, d); if (a <= 0.) discard;
    vec3 c = mix(vec3(.17, .13, .115), vec3(.40, .33, .27), smoothstep(.45, .72, fbm(q * 7. + uSeed * 2.))); c = mix(mix(vec3(1., .50, .13), vec3(.055, .038, .032), smoothstep(.01, .075, d)), c, smoothstep(.06, .20, d)); colour = vec4(c, 1.) * a * uFlake; return;
  }
  vec2 p = vAt; float e = rim(p); float t = turn(p); float front = uAt * 1.12 - .03; float d = (front - t); 
  float cover = smoothstep(-.7, .7, e / 1.) * (uAt >= 1. ? 1. : smoothstep(0., .006, d)); 
  // 纸：灰褐，有长纤维、有折痕，靠火的左边暖一点
  vec2 g = p / u; float fibre = noise(vec2(g.x * .9, g.y * .16)) * .5 + noise(vec2(g.x * .13 + 40., g.y * 1.1)) * .5; float cloud = fbm(g / 120. + uSeed);
  vec3 c = vec3(.851, .812, .753); c *= .955 + .055 * fibre + .075 * (cloud - .5); c = mix(c, c * vec3(.93, .89, .83), smoothstep(.52, .80, fbm(g / 46. + 9. + uSeed)) * .55);
  float x = p.x / uSize.x + .5; vec2 f = vec2(abs(p.y - uSize.y * (.03 + .015 * noise(vec2(g.x / 90., 2.)))), abs(p.x - uSize.x * .18 + noise(vec2(g.y / 70., 5.)) * 5. * u)) / u;
  c *= 1. - .10 * exp(-f.x * f.x * .5) - .06 * exp(-f.y * f.y * .5); c += .045 * exp(-(f.x - 2.4) * (f.x - 2.4) * .4) + .03 * exp(-(f.y - 2.4) * (f.y - 2.4) * .4);
  c = mix(c, c * vec3(1.045, .975, .885), (1. - smoothstep(0., .5, x)) * .7);
  float side = x * .5 + .5; c *= mix(vec3(1.02, 1.0, .975), vec3(.905, .90, .905), smoothstep(.0, 1., side * 2. - 1.) * .75);          // 火在左边，右边暗一点
  float scorch = fbm(p / (30. * u) + uSeed), tooth = fbm(p / (4.2 * u) + uSeed * 3.); float reach = (5. + 26. * scorch * scorch + 9. * tooth) * u;
  c = mix(c, vec3(.56, .39, .23), smoothstep(reach, reach * .25, e) * .50); c = mix(c, vec3(.27, .155, .085), smoothstep(reach * .42, reach * .12, e) * .72); c = mix(c, vec3(.050, .036, .032), smoothstep((1.2 + 3.6 * scorch + 3.2 * tooth) * u, .3 * u, e));
  float live = smoothstep(.56, .70, fbm(p / (26. * u) + uSeed + 31.)) * (1. - smoothstep(0., 1.5 * u, e)); c = mix(c, vec3(1., .47, .12), live * .85);          // 焦边上零星几段还没灭
  // 正在烧的那道边：外面一线火，里面焦黑，再往里发黄
  if (uAt < 1.) {
    float w = d / .10; c = mix(c, vec3(.36, .20, .10), (1. - smoothstep(.25, 1.1, w)) * .85); c = mix(c, vec3(.05, .032, .028), 1. - smoothstep(.10, .46, w));
    float hot = 1. - smoothstep(.0, .017, d); c = mix(c, mix(vec3(1., .42, .10), vec3(1., .86, .50), noise(g * .22 + uFire)), hot * smoothstep(-.4, 1.4, e));
  }
  // 纸前面一点点的火星
  float spark = 0.; if (uAt < 1. && uAt > 0.) { float near = smoothstep(-.085, -.002, d) * step(d, 0.); vec2 s = floor(g / 3.2); spark = near * step(.972, hash(s + floor(uFire * 6.))) * smoothstep(1.6, .4, length(fract(g / 3.2) - .5) * 3.2) * step(0., e + 26. * u); }
  float out_ = max(0., -rim(p - vec2(5., 9.) * u)); float shade = exp(-out_ / (8. * u)) * .62 * (uAt >= 1. ? 1. : smoothstep(0., .10, d)) * smoothstep(-26. * u, -10. * u, min(uSize.x * .5 + 26. * u - abs(p.x), uSize.y * .5 + 26. * u - abs(p.y)) - 26. * u);          // 落在底下铁台上的影子
  colour = vec4(c * cover, cover + shade * (1. - cover)) + vec4(vec3(1., .66, .26) * spark, spark) * (1. - cover);
}`

const KIND = { grow: 0, from: 1, edge: 2 }

export class Paper {
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false })
    if (!gl) return null
    const paper = new Paper(canvas, gl)
    return paper.program ? paper : null
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl })
    this.start()
    canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); this.program = null })
    canvas.addEventListener('webglcontextrestored', () => { this.start(); this.last && this.draw(this.last) })
  }

  start() {
    const { gl } = this
    const part = (type, source) => {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS) && !gl.isContextLost()) console.error(gl.getShaderInfoLog(shader))
      return shader
    }
    const program = gl.createProgram()
    gl.attachShader(program, part(gl.VERTEX_SHADER, VERTEX))
    gl.attachShader(program, part(gl.FRAGMENT_SHADER, FRAGMENT))
    gl.linkProgram(program)
    this.program = gl.getProgramParameter(program, gl.LINK_STATUS) ? program : null
    if (!this.program) return
    this.at = Object.fromEntries(['uView', 'uBox', 'uTurn', 'uPad', 'uSize', 'uUnit', 'uAt', 'uSeed', 'uKind', 'uFire', 'uFlake', 'uFrom'].map(name => [name, gl.getUniformLocation(program, name)]))
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
  }

  resize(width, height, density) {
    const scale = Math.min(2, density)
    Object.assign(this, { width, height })
    this.canvas.width = Math.round(width * scale)
    this.canvas.height = Math.round(height * scale)
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height)
  }

  /** pages 从下到上；flakes 是飞着的纸灰 [{ x, y, size, turn, alpha, seed }] */
  draw(scene) {
    const { gl, at } = this
    this.last = scene
    if (!this.program) return
    gl.useProgram(this.program)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.uniform2f(at.uView, this.width, this.height)
    gl.uniform1f(at.uUnit, scene.unit)
    gl.uniform1f(at.uFire, scene.time)
    for (const page of scene.pages) {
      if (page.at <= 0) continue
      const [x, y, w, h] = page.box
      gl.uniform4f(at.uBox, x, y, w, h)
      gl.uniform3f(at.uTurn, 0, 1, 0)
      gl.uniform1f(at.uPad, 26 * scene.unit)
      gl.uniform2f(at.uSize, w, h)
      gl.uniform1f(at.uAt, page.at)
      gl.uniform1f(at.uSeed, page.seed)
      gl.uniform1f(at.uKind, KIND[page.way])
      gl.uniform2f(at.uFrom, ...(page.from ?? [0, 0]))
      gl.uniform1f(at.uFlake, 0)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    for (const f of scene.flakes) {
      gl.uniform4f(at.uBox, f.x - f.size, f.y - f.size, f.size * 2, f.size * 2)
      gl.uniform3f(at.uTurn, f.turn, 1, 0)
      gl.uniform1f(at.uPad, 0)
      gl.uniform2f(at.uSize, f.size * 2, f.size * 2)
      gl.uniform1f(at.uSeed, f.seed)
      gl.uniform1f(at.uFlake, f.alpha)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
  }

  destroy() {
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
