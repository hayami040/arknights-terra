// 那排半透明的薄片，和抽出来以后的档案盒。同一个东西：一块厚的半透明板，在队伍里是磨砂的，到了面前从上往下变清。
//
// 坐标用页面像素：x 向右、y 向下、z 朝着人。z = 0 的那一面和屏幕重合，所以停稳的档案盒正好对上网页里的字。
// 一块板的姿势：{ x, y, k, yaw, pitch, roll }，x、y 是它中心在屏幕上的位置，k 是看上去的大小（1 是停稳时）。

const EYE = 1700              // 眼睛离屏幕多远（像素），越小透视越强
const DEPTH = 30              // 板有多厚
const CORNER = 7
const BEVEL = 2.5

const VERTEX = `#version 300 es
layout(location = 0) in vec3 aPlace;
layout(location = 1) in vec3 aNormal;
uniform vec2 uView, uEye, uHalf;
uniform mat3 uTurn;
uniform vec3 uAt;
out vec3 vLocal, vNormal, vFace;
void main() {
  vec3 p = uTurn * aPlace + uAt;
  float away = ${EYE}. - p.z;
  float w = away / ${EYE}.;
  vec2 s = p.xy - uEye * p.z / ${EYE}.;
  gl_Position = vec4(2. * s.x / uView.x - w, w - 2. * s.y / uView.y, (away * 1.03 - 1218.) / ${EYE}., w);
  vLocal = aPlace;
  vFace = aNormal;
  vNormal = uTurn * aNormal;
}`

const FRAGMENT = `#version 300 es
precision highp float;
in vec3 vLocal, vNormal, vFace;
uniform vec2 uHalf;
uniform sampler2D uFrostMarks, uCaseMarks, uGhost;
uniform vec3 uPaper;
uniform float uCover;       // 前面那块挡住多少光：队伍里是 1，抽出来以后是 0
uniform float uClear;       // 从上往下清到哪了，0 全是磨砂，1 全清
uniform float uGhostLevel;  // 磨砂后面透出来的影子有多深
uniform float uFog;         // 退进纸里几成
uniform float uAlpha;
uniform float uWarm;        // 光从背后透过来，板边发暖
uniform float uLift;        // 指着它时亮一点
uniform vec4 uSheet;        // 清了以后，左边那张浅色衬纸在哪（板上的比例）
out vec4 colour;

float grain(vec2 p) { return fract(sin(dot(floor(p), vec2(12.9898, 78.233))) * 43758.5453) - .5; }
float hexEdge(vec2 p) {
  p = abs(mod(p - vec2(.5, .8660254), vec2(1., 1.7320508)) - vec2(.5, .8660254));
  vec2 a = abs(p), b = abs(p - vec2(.5, .8660254));
  float da = max(a.x, dot(a, vec2(.5, .8660254))), db = max(b.x, dot(b, vec2(.5, .8660254)));
  return .5 - min(da, db);
}

void main() {
  vec2 q = vLocal.xy / uHalf * .5 + .5;                 // 板面上的比例，左上是 0
  vec3 n = normalize(vNormal);
  float front = smoothstep(.72, .98, vFace.z);
  float rim = min(min(vLocal.x + uHalf.x, uHalf.x - vLocal.x), min(vLocal.y + uHalf.y, uHalf.y - vLocal.y));

  // ---- 磨砂：上沿最亮，越往右下越暖越暗，因为前面那块挡着
  float down = clamp(q.x * .42 + q.y * .78 - .12, 0., 1.);
  float shade = uCover * smoothstep(0., 1.05, down) + .10 * q.y;
  vec3 frost = mix(vec3(.968, .961, .945), vec3(.790, .722, .615), shade * .92);
  frost += (1. - uCover) * vec3(.006, .004, .0) * (1. - q.y);
  frost = mix(frost, vec3(.985, .945, .860), uWarm * exp(-rim / (uHalf.x * .10)) * .55);      // 光从边上漏进来
  frost += exp(-rim / 9.) * vec3(.030, .032, .034);
  vec4 ghost = texture(uGhost, q);
  frost = mix(frost, ghost.rgb, ghost.a * uGhostLevel);
  vec4 marks = texture(uFrostMarks, q);
  frost = frost * (1. - marks.a) + marks.rgb;
  float alphaFrost = .97;

  // ---- 清了：几乎就是纸，左边一张浅色衬纸，右边一点点六边形纹
  vec3 glass = mix(vec3(.945, .941, .930), vec3(.893, .884, .866), smoothstep(-.1, 1.15, q.x * .55 + q.y * .6));
  vec2 inSheet = smoothstep(uSheet.xy - .004, uSheet.xy + .004, q) * (1. - smoothstep(uSheet.zw - .004, uSheet.zw + .004, q));
  glass = mix(glass, vec3(.972, .970, .962), inSheet.x * inSheet.y * .62);
  float comb = 1. - smoothstep(.0, .045, hexEdge(vLocal.xy / 58.));
  glass += comb * .034 * smoothstep(.45, 1.1, q.x * .8 + q.y * .5);
  glass += exp(-rim / 5.) * .05;
  marks = texture(uCaseMarks, q);
  glass = glass * (1. - marks.a) + marks.rgb;
  float alphaGlass = .90;

  float cleared = 1. - smoothstep(uClear * 1.36 - .30, uClear * 1.36 - .02, q.y);
  vec3 face = mix(frost, glass, cleared);
  float alpha = mix(alphaFrost, alphaGlass, cleared);

  // ---- 板边：朝上的最亮，朝下的发暖发暗
  vec3 side = mix(vec3(.990, .984, .968), vec3(.850, .775, .660), clamp(n.y * .75 + .25, 0., 1.) * (.45 + .4 * uCover));
  side = mix(side, vec3(.925, .885, .815), clamp(abs(n.x) * .55, 0., 1.));
  side += pow(max(dot(n, normalize(vec3(-.35, -.75, .56))), 0.), 12.) * .16;
  vec3 paint = mix(side, face, front);
  alpha = mix(.97, alpha, front);
  paint += grain(gl_FragCoord.xy) * .010 + uLift * .035;

  paint = mix(paint, uPaper, uFog);
  alpha *= uAlpha * (1. - uFog * uFog * .9);
  colour = vec4(paint, 1.) * alpha;
}`

const SHADOW_VERTEX = `#version 300 es
uniform vec2 uView, uCentre, uSpread;
out vec2 vAt;
void main() {
  vec2 corner = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.;
  vAt = corner * uSpread;
  vec2 s = uCentre + vAt;
  gl_Position = vec4(2. * s.x / uView.x - 1., 1. - 2. * s.y / uView.y, 0., 1.);
}`

// 方块的模糊影子有现成的算式，不用真的去糊
const SHADOW_FRAGMENT = `#version 300 es
precision highp float;
in vec2 vAt;
uniform vec2 uHalf;
uniform float uSoft, uAlpha;
uniform vec3 uInk;
out vec4 colour;
vec2 erf(vec2 x) { vec2 s = sign(x), a = abs(x); x = 1. + (.278393 + (.230389 + .078108 * (a * a)) * a) * a; x *= x; return s - s / (x * x); }
void main() {
  vec2 lo = erf((vAt + uHalf) / uSoft * .7071), hi = erf((vAt - uHalf) / uSoft * .7071);
  float dark = .25 * (lo.x - hi.x) * (lo.y - hi.y) * uAlpha;
  colour = vec4(uInk, 1.) * dark;
}`

/** 圆角厚板：正面、一圈倒角、侧壁、再一圈倒角、背面 */
function buildBoard(halfX, halfY, depth) {
  const outline = []                                    // [x, y, 法线 x, 法线 y]
  const steps = 5
  for (const [cx, cy, from] of [[halfX - CORNER, halfY - CORNER, 0], [-halfX + CORNER, halfY - CORNER, 90], [-halfX + CORNER, -halfY + CORNER, 180], [halfX - CORNER, -halfY + CORNER, 270]]) {
    for (let i = 0; i <= steps; i += 1) {
      const a = (from + 90 * i / steps) * Math.PI / 180
      outline.push([cx, cy, Math.cos(a), Math.sin(a)])
    }
  }
  const rings = [                                       // [往里收多少, z, 法线朝外几成, 法线朝前几成]
    [BEVEL, depth / 2, 0, 1], [BEVEL, depth / 2, .3, .95], [0, depth / 2 - BEVEL, .95, .3], [0, depth / 2 - BEVEL, 1, 0],
    [0, -depth / 2 + BEVEL, 1, 0], [0, -depth / 2 + BEVEL, .95, -.3], [BEVEL, -depth / 2, .3, -.95], [BEVEL, -depth / 2, 0, -1],
  ]
  const data = []
  for (const [inset, z, out, fore] of rings) for (const [cx, cy, nx, ny] of outline) data.push(cx + nx * (CORNER - inset), cy + ny * (CORNER - inset), z, nx * out, ny * out, fore)
  const n = outline.length
  const index = []
  for (const ring of [0, 7]) for (let i = 1; i < n - 1; i += 1) index.push(ring * n, ring * n + i, ring * n + i + 1)
  for (let r = 0; r < 7; r += 1) for (let i = 0; i < n; i += 1) {
    const a = r * n + i
    const b = r * n + (i + 1) % n
    index.push(a, b, b + n, a, b + n, a + n)
  }
  return { data: new Float32Array(data), index: new Uint16Array(index) }
}

function turnMatrix(yaw, pitch, roll) {
  const [cy, sy, cx, sx, cz, sz] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch), Math.cos(roll), Math.sin(roll)]
  // 先绕竖轴转，再低头，再歪一点；按列存
  const m = [[cy, 0, sy], [sx * sy, cx, -sx * cy], [-cx * sy, sx, cx * cy]]
  const rows = [m[0].map((v, i) => cz * v - sz * m[1][i]), m[0].map((v, i) => sz * v + cz * m[1][i]), m[2]]
  return [rows[0][0], rows[1][0], rows[2][0], rows[0][1], rows[1][1], rows[2][1], rows[0][2], rows[1][2], rows[2][2]]
}

export class Slabs {
  static create(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true })
    return gl ? new Slabs(canvas, gl) : null
  }

  constructor(canvas, gl) {
    this.canvas = canvas
    this.gl = gl
    this.board = this.program(VERTEX, FRAGMENT)
    this.shade = this.program(SHADOW_VERTEX, SHADOW_FRAGMENT)
    this.vertices = gl.createVertexArray()
    this.empty = gl.createVertexArray()
    this.buffers = [gl.createBuffer(), gl.createBuffer()]
    this.ghosts = new Map()
    this.blank = this.upload(new OffscreenCanvas(1, 1), true)
    this.gone = false
    canvas.addEventListener('webglcontextlost', () => { if (!this.gone) location.reload() })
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
    return { program, at: name => places.get(name) ?? (places.set(name, gl.getUniformLocation(program, name)), places.get(name)) }
  }

  upload(source, small = false, old = null) {
    const { gl } = this
    if (small && source.width === 1) source.getContext('2d')
    const texture = old ?? gl.createTexture()
    gl.activeTexture(gl.TEXTURE3)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source)
    if (!small) gl.generateMipmap(gl.TEXTURE_2D)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, small ? gl.LINEAR : gl.LINEAR_MIPMAP_LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
    return texture
  }

  resize(width, height, density) {
    Object.assign(this, { width, height, density })
    this.canvas.width = Math.round(width * density)
    this.canvas.height = Math.round(height * density)
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height)
  }

  /** 板多大（停稳时的页面像素），磨砂面和清了以后面上各有什么（两张画布） */
  setBoard(width, height, frostMarks, caseMarks) {
    const { gl } = this
    this.half = [width / 2, height / 2]
    const { data, index } = buildBoard(width / 2, height / 2, DEPTH)
    this.count = index.length
    gl.bindVertexArray(this.vertices)
    gl.bindBuffer(gl.ARRAY_BUFFER, this.buffers[0])
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.buffers[1])
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, index, gl.STATIC_DRAW)
    for (const [place, offset] of [[0, 0], [1, 12]]) {
      gl.enableVertexAttribArray(place)
      gl.vertexAttribPointer(place, 3, gl.FLOAT, false, 24, offset)
    }
    this.frostMarks = this.upload(frostMarks, false, this.frostMarks)
    this.caseMarks = this.upload(caseMarks, false, this.caseMarks)
    for (const texture of this.ghosts.values()) gl.deleteTexture(texture)
    this.ghosts.clear()
  }

  setGhost(name, canvas) {
    this.ghosts.set(name, this.upload(canvas, true, this.ghosts.get(name) ?? null))
  }

  /** boards 从远到近排好；eye 是眼睛正对着屏幕上哪一点 */
  draw({ boards, eye, paper, shadow }) {
    const { gl } = this
    gl.clearColor(0, 0, 0, 0)
    gl.clearDepth(1)
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.enable(gl.BLEND)
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    gl.enable(gl.DEPTH_TEST)
    gl.depthFunc(gl.LEQUAL)
    for (const board of boards) {
      if (board.shadow) this.drawShadow(board)
      this.drawBoard(board, eye, paper)
    }
  }

  drawShadow({ x, y, k, shadow }) {
    const { gl } = this
    const { program, at } = this.shade
    gl.useProgram(program)
    gl.bindVertexArray(this.empty)
    gl.disable(gl.DEPTH_TEST)
    gl.uniform2f(at('uView'), this.width, this.height)
    gl.uniform2f(at('uHalf'), this.half[0] * k * .97, this.half[1] * k * .97)
    // 两层：一层散开的大影子，一层贴着下沿的
    for (const [drop, soft, dark] of [[44, 46, .20], [10, 10, .13]]) {
      gl.uniform2f(at('uCentre'), x + 6 * k, y + drop * k)
      gl.uniform2f(at('uSpread'), this.half[0] * k + soft * 3.4, this.half[1] * k + soft * 3.4)
      gl.uniform1f(at('uSoft'), soft)
      gl.uniform1f(at('uAlpha'), dark * shadow)
      gl.uniform3f(at('uInk'), .40, .345, .27)
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    gl.enable(gl.DEPTH_TEST)
  }

  drawBoard({ x, y, k, yaw = 0, pitch = 0, roll = 0, cover = 0, clear = 0, ghost = null, ghostLevel = 0, fog = 0, alpha = 1, warm = 0, lift = 0, sheet = [2, 2, 2, 2] }, eye, paper) {
    if (alpha <= .003 || fog >= .995) return
    const { gl } = this
    const { program, at } = this.board
    gl.useProgram(program)
    gl.bindVertexArray(this.vertices)
    // 从“看上去在哪、多大”倒推它真正在哪：正面贴着 face 那一层，停稳时 face 是 0
    const face = EYE * (1 - 1 / k)
    const w = 1 - face / EYE
    gl.uniform2f(at('uView'), this.width, this.height)
    gl.uniform2f(at('uEye'), ...eye)
    gl.uniform2f(at('uHalf'), ...this.half)
    gl.uniform3f(at('uAt'), x * w + eye[0] * face / EYE, y * w + eye[1] * face / EYE, face - DEPTH / 2)
    gl.uniformMatrix3fv(at('uTurn'), false, turnMatrix(yaw, pitch, roll))
    gl.uniform3f(at('uPaper'), ...paper)
    gl.uniform4f(at('uSheet'), ...sheet)
    for (const [name, value] of Object.entries({ uCover: cover, uClear: clear, uGhostLevel: ghostLevel, uFog: fog, uAlpha: alpha, uWarm: warm, uLift: lift })) gl.uniform1f(at(name), value)
    const textures = [this.frostMarks, this.caseMarks, this.ghosts.get(ghost) ?? this.blank]
    for (const [i, name] of ['uFrostMarks', 'uCaseMarks', 'uGhost'].entries()) {
      gl.activeTexture(gl.TEXTURE0 + i)
      gl.bindTexture(gl.TEXTURE_2D, textures[i])
      gl.uniform1i(at(name), i)
    }
    gl.drawElements(gl.TRIANGLES, this.count, gl.UNSIGNED_SHORT, 0)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
