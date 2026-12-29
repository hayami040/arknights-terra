// 烧开和合上是同一个进度（0 合着，1 全开），半路改主意从当前位置接着走。
// 烧开：匀速走，快慢写在 afterglow.js 的编排里。合上：不是烧开的倒放——倒放时两边先慢后快，最后“啪”地撞上。
// 这里另排一条：字先收，两边慢慢起步、匀着合拢、慢慢停，最后那条缝才熄。

const share = [.20, .84]               // 合上这段时间里：字收完在第几成，两边碰上在第几成
const ease = t => t * t * t * (t * (6 * t - 15) + 10)
// 烧开的编排里：两边从 .18 秒走到 .66 秒，先快后慢（三次方）；字从 .66 秒起
const [START, END] = [.18, .66]

export class Burning {
  constructor(there, back) {
    Object.assign(this, { value: 0, target: 0, there, back, gone: null })
  }

  /** 合到第 c 成时，相当于烧开到第几成 */
  shut(c) {
    const { there } = this
    if (c <= share[0]) return (there - (there - END) * (c / share[0])) / there
    if (c >= share[1]) return START * (1 - (c - share[1]) / (1 - share[1])) / there
    const left = ease((c - share[0]) / (share[1] - share[0]))          // 两边已经合拢了几成
    return (START + (END - START) * (1 - Math.cbrt(left))) / there
  }

  to(target) {
    if (target !== this.target) this.gone = null
    this.target = target
    return this
  }

  set(value) {
    Object.assign(this, { value, target: value, gone: null })
    return this
  }

  get still() {
    return this.value === this.target
  }

  step(seconds) {
    if (this.still) return false
    if (this.target > this.value) {
      this.value = Math.min(this.target, this.value + seconds / this.there)
      return true
    }
    if (this.gone === null) {                                          // 从哪里开始合：找出现在相当于合到第几成
      let [low, high] = [0, 1]
      for (let i = 0; i < 30; i += 1) {
        const middle = (low + high) / 2
        if (this.shut(middle) > this.value) low = middle
        else high = middle
      }
      this.gone = low
    }
    this.gone = Math.min(1, this.gone + seconds / this.back)
    this.value = this.gone === 1 ? this.target : Math.min(this.value, this.shut(this.gone))
    return true
  }
}
