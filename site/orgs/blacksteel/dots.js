// 打开工牌那一下的黄黑网点，照《不义之财》PV：0:16.40–0:16.60 从牌子铺开，0:52.33–0:52.58 换成稀网点、黄色从底边往上涨、一下没了。
// 用显卡画在一张画布上；没有显卡画布就没有这一下，不影响别的。

const VERTEX = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const FRAGMENT = `precision highp float;
uniform vec2 size, from; uniform float time, cell, soft;
float noise(vec2 q) { vec2 i = floor(q), f = fract(q); f = f * f * (3. - 2. * f); vec4 h = fract(sin(vec4(dot(i, vec2(12.99, 78.23)), dot(i + vec2(1., 0.), vec2(12.99, 78.23)), dot(i + vec2(0., 1.), vec2(12.99, 78.23)), dot(i + 1., vec2(12.99, 78.23)))) * 43758.5); return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y); }
void main() {
  vec2 at = vec2(gl_FragCoord.x, size.y - gl_FragCoord.y);
  vec2 middle = (floor(at / cell) + .5) * cell, off = abs(at - middle) / cell;
  float level, dark;
  if (time < .55) {
    float grow = smoothstep(.10, .55, time);
    vec2 d = (middle - from) / size.y;
    float streak = noise(vec2(middle.x / size.y * 2.2, middle.y / size.y * 13.)) * .5 + noise(middle / size.y * 5.) * .3;
    level = (grow * (.20 + streak * .62) - length(d * vec2(.62, 1.2))) * 5.5 + .5;
    dark = smoothstep(.06, .34, time) * .93;
  } else {
    float rise = (time - .55) / .45;
    level = (middle.y / size.y - 1. + .13 + rise * .20) * 3.4 + noise(vec2(middle.x / size.y * 3., 2.)) * .12;
    dark = .93;
  }
  float reach = clamp(level, 0., 1.) * .74;
  float dot_ = 1. - smoothstep(reach - soft, reach + soft, max(off.x + off.y * .35, off.y + off.x * .35));
  if (level <= 0.) dot_ = 0.;
  vec3 colour = mix(vec3(.008, .043, .031), vec3(.945, .925, .45), dot_);
  float alpha = max(dark, dot_);
  gl_FragColor = vec4(colour * alpha, alpha);
}`

export class Dots {
  /** 没有显卡画布时返回 null */
  static on(canvas) {
    const gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false })
    return gl ? new Dots(canvas, gl) : null
  }

  constructor(canvas, gl) {
    Object.assign(this, { canvas, gl })
    const program = this.program = gl.createProgram()
    for (const [kind, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(kind)
      gl.shaderSource(shader, text)
      gl.compileShader(shader)
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program))
    gl.useProgram(program)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0)
    this.at = Object.fromEntries(['size', 'from', 'time', 'cell', 'soft'].map(name => [name, gl.getUniformLocation(program, name)]))
    this.shown = false
  }

  resize(width, height, sharp) {
    this.sharp = Math.min(1.5, sharp)
    this.canvas.width = Math.round(width * this.sharp)
    this.canvas.height = Math.round(height * this.sharp)
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height)
  }

  /** time 0～1 是这一下走到几成；0 和 1 都是什么也没有。strength 小于 1 时往回缩 */
  draw(time, [x, y], strength = 1) {
    const { gl, at, canvas, sharp } = this
    const on = time > .12 && time < 1 && strength > .02
    if (on !== this.shown) canvas.style.visibility = on ? 'visible' : 'hidden'
    this.shown = on
    if (!on) return
    canvas.style.opacity = strength
    gl.uniform2f(at.size, canvas.width, canvas.height)
    gl.uniform2f(at.from, x * sharp, y * sharp)
    gl.uniform1f(at.time, time)
    gl.uniform1f(at.cell, 9 * sharp)
    gl.uniform1f(at.soft, .09)
    gl.drawArrays(gl.TRIANGLES, 0, 3)
  }

  destroy() {
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
