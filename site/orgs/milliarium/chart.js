// 全息海图和它底下的水，都用显卡画在同一张画布上。
// 分两步：draw() 把海图画进几张底稿（正的一张、水里倒着的一张、糊开的光两张），只有海图真的变了才画；
// flow() 把屋子、水纹、倒影、海图合到屏幕上，停着的时候也慢慢地跑，水才是活的。
// 数据由 tools/site/orgs/milliarium_chart.sh 算好：坐标以城的圆盘中心为原点、盘的半径为 1，往右、往下为正。

const PLACE = `
uniform vec4 place;                           // 盘心 x、y，盘的半径，压扁多少
uniform vec4 rise;                            // 海底一格高多少像素、城一格高多少像素、海底长到几成、城亮到几成
uniform vec3 eye;                             // 近大远小有多厉害，镜头仰角的余弦，盘面离水多高
uniform vec2 size;
uniform float mirror;                         // 1 是水里那一份
uniform float reach;                          // 海图到多远
uniform vec3 level;                           // 城多亮、海底多亮、外面那层尘罩多亮
float come(float t, float w, float done) { return smoothstep(t, t + w, done * (1. + w)); }
float grown(vec2 p) { return mix(.12, 1., come(clamp((length(p) - 1.) / (reach - 1.), 0., 1.), .3, rise.z)); }          // 海底这一点现在长到几成。线和山体都照位置算，才贴得住
vec4 at(vec3 p, float lift) {                 // lift 是这一点抬起来多少像素
  float w = 1. / (1. - eye.x * p.y), deep = eye.z * place.z * eye.y;
  float up = mirror > .5 ? -(lift + 2. * deep) : lift;
  vec2 q = vec2(place.x + place.z * p.x * w, place.y + place.z * place.w * p.y * w - up * w);
  float near = p.y * eye.y + lift / (place.z * max(eye.y, .2)) * place.w;
  return vec4(q.x / size.x * 2. - 1., 1. - q.y / size.y * 2., -near * .3, 1.);
}`

const LINE = `#version 300 es
layout(location=0) in vec2 corner;            // 横向 -1、1；纵向 0 起点、1 终点
layout(location=1) in vec3 from;
layout(location=2) in vec3 to;
layout(location=3) in vec4 look;              // 亮度、线宽、哪一种、第几个亮
${PLACE}
uniform vec3 brush;                           // 最细、最粗的一半（像素），屏幕一个像素里有几个点
out float side;
out vec4 ink;
out float wide;
const vec3 GOLD = vec3(1., .74, .33), PALE = vec3(1., .93, .74), SEA = vec3(.40, .66, .62);
void main() {
  int kind = int(look.z * 255. + .5);         // 0 细等高线、1 粗等高线、2 城、3 塔、4 尘、5 尘罩
  bool sea = kind < 2;
  float late = look.w, lift = kind == 5 ? place.z * eye.y : rise.y * (kind == 2 ? mix(.1, 1., come(late, .3, rise.w)) : 1.);
  float seen = sea ? come(late, .22, rise.z) : come(late, kind == 3 ? .12 : .2, rise.w);
  float b = look.x * seen * (sea ? level.y : kind == 5 ? level.z : level.x);
  vec4 A = at(from, from.z * (sea ? rise.x * grown(from.xy) : lift)), B = at(to, to.z * (sea ? rise.x * grown(to.xy) : lift));
  vec2 a = (A.xy * .5 + .5) * size, c = (B.xy * .5 + .5) * size, d = c - a;
  float l = length(d);
  d = l > .001 ? d / l : vec2(1., 0.);
  wide = mix(brush.x, brush.y, look.y) * mix(1., clamp(place.z / 420., .62, 1.15), .8);
  float half_ = wide + .8;
  vec2 p = mix(a - d * half_ * .3, c + d * half_ * .3, corner.y) + vec2(-d.y, d.x) * corner.x * half_;
  side = corner.x * half_;
  vec3 tone = kind == 0 ? mix(SEA, PALE, smoothstep(.15, .62, look.x)) * 1.05
            : kind == 1 ? mix(SEA, PALE, smoothstep(.05, .5, look.x)) * 1.12
            : kind == 2 ? mix(mix(vec3(.50, .66, .62), GOLD, smoothstep(.20, .42, look.x)), vec3(1., .85, .52) * 2.1, smoothstep(.38, 1., look.x))
            : kind == 3 ? PALE * 1.9 : mix(GOLD, PALE, .6);
  ink = vec4(tone * b, b * .5);
  gl_Position = b < .004 ? vec4(2., 2., 2., 1.) : vec4(p / size * 2. - 1., mix(A.z, B.z, corner.y) - (sea ? .012 : .006), 1.);
}`
const INK = `#version 300 es
precision highp float;
in float side;
in vec4 ink;
in float wide;
uniform vec3 brush;
out vec4 colour;
void main() {
  float cover = clamp((wide - abs(side)) * brush.z + .5, 0., 1.) * min(1., wide * 2. * brush.z);
  colour = ink * cover;
}`

// 青壁：每条粗等高线底下挂一道，上沿亮，往下化掉。照《生路》片子 0:46 到 0:53 那段立起来的青色玻璃壁
const WALL = `#version 300 es
layout(location=0) in vec2 corner;
layout(location=1) in vec3 from;
layout(location=2) in vec3 to;
layout(location=3) in vec4 look;
${PLACE}
uniform float drop;
out float t;
out float b;
void main() {
  vec3 p = mix(from, to, step(0., corner.x));
  float lift = rise.x * grown(p.xy);
  b = pow(look.x, .8) * come(look.w, .22, rise.z) * level.y;
  t = corner.y;
  gl_Position = at(p, max(0., p.z - drop * (1. - corner.y)) * lift);
  gl_Position.z -= .008;
}`
const GLASS = `#version 300 es
precision highp float;
in float t;
in float b;
out vec4 colour;
void main() {
  float g = t * t * .74 + pow(t, 14.) * .5;
  colour = vec4(vec3(.055, .42, .47) * g * b * 1.25, .72 * g * b);
}`

// 海底的身子：暗的，把山背后的线挡住，朝着城的坡映一点青
const SEABED = `#version 300 es
layout(location=0) in vec4 point;             // 高、朝着城多少、x、y
${PLACE}
out float r;
out float facing;
out float high;
out float seen;
void main() {
  vec2 p = point.zw;
  r = length(p);
  float late = clamp((r - 1.) / (reach - 1.), 0., 1.);
  facing = point.y;
  high = point.x;
  seen = come(late, .22, rise.z) * level.y;
  gl_Position = at(vec3(p, 0.), (point.x - .003) * rise.x * grown(p));
}`
const BODY = `#version 300 es
precision highp float;
in float r;
in float facing;
in float high;
in float seen;
uniform float reach;
out vec4 colour;
void main() {
  float a = smoothstep(1.03, 1.12, r) * (1. - smoothstep(reach - .22, reach - .06, r)) * min(1., seen * 2.);
  if (a < .06) discard;
  vec3 c = vec3(.010, .034, .044) + vec3(.020, .135, .160) * pow(facing, 2.2) * exp(-max(high, 0.) * 2.6) * 1.2;
  colour = vec4(c * a, a * 1.05);
}`

// 楼：一块块透着光的体块。墙脚被街上的灯照亮，屋顶暗
const HOUSE = `#version 300 es
layout(location=0) in vec4 q01;
layout(location=1) in vec4 q23;
layout(location=2) in vec4 look;              // 底、顶、多亮、第几个亮
${PLACE}
out vec3 lit;
out float t;
const int WHICH[6] = int[6](0, 1, 2, 2, 1, 3);
void main() {
  int face = gl_VertexID / 6, k = WHICH[gl_VertexID % 6];
  vec2 q[4] = vec2[4](q01.xy, q01.zw, q23.xy, q23.zw);
  vec2 p; float z, side = 1.;
  if (face == 4) { p = q[k == 0 ? 0 : k == 1 ? 1 : k == 2 ? 3 : 2]; z = look.y; }
  else { vec2 a = q[face], b = q[(face + 1) % 4]; p = (k & 1) == 1 ? b : a; z = k > 1 ? look.y : look.x; vec2 n = normalize(vec2(b.y - a.y, a.x - b.x) + 1e-6); side = .55 + .45 * abs(n.x); }
  float seen = come(look.w, .2, rise.w), warm = look.z;
  t = face == 4 ? 2. : k > 1 ? 1. : 0.;
  lit = (face == 4 ? mix(vec3(.026, .034, .037), vec3(.30, .205, .075), warm) : mix(vec3(.030, .040, .042), vec3(.92, .58, .20), warm) * side) * level.x;
  gl_Position = seen < .01 ? vec4(2., 2., 2., 1.) : at(vec3(p, 0.), z * rise.y * mix(.1, 1., come(look.w, .3, rise.w)));
}`
const STONE = `#version 300 es
precision highp float;
in vec3 lit;
in float t;
out vec4 colour;
void main() { colour = vec4(lit * (t > 1.5 ? 1. : mix(1.15, .28, t)), .9); }`

const FULL = `#version 300 es
layout(location=0) in vec2 corner;
out vec2 uv;
void main() { uv = corner * .5 + .5; gl_Position = vec4(corner, 0., 1.); }`
const BLUR = `#version 300 es
precision highp float;
in vec2 uv;
uniform sampler2D source;
uniform vec4 way;                             // 往哪边糊（一格多大），亮到多少才算，几倍
out vec4 colour;
void main() {
  vec4 c = texture(source, uv) * .1964;
  c += (texture(source, uv + way.xy * 1.4117) + texture(source, uv - way.xy * 1.4117)) * .2969;
  c += (texture(source, uv + way.xy * 3.2941) + texture(source, uv - way.xy * 3.2941)) * .0945;
  c += (texture(source, uv + way.xy * 5.1765) + texture(source, uv - way.xy * 5.1765)) * .0104;
  float m = max(c.r, max(c.g, c.b));
  colour = c * (way.z > 0. ? smoothstep(0., way.z, m) : 1.) * way.w;
}`

// 头像和名字底下，海图自己退开，不用再垫一块黑
const HUSH = `#version 300 es
layout(location=0) in vec2 corner;
layout(location=1) in vec4 box;               // 中心、半宽、半高
layout(location=2) in float much;
uniform vec2 size;
out vec2 q;
out float m;
void main() { q = corner; m = much; vec2 p = box.xy + corner * box.zw; gl_Position = vec4(p.x / size.x * 2. - 1., 1. - p.y / size.y * 2., 0., 1.); }`
const QUIET = `#version 300 es
precision highp float;
in vec2 q;
in float m;
out vec4 colour;
void main() { vec2 a = abs(q); float d = pow(pow(a.x, 3.) + pow(a.y, 3.), 1. / 3.); colour = vec4(m * (1. - smoothstep(.45, 1., d))); }`

const WATER = `#version 300 es
precision highp float;
in vec2 uv;
uniform sampler2D scene, under, glow, haze, hush, high, low, highMask, lowMask;
uniform vec4 place, highBox, lowBox;          // 两张屋子各占屏幕哪一块：左上角、宽高
uniform vec3 eye, ground;
uniform vec2 size;
uniform vec4 room;                            // 换到平视几成、屋子露出几成、屋子多亮、倒影多亮
uniform float base;                           // 城的底盘有几成
uniform vec3 ring[2];                         // 水上荡开的一圈：从哪起（海图的坐标），走了多远
uniform float force[2];
uniform float time, stir;
out vec4 colour;

vec2 hash(vec2 p) { vec3 q = fract(p.xyx * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy) * 2. - 1.; }
// 起伏的高低和它的斜率一起算出来，格子边上也是顺的
vec3 swell(vec2 p) {
  vec2 i = floor(p), f = p - i, u = f * f * f * (f * (f * 6. - 15.) + 10.), du = 30. * f * f * (f * (f - 2.) + 1.);
  vec2 a = hash(i), b = hash(i + vec2(1., 0.)), c = hash(i + vec2(0., 1.)), d = hash(i + vec2(1., 1.));
  float A = dot(a, f), B = dot(b, f - vec2(1., 0.)), C = dot(c, f - vec2(0., 1.)), D = dot(d, f - vec2(1., 1.));
  return vec3(A + u.x * (B - A) + u.y * (C - A) + u.x * u.y * (A - B - C + D),
    a + u.x * (b - a) + u.y * (c - a) + u.x * u.y * (a - b - c + d) + du * (u.yx * (A - B - C + D) + vec2(B, C) - A));
}
vec2 slope(vec2 p, float dense, out float lost) {          // dense：水面上一个单位在屏幕竖着占多少像素
  float mid = smoothstep(3., 14., dense / 5.3), small = smoothstep(3., 14., dense / 15.);
  mat2 turn = mat2(.80, .60, -.60, .80);
  vec3 a = swell(p * 2.1 + vec2(time * .05, time * .08));
  vec3 b = swell(turn * p * 5.3 - vec2(time * .11, -time * .07) + a.x);
  vec3 c = swell(p * vec2(11., 15.) + vec2(-time * .16, time * .21) + b.x * .7);
  float gusty = .35 + .65 * smoothstep(-.25, .45, swell(p * .9 - time * .03).x);          // 一片一片的，不是到处一样皱
  lost = ((1. - mid) * .30 + (1. - small) * .20) * gusty;
  return a.yz * .34 * mix(.5, 1., mid) + (b.yz * turn) * .30 * gusty * mid + c.yz * .20 * gusty * small;
}
float wave(vec2 p, int i, out vec2 away) {
  vec2 d = p - ring[i].xy;
  float r = length(d), x = (r - ring[i].z) / (.05 + ring[i].z * .035);
  away = d / max(r, .02);
  return force[i] * sin(x * 3.2) * exp(-x * x * .55);
}
vec3 picture(sampler2D map, vec4 box, vec2 p) { return texture(map, (p - box.xy) / box.zw).rgb; }
float inside(vec4 box, vec2 p) { vec2 q = (p - box.xy) / box.zw, e = min(q, 1. - q); return smoothstep(0., .06, min(e.x, e.y)); }
void main() {
  vec2 p = vec2(uv.x, 1. - uv.y) * size;
  // 这个像素落在水面哪一点
  float deep = eye.z * place.z * eye.y, dy = (p.y - place.y - deep) / (place.z * place.w), k = max(1. + eye.x * dy, .06);
  vec2 g = vec2((p.x - place.x) / place.z * k, dy / k);
  g.x = (p.x - place.x) / place.z * (1. - eye.x * g.y);
  float wet = mix(texture(highMask, (p - highBox.xy) / highBox.zw).r, texture(lowMask, (p - lowBox.xy) / lowBox.zw).r, room.x);
  float lost;
  vec2 s = slope(g, place.z * place.w / (k * k), lost) * stir;
  float front = 0.;
  vec2 pull = vec2(0.);
  for (int i = 0; i < 2; i++) if (force[i] > .001) { vec2 away; float h = wave(g, i, away); s += away * h * .55; pull += vec2(away.x, away.y * place.w) * h; front += abs(h); }
  float scale = place.z / 505.;
  vec2 push = s * vec2(1., .5 + .5 * place.w) * scale;

  // 屋子：水里那部分跟着水纹晃
  vec2 sway = push * vec2(9., 14.) * wet;
  vec3 c = vec3(0.);
  if (room.x < .999) c = mix(ground, picture(high, highBox, p + sway), inside(highBox, p));
  if (room.x > .001) c = mix(c, mix(ground, picture(low, lowBox, p + sway), inside(lowBox, p)), room.x);
  c = mix(ground, c * room.z, room.y);

  // 海图在水里的倒影：近处清楚，远一点拉成一道道碎的光
  vec3 sunk = vec3(0.);
  for (int i = 0; i < 6; i++) {
    float t = float(i) / 5. - .5;
    vec2 q = p + push * vec2(8., 13.) + vec2(t * s.x * 6., t * (10. + abs(s.y) * 34. + lost * 90.)) * scale;
    sunk += texture(under, vec2(q.x, size.y - q.y) / size).rgb;
  }
  sunk /= 6.;
  c += sunk * wet * room.w * (.75 + clamp(s.y * .8, -.4, .8));
  vec2 lamp = p + push * vec2(38., 60.);
  c += texture(haze, vec2(lamp.x, size.y - lamp.y) / size).rgb * vec3(1.2, .84, .46) * wet * room.w * .34;

  // 城坐在一块暗的底盘上，水透过来一点
  float by = (p.y - place.y) / (place.z * place.w), bk = max(1. + eye.x * by, .06);
  vec2 b = vec2((p.x - place.x) / place.z * (1. - eye.x * by / bk), by / bk);
  float plate = (1. - smoothstep(.992, 1.002, length(b))) * base;
  c = mix(c, c * .34 + vec3(.022, .024, .021), plate);

  // 海图本身。水圈荡过去，它跟着晃一下、亮一下
  vec2 look = p + pull * 5. * scale;
  look = vec2(look.x, size.y - look.y) / size;
  float quiet = texture(hush, uv).r;
  vec4 body = texture(scene, look);
  vec3 light = body.rgb * (1. + front * .55) + texture(glow, look).rgb * .62 + texture(haze, look).rgb * .50;
  c *= 1. - body.a * .92;
  c = mix(c, c * .60 + ground * .08, quiet);
  light *= 1. - quiet * .93;
  light = 1. - exp(-light * 1.25);
  c = 1. - (1. - clamp(c, 0., 1.)) * (1. - light);
  c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255.;          // 暗的地方过渡大，加一点抖动，不然会有一道道色阶
  colour = vec4(c, 1.);
}`

const STEP = 16                  // 一段线 16 字节
const BLOCK = 24                 // 一块楼 24 字节
export const GAP = .10           // 盘面离水多高，盘的半径是 1

const get = async (file, base) => { const answer = await fetch(new URL(file, base)); if (!answer.ok) throw new Error(`${file} 没取到`); return answer }

export class Chart {
  /** 不行就是 null：没有显卡画布时用预先出好的静止图 */
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, powerPreference: 'high-performance' })
    if (!gl || !gl.getExtension('EXT_color_buffer_float') || !gl.getExtension('OES_texture_float_linear')) return null
    try { return new Chart(canvas, gl) } catch (error) { console.warn('海图画不出来，改用静止图', error); return null }
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl, ready: false, seats: [] })
    this.programs = Object.fromEntries(Object.entries({ line: [LINE, INK], wall: [WALL, GLASS], sea: [SEABED, BODY], house: [HOUSE, STONE], blur: [FULL, BLUR], hush: [HUSH, QUIET], water: [FULL, WATER] }).map(([name, code]) => [name, this.program(...code)]))
    this.targets = Object.fromEntries(['scene', 'under', 'glow', 'glow2', 'haze', 'haze2', 'hush'].map(name => [name, { texture: gl.createTexture(), frame: gl.createFramebuffer(), depth: name === 'scene' ? gl.createRenderbuffer() : null, width: 0, height: 0 }]))
    this.gone = new AbortController()
    canvas.addEventListener('webglcontextlost', () => { this.lost = true; this.onLost?.() }, { signal: this.gone.signal })
  }

  program(vertex, fragment) {
    const { gl } = this
    const program = gl.createProgram()
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program))
    const places = new Map()
    return { program, at: name => { if (!places.has(name)) places.set(name, gl.getUniformLocation(program, name)); return places.get(name) } }
  }

  /** 底稿：多大、什么格式。大小没变就不动 */
  fit(target, width, height, plain = false) {
    const { gl } = this
    if (target.width === width && target.height === height) return
    Object.assign(target, { width, height })
    gl.bindTexture(gl.TEXTURE_2D, target.texture)
    if (plain) gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, width, height, 0, gl.RED, gl.UNSIGNED_BYTE, null)
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, width, height, 0, gl.RGBA, gl.HALF_FLOAT, null)
    this.sampling(gl.LINEAR)
    gl.bindFramebuffer(gl.FRAMEBUFFER, target.frame)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, target.texture, 0)
    if (target.depth) {
      gl.bindRenderbuffer(gl.RENDERBUFFER, target.depth)
      gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, width, height)
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, target.depth)
    }
  }

  sampling(small) {
    const { gl } = this
    for (const [name, value] of [[gl.TEXTURE_MIN_FILTER, small], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, name, value)
  }

  /** 屋子的图：照窗口高矮挑一张，换了窗口才再取 */
  async dress(plates, base) {
    const { gl } = this
    this.plates ??= {}
    await Promise.all(Object.entries(plates).map(async ([slot, plate]) => {
      if (this.plates[slot]?.file === plate.file) { Object.assign(this.plates[slot], plate); return }
      const [picture, mask] = await Promise.all([plate.file, plate.mask].map(async file => createImageBitmap(await (await get(file, base)).blob())))
      if (this.lost) return
      const keep = this.plates[slot] ?? { picture: gl.createTexture(), wet: gl.createTexture() }
      for (const [texture, image] of [[keep.picture, picture], [keep.wet, mask]]) {
        gl.bindTexture(gl.TEXTURE_2D, texture)
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image)
        gl.generateMipmap(gl.TEXTURE_2D)
        this.sampling(gl.LINEAR_MIPMAP_LINEAR)
        image.close()
      }
      this.plates[slot] = { ...keep, ...plate }
    }))
  }

  /** 线、楼、海底取来，放进显卡 */
  async load(base) {
    const [plan, chart, city, sea] = await Promise.all([get('chart.json', base).then(r => r.json()), ...['chart.bin', 'city.bin', 'sea.bin'].map(file => get(file, base).then(r => r.arrayBuffer()))])
    if (this.lost) return
    const { gl } = this
    this.plan = plan
    const buffer = (data, kind = gl.ARRAY_BUFFER) => { const b = gl.createBuffer(); gl.bindBuffer(kind, b); gl.bufferData(kind, data, gl.STATIC_DRAW); return b }
    const square = buffer(new Float32Array([-1, 0, 1, 0, -1, 1, 1, 1]))
    const whole = buffer(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]))
    const count = chart.byteLength / STEP
    // 坐标存成整数，除以 unit 才是真的；这里先解开，着色里少一步
    const raw = new DataView(chart)
    const spots = new Float32Array(count * 6)
    const looks = new Uint8Array(count * 4)
    for (let i = 0; i < count; i += 1) {
      for (let j = 0; j < 6; j += 1) spots[i * 6 + j] = raw.getInt16(i * STEP + j * 2, true) / plan.unit
      for (let j = 0; j < 4; j += 1) looks[i * 4 + j] = raw.getUint8(i * STEP + 12 + j)
    }
    const [spotBuffer, lookBuffer] = [buffer(spots), buffer(looks)]
    this.lines = Object.fromEntries(Object.entries(plan.parts).map(([name, [start, length]]) => {
      const array = gl.createVertexArray()
      gl.bindVertexArray(array)
      gl.bindBuffer(gl.ARRAY_BUFFER, square)
      gl.enableVertexAttribArray(0)
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
      gl.bindBuffer(gl.ARRAY_BUFFER, spotBuffer)
      for (const [slot, offset] of [[1, 0], [2, 12]]) { gl.enableVertexAttribArray(slot); gl.vertexAttribPointer(slot, 3, gl.FLOAT, false, 24, start * 24 + offset); gl.vertexAttribDivisor(slot, 1) }
      gl.bindBuffer(gl.ARRAY_BUFFER, lookBuffer)
      gl.enableVertexAttribArray(3)
      gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, 0, start * 4)
      gl.vertexAttribDivisor(3, 1)
      return [name, { array, length }]
    }))
    // 楼
    const block = new DataView(city)
    const houses = new Float32Array(plan.blocks * 12)
    for (let i = 0; i < plan.blocks; i += 1) for (let j = 0; j < 12; j += 1) houses[i * 12 + j] = block.getInt16(i * BLOCK + j * 2, true) / (j < 10 ? plan.unit : 32767)
    this.houses = gl.createVertexArray()
    gl.bindVertexArray(this.houses)
    buffer(houses)
    for (let slot = 0; slot < 3; slot += 1) { gl.enableVertexAttribArray(slot); gl.vertexAttribPointer(slot, 4, gl.FLOAT, false, 48, slot * 16); gl.vertexAttribDivisor(slot, 1) }
    // 海底：高度网，顺便算每一点朝着城多少
    const n = plan.sea
    const heights = new Int16Array(sea)
    const cell = 2 * plan.far / (n - 1)
    const spot = i => i * cell - plan.far
    const high = (i, j) => heights[Math.min(n - 1, Math.max(0, i)) * n + Math.min(n - 1, Math.max(0, j))] / plan.unit
    const points = new Float32Array(n * n * 4)
    for (let i = 0; i < n; i += 1) for (let j = 0; j < n; j += 1) {
      const [x, y] = [spot(j), spot(i)]
      const [gx, gy] = [(high(i, j + 1) - high(i, j - 1)) / (2 * cell), (high(i + 1, j) - high(i - 1, j)) / (2 * cell)]
      const toward = (gx * x + gy * y) / Math.max(.01, Math.hypot(x, y)) / Math.sqrt(1 + gx * gx + gy * gy)
      points.set([high(i, j), Math.max(0, Math.min(1, .5 + .5 * toward)), x, y], (i * n + j) * 4)
    }
    const faces = []
    const kept = (i, j) => { const r = Math.hypot(spot(j), spot(i)); return r > 1.0 && r < plan.far + .02 }
    for (let i = 0; i < n - 1; i += 1) for (let j = 0; j < n - 1; j += 1) if (kept(i, j) || kept(i + 1, j + 1)) { const a = i * n + j; faces.push(a, a + 1, a + n, a + n, a + 1, a + n + 1) }
    this.sea = gl.createVertexArray()
    gl.bindVertexArray(this.sea)
    buffer(points)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0)
    buffer(new Uint32Array(faces), gl.ELEMENT_ARRAY_BUFFER)
    this.faces = faces.length
    this.screen = gl.createVertexArray()
    gl.bindVertexArray(this.screen)
    gl.bindBuffer(gl.ARRAY_BUFFER, whole)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    this.quiet = gl.createVertexArray()
    this.quietBuffer = gl.createBuffer()
    gl.bindVertexArray(this.quiet)
    gl.bindBuffer(gl.ARRAY_BUFFER, whole)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.quietBuffer)
    for (const [slot, length, offset] of [[1, 4, 0], [2, 1, 16]]) { gl.enableVertexAttribArray(slot); gl.vertexAttribPointer(slot, length, gl.FLOAT, false, 20, offset); gl.vertexAttribDivisor(slot, 1) }
    gl.bindVertexArray(null)
    this.loaded = true
  }

  resize(width, height, density = 1) {
    this.density = Math.min(2, density)
    Object.assign(this, { width, height })
    const [w, h] = [Math.round(width * this.density), Math.round(height * this.density)]
    if (this.canvas.width !== w || this.canvas.height !== h) Object.assign(this.canvas, { width: w, height: h })
  }

  use({ program, at }, mirror = 0) {
    const { gl, state } = this
    gl.useProgram(program)
    gl.uniform4fv(at('place'), state.place)
    gl.uniform4fv(at('rise'), state.rise)
    gl.uniform3f(at('eye'), state.lens, Math.sqrt(1 - state.place[3] ** 2), GAP)
    gl.uniform3fv(at('level'), state.level)
    gl.uniform2f(at('size'), this.width, this.height)
    gl.uniform1f(at('mirror'), mirror)
    gl.uniform1f(at('reach'), this.plan.far)
    return at
  }

  onto(target) {
    const { gl } = this
    gl.bindFramebuffer(gl.FRAMEBUFFER, target?.frame ?? null)
    gl.viewport(0, 0, target?.width ?? this.canvas.width, target?.height ?? this.canvas.height)
  }

  strokes(names) {
    const { gl } = this
    for (const name of names) { gl.bindVertexArray(this.lines[name].array); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.lines[name].length) }
  }

  blur(from, to, x, y, bar = 0, gain = 1) {
    const { gl, programs: { blur } } = this
    this.onto(to)
    gl.useProgram(blur.program)
    gl.activeTexture(gl.TEXTURE0)
    gl.bindTexture(gl.TEXTURE_2D, from.texture)
    gl.uniform1i(blur.at('source'), 0)
    gl.uniform4f(blur.at('way'), x / to.width, y / to.height, bar, gain)
    gl.bindVertexArray(this.screen)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  /**
   * 海图的底稿。place [盘心 x, y, 半径, 压扁]；lens 近大远小；rise [海底高, 城高, 海底长到几成, 城亮到几成]；level [城多亮, 海底多亮, 尘罩多亮]；
   * hush [[中心 x, y, 半宽, 半高, 退几成], …]
   */
  draw(state) {
    const { gl, canvas, density, targets, programs } = this
    if (!this.loaded || this.lost || !this.width) return
    this.state = state
    const [w, h] = [canvas.width, canvas.height]
    const at = k => [Math.ceil(this.width / k), Math.ceil(this.height / k)]
    this.fit(targets.scene, w, h)
    this.fit(targets.under, ...at(density > 1 ? 1 : 1.5))
    for (const name of ['glow', 'glow2']) this.fit(targets[name], ...at(3))
    for (const name of ['haze', 'haze2']) this.fit(targets[name], ...at(10))
    this.fit(targets.hush, ...at(4), true)
    gl.clearColor(0, 0, 0, 0)
    // 正的一份：先画实的身子（挡住背后的），再画壁和线。重叠处取亮的那条，接头不会冒亮点
    this.onto(targets.scene)
    gl.enable(gl.DEPTH_TEST)
    gl.depthFunc(gl.LEQUAL)
    gl.depthMask(true)
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.disable(gl.BLEND)
    this.use(programs.sea)
    gl.bindVertexArray(this.sea)
    gl.drawElements(gl.TRIANGLES, this.faces, gl.UNSIGNED_INT, 0)
    this.use(programs.house)
    gl.bindVertexArray(this.houses)
    gl.drawArraysInstanced(gl.TRIANGLES, 0, 30, this.plan.blocks)
    gl.enable(gl.BLEND)
    gl.blendEquation(gl.MAX)
    gl.blendFunc(gl.ONE, gl.ONE)
    gl.depthMask(false)
    const wall = this.use(programs.wall)
    gl.uniform1f(wall('drop'), this.plan.step)
    this.strokes(['ridge'])
    const line = this.use(programs.line)
    gl.uniform3f(line('brush'), .30, 1.30, density)
    this.strokes(['land', 'ridge', 'city', 'tower', 'dust', ...(state.level[2] > .004 ? ['dome'] : [])])
    gl.disable(gl.DEPTH_TEST)
    // 水里的一份
    this.onto(targets.under)
    gl.clear(gl.COLOR_BUFFER_BIT)
    this.state = { ...state, level: [state.level[0], state.level[1] * .38, 0] }          // 山的倒影压淡：一条条竖线在水里会扭成虫子
    const deep = this.use(programs.wall, 1)
    gl.uniform1f(deep('drop'), this.plan.step)
    this.strokes(['ridge'])
    const sunk = this.use(programs.line, 1)
    gl.uniform3f(sunk('brush'), .55, 1.8, targets.under.width / this.width)
    this.strokes(['ridge', 'city', 'tower'])
    this.state = state
    gl.disable(gl.BLEND)
    // 光：糊开两层，近的一圈和远的一片
    const { scene, glow, glow2, haze, haze2, hush } = targets
    this.blur(scene, glow, .5, 0, .6, 1)
    this.blur(glow, glow2, 0, 1)
    this.blur(glow2, glow, 1, 0)
    this.blur(glow, glow2, 0, 1.6)
    this.blur(glow2, glow, 1.6, 0)
    this.blur(glow, haze2, 1, 0)
    this.blur(haze2, haze, 0, 1)
    this.blur(haze, haze2, 2, 0)
    this.blur(haze2, haze, 0, 2)
    // 头像底下退开的地方
    this.onto(hush)
    gl.clear(gl.COLOR_BUFFER_BIT)
    if (state.hush.length) {
      gl.enable(gl.BLEND)
      gl.useProgram(programs.hush.program)
      gl.uniform2f(programs.hush.at('size'), this.width, this.height)
      gl.bindVertexArray(this.quiet)
      gl.bindBuffer(gl.ARRAY_BUFFER, this.quietBuffer)
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(state.hush.flat()), gl.DYNAMIC_DRAW)
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, state.hush.length)
      gl.disable(gl.BLEND)
    }
    this.drawnOnce = true
  }

  /** 合到屏幕上。room [换到平视几成, 屋子露出几成, 屋子多亮, 倒影多亮]；rings [[从哪起 x, y, 走了多远, 多大劲], …] 最多两圈；stir 水动几成 */
  flow({ time, room, rings = [], stir = 1, ground }) {
    const { gl, targets, programs: { water }, plates, state } = this
    if (!this.drawnOnce || this.lost || !plates?.high || !plates?.low) return
    this.ready = true
    this.onto(null)
    const { at } = water
    gl.useProgram(water.program)
    const maps = { scene: targets.scene.texture, under: targets.under.texture, glow: targets.glow.texture, haze: targets.haze.texture, hush: targets.hush.texture, high: plates.high.picture, low: plates.low.picture, highMask: plates.high.wet, lowMask: plates.low.wet }
    Object.entries(maps).forEach(([name, texture], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, texture); gl.uniform1i(at(name), i) })
    gl.activeTexture(gl.TEXTURE0)
    gl.uniform4fv(at('place'), state.place)
    gl.uniform3f(at('eye'), state.lens, Math.sqrt(1 - state.place[3] ** 2), GAP)
    gl.uniform2f(at('size'), this.width, this.height)
    gl.uniform3fv(at('ground'), ground)
    gl.uniform4fv(at('room'), room)
    gl.uniform1f(at('base'), Math.min(1, state.rise[3] * 1.2))
    const [x, y, k, flat] = state.place
    for (const slot of ['high', 'low']) {                                   // 屋子跟着海图走：box 是四条边离盘心几个半径。俯视的那张还跟着一起压扁，换镜头时环和盘不分家
      const { box: [l, t, r, b], flat: own } = plates[slot]
      const squash = slot === 'high' ? flat / own : 1
      gl.uniform4f(at(`${slot}Box`), x + l * k, y + t * k * squash, (r - l) * k, (b - t) * k * squash)
    }
    const two = [...rings, [0, 0, 0, 0], [0, 0, 0, 0]].slice(0, 2)
    gl.uniform3fv(at('ring'), two.flatMap(r => r.slice(0, 3)))
    gl.uniform1fv(at('force'), two.map(r => r[3]))
    gl.uniform1f(at('time'), time % 3600)
    gl.uniform1f(at('stir'), stir)
    gl.bindVertexArray(this.screen)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    gl.bindVertexArray(null)
  }

  destroy() {
    this.gone.abort()
    this.lost = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
