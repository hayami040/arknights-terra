// 线的概括放在哪：沿着线找一处不挡头像、人名、标题、城的空地，尽量挨着线、挨着鼠标。

const GAPS = [10, 24, 44, 72, 108, 160]        // 字和线隔多远，从近到远试（页面像素）
const EDGE = 16                           // 离窗口边至少多远

const overlap = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]))
const clamp = (value, least, most) => Math.min(most, Math.max(least, value))

/**
 * points 线上的点；size 字块的宽高；near 希望离哪里近（鼠标位置，没有就是线的中段）；
 * avoid 是 [{ box, cost }]，cost 是压住它有多糟；gaps 是字和线隔多远，从近到远试。都用页面像素。
 * 返回 { left, top }。
 */
export function placeCaption({ points, size: [width, height], near, avoid, view: [viewWidth, viewHeight], gaps = GAPS }) {
  const onScreen = points.filter(([x, y]) => x > 0 && x < viewWidth && y > 0 && y < viewHeight)
  const line = onScreen.length ? onScreen : points
  const anchor = near ?? line[Math.floor(line.length / 2)]
  let best = null
  for (const [x, y] of line) {
    for (const gap of gaps) {
      for (const across of [-1, 0, 1]) {
        for (const down of [-1, 0, 1]) {
          if (!across && !down) continue
          const left = clamp(x - width / 2 + across * (width / 2 + gap), EDGE, viewWidth - width - EDGE)
          const top = clamp(y - height / 2 + down * (height / 2 + gap), EDGE, viewHeight - height - EDGE)
          const box = [left, top, left + width, top + height]
          const trouble = avoid.reduce((sum, { box: other, cost }) => {
            const shared = overlap(box, other)
            return shared ? sum + cost * (.4 + shared / (width * height)) : sum
          }, 0)
          const crossed = line.filter(([px, py]) => px > left && px < box[2] && py > top && py < box[3]).length ? .5 : 0
          const distance = Math.hypot(left + width / 2 - anchor[0], top + height / 2 - anchor[1]) / viewWidth
          const score = trouble + crossed + distance + gap / 300
          if (!best || score < best.score) best = { score, left, top }
        }
      }
    }
  }
  return best
}
