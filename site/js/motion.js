// 动效的两样零件，各家界面共用。半路上改主意时都从当前位置接着走。

export const clamp01 = v => Math.min(1, Math.max(0, v))
export const mix = (a, b, t) => a + (b - a) * t
export const smooth = (from, to, v) => {
  const t = clamp01((v - from) / (to - from))
  return t * t * (3 - 2 * t)
}
/** 先快后慢，用在“落下来”“盖上去” */
export const settle = t => 1 - (1 - clamp01(t)) ** 3.2

/** 弹簧：不过头地追着目标走。改目标时位置和速度都接着用。speed 越大越快，大约 5 / speed 秒走完 */
export class Spring {
  constructor(value = 0, speed = 10) {
    Object.assign(this, { value, target: value, speed, velocity: 0 })
  }

  to(target) {
    this.target = target
    return this
  }

  set(value) {
    Object.assign(this, { value, target: value, velocity: 0 })
    return this
  }

  get still() {
    return this.value === this.target && this.velocity === 0
  }

  step(seconds) {
    if (this.still) return false
    const { speed } = this
    const gap = this.value - this.target
    const pull = this.velocity + speed * gap
    const fade = Math.exp(-speed * seconds)
    this.value = this.target + (gap + pull * seconds) * fade
    this.velocity = (this.velocity - speed * pull * seconds) * fade
    if (Math.abs(this.value - this.target) < 5e-4 && Math.abs(this.velocity) < 5e-3) this.set(this.target)
    return true
  }
}

/** 匀速往目标走的进度。一整段编排（谁先谁后）挂在一个进度上，倒着走就是原路退回 */
export class Run {
  constructor(value, there, back = there) {
    Object.assign(this, { value, target: value, there, back })      // there、back：去和回各要几秒
  }

  to(target) {
    this.target = target
    return this
  }

  set(value) {
    this.value = this.target = value
    return this
  }

  get still() {
    return this.value === this.target
  }

  step(seconds) {
    if (this.still) return false
    const up = this.target > this.value
    const next = this.value + (up ? seconds / this.there : -seconds / this.back)
    this.value = up ? Math.min(this.target, next) : Math.max(this.target, next)
    return true
  }
}
