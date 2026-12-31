// 白模城市，用显卡画。渲好的几层（白城、蓝楼、空地、外面的影子）在这里叠：哪一处变蓝、颜料刷到哪、楼长到多高、路线走到哪都是现算的。
// 怎么渲、怎么存见 art/orgs/dossoles/whitecity/city.py、pack.py；颜色的算式和 comp.py、still.py 是同一套，画面以 docs/次级势力/多索雷斯/静帧/ 两张为准。
// 说明图（map）里每个像素写着：红 是什么（0 外面的地 1 城里的地 2 海 3 浅海 4 楼 10 到 21 有人的十二处），绿 多高，蓝 第几栋。

import { SCENE } from './scene.js'

const T = .26                          // 城里的地面在多高
const TOP = .72                        // 说明图里绿色满格是多高
const STEPS = 72                       // 一条路线分几截
const PLACES = 12
export const GROWN = [.20, .46, .40]   // 第一栋什么时候开始长、最后一栋晚多久、一栋长多久（开场的秒）

const COMMON = `#version 300 es
precision highp float; precision highp sampler2D;
uniform vec4 view, frame; uniform vec2 size, screen; uniform mat4 cam;
const float T = ${T.toFixed(3)};
vec2 place(vec3 p, out float w) { vec4 c = cam * vec4(p, 1.); w = c.w; return vec2((c.x / c.w + 1.) * .5 * size.x, (1. - c.y / c.w) * .5 * size.y); }
vec4 onto(vec2 q, float w) { vec2 n = (q - view.xy) / view.zw * 2. - 1.; return vec4(n.x * w, -n.y * w, 0., w); }
vec4 put(vec3 p) { float w; vec2 q = place(p, w); return onto(q, w); }
`
const LOOK = `
uniform sampler2D white, blue, map; uniform float on[${PLACES}], tops[${PLACES}], dusk, grain;          // grain：屏幕上一个像素盖住图上几个
vec2 here() { return view.xy + vec2(gl_FragCoord.x, screen.y - gl_FragCoord.y) / screen * view.zw; }          // 这个像素在设计稿上的哪里
vec2 onFrame(vec2 q) { return (q - frame.xy) / frame.zw; }
vec3 lin(vec3 s) { return mix(s / 12.92, pow((s + .055) / 1.055, vec3(2.4)), step(.04045, s)); }
vec3 srgb(vec3 l) { return mix(l * 12.92, 1.055 * pow(max(l, 1e-6), vec3(1. / 2.4)) - .055, step(.0031308, l)); }
vec3 soft(vec3 a) { return mix(a, .82 + .18 * (1. - exp((.82 - a) / .18)), step(.82, a)); }
vec4 taken(ivec2 p) { return texelFetch(map, clamp(p, ivec2(0), textureSize(map, 0) - 1), 0) * 255.; }
float litAt(ivec2 p) { vec4 m = taken(p); int k = int(m.r + .5) - 10; return k < 0 || k > 11 ? 0. : clamp((on[k] * 1.14 - m.g / 255. * ${TOP.toFixed(3)} / tops[k]) / .14, 0., 1.); }          // 蓝从楼脚往上漫
float litNear(vec2 p) { vec2 a = p * vec2(textureSize(map, 0)) - .5, f = fract(a); ivec2 i = ivec2(floor(a)); return mix(mix(litAt(i), litAt(i + ivec2(1, 0)), f.x), mix(litAt(i + ivec2(0, 1)), litAt(i + ivec2(1, 1)), f.x), f.y); }
float lit(vec2 p) { vec2 d = max(grain * .25, .55) / vec2(textureSize(map, 0)); return (litNear(p + d) + litNear(p - d) + litNear(p + vec2(d.x, -d.y)) + litNear(p + vec2(-d.x, d.y))) * .25; }          // 多取几处，边才不起锯齿
vec3 town(vec2 p, float m) { float sharp = grain < 1.6 ? -.6 : -.35; vec3 w = lin(texture(white, p, sharp).rgb); return (m > 0. ? mix(w, lin(texture(blue, p, sharp).rgb), m) : w) * 1.4; }
vec3 rest(float m) { return mix(vec3(1.), vec3(1., .985, .95) * (1. - .17 * (1. - m)), dusk); }          // 选了人：整座城压一点，亮着的楼跳出来
float coveredAt(vec2 at, float z, float slack) {
  vec2 a = at - .5, f = fract(a); ivec2 i = ivec2(floor(a)); vec4 h = vec4(taken(i).g, taken(i + ivec2(1, 0)).g, taken(i + ivec2(0, 1)).g, taken(i + ivec2(1, 1)).g) / 255. * ${TOP.toFixed(3)};
  h = step(z + slack, h); return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}
float covered(vec2 q, float z, float slack) {                              // 被前面的东西挡住几成：同一个像素上，谁更高谁在前
  vec2 a = onFrame(q) * vec2(textureSize(map, 0)); if (grain < 1.6) return coveredAt(a, z, slack);
  vec2 d = vec2(grain * .25, -grain * .25); return (coveredAt(a + d.xx, z, slack) + coveredAt(a + d.yy, z, slack) + coveredAt(a + d.xy, z, slack) + coveredAt(a + d.yx, z, slack)) * .25;
}
`
const FLAT = `#version 300 es
in vec2 at; out vec2 u; void main() { u = vec2(at.x, 1. - at.y); gl_Position = vec4(at * 2. - 1., 0., 1.); }`

const GROUND = `${COMMON}${LOOK}
in vec2 u; out vec4 colour;
uniform sampler2D bare, light, paint, cloth, shade, foam; uniform vec4 lay, panels; uniform mat3 level; uniform float wet, rise, flood, time, stir;
float caustic(vec2 p, float t) {                                           // 水底晃的光网
  vec2 q = mod(p, 6.28318) - 250., i = q; float c = 1.;
  for (int n = 0; n < 4; n++) { float s = t * (1. - 3.5 / float(n + 1)); i = q + vec2(cos(s - i.x) + sin(s + i.y), sin(s - i.y) + cos(s + i.x)); c += 1. / length(vec2(q.x / (sin(i.x + s) / .005), q.y / (cos(i.y + s) / .005))); }
  return pow(abs(1.17 - pow(c / 4., 1.4)), 8.);
}
vec3 water(vec2 p) {                                                       // 档案后面的海面板：浪在底下走，网点钉在板上
  vec2 s = p / 780.; vec2 w = vec2(sin(s.y * 9. + time * .42) + .5 * sin(s.y * 21. - time * .31), cos(s.x * 8. - time * .36) + .5 * cos(s.x * 19. + time * .27)) * .011 * stir;
  float a = texture(foam, s + w + time * vec2(.0050, .0021) * stir).r, b = texture(foam, s * .86 + .37 - w.yx + time * vec2(-.0032, .0044) * stir).r;
  float turn = smoothstep(.22, .78, .5 + .5 * sin(time * .38 * stir + s.x * 7. - s.y * 4.5)), v = clamp((mix(a, b, turn) - .5) * 1.22 + .5, 0., 1.), r = .70710678 / 6.5; vec2 g = 6.28318 * vec2(p.x + p.y, p.y - p.x) * r; float d = (cos(g.x) + cos(g.y)) * .25 + .5, k = max(.09, fwidth(d) * .8);
  return mix(vec3(.0030, .3140, .6445), vec3(.0561, .8550, .9047), smoothstep(-k, k, v - (1. - d) * .96 - .02));
}
void main() {
  vec2 q = view.xy + u * view.zw, w = u * view.zw;
  if (w.y > panels.z && w.y < panels.w && (w.x < panels.x || w.x > panels.y)) { colour = vec4(srgb(water(vec2(w.x < panels.x ? w.x - panels.x : w.x - panels.y + 260., w.y - panels.z))), 1.); return; }
  // 布角被风轻轻掀着：越靠角越动
  float far = smoothstep(.62, 1.04, length((u - .5) * vec2(1.55, 1.35))) * stir; vec2 move = far * vec2(sin(time * .62 + q.y * .013 + q.x * .004), .7 * cos(time * .51 + q.x * .012)) * 3.2, v = clamp(u + move / view.zw, .001, .999);
  float cover = texture(paint, vec2(v.x, v.y * 2. / 3.)).r; vec2 low = vec2(clamp(v.x, .002, .998) * .5, 2. / 3. + clamp(v.y, .002, .998) / 3.);
  float come = texture(paint, low).r, tone = texture(paint, low + vec2(.5, 0.)).r;
  float ahead = wet * 1.04 - come, reached = smoothstep(0., .02, ahead), painted = cover * reached;
  float flooded = flood > 0. ? smoothstep(0., .035, flood * 1.06 - come) : 0.;
  vec3 c = lin(texture(cloth, (vec2(v.x * view.z + lay.z, lay.w - (1. - v.y) * view.w)) / lay.xy).rgb); c *= 1. + .075 * far * sin(q.x * .019 - q.y * .013 + time * .74);
  vec3 y = mix(mix(vec3(.9647, .5089, .0024), vec3(1., .5906, .0030), smoothstep(.2, .5, tone)), vec3(1., .7157, .0116), smoothstep(.5, .8, tone));
  vec2 p = onFrame(q), pl = clamp(p, .001, .999);
  vec3 l = texture(light, vec2(pl.x, pl.y * .5)).rgb; if (rise < 1.) l = mix(texture(light, vec2(pl.x, pl.y * .5 + .5)).rgb, l, rise); l = mix(l * 1.2, vec3(1.), max(flooded, 1. - reached));
  vec3 outside = l * mix(c, y, painted);
  outside += (smoothstep(.05, 0., ahead) * reached * cover * step(wet, .999) + (flood > 0. && flood < 1. ? smoothstep(.06, 0., flood * 1.06 - come) * flooded : 0.)) * .10;          // 刚刷上去的前沿亮一点
  vec3 all = outside; float m = 0.;
  float inside = p == clamp(p, 0., 1.) ? texture(white, p).a * (1. - flooded) : 0.;
  if (inside > 0.) {
    vec4 is = taken(ivec2(p * vec2(textureSize(map, 0)))); float z = is.g / 255. * ${TOP.toFixed(3)};
    bool sea = is.r > 1.5 && is.r < 3.5; vec3 under = sea ? l * c : outside;          // 颜料绕开海：海里从布直接变成水
    m = lit(p); vec3 k = town(p, m);
    if (rise < 1.) { vec4 b = texture(bare, p); k = mix(mix(under, lin(b.rgb) * 1.4, b.a), k, is.r > 3.5 ? (is.b < .5 ? smoothstep(.70, 1., rise) : 0.) : smoothstep(.1, 1., rise)); m = 0.; }          // 楼另外一栋栋画，这里先露着空地
    if (z < .009) { float s = texture(shade, vec2(u.x, 1. - u.y)).r; k *= 1. - s * (sea ? vec3(.45, .34, .26) : vec3(.06, .44, .72)); }
    if (sea && stir > 0.) {
      vec3 g = level * vec3(q, 1.); vec2 at = g.xy / g.z; float patch_ = smoothstep(-.4, 1., sin(at.x * 7. + time * .21) + sin(at.y * 9. - at.x * 4. - time * .17));
      float n = caustic(at * 34., time * .55 + 9.) * (.35 + .65 * patch_); k += vec3(.10, .20, .19) * n * stir * (is.r > 2.5 ? .55 : 1.); k *= 1. + .035 * stir * sin(at.x * 15. + at.y * 34. - time * .8);
    }
    all = mix(outside, mix(under, k, reached), inside);
  } else if (flooded < 1.) { float s = texture(shade, vec2(u.x, 1. - u.y)).r; all *= 1. - s * vec3(.06, .44, .72); }
  colour = vec4(srgb(soft(all * rest(m * inside))), 1.);
}`

// 开场：一栋栋楼从地里升上来。楼整个往下沉着，露出地面的那截才画；远的先画，近的盖在上面
const RISE = `${COMMON}
in vec2 at; in vec4 box; in vec4 how; in float order; uniform float clock; uniform vec3 pace; out vec2 from; flat out float sunk; flat out float id;
void main() {
  float t = clamp((clock - pace.x - how.w * pace.y) / pace.z, 0., 1.), g = 1. - pow(1. - t, 3.); sunk = how.z * (1. - g); id = order;
  from = mix(box.xy, box.zw, at); gl_Position = t > 0. ? onto(from - how.xy * sunk, 1.) : vec4(2., 2., 2., 1.);
}`
const RISEN = `${COMMON}${LOOK}
in vec2 from; flat in float sunk; flat in float id; out vec4 colour;
void main() {
  vec2 p = onFrame(from), a = p * vec2(textureSize(map, 0)) - .5, f = fract(a); ivec2 i = ivec2(floor(a)); vec4 r = vec4(0.);
  for (int k = 0; k < 4; k++) { vec4 m = taken(i + ivec2(k & 1, k >> 1)); r[k] = step(abs(m.b - id), .5) * step(sunk, m.g / 255. * ${TOP.toFixed(3)}); }
  float cut = mix(mix(r.x, r.y, f.x), mix(r.z, r.w, f.x), f.y); if (cut < .02) discard;
  float m = lit(p); colour = vec4(srgb(soft(town(p, m) * rest(m))), 1.) * cut;
}`

const SIGN = `${COMMON}
in vec3 at; in vec2 uv; out vec2 u; void main() { u = uv; gl_Position = put(at); }`
const SIGNED = `#version 300 es
precision highp float; in vec2 u; out vec4 colour; uniform sampler2D word; uniform float amount;
void main() { float a = texture(word, u, -.4).a * .86 * amount; colour = vec4(vec3(.043) * a, a); }`

// 路线：城里真的一条弧，平躺着的一条带子。白边、红面、中间一道亮，底下一层深红是厚度
const ROAD = `${COMMON}
in vec2 at; uniform vec3 a, b, c, sun; uniform float wide, drop, shadow; out vec2 way; out float high, pace; out vec3 spot;
void main() {
  float t = at.x, s = 1. - t; vec3 p = s * s * a + 2. * s * t * b + t * t * c, d = 2. * s * (b - a) + 2. * t * (c - b);
  if (shadow > 0.) { d.xy -= sun.xy * d.z / sun.z; p.xy -= sun.xy * (p.z - T) / sun.z; p.z = T; }
  pace = length(d); p += vec3(vec2(-d.y, d.x) / max(length(d.xy), 1e-5) * at.y * wide, drop); way = at; high = p.z - T; spot = p; gl_Position = put(p);
}`
const LAID = `${COMMON}${LOOK}
in vec2 way; in float high, pace; in vec3 spot; out vec4 colour; uniform vec2 span; uniform vec3 eye; uniform float wide, under, pale;
void main() {
  float side = abs(way.y), past = max(max(span.x - way.x, way.x - span.y), 0.) * pace / wide, e = fwidth(way.y) * .75, r = length(vec2(side, past));
  float a = 1. - smoothstep(1. - e, 1., r); if (a <= 0.) discard;
  a *= 1. - covered(here(), high, .030 * (eye.z - spot.z) / length(eye - spot)); if (a <= .004) discard;
  vec3 edge = mix(vec3(1.), vec3(.965, .953, .918), pale), face = mix(vec3(.851, .082, .184), vec3(.808, .780, .722), pale), core = mix(vec3(1., .353, .424), vec3(.886, .867, .820), pale);
  vec3 k = mix(core, mix(face, edge, smoothstep(.74 - e, .74 + e, r)), smoothstep(.22 - e, .22 + e, side)); if (under > 0.) k = mix(vec3(.553, .063, .141), vec3(.62, .58, .51), pale);
  colour = vec4(k, 1.) * a;
}`
const CAST = `#version 300 es
precision highp float; in vec2 way; in float pace; out vec4 colour; uniform vec2 span; uniform float wide, own;
void main() { float past = max(max(span.x - way.x, way.x - span.y), 0.) * pace, r = length(vec2(abs(way.y) * wide, past)); colour = vec4(1. - smoothstep(own - .0065, own + .0065, r)); }`

// 落点：一枚立体的白环，中间一颗
const RING = `${COMMON}
in vec2 at; in vec4 foot; in vec4 look; uniform float up; out vec2 d; flat out vec4 ink; void main() { d = at * .034; ink = look; gl_Position = foot.w > .001 ? put(vec3(foot.xy + d * foot.w, foot.z + up)) : vec4(2., 2., 2., 1.); }`
const RINGED = `#version 300 es
precision highp float; in vec2 d; flat in vec4 ink; out vec4 colour; uniform float part, amount;
void main() {
  float r = length(d), e = fwidth(r) * .7; vec4 k = vec4(0.);
  float ring = smoothstep(.0185 - e, .0185 + e, r) * (1. - smoothstep(.026 - e, .026 + e, r)), dot_ = 1. - smoothstep(ink.w - e, ink.w + e, r);
  if (part < .5) k = vec4(.29, .184, 0., 1.) * .34 * (1. - smoothstep(.0275 - e, .0275 + e, r)); else if (part < 1.5) k = vec4(.812, .784, .722, 1.) * ring; else k = vec4(ink.rgb, 1.) * dot_ * (1. - ring) + vec4(ring);
  colour = k * amount;
}`

// 小船：真的几块面，光照照 Blender 里那盏太阳
const BOAT = `${COMMON}
in vec3 at, face; in float tone; in vec4 where; uniform vec3 sun; uniform float shadow; out vec3 n; out float shine, high;
void main() {
  float c = cos(where.z), s = sin(where.z); vec3 p = vec3(at.x * c - at.y * s + where.x, at.x * s + at.y * c + where.y, T + at.z + where.w); n = vec3(face.x * c - face.y * s, face.x * s + face.y * c, face.z); shine = tone; high = p.z - T;
  if (shadow > 0.) { p.xy -= sun.xy * max(p.z - T, 0.) / sun.z; p.z = T; }
  float w; vec2 q = place(p, w); gl_Position = onto(q, w); gl_Position.z = (cam * vec4(p, 1.)).z;
}`
const FLOAT = `${COMMON}${LOOK}
in vec3 n; in float shine, high; out vec4 colour; uniform vec3 sun; uniform float amount;
void main() {
  if (covered(here(), max(high, 0.), .012) > .5) discard;
  float side = dot(n, sun); vec3 k = vec3(.748, .722, .677) * max(side, abs(n.z) < .2 ? -side * .55 : 0.) + vec3(.47, .48, .50) * (.72 + .28 * n.z) + vec3(.03, .10, .12) * (.5 - .5 * n.z); k *= vec3(1.10, 1.04, .95) * shine;          // 帆薄，背光也透亮
  colour = vec4(srgb(soft(k * rest(0.))), 1.) * amount;
}`
const DARK = `#version 300 es
precision highp float; out vec4 colour; void main() { colour = vec4(.62); }`
const WAKE = `${COMMON}
in vec2 at; in vec4 where; in float speed; out vec2 u; flat out float go; void main() { float c = cos(where.z), s = sin(where.z); vec2 d = vec2(-.010 - at.x * .058, (at.y - .5) * .030); u = at; go = speed; gl_Position = put(vec3(where.xy + vec2(d.x * c - d.y * s, d.x * s + d.y * c), T - .004)); }`
const FOAM = `${COMMON}${LOOK}
in vec2 u; flat in float go; out vec4 colour; uniform float amount;
void main() { float y = abs(u.y - .5) * 2., v = .20 + u.x * .62, a = smoothstep(.17, 0., abs(y - v)) * .8 + .5 * smoothstep(.30, .0, y) * smoothstep(.45, 0., u.x); a *= pow(1. - u.x, 1.3) * smoothstep(0., .08, u.x) * .42 * go * amount; if (a < .01 || covered(here(), 0., .010) > .5) discard; colour = vec4(a); }`

const build = (gl, vertex, fragment) => {
  const made = gl.createProgram()
  for (const [kind, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(kind)
    gl.shaderSource(shader, source)
    gl.compileShader(shader)
    gl.attachShader(made, shader)
  }
  gl.linkProgram(made)
  if (!gl.getProgramParameter(made, gl.LINK_STATUS)) throw new Error(`白模城市的显卡程序没编过：${gl.getAttachedShaders(made).map(s => gl.getShaderInfoLog(s)).join(' ')}${gl.getProgramInfoLog(made)}`)
  const at = {}
  for (let i = gl.getProgramParameter(made, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i -= 1) {
    const { name, type, size } = gl.getActiveUniform(made, i)
    at[name.replace('[0]', '')] = { spot: gl.getUniformLocation(made, name), type, size }
  }
  return { made, at }
}

/** 城里一点在设计稿画面上的哪里 */
export function project(mode, [x, y, z]) {
  const { proj, size: [w, h] } = SCENE[mode]
  const [a, b, , c] = proj.map(row => row[0] * x + row[1] * y + row[2] * z + row[3])
  return [(a / c + 1) / 2 * w, (1 - b / c) / 2 * h]
}
/** 从 from 到 to 的一条弧：往旁边弯多少、抬多高。返回三个点（两头和拉它的那个） */
export function arc(from, to, bend, lift) {
  const [dx, dy] = [to[0] - from[0], to[1] - from[1]]
  return [from, [(from[0] + to[0]) / 2 - dy * bend, (from[1] + to[1]) / 2 + dx * bend, Math.max((from[2] + to[2]) / 2 + lift * 2, T + .02 + lift)], to]
}
export const along = ([a, b, c], t) => [0, 1, 2].map(i => (1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i])

/** 画面上（设计稿像素）的一点落在海平面的哪里：解出来的 3×3，一列列排 */
function levelOf(mode) {
  const { proj, size: [w, h] } = SCENE[mode]
  const m = [0, 1, 3].map(r => [proj[r][0], proj[r][1], proj[r][2] * (T - .004) + proj[r][3]])
  const toDesign = [m[0].map((v, i) => (v + m[2][i]) / 2 * w), m[1].map((v, i) => (m[2][i] - v) / 2 * h), m[2]]
  const [[a, b, c], [d, e, f], [g, i, j]] = toDesign
  const inverse = [[e * j - f * i, c * i - b * j, b * f - c * e], [f * g - d * j, a * j - c * g, c * d - a * f], [d * i - e * g, b * g - a * i, a * e - b * d]]
  return [0, 1, 2].flatMap(col => inverse.map(row => row[col]))
}

export class Town {
  /** 没有显卡画布就返回 null，界面改用一张现成图。ready 在图取到以后叫 */
  static create(canvas, ready) {
    const gl = canvas.getContext('webgl2', { alpha: false, antialias: true, powerPreference: 'high-performance' })
    return gl ? new Town(canvas, gl, ready) : null
  }

  constructor(canvas, gl, ready) {
    Object.assign(this, { canvas, gl, ready, sets: new Map(), mode: null })
    this.sharp = gl.getExtension('EXT_texture_filter_anisotropic')
    this.programs = Object.fromEntries(Object.entries({
      ground: [FLAT, GROUND], rise: [RISE, RISEN], sign: [SIGN, SIGNED], road: [ROAD, LAID], cast: [ROAD, CAST], ring: [RING, RINGED], boat: [BOAT, FLOAT], shade: [BOAT, DARK], wake: [WAKE, FOAM],
    }).map(([name, [v, f]]) => [name, build(gl, v, f)]))
    this.quad = this.array('ground', { at: [2, [0, 0, 1, 0, 0, 1, 1, 1]] })
    const strip = Array.from({ length: STEPS + 1 }, (_, i) => [i / STEPS, -1, i / STEPS, 1]).flat()
    this.strip = { road: this.array('road', { at: [2, strip] }), cast: this.array('cast', { at: [2, strip] }) }
    canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); this.lost = true; if (!this.gone) this.onLost?.() })
  }

  /** 一组顶点。parts：{ 名字: [几个数一组, 数, 每个实例走一格吗] }；数写 null 的留着每帧填 */
  array(program, parts) {
    const { gl } = this
    const array = gl.createVertexArray()
    array.live = {}
    gl.bindVertexArray(array)
    for (const [name, [width, values, each]] of Object.entries(parts)) {
      const at = gl.getAttribLocation(this.programs[program].made, name)
      const buffer = gl.createBuffer()
      gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
      if (values) gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(values), gl.STATIC_DRAW)
      else array.live[name] = buffer
      if (at < 0) continue
      gl.enableVertexAttribArray(at)
      gl.vertexAttribPointer(at, width, gl.FLOAT, false, 0, 0)
      if (each) gl.vertexAttribDivisor(at, 1)
    }
    return array
  }

  fill(array, name, values) {
    const { gl } = this
    gl.bindBuffer(gl.ARRAY_BUFFER, array.live[name])
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(values), gl.DYNAMIC_DRAW)
  }

  texture(source, { exact = false, wrap = false, tile = false, grey = false, small = true } = {}) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1)
    gl.texImage2D(gl.TEXTURE_2D, 0, grey ? gl.R8 : gl.RGBA8, grey ? gl.RED : gl.RGBA, gl.UNSIGNED_BYTE, source)
    if (!exact && small) gl.generateMipmap(gl.TEXTURE_2D)
    const edge = tile ? gl.REPEAT : wrap ? gl.MIRRORED_REPEAT : gl.CLAMP_TO_EDGE
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, exact ? gl.NEAREST : small ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, exact ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_WRAP_S, edge], [gl.TEXTURE_WRAP_T, edge]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    return texture
  }

  /** 排队：每帧按 6 毫秒预算分批往显卡里装，既不卡动画，也不白等整帧 */
  turn() {
    return (this.queue = (this.queue ?? Promise.resolve()).then(() => {
      if (this.frameStart && performance.now() - this.frameStart < 6) return
      return new Promise(done => {
        const go = () => { this.frameStart = performance.now(); done() }
        if (document.hidden) setTimeout(go, 0)
        else requestAnimationFrame(go)
      })
    }))
  }

  async take(name, options) {
    const answer = await fetch(new URL(`img/${name}.webp`, import.meta.url))
    if (!answer.ok) throw new Error(`${answer.status} ${name}`)
    const picture = await createImageBitmap(await answer.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })
    await this.turn()
    if (this.gone || this.lost) return null
    const texture = this.texture(picture, options)
    picture.close()
    return texture
  }

  /** mode 横窗或竖窗；view 窗口里看得见设计稿的哪一块 [左, 上, 宽, 高] */
  resize(width, height, density, { mode, view }) {
    const { gl } = this
    const limit = Math.min(density, Math.sqrt(6.6e6 / (width * height)))          // 很大的窗口降一点清晰度，别拖慢
    const [w, h] = [Math.round(width * limit), Math.round(height * limit)]
    Object.assign(this, { mode, view })
    if (this.canvas.width !== w || this.canvas.height !== h) {
      Object.assign(this.canvas, { width: w, height: h })
      if (this.cast) { gl.deleteFramebuffer(this.cast.frame); gl.deleteTexture(this.cast.texture) }
      const size = [w >> 1, h >> 1]
      const texture = gl.createTexture()
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.texStorage2D(gl.TEXTURE_2D, 1, gl.R8, ...size)
      for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
      const frame = gl.createFramebuffer()
      gl.bindFramebuffer(gl.FRAMEBUFFER, frame)
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0)
      gl.bindFramebuffer(gl.FRAMEBUFFER, null)
      this.cast = { texture, frame, size }
    }
    if (!this.sets.has(mode)) this.fetch(mode).catch(error => { if (!this.gone) { console.error('多索雷斯的图没取到', error); this.onLost?.() } })
  }

  async fetch(mode) {
    const plan = SCENE[mode]
    const [W, H] = plan.size
    const set = { done: false }
    this.sets.set(mode, set)
    const { frame, units, boats } = plan
    // 哪栋先长：顺着刷子走的方向，颜料刷到哪，楼从哪起来
    const reach = units.map(({ at: [x, y] }) => (x / W * .82 + y / H * .57) / 1.39)
    const [least, most] = [Math.min(...reach), Math.max(...reach)]
    const box = [0, 0, 1, 0, 0, 1, 1, 1]
    const hulls = Object.fromEntries(['sail', 'motor'].map(kind => {
      const own = boats.map((boat, i) => ({ ...boat, i })).filter(boat => boat.sail === (kind === 'sail'))
      const [at, face, tone] = [[], [], []]
      const list = SCENE.hulls[kind]
      for (let i = 0; i < list.length; i += 7) { at.push(...list.slice(i, i + 3)); face.push(...list.slice(i + 3, i + 6)); tone.push(list[i + 6]) }
      return [kind, { own, count: tone.length, boat: this.array('boat', { at: [3, at], face: [3, face], tone: [1, tone], where: [4, null, true] }), shade: this.array('shade', { at: [3, at], face: [3, face], tone: [1, tone], where: [4, null, true] }), wake: this.array('wake', { at: [2, box], where: [4, null, true], speed: [1, own.map(b => (b.loop ? 1 : 0)), true] }) }]
    }))
    Object.assign(set, {
      frame: [frame[0], frame[1], frame[2] - frame[0], frame[3] - frame[1]], size: plan.size, tops: plan.tops, hulls, level: levelOf(mode), cam: [0, 1, 2, 3].flatMap(col => plan.proj.map(row => row[col])), sun: plan.sun, eye: plan.eye, lay: plan.cloth,
      units: { count: units.length, array: this.array('rise', { at: [2, box], box: [4, units.flatMap(u => [u.box[0] - 1, u.box[1] - 1, u.box[2] + 1, u.box[3] + 1]), true], how: [4, units.flatMap((u, i) => [...u.up, u.top, (reach[i] - least) / (most - least)]), true], order: [1, units.map((_, i) => i + 1), true] }) },
      rings: this.array('ring', { at: [2, [-1, -1, 1, -1, -1, 1, 1, 1]], foot: [4, null, true], look: [4, null, true] }),
      signs: plan.labels.map(({ text, w, h, quad: [a, b, c, d] }) => ({ text, w, h, array: this.array('sign', { at: [3, [...a, ...b, ...d, ...c]], uv: [2, box] }) })),
    })
    this.shared ??= Promise.all([this.take('cloth', { wrap: true }), this.take('sea-field', { tile: true, grey: true })])
    const [shared, ...layers] = await Promise.all([this.shared, this.take(`${mode}-white`), this.take(`${mode}-blue`), this.take(`${mode}-bare`, { small: false }), this.take(`${mode}-map`, { exact: true }), this.take(`${mode}-light`, { small: false }), this.take(`paint-${mode}`, { grey: true, small: false })])
    if (this.gone || this.lost) return
    ;[this.cloth, this.foam] = shared
    Object.assign(set, Object.fromEntries(['white', 'blue', 'bare', 'map', 'light', 'paint'].map((name, i) => [name, layers[i]])))
    for (const sign of set.signs) sign.word = this.write(sign)
    set.done = true
    this.ready()
  }

  /** 地上的字：先写在一张小画布上，再铺到地上 */
  write({ text, w, h }) {
    const page = Object.assign(document.createElement('canvas'), { width: w * 3, height: h * 3 })
    const pen = page.getContext('2d')
    Object.assign(pen, { font: '600 96px "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif', textBaseline: 'middle' })
    pen.fillText(text, 0, 19 * 3 + 2)
    const word = this.texture(page)
    if (this.sharp) this.gl.texParameterf(this.gl.TEXTURE_2D, this.sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8)
    return word
  }

  get loaded() {
    return Boolean(this.sets.get(this.mode)?.done)
  }

  use(name, values = {}, textures = {}) {
    const { gl } = this
    const { made, at } = this.programs[name]
    const set = this.sets.get(this.mode)
    gl.useProgram(made)
    let slot = 0
    const grain = 2.4 * this.view[2] / this.canvas.width
    for (const [key, texture] of Object.entries({ white: set.white, blue: set.blue, map: set.map, ...textures })) {
      if (!at[key]) continue
      gl.activeTexture(gl.TEXTURE0 + slot)
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.uniform1i(at[key].spot, slot)
      slot += 1
    }
    for (const [key, value] of Object.entries({ view: this.view, frame: set.frame, size: set.size, screen: [this.canvas.width, this.canvas.height], cam: set.cam, tops: set.tops, on: this.on, dusk: this.dusk, grain, ...values })) this.give(at[key], value)
  }

  give(at, value) {
    if (!at) return
    const { gl } = this
    if (at.type === gl.FLOAT) at.size > 1 ? gl.uniform1fv(at.spot, value) : gl.uniform1f(at.spot, value)
    else if (at.type === gl.FLOAT_VEC2) gl.uniform2fv(at.spot, value)
    else if (at.type === gl.FLOAT_VEC3) gl.uniform3fv(at.spot, value)
    else if (at.type === gl.FLOAT_VEC4) gl.uniform4fv(at.spot, value)
    else if (at.type === gl.FLOAT_MAT3) gl.uniformMatrix3fv(at.spot, false, value)
    else if (at.type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(at.spot, false, value)
  }

  /** 第几秒时每条船在哪、船头朝哪、浮多高 */
  afloat({ at: [x, y], loop, pace, head, i }, time) {
    const bob = Math.sin(time * 1.1 + i * 2.3) * .0007
    if (!loop) return [x, y, head + Math.sin(time * .23 + i) * .10 - Math.sin(i) * .10, bob]
    const [rx, ry, lean, turn, spin] = loop
    const a = turn * (time / pace) * Math.PI * 2 + lean
    const [px, py, dx, dy] = [rx * (Math.cos(a) - Math.cos(lean)), ry * (Math.sin(a) - Math.sin(lean)), -rx * turn * Math.sin(a), ry * turn * Math.cos(a)]
    const [c, s] = [Math.cos(spin), Math.sin(spin)]
    return [x + px * c - py * s, y + px * s + py * c, Math.atan2(dx * s + dy * c, dx * c - dy * s), bob]
  }

  /**
   * wet 颜料刷到几成；clock 楼长到第几秒（见 GROWN，长完就是 Infinity）；words 地上的字几成；dusk 压暗几成；on 十二处各蓝几成；
   * flood 黄颜料把城盖住几成（打开档案）；panels 海面板 [左板的右边, 右板的左边, 上, 下]，单位是设计稿像素、从窗口左上角量；
   * roads [{ arc 三个点, wide 半宽, span 画从几成到几成, pale 退成白模几成 }]；rings [{ foot, size, ink [红, 绿, 蓝], dot }]；time 水、船、布走到第几秒，stir 动得几成
   */
  draw({ wet, clock, words, dusk, on, flood, panels, roads, rings, time, stir }) {
    if (!this.loaded || this.lost) return
    const { gl, cast } = this
    const set = this.sets.get(this.mode)
    const { sun, eye } = set
    Object.assign(this, { on, dusk })
    const [from, later, long] = GROWN
    const rise = Math.min(1, Math.max(0, (clock - from) / (later + long)))
    const town = flood < 1 && wet > 0
    const boats = town && rise > .6 ? Math.min(1, (rise - .6) / .3) * (1 - Math.min(1, flood * 2.5)) : 0
    if (boats) for (const hull of Object.values(set.hulls)) {
      const where = hull.own.flatMap(boat => this.afloat(boat, time))
      for (const kind of ['boat', 'shade', 'wake']) this.fill(hull[kind], 'where', where)
    }

    // 影子先画成一张小图：路线和船投在地上、海上的
    gl.bindFramebuffer(gl.FRAMEBUFFER, cast.frame)
    gl.viewport(0, 0, ...cast.size)
    gl.disable(gl.DEPTH_TEST)
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.enable(gl.BLEND)
    gl.blendEquation(gl.MAX)
    if (boats) for (const { shade, own, count } of Object.values(set.hulls)) {
      this.use('shade', { sun, shadow: 1 })
      gl.bindVertexArray(shade)
      gl.drawArraysInstanced(gl.TRIANGLES, 0, count, own.length)
    }
    gl.bindVertexArray(this.strip.cast)
    for (const { arc: [a, b, c], wide, span } of roads) {
      this.use('cast', { a, b, c, sun, wide: wide + .0085, own: wide, drop: 0, shadow: 1, span })
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, (STEPS + 1) * 2)
    }
    gl.blendEquation(gl.FUNC_ADD)
    gl.disable(gl.BLEND)

    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    const [, lay] = set.lay.reduce((a, b) => (Math.abs(b[0] - this.view[3]) < Math.abs(a[0] - this.view[3]) ? b : a))          // 布怎么铺，按窗口高矮挑一种
    this.use('ground', { lay, panels, level: set.level, wet, rise, flood, time, stir }, { bare: set.bare, light: set.light, paint: set.paint, cloth: this.cloth, shade: cast.texture, foam: this.foam })
    gl.bindVertexArray(this.quad)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    if (!town) return
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    if (rise < 1 && rise > 0) {
      this.use('rise', { clock, pace: GROWN })
      gl.bindVertexArray(set.units.array)
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, set.units.count)
    }
    if (words > 0) for (const { word, array } of set.signs) {
      this.use('sign', { amount: words }, { word })
      gl.bindVertexArray(array)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    if (boats) {
      for (const { wake, own } of Object.values(set.hulls)) {
        this.use('wake', { amount: boats * stir })
        gl.bindVertexArray(wake)
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, own.length)
      }
      gl.enable(gl.DEPTH_TEST)
      gl.clear(gl.DEPTH_BUFFER_BIT)
      for (const { boat, own, count } of Object.values(set.hulls)) {
        this.use('boat', { sun, shadow: 0, amount: boats })
        gl.bindVertexArray(boat)
        gl.drawArraysInstanced(gl.TRIANGLES, 0, count, own.length)
      }
      gl.disable(gl.DEPTH_TEST)
    }
    gl.bindVertexArray(this.strip.road)
    for (const { arc: [a, b, c], wide, span, pale } of roads) for (const under of [1, 0]) {
      this.use('road', { a, b, c, sun, wide, span, pale, eye, under, shadow: 0, drop: under ? -.0065 : 0 })
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, (STEPS + 1) * 2)
    }
    if (rings.length) {
      this.fill(set.rings, 'foot', rings.flatMap(({ foot, size }) => [...foot, size]))
      this.fill(set.rings, 'look', rings.flatMap(({ ink, dot }) => [...ink, dot]))
      gl.bindVertexArray(set.rings)
      for (const [part, up] of [[0, -.002], [1, .001], [2, .006]]) {
        this.use('ring', { part, up, amount: words })
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, rings.length)
      }
    }
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
