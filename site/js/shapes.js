/** 尖角朝上的六边形，正好装进 [左, 上, 右, 下] 这个框：和画里头像的形状一样 */
export function hexagon([left, top, right, bottom]) {
  const middle = (left + right) / 2
  const quarter = (bottom - top) / 4
  return `M${middle} ${top}L${right} ${top + quarter}V${bottom - quarter}L${middle} ${bottom}L${left} ${bottom - quarter}V${top + quarter}Z`
}
