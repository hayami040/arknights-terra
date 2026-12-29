// 档案那张纸上的墨：拓本的一整块墨，或者朱栏纸的两道红框。用显卡画一块画布，墨从左上往右下铺过去，淡墨走在前头，浓墨跟上（照正片 1:22.00 到 1:22.56）。
// 墨薄的地方不是涂灰，是真的透明，露出底下的纸。料子有五张灰图（art/orgs/sui/sheets.py 算的）：石花、纸的粗细、笔丝、拓包的浓淡、先后。
// 没有显卡画布时 create() 返回 null，外面用纯色底，字照样读得到。

const SHEETS = ['fleck', 'tooth', 'hair', 'dabs', 'order']
const VERTEX = 'attribute vec2 at; varying vec2 uv; void main() { uv = at * .5 + .5; uv.y = 1. - uv.y; gl_Position = vec4(at, 0., 1.); }'
const FRAGMENT = `
precision highp float;
varying vec2 uv;
uniform sampler2D fleck, tooth, hair, dabs, order;
uniform vec2 size;
uniform vec4 calm[2];
uniform float spread, ruled, unit, soft;                        // soft：1 倍屏上边放软一点，不然成了锯齿

// 有字的地方石花少一点，字才读得清；calm 是两栏字的框（左、上、右、下）
float quiet(vec4 b, vec2 k) {
  vec2 d = max(b.xy - k, k - b.zw);
  return smoothstep(70., -20., max(d.x, d.y));
}

void main() {
  vec2 k = uv * size / unit;                                    // 以底稿单位算，窗口大小变了样子不变
  vec2 q = min(k, size / unit - k);                             // 离左右边、上下边多远
  float grain = texture2D(tooth, k / 256.).r;
  float across = texture2D(hair, k / vec2(560., 300.)).r;       // 横着的丝
  float down = texture2D(hair, k.yx / vec2(560., 300.) + .31).r;
  float slow = texture2D(order, k / 1700.).r;
  float mid = texture2D(order, k / 430. + .43).r;

  if (ruled > .5) {
    bool flat_ = q.y < q.x;
    float r = min(q.x, q.y) + (mid - .5) * 1.1 + (grain - .5) * .5;
    float silk = flat_ ? across : down;
    float thick = abs(r - 13.) / 2.2, thin = abs(r - 19.5) / .72;
    float outer = smoothstep(1.12, .78, thick), inner = smoothstep(1.3, .6, thin);
    float tired = smoothstep(.50, .80, mid + (slow - .5) * .7);                             // 笔走干了的几段
    float broken = smoothstep(.98 - tired * .62, 1.08 - tired * .62, silk * .72 + grain * .34);
    float turn = atan(uv.y - .5, uv.x - .5) / 6.28318 + .5;
    float line = max(outer, inner * .9) * (1. - broken * .82) * (.80 + .16 * grain) * step(fract(turn + .375), spread * 1.001);
    vec3 red = mix(vec3(.47, .105, .075), vec3(.34, .055, .040), smoothstep(.35, 1., thick) * outer);      // 颜料往两边积，边上深
    gl_FragColor = vec4(red * line, line);
    return;
  }

  // 四边：墨在纸上断开。左右两边是横着的笔丝拖出去，上下两边只是纸的粗细；角上最薄
  float corner = smoothstep(58., 12., q.x + q.y) * .55;
  float loose = smoothstep(.34, .72, mid);
  float rx = (q.x - 8. - (slow - .5) * 16.) / mix(8., 19., loose) - corner;
  float ry = (q.y - 9. - (slow - .5) * 14.) / mix(6., 13., loose) - corner;
  float nx = mix(grain, across, .54), ny = mix(grain, down, .34);
  float cover = smoothstep(nx - .09 * soft, nx + .09 * soft, rx) * smoothstep(ny - .11 * soft, ny + .11 * soft, ry);
  float seep = smoothstep(-.5, .7, min(rx, ry)) * (.16 + .16 * grain);                        // 边外面洇着一层很淡的墨水

  // 墨头：淡墨先到，浓墨后到，都带着笔丝
  float when = (uv.x * .56 + uv.y * .44) * .80 + (texture2D(order, k / 620.).r - .5) * .34 + (across - .5) * .13 + .10;
  float head = mix(-.10, 1.24, spread);
  float dense = smoothstep(when - .012, when + .040, head);
  float wash = smoothstep(when - .150, when + .010, head) * (.22 + .20 * grain);

  // 墨面：拓包一下下拍的浓淡；石花漏白；几处墨拍得干，纸的粗细透出来
  float still = max(quiet(calm[0], k), quiet(calm[1], k));
  float pat = texture2D(dabs, k / 512.).r - .5;
  float bare = max(texture2D(fleck, k / 512.).r, texture2D(fleck, k.yx / 780. + vec2(.27, .61)).r * .6) * mix(.62, .17, still);
  float dry = smoothstep(.86, 1.22, mid * .8 + grain * .55 - pat * .8) * mix(.13, .05, still);
  float body = 1. - max(bare, dry);
  float tone = .036 + pat * mix(.060, .042, still) + (grain - .5) * .016 + (slow - .5) * .02;
  vec3 ink = max(vec3(tone) * vec3(1.05, .99, .91), 0.);
  float a = max(cover * body, seep) * max(dense, wash);
  gl_FragColor = vec4(ink * a, a);
}`

export class Ink {
  /** sheet(name) 给出料子的地址 */
  static create(canvas, sheet) {
    const gl = canvas.getContext('webgl', { premultipliedAlpha: true, antialias: false })
    return gl && !gl.isContextLost() ? new Ink(gl, canvas, sheet) : null
  }

  constructor(gl, canvas, sheet) {
    Object.assign(this, { gl, canvas, ready: false, last: '', calm: [] })
    const program = gl.createProgram()
    for (const [kind, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(kind)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.bindAttribLocation(program, 0, 'at')
    gl.linkProgram(program)
    gl.useProgram(program)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    this.at = Object.fromEntries(['size', 'spread', 'ruled', 'unit', 'soft', 'calm'].map(name => [name, gl.getUniformLocation(program, name)]))
    let left = SHEETS.length
    for (const [i, name] of SHEETS.entries()) {
      gl.uniform1i(gl.getUniformLocation(program, name), i)
      const picture = new Image()
      picture.onload = () => {
        gl.activeTexture(gl.TEXTURE0 + i)
        gl.bindTexture(gl.TEXTURE_2D, gl.createTexture())
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, gl.LUMINANCE, gl.UNSIGNED_BYTE, picture)
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
        gl.generateMipmap(gl.TEXTURE_2D)
        left -= 1
        if (left) return
        this.ready = true
        this.last = ''
        if (this.wanted) this.draw(...this.wanted)
      }
      picture.src = sheet(name)
    }
  }

  /** width、height 屏幕像素；spread 墨铺开几成；ruled 朱栏纸；unit 底稿一个单位多大；calm 有字的几块（屏幕像素，左、上、右、下） */
  draw(width, height, density, spread, ruled, unit, calm = []) {
    this.wanted = [width, height, density, spread, ruled, unit, calm]
    const key = this.wanted.join()
    if (!this.ready || key === this.last) return
    this.last = key
    const { gl, canvas, at } = this
    const [w, h] = [Math.round(width * density), Math.round(height * density)]
    if (canvas.width !== w || canvas.height !== h) Object.assign(canvas, { width: w, height: h })
    gl.viewport(0, 0, w, h)
    gl.uniform2f(at.size, width, height)
    gl.uniform1f(at.spread, spread)
    gl.uniform1f(at.ruled, ruled ? 1 : 0)
    gl.uniform1f(at.unit, unit)
    gl.uniform1f(at.soft, Math.max(1, 2.4 / density / unit))
    gl.uniform4fv(at.calm, [0, 1].flatMap(i => (calm[i] ?? [-999, -999, -998, -998]).map(v => v / unit)))
    gl.clearColor(0, 0, 0, 0)
    gl.clear(gl.COLOR_BUFFER_BIT)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  destroy() {
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
