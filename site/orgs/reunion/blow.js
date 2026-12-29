// 布现在是什么形状。形状来自一次真的布料模拟（art/orgs/reunion/blow.py），压成“平均的样子 + 几十种变形”，这里按时刻把它们加起来。
// 三段：扯开（1.8 秒的模拟）、接着的一小段、停稳后循环的一段。坐标是设计稿的像素：x、y 是布上那个点挪到了哪，z 朝着看的人。
import { clamp01, smooth } from '../../js/motion.js'

export const PULLED = 1.8                                          // 模拟里扯开那一段有几秒
const SLOW = .40                                                   // 停稳以后放慢到几成：粗布、小风
export const LIGHT = [-.47, -.50, .73]                             // 光从左上前方来
export const FLOATS = 8                                            // 每个点交给显卡几个数：x y z，朝向三个，照到多少光，褶沟里多亮

export class Blow {
  constructor(buffer) {
    const length = new DataView(buffer).getUint32(0, true)
    const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, length)))
    const raw = new Int16Array(buffer, 4 + length)
    const { cols, rows, modes } = head
    const n = cols * rows * 3
    Object.assign(this, head, { count: cols * rows, reach: n })
    this.mean = Float32Array.from(raw.subarray(0, n), v => v * head.mean)
    this.basis = Array.from({ length: modes }, (_, m) => Float32Array.from(raw.subarray(n * (m + 1), n * (m + 2)), v => v * head.basis[m]))
    const keys = raw.subarray(n * (modes + 1))
    this.keys = Array.from({ length: head.opening + head.lead + head.loop }, (_, i) => Float32Array.from({ length: modes }, (_, m) => keys[i * modes + m] * head.coef[m]))
    this.weights = new Float32Array(modes)
    this.place = new Float32Array(n)                               // 每个点在哪
    this.out = new Float32Array(cols * rows * FLOATS)
    this.phase = 0                                                 // 停稳以后过了几秒（模拟里的秒）
    this.settled = 0
  }

  key(i) {                                                         // 扯开 → 接着的一段 → 循环，连成一条
    const { opening, lead, loop, keys } = this
    if (i < opening + lead) return keys[Math.max(0, i)]
    return keys[opening + lead + (i - opening) % loop]
  }

  blend(position, share) {
    const i = Math.floor(position)
    const t = position - i
    const [a, b, c, d] = [this.key(i - 1), this.key(i), this.key(i + 1), this.key(i + 2)]
    const [t2, t3] = [t * t, t * t * t]
    const [wa, wb, wc, wd] = [(-t3 + 2 * t2 - t) / 2, (3 * t3 - 5 * t2 + 2) / 2, (-3 * t3 + 4 * t2 + t) / 2, (t3 - t2) / 2]
    for (let m = 0; m < this.modes; m += 1) this.weights[m] += share * (wa * a[m] + wb * b[m] + wc * c[m] + wd * d[m])
  }

  /** 风往前走。opened：开场走到第几成。一次开场里，扯开完了接着就是停稳后的那段，中间没有接缝 */
  step(seconds, opened, forward) {
    if (opened === 0) this.settled = this.phase = 0
    if (opened < 1 && forward && this.settled === 0) return
    this.settled += seconds
    this.phase += seconds * (SLOW + (1.28 - SLOW) * Math.exp(-this.settled * 1.5))
  }

  /** 算出现在的形状。pulled 扯开走到模拟的第几秒，lively 晃得多厉害（1 是全部） */
  pose(pulled, lively) {
    const { weights, place, mean, basis, reach, opening } = this
    weights.fill(0)
    const steady = this.settled === 0 ? 0 : smooth(.7, PULLED, pulled)
    if (steady < 1) this.blend(Math.min(opening, pulled * this.fast), 1 - steady)
    if (steady > 0) this.blend(opening + this.phase * this.slow, steady)
    const swing = 1 + (lively - 1) * steady
    place.set(mean)
    for (let m = 0; m < this.modes; m += 1) {
      const w = weights[m] * swing
      if (Math.abs(w) < 1e-3) continue
      const shape = basis[m]
      for (let i = 0; i < reach; i += 1) place[i] += w * shape[i]
    }
  }

  /** 每个点的朝向，和它被旁边的褶挡住多少光；layout 把设计稿的位置换成窗口里的 */
  dress({ mapX, top, u }) {
    const { cols, rows, place, out, size: [W] } = this
    const [lx, ly, lz] = LIGHT
    const at = (i, j) => (j * cols + i) * 3
    for (let j = 0; j < rows; j += 1) {
      const up = at(0, Math.max(0, j - 1)), down = at(0, Math.min(rows - 1, j + 1))
      for (let i = 0; i < cols; i += 1) {
        const k = at(i, j), left = at(Math.max(0, i - 1), j), right = at(Math.min(cols - 1, i + 1), j), a = up + i * 3, b = down + i * 3
        const ax = place[right] - place[left], ay = place[right + 1] - place[left + 1], az = place[right + 2] - place[left + 2]
        const bx = place[b] - place[a], by = place[b + 1] - place[a + 1], bz = place[b + 2] - place[a + 2]
        let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx
        const size = Math.hypot(nx, ny, nz) || 1
        nx /= size; ny /= size; nz /= size
        // 往光那边一步步找，有没有更高的褶挡着
        const z = place[k + 2]
        let hidden = 0
        for (let step = 1; step <= 7; step += 1) {
          const [p, q] = [i - step, j - step]
          if (p < 0 || q < 0) break
          const o = at(p, q)
          const far = Math.hypot(place[o] - place[k], place[o + 1] - place[k + 1])
          hidden = Math.max(hidden, (place[o + 2] - z - far * lz / Math.hypot(lx, ly)) / (6 + far * .22))
        }
        // 褶沟里暗一点
        let around = 0
        for (const [di, dj] of [[-3, 0], [3, 0], [0, -3], [0, 3], [-2, -2], [2, 2], [-2, 2], [2, -2]]) around += place[at(Math.min(cols - 1, Math.max(0, i + di)), Math.min(rows - 1, Math.max(0, j + dj))) + 2]
        const deep = around / 8 - z
        const m = (j * cols + i) * FLOATS
        const flat = i / (cols - 1) * W
        out[m] = mapX(flat) + (place[k] - flat) * u
        out[m + 1] = top + place[k + 1] * u
        out[m + 2] = z
        out[m + 3] = nx; out[m + 4] = ny; out[m + 5] = nz
        out[m + 6] = 1 - .85 * clamp01(hidden)
        out[m + 7] = clamp01(1 - Math.max(0, deep) * .030)
      }
    }
  }

  /** 布上一个点（设计稿位置，从布的左上角算）记成格子里的位置，以后每帧直接取 */
  spot(x, y) {
    const { cols, rows, size: [W, H] } = this
    const gx = clamp01(x / W) * (cols - 1), gy = clamp01(y / H) * (rows - 1)
    const i = Math.min(cols - 2, Math.floor(gx)), j = Math.min(rows - 2, Math.floor(gy))
    return { x, y, k: j * cols + i, s: gx - i, t: gy - j }
  }

  /** 那个点现在挪开了多少：[横, 竖] */
  moved({ x, y, k, s, t }) {
    const { place, cols } = this
    const p = k * 3, q = (k + 1) * 3, r = (k + cols) * 3, o = (k + cols + 1) * 3
    const [a, b, c, d] = [(1 - s) * (1 - t), s * (1 - t), (1 - s) * t, s * t]
    return [place[p] * a + place[q] * b + place[r] * c + place[o] * d - x, place[p + 1] * a + place[q + 1] * b + place[r + 1] * c + place[o + 1] * d - y]
  }
}
