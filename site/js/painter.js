// 把一层层的图画到整屏的画布上。每一层是一张图加一个三乘三矩阵（图上像素 → 屏幕像素）。
//
// 每个地方有两张图：final 是成品，base 是同一张画去掉头像、线和字。两张叠着用：
//   ink = 1 画的是成品，ink = 0 只剩地面；指着一个人时，别处的 ink 降下去，地面一点不变。
//
// 有两种画法，接口相同（upload、drop、setGlow、resize、paint）：
//   GlPainter   用显卡画，能推镜头
//   FlatPainter 浏览器没有 WebGL 时用普通画布画，只会摆正的图，所以那时候改成淡入淡出

const MAX_KEEP = 56           // 一张图里最多几个框：标题、地名，加上全部头像（远景最多，20 + 32）。超了 build_data.py 会停下来说

const VERTEX = `#version 300 es
void main() {
  vec2 corner = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.);
  gl_Position = vec4(corner, 0., 1.);
}`

const FRAGMENT = `#version 300 es
precision highp float;
precision highp int;

uniform vec2 uScreen;            // 画布多大（设备像素）
uniform vec2 uPicture;           // 图的宽高（图上像素）
uniform mat3 uToPicture;         // 屏幕 → 图上像素
uniform sampler2D uFinal, uBase, uGlow, uDepth;
uniform float uHasDepth;         // 1：按高度图逐像素重投影，消除高楼/高塔与地面的视差抖动；0：走原来的单平面投影
uniform mat3 uToPictureHi, uToPictureLo;
uniform float uDepthTop;         // 当前光线起点的归一化高度（镜头低于最高点时会往下收）
uniform float uPatch;            // 1：楼背后取不到颜色的地方拿旁边的背景补上（近景用，它底下只有压暗的远景）；0：空着，露出底下那一层
uniform float uAlpha;            // 这一层多不透明
uniform float uLight;            // 这一层多亮，1 是原样
uniform float uInk;              // 头像、线、字显出几成
uniform float uDim;              // 退后的那些剩几成
uniform float uReach;            // 图的边往外延伸多远（以图高为 1）
uniform float uFeather;          // 从边往里软多深（中心到边算 1）；停稳时是 0，成品图原样露着
uniform vec3 uNight;             // 最底下一层，图外面最后沉到这个颜色
uniform bool uBottom;            // 是不是最底下一层
uniform vec2 uGlowLevel;         // 指着的那一国、刚离开的那一国，各亮几成
uniform int uKeepCount;
uniform vec4 uKeep[${MAX_KEEP}];        // 不退后的框
uniform float uKeepLevel[${MAX_KEEP}];
uniform float uEven;             // 1：该退后的头像整个退匀，不沾旁边那些框的光（远景用）
uniform float uMeltDark;         // 1：暗的地方先化（底色是暗的），0：亮的地方先化
uniform vec4 uMelt;              // 推进建筑时化成什么底色、化了几成；平时是 0
out vec4 colour;

const float SHARPEN = .78;       // 缩小显示时取略细一档，线和字更清楚

float boxDistance(vec2 p, vec4 box) {
  return length(max(max(box.xy - p, p - box.zw), 0.));
}

void main() {
  vec3 sp = vec3(gl_FragCoord.x, uScreen.y - gl_FragCoord.y, 1.);
  vec3 q = uToPicture * sp;
  if (q.z <= 0.) discard;                                    // 在镜头背后
  vec2 at = q.xy / q.z;
  vec2 uv = at / uPicture;
  // 糊多少靠取样的步子来控制；步子照平滑的平面坐标算，深度断崖和翻折缝上都不会出杂边
  vec2 stepX = dFdx(uv) * SHARPEN, stepY = dFdy(uv) * SHARPEN;

  if (uHasDepth > .5) {
    vec3 qHi = uToPictureHi * sp;
    vec3 qLo = uToPictureLo * sp;
    const int STEPS = 32;
    float dzStep = uDepthTop / float(STEPS);
    float prevRz = uDepthTop;
    float hitT = 1., prevT = 0., bestBgT = 0.;
    bool found = false, occluded = false, patched = false;
    for (int s = 1; s <= STEPS; s += 1) {
      float t = float(s) / float(STEPS);
      float rz = uDepthTop * (1. - t);
      vec3 qs = mix(qHi, qLo, t);
      if (qs.z <= 0.) { prevRz = rz; continue; }
      vec2 uvs = (qs.xy / qs.z) / uPicture;
      bool inImg = all(greaterThanEqual(uvs, vec2(0.))) && all(lessThanEqual(uvs, vec2(1.)));
      float sz = inImg ? textureLod(uDepth, uvs, 0.).r : -1.;
      if (!found && rz <= sz) {
        if (sz > prevRz + dzStep * 1.5) {
          if (!occluded) bestBgT = float(s - 1) / float(STEPS);
          occluded = true;
        } else {
          hitT = t;
          prevT = float(s - 1) / float(STEPS);
          found = true;
          break;
        }
      }
      prevRz = rz;
    }
    if (found) {
      float loT = prevT, hiT = hitT;
      for (int b = 0; b < 5; b += 1) {
        float mid = .5 * (loT + hiT);
        float rz = uDepthTop * (1. - mid);
        vec3 qs = mix(qHi, qLo, mid);
        vec2 uvs = (qs.xy / qs.z) / uPicture;
        bool inImg = all(greaterThanEqual(uvs, vec2(0.))) && all(lessThanEqual(uvs, vec2(1.)));
        float sz = inImg ? textureLod(uDepth, uvs, 0.).r : -1.;
        if (rz <= sz) hiT = mid;
        else loT = mid;
      }
      hitT = hiT;
    } else {
      patched = occluded && !uBottom && uPatch > .5;
      if (occluded && !uBottom && !patched) discard;
      hitT = occluded ? bestBgT : 1.;
    }
    vec3 qHit = mix(qHi, qLo, hitT);
    if (qHit.z <= 0.) discard;
    at = qHit.xy / qHit.z;
    if (patched) {
      // 先找准光线钻到楼背后去的那一点，往外退一格半高度图，免得沾上楼边的颜色
      float open = bestBgT, shut = bestBgT + 1. / float(STEPS);
      for (int b = 0; b < 6; b += 1) {
        float mid = .5 * (open + shut);
        vec3 qs = mix(qHi, qLo, mid);
        if (uDepthTop * (1. - mid) <= textureLod(uDepth, (qs.xy / qs.z) / uPicture, 0.).r) shut = mid;
        else open = mid;
      }
      vec3 qEdge = mix(qHi, qLo, open);
      vec2 edge = qEdge.xy / qEdge.z, along = qLo.xy / qLo.z - edge;
      edge -= along / max(length(along), 1e-3) * uPicture.x / float(textureSize(uDepth, 0).x) * 1.5;
      // 从那里把背景翻过来接着铺；翻过去落在另一座更高的楼上，就只用边上那一点的颜色
      vec2 turned = edge - along;
      at = textureLod(uDepth, turned / uPicture, 0.).r <= uDepthTop * (1. - open) ? turned : edge;
    }
    uv = at / uPicture;
  }

  // 图外面：把图对着边翻过去，越远越糊，接上去的还是同一片地的颜色，没有硬边。
  // 只有远景的上边不翻，把天的颜色往上抹开就行：翻过去会多出一片晨光
  vec2 tall = vec2(uPicture.x / uPicture.y, 1.);
  float outside = length(max(max(-uv, uv - 1.), 0.) * tall);
  vec2 inside = clamp(1. - abs(1. - abs(uv)), 0., 1.);
  if (uBottom && uv.y < 0.) inside.y = 0.;
  if (outside > 0.) {
    float soften = min(outside * .5, .05);
    stepX = vec2(max(length(stepX), soften / tall.x), 0.);
    stepY = vec2(0., max(length(stepY), soften));
  }

  float ink = outside > 0. ? 0. : uInk;                      // 翻过去的只要地面，不要倒着的字和头像
  if (uDim < 1.) {
    float around = 0., core = 0., yield = 0.;                // 框和它外面一圈；只有框本身；这里是不是该退后的头像
    for (int i = 0; i < uKeepCount; i += 1) {
      float away = boxDistance(at, uKeep[i]);
      around = max(around, uKeepLevel[i] * (1. - smoothstep(4., 70., away)));
      core = max(core, uKeepLevel[i] * (1. - smoothstep(0., 6., away)));
      yield = max(yield, (1. - uKeepLevel[i]) * (1. - smoothstep(4., 10., away)));
    }
    ink *= mix(uDim, 1., max(core, around * (1. - yield * uEven)));
  }

  vec3 paint = textureGrad(uFinal, inside, stepX, stepY).rgb;
  if (ink < 1.) paint = mix(textureGrad(uBase, inside, stepX, stepY).rgb, paint, ink);

  float glowing = uGlowLevel.x + uGlowLevel.y;
  if (glowing > 0.) {
    float lit = dot(textureLod(uGlow, uv, 0.).rg, uGlowLevel);
    paint = paint * (1. + .6 * lit) / (1. + .6 * lit * paint);   // 暗处和中间调提得多，亮处几乎不动，徽记和雪地不会发白
    paint *= 1. - .18 * min(glowing, 1.) * (1. - min(lit, 1.));
  }

  paint *= uLight;
  // 白墙先化成底色，暗的地方后化：像是墙自己变成了纸
  if (uMelt.a > 0.) paint = mix(paint, uMelt.rgb, smoothstep(0., 1., uMelt.a * 2.1 - (uMeltDark > .5 ? dot(paint, vec3(.3, .59, .11)) : 1. - dot(paint, vec3(.3, .59, .11))) * 1.1));

  // 边上怎么没进底下那一层：停稳时只有图外面渐渐淡出；路上从中间往外铺，圆角，看不出是一张方图。
  // 亮的地方先出来、暗的后出来，边就跟着地势走，不是一个光滑的椭圆
  float left = 1. - smoothstep(0., uReach, outside);
  if (uFeather > 0.) {
    vec2 centred = abs(uv - .5) * 2.;
    float inward = 1. - pow(pow(centred.x, 3.) + pow(centred.y, 3.), 1. / 3.);
    float lateness = .32 - dot(paint, vec3(.3, .59, .11));
    float arrived = smoothstep(0., 1., inward / uFeather - lateness * 1.1);
    left *= mix(1., arrived, min(uFeather * 8., 1.));
  }
  colour = uBottom ? vec4(mix(uNight, paint, left), uAlpha) : vec4(paint, uAlpha * left);
}`

const NIGHT = [7 / 255, 10 / 255, 14 / 255]       // 远景没探明的地方沉进去的那个黑

export function createPainter(canvas, pictureSize) {
  const gl = canvas.getContext('webgl2', { alpha: false, antialias: false, powerPreference: 'high-performance' })
  return gl ? new GlPainter(canvas, gl, pictureSize) : new FlatPainter(canvas, pictureSize)
}

class GlPainter {
  canFly = true

  constructor(canvas, gl, pictureSize) {
    this.canvas = canvas
    this.gl = gl
    this.pictureSize = pictureSize
    this.anisotropy = gl.getExtension('EXT_texture_filter_anisotropic')
    this.program = buildProgram(gl)
    this.at = name => gl.getUniformLocation(this.program, name)
    this.uniforms = Object.fromEntries(
      ['uScreen', 'uPicture', 'uToPicture', 'uFinal', 'uBase', 'uGlow', 'uDepth', 'uHasDepth', 'uToPictureHi', 'uToPictureLo', 'uDepthTop', 'uPatch',
        'uAlpha', 'uLight', 'uInk', 'uDim', 'uReach', 'uFeather', 'uNight', 'uBottom',
        'uGlowLevel', 'uKeepCount', 'uKeep', 'uKeepLevel', 'uEven', 'uMelt', 'uMeltDark'].map(name => [name, this.at(name)]),
    )
    gl.useProgram(this.program)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
    gl.clearColor(...NIGHT, 1)
    gl.uniform1i(this.uniforms.uFinal, 0)
    gl.uniform1i(this.uniforms.uBase, 1)
    gl.uniform1i(this.uniforms.uGlow, 2)
    gl.uniform1i(this.uniforms.uDepth, 3)
    gl.uniform2f(this.uniforms.uPicture, ...pictureSize)
    gl.uniform3f(this.uniforms.uNight, ...NIGHT)
    gl.bindVertexArray(gl.createVertexArray())
    this.glow = gl.createTexture()
    // 显卡偶尔会收回画布（休眠、换显卡）。地址里记着在哪，重开这一页最稳妥
    canvas.addEventListener('webglcontextlost', () => location.reload())
  }

  resize(width, height, density) {
    this.density = density
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    this.gl.uniform2f(this.uniforms.uScreen, this.canvas.width, this.canvas.height)
  }

  upload(bitmap) {
    const { gl } = this
    const texture = gl.createTexture()
    const levels = Math.floor(Math.log2(Math.max(bitmap.width, bitmap.height))) + 1
    gl.activeTexture(gl.TEXTURE0)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.texStorage2D(gl.TEXTURE_2D, levels, gl.RGBA8, bitmap.width, bitmap.height)
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, bitmap)
    gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
    if (this.anisotropy) gl.texParameterf(gl.TEXTURE_2D, this.anisotropy.TEXTURE_MAX_ANISOTROPY_EXT, 4)
    bitmap.close()
    return texture
  }

  uploadDepth(bitmap) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.activeTexture(gl.TEXTURE3)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bitmap)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
    bitmap.close()
    return texture
  }

  drop(texture) {
    this.gl.deleteTexture(texture)
  }

  /** 国家发亮用的遮罩：一张小画布，红色是指着的那一国，绿色是刚离开的那一国 */
  setGlow(canvas) {
    const { gl } = this
    gl.activeTexture(gl.TEXTURE2)
    gl.bindTexture(gl.TEXTURE_2D, this.glow)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
  }

  paint(layers) {
    this.gl.clear(this.gl.COLOR_BUFFER_BIT)
    layers.forEach((layer, index) => this.paintLayer(layer, index === 0))
  }

  paintLayer({ picture, toPicture, depth = null, alpha, light = 1, ink = 1, dim = 1, keep = [], even = false, glow = [0, 0], reach, feather = 0, melt = [0, 0, 0, 0], meltDark = false }, bottom) {
    const { gl, uniforms, density } = this
    gl.activeTexture(gl.TEXTURE0)
    gl.bindTexture(gl.TEXTURE_2D, picture.final)
    gl.activeTexture(gl.TEXTURE1)
    gl.bindTexture(gl.TEXTURE_2D, picture.base ?? picture.final)
    // 矩阵给的是页面像素，画布是设备像素；显卡要按列存
    const asGl = m => [
      m[0] / density, m[3] / density, m[6] / density,
      m[1] / density, m[4] / density, m[7] / density,
      m[2], m[5], m[8],
    ]
    gl.uniformMatrix3fv(uniforms.uToPicture, false, asGl(toPicture))
    if (depth) {
      gl.activeTexture(gl.TEXTURE3)
      gl.bindTexture(gl.TEXTURE_2D, depth.texture)
      gl.uniform1f(uniforms.uHasDepth, 1)
      gl.uniformMatrix3fv(uniforms.uToPictureHi, false, asGl(depth.toPictureHi))
      gl.uniformMatrix3fv(uniforms.uToPictureLo, false, asGl(depth.toPictureLo))
      gl.uniform1f(uniforms.uDepthTop, depth.topNorm)
      gl.uniform1f(uniforms.uPatch, depth.patch ? 1 : 0)
    } else {
      gl.uniform1f(uniforms.uHasDepth, 0)
    }
    gl.uniform1f(uniforms.uAlpha, alpha)
    gl.uniform1f(uniforms.uLight, light)
    gl.uniform1f(uniforms.uInk, ink)
    gl.uniform1f(uniforms.uDim, dim)
    gl.uniform1f(uniforms.uReach, reach)
    gl.uniform1f(uniforms.uFeather, feather)
    gl.uniform1i(uniforms.uBottom, bottom ? 1 : 0)
    gl.uniform2f(uniforms.uGlowLevel, ...glow)
    gl.uniform4f(uniforms.uMelt, ...melt)
    gl.uniform1f(uniforms.uMeltDark, meltDark ? 1 : 0)
    const kept = dim < 1 ? keep.slice(0, MAX_KEEP) : []
    gl.uniform1i(uniforms.uKeepCount, kept.length)
    gl.uniform1f(uniforms.uEven, even ? 1 : 0)
    if (kept.length) {
      gl.uniform4fv(uniforms.uKeep, kept.flatMap(k => k.box))
      gl.uniform1fv(uniforms.uKeepLevel, kept.map(k => k.level))
    }
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }
}

function buildProgram(gl) {
  const program = gl.createProgram()
  for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
    const shader = gl.createShader(type)
    gl.shaderSource(shader, source)
    gl.compileShader(shader)
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
    gl.attachShader(program, shader)
  }
  gl.linkProgram(program)
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program))
  return program
}

class FlatPainter {
  canFly = false

  constructor(canvas, pictureSize) {
    this.canvas = canvas
    this.pictureSize = pictureSize
    this.context = canvas.getContext('2d', { alpha: false })
  }

  resize(width, height, density) {
    this.density = density
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
  }

  upload(bitmap) {
    return bitmap
  }

  uploadDepth(bitmap) {
    bitmap.close()
    return null
  }

  drop(bitmap) {
    bitmap.close()
  }

  setGlow() {}                // 普通画布不做发亮，靠国名的焦点框和指针形状

  paint(layers) {
    const { context, canvas } = this
    context.setTransform(1, 0, 0, 1, 0, 0)
    context.globalAlpha = 1
    context.fillStyle = `rgb(${NIGHT.map(v => v * 255).join(' ')})`
    context.fillRect(0, 0, canvas.width, canvas.height)
    for (const [index, { picture, toPicture, alpha, ink = 1, dim = 1, keep = [], upright, reach }] of layers.entries()) {
      if (!upright) continue          // 斜着的那一层（近景外面垫的远景）画不了，图外面由 drawOutside 接上
      const scale = this.density * toPicture[8] / toPicture[0]
      context.setTransform(scale, 0, 0, scale, -toPicture[2] / toPicture[0] * this.density, -toPicture[5] / toPicture[4] * this.density)
      const drawAt = (image, opacity) => {
        context.globalAlpha = opacity
        context.drawImage(image, 0, 0, ...this.pictureSize)
      }
      this.drawOutside(picture.base, alpha, reach, index === 0)
      const shown = ink * dim
      if (shown < 1 && picture.base) drawAt(picture.base, alpha)
      drawAt(picture.final, picture.base ? alpha * shown : alpha)
      if (dim === 1) continue
      // 不退后的那些：从成品图上原位剪一块盖回去
      const zoom = picture.final.width / this.pictureSize[0]
      for (const { box: [left, top, right, bottom], level } of keep) {
        if (!level) continue
        context.globalAlpha = alpha * level
        context.drawImage(picture.final, left * zoom, top * zoom, (right - left) * zoom, (bottom - top) * zoom, left, top, right - left, bottom - top)
      }
    }
  }

  /**
   * 图铺不满窗口时，图外面接什么：把无字底图对着边翻过去，越远越沉进夜色，边上就不是一条硬线。
   * 和显卡画法一个意思，只是不会越远越糊。最底下那层（远景）的上边不翻，把最上一行的天色拉长：翻过去会多出一片晨光
   */
  drawOutside(base, alpha, reach, bottomLayer) {
    const { context, canvas } = this
    const [width, height] = this.pictureSize
    const { a: scale, e, f } = context.getTransform()
    const [left, top] = [-e / scale, -f / scale]                       // 画布的四边落在图上哪里
    const [right, bottom] = [left + canvas.width / scale, top + canvas.height / scale]
    const depth = Math.min(reach, .24) * height                        // 倒影不糊，拖长了看得出来，所以比显卡画法收得早
    const night = share => `rgb(${NIGHT.map(v => v * 255).join(' ')} / ${share})`
    const under = 1 / scale                                            // 往图底下多垫一个像素，接缝处不会透出一条黑线
    const [wide, high] = [right - left, bottom - top]
    // 每一边：露出来多宽、怎么翻、画在哪一块、渐变从哪到哪
    const sides = [
      { gap: -top, flip: [1, -1, 0, 2 * under], area: [left, top, wide, under - top], from: [0, 0], to: [0, -depth], sky: bottomLayer },
      { gap: bottom - height, flip: [1, -1, 0, 2 * (height - under)], area: [left, height - under, wide, bottom - height + under], from: [0, height], to: [0, height + depth] },
      { gap: -left, flip: [-1, 1, 2 * under, 0], area: [left, top, under - left, high], from: [0, 0], to: [-depth, 0] },
      { gap: right - width, flip: [-1, 1, 2 * (width - under), 0], area: [width - under, top, right - width + under, high], from: [width, 0], to: [width + depth, 0] },
    ]
    context.globalAlpha = alpha
    for (const { gap, flip: [flipX, flipY, moveX, moveY], area, from, to, sky } of sides) {
      if (gap * scale < 1) continue
      context.save()
      context.beginPath()
      context.rect(...area)
      context.clip()
      if (base && sky) {
        context.drawImage(base, 0, 0, base.width, 1, 0, -gap, width, gap + under)
      } else if (base) {
        context.transform(flipX, 0, 0, flipY, moveX, moveY)
        context.drawImage(base, 0, 0, width, height)
        context.transform(flipX, 0, 0, flipY, moveX * -flipX, moveY * -flipY)
      }
      const shade = context.createLinearGradient(...from, ...to)
      for (const at of [0, .25, .5, .75, 1]) shade.addColorStop(at, night(base ? at * at * (3 - 2 * at) : 1))
      context.fillStyle = shade
      context.fillRect(...area)
      context.restore()
    }
  }
}
