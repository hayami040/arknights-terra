// 广场：一张没有火的底，加上几层“照出来的光”。每层只改强弱，在显卡上相加，叠多少层都不会发灰。
// 火是一段首尾相接的视频（流体模拟渲出来的，黑底），叠在最上面；骨架四个区的光跟着视频里的每一帧亮暗，火往哪边窜，哪边的钢就亮。
import { BURNING } from './burning.js'
import { FLAME, PLATE } from './spots.js'

const at = file => new URL(`img/${file}`, import.meta.url).href
const SHARP = 2                         // 画布最多按两倍屏画
const VERTEX = 'attribute vec2 p;varying vec2 at;uniform vec2 size;void main(){at=vec2(p.x*.5+.5,.5-p.y*.5)*size;gl_Position=vec4(p,0.,1.);}'
const FRAGMENT = `precision highp float;varying vec2 at;
uniform vec3 view;uniform vec4 plate,flame;uniform sampler2D base,fire,zones,film,mine,theirs;uniform vec4 heat;
uniform float night,glow,burn,reach,mineOn,theirsOn,mineIn,theirsIn;uniform vec3 mineAt,theirsAt,mineHue,theirsHue;
vec2 inside(vec2 c,vec4 b){return (c-b.xy)/(b.zw-b.xy);}
float within(vec2 u){vec2 d=min(u,1.-u);return step(0.,min(d.x,d.y));}
vec3 lamp(sampler2D t,vec2 u,vec2 c,vec3 spot,vec3 hue,float ready){float r=length((c-spot.xy)*vec2(1.,1.5))/spot.z;return mix(hue*.34*exp(-r*r*2.2),texture2D(t,u).rgb*within(u),ready);}
void main(){vec2 c=(at-view.xy)/view.z,u=inside(c,plate),f=inside(c,flame);vec3 ink=vec3(.0667,.0824,.0824);
vec3 ground=mix(ink,texture2D(base,u).rgb,within(u));vec3 k=mix(ink,ground,night);
float far=length((c-vec2(745.,350.))*vec2(1.,1.2));float lit=1.-smoothstep(reach-150.,reach+60.,far);
vec3 z=texture2D(zones,u).rgb;float beat=dot(vec4(z,max(0.,1.-z.r-z.g-z.b)),heat);
k+=texture2D(fire,u).rgb*within(u)*glow*beat*lit;
k+=lamp(mine,u,c,mineAt,mineHue,mineIn)*mineOn+lamp(theirs,u,c,theirsAt,theirsHue,theirsIn)*theirsOn;
k=1.-(1.-min(k,1.))*(1.-min(texture2D(film,f).rgb*within(f)*burn*lit,1.));
gl_FragColor=vec4(k,1.);}`
const HUE = { pool: [.55, .45, .92], tara: [.95, .7, .34] }

const load = url => new Promise((done, fail) => {
  const image = new Image()
  image.onload = () => (image.decode?.() ?? Promise.resolve()).then(() => done(image), () => done(image))
  image.onerror = fail
  image.src = url
})

export class Scene {
  /** canvas 显卡画布；plain 没有显卡时用的静止图；changed 图到了叫一声，请外面重画 */
  constructor(canvas, plain, changed) {
    Object.assign(this, { canvas, plain, changed, lights: new Map(), dead: false, folder: 'p' })
    // 现在有多亮。night 广场本身，glow 骨架的火照出来的，burn 火苗，reach 光走到多远
    this.now = { night: 1, glow: 0, burn: 0, reach: 0, mine: null, mineOn: 0, theirs: null, theirsOn: 0 }
    this.view = [0, 0, 1]
    const gl = this.gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' })
    if (!gl) return this.withoutCard()
    const program = this.program = gl.createProgram()
    for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const shader = gl.createShader(type)
      gl.shaderSource(shader, source)
      gl.compileShader(shader)
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader))
      gl.attachShader(program, shader)
    }
    gl.linkProgram(program)
    gl.useProgram(program)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0)
    gl.bindAttribLocation(program, 0, 'p')
    gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0)
    this.at = new Proxy({}, { get: (kept, name) => kept[name] ??= gl.getUniformLocation(program, name) })
    ;['base', 'fire', 'zones', 'film', 'mine', 'theirs'].forEach((name, i) => gl.uniform1i(this.at[name], i))
    gl.uniform4fv(this.at.plate, PLATE)
    gl.uniform4fv(this.at.flame, FLAME)
    this.empty = this.texture(null)
    this.pictures = { base: this.empty, fire: this.empty, zones: this.empty, film: this.empty }
    const want = (file, put) => load(at(file)).then(image => {
      if (this.dead) return
      put(this.texture(image))
      this.changed()
    }, () => {})
    want('base.webp', t => { this.pictures.base = t })
    want('fire.webp', t => { this.pictures.fire = t })
    want('zones.webp', t => { this.pictures.zones = t })
    want('flame.webp', t => { if (!this.rolling) this.pictures.film = t })          // 视频没到、放不了、系统要求少动时，用这一格静止的火
    this.film = Object.assign(document.createElement('video'), { muted: true, loop: true, playsInline: true, preload: 'auto', src: at('flame.mp4') })
    this.seen = () => this.roll(this.calm)
    document.addEventListener('visibilitychange', this.seen)
    canvas.addEventListener('webglcontextlost', event => { event.preventDefault(); if (!this.dead) this.withoutCard() })
  }

  /** 没有显卡画布：一张画好的静止图，亮暗只用透明度 */
  withoutCard() {
    this.gl = null
    this.film?.pause()
    this.canvas.hidden = true
    this.plain.hidden = false
    this.plain.replaceChildren(...['base', 'still'].map(name => Object.assign(new Image(), { src: at(`${name}.webp`), alt: '', className: name })))
  }

  texture(image) {
    const { gl } = this
    const texture = gl.createTexture()
    gl.activeTexture(gl.TEXTURE7)
    gl.bindTexture(gl.TEXTURE_2D, texture)
    if (image) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image)
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3))
    for (const [key, value] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, key, value)
    return texture
  }

  /** 火烧着才放，灭了、切到别的标签页就停。calm：系统要求少动，一直用那一格静止的 */
  roll(calm) {
    const { film, now } = this
    this.calm = calm
    if (!film || !this.gl) return
    if (calm || now.burn < .01 || document.hidden) { if (!film.paused) film.pause() }
    else if (film.paused && !this.asking) {
      this.asking = true
      film.play().catch(() => {}).finally(() => { this.asking = false })
    }
  }

  /** 视频走到新的一帧，就把它搬到显卡上。返回四个区现在各有多旺 */
  frame() {
    const { gl, film } = this
    if (film.readyState >= 2 && !film.paused && film.currentTime !== this.shown) {
      gl.activeTexture(gl.TEXTURE7)
      if (!this.rolling) {
        this.rolling = this.texture(null)
        this.pictures.film = this.rolling
      }
      gl.bindTexture(gl.TEXTURE_2D, this.rolling)
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, film)
      this.shown = film.currentTime
    }
    const { fps, frames, heat, still } = BURNING
    if (!this.rolling) return heat[still]
    const at = this.shown * fps
    const [i, part] = [Math.floor(at) % frames, at % 1]
    return heat[i].map((value, zone) => value + (heat[(i + 1) % frames][zone] - value) * part)
  }

  /** 某个人的火照出来的光。ready 是图到了几成：没到时先用一团圆光顶着 */
  light(name) {
    const key = `${this.folder}/${name}`
    let light = this.lights.get(key)
    if (!light) {
      light = { texture: this.empty, ready: 0, since: 0 }
      this.lights.set(key, light)
      light.done = load(at(`${this.folder}/${encodeURIComponent(name)}.webp`)).then(image => {
        if (this.dead || !this.gl) return
        Object.assign(light, { texture: this.texture(image), since: performance.now() })
        this.changed()
      }, () => {})
    }
    return light
  }

  /** 趁空把这一套里每个人的都取来 */
  async prepare(names) {
    if (!this.gl) return
    const { folder } = this
    for (const name of names) {
      if (this.dead || folder !== this.folder) return
      await this.light(name).done
    }
  }

  resize(width, height, sharp, view, tall) {
    this.view = view
    this.size = [width, height]
    this.folder = tall ? 'pt' : 'p'
    const [left, top, right, bottom] = PLATE
    for (const image of this.plain.children) Object.assign(image.style, { left: `${view[0] + left * view[2]}px`, top: `${view[1] + top * view[2]}px`, width: `${(right - left) * view[2]}px`, height: `${(bottom - top) * view[2]}px` })
    if (!this.gl) return
    const ratio = Math.min(sharp, SHARP)
    Object.assign(this.canvas, { width: Math.round(width * ratio), height: Math.round(height * ratio) })
    this.gl.viewport(0, 0, this.canvas.width, this.canvas.height)
  }

  /** 画一遍。time 秒，人脚下的小火怎么晃；返回还有没有刚到的图正在淡进来 */
  draw(time) {
    const { now, gl } = this
    if (!gl) {
      const [base, still] = this.plain.children
      base.style.opacity = now.night
      still.style.opacity = Math.max(0, now.glow)
      return false
    }
    if (!this.size) return false
    const { at: u, pictures } = this
    let fading = false
    const bind = (slot, texture) => { gl.activeTexture(gl.TEXTURE0 + slot); gl.bindTexture(gl.TEXTURE_2D, texture) }
    const flicker = 1 + .035 * Math.sin(time * 5.1) + .025 * Math.sin(time * 8.7 + 1.3)          // 每个人脚下那一小团火
    gl.uniform2fv(u.size, this.size)
    gl.uniform3fv(u.view, this.view)
    gl.uniform1f(u.night, now.night)
    gl.uniform1f(u.glow, now.glow)
    gl.uniform4fv(u.heat, this.frame())
    gl.uniform1f(u.burn, now.burn)
    gl.uniform1f(u.reach, now.reach)
    bind(0, pictures.base)
    bind(1, pictures.fire)
    bind(2, pictures.zones)
    bind(3, pictures.film)
    ;['mine', 'theirs'].forEach((side, i) => {
      const who = now[side]
      const on = now[`${side}On`]
      const light = who && on ? this.light(who.name) : null
      let ready = 0
      if (light?.since) {
        ready = Math.min(1, (performance.now() - light.since) / 200)
        fading ||= ready < 1
      }
      bind(4 + i, light?.texture ?? this.empty)
      gl.uniform1f(u[`${side}On`], light ? on * flicker : 0)
      gl.uniform1f(u[`${side}In`], ready)
      gl.uniform3fv(u[`${side}At`], who ? [...who.spot, 300] : [0, 0, 1])
      gl.uniform3fv(u[`${side}Hue`], HUE[who?.section] ?? HUE.pool)
    })
    gl.drawArrays(gl.TRIANGLES, 0, 3)
    return fading
  }

  destroy() {
    this.dead = true
    document.removeEventListener('visibilitychange', this.seen)
    if (this.film) { this.film.pause(); this.film.removeAttribute('src'); this.film.load() }
    this.gl?.getExtension('WEBGL_lose_context')?.loseContext()
    this.gl = null
  }
}
