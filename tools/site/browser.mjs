// 自测共用的无头 Chrome：全程一个实例、一个用户目录，已经开着就接上去用。不装任何依赖，直接说 Chrome 的调试协议。
// 用法：import { openPage, closeBrowser } from './browser.mjs'
//   const page = await openPage({ width: 1440, height: 900 })
//   await page.goto('?n=yan'); await page.shot('x.png'); await page.close()
import { spawn } from 'node:child_process'
import { mkdirSync, readdirSync, rmdirSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

export const HERE = dirname(fileURLToPath(import.meta.url))
export const TMP = join(HERE, '_tmp')
export const SITE = process.env.SITE ?? 'http://127.0.0.1:8794/'
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const PORT = 9794

export const sleep = ms => new Promise(done => setTimeout(done, ms))
const ask = async path => (await fetch(`http://127.0.0.1:${PORT}${path}`, { method: 'PUT' })).json()

async function browserUp() {
  try { return Boolean((await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json()).Browser) } catch { return false }
}

const ownPages = new Set()            // 这个进程自己开的页

/**
 * 二十几份自测会同时跑，都用这一个浏览器。谁在用，就在 _tmp/users/ 里有一个写着程序号的空文件夹；
 * 开和关都要先拿到 _tmp/door 这把锁（建得成空文件夹的那一个算拿到），不然一份刚看完“没人用了”要关，另一份正好接上来，就断了。
 */
const USERS = join(TMP, 'users')
const DOOR = join(TMP, 'door')
const alive = id => { try { process.kill(Number(id), 0); return true } catch (error) { return error.code === 'EPERM' } }
const tryTo = action => { try { action(); return true } catch { return false } }

async function atTheDoor(action) {
  mkdirSync(USERS, { recursive: true })
  for (let i = 0; !tryTo(() => mkdirSync(DOOR)); i += 1) {
    // 拿着锁的那份被打断了：开、关都用不了这么久，过了就当它不在了
    if (tryTo(() => { if (Date.now() - statSync(DOOR).mtimeMs < 40000) throw 0 })) tryTo(() => rmdirSync(DOOR))
    if (i > 1200) throw new Error(`等不到浏览器的锁 ${DOOR}`)
    await sleep(50)
  }
  try { return await action() } finally { tryTo(() => rmdirSync(DOOR)) }
}

/** 除了自己，还有谁在用；已经不在了的顺手清掉 */
function otherUsers() {
  return readdirSync(USERS).filter(id => {
    if (Number(id) === process.pid) return false
    if (alive(id)) return true
    tryTo(() => rmdirSync(join(USERS, id)))
    return false
  })
}

let starting = null                   // 几页同时开时只启动一次浏览器，都等同一次
const startBrowser = () => (starting ??= launch().finally(() => { starting = null }))

const launch = () => atTheDoor(async () => {
  tryTo(() => mkdirSync(join(USERS, String(process.pid))))
  if (await browserUp()) return
  mkdirSync(TMP, { recursive: true })
  spawn(CHROME, [
    '--headless=new', '--use-angle=metal', '--ignore-gpu-blocklist', '--hide-scrollbars', '--mute-audio', '--no-first-run',
    '--disable-component-update', '--disable-background-networking', '--disable-features=Translate',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',            // 等于断网：只有本机连得上
    `--remote-debugging-port=${PORT}`, `--user-data-dir=${join(TMP, 'chrome')}`, 'about:blank',
  ], { stdio: 'ignore', detached: true }).unref()
  for (let i = 0; i < 60; i += 1) {
    await sleep(200)
    if (await browserUp()) return
  }
  throw new Error('无头 Chrome 没有启动起来')
})

/** 最后走的关：不管谁启动的，没有别的自测连着页就关掉；还有就留给它们。被 Ctrl+C 的脚本留下的页没人连着，不算 */
export const closeBrowser = () => atTheDoor(async () => {
  tryTo(() => rmdirSync(join(USERS, String(process.pid))))
  if (otherUsers().length || !await browserUp()) return
  const { webSocketDebuggerUrl } = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json()
  const socket = await connect(webSocketDebuggerUrl)
  try {
    // 隔半秒看两次：别的自测可能正好关了一页、还没开下一页
    for (let look = 0; look < 2; look += 1) {
      if (look) await sleep(500)
      const { targetInfos } = await socket.send('Target.getTargets')
      if (targetInfos.some(t => t.type === 'page' && t.attached && !ownPages.has(t.targetId))) return
    }
    await socket.send('Browser.close').catch(() => {})
    for (let i = 0; i < 50 && await browserUp(); i += 1) await sleep(100)      // 等它真的关掉，紧接着跑的下一份脚本才不会接上一个快没了的
  } finally {
    socket.close()
  }
})

async function connect(url) {
  const ws = new WebSocket(url)
  await new Promise((opened, failed) => { ws.onopen = opened; ws.onerror = failed })
  let id = 0
  const waiting = new Map()
  const listeners = []
  let closed = false
  // 浏览器被关掉或页没了：正等着回答的都立刻报错，不然脚本会不声不响地停在那里
  const lost = method => Object.assign(new Error(`和无头 Chrome 的连接断了（${method}）`), { disconnected: true })
  ws.onclose = () => {
    closed = true
    for (const { method, failed } of waiting.values()) failed(lost(method))
    waiting.clear()
  }
  ws.onmessage = ({ data }) => {
    const message = JSON.parse(data)
    if (!message.id) return listeners.forEach(f => f(message))
    const { method, done, failed } = waiting.get(message.id) ?? {}
    waiting.delete(message.id)
    if (message.error) failed?.(new Error(`${method}: ${message.error.message}`))
    else done?.(message.result)
  }
  return {
    on: f => listeners.push(f),
    close: () => ws.close(),
    send: (method, params = {}) => new Promise((done, failed) => {
      if (closed) return failed(lost(method))
      id += 1
      waiting.set(id, { method, done, failed })
      ws.send(JSON.stringify({ id, method, params }))
    }),
  }
}

export async function openPage({ width = 1440, height = 900, density = 1, reducedMotion = false, touch = false } = {}) {
  await startBrowser()
  const target = await ask('/json/new?about:blank')
  ownPages.add(target.id)
  const { send, on, close } = await connect(target.webSocketDebuggerUrl)
  const problems = []
  on(({ method, params }) => {
    if (method === 'Runtime.exceptionThrown') problems.push(params.exceptionDetails.exception?.description ?? params.exceptionDetails.text)
    if (method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(params.type)) problems.push(params.args.map(a => a.value ?? a.description).join(' '))
    if (method === 'Network.loadingFailed' && !params.canceled) problems.push(`载入失败 ${params.errorText}`)
    if (method === 'Network.requestWillBeSent') page.requests.push(params.request.url)
  })
  for (const domain of ['Page', 'Runtime', 'Network']) await send(`${domain}.enable`)
  await send('Network.setCacheDisabled', { cacheDisabled: true })       // 不然刚改过的脚本可能还用着旧的
  const page = {
    send, problems, requests: [],
    async size(w, h, d = density) {
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: d, mobile: false })
    },
    async run(source) {
      const { result, exceptionDetails } = await send('Runtime.evaluate', { expression: source, awaitPromise: true, returnByValue: true })
      if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text)
      return result.value
    },
    async until(condition, timeout = 15000) {
      const end = Date.now() + timeout
      while (Date.now() < end) {
        if (await page.run(`Boolean(${condition})`).catch(error => { if (error.disconnected) throw error; return false })) return
        await sleep(40)
      }
      throw new Error(`等不到：${condition}`)
    },
    async goto(address = '') {
      await send('Page.navigate', { url: new URL(address, SITE).href })
      await page.until('window.terra')
      await page.settled()
    },
    /** 等镜头停稳、图到齐、淡入走完 */
    settled: (timeout) => page.until('window.terra && !terra.stage.moving && !terra.stage.frameRequested && [terra.stage.place, "terra"].every(p => terra.pictures.entries.get(p)?.base)', timeout),
    async shot(name, scale) {
      const { data } = await send('Page.captureScreenshot', { format: name.endsWith('.png') ? 'png' : 'jpeg', ...(name.endsWith('.png') ? {} : { quality: 88 }), ...(scale ? { clip: { x: 0, y: 0, width: await page.run('innerWidth'), height: await page.run('innerHeight'), scale } } : {}) })
      const file = name.startsWith('/') ? name : join(TMP, name)
      mkdirSync(dirname(file), { recursive: true })
      writeFileSync(file, Buffer.from(data, 'base64'))
      return file
    },
    async key(key, modifiers = 0) {
      const codes = { Tab: 9, Enter: 13, Escape: 27, ' ': 32, PageDown: 34 }
      const common = { key, code: key === ' ' ? 'Space' : key, windowsVirtualKeyCode: codes[key], modifiers }
      await send('Input.dispatchKeyEvent', { type: 'keyDown', ...common, ...(key === 'Enter' ? { text: '\r' } : {}) })
      await send('Input.dispatchKeyEvent', { type: 'keyUp', ...common })
    },
    move: (x, y) => send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y }),
    async click(x, y) {
      await page.move(x, y)
      for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 })
    },
    async tap(x, y) {
      await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] })
      await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] })
    },
    async close() {
      close()
      await fetch(`http://127.0.0.1:${PORT}/json/close/${target.id}`).catch(() => {})       // 浏览器已经不在了也算关好
    },
  }
  await send('Emulation.setFocusEmulationEnabled', { enabled: true })    // 每页都当自己在最前面：别的自测同时开着页时，这一页照样出画面
  await page.size(width, height)
  if (reducedMotion) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] })
  if (touch) await send('Emulation.setTouchEmulationEnabled', { enabled: true })
  return page
}
