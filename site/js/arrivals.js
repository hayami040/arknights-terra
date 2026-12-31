// 各家界面要的文件到了没有。每家取图的写法都不一样（fetch、new Image、样式里的背景），没法挨家去问，
// 所以在这里统一记一笔：orgs/<代号>/ 底下的文件，要过几个、到了几个。取不到的也算到了，由那一家自己收拾。

const QUIET = 150             // 最后一个到了以后，再过这么久（毫秒）没有新的要取，才算齐：有的图要等清单到了才知道取哪张

const books = new Map()       // 代号 → 一本账：要过几个、到了几个、最近一次变动、还在路上的图、翻过的地址、上次翻看时要过几个

function bookOf(id) {
  if (!books.has(id)) books.set(id, { asked: 0, done: 0, last: 0, images: new Map(), seen: new Set(), looked: -1 })
  return books.get(id)
}

/** 这个地址是哪一家的；不是各家的文件，返回 undefined */
const ownerOf = address => /\/orgs\/([^/]+)\//.exec(new URL(address, location.href).pathname)?.[1]

/** 记一个要取的，返回“它到了”。alone：它到了也不会再牵出别的要取，不用为它多等那一会儿 */
function ask(book, alone = false) {
  book.asked += 1
  if (!alone) book.last = performance.now()
  let over = false
  return () => {
    if (over) return
    over = true
    book.done += 1
    if (!alone) book.last = performance.now()
  }
}

const plainFetch = window.fetch
window.fetch = async function (request, options) {
  const id = ownerOf(request instanceof Request ? request.url : request)
  if (!id) return plainFetch.call(window, request, options)
  const arrived = ask(bookOf(id))
  try {
    const response = await plainFetch.call(window, request, options)
    if (!response.ok) arrived()
    // 答复的开头到了不算，内容读完才算
    for (const read of ['arrayBuffer', 'blob', 'bytes', 'json', 'text']) {
      if (typeof Response.prototype[read] === 'function') response[read] = () => Response.prototype[read].call(response).finally(arrived)
    }
    return response
  } catch (error) {
    arrived()
    throw error
  }
}

const source = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src')
Object.defineProperty(HTMLImageElement.prototype, 'src', {
  ...source,
  set(address) {
    source.set.call(this, address)
    if (this.complete) return
    const id = address && ownerOf(this.src)
    if (id) watch(bookOf(id), this)
  },
})

function watch(book, image, alone) {
  if (book.images.has(image)) return
  book.images.set(image, ask(book, alone))
}

/** 写在页面和样式里的图，浏览器自己去取，上面两处看不见，从搭好的画面里找出来 */
function lookOver(book, id, root) {
  const found = new Set()
  for (const element of [root, ...root.querySelectorAll('*')]) {
    if (element instanceof HTMLImageElement) {
      if (!element.complete && ownerOf(element.src) === id) watch(book, element, true)
      continue
    }
    if (element instanceof SVGImageElement) {
      found.add(element.href.baseVal)
      continue
    }
    if (element instanceof SVGElement && element.tagName !== 'svg') continue      // SVG 内部路径/遮罩不挂 CSS 背景图，跳过大量样式计算
    if (!element.checkVisibility()) continue
    for (const part of [undefined, '::before', '::after']) {
      const { backgroundImage, maskImage } = getComputedStyle(element, part)
      for (const [, address] of `${backgroundImage} ${maskImage}`.matchAll(/url\(["']?([^"')]+)["']?\)/g)) found.add(address)
    }
  }
  for (const address of found) {
    if (!address || address.startsWith('data:') || book.seen.has(address) || ownerOf(address) !== id) continue
    book.seen.add(address)
    const image = new Image()
    source.set.call(image, address)     // 和页面上那张是同一个地址，浏览器只取一次
    watch(book, image, true)
  }
}

/** 这一家到了几个、一共要几个、齐了没有。root 是它搭好的画面 */
export function arrivals(id, root) {
  const book = bookOf(id)
  if (book.looked === -1) {             // 刚搭好先扫一遍，让页面和样式里的图尽早和 fetch 并行跟踪，不等 QUIET 过了才发现
    lookOver(book, id, root)
    book.looked = book.asked
  }
  const settle = () => {
    for (const [image, arrived] of book.images) {
      if (!image.complete && image.loading !== 'lazy') continue
      book.images.delete(image)
      arrived()
    }
    return book.done === book.asked && performance.now() - book.last > QUIET && document.fonts.status !== 'loading'
  }
  let all = settle()
  if (all && book.looked !== book.asked) {
    lookOver(book, id, root)
    book.looked = book.asked
    all = settle()
  }
  return { done: book.done, asked: book.asked, all }
}
