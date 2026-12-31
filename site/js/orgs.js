// 建筑里面的界面的外壳：什么时候取、什么时候开场和收场、地址怎么写、窗口变了怎么办。各家共用。
// 每一家自己的画面在 site/orgs/<代号>/<代号>.js，导出 mount(选项)，交出下面这些：
//   show({ person, file, sheet }, { instant })   现在看谁、档案打没打开；sheet 是档案分好几张时翻到哪张，没有是 null，用不着就不管
//   enter(instant)、exit()                 开场、收场
//   focus()                               键盘焦点落到该落的地方
//   resize(宽, 高, 清晰度)、destroy()

import { arrivals } from './arrivals.js'
import { addressOf } from './marks.js'
import { loadBios } from './story.js'

const LEAVES = 700            // 退出去以后多久把画面拆掉（毫秒），中途回来就不拆
const CACHE = ['localhost', '127.0.0.1'].includes(location.hostname) ? 'no-cache' : 'default'

export class Orgs {
  /** onFail(代号)：这一家打不开（文件没取到、它自己的代码出错），外面该退回近景 */
  constructor({ container, orgs, stage, reducedMotion, onFail = () => {} }) {
    Object.assign(this, { container, orgs, stage, reducedMotion, onFail })
    this.loading = new Map()  // 代号 → 取模块、样式、数据的承诺，只取一次
    this.current = null       // { id, view, root }
    this.old = null           // 从一家直接去另一家时，前一家还没退完的画面
    this.id = null            // 该开着哪一家；null 是都收起来
    this.expected = null      // 正在外面等哪一家的图，见 prepare()
    this.state = null         // 该看谁
  }

  /** 先取好，不画。人物介绍和脚本、数据、样式一起并发去取，免得模块里顶层 await 串行多等一次网络往返 */
  fetch(id) {
    if (!this.loading.has(id)) {
      loadBios(id)
      const load = Promise.all([
        import(`../orgs/${id}/${id}.js`),
        fetch(`data/orgs/${id}.json`, { cache: CACHE, priority: 'high' }).then(answer => {
          if (!answer.ok) throw new Error(`${answer.status} data/orgs/${id}.json`)
          return answer.json()
        }),
        new Promise((done, failed) => {
          const link = Object.assign(document.createElement('link'), { rel: 'stylesheet', href: `orgs/${id}/${id}.css`, onload: done, onerror: failed })
          document.head.append(link)
        }),
      ]).then(([module, data]) => ({ module, data: { ...data, placeName: this.orgs[id].placeName } }))
      load.catch(() => this.loading.delete(id))        // 没取到就算了，下次再要时重新取
      this.loading.set(id, load)
    }
    return this.loading.get(id)
  }

  /** 指到那座建筑时：取好、搭好、藏着，点下去就不用在推镜头的半路上搭 */
  async warm(id) {
    const { module, data } = await this.fetch(id)
    if (this.id === null && !this.expected && this.current?.id !== id && !this.stage.moving) this.mount(id, module, data)
  }

  /** 要去这一家，人还在外面：搭好、藏着，让它把要的图都取来。齐没齐问 progress()，不去了叫 forget() */
  async prepare(id, state) {
    this.expected = id
    clearTimeout(this.leaving)
    try {
      const { module, data } = await this.fetch(id)
      if (this.expected !== id) return
      if (this.current?.id !== id) this.mount(id, module, data)
      this.current.view.show(state, { instant: true })
    } catch (error) {
      console.error(`${this.orgs[id].name}打不开`, error)
      if (this.expected === id) this.onFail(id)
    }
  }

  /** 等着的那一家到了几个文件、一共几个；needPush 为真时还要等推进去的几档图都齐了，才算可以走 */
  progress(needPush = true) {
    const { expected: id, current } = this
    if (!id || current?.id !== id) return { done: 0, asked: 0, all: false }
    const { done, asked, all } = arrivals(id, current.root)
    return { done, asked, all: all && (!needPush || this.stage.stocked(id)) }
  }

  forget() {
    this.expected = null
  }

  mount(id, module, data) {
    this.retire()
    const root = document.createElement('section')
    root.className = `org ${id}`
    root.setAttribute('aria-label', this.orgs[id].name)
    root.style.opacity = 0
    root.inert = true
    this.container.append(root)
    const href = ({ place, person, file, sheet }) => (place ? addressOf(place, person) : addressOf(this.orgs[id].place, person, id, file, null, sheet))
    this.current = { id, root, view: module.mount({ root, data, href, reducedMotion: this.reducedMotion }) }
    this.resize()
  }

  /** 该开哪一家、看谁。arrived：镜头已经停在里面了（刷新、直接打开），不用等推进 */
  async open(id, state, arrived = false) {
    try {
      await this.tryOpen(id, state, arrived)
    } catch (error) {
      console.error(`${this.orgs[id].name}打不开`, error)
      if (this.id === id) this.onFail(id)
    }
  }

  async tryOpen(id, state, arrived) {
    clearTimeout(this.leaving)
    if (this.old?.id === id) {                         // 还没退出来又改主意要回来：接着用原来那份画面
      this.drop(this.current)
      Object.assign(this, { current: this.old, old: null, id: null })
    }
    const before = this.id
    this.id = id
    this.state = state
    if (before === id && this.current?.id === id) {
      this.current.view.show(state)
      if (!this.entered) this.maybeEnter()
      return
    }
    this.entered = false
    this.arrived = arrived
    const { module, data } = await this.fetch(id)
    if (this.id !== id) return                         // 取的路上又不去了
    if (this.current?.id !== id) this.mount(id, module, data)
    this.current.root.inert = false
    this.current.view.show(this.state, { instant: true })
    this.maybeEnter()
  }

  /** 镜头推到这么近了就开场；已经停在里面的马上开 */
  maybeEnter() {
    const { stage } = this
    if (this.entered || !this.current || this.id !== this.current.id) return
    const inside = stage.place === this.id && !stage.moving
    const inner = stage.inners.get(this.id)
    if (!inside && !(stage.flight && stage.diving === inner && inner.opening(stage.camera)) && !(stage.moving && !stage.flight)) return
    this.entered = true
    this.current.view.enter(false)
    if (!stage.flight) this.fade(1)
  }

  close() {
    if (!this.id) return
    this.id = null
    this.entered = false
    const { current } = this
    if (!current) return
    current.root.inert = true
    current.view.exit()
    if (!this.stage.flight) this.fade(0)
    this.leaving = setTimeout(() => this.stage.diving || this.remove(), LEAVES)
  }

  /** 换一家：正显着的那份先收场、留在画面上跟着镜头淡掉，没显出来的直接拆 */
  retire() {
    const { current } = this
    if (!current) return
    this.current = null
    this.drop(this.old)
    this.old = null
    if (getComputedStyle(current.root).opacity === '0') return this.drop(current)
    this.old = current
    current.root.inert = true
    current.view.exit()
    if (this.stage.flight) return
    current.root.style.transition = 'opacity .28s'
    current.root.style.opacity = 0
    setTimeout(() => { if (this.old === current) this.dropOld() }, LEAVES)
  }

  drop(shown) {
    if (!shown) return
    shown.view.destroy()
    shown.root.remove()
  }

  dropOld() {
    this.drop(this.old)
    this.old = null
  }

  remove() {
    this.dropOld()
    this.drop(this.current)
    this.current = null
  }

  /** 推进、退出的每一帧：里面的画面跟着镜头显出来或淡下去 */
  follow(inner, camera) {
    const { current, old, stage } = this
    if (old && stage.flight) {
      if (old.id === inner.id) old.root.style.opacity = inner.opacity(camera)
      else this.dropOld()
    }
    if (!current || current.id !== inner.id || !stage.flight) return
    current.root.style.transition = ''
    current.root.style.opacity = this.id ? (this.entered ? inner.opacity(camera) : 0) : inner.opacity(camera)
    this.maybeEnter()
  }

  /** 不推镜头的时候（减少动态效果、没有 WebGL、直接打开）：淡一下 */
  fade(to) {
    const { style } = this.current.root
    style.transition = 'opacity .28s'
    style.opacity = to
  }

  /** 镜头停稳了 */
  rested(place) {
    this.dropOld()
    if (this.current && place === this.current.id && this.id === place) {
      this.maybeEnter()
      this.current.root.style.opacity = 1
    } else if (!this.id && !(this.expected && this.current?.id === this.expected)) this.remove()
  }

  resize() {
    const { container, current } = this
    current?.view.resize(container.clientWidth, container.clientHeight, Math.min(2, devicePixelRatio || 1))      // 容器空着时不占位，有了画面才量得到大小
  }
}
