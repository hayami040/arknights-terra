// 每样东西摆在哪。横窗设计稿 1440×900，竖窗 820×1180；窗口的长宽不一样时，城整个放大缩小，多出来的地方露更多的黄地和布。返回的都是页面像素。
// 落点、牌往哪边伸、路线怎么弯，都是 art/orgs/dossoles/whitecity/seats.py 排的，写在 scene.js 里；这里只换算。

import { SCENE } from './scene.js'
import { project } from './town.js'

export const TAG = 34          // 名牌多高
export const MORE = 62         // 选中以后加宽多少，露出“档案”
const LOW = 836                // 横窗最扁时（16:9）看得见设计稿的多高：上边裁掉 22，下边裁掉 42，头像和最低的那条路线都还在里面

export function layoutFor(width, height) {
  const tall = width / height < 1.12 || width < 720
  const mode = tall ? 'tall' : 'wide'
  const plan = SCENE[mode]
  const [W, H] = plan.size
  const u = Math.min(width / W, height / (tall ? H : LOW))
  const [w, h] = [width / u, height / u]
  const extra = h - LOW
  const view = [(W - w) / 2, tall ? (H - h) / 2 : extra <= H - LOW ? 22 * (1 - extra / (H - LOW)) : (H - h) / 2, w, h]          // 窗口里看得见设计稿的哪一块
  const toPage = ([x, y]) => [(x - view[0]) * u, (y - view[1]) * u]
  const spots = Object.fromEntries(Object.entries(plan.people).map(([name, { foot, lean, grow, r, w: wide }]) => {
    const [x, y] = toPage(project(mode, foot))
    return [name, { x, y, foot, lean: lean.map(v => v * u), side: lean[1] > -20 && Math.abs(lean[0]) > 60, grow, r: r * u, wide: wide * u }]
  }))
  const words = plan.labels.map(({ quad }) => { const [xs, ys] = [0, 1].map(i => quad.map(p => toPage(project(mode, p))[i])); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)] })          // 地上的字各占哪一块
  return { mode, u, width, height, view, spots, words, toPage, spare: w - W }
}
