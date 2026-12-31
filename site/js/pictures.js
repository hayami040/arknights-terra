// 取图：每个地方有成品和无字底图两张，各三档宽度。要用哪档看窗口，取好之后交给画布，不用了就放掉。

const WIDTHS = [1600, 2400, 3200]       // 和 tools/site/build_images.sh 里的 WIDTHS 是同一份，要改两边一起改
const KEEP_AROUND = 2         // 除了正在画的，最多再留几个地方的图
const RETRY_AFTER = [3, 6, 12, 30]      // 没取到时隔几秒再取，越隔越久，最后一直按最长的来

export class Pictures {
  /** onArrive：有图到了，叫画面重画 */
  constructor(painter, onArrive) {
    this.painter = painter
    this.onArrive = onArrive
    this.entries = new Map()  // 地方 → 见 want()，按最近用过的排
  }

  /**
   * 要一个地方的图：没有就去取，已有但不够清楚就换一档更大的。立刻返回，图到了会通知。
   * file 只有推进建筑的那几档才给：图放在别处，而且只有一张，没有无字底图
   */
  want(place, neededWidth, file = null, depthFile = null, priority = 'auto') {
    const width = WIDTHS.find(w => w >= neededWidth) ?? WIDTHS.at(-1)
    const entry = this.entries.get(place) ?? {
      file,
      depthFile,
      final: null,
      base: null,
      depth: null,
      appeared: { final: 0, base: 0 },   // 淡进来几成，由 stage.js 推着走
      width: 0,                          // 已经有的是哪一档
      loading: 0,                        // 正在取哪一档
      failed: false,                     // 上一次没取到（自己隔一会儿重取的那几次，取到之前也算）
      failures: 0,                       // 连着几次没取到
      retryTimer: 0,                     // 排着的那一次重取，最多一个
    }
    if (depthFile && !entry.depthFile) entry.depthFile = depthFile
    this.entries.delete(place)
    this.entries.set(place, entry)
    if (width > Math.max(entry.width, entry.loading)) {
      entry.failed = false
      this.load(place, entry, width, priority)
    }
    return entry
  }

  /** 只取一张高度图（推进近景第 0 档用），不影响国家近景本身的纹理 */
  wantDepth(id, depthFile) {
    const entry = this.entries.get(id) ?? { depthFile, depthOnly: true, depth: null, appeared: { final: 1, base: 1 }, width: 0, loading: 0, failed: false, failures: 0, retryTimer: 0 }
    this.entries.delete(id)
    this.entries.set(id, entry)
    if (!entry.depth && !entry.loading) this.loadDepth(entry)
    return entry
  }

  async loadDepth(entry) {
    entry.loading = 1
    try {
      const bitmap = await createImageBitmap(await fetchFile(entry.depthFile, 'low'))
      if (entry.dropped) return bitmap.close()
      const old = entry.depth
      entry.depth = this.painter.uploadDepth(bitmap)
      if (old) this.painter.drop(old)
      this.onArrive()
    } catch {}
    entry.loading = 0
  }

  async load(place, entry, width, priority = 'auto') {
    const wanted = () => !entry.dropped && entry.loading === width      // 取的路上可能已经不要了，或者改要更大的一档
    entry.loading = width
    try {
      // 成品、底图、高度图一起并发取；成品高优、底图和高度图低优，先到的成品照旧立刻画上
      const finalPromise = fetchFile(entry.file ? `${entry.file}-${width}.webp` : `img/${place}/final-${width}.webp`, entry.file ? priority : 'high')
      const basePromise = entry.file ? null : fetchFile(`img/${place}/base-${width}.webp`, 'low').then(blob => ({ ok: true, blob }), error => ({ ok: false, error }))
      const depthPromise = entry.depthFile && !entry.depth ? fetchFile(entry.depthFile, 'low').catch(() => null) : null

      const finalFile = await finalPromise
      if (!wanted()) return            // 拆开一张图比取它还慢，不要了就不拆
      const finalBitmap = await createImageBitmap(finalFile)
      if (!wanted()) return finalBitmap.close()
      const oldFinal = entry.final
      entry.final = this.painter.upload(finalBitmap)
      if (oldFinal) this.painter.drop(oldFinal)
      this.onArrive()

      if (basePromise) {
        const baseAnswer = await basePromise
        if (!baseAnswer.ok) throw baseAnswer.error
        if (!wanted()) return
        const baseBitmap = await createImageBitmap(baseAnswer.blob)
        if (!wanted()) return baseBitmap.close()
        const oldBase = entry.base
        entry.base = this.painter.upload(baseBitmap)
        if (oldBase) this.painter.drop(oldBase)
        this.onArrive()
      }
      if (depthPromise) {
        const depthFile = await depthPromise
        if (depthFile && wanted()) {
          try {
            const bitmap = await createImageBitmap(depthFile)
            if (!wanted()) return bitmap.close()
            entry.depth = this.painter.uploadDepth(bitmap)
            this.onArrive()
          } catch {}
        }
      }
      entry.width = width
      entry.failed = false
      entry.failures = 0
      clearTimeout(entry.retryTimer)
    } catch (error) {
      if (!wanted()) return
      console.warn(`没取到图：${place}`, error)
      entry.failed = true
      this.retryLater(place, entry, width)
      this.onArrive()
    }
    entry.loading = 0                    // 失败了也清掉，下次再要这一处时马上再取
  }

  /** 没取到的图，隔一会儿自己再取一次；这期间已经在取、已经取到、已经放掉的就不用了 */
  retryLater(place, entry, width) {
    const seconds = RETRY_AFTER[Math.min(entry.failures, RETRY_AFTER.length - 1)]
    entry.failures += 1
    clearTimeout(entry.retryTimer)
    entry.retryTimer = setTimeout(() => {
      if (!entry.dropped && !entry.loading && entry.width < width) this.load(place, entry, width)
    }, seconds * 1000)
  }

  /** 放掉很久没用的。inUse 是现在画面上要用的那些 */
  tidy(inUse) {
    const idle = [...this.entries.keys()].filter(place => !inUse.has(place))
    for (const place of idle.slice(0, Math.max(0, idle.length - KEEP_AROUND))) {
      const entry = this.entries.get(place)
      entry.dropped = true
      clearTimeout(entry.retryTimer)
      if (entry.final) this.painter.drop(entry.final)
      if (entry.base) this.painter.drop(entry.base)
      if (entry.depth) this.painter.drop(entry.depth)
      this.entries.delete(place)
    }
  }
}

/**
 * 在自己电脑上看（no-store）：每次都重新取，不用浏览器存着的，不然重出图以后刷新还是旧图。
 * 不能只问服务器“变了没有”（no-cache）：换回一张日期更早的图时，python 的简单服务会答“没变”。
 * 在网上看（default）：看过的先用浏览器存着的，过期了再问一声变了没有
 */
const CACHE = ['localhost', '127.0.0.1'].includes(location.hostname) ? 'no-store' : 'default'

async function fetchFile(address, priority = 'auto') {
  const response = await fetch(address, { cache: CACHE, priority })
  if (!response.ok) throw new Error(`${response.status} ${address}`)
  return response.blob()
}
