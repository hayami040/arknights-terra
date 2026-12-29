// 壁画：scenery.js 画出颜色和高低两张底稿，这里给它上料子、打光。
//
// 分两步：底稿变了才重画第一步（颜料、刷痕、裂纹、金箔、浮雕的朝向，存成两张图）；第二步只打光，便宜，光慢慢动的时候每次只画这一步。
// 开场时画还是剧场的石头台面，上面刻着星和一圈圈细槽，颜色从星心漫开。关系线也在这里画，和壁画是同一层颜料。

import { POINTS } from './rivers.js'
import { paint } from './scenery.js'

const FULL = `#version 300 es
void main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }`

const BAKE = `#version 300 es
precision highp float;
uniform sampler2D uFlat, uRelief, uWall, uWear;
uniform vec2 uSize;
uniform vec4 uRing;            // 圆心 x y，横半径，竖半径（像素）
uniform float uUnit, uHalf;
layout(location = 0) out vec4 oPaint;
layout(location = 1) out vec4 oShape;
vec3 sand = vec3(.949, .847, .710);
float laidOf(vec3 c) { return smoothstep(.06, .22, distance(c, sand)) * (1. - smoothstep(.88, .95, min(c.r, min(c.g, c.b)))); }
/** 刷痕：环上顺着环走，别处是竖的，黑像上斜着 */
float strokes(vec2 p, float glaze) {
  vec2 d = (p - uRing.xy) / uRing.zw;
  float r = length(d), away = abs(r - 1.) * uRing.w / uHalf;
  vec2 along = vec2((r - 1.) * uRing.w, atan(d.y, d.x) * uRing.w * .9);
  vec2 q = away < 1.05 ? along : glaze > .8 ? mat2(.82, .57, -.57, .82) * p : p;
  return texture(uWall, q / uUnit / vec2(430., 560.)).b;
}
float heightAt(vec2 p) {
  vec2 q = p / uUnit;
  vec2 rel = texture(uRelief, p / uSize).rg;
  vec3 a = texture(uWall, q / 512.).rgb;
  float glaze = smoothstep(.75, .95, rel.g), gold = smoothstep(.3, .45, rel.g) * (1. - smoothstep(.55, .7, rel.g));
  float leaf = texture(uWear, q / vec2(260., 520.)).b;
  return (rel.r - .5) * mix(7.5, 9.5, glaze) + (a.r - .5) * mix(.74, .16, glaze) + (strokes(p, glaze) - .5) * mix(.5, .62, glaze) - a.g * mix(.62, .42, glaze) + gold * (leaf - .5) * .9;
}
void main() {
  vec2 p = vec2(gl_FragCoord.x, uSize.y - gl_FragCoord.y), q = p / uUnit;
  vec3 a = texture(uWall, q / 512.).rgb;
  vec3 w = texture(uWear, q / 980. + .23).rgb;
  vec2 nudge = (vec2(texture(uWall, q / 300.).r, texture(uWall, q / 300. + .5).r) - .5) * 1.05;      // 颜料的边不会像刀切的那么齐
  vec2 at = (p + nudge * uUnit) / uSize;
  vec3 c = texture(uFlat, at).rgb;
  vec2 rel = texture(uRelief, at).rg;
  float laid = laidOf(c), glaze = smoothstep(.75, .95, rel.g), gold = smoothstep(.3, .45, rel.g) * (1. - smoothstep(.55, .7, rel.g));
  float brush = strokes(p, glaze) - .5;
  float worn = clamp(w.g * .9 + texture(uWear, q / 390. + .6).g * .5, 0., 1.);
  c *= 1. + brush * mix(.05, .26, laid) * (1. - glaze) + (w.r - .5) * .16 + (a.r - .5) * .10;
  c = mix(c, c * vec3(1.02, .985, .91), smoothstep(.5, .75, w.r) * .5);                               // 有几块泛黄
  c = mix(c, sand * vec3(1.0, .97, .93), laid * (1. - glaze) * worn * smoothstep(-.1, .28, brush + a.r - .5) * .52);
  c = mix(c, vec3(.098, .078, .074) + brush * .05, glaze * .75);
  c = mix(c, vec3(.36, .26, .20), glaze * worn * smoothstep(.0, .3, brush + a.r - .5) * .45);        // 黑釉磨薄了透红褐
  c = mix(c, mix(vec3(.93, .87, .77), vec3(.80, .70, .58), a.r), a.g * mix(.34, .62, laid));          // 裂缝和掉渣，露出底下的灰泥
  c = mix(c, vec3(.93, .79, .50) * (.86 + .3 * texture(uWear, q / vec2(260., 520.)).b), gold * .34);
  float e = 1.1 * uUnit * .5 + .5;
  vec2 slope = vec2(heightAt(p + vec2(e, 0.)) - heightAt(p - vec2(e, 0.)), heightAt(p + vec2(0., e)) - heightAt(p - vec2(0., e))) / (2. * e) * uUnit;
  vec3 n = normalize(vec3(-slope * .62, 1.));
  oPaint = vec4(c, max(glaze, gold * .5));
  oShape = vec4(n.xy * .5 + .5, a.r, a.g);
}`

const LIGHT = `
vec3 lightFrom(float sway) { return normalize(vec3(-.60 + .16 * sway, -.52 + .05 * sway, .60)); }
/** 一块颜料在光下的样子。n 朝向，gloss 1 黑釉、0.5 金箔、0 无光 */
vec3 lit(vec3 c, vec3 n, float gloss, vec3 l, vec2 q, vec2 middle) {
  float d = max(0., dot(n, l)) / l.z;
  c *= mix(.42, 1., clamp(d, 0., 1.)) + max(0., d - 1.) * .55;
  vec3 h = normalize(l + normalize(vec3((middle - q) * .0009, 1.)));                                  // 眼睛在画面正中
  float s = max(0., dot(n, h));
  float glaze = smoothstep(.7, 1., gloss), gold = smoothstep(.2, .5, gloss) * (1. - smoothstep(.55, .8, gloss));
  c += glaze * (vec3(1., .93, .82) * (pow(s, 22.) * .85 + pow(s, 5.) * .035));
  c += gold * vec3(1., .82, .50) * (pow(s, 14.) * .26);
  return c;
}`

const SHOW = `#version 300 es
precision highp float;
uniform sampler2D uPaint, uShape, uStone, uInlay, uWear, uWall;
uniform vec2 uSize, uHeart, uMiddle;
uniform vec4 uPool;                                    // 光圈：中心 x y，半径，多强
uniform mat3 uTurn;                                    // 屏幕像素 → 壁画像素，开场时镜头还斜着
uniform float uUnit, uSpread, uSway, uInlaySize;
out vec4 colour;
${LIGHT}
void main() {
  vec3 at = uTurn * vec3(gl_FragCoord.x, uSize.y - gl_FragCoord.y, 1.);
  vec2 p = at.xy / at.z, q = p / uUnit, uv = p / uSize;
  vec3 l = lightFrom(uSway);
  vec3 c = vec3(0.);
  float on = 1.;
  vec2 d = (p - uHeart) / uUnit;
  float gone = 9.;
  if (uSpread < 1.) {
    vec3 wall = texture(uWall, q / 512.).rgb;
    vec3 w = texture(uWear, q / 1500. + .31).rgb;
    float ang = atan(d.y, d.x);
    float ragged = texture(uWear, q / 760. + .11).r * 1.1 + w.g * .32 + texture(uWear, q / 300.).g * .16 + wall.r * .12 + texture(uWall, vec2(ang * .9, length(d) / 1900.)).b * .22;
    float when = length(d * vec2(1., 1.1)) / 1180. * .90 + (ragged - .85) * .50 * smoothstep(20., 420., length(d));                      // 这一点第几刻被涂到
    gone = uSpread * 1.66 - .32 - when;
    on = smoothstep(-.003, .008, gone) * step(0., uv.x) * step(uv.x, 1.) * step(0., uv.y) * step(uv.y, 1.);
  }
  if (on > 0.) {
    vec2 up = vec2(uv.x, 1. - uv.y);                                                                  // 第一步存的图上下是反的
    vec4 a = texture(uPaint, up), s = texture(uShape, up);
    vec3 n = vec3(s.xy * 2. - 1., 0.); n.z = sqrt(max(0., 1. - dot(n.xy, n.xy)));
    c = lit(a.rgb, n, a.a, l, q, uMiddle);
    if (uSpread < 1.) {                                                                              // 刚涂上的边是湿的、发蓝，照片子 0:50.3
      float wet = (1. - smoothstep(0., .13, gone)) * smoothstep(.30, .62, s.z + .35 * a.r);
      c = mix(c, mix(vec3(.13, .20, .46), vec3(.34, .66, .80), s.z) * (.7 + .5 * a.r), wet);
    }
  }
  if (on < 1.) {
    // 台面的石头，嵌着星和一圈圈细槽
    vec2 f = d / uInlaySize;
    vec2 at2 = f / vec2(3600., 2250.) + vec2(.49993, .35021);                                              // 嵌纹那张图铺的范围，见 floor.json
    float e = 1.2 / 3600.;
    float in0 = texture(uInlay, at2).r, inx = texture(uInlay, at2 + vec2(e, 0.)).r - texture(uInlay, at2 - vec2(e, 0.)).r, iny = texture(uInlay, at2 + vec2(0., e * 1.6)).r - texture(uInlay, at2 - vec2(0., e * 1.6)).r;
    vec3 st = texture(uStone, q / 640.).rgb * vec3(.988, .974, .992);                              // 和推进图里渲出来的台面一个颜色
    float grain = texture(uStone, q / 210.).g - .47;
    vec3 n = normalize(vec3(inx * .55 - grain * .10, iny * .55 + grain * .06, 1.));
    vec3 stone = st * (1. + grain * .5) * mix(1., .60, in0);
    float dd = max(0., dot(n, l)) / l.z;
    stone *= mix(.5, 1., clamp(dd, 0., 1.)) + max(0., dd - 1.) * .8;
    stone *= 1. - .30 * (1. - smoothstep(0., .06, -gone)) * step(gone, 0.);                            // 颜料压过来之前那一圈影子
    c = mix(stone, c, on);
  }
  // 上左亮、右下暗，点了人时光拢到他那边
  vec2 v = vec2(gl_FragCoord.x, uSize.y - gl_FragCoord.y) / uSize;
  float warm = 1.055 - .15 * smoothstep(.15, 1.15, dot(v, vec2(.55, .72)));
  float pool = 1. - smoothstep(uPool.z * .55, uPool.z * 1.7, distance(vec2(gl_FragCoord.x, uSize.y - gl_FragCoord.y), uPool.xy));
  c *= mix(1., mix(warm, mix(.80, 1.06, pool), uPool.w), on);
  c = mix(c, c * vec3(1.005, .995, .985), on);
  // 台面外面是座位，留给推进的图
  float floorOnly = 1. - smoothstep(880., 945., distance(d / uInlaySize + vec2(719.75, 112.9), vec2(726.9, 475.3)));
  float a = max(on, floorOnly);
  colour = vec4(c, 1.) * a;
}`

const RIVER_VERTEX = `#version 300 es
layout(location = 0) in vec4 aPlace;                   // x y，法线 x y
layout(location = 1) in vec3 aAlong;                   // 走了几成，左右 −1 或 1，走了多少像素
uniform vec2 uSize;
uniform float uWide;
out vec3 vAlong;
out vec2 vAt, vSide;
void main() { vec2 s = aPlace.xy + aPlace.zw * aAlong.y * uWide; vAlong = vec3(aAlong.x, aAlong.y * uWide, aAlong.z); vAt = s; vSide = aPlace.zw; gl_Position = vec4(2. * s.x / uSize.x - 1., 1. - 2. * s.y / uSize.y, 0., 1.); }`
const RIVER = `#version 300 es
precision highp float;
in vec3 vAlong;
in vec2 vAt, vSide;
uniform sampler2D uShape, uWall, uWear, uPaint;
uniform vec2 uSize, uSpan, uMiddle;
uniform float uUnit, uLine, uGap, uStrong, uSeen, uHeat, uSway, uTime, uFlow;
out vec4 colour;
${LIGHT}
void main() {
  if (vAlong.x < uSpan.x || vAlong.x > uSpan.y) discard;
  vec2 q = vAt / uUnit;
  vec3 wall = texture(uWall, q / 512.).rgb;
  float wear = texture(uWear, q / 390. + .6).g, streak = texture(uWall, vec2(vAlong.y / uUnit / 150. + .3, vAlong.z / uUnit / 900.)).b - .5;
  float y = vAlong.y + (wall.r - .5) * 1.3 * uUnit + sin(vAlong.z / uUnit * .055 + uTime * uFlow * 1.6) * .35 * uUnit * uStrong;
  float soft = .75;
  float strand = uStrong > .5 ? abs(abs(y) < uGap * .5 ? y : abs(y) - uGap) : abs(y);
  float water = 1. - smoothstep(uLine - soft, uLine + soft, strand);
  float edge = (uStrong > .5 ? uGap : 0.) + uLine + 2.1 * uUnit;
  float bank = 1. - smoothstep(edge - soft, edge + soft, abs(y));
  if (bank < .004) discard;
  vec3 deep = vec3(.118, .420, .690), light = vec3(.255, .610, .800);
  vec3 c = mix(deep, light, clamp(.18 + streak * 1.5 + (uStrong > .5 ? .30 * step(uGap * .5, abs(y)) : 0.) + uHeat * .1, 0., 1.));
  // 水往对方那头走：一段段亮光顺着河慢慢移
  c += uFlow * vec3(.24, .30, .30) * smoothstep(.62, 1., sin(vAlong.z / uUnit * .040 - uTime * 2.1) * .5 + .5) * .55;
  vec3 cream = vec3(.985, .945, .845);
  c = mix(cream * (.96 + (wall.r - .5) * .12), c, water * (1. - wear * .22 * smoothstep(.0, .3, streak + wall.r - .4)));
  c = mix(c, vec3(.90, .83, .72), wall.g * .6);
  vec4 s = texture(uShape, vec2(vAt.x / uSize.x, 1. - vAt.y / uSize.y));
  vec3 n = vec3(s.xy * 2. - 1., 0.);
  n.xy = n.xy * .6 + vSide * smoothstep(.45, 1., abs(y) / edge) * sign(y) * .28 + vSide * (water - .5) * .0;
  n.z = sqrt(max(0., 1. - dot(n.xy, n.xy)));
  c = lit(c, normalize(n), 0., lightFrom(uSway), q, uMiddle);
  vec2 v = vAt / uSize;
  c *= 1.055 - .15 * smoothstep(.15, 1.15, dot(v, vec2(.55, .72)));
  colour = vec4(c, 1.) * bank * uSeen;
}`

const compile = (gl, vertex, fragment) => {
  const program = gl.createProgram()
  for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(type)
    gl.shaderSource(shader, source)
    gl.compileShader(shader)
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
    gl.attachShader(program, shader)
  }
  gl.linkProgram(program)
  const places = new Map()
  return { program, at: name => places.get(name) ?? (places.set(name, gl.getUniformLocation(program, name)), places.get(name)) }
}
const SLOTS = { flat: 0, relief: 1, wall: 2, wear: 3, paint: 4, shape: 5, stone: 6, inlay: 7 }
const STILL = [1, 0, 0, 0, 1, 0, 0, 0, 1]

export class Mural {
  /** pictures：{ wall, wear, stone, inlay }，都是取图的 Promise */
  static create(canvas, pictures) {
    const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' })
    return gl ? new Mural(canvas, gl, pictures) : null
  }

  constructor(canvas, gl, pictures) {
    Object.assign(this, { canvas, gl, ready: false, dirty: true, rivers: [] })
    this.bakes = compile(gl, FULL, BAKE)
    this.shows = compile(gl, FULL, SHOW)
    this.flows = compile(gl, RIVER_VERTEX, RIVER)
    this.empty = gl.createVertexArray()
    this.textures = Object.fromEntries(Object.keys(SLOTS).map(name => [name, gl.createTexture()]))
    this.target = gl.createFramebuffer()
    this.flat = document.createElement('canvas')
    this.relief = document.createElement('canvas')
    this.soft = document.createElement('canvas')
    for (const name of ['wall', 'wear', 'stone', 'inlay']) this.load(name, new ImageData(new Uint8ClampedArray(name === 'inlay' ? [0, 0, 0, 255] : [128, 0, 128, 255]), 1, 1), name !== 'inlay')
    this.loading = Promise.all(Object.entries(pictures).map(([name, picture]) => picture.then(image => { if (!this.gone) this.load(name, image, name !== 'inlay') })))
      .then(() => { this.ready = true; this.dirty = true })
    canvas.addEventListener('webglcontextlost', () => { if (!this.gone) location.reload() })
  }

  load(name, source, tiled) {
    const { gl } = this
    gl.activeTexture(gl.TEXTURE0 + SLOTS[name])
    gl.bindTexture(gl.TEXTURE_2D, this.textures[name])
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source)
    gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    for (const side of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, side, tiled ? gl.REPEAT : gl.CLAMP_TO_EDGE)
  }

  /** birds：鸟停在哪，由外面挑空的地方 */
  resize(layout, density, birds) {
    const { gl, canvas } = this
    Object.assign(this, { layout, density, birds })
    const [w, h] = [Math.round(layout.width * density), Math.round(layout.height * density)]
    for (const c of [canvas, this.flat, this.relief, this.soft]) if (c.width !== w || c.height !== h) { c.width = w; c.height = h }
    this.dirty = true
  }

  /** 底稿和料子合成两张图 */
  bake() {
    const { gl, layout, density, canvas } = this
    const [w, h] = [canvas.width, canvas.height]
    paint(this.flat.getContext('2d'), this.relief.getContext('2d'), layout, density, this.birds)
    // 高低图磨一下边，浮雕的棱才是圆的
    const g = this.soft.getContext('2d')
    g.filter = `blur(${(.72 * layout.u * density).toFixed(2)}px)`
    g.drawImage(this.relief, 0, 0)
    g.filter = 'none'
    for (const [name, source] of [['flat', this.flat], ['relief', this.soft]]) {
      gl.activeTexture(gl.TEXTURE0 + SLOTS[name])
      gl.bindTexture(gl.TEXTURE_2D, this.textures[name])
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source)
      this.plain()
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.target)
    for (const [i, name] of ['paint', 'shape'].entries()) {
      gl.activeTexture(gl.TEXTURE0 + SLOTS[name])
      gl.bindTexture(gl.TEXTURE_2D, this.textures[name])
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null)
      this.plain()
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, this.textures[name], 0)
    }
    gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1])
    // 正在写的两张不能同时挂着读
    for (const name of ['paint', 'shape']) { gl.activeTexture(gl.TEXTURE0 + SLOTS[name]); gl.bindTexture(gl.TEXTURE_2D, null) }
    const { program, at } = this.bakes
    gl.useProgram(program)
    gl.viewport(0, 0, w, h)
    gl.disable(gl.BLEND)
    gl.bindVertexArray(this.empty)
    this.samplers(at, { uFlat: 'flat', uRelief: 'relief', uWall: 'wall', uWear: 'wear' })
    gl.uniform2f(at('uSize'), w, h)
    const { ring } = layout
    gl.uniform4f(at('uRing'), ring.x * density, ring.y * density, ring.a * density, ring.b * density)
    gl.uniform1f(at('uHalf'), ring.half * density)
    gl.uniform1f(at('uUnit'), layout.u * density)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    for (const name of ['paint', 'shape']) { gl.activeTexture(gl.TEXTURE0 + SLOTS[name]); gl.bindTexture(gl.TEXTURE_2D, this.textures[name]) }
    this.dirty = false
  }

  plain() {
    const { gl } = this
    for (const filter of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, filter, gl.LINEAR)
    for (const side of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, side, gl.CLAMP_TO_EDGE)
  }

  samplers(at, names) {
    for (const [uniform, name] of Object.entries(names)) this.gl.uniform1i(at(uniform), SLOTS[name])
  }

  /** 每条河的走向：一串点（页面像素），从 a 到 b */
  setRivers(lines) {
    const { gl, density } = this
    lines.forEach((points, i) => {
      const river = this.rivers[i] ??= { array: gl.createVertexArray(), buffer: gl.createBuffer() }
      const data = new Float32Array(POINTS * 2 * 7)
      let far = 0
      for (let j = 0; j < POINTS; j += 1) {
        const [x, y] = points[j], [px, py] = points[Math.max(0, j - 1)], [nx, ny] = points[Math.min(POINTS - 1, j + 1)]
        const long = Math.hypot(nx - px, ny - py) || 1
        if (j) far += Math.hypot(x - px, y - py) * density
        for (const side of [-1, 1]) data.set([x * density, y * density, -(ny - py) / long, (nx - px) / long, j / (POINTS - 1), side, far], (j * 2 + (side + 1) / 2) * 7)
      }
      gl.bindVertexArray(river.array)
      gl.bindBuffer(gl.ARRAY_BUFFER, river.buffer)
      gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW)
      for (const [place, size, offset] of [[0, 4, 0], [1, 3, 16]]) { gl.enableVertexAttribArray(place); gl.vertexAttribPointer(place, size, gl.FLOAT, false, 28, offset) }
    })
    gl.bindVertexArray(this.empty)
  }

  /**
   * 画一遍。spread：涂开了几成（0 全是石头）；turn：开场时镜头还斜着，屏幕像素到壁画像素的变换（页面像素说）；
   * pool：{ x, y, r, by } 光拢到哪；rivers：每条 { spans: [[从几成, 到几成, 粗细, 显出几成]], strong, heat, flow, way }；sway：光摆到哪；time：秒
   */
  draw({ spread, turn = null, pool = null, rivers = [], sway = 0, time = 0 }) {
    if (!this.layout) return
    if (this.dirty) this.bake()
    const { gl, layout, density, canvas } = this
    const unit = layout.u * density
    const middle = [layout.width / 2 / layout.u, layout.height / 2 / layout.u]
    gl.viewport(0, 0, canvas.width, canvas.height)
    gl.disable(gl.BLEND)
    gl.bindVertexArray(this.empty)
    {
      const { program, at } = this.shows
      gl.useProgram(program)
      this.samplers(at, { uPaint: 'paint', uShape: 'shape', uStone: 'stone', uInlay: 'inlay', uWear: 'wear', uWall: 'wall' })
      gl.uniform2f(at('uSize'), canvas.width, canvas.height)
      gl.uniform2f(at('uHeart'), layout.star.x * density, layout.star.y * density)
      gl.uniform2f(at('uMiddle'), ...middle)
      gl.uniform1f(at('uUnit'), unit)
      gl.uniform1f(at('uInlaySize'), layout.hero.h / layout.u / 300)
      gl.uniform1f(at('uSpread'), spread)
      gl.uniform1f(at('uSway'), sway)
      gl.uniform4f(at('uPool'), (pool?.x ?? 0) * density, (pool?.y ?? 0) * density, (pool?.r ?? 1) * density, pool?.by ?? 0)
      const m = turn ?? STILL
      // 矩阵是一行行写的，着色器要一列列的；前后各换一次单位
      gl.uniformMatrix3fv(at('uTurn'), false, [m[0], m[3], m[6] / density, m[1], m[4], m[7] / density, m[2] * density, m[5] * density, m[8]])
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    }
    if (!rivers.some(r => r?.spans.length)) return
    const { program, at } = this.flows
    gl.useProgram(program)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    this.samplers(at, { uShape: 'shape', uWall: 'wall', uWear: 'wear', uPaint: 'paint' })
    gl.uniform2f(at('uSize'), canvas.width, canvas.height)
    gl.uniform2f(at('uMiddle'), ...middle)
    gl.uniform1f(at('uUnit'), unit)
    gl.uniform1f(at('uSway'), sway)
    rivers.forEach((river, i) => {
      if (!river) return
      const { strong, heat, flow = 0, way = 1 } = river
      for (const [from, to, thick, seen] of river.spans) {
        if (to <= from || seen <= .003) continue
        const line = (strong ? 1.55 : 1.25) * thick * unit, gap = 4.7 * thick * unit
        gl.bindVertexArray(this.rivers[i].array)
        gl.uniform2f(at('uSpan'), from, to)
        gl.uniform1f(at('uWide'), (strong ? gap : 0) + line + 6 * unit)
        gl.uniform1f(at('uLine'), Math.max(line, .8 * density))
        gl.uniform1f(at('uGap'), gap)
        gl.uniform1f(at('uStrong'), strong ? 1 : 0)
        gl.uniform1f(at('uSeen'), seen)
        gl.uniform1f(at('uHeat'), heat)
        gl.uniform1f(at('uFlow'), flow)
        gl.uniform1f(at('uTime'), time * way)
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, POINTS * 2)
      }
    })
    gl.bindVertexArray(this.empty)
  }

  /** 显卡画布最多同时开十几块，用完要自己还 */
  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
