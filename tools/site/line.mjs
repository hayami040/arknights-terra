// 自测、量帧率的脚本开头调一下 lineUp，就自己去排队（规矩都在 line.sh 里），不用再记得在命令前加。
// 做法：还没排过队的，把自己这条命令原样交给 line.sh 重新起一遍，等它跑完，用它的退出码退出；
// line.sh 起的那一份带着 LINE_HELD=1，到这里直接往下跑。所以命令前已经写了 tools/site/line.sh 的也不会排两次。
// 用法：import { lineUp } from './line.mjs'
//   await lineUp('test')     自测：全机同时最多 2 份
//   await lineUp('perf')     量帧率：等渲染、上色、自测都停了、负荷降下来才开始，被插进来就重量
// 不想排：命令前加 LINE=off（只在查问题、确实没有别的活时用）。没有 line.sh（比如只拿了网页那部分）就照原样直接跑。
import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const LINE = join(dirname(fileURLToPath(import.meta.url)), 'line.sh')

export function lineUp(kind) {
  if (process.env.LINE_HELD || process.env.LINE === 'off' || !existsSync(LINE)) return Promise.resolve()
  return new Promise(() => {            // 这一份只负责等，不往下跑：等重新起的那一份跑完就退出
    // 另起一组进程：要停的时候整组一起停，line.sh 正等着的那条命令也会停，位子当场让出来
    const child = spawn(LINE, [kind, process.execPath, ...process.execArgv, ...process.argv.slice(1)], { stdio: 'inherit', detached: true })
    const pass = signal => { try { process.kill(-child.pid, signal) } catch { /* 已经退了 */ } }
    for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(signal, () => pass(signal))
    child.on('error', error => { console.error(`排队：起不来 ${LINE}：${error.message}`); process.exit(2) })
    child.on('exit', (code, signal) => process.exit(code ?? (signal === 'SIGINT' ? 130 : 143)))
  })
}
