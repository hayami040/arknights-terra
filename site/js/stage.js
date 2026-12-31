// 画面：镜头现在在哪、该画哪几层、每层显出几成。页面上的字和热点不归它管。
//
// 推镜头时每一层显出几成只看镜头的高度，不看时间。所以中途改主意、原路退回，画面都是连着的。

import { Flight, frameFor, groundToView, invert, multiply, restingCamera, transformPoint } from './camera.js'
import { Inner, lifted } from './inner.js'
import { hexagon } from './shapes.js'

export const FAR = 'terra'

// 镜头从远景的高度降到近景的高度，按对数算是 1 → 0。近景在哪一段化进来：
const NEAR_APPEARS = 0.60     // 从这里开始看得见
const NEAR_SOLID = 0.24       // 到这里完全盖住远景
// 下面三段按“还差多少倍”算，单位是对数倍数：0.42 约等于一倍半，0 是到了
const NEAR_WHOLE = [0.04, 0.55]     // 近景的边从后一个数开始收，到前一个数整张露出来
const NEAR_INK = [0.01, 0.20]       // 近景的头像、线、标题最后才浮出来
const FAR_INK = [0.05, 0.42]        // 远景的头像和字，镜头一动就让开

const FAR_REACH = 0.62        // 远景的边往外延伸多远（以图高为 1）
const NEAR_REACH = 0.24
const FAR_BEHIND = 0.42       // 近景铺不满窗口时，四周露出的远景压到几成亮
const NEAR_FEATHER = 0.75     // 近景刚化进来时边上软到多深（中心到边算 1）：先看见中间的城，再往四周铺开
const DIMMED = { far: 0.42, near: 0.34 }      // 指着一个人时，别的头像和线剩几成

const FADE_SECONDS = 0.28     // 不推镜头时的淡入淡出
const ARRIVE_SECONDS = 0.35   // 图刚取到时淡进来
const FOCUS_SECONDS = 0.18    // 别人退后、国家发亮
const LONGEST_DIVE = 2.05     // 推进建筑最多几秒
const GLOW_NEUTRAL = 'rgb(93 93 0)'            // 遮罩里头像的深浅，见 paintGlow()
const LONGEST_FRAME = 1 / 24  // 偶尔卡一帧时按这么长算，宁可慢一点，不跳

const clamp01 = v => Math.min(1, Math.max(0, v))
const smooth = (from, to, v) => {
  const t = clamp01((v - from) / (to - from))
  return t * t * (3 - 2 * t)
}
/** 镜头离地砖面多高。推进比地砖面还低的建筑时会到它底下去，按贴着地面算，取对数才不出错 */
const aboveGround = camera => Math.max(1e-3, camera.h)
const approach = (value, goal, step) => (value < goal ? Math.min(goal, value + step) : Math.max(goal, value - step))

export class Stage {
  /**
   * atlas 是 data/atlas.json；onRest(地方) 在镜头停稳时叫。
   * orgs 是 data/orgs.json：能推进去的建筑。onDive(哪一家, 镜头) 在推进、退出的每一帧叫
   */
  constructor({ atlas, orgs = {}, painter, pictures, reducedMotion, onRest, onDive = () => {} }) {
    Object.assign(this, { atlas, painter, pictures, onRest, onDive })
    this.inners = new Map(Object.values(orgs).map(raw => [raw.id, new Inner(raw)]))
    this.diving = null          // 正在推进、停在里面、或正从里面退出来的那一家
    this.next = null            // 从一家直接去另一家：还没从前一家退出来之前，后一家先记在这里，见 handOver()
    this.reducedMotion = reducedMotion
    this.place = null           // 要去的（或已经停在的）地方
    this.moving = false
    this.camera = null
    this.flight = null
    this.shown = new Map()      // 正在画的近景 → { fade }，后加的盖在上面
    // 指着人的时候：在哪个地方、谁不退后（Set 或 null）、别人退后了几成、每个人各保留几成
    this.focus = { place: FAR, names: null, dim: 0, levels: [] }
    this.glow = { canvas: document.createElement('canvas'), now: 0, before: 0, path: null, oldPath: null }
    this.glow.canvas.width = 400
    this.glow.canvas.height = 250
    this.lastTime = 0
    this.frameRequested = false
  }

  /** 一个地方的镜头：国家在 atlas 里，建筑里面的在 inners 里 */
  cameraOf(place) {
    return (this.inners.get(place) ?? this.atlas.places[place]).camera
  }

  /** 画这个地方用的是哪张近景：建筑里面的，用它所在那一国的 */
  outside(place) {
    return this.inners.get(place)?.inside ?? place
  }

  get smoothly() {
    return this.painter.canFly && !this.reducedMotion.matches
  }

  /** 正在去别处，但不推镜头，只淡入淡出 */
  get fading() {
    return this.moving && !this.flight
  }

  // ---------- 窗口 ----------

  resize(width, height) {
    const density = Math.min(2, window.devicePixelRatio || 1)
    if (width === this.width && height === this.height && density === this.density) return
    this.width = width
    this.height = height
    this.density = density
    this.painter.resize(width, height, this.density)
    if (this.place) {
      if (!this.diving || this.pictures.entries.has(`${this.diving.id}/1`)) this.fetchPictures(this.place)
      if (this.flight) this.takeOff()
      else this.camera = this.restAt(this.place)
      this.paint()              // 改大小会清空画布，当场补画，拖窗口时才不闪
    }
    this.wake()
  }

  frame(place) {
    const safe = this.inners.has(place) ? [0, 0, 1, 1] : this.atlas.places[place].safe       // 推到最后是一整面墙，铺满就行
    return frameFor(safe, this.atlas.size, this.width, this.height)
  }

  fillsScreen(place) {
    const { scale, left, top } = this.frame(place)
    const [width, height] = this.atlas.size
    return left <= 0 && top <= 0 && left + width * scale >= this.width - 1 && top + height * scale >= this.height - 1
  }

  restAt(place) {
    return restingCamera(this.cameraOf(place), this.frame(place), this.atlas.size)
  }

  // ---------- 去一个地方 ----------

  /** 直接停在那里，不推镜头（刚打开页面时） */
  jump(place) {
    this.place = place
    this.shown.clear()
    if (place !== FAR) this.shown.set(this.outside(place), { fade: 1 })
    this.diving = this.inners.get(place) ?? null
    this.next = null
    this.camera = this.restAt(place)
    if (!this.diving) this.fetchPictures(place)          // 直接打开建筑时不先下几兆推进图，等建筑开好再趁空备着
    this.moving = false
    this.wake()
    this.onRest(place)
  }

  travel(place) {
    if (place === this.place) return
    this.place = place
    this.moving = true
    this.setFocus(null)
    this.setGlow(null)
    const inner = this.inners.get(place) ?? null
    this.next = inner && this.diving && inner !== this.diving && this.smoothly ? inner : null
    if (!this.next) this.diving = inner ?? this.diving
    this.fetchPictures(place)
    const near = this.outside(place)
    if (this.smoothly) {
      this.takeOff()
    } else {
      this.flight = null
      if (near !== FAR && !this.shown.has(near)) this.shown.set(near, { fade: 0 })
    }
    this.wake()
  }

  /**
   * 从一家直接去另一家（如连着按两次后退）：先从前一家退出来，升到两家都用普通地砖面对齐的高度再换手，
   * 不然前一家那几档近图会在半空中一下子没了。返回换手要升到多高，不用换手是 0
   */
  handOver() {
    if (!this.next) return 0
    const height = Math.max(this.diving.handover, this.next.handover)
    if (this.camera.h < height) return height * 1.04
    this.diving = this.next
    this.next = null
    return 0
  }

  /** 从镜头现在的位置起飞。半路上换目的地也走这里：带上现在的速度，接着飞 */
  takeOff() {
    const handOver = this.handOver()
    const place = this.outside(this.place)
    const alreadyThere = this.shown.has(place)
    // 从一国直接去另一国：先升到两国的近景都化开的高度，再落下去
    const heights = [...this.shown.keys()].filter(other => other !== place)
    if (place !== FAR && !alreadyThere) heights.push(place)
    const peak = place === FAR ? 0 : Math.max(handOver, ...heights.map(other => this.heightAt(other, NEAR_APPEARS + 0.02)))
    // 推进建筑时按离屋顶多高来走，不按离地面多高：放大的快慢才匀
    const lift = Math.min(this.diving?.roof ?? 0, this.next?.roof ?? Infinity)
    const velocity = this.flight?.currentVelocity() ?? null
    if (velocity) velocity.h *= (this.camera.h - this.flight.lifting) / (this.camera.h - lift)
    this.flight = new Flight(lifted(this.camera, lift), lifted(this.restAt(this.place), lift), { peak: peak && peak - lift, velocity })
    this.flight.lifting = lift
    if (this.diving && !peak) this.flight.duration = Math.min(LONGEST_DIVE, this.flight.duration)
    this.waiting = place !== FAR && !alreadyThere ? place : null
  }

  /** 取一个地方的图（指到一国时先悄悄取，也走这里），顺手放掉很久没看的 */
  fetchPictures(place) {
    const near = this.outside(place)
    this.pictures.want(near, this.neededWidth(near))
    if (near !== FAR) this.pictures.want(FAR, this.neededWidth(FAR))      // 直接打开某一国时，远景也得备着
    const inner = this.inners.get(place)
    const active = [...new Set([inner, this.diving, this.inners.get(this.expected)].filter(Boolean))]
    const levels = this.smoothly ? active.flatMap(({ levels }) => levels) : []
    const nearDepths = this.smoothly ? active.filter(d => d.nearDepth).map(d => `${d.id}/0`) : []
    // 推进去的那几档只在会推镜头时才取；第一档正常优先级，其余放低，免得把建筑脚本和主图堵在队尾
    if (inner && this.smoothly) {
      if (inner.nearDepth) this.pictures.wantDepth(`${inner.id}/0`, inner.nearDepth.file)
      inner.levels.forEach((level, i) => this.pictures.want(level.id, this.neededWidth(near), level.file, level.depth?.file ?? null, i === 0 ? 'auto' : 'low'))
    }
    this.pictures.tidy(new Set([FAR, this.outside(this.place ?? near), near, ...this.shown.keys(), ...levels.map(level => level.id), ...nearDepths]))
  }

  /** 推进这座建筑要的几档图齐了没有。不推镜头时不需要；取不到的也算，不把人关在外面 */
  stocked(place) {
    if (!this.smoothly) return true
    const { id, levels, nearDepth } = this.inners.get(place)
    return [...levels.map(level => level.id), ...(nearDepth ? [`${id}/0`] : [])].every(key => {
      const entry = this.pictures.entries.get(key)
      return entry && (!entry.loading || entry.failed)
    })
  }

  /** 要多宽的图才够清楚。远景在推镜头时会先放大一段，多备半倍 */
  neededWidth(place) {
    return this.atlas.size[0] * this.frame(place).scale * this.density * (place === FAR ? 1.5 : 1)
  }

  // ---------- 镜头高度和各层的关系 ----------

  /** 镜头离这一国的近景还有多远：0 是到了，1 是远景的高度 */
  remoteness(place) {
    const { h: near } = this.atlas.places[place].camera
    const { h: far } = this.atlas.places[FAR].camera
    return Math.log(aboveGround(this.camera) / near) / Math.log(far / near)
  }

  heightAt(place, remoteness) {
    const { h: near } = this.atlas.places[place].camera
    const { h: far } = this.atlas.places[FAR].camera
    return near * (far / near) ** remoteness
  }

  /**
   * 这一国的近景是不是盖着远景。盖着的时候点画面，点的是近景里的东西，不该去找底下的国家。
   * 推镜头时看高度；淡入淡出时两张图各占一份，近景过半就算。近景的图还没到时不算
   */
  covers(place) {
    if (place === FAR || !this.shown.has(place)) return false
    const arrived = this.pictures.entries.get(place)?.appeared.final ?? 0
    if (this.fading) return this.shown.get(place).fade * arrived > 0.5
    return arrived === 1 && this.remoteness(place) <= NEAR_SOLID
  }

  /** 正在去（或已经停在）的近景已经盖住远景了 */
  get nearCovers() {
    return this.covers(this.place)
  }

  /** 正在离开一个近景（回远景或去另一国），它还盖着远景 */
  get leavingCovers() {
    return this.moving && [...this.shown.keys()].some(place => place !== this.place && this.covers(place))
  }

  // ---------- 谁亮着 ----------

  /** 只让这几个人（和标题、地名）保持原样，别的退后；null 是都恢复 */
  setFocus(names) {
    if (names && this.focus.place !== this.place) this.focus = { place: this.place, names: null, dim: 0, levels: [] }
    this.focus.names = names
    this.wake()
  }

  /** 让一国亮一点，别处暗一点；path 是图上像素的 Path2D，null 是都恢复 */
  setGlow(path) {
    const { glow } = this
    if (path === glow.path) return
    if (glow.path && glow.now > glow.before) Object.assign(glow, { oldPath: glow.path, before: glow.now })
    Object.assign(glow, { path, now: 0 })
    this.paintGlow()
    this.wake()
  }

  paintGlow() {
    const { canvas, path, oldPath } = this.glow
    const context = canvas.getContext('2d')
    context.setTransform(1, 0, 0, 1, 0, 0)
    context.globalCompositeOperation = 'source-over'
    context.fillStyle = '#000'
    context.fillRect(0, 0, canvas.width, canvas.height)
    context.globalCompositeOperation = 'lighter'
    context.scale(canvas.width / this.atlas.size[0], canvas.height / this.atlas.size[1])
    for (const [shape, colour] of [[path, '#f00'], [oldPath, '#0f0']]) {
      if (!shape) continue
      context.fillStyle = context.shadowColor = colour
      context.shadowBlur = 7      // 边上软一点，像光落下来，不像一块色块
      context.fill(shape)
    }
    // 头像不跟着变：这个深浅正好让“亮一点”和“暗一点”抵消，脸不会被照白
    context.globalCompositeOperation = 'source-over'
    context.shadowBlur = 0
    context.fillStyle = GLOW_NEUTRAL
    for (const { head } of this.atlas.places[FAR].people) context.fill(new Path2D(hexagon(head)))
    this.painter.setGlow(canvas)
  }

  // ---------- 每一帧 ----------

  wake() {
    if (this.frameRequested) return
    this.frameRequested = true
    requestAnimationFrame(time => this.tick(time))
  }

  tick(time) {
    this.frameRequested = false
    const seconds = this.lastTime ? Math.min(LONGEST_FRAME, (time - this.lastTime) / 1000) : 1 / 60
    const busy = this.advance(seconds)
    this.paint()
    this.lastTime = busy ? time : 0
    if (busy) this.wake()
  }

  /** 各种进度往前走一步。返回还有没有没走完的 */
  advance(seconds) {
    const arrived = this.flight ? this.advanceFlight(seconds) : this.advanceFade(seconds)
    const settling = [this.advanceAppearing(seconds), this.advanceFocus(seconds), this.advanceGlow(seconds)].some(Boolean)
    if (this.diving) this.onDive(this.diving, this.camera)
    if (this.moving && arrived) {
      this.moving = false
      if (!this.inners.has(this.place)) this.diving = null
      this.onRest(this.place)
    }
    return this.moving || settling
  }

  advanceFlight(seconds) {
    const { flight } = this
    const target = this.outside(this.place)
    flight.advance(seconds)
    this.camera = lifted(flight.camera(), -flight.lifting)
    this.handOver()
    for (const place of this.shown.keys()) {
      if (place !== target && this.remoteness(place) >= NEAR_APPEARS) this.shown.delete(place)
    }
    // 目的地的近景从看不见的高度开始接手，不会突然冒出来
    if (this.waiting && this.remoteness(this.waiting) >= NEAR_APPEARS) {
      this.shown.set(this.waiting, { fade: 1 })
      this.waiting = null
    }
    if (!flight.done) return false
    this.flight = null
    if (this.next) [this.diving, this.next] = [this.next, null]
    if (this.waiting) this.shown.set(this.waiting, { fade: 1 })
    this.waiting = null
    for (const place of this.shown.keys()) if (place !== target) this.shown.delete(place)
    this.camera = this.restAt(this.place)
    return true
  }

  advanceFade(seconds) {
    if (!this.moving) return true
    const step = seconds / FADE_SECONDS
    let done = true
    for (const [place, state] of this.shown) {
      const goal = place === this.outside(this.place) ? 1 : 0
      // 图还没取到就先不淡入，免得淡出一片空
      if (goal === 0 || this.ready(place)) state.fade = approach(state.fade, goal, step)
      if (state.fade !== goal) done = false
      else if (goal === 0) this.shown.delete(place)
    }
    if (done) this.camera = this.restAt(this.place)
    return done
  }

  /** 图到了，或者确定取不到了（那也得让人进得去、退得出） */
  ready(place) {
    const entry = this.pictures.entries.get(place)
    return Boolean(entry?.final || entry?.failed)
  }

  /** 刚取到的图淡进来 */
  advanceAppearing(seconds) {
    let busy = false
    for (const entry of this.pictures.entries.values()) {
      for (const kind of ['final', 'base']) {
        if (!entry[kind] || entry.appeared[kind] === 1) continue
        entry.appeared[kind] = approach(entry.appeared[kind], 1, seconds / ARRIVE_SECONDS)
        busy = true
      }
    }
    return busy
  }

  advanceFocus(seconds) {
    const { focus } = this
    const { people } = this.atlas.places[focus.place]
    const step = seconds / FOCUS_SECONDS
    const goal = focus.names ? 1 : 0
    if (!focus.levels.length) focus.levels = people.map(() => 1)
    let busy = focus.dim !== goal
    focus.dim = approach(focus.dim, goal, step)
    focus.levels = focus.levels.map((level, i) => {
      const wanted = !focus.names || focus.names.has(people[i].name) ? 1 : 0
      if (level !== wanted) busy = true
      return approach(level, wanted, step)
    })
    return busy
  }

  advanceGlow(seconds) {
    const { glow } = this
    const step = seconds / FOCUS_SECONDS
    glow.now = approach(glow.now, glow.path ? 1 : 0, step)
    glow.before = approach(glow.before, 0, step)
    return glow.now !== (glow.path ? 1 : 0) || glow.before > 0
  }

  // ---------- 画 ----------

  paint() {
    if (!this.camera) return
    const layers = (this.fading ? this.layersByFade() : this.layersByCamera()).filter(Boolean)
    if (layers.length) this.painter.paint(layers)
  }

  /** 推镜头和停稳时：所有的层共用一个镜头，叠在同一块地上 */
  layersByCamera() {
    const { camera, diving } = this
    const zoomed = Math.log(this.atlas.places[FAR].camera.h / aboveGround(camera))
    const lift = diving?.planeLift(camera) ?? 0
    const dissolved = diving?.dissolved(camera) ?? 0
    const melt = dissolved > 0 ? [...diving.colour, dissolved] : undefined
    // 近景越近，它背后的远景压得越暗；近景的图还没取到时不压，免得只剩一片黑
    const covered = [...this.shown.keys()].map(place =>
      (1 - smooth(0, NEAR_SOLID, this.remoteness(place))) * (this.pictures.entries.get(place)?.appeared.final ?? 0))
    // 镜头到了地砖面底下，远景那一层算不出来，也早就被盖住了
    const layers = camera.h <= 1e-3 ? [] : [this.layer(FAR, camera, {
      ink: 1 - smooth(...FAR_INK, zoomed),
      light: 1 - (1 - FAR_BEHIND) * Math.max(0, ...covered),
    })]
    for (const place of this.shown.keys()) {
      const stillToZoom = Math.log(aboveGround(camera) / this.atlas.places[place].camera.h)
      const nearDepth = diving?.inside === place && diving.nearDepth
        ? { texture: this.pictures.entries.get(`${diving.id}/0`)?.depth, range: diving.nearDepth.range, groundZ: diving.groundZ, patch: true }      // 它底下只有压暗的远景，空着会闪黑
        : null
      layers.push(this.layer(place, camera, {
        alpha: 1 - smooth(NEAR_SOLID, NEAR_APPEARS, this.remoteness(place)),
        ink: 1 - smooth(...NEAR_INK, diving?.inside === place ? Math.abs(stillToZoom) : stillToZoom),
        feather: NEAR_FEATHER * smooth(...NEAR_WHOLE, stillToZoom),
        lift: diving?.inside === place ? lift : 0,
        depth: nearDepth,
        melt,
        meltDark: diving?.dark,
      }))
      // 再往建筑跟前推：一档比一档近的图，接着叠上去
      if (diving?.inside === place) {
        for (const { level, alpha, feather } of diving.stages(camera, this.atlas.places[place].camera)) {
          if (feather === 0 && alpha === 1 && this.pictures.entries.get(level.id)?.appeared.final === 1) layers.length = 0      // 这一档已经铺满窗口，底下的不用画了
          const levelDepth = level.depth
            ? { texture: this.pictures.entries.get(level.id)?.depth, range: level.depth.range, groundZ: diving.groundZ }
            : null
          layers.push(this.layer(level.id, camera, { own: level.camera, alpha, feather, lift, depth: levelDepth, melt, meltDark: diving.dark, reach: .01 }))
        }
      }
    }
    return layers
  }

  /** 淡入淡出时：每个地方都按自己停稳的样子摆着，只变深浅 */
  layersByFade() {
    const layers = [this.layer(FAR, this.restAt(FAR))]
    for (const [place, { fade }] of this.shown) {
      const camera = this.restAt(place)
      // 近景铺不满窗口时，四周垫上同一个镜头里的远景地面
      if (!this.fillsScreen(place)) layers.push(this.layer(FAR, camera, { ink: 0, alpha: fade, light: FAR_BEHIND }))
      layers.push(this.layer(place, camera, { alpha: fade }))
    }
    return layers
  }

  layer(place, camera, { alpha = 1, light = 1, ink = 1, feather = 0, own = this.atlas.places[place].camera, lift = 0, depth = null, melt, meltDark, reach } = {}) {
    const picture = this.pictures.entries.get(place)
    if (!picture?.final || alpha <= 0) return null
    const [width, height] = this.atlas.size
    const toAt = atLift => multiply(groundToView({ ...lifted(own, atLift), cx: width / 2, cy: height / 2 }), invert(groundToView(lifted(camera, atLift))))
    const baseReady = picture.appeared.base
    const dim = place === this.focus.place ? this.focus.dim : 0
    const upright = Math.abs(camera.h / own.h - 1) < 1e-6
    let depthSpec = null
    if (depth?.texture && Math.abs(camera.h / own.h - 1) >= 1e-4) {
      const [zMin, zMax] = depth.range
      const hCam = camera.h + depth.groundZ
      const zHi = Math.min(zMax, hCam - Math.max(.25, (hCam - zMin) * .04))
      if (zHi > zMin + .1) {
        const scaleMat = (m, s) => m.map(v => v * s)
        depthSpec = {
          texture: depth.texture,
          toPictureHi: scaleMat(toAt(zHi - depth.groundZ), hCam - zHi),
          toPictureLo: scaleMat(toAt(zMin - depth.groundZ), hCam - zMin),
          topNorm: (zHi - zMin) / (zMax - zMin),
          patch: depth.patch,
        }
      }
    }
    return {
      picture,
      toPicture: toAt(lift),
      depth: depthSpec,
      upright,
      alpha: alpha * picture.appeared.final,
      light,
      ink: 1 - (1 - ink) * baseReady,             // 底图还没到，只能先画成品
      dim: 1 - (1 - DIMMED[place === FAR ? 'far' : 'near']) * dim * baseReady,
      keep: dim ? this.keptBoxes(this.atlas.places[place]) : [],
      even: place === FAR,                        // 远景人挨着国名：别让国名旁边的头像沾光
      glow: place === FAR ? [this.glow.now, this.glow.before] : undefined,
      reach: reach ?? (place === FAR ? FAR_REACH : NEAR_REACH),
      feather,
      melt,
      meltDark,
    }
  }

  /** 指着人时不退后的框，各保留几成。level 是 0 的也要给：远景靠它知道哪些头像该退匀 */
  keptBoxes({ texts, people }) {
    return [
      ...texts.map(box => ({ box, level: 1 })),
      ...people.map(({ head, label }, i) => ({
        box: [Math.min(head[0], label[0]), head[1], Math.max(head[2], label[2]), label[3]],
        level: this.focus.levels[i],
      })),
    ]
  }

  // ---------- 屏幕和远景之间换算 ----------

  /** 屏幕上一点对着远景图的哪个像素：半路上点一下，靠它知道点的是哪一国。淡入淡出时远景一直按停稳的样子摆着 */
  screenToFar(x, y) {
    const [width, height] = this.atlas.size
    const own = groundToView({ ...this.atlas.places[FAR].camera, cx: width / 2, cy: height / 2 })
    const camera = this.fading ? this.restAt(FAR) : this.camera
    return transformPoint(multiply(own, invert(groundToView(camera))), x, y)
  }
}
