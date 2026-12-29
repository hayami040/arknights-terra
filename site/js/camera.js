// 镜头的算法：地图上的一点在画面哪里，以及镜头怎么从一处飞到另一处。只有数学，不碰页面。
//
// 远景和二十国近景是同一片地形、同一个俯角、同一个朝向拍的，只是镜头站的位置和视角不同。
// 所以把“版图地砖那一层”当成一张平面，两张图之间就只差一次平面透视变换：
//   图上像素 →（倒推）地图坐标 →（现在的镜头）屏幕像素
// 飞的时候每一帧都这样算，两张图的海岸、河、国界始终叠在一起。
//
// 一个镜头是 { x, y, h, f, cx, cy }：
//   x, y   画面中心对着地图哪一点（官方概略图的坐标，y 向南）；镜头自己站在它的南边
//   h      离地砖面多高
//   f      焦距，单位是像素
//   cx, cy 画面中心落在哪个像素

export let sinPitch = 0
export let cosPitch = 1

export function setPitch(degrees) {
  sinPitch = Math.sin(degrees * Math.PI / 180)
  cosPitch = Math.cos(degrees * Math.PI / 180)
}

// ---------- 三乘三矩阵，按行存成九个数 ----------

export function multiply(a, b) {
  const out = new Array(9)
  for (let row = 0; row < 3; row += 1) {
    for (let column = 0; column < 3; column += 1) {
      out[row * 3 + column] = a[row * 3] * b[column] + a[row * 3 + 1] * b[column + 3] + a[row * 3 + 2] * b[column + 6]
    }
  }
  return out
}

export function invert(m) {
  const [a, b, c, d, e, f, g, h, i] = m
  const A = e * i - f * h
  const B = f * g - d * i
  const C = d * h - e * g
  const det = a * A + b * B + c * C
  return [A, c * h - b * i, b * f - c * e, B, a * i - c * g, c * d - a * f, C, b * g - a * h, a * e - b * d].map(v => v / det)
}

/** 落在镜头背后的点没有对应的位置，返回 null */
export function transformPoint(m, x, y) {
  const w = m[6] * x + m[7] * y + m[8]
  if (w <= 0) return null
  return [(m[0] * x + m[1] * y + m[2]) / w, (m[3] * x + m[4] * y + m[5]) / w]
}

/** 地图坐标 → 这个镜头的画面像素 */
export function groundToView({ x, y, h, f, cx, cy }) {
  const depth = [0, -cosPitch, cosPitch * y + h / sinPitch]
  const across = [f, 0, -f * x]
  const down = [0, f * sinPitch, -f * sinPitch * y]
  return [
    ...across.map((v, i) => v + cx * depth[i]),
    ...down.map((v, i) => v + cy * depth[i]),
    ...depth,
  ]
}

// ---------- 停稳时图怎么摆 ----------

/**
 * 图在窗口里怎么放：尽量铺满；铺满会裁掉头像、国名、标题时就缩小一点，留出的边由画面自己往外延伸（见 painter.js）。
 * safe 是必须看得见的范围，图上像素。
 */
export function frameFor(safe, [pictureWidth, pictureHeight], viewWidth, viewHeight) {
  const [left, top, right, bottom] = safe
  const cover = Math.max(viewWidth / pictureWidth, viewHeight / pictureHeight)
  const whole = Math.min(viewWidth / (right - left), viewHeight / (bottom - top))
  const scale = Math.min(cover, whole)
  return {
    scale,
    left: placeAlong(viewWidth, pictureWidth * scale, left * scale, right * scale),
    top: placeAlong(viewHeight, pictureHeight * scale, top * scale, bottom * scale),
  }
}

/** 一个方向上的偏移：先居中，再挪到 safe 的两头都在窗口里；图比窗口大时不让边露出来 */
function placeAlong(view, picture, safeStart, safeEnd) {
  const centred = (view - picture) / 2
  if (picture <= view) return centred
  const least = Math.max(-safeStart, view - picture)
  const most = Math.min(0, view - safeEnd)
  return Math.min(most, Math.max(least, centred))
}

/** 停稳在一处时的镜头：和那张图自己的镜头是同一个位置，只是按摆法缩放、平移 */
export function restingCamera(own, frame, [pictureWidth, pictureHeight]) {
  return {
    x: own.x,
    y: own.y,
    h: own.h,
    f: own.f * frame.scale,
    cx: frame.left + pictureWidth / 2 * frame.scale,
    cy: frame.top + pictureHeight / 2 * frame.scale,
  }
}

// ---------- 飞 ----------

const PATH_STEPS = 96
const MOMENTUM = 9            // 被打断时，原来的速度多快散掉（每秒）

const lerp = (a, b, t) => a + (b - a) * t
const easeInOut = t => {
  const u = t ** 0.86         // 起步比收尾快一点：像推镜头，不像电梯
  return u * u * u * (u * (6 * u - 15) + 10)
}

/**
 * 从镜头 from 飞到 to。
 * 高度按对数走（每一刻放大的倍数差不多），平移的快慢和当时的高度成正比。两条合起来，
 * 直接推进时镜头在空中走的正好是一条直线，画面上有一个不动的点，近景就从它该在的地方长大。
 *
 * peak：半路至少要升到多高（从一国直接去另一国时要先退回到看得见泰拉的高度）；不用升就给 0。
 * velocity：出发那一刻镜头正在怎么动。中途改主意时把当时的速度带上，方向是慢慢扭过来的，不会顿一下。
 */
export class Flight {
  constructor(from, to, { peak = 0, velocity = null } = {}) {
    this.from = from
    this.to = to
    this.velocity = velocity
    this.elapsed = 0

    const start = Math.log(from.h)
    const end = Math.log(to.h)
    const top = Math.log(Math.max(peak, 1e-6))
    this.lift = top > Math.max(start, end) ? top - (start + end) / 2 : 0
    this.logHeight = s => lerp(start, end, s) + this.lift * 4 * s * (1 - s)

    // 平移走到几成：把高度一路加起来，再除以总和
    this.pan = [0]
    for (let i = 1; i <= PATH_STEPS; i += 1) {
      this.pan.push(this.pan[i - 1] + Math.exp(this.logHeight((i - 0.5) / PATH_STEPS)))
    }
    const total = this.pan[PATH_STEPS]
    this.pan = this.pan.map(v => v / total)

    const climb = this.lift ? Math.abs(top - start) + Math.abs(top - end) : Math.abs(end - start)
    const slide = Math.hypot(to.x - from.x, to.y - from.y) / Math.exp(this.lift ? top : Math.max(start, end))
    this.duration = Math.min(2.3, 0.75 + 0.36 * climb + 0.35 * slide)
  }

  get done() {
    return this.elapsed >= this.duration
  }

  advance(seconds) {
    this.elapsed = Math.min(this.duration, this.elapsed + seconds)
  }

  camera(elapsed = this.elapsed) {
    const { from, to, velocity } = this
    if (elapsed >= this.duration) return { ...to }
    const s = easeInOut(elapsed / this.duration)
    const at = s * PATH_STEPS
    const index = Math.min(PATH_STEPS - 1, Math.floor(at))
    const moved = lerp(this.pan[index], this.pan[index + 1], at - index)
    const camera = {
      x: lerp(from.x, to.x, moved),
      y: lerp(from.y, to.y, moved),
      h: Math.exp(this.logHeight(s)),
      f: lerp(from.f, to.f, s),
      cx: lerp(from.cx, to.cx, s),
      cy: lerp(from.cy, to.cy, s),
    }
    if (velocity) {
      // 余下的惯性：出发时速度和原来一样，很快散尽；到站前乘到 0，保证停得准
      const drift = elapsed * Math.exp(-MOMENTUM * elapsed) * (1 - s)
      camera.x += velocity.x * drift
      camera.y += velocity.y * drift
      camera.h *= Math.exp(velocity.h * drift)
    }
    return camera
  }

  /** 现在的速度（h 是对数高度的变化率），留给下一段用 */
  currentVelocity() {
    const step = 1 / 240
    const before = this.camera(Math.max(0, this.elapsed - step))
    const now = this.camera()
    const seconds = Math.min(step, this.elapsed) || step
    return {
      x: (now.x - before.x) / seconds,
      y: (now.y - before.y) / seconds,
      h: Math.log(now.h / before.h) / seconds,
    }
  }
}
