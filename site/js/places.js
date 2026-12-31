// 普通建筑的简单档案的外壳：近景上哪几座能点、什么时候打开和收起。画面本身在 site/places/，由那边自己写；镜头不归它推。
// 约定如下：
//   site/data/places/<国>.json   { name, places: [{ id, name, … }] }，id 是这座建筑在 art/near/<国>/nation.json 里的代号
//   site/places/places.js        导出 placeMark(建筑, 地址, [图宽, 图高]) → 近景上的热点（一个真链接）
//                                导出 mount({ root, data, href, frame, picture, reducedMotion }) → { show(id), enter(instant), exit(), focus(), resize(宽, 高, 清晰度), destroy() }
//   site/places/places.css
// 同一座建筑已经接了次级势力的，这里自动让开。

import { addressOf } from './marks.js'

const LEAVES = 1600           // 兜底：收起动画没主动回报完时，最多这么久也拆掉（毫秒），中途又打开就不拆
const CACHE = ['localhost', '127.0.0.1'].includes(location.hostname) ? 'no-cache' : 'default'

export class Places {
  /** nations 是 data/places.json：哪几国有；空的就什么都不取。onReady(国)：这一国的热点可以搭了 */
  constructor({ container, nations, orgs, stage, reducedMotion, onReady }) {
    Object.assign(this, { container, nations: new Set(nations), orgs, stage, reducedMotion, onReady })
    this.loading = new Map()  // 国 → 取数据的承诺
    this.data = new Map()     // 国 → 取到的数据，已经去掉接了次级势力的
    this.module = null
    this.current = null       // { place, root, view }
    this.id = null            // 开着哪一座
  }

  has(place) {
    return this.nations.has(place)
  }

  /** 取这一国的数据，模块和样式第一次用到时取 */
  fetch(place) {
    if (!this.has(place)) return Promise.resolve()
    this.shared ??= Promise.all([
      import('../places/places.js'),
      new Promise((done, failed) => document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: 'places/places.css', onload: done, onerror: failed }))),
    ]).then(([module]) => { this.module = module })
    if (!this.loading.has(place)) {
      const load = Promise.all([fetch(`data/places/${place}.json`, { cache: CACHE, priority: 'high' }).then(answer => {
        if (!answer.ok) throw new Error(`${answer.status} data/places/${place}.json`)
        return answer.json()
      }), this.shared]).then(([data]) => {
        const taken = Object.values(this.orgs).filter(org => org.place === place)
        this.data.set(place, { ...data, places: data.places.filter(({ id, name }) => !taken.some(org => org.building === id || org.city === name)) })
        this.onReady(place)
      })
      load.catch(error => {
        console.error(`没取到${place}的建筑档案`, error)
        this.loading.delete(place)
        this.shared = this.module ? this.shared : null
      })
      this.loading.set(place, load)
    }
    return this.loading.get(place)
  }

  find(place, id) {
    return this.data.get(place)?.places.find(spot => spot.id === id) ?? null
  }

  linksOf(place, size) {
    return (this.data.get(place)?.places ?? []).map(spot => ({ id: spot.id, link: this.module.placeMark(spot, addressOf(place, null, null, false, spot.id), size) }))
  }

  /** 打开一座；已经开着时是换一座。instant：直接是打开的样子，不演 */
  open(place, id, instant = false) {
    clearTimeout(this.leaving)
    if (this.current?.place !== place) this.mount(place)
    const { root, view } = this.current
    this.id = id
    Object.assign(root.style, { transition: '', opacity: '' })
    root.inert = false
    root.setAttribute('aria-label', this.find(place, id).name)
    view.show(id)
    view.enter(instant)
    view.focus()
  }

  mount(place) {
    this.remove()
    const root = Object.assign(document.createElement('section'), { className: 'org places' })
    this.container.append(root)
    const view = this.module.mount({
      root,
      data: this.data.get(place),
      href: ({ spot } = {}) => addressOf(place, null, null, false, spot),
      frame: () => this.stage.frame(place),
      picture: width => `img/${place}/base-${width}.webp`,
      reducedMotion: this.reducedMotion,
    })
    this.current = { place, root, view }
    this.resize()
  }

  /** 收起。away：镜头这就要去别处，画面不等它演完，马上淡掉。onDone：收完以后叫。返回原来是不是开着 */
  close(away = false, onDone = null) {
    if (!this.id) {
      if (away && this.current) {
        clearTimeout(this.leaving)
        const { root, view } = this.current
        view.exit(null)
        Object.assign(root.style, { transition: 'opacity .2s', opacity: 0 })
        this.leaving = setTimeout(() => this.remove(), 260)
      }
      return false
    }
    const { root, view } = this.current
    this.id = null
    root.inert = true
    const done = () => {
      if (this.current?.root !== root) return
      this.remove()
      onDone?.()
    }
    view.exit(away ? null : done)
    if (away) Object.assign(root.style, { transition: 'opacity .2s', opacity: 0 })
    this.leaving = setTimeout(done, away ? 260 : LEAVES)
    return true
  }

  remove() {
    clearTimeout(this.leaving)
    if (!this.current) return
    this.current.view.destroy()
    this.current.root.remove()
    this.current = null
  }

  contains(element) {
    return Boolean(this.current?.root.contains(element))
  }

  resize() {
    this.current?.view.resize(this.container.clientWidth, this.container.clientHeight, Math.min(2, devicePixelRatio || 1))
  }
}
