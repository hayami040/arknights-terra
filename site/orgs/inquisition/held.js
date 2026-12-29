// 提到跟前的那盏灯：灯身和火照出来的光是两张渲好的图，火苗是显卡现画的，会跳，被外面的铁丝挡住。图怎么来的见 art/orgs/inquisition/things.py。
import { program, textureFrom } from './hall.js'

const VERTEX = `#version 300 es
in vec2 at; out vec2 u; void main() { u = at; gl_Position = vec4(at.x * 2. - 1., 1. - at.y * 2., 0., 1.); }`
const FRAGMENT = `#version 300 es
precision highp float; in vec2 u; out vec4 colour; uniform sampler2D body, fire, noise; uniform float heat, time;
vec3 lin(vec3 c) { return pow(c, vec3(2.2)); }
void main() {
  vec4 b = texture(body, u), f = texture(fire, u);
  // 火苗：根在灯芯上，舌头往上收尖，越往上被气流推得越歪
  vec2 p = vec2((u.x - .5) * .62, 1.1017 - u.y * 1.1625 - .216); float tall = .150 * (.55 + .45 * heat) * (1. + .10 * sin(time * 3.1) + .06 * sin(time * 7.7)), t = p.y / tall;
  float up = clamp(t, 0., 1.2), push = (texture(noise, vec2(.13, up * .16 - time * .21)).r - .5) * .075 * up + sin(time * 1.7) * .006 * up * up;
  float x = p.x - push, wide = .067 * sqrt(up + .03) * pow(max(0., 1. - up), .72) * (.86 + .5 * (texture(noise, vec2(x * 1.1 + .4, up * .24 - time * .33)).g - .1));
  float side = abs(x) / max(wide, 1e-4), in_ = step(-.004, p.y) * step(t, 1.);
  float skin = smoothstep(1.12, .62, side) * in_, core = smoothstep(.78, .05, side) * smoothstep(1., .30, t) * in_;
  float halo = exp(-length(vec2(p.x, (p.y - tall * .42) * .72)) / .046);
  vec3 tongue = skin * mix(vec3(.62, .30, .86), vec3(1.25, .74, .80), smoothstep(.02, .34, t)) * 1.25 + core * vec3(2.3, 1.95, 1.70) + halo * vec3(1., .62, .80) * .55;
  float soft = 1. - .10 * (texture(noise, u * vec2(.5, .9)).b - .5);          // 隔着一层不匀的玻璃看
  vec3 l = lin(b.rgb) * b.a + lin(f.rgb) * heat * (1. + .5 * exp(-abs(p.y - .05) * 8.)) + tongue * f.a * heat * soft;
  l = 1. - exp(-l * 1.35);
  float a = clamp(max(b.a, max(l.r, max(l.g, l.b)) * 1.4), 0., 1.);
  colour = vec4(pow(l / max(a, 1e-3), vec3(1. / 2.2)) * a, a);
}`

export class Held {
  /** 没有显卡画布就返回 null，用渲好的一整张。ready 在图取到以后叫 */
  static create(canvas, ready) {
    const gl = canvas.getContext('webgl2', { alpha: true, antialias: false, premultipliedAlpha: true })
    return gl ? new Held(canvas, gl, ready) : null
  }

  constructor(canvas, gl, ready) {
    Object.assign(this, { canvas, gl, textures: null })
    this.program = program(gl, VERTEX, FRAGMENT)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW)
    const at = gl.getAttribLocation(this.program.made, 'at')
    gl.enableVertexAttribArray(at)
    gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0)
    const from = name => new URL(`img/${name}.webp`, import.meta.url)
    Promise.all([textureFrom(gl, from('lamp-body'), { format: gl.RGBA }), textureFrom(gl, from('lamp-fire'), { format: gl.RGBA }), textureFrom(gl, from('noise'), { wrap: true })]).then(textures => {
      if (this.gone) return
      this.textures = textures
      ready()
    })
  }

  resize(tall, density) {
    this.canvas.width = Math.round(tall * 560 / 1050 * density)
    this.canvas.height = Math.round(tall * density)
  }

  /** heat 火这时比平常旺多少；time 走到第几秒 */
  draw(heat, time) {
    if (!this.textures) return
    const { gl, program: { made, at } } = this
    gl.viewport(0, 0, this.canvas.width, this.canvas.height)
    gl.useProgram(made)
    this.textures.forEach((texture, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, texture); gl.uniform1i(at[['body', 'fire', 'noise'][i]], i) })
    gl.uniform1f(at.heat, heat)
    gl.uniform1f(at.time, time)
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
  }

  destroy() {
    this.gone = true
    this.gl.getExtension('WEBGL_lose_context')?.loseContext()
  }
}
