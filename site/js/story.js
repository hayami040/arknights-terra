// 人物档案里各家共用的几样：介绍（履历、能力、活动）、基础档案、关系太多时收成“另外几人”、后退回来停在刚才读到的地方。
// 只管内容和行为；底子的样式在 site/style.css 的“人物档案的介绍”，颜色、位置、材质各家自己写。
// 用法见 docs/人物档案/做法.md。原稿 research/people/<代号>.json，网页用的由 tools/site/build_people.py 出。

const MANY = 6                // 关系超过几条就先只列最要紧的
const CACHE = ['localhost', '127.0.0.1'].includes(location.hostname) ? 'no-cache' : 'default'
const BIOS_CACHE = new Map()  // 代号 → 取介绍的承诺，外壳和各家共用同一份，避免模块求值时串行等一次网络往返

const make = (tag, props = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), props)
  element.append(...children)
  return element
}

/** 这一家每个人的介绍。取不到也不挡着档案打开，只是没有介绍。外壳会提前并行发起，各家顶层 await 直接命中同一份请求 */
export const loadBios = code => {
  if (!BIOS_CACHE.has(code)) {
    const load = fetch(new URL(`../data/people/${code}.json`, import.meta.url), { cache: CACHE, priority: 'high' })
      .then(answer => (answer.ok ? answer.json() : Promise.reject(new Error(answer.status))))
      .catch(() => {
        BIOS_CACHE.delete(code)
        return {}
      })
    BIOS_CACHE.set(code, load)
  }
  return BIOS_CACHE.get(code)
}

// ---------- 介绍 ----------

// 各家都会提到、折行时不拆成两行的词。一家自己的词写在它原稿的 "_words" 里；名单里的人自动加上
const WHOLE = ['特里蒙', '罗德岛', '哥伦比亚', '谢拉格', '梅兰德', '莱塔尼亚', '维多利亚', '卡兹戴尔', '乌萨斯', '卡西米尔', '拉特兰', '叙拉古', '萨尔贡', '伊比利亚', '玻利瓦尔', '雷姆必拓', '米诺斯', '汐斯塔', '阿戈尔']
const NAME_REGEX = new WeakMap()

function namesPattern(data, words) {
  let cached = NAME_REGEX.get(data)
  if (!cached) {
    const whole = [...new Set([...WHOLE, ...words, ...data.people.map(p => p.name), ...data.outside.map(tie => tie.b)])]
      .filter(word => /^[\u4e00-\u9fff]{3,5}$/.test(word))
      .sort((a, b) => b.length - a.length)
    cached = whole.length ? new RegExp(`(${whole.join('|')})`) : null
    NAME_REGEX.set(data, cached)
  }
  return cached
}

/** 小标题和段落，后面可以跟一句原话。人名、地名各包一层 .whole，行够长时不拆开 */
export function storyOf({ bio, quote }, data, words = []) {
  const names = namesPattern(data, words)
  const kept = text => (names ? text.split(names).map((part, i) => (i % 2 ? make('span', { className: 'whole', textContent: part }) : part)) : [text])
  return make('div', { className: 'story' },
    ...bio.flatMap(([title, ...paragraphs]) => [make('h3', { textContent: title }), ...paragraphs.map(text => make('p', {}, ...kept(text)))]),
    ...(quote ? [make('blockquote', { textContent: `“${quote}”` })] : []))
}

/** 基础档案：种族、生日……没有就返回 null */
export const factsOf = bio => (bio?.facts?.length ? make('dl', { className: 'basics' }, ...bio.facts.map(([key, value]) => make('div', {}, make('dt', { textContent: key }), make('dd', { textContent: value })))) : null)

// ---------- 读到哪了 ----------

// 从档案点去别人那里、再后退回来，还停在刚才读到的地方。只在后退、前进时恢复，重新点开一个人从头看
const READ = new Map()        // 代号/谁 → { top 滚到哪, open “另外几人”展开了没有 }
let returning = false
addEventListener('popstate', () => { returning = true })
addEventListener('click', () => { returning = false }, true)

/** 这个人读到哪了。same：现在开着的就是他（改窗口大小会重排同一个人）。滚动时把 top 写回来 */
export function readingOf(code, name, same) {
  const key = `${code}/${name}`
  // 外壳的后退监听登记在前，有的家当场就换内容，那时 returning 还没记上，所以再看一眼眼下是不是正在后退
  if (!same && !returning && window.event?.type !== 'popstate') READ.delete(key)
  if (!READ.has(key)) READ.set(key, { top: 0, open: false })
  return READ.get(key)
}

// ---------- 关系太多 ----------

/** 先列哪几行：不超过 many 条全列；超过的只列最要紧的（.strong），最多 many 条；一条最要紧的都没有就列前三条 */
export function firstRows(rows, many = MANY) {
  if (rows.length <= many) return rows
  const strong = rows.filter(row => row.querySelector('.strong')).slice(0, many)
  return strong.length ? strong : rows.slice(0, 3)
}

/**
 * 其余的收成一个“另外几人”按钮，点开就地展开。收起的仍能被浏览器的页内查找搜到。
 * rows 所有的行（li，里面有 a、.hex），read 是 readingOf() 给的，groups 装行的 ul，arrow 一枚朝右的箭头，opened 展开以后要做的事。
 * 返回按钮，放到哪由各家定；不用收就返回 null
 */
export function foldRows({ rows, read, groups = [], arrow, opened = () => {}, many = MANY }) {
  const shown = firstRows(rows, many)
  if (read.open || shown.length === rows.length) return null
  const rest = rows.filter(row => !shown.includes(row))
  const findable = 'onbeforematch' in HTMLElement.prototype
  for (const row of rest) row.setAttribute('hidden', findable ? 'until-found' : '')
  const tidy = () => { for (const group of groups) group.classList.toggle('empty', [...group.children].every(row => row.hidden)) }
  const button = make('button', { className: 'unfold', type: 'button', ariaExpanded: 'false' },
    make('span', { textContent: `另外\u202F${rest.length}\u202F人` }),
    make('div', { className: 'faces', ariaHidden: 'true' }, ...rest.map(row => row.querySelector('.hex')).filter(hex => hex?.querySelector('image, img')).slice(0, 10).map(copyFace)), ...(arrow ? [arrow] : []))
  const unfold = event => {
    if (read.open) return
    read.open = true
    for (const row of rest) row.removeAttribute('hidden')
    button.remove()
    tidy()
    opened()
    if (event.type === 'click' && !event.detail) rest[0].querySelector('a').focus()       // 键盘按开的，接着从新露出来的第一个往下走
  }
  button.addEventListener('click', unfold)
  for (const row of rest) row.addEventListener('beforematch', unfold)
  tidy()
  return button
}

/** 复制一枚头像。裁切形状要换个自己的名字：原来那行一收起，它的形状就用不了了 */
function copyFace(hex) {
  const copy = hex.cloneNode(true)
  for (const clip of copy.querySelectorAll('clipPath[id]')) {
    const from = `url(#${clip.id})`
    clip.id += '-copy'
    for (const part of copy.querySelectorAll('[clip-path]')) if (part.getAttribute('clip-path') === from) part.setAttribute('clip-path', `url(#${clip.id})`)
  }
  return copy
}
