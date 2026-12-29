// 一片真有厚度的陶片：从墙上揭下来，边翻边放大，背面朝人停住。每人一片，缺口各不相同；背面十个人共用。
//
// 坐标用页面像素。眼睛永远正对着陶片的中心，所以停稳时和网页里的字对得上。
// 姿势：{ x, y, r 半径, turn 翻了多少弧度（0 正面，π 背面）, lean 翻的那根轴歪多少, roll 在自己平面里转多少, lift 离墙多高, sway 光往哪边偏（-1 到 1） }
//
// 光怎么算：贴图是在同样的光底下拍好的照片，平放、光不动的时候原样画出来，一点不改；
// 一翻或者光一动，就按每个点的朝向算出“现在该多亮 ÷ 拍照时多亮”，乘上去；釉的反光另算，所以高光会从釉面上扫过去。

const EYE = 2600
const THICK = .11                                      // 厚度，半径是 1
const SPAN = 2.2                                       // 贴图盖住 -1.1 到 1.1
const PIT = .63                                        // 头像坑：开口的外接圆半径
const PIT_DEEP = .062
const FLOOR = '#3a332d'                                // 头像后面的底色，和网页里那块六边形的垫底一样
const INSET = [0, .008, .020, .040, .070, .110, .160, .240]          // shapes.bin 里从外沿往里几处记了高低
const MOUTH = [0, .008, .020, .040, .070]                             // 从孔边往外
const AROUND = 720                                     // 正面的轮廓记了几个方向，背面加倍
const SUN = [130, 40]                                  // 主光：方位（y 朝上）、仰角。和 shoot.py 一致
const CARD = [130, 75]                                 // 只给釉面照出一道柔光的长灯

const VERTEX = `#version 300 es
layout(location = 0) in vec3 aPlace;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec4 aSkin;                    // 哪种面（0 顶面，1 外沿，2 孔壁）、沿边走到哪、是不是断口、挂没挂釉
layout(location = 3) in float aOther;                  // 换成背面那片的轮廓要放大几成
uniform vec2 uView, uAt;
uniform mat3 uTurn;
uniform float uRadius, uMorph;
out vec3 vPlace;
out vec3 vNormal;
out vec4 vSkin;
void main() {
  vec3 q = aPlace;
  q.xy *= mix(1., aOther, uMorph);
  vec3 p = uTurn * q * uRadius;
  p.z -= uRadius * ${THICK / 2} * abs(uTurn[2].z);                // 朝着人的那一面贴在屏幕上
  float w = 1. - p.z / ${EYE}.;
  vec2 s = uAt * w + p.xy;
  gl_Position = vec4(2. * s.x / uView.x - w, w - 2. * s.y / uView.y, -p.z / 6000., w);
  vPlace = aPlace;
  vNormal = aNormal;
  vSkin = aSkin;
}`

const FRAGMENT = `#version 300 es
precision highp float;
in vec3 vPlace;
in vec3 vNormal;
in vec4 vSkin;
uniform sampler2D uSkin, uRelief, uGrain, uFace, uWell, uArt;
uniform mat3 uTurn;
uniform vec3 uSun, uCard, uCardX, uCardY, uSun0, uCard0, uCardX0, uCardY0, uEye;
uniform vec4 uArtBox;
uniform float uFlip, uHasFace, uUpright, uHasArt, uAlpha;
out vec4 colour;

vec3 linear(vec3 c) { return c * (c * (c * .305306011 + .682171111) + .012522878); }
vec3 screen(vec3 c) { return max(1.055 * pow(max(c, 0.), vec3(.4166667)) - .055, 0.); }
float hexagon(vec2 p) { p = abs(p); return max(p.x, p.x * .5 + p.y * .8660254) / .8660254; }        // 尖朝上，1 是边

/** 不反光的陶面朝着 n 有多亮：主光、天光、右边补的一点冷光 */
vec3 matte(vec3 n, vec3 sun) {
  return vec3(1., .97, .92) * 1.05 * max(dot(n, sun), 0.) + vec3(.95, .99, 1.06) * (.19 + .13 * n.z) + vec3(.80, .92, 1.1) * .16 * max(dot(n, vec3(.80, .10, .59)), 0.);
}
float strip(float at, float half_, float blur) { return .5 * (tanh((at + half_) * blur) - tanh((at - half_) * blur)); }

/** 釉面的反光：太阳一点，长灯一道 */
vec3 shine(vec3 n, vec3 v, float rough, vec3 sun, vec3 card, vec3 cx, vec3 cy) {
  float a = rough * rough + .03;
  vec3 h = normalize(sun + v);
  float nh = max(dot(n, h), 0.), nl = max(dot(n, sun), 0.), nv = max(dot(n, v), .05);
  float d = a * a / (3.14159 * pow(nh * nh * (a * a - 1.) + 1., 2.));
  float f = .05 + .95 * pow(1. - max(dot(h, v), 0.), 5.);
  vec3 one = vec3(1., .97, .92) * min(d * f * nl / (4. * max(nl * nv, .08)) * 4.1, 3.);
  vec3 r = reflect(-v, n);
  float up = dot(r, card), blur = 1.2 / (rough * rough * 1.9 + .012);
  float g = .05 + .95 * pow(1. - nv, 5.);
  float two = up > 0. ? strip(dot(r, cx) / up, .059, blur) * strip(dot(r, cy) / up, .281, blur) : 0.;
  return one + vec3(1., .98, .95) * two * 8. * g + vec3(.98, .99, 1.02) * g * .13;
}

void main() {
  vec3 v = normalize(uEye - vPlace);                                    // 从这一点看向眼睛，在陶片自己的坐标里
  vec3 view = normalize(uTurn * v);
  bool front = uFlip > 0.;
  vec2 q = vec2(vPlace.x * uFlip, vPlace.y);
  float zoom = length(fwidth(q));                                       // 一个屏幕像素盖住陶片多大一块
  float near = 1. - smoothstep(.0012, .0030, zoom);                     // 离得近才补细砂
  vec3 c;

  if (vSkin.x > .5) {                                                   // —— 外沿和孔壁：没有照片，现算 ——
    bool inner = vSkin.x > 1.5;
    vec2 s = vec2(vSkin.y, vPlace.z);
    vec4 g1 = texture(uGrain, s * vec2(2.6, 2.6)), g2 = texture(uGrain, s * vec2(.55, 1.3) + .37);
    float broken = smoothstep(.35, .65, vSkin.z);
    float ring = sin(vPlace.z * 330. + g2.b * 6.) * .5 + .5;            // 修坯留下的横纹
    vec3 skin = mix(vec3(.640, .335, .135), vec3(.500, .225, .082), ring * .45) * (1. + (g1.b - .5) * .9 + (g2.b - .5) * .7);
    vec3 raw = mix(vec3(.700, .430, .195), vec3(.860, .640, .380), clamp(g2.b * 1.6 - .3, 0., 1.)) * (1. + (g1.b - .5) * 1.5);
    c = mix(skin, raw, broken);
    // 从正面翻过来的黑釉，贴着背面那条边，往上淌得有长有短
    float at = (vPlace.z + ${THICK / 2}) / ${THICK};                    // 0 是背面那条边
    float run = vSkin.w - at + (g1.b - .5) * .10;
    float wet = smoothstep(-.02, .02, run) * (1. - broken);
    c = mix(c, mix(vec3(.068, .022, .009), vec3(.012, .008, .006), smoothstep(.0, .16, run)), wet);
    vec3 n = normalize(vNormal);
    float bend = clamp((abs(vPlace.z) - ${THICK * .34}) / ${THICK * .16}, 0., 1.);        // 两条边是圆的
    n.z += sign(vPlace.z) * bend * bend * 1.1 * (1. - broken * .7);
    vec3 along = normalize(cross(vec3(0., 0., 1.), n));
    float bumpy = mix(.55, 1.5, broken) * (1. - wet * .85);
    n = normalize(n + (along * (g1.r - .5) + vec3(0., 0., 1.) * (g1.g - .5)) * bumpy + (along * (g2.r - .5) + vec3(0., 0., 1.) * (g2.g - .5)) * bumpy * broken * 1.6);
    vec3 w = normalize(uTurn * n);
    float shut = inner ? mix(.30, 1., smoothstep(0., 1., uFlip > 0. ? at : 1. - at)) : 1.;
    c = c * matte(w, uSun) * shut + shine(w, view, .26, uSun, uCard, uCardX, uCardY) * wet * shut;
    colour = vec4(screen(c), 1.) * uAlpha;
    return;
  }

  // —— 顶面：照片乘上“现在 ÷ 当时” ——
  vec2 uv = q / ${SPAN} + .5;
  vec4 m = texture(uRelief, uv);
  c = linear(texture(uSkin, uv).rgb);
  vec3 n = vec3(m.rg * 2. - 1., 0.);
  float gloss = m.b;
  vec4 g1 = texture(uGrain, q * 5.2), g2 = texture(uGrain, q * 1.9 + .31);
  // 列表那一块字小，砂也轻一点
  float listed = front ? 0. : smoothstep(.24, .29, q.x) * (1. - smoothstep(.92, .96, q.x)) * smoothstep(-.25, -.19, q.y) * (1. - smoothstep(.45, .51, q.y));
  float dry = near * (1. - smoothstep(.1, .5, gloss)) * (1. - .4 * listed);
  c *= 1. + ((g1.b - .5) * 1.0 + (g2.b - .5) * .30) * dry;
  vec2 sand = ((g1.rg - .5) * .85 + (g2.rg - .5) * .25) * dry;
  vec3 rest = vec3(n.xy, sqrt(max(1. - dot(n.xy, n.xy), .02)));        // 拍照时的朝向：正反两面各自平放着
  vec3 fine = normalize(rest + vec3(sand, 0.));
  mat3 lay = mat3(vec3(uFlip, 0., 0.), vec3(0., 1., 0.), vec3(0., 0., uFlip));
  mat3 world = uTurn * lay;
  vec3 now = normalize(world * fine);
  vec3 flatEye = vec3(0., 0., 1.);                                      // 照片是正对着拍的，反光也都按正对着算，停稳时才和照片一样
  vec3 light = matte(now, uSun), then = matte(rest, uSun0);
  float rough = .23;
  if (gloss > .01) {                                                    // 照片里已经有当时的反光：先减掉，再加现在的
    vec3 was = shine(rest, flatEye, rough, uSun0, uCard0, uCardX0, uCardY0) * gloss;
    vec3 is = shine(now, flatEye, rough, uSun, uCard, uCardX, uCardY) * gloss;
    vec3 body = max(c - was * .85, c * .18);
    float still = clamp(1. - distance(is, was) * 40., 0., 1.);
    c = mix(body * clamp(light / then, 0., 3.2) + is * .85, c * clamp(light / then, 0., 3.2), still);
  } else c *= clamp(light / then, 0., 3.2);

  vec2 b = (q - uArtBox.xy) / (uArtBox.zw - uArtBox.xy), bx = dFdx(b), by = dFdy(b);          // 变化率要在判断外面算，不然框边会露出一圈细线
  if (uHasArt > .5) {                                                   // —— 背上的黑像画：黑釉、刻线、红彩 ——
    if (all(greaterThan(b, vec2(0.))) && all(lessThan(b, vec2(1.)))) {
      vec2 size = vec2(textureSize(uArt, 0));
      vec3 a = textureGrad(uArt, b, bx, by).rgb;
      float big = clamp(1.4 / (length((abs(bx) + abs(by)) * size) + 1e-5), 1., 4.);                      // 画布一格摊到几个屏幕像素：放大了就把边收利落
      vec3 k = clamp((a - .5) * big + .5, 0., 1.);
      k.g = clamp((a.g - .5) * mix(1., big, .7) + .5, 0., 1.);
      k *= 1. - smoothstep(.2, .6, gloss);                                                   // 孔边已经是黑釉的地方不再画
      vec3 wide = textureLod(uArt, b, log2(size.x) - 7.6).rgb;                               // 糊开的一份：看离边多远
      vec2 e = max(vec2(1.4) / size, abs(bx) + abs(by));
      vec3 l = textureGrad(uArt, b - vec2(e.x, 0.), bx, by).rgb, r = textureGrad(uArt, b + vec2(e.x, 0.), bx, by).rgb, u = textureGrad(uArt, b - vec2(0., e.y), bx, by).rgb, d = textureGrad(uArt, b + vec2(0., e.y), bx, by).rgb;
      const vec3 HIGH = vec3(.0021, -.0030, .0008);                                         // 釉高出来、刻线凹下去、红彩再薄薄一层
      vec2 step_ = 2. * e * (uArtBox.zw - uArtBox.xy);
      vec2 slope = vec2(dot(r - l, HIGH), dot(d - u, HIGH)) / step_;
      float cut = k.g, red = k.b * (1. - cut), ink = max(k.r, k.b) * (1. - cut);
      vec3 body = vec3(rest.xy * .20 + (textureLod(uGrain, q * 1.3, 3.5).rg - .5) * .9 + (b - vec2(.45, .55)) * .16, 1.);          // 釉流平了，底下的砂只透出一点；整片微微鼓着，光一动高光就走过去
      vec3 paintRest = normalize(vec3(body.xy - slope, 1.));
      vec3 paint = normalize(world * paintRest);
      vec3 lit = matte(paint, uSun) / matte(vec3(0., 0., 1.), uSun0);
      float thin = clamp((1. - smoothstep(.10, .62, max(wide.r, wide.b))) * .8 + smoothstep(.56, .80, g2.b) * .30, 0., 1.);
      vec3 black = mix(vec3(.0125, .0082, .0065), vec3(.072, .024, .010), thin * thin);
      vec3 clay = c * 1.22 + .02;                                                            // 刻线里露出来的是没风化的新胎
      vec3 wash = mix(vec3(.300, .038, .020), vec3(.420, .080, .038), g2.b) * (1. + (g1.b - .5) * .5 * near);
      vec3 glaze = mix(black, wash, red) * lit + shine(paint, view, mix(.24, .55, red), uSun, uCard, uCardX, uCardY) * mix(.95, .22, red);
      c = mix(c, clay * clamp(lit, .35, 1.6), cut * step(.02, max(wide.r, wide.b)));
      c = mix(c, glaze, ink);
      float edge = clamp(max(wide.r, wide.b) * 2.2, 0., 1.) * (1. - ink) * (1. - cut);
      c *= 1. - edge * .20;                                                                  // 釉边在陶胎上压出的一线暗
    }
  }

  vec2 qx = dFdx(q), qy = dFdy(q);
  if (front && uHasFace > .5) {                                         // —— 头像躺在坑底：斜着看时坑壁会挡住它 ——
    mat2 upright = mat2(cos(uUpright), sin(uUpright), -sin(uUpright), cos(uUpright));
    vec2 h = upright * q / ${PIT};
    float d = hexagon(h), soft = (length(qx) + length(qy)) * ${.9 / PIT};
    float inside = 1. - smoothstep(1. - soft, 1. + soft * .2, d);
    if (inside > 0.) {
      vec2 floor_ = q - v.xy / max(v.z, .05) * ${PIT_DEEP};             // 顺着视线落到坑底的那一点
      vec2 f = upright * floor_ / ${PIT};
      float wall = smoothstep(.995, 1.012, hexagon(f));
      vec3 face = linear(textureGrad(uFace, clamp(f * .5 + .5, .002, .998), upright * qx * ${.5 / PIT}, upright * qy * ${.5 / PIT}).rgb);
      float dark = textureGrad(uWell, floor_ / ${SPAN} + .5, qx / ${SPAN}, qy / ${SPAN}).a;
      vec3 up = normalize(world * vec3(0., 0., 1.));
      vec3 lit = mix(vec3(1.), matte(up, uSun) / matte(vec3(0., 0., 1.), uSun0), .8);
      face = mix(face, vec3(.010, .004, .002), dark) * lit;
      vec3 side = vec3(.060, .026, .012) * (.4 + lit * .8);
      c = mix(c, mix(face, side, wall), inside);
    }
  }
  colour = vec4(screen(c), 1.) * uAlpha;
}`

const SHADOW_VERTEX = `#version 300 es
uniform vec2 uView, uAt, uSpread;
out vec2 vAt;
void main() { vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; vAt = c * uSpread; vec2 s = uAt + vAt; gl_Position = vec4(2. * s.x / uView.x - 1., 1. - 2. * s.y / uView.y, .99, 1.); }`
const SHADOW_FRAGMENT = `#version 300 es
precision highp float;
in vec2 vAt;
uniform vec2 uHalf;
uniform float uSoft, uDark, uHole, uLean;
out vec4 colour;
/** 一个椭圆糊开 soft 以后在 q 这里有多实：里圈全实、外圈没有；椭圆比糊的还窄时整个变淡 */
float blot(vec2 q, vec2 half_, float soft) {
  float far = length(q) + 1e-4;                                         // 顺着从中心出去的方向，看走到里圈和外圈之间的几成
  float outer = far / length(q / (half_ + soft) + 1e-6), inner = far / length(q / max(half_ - soft, half_ * .35 + soft * .25) + 1e-6);
  float t = clamp((outer - far) / max(outer - inner, 1e-3), 0., 1.);
  return t * t * (3. - 2. * t) * min(1., min(half_.x, half_.y) / soft * 1.2);
}
void main() {
  vec2 q = mat2(cos(uLean), -sin(uLean), sin(uLean), cos(uLean)) * vAt;
  float dark = blot(q, uHalf, uSoft);
  if (uHole > 0.) dark *= 1. - blot(q, uHalf * uHole, uSoft);
  colour = vec4(.21, .105, .047, 1.) * uDark * dark;
}`

/** 方位、仰角变成朝向；y 朝下，z 朝着人 */
const toward = ([az, el]) => { const [a, h] = [az * Math.PI / 180, el * Math.PI / 180]; return [Math.cos(h) * Math.cos(a), -Math.cos(h) * Math.sin(a), Math.sin(h)] }
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
const unit = a => { const l = Math.hypot(...a); return a.map(v => v / l) }
/** 灯摆在哪；sway 让它绕着陶片偏过去一点 */
function lamps(sway) {
  const card = toward([CARD[0] - sway * 34, CARD[1] - Math.abs(sway) * 2])
  const across = unit(cross([0, 0, 1], card))
  return { sun: toward([SUN[0] - sway * 13, SUN[1] + sway * 2]), card, across, along: cross(card, across) }
}
const REST = lamps(0)

export class Disc {
  /** names：十个人的名字，次序和图的编号一致；file：图名变成网址，如 name => url.href */
  static create(canvas, options) {
    const gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true })
    return gl ? new Disc(canvas, gl, options) : null
  }

  constructor(canvas, gl, { names, file }) {
    Object.assign(this, { canvas, gl, names, file, faces: new Map(), sides: new Map(), art: null, ready: false })
    this.body = this.build(VERTEX, FRAGMENT)
    this.shade = this.build(SHADOW_VERTEX, SHADOW_FRAGMENT)
    this.empty = gl.createVertexArray()
    this.sharp = gl.getExtension('EXT_texture_filter_anisotropic')
    this.flat = this.load(new ImageData(new Uint8ClampedArray([128, 128, 0, 255]), 1, 1))          // 朝向图还没到时先当它是平的、不反光
    const take = name => this.take(name)
    // 一上来就取：背面、细砂、坑影、轮廓，还有十张正面小图（首屏本来就要用，浏览器里已经有了）
    this.loading = Promise.all([take('back.webp'), take('relief-back.avif'), take('grain.avif'), take('well.webp'), fetch(file('shapes.bin')).then(r => { if (!r.ok) throw new Error('取不到 shapes.bin'); return r.arrayBuffer() }), ...names.map((_, i) => take(`face-${i}.webp`))])
      .then(([back, relief, grain, well, shapes, ...faces]) => {
        if (this.gone) return
        Object.assign(this, { grain: this.load(grain, true), well: this.load(well), shapes: this.read(shapes) })
        this.back = { skin: this.load(back), relief: this.load(relief), ...this.solid(names.length) }
        names.forEach((name, i) => this.sides.set(name, { skin: this.load(faces[i]), relief: this.flat, index: i }))
        this.ready = true
      })
    canvas.addEventListener('webglcontextlost', () => { if (!this.gone) location.reload() })
  }

  /** 取一张图。朝向图里存的是数，不能让浏览器按颜色去转 */
  async take(name) {
    const blob = await fetch(this.file(name)).then(r => { if (!r.ok) throw new Error(`取不到 ${name}`); return r.blob() })
    return createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })
  }

  /** 这个人那片的大图和朝向图。点到他时先叫一声，翻开时就是清楚的；没叫也行，draw 会自己去取，到了就换上 */
  prepare(name) {
    const side = this.sides.get(name)
    if (!side || this.gone) return this.loading.then(() => this.sides.has(name) && !this.gone ? this.prepare(name) : null)
    return side.coming ??= Promise.all([this.take(`skin-${side.index}.webp`), this.take(`relief-${side.index}.avif`)]).then(([skin, relief]) => {
      if (this.gone) return
      this.gl.deleteTexture(side.skin)
      Object.assign(side, { skin: this.load(skin), relief: this.load(relief), sharp: true })
    }).catch(() => { side.coming = null })
  }

  build(vertex, fragment) {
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
    return { program, at: name => places.get(name) ?? (places.set(name, gl.getUniformLocation(program, name)), places.get(name)) }
  }

  load(image, tile = false, into = null) {
    const { gl } = this
    const texture = into ?? gl.createTexture()
    gl.activeTexture(gl.TEXTURE7)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE)
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image)
    gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    if (this.sharp) gl.texParameterf(gl.TEXTURE_2D, this.sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8)          // 斜着看时不糊
    for (const side of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, side, tile ? gl.REPEAT : gl.CLAMP_TO_EDGE)
    image.close?.()
    return texture
  }

  /** shapes.bin：十片正面各 720 个方向，背面 1440 个。每片依次是 外沿、孔边（16 位）、外沿往里 8 处的高低、孔边往外 5 处的高低、是不是断口、外沿挂没挂釉、孔边挂没挂釉（8 位） */
  read(buffer) {
    const shapes = []
    let at = 0
    for (let i = 0; i <= this.names.length; i += 1) {
      const n = i < this.names.length ? AROUND : AROUND * 2
      const take = (Kind, count) => { const part = new Kind(buffer.slice(at, at + count * Kind.BYTES_PER_ELEMENT)); at += part.byteLength; return part }
      const [rim, hole] = [take(Uint16Array, n), take(Uint16Array, n)].map(part => Float32Array.from(part, v => v / 50000))
      const [edge, mouth] = [take(Uint8Array, n * INSET.length), take(Uint8Array, n * MOUTH.length)].map(part => Float32Array.from(part, v => v / 255 * .15 - .115))
      const [broken, wet, wetIn] = [take(Uint8Array, n), take(Uint8Array, n), take(Uint8Array, n)].map(part => Float32Array.from(part, v => v / 255))
      shapes.push({ n, rim, hole, edge, mouth, broken, wet, wetIn })
    }
    return shapes
  }

  /** 搭一片的网：朝人的那一面照着高低铺，再加外沿和孔壁两圈墙。最后一片是背面 */
  solid(which) {
    const { gl, shapes } = this
    const shape = shapes[which]
    const back = which === shapes.length - 1
    const other = shapes[shapes.length - 1]
    const { n } = shape
    const flip = back ? -1 : 1
    const data = []
    const index = []
    const open = shape.hole[0] > 0
    const push = (r, t, z, normal, skin, grow = 1) => { data.push(flip * r * Math.cos(t), r * Math.sin(t), flip * (THICK / 2 + z), ...normal, ...skin, grow); return data.length / 11 - 1 }
    // 背面左右相反：正面朝 t 的那个方向，在背面图上是 π - t
    const grow = i => back ? 1 : other.rim[((other.n / 2 - i * other.n / n) % other.n + other.n) % other.n] / shape.rim[i % n]
    const ring = (radius, height, blend = 1) => {
      const at = data.length / 11
      for (let i = 0; i <= n; i += 1) push(radius(i % n), i / n * Math.PI * 2, height(i % n), [0, 0, flip], [0, 0, 0, 0], 1 + (grow(i % n) - 1) * blend)
      return at
    }
    const join = (a, b) => { for (let i = 0; i < n; i += 1) index.push(a + i, a + i + 1, b + i + 1, a + i, b + i + 1, b + i) }
    const rings = INSET.map((inset, k) => ring(i => shape.rim[i] - .0012 - inset, i => shape.edge[i * INSET.length + k]))
    if (open) rings.push(...MOUTH.map((_, k) => MOUTH.length - 1 - k).map(k => ring(i => shape.hole[i] + .0008 + MOUTH[k], i => shape.mouth[i * MOUTH.length + k], 0)))
    else rings.push(ring(() => .3, () => -.012, 0), ring(() => 0, () => -.012, 0))
    for (let k = 1; k < rings.length; k += 1) join(rings[k - 1], rings[k])
    const wall = (radius, height, out, kind, wet, blend) => {
      const at = data.length / 11
      for (let i = 0; i <= n; i += 1) {
        const [p, q] = [(i + n - 2) % n, (i + 2) % n]
        const [tp, tq] = [(i - 2) / n * Math.PI * 2, (i + 2) / n * Math.PI * 2]
        const [dx, dy] = [radius(q) * Math.cos(tq) - radius(p) * Math.cos(tp), radius(q) * Math.sin(tq) - radius(p) * Math.sin(tp)]
        const l = Math.hypot(dx, dy) || 1
        const normal = [flip * out * dy / l, -out * dx / l, 0]
        const skin = [kind, i / n * Math.PI * 2 * radius(i % n), kind === 1 ? shape.broken[i % n] : 0, wet(i % n)]
        const g = 1 + (grow(i % n) - 1) * blend
        push(radius(i % n), i / n * Math.PI * 2, height(i % n), normal, skin, g)
        push(radius(i % n), i / n * Math.PI * 2, -THICK, normal, skin, g)
      }
      for (let i = 0; i < n; i += 1) { const a = at + i * 2; index.push(a, a + 1, a + 3, a, a + 3, a + 2) }
    }
    // 侧面的黑釉从背面那条边往上淌：背面沿口有釉的地方才有，高低沿着边慢慢变，不是一截有一截没有
    const turned = i => back ? i : ((other.n / 2 - i * other.n / n) % other.n + other.n) % other.n
    const climb = (wet, low, tall) => {
      const m = wet.length
      const reach = Math.round(m / 60)
      return i => {
        let sum = 0
        for (let k = -reach; k <= reach; k += 1) sum += wet[(i + k + m) % m]
        const a = i / m * Math.PI * 2
        const wave = .5 + .22 * Math.sin(a * 3 + 1) + .20 * Math.sin(a * 7 + 4) + .16 * Math.sin(a * 13 + 2) + .10 * Math.sin(a * 29)
        return Math.max(0, sum / (2 * reach + 1) * 1.25 - .15) * (low + tall * Math.max(0, wave))
      }
    }
    const [rise, riseIn] = [climb(other.wet, .06, .85), climb(other.wetIn, .75, .55)]
    wall(i => shape.rim[i] - .0012, i => shape.edge[i * INSET.length], 1, 1, i => rise(turned(i)), 1)
    if (open) wall(i => shape.hole[i] + .0008, i => shape.mouth[i * MOUTH.length], -1, 2, i => riseIn(turned(i)), 0)
    const mesh = gl.createVertexArray()
    gl.bindVertexArray(mesh)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STATIC_DRAW)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(index), gl.STATIC_DRAW)
    for (const [place, size, offset] of [[0, 3, 0], [1, 3, 12], [2, 4, 24], [3, 1, 40]]) {
      gl.enableVertexAttribArray(place)
      gl.vertexAttribPointer(place, size, gl.FLOAT, false, 44, offset)
    }
    gl.bindVertexArray(null)
    return { mesh, count: index.length, open }
  }

  setFace(name, image) {
    if (this.gone || this.faces.has(name)) return
    const paper = Object.assign(document.createElement('canvas'), { width: image.width, height: image.height })          // 头像是透明底，先垫上坑底的颜色
    const pen = paper.getContext('2d')
    pen.fillStyle = FLOOR
    pen.fillRect(0, 0, paper.width, paper.height)
    pen.drawImage(image, 0, 0)
    this.faces.set(name, this.load(paper))
  }

  /** 背上的画：R 黑釉，G 刻线，B 红彩，A 不用。box 是画布盖住背面哪一块 [左, 上, 右, 下]，不写就是整张背面图；画布只盖住画的那一小块会清楚得多。null 是没有画 */
  setArt(canvas, box = [-SPAN / 2, -SPAN / 2, SPAN / 2, SPAN / 2]) {
    if (this.gone) return
    if (!canvas) { this.art = null; return }
    this.artTexture = this.load(canvas, false, this.artTexture)
    this.art = { texture: this.artTexture, box }
  }

  resize(width, height, density) {
    Object.assign(this, { width, height })
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height)
  }

  clear() {
    this.gl.clearColor(0, 0, 0, 0)
    this.gl.clear(this.gl.COLOR_BUFFER_BIT | this.gl.DEPTH_BUFFER_BIT)
  }

  draw({ x, y, r, turn, lean = 0, roll = 0, name, face, lift = 1, alpha = 1, sway = 0 }) {
    const { gl } = this
    this.clear()
    if (!this.ready) return
    const [cr, sr, ct, st, cl, sl] = [Math.cos(roll), Math.sin(roll), Math.cos(turn), Math.sin(turn), Math.cos(lean), Math.sin(lean)]
    const front = ct > 0          // 过了侧立那一刻就换成背面那片的轮廓
    const side = this.sides.get(name) ?? this.sides.get(this.names[0])
    if (front) {
      if (!side.mesh) Object.assign(side, this.solid(side.index))
      if (!side.sharp) this.prepare(name)
    }
    const piece = front ? side : this.back
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    this.shadow(x, y, r, Math.abs(ct), lean, lift, alpha, piece.open)
    const times = (a, b) => a.map(row => b[0].map((_, i) => row.reduce((sum, v, j) => sum + v * b[j][i], 0)))
    const flat = (c, s) => [[c, -s, 0], [s, c, 0], [0, 0, 1]]
    const m = times(flat(cl, sl), times([[ct, 0, st], [0, 1, 0], [-st, 0, ct]], times(flat(cl, -sl), flat(cr, sr))))
    const { program, at } = this.body
    gl.useProgram(program)
    gl.bindVertexArray(piece.mesh)
    gl.enable(gl.DEPTH_TEST)
    gl.depthFunc(gl.LEQUAL)
    gl.uniform2f(at('uView'), this.width, this.height)
    gl.uniform2f(at('uAt'), x, y)
    gl.uniform1f(at('uRadius'), r)
    gl.uniformMatrix3fv(at('uTurn'), false, [0, 1, 2].flatMap(i => [m[0][i], m[1][i], m[2][i]]))
    const eye = EYE / r + THICK / 2 * Math.abs(ct)          // 眼睛在陶片自己的坐标里站在哪
    gl.uniform3f(at('uEye'), m[2][0] * eye, m[2][1] * eye, m[2][2] * eye)
    gl.uniform1f(at('uFlip'), front ? 1 : -1)
    const s = Math.min(1, Math.max(0, 1 - Math.abs(ct) / .42))
    gl.uniform1f(at('uMorph'), s * s * (3 - 2 * s))          // 快侧立时正面的缺口慢慢让成背面的，换手那一刻两片一样
    gl.uniform1f(at('uUpright'), roll)
    gl.uniform1f(at('uAlpha'), alpha)
    const lamp = sway ? lamps(sway) : REST
    for (const [k, l] of [['', lamp], ['0', REST]]) {
      gl.uniform3f(at(`uSun${k}`), ...l.sun)
      gl.uniform3f(at(`uCard${k}`), ...l.card)
      gl.uniform3f(at(`uCardX${k}`), ...l.across)
      gl.uniform3f(at(`uCardY${k}`), ...l.along)
    }
    const picture = face === null ? null : this.faces.get(face ?? name)
    const art = front ? null : this.art
    gl.uniform1f(at('uHasFace'), picture ? 1 : 0)
    gl.uniform1f(at('uHasArt'), art ? 1 : 0)
    gl.uniform4f(at('uArtBox'), ...(art?.box ?? [0, 0, 1, 1]))
    for (const [i, [place, texture]] of [['uSkin', piece.skin], ['uRelief', piece.relief], ['uGrain', this.grain], ['uFace', picture ?? this.flat], ['uWell', this.well], ['uArt', art?.texture ?? this.flat]].entries()) {
      gl.activeTexture(gl.TEXTURE0 + i)
      gl.bindTexture(gl.TEXTURE_2D, texture)
      gl.uniform1i(at(place), i)
    }
    gl.drawElements(gl.TRIANGLES, piece.count, gl.UNSIGNED_INT, 0)
  }

  /** 影子落在右下，和首屏那张影子图同一个方向；离墙越高越远越虚 */
  shadow(x, y, r, wide, lean, lift, alpha, open) {
    const { gl } = this
    const { program, at } = this.shade
    gl.useProgram(program)
    gl.bindVertexArray(this.empty)
    gl.disable(gl.DEPTH_TEST)
    gl.uniform2f(at('uView'), this.width, this.height)
    const half = [r * Math.max(THICK * .6, wide), r]
    const base = Math.min(r * .106, 12 + r * .028)          // 陶片自己的厚度投下的；放得很大时收着点，不压住孔里的字
    for (const [drop, soft, dark] of [[base + (10 + r * .16) * lift, base * .24 + (10 + r * .10) * lift, .58 - .26 * lift], [base * .5, base * .34 + 1, .30 * (1 - lift)]]) {
      gl.uniform2f(at('uAt'), x + drop * .643, y + drop * .766)
      gl.uniform2f(at('uHalf'), ...half)
      gl.uniform2f(at('uSpread'), r + soft * 2, r + soft * 2)
      gl.uniform1f(at('uSoft'), soft)
      gl.uniform1f(at('uDark'), dark * alpha)
      gl.uniform1f(at('uHole'), open ? .235 : 0)
      gl.uniform1f(at('uLean'), lean)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
  }

  /** 显卡画布最多同时开十几块，用完要自己还 */
  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
