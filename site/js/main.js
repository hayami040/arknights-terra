// 总管：地址、键盘、点击，把画面（stage）、热点（marks）、线的概括（caption）接起来。

import { setPitch } from './camera.js'
import { placeCaption } from './caption.js'
import { addressOf, Marks, roadName } from './marks.js'
import { Orgs } from './orgs.js'
import { createPainter } from './painter.js'
import { Pictures } from './pictures.js'
import { Places } from './places.js'
import { FAR, Stage } from './stage.js'

const BACK_HIDES_AFTER = 2600        // 鼠标不动多久以后，“回到泰拉”自己隐去（毫秒）
const OPENING_AFTER = 600            // 点了建筑，等这么久图还没齐才写“正在打开”，快的时候不闪一下（毫秒）
const DATA_CACHE = ['localhost', '127.0.0.1'].includes(location.hostname) ? 'no-cache' : 'default'

const main = document.querySelector('main')
const back = document.querySelector('.back')
const caption = document.querySelector('.caption')
const credit = document.querySelector('.credit')
const opening = document.querySelector('.opening')
const [captionText, captionOther] = caption.querySelectorAll('span')
const captionLink = caption.querySelector('a')

const [atlas, orgList, placeList] = await Promise.all(['data/atlas.json', 'data/orgs.json', 'data/places.json'].map(async file => {
  const answer = await fetch(file, { cache: DATA_CACHE, priority: 'high' })      // 本机每次先问一声变了没有；网上走浏览器缓存
  if (!answer.ok) throw new Error(`${answer.status} ${file}`)
  return answer.json()
}))
setPitch(atlas.pitch)

const painter = createPainter(document.querySelector('canvas'), atlas.size)
const pictures = new Pictures(painter, () => stage.wake())
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)')
const stage = new Stage({ atlas, orgs: orgList, painter, pictures, reducedMotion, onRest: arrived, onDive: (inner, camera) => orgs.follow(inner, camera) })
const orgs = new Orgs({ container: document.querySelector('.orgs'), orgs: orgList, stage, reducedMotion, onFail: () => go({ place: wanted.place }) })
const places = new Places({
  container: document.querySelector('.orgs'), nations: placeList, orgs: orgList, stage, reducedMotion,
  onReady: place => marks.addSpots(place),
})
const marks = new Marks({
  container: document.querySelector('.marks'),
  atlas,
  orgs: orgList,
  spots: places,
  onActive: showActive,
  onIntent: place => {
    if (orgList[place]) orgs.warm(place).catch(() => {})
    stage.fetchPictures(place)
    places.fetch(stage.outside(place))
  },
})

// ---------- 地址 ----------

const NOWHERE = { place: FAR, person: null, org: null, file: false, spot: null, sheet: null }

/** 地址里写的是哪一国、谁、推进了哪座建筑、档案打没打开、开着哪座普通建筑的简单档案；不认识的一律当作泰拉 */
function readAddress(search = location.search) {
  const query = new URLSearchParams(search)
  const place = query.get('n')
  if (!place || place === FAR || !Object.hasOwn(atlas.places, place)) return { ...NOWHERE }
  const person = query.get('p')
  const org = query.get('o')
  if (org && Object.hasOwn(orgList, org) && orgList[org].place === place) {
    const file = Boolean(person && query.get('f'))
    return { ...NOWHERE, place, org, person, file, sheet: (file && query.get('s')) || null }
  }
  if (query.get('b') && places.has(place)) return { ...NOWHERE, place, spot: query.get('b') }        // 有没有这一座，数据到了才知道，见 settleSpot()
  return { ...NOWHERE, place, person: atlas.places[place].people.some(p => p.name === person) ? person : null }
}

/** 镜头要停在哪：建筑里面，或者那一国 */
const targetOf = ({ place, org }) => org ?? place
const same = (a, b) => ['place', 'org', 'person', 'file', 'spot', 'sheet'].every(key => a[key] === b[key])

let wanted = readAddress()            // 要去哪、到了以后看谁
let leaving = null                    // 从哪来：退回来时焦点落在这一国、这座建筑（或带你进去的那个人）上
let enteredBy = null
let departed = false                  // 这一串连点里已经有一下带着出发了，见“点”一节
let earlyClick = null                 // 近景已经看得清、镜头还没停稳时点的那一下，停稳了补上

function go({ place, person = null, org = null, file = false, spot = null, sheet = null }) {
  const next = { place, person, org, file, spot, sheet }
  if (same(next, wanted)) return
  departed = targetOf(next) !== targetOf(wanted) || next.spot !== wanted.spot      // 镜头要走、简单档案要开要收，双击的第二下才不算；建筑里面点两下是“再点一次”
  // 同一份档案里换一张：换掉现在这一条历史，不新增，翻过几张再按后退是直接离开档案
  const turning = file && same({ ...next, sheet: wanted.sheet }, wanted)
  history[turning ? 'replaceState' : 'pushState'](null, '', new URL(addressOf(place, person, org, file, spot, sheet), location.href.split('?')[0]))
  follow(next)
}

/** 地址已经是新的了，画面跟过去 */
function follow(next) {
  const samePlace = targetOf(next) === targetOf(wanted)
  const { org, spot } = wanted
  leaving = { place: wanted.place, person: enteredBy, org, spot }
  wanted = next
  enteredBy = next.person
  earlyClick = null
  document.title = titleOf(next)
  const stayed = Boolean(orgs.expected)                 // 上一次说要去的那一家，图还没齐，人没动
  stopWaiting()
  if (next.org && next.org !== orgs.id) return waitFor(next.org, () => depart(next))
  if (stayed && targetOf(next) === stage.place) {      // 不去了，留在原地
    if (next.org) orgs.open(next.org, next)
    else if (!stage.moving) settleSpot()
    return
  }
  if (samePlace) {
    if (next.org) orgs.open(next.org, next)
    else if (!stage.moving) settleSpot()
    return
  }
  depart(next)
}

function depart(next) {
  places.close(true)
  marks.container.inert = false
  const hadFocus = marks.container.contains(document.activeElement)
  marks.clear()
  if (hadFocus) main.focus({ preventScroll: true })     // 热点撤走时焦点别丢到页面外面去
  hideBack()
  credit.classList.remove('shown')
  places.fetch(next.place)
  stage.travel(targetOf(next))
  if (next.org) orgs.open(next.org, next)
  else orgs.close()
}

// ---------- 等图到齐 ----------

let waitTimer = 0
let waitFrame = 0

/** 里面的图齐了再叫 enter：先停在原地，旁边写着正在打开。不然镜头推到底，图没到，只剩一片底色。
    不设最多等多久：网慢时一家要下半分钟到两分钟，到点放行就又是一片底色；不想等的人按 Esc、后退、点别处都能走
    needPush：是否要等推进去的那几档图；直接打开建筑地址时不用推镜头，只等里面自己的文件 */
function waitFor(id, enter, { needPush = true } = {}) {
  const since = performance.now()
  let before = null                    // 这一家以前看过的不算，只数这一次的
  stage.expected = id
  orgs.prepare(id, wanted)             // 先发脚本、数据和样式，再排推进用的大图，避免大图把模块堵在队尾
  if (needPush) stage.fetchPictures(id)
  const nextTick = () => {
    if (document.hidden) waitTimer = setTimeout(look, 50)
    else waitFrame = requestAnimationFrame(look)
  }
  const look = () => {
    waitTimer = 0
    waitFrame = 0
    if (orgs.expected !== id) return
    const { done, asked, all } = orgs.progress(needPush)
    if (asked) before ??= done
    if (all) {
      stopWaiting()
      return enter()
    }
    nextTick()
    if (performance.now() - since < OPENING_AFTER) return
    const [words, count] = opening.children
    if (!opening.classList.contains('shown')) words.textContent = `正在打开${orgList[id].city}`
    count.textContent = asked > before ? `${done - before}/${asked - before}` : ''
    placeOpening()
    opening.classList.add('shown')
  }
  waitTimer = setTimeout(look)
}

function stopWaiting() {
  clearTimeout(waitTimer)
  cancelAnimationFrame(waitFrame)
  waitTimer = 0
  waitFrame = 0
  orgs.forget()
  stage.expected = null
  opening.classList.remove('shown')
}

/** 写在那座建筑的徽记底下；人不在它那张近景上（直接打开的地址）就写在正中 */
function placeOpening() {
  const { place, badge: { at: [x, y], width } } = orgList[orgs.expected]
  const { offsetWidth: wide, offsetHeight: high } = opening
  let [left, top] = [(stage.width - wide) / 2, (stage.height - high) / 2]
  if (stage.place === place && !stage.moving) {
    const frame = stage.frame(place)
    left = x * frame.scale + frame.left - wide / 2
    top = (y + width / 2) * frame.scale + frame.top + 8
  }
  const within = (value, most) => Math.round(Math.max(16, Math.min(most - 16, value)))
  opening.style.transform = `translate(${within(left, stage.width - wide)}px, ${within(top, stage.height - high)}px)`
}

function titleOf({ place, org, spot }) {
  if (org) return `${orgList[org].name}，泰拉`
  if (spot && places.find(place, spot)) return `${places.find(place, spot).name}，泰拉`
  return place === FAR ? '泰拉' : `${atlas.places[place].name}，泰拉`
}

addEventListener('popstate', () => follow(readAddress()))

// ---------- 到了 ----------

let firstArrival = true

function arrived(place) {
  credit.classList.toggle('shown', place === FAR)
  orgs.rested(place)
  if (orgList[place]) {                // 停在建筑里面：这里没有地图的热点，焦点交给里面的界面
    // 直接打开、刷新进来的不给焦点：给了，浏览器会在那个人身上多画一圈框；也不用先下几兆推进动画图，打开以后再趁空备着退出用
    if (firstArrival) waitFor(place, () => orgs.open(place, wanted, true).then(() => {
      orgs.maybeEnter()
      setTimeout(() => { if (stage.place === place && !stage.moving) stage.fetchPictures(place) }, 2200)
    }), { needPush: false })
    else orgs.current?.view.focus()
    firstArrival = false
    return
  }
  marks.build(place)
  marks.arrange(stage.frame(place))
  if (place !== FAR) revealBack()
  if (wanted.spot) settleSpot(firstArrival)
  else if (!firstArrival || wanted.person) focusArrival()
  firstArrival = false
  replayEarlyClick()
}

function revealBack() {
  back.hidden = false
  placeBack()
  showBack()
}

/** 镜头停在近景上：该打开哪座普通建筑的简单档案，还是都收着。instant：直接打开的地址，不演 */
async function settleSpot(instant = false) {
  const { place, spot } = wanted
  if (spot) {
    await places.fetch(place)?.catch(() => {})
    if (wanted.spot !== spot || wanted.place !== place || stage.moving) return      // 取的路上又改主意了
    if (places.find(place, spot)) {
      marks.rest()
      marks.container.inert = true
      hideBack()
      places.open(place, spot, instant)
      document.title = titleOf(wanted)
      return
    }
    wanted = { ...wanted, spot: null }           // 没有这一座（或者它接了次级势力）：当作只到这一国
    history.replaceState(null, '', new URL(addressOf(place), location.href.split('?')[0]))
  }
  if (places.close(false, () => {
    if (!wanted.spot && !wanted.org && wanted.place !== FAR && !stage.moving) revealBack()
  })) {
    marks.container.inert = false
  }
  focusArrival()
}

function focusArrival() {
  const target = marks.elementFor(wanted.place === FAR ? { ...leaving, org: null, spot: null } : { person: wanted.person, org: wanted.person ? null : leaving?.org, spot: wanted.person ? null : leaving?.spot })
  target?.focus({ preventScroll: true })
  marks.refresh()                     // 网页窗口不在最前面时浏览器不报“得到焦点”，自己看一眼
}

// ---------- 指到谁 ----------

function showActive(mark, point) {
  stage.setGlow(mark?.kind === 'nation' ? mark.path : null)
  stage.setFocus(mark?.names ?? null)
  if (mark?.kind === 'tie') showCaption(mark.tie, point)
  else caption.classList.remove('shown')
}

/** 一条线在图上的点（路径都是“M点L点L点”，点很密） */
const pointsOf = tie => tie.path.slice(1).split('L').map(p => p.split(' ').map(Number))

function showCaption(tie, point) {
  const own = atlas.places[stage.place]
  const { scale, left, top } = stage.frame(stage.place)
  const room = 6                      // 离头像和别的字至少空这么多
  const toScreen = box => [box[0] * scale + left - room, box[1] * scale + top - room, box[2] * scale + left + room, box[3] * scale + top + room]
  const points = pointsOf(tie).map(([x, y]) => [x * scale + left, y * scale + top])

  captionText.textContent = tie.summary
  // 朝画外的线，另一头是谁画面上看不见，要写出来；他有自己的近景就能顺着走过去
  captionOther.hidden = !tie.fade || Boolean(tie.home)
  captionOther.textContent = `对方是${tie.b}`
  captionLink.hidden = !tie.home
  if (tie.home) {
    captionLink.href = addressOf(tie.home, tie.b)
    captionLink.textContent = roadName(tie, atlas)
  }
  const avoid = [
    ...own.people.flatMap(p => [{ box: toScreen(p.head), cost: 8 }, { box: toScreen(p.label), cost: 5 }]),
    ...own.texts.map(box => ({ box: toScreen(box), cost: 5 })),
    ...own.cities.map(box => ({ box: toScreen(box), cost: 1 })),
  ]
  for (const words of [back, credit].filter(it => it.checkVisibility({ visibilityProperty: true }))) {
    const { left: l, top: t, right: r, bottom: b } = words.getBoundingClientRect()
    avoid.push({ box: [l, t, r, b], cost: 5 })
  }
  const spot = placeCaption({
    points, avoid, near: point, size: [caption.offsetWidth, caption.offsetHeight], view: [stage.width, stage.height],
  })
  caption.style.transform = `translate(${Math.round(spot.left)}px, ${Math.round(spot.top)}px)`
  caption.classList.add('shown')
}

// 鼠标可以从线上走到字上去点
caption.addEventListener('pointerenter', () => marks.hold())
caption.addEventListener('pointerleave', () => marks.release())
// 按下时别把焦点从线上抢走：线一灭字就跟着没了，慢一点松手就点不到
caption.addEventListener('mousedown', event => event.preventDefault())

// ---------- 点 ----------

const opensElsewhere = event => event.metaKey || event.ctrlKey || event.shiftKey || event.altKey

// 按下那一刻是什么样：触屏点下去浏览器会先给焦点，等到 click 时已经分不清线、按钮是不是刚亮的
let press = { touch: false, active: null, backShown: false }
addEventListener('pointerdown', event => {
  press = { touch: event.pointerType === 'touch', active: marks.active, backShown: back.classList.contains('shown') }
}, true)

// 双击的第二下：第一下已经带着出发了，不管到没到都不算。按下时也要拦，浏览器在那一刻就把焦点拿走了
addEventListener('mousedown', event => {
  if (event.detail <= 1) departed = false
  else if (departed) event.preventDefault()
}, true)

// 国家、人、线都是链接，浏览器默认能拖出一个网址来
main.addEventListener('dragstart', event => event.preventDefault())

addEventListener('click', event => {
  if (event.defaultPrevented || opensElsewhere(event)) return
  if (event.detail > 1 && departed) return event.preventDefault()
  if (places.contains(event.target)) return clickInSpot(event)
  const inOrg = orgs.container.contains(event.target)
  if (inOrg) return clickInOrg(event)
  if (stage.moving) return clickMidway(event)
  const mark = marks.markAt(event.target)
  if (mark?.kind === 'tie' && stage.place === FAR && event.detail) return clickFarTie(event, mark)
  const link = event.target.closest('a[href]')
  if (link) {
    event.preventDefault()
    // 触屏点在“回到泰拉”隐去的地方：这一下只让它出现
    if (link === back && press.touch && !press.backShown && event.detail) return
    // 触屏点一条朝画外的线：第一下先看清写的是什么，再点一下（或点那行字）才走
    const firstTouch = press.touch && mark?.kind === 'tie' && press.active !== mark
    if (firstTouch) return link.focus({ preventScroll: true })
    return go(readAddress(link.search))
  }
  if (mark) return mark.element.focus({ preventScroll: true })    // Safari 点按钮不给焦点
  if (caption.contains(event.target)) return
  if (!marks.container.contains(document.activeElement)) return
  document.activeElement.blur()
})

/** 建筑里面：链接照走；点在空处，从这个人退回全图 */
function clickInOrg(event) {
  const link = event.target.closest('a[href]')
  if (link) {
    event.preventDefault()
    return go(readAddress(link.search))
  }
  if (event.target.closest('button, .file') || !wanted.person || wanted.file) return
  go({ place: wanted.place, org: wanted.org })
}

/** 普通建筑的简单档案里：链接照走；点在字和按钮以外的空处，收起来 */
function clickInSpot(event) {
  const link = event.target.closest('a[href]')
  if (link) {
    event.preventDefault()
    return go(readAddress(link.search))
  }
  if (!event.target.closest('article, nav, button')) go({ place: wanted.place })
}

/** 半路上点一下：点中另一国就改去那里，点在空处不管 */
function clickMidway(event) {
  event.preventDefault()
  if (event.detail !== 1 || stage.diving) return
  if (stage.leavingCovers) return      // 正要离开的近景还盖着，底下是哪一国看不见
  // 近景已经盖住远景：点的是近景里的东西，不是底下看不见的那一国
  if (stage.nearCovers) earlyClick = [event.clientX, event.clientY]
  else enterNationAt(event)
}

/** 停稳、热点搭好以后，把早点的那一下补上 */
function replayEarlyClick() {
  if (!earlyClick) return
  const [clientX, clientY] = earlyClick
  earlyClick = null
  const mark = marks.markAt(document.elementFromPoint(clientX, clientY))
  mark?.element.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX, clientY, detail: 1 }))
}

const probe = document.createElement('canvas').getContext('2d')
const areas = atlas.places[FAR].nations.map(nation => ({ id: nation.id, path: new Path2D(nation.area) }))

/** 屏幕上这一点底下是哪一国；海里是 undefined */
function nationAt({ clientX, clientY }) {
  const at = stage.screenToFar(clientX, clientY)
  return at ? areas.find(({ path }) => probe.isPointInPath(path, ...at))?.id : undefined
}

function enterNationAt(event) {
  const place = nationAt(event)
  if (place && place !== wanted.place) go({ place })      // 正要去的就是这一国，别把“看谁”冲掉
}

/** 远景里的关系线压在国土上面，点到线时算点它底下那一国；触屏点在海上的那一段，出这条线的概括 */
function clickFarTie(event, mark) {
  if (nationAt(event)) enterNationAt(event)
  else if (press.touch) marks.pin(mark)
}

addEventListener('keydown', event => {
  if (event.key !== 'Escape' || wanted.place === FAR) return
  // 一次退一层：档案 → 这个人的关系 → 全图 → 近景 → 泰拉；普通建筑的简单档案 → 近景
  const { place, org, person, file, spot } = wanted
  if (spot) go({ place })
  else if (file) go({ place, org, person })
  else if (org && person) go({ place, org })
  else if (org) go({ place })
  else go({ place: FAR })
})

// ---------- “回到泰拉” ----------

let backTimer = 0

function showBack() {
  if (back.hidden) return
  back.classList.add('shown')
  clearTimeout(backTimer)
  backTimer = setTimeout(() => back.matches(':hover') || back.classList.remove('shown'), BACK_HIDES_AFTER)
}

function hideBack() {
  clearTimeout(backTimer)
  back.classList.remove('shown')
  back.hidden = true
}

/** 放在四个角里最空的一个：各国的标题、头像位置不同。它有底色，能不盖住关系线就不盖 */
function placeBack() {
  const own = atlas.places[stage.place]
  const { scale, left, top } = stage.frame(stage.place)
  const badges = Object.values(orgList).filter(org => org.place === stage.place).map(({ label, badge: { at: [x, y], width } }) => [Math.min(label[0], x - width / 2), label[1], Math.max(label[2], x + width / 2), y + width / 2])
  const boxes = [...own.texts, ...badges, ...own.people.flatMap(p => [p.head, p.label])]
  const width = (back.offsetWidth + 40) / scale
  const height = (back.offsetHeight + 32) / scale
  const [viewLeft, viewTop, viewRight, viewBottom] = [-left, -top, stage.width - left, stage.height - top].map(v => v / scale)
  const corners = {
    'left top': [viewLeft, viewTop], 'right top': [viewRight - width, viewTop],
    'left bottom': [viewLeft, viewBottom - height], 'right bottom': [viewRight - width, viewBottom - height],
  }
  const free = Object.entries(corners).filter(([, [x, y]]) =>
    boxes.every(([l, t, r, b]) => r < x || l > x + width || b < y || t > y + height))
  const points = own.ties.flatMap(tie => pointsOf(tie))
  const clear = free.find(([, [x, y]]) => !points.some(([px, py]) => px > x && px < x + width && py > y && py < y + height))
  back.dataset.corner = (clear ?? free[0])?.[0] ?? 'left top'
}

for (const type of ['pointermove', 'pointerdown', 'keydown']) {
  addEventListener(type, () => stage.moving || showBack(), { passive: true })
}

// ---------- 开始 ----------

let lastSize = ''

function resize() {
  const size = `${main.clientWidth}x${main.clientHeight}@${devicePixelRatio || 1}`
  if (size === lastSize) return        // ResizeObserver 刚挂上会马上报一次同样的尺寸，不重复重算和取图
  lastSize = size
  earlyClick = null                    // 图挪了位置，记着的那一点对不上了，宁可不补
  stage.resize(main.clientWidth, main.clientHeight)
  orgs.resize()
  places.resize()
  if (!stage.moving && marks.place) {
    marks.arrange(stage.frame(stage.place))
    if (stage.place !== FAR && !back.hidden) placeBack()
    if (marks.active?.kind === 'tie') showCaption(marks.active.tie)      // 字跟着线重新摆
    if (opening.classList.contains('shown')) placeOpening()
  }
}

/** 窗口挪到清晰度不同的屏幕上，大小没变，也要重算画布 */
function watchDensity() {
  matchMedia(`(resolution: ${devicePixelRatio}dppx)`).addEventListener('change', () => {
    resize()
    watchDensity()
  }, { once: true })
}

document.title = titleOf(wanted)
resize()
if (!wanted.org) {
  if (wanted.place !== FAR) stage.fetchPictures(wanted.place)      // 进近景地址时，地图底图和普通建筑清单并发取
  await places.fetch(wanted.place)?.catch(() => {})                // 直接打开近景的地址：先有数据，热点才一次搭齐
}
stage.jump(targetOf(wanted))
new ResizeObserver(resize).observe(main)
watchDensity()

// 给 tools/site 里的自测脚本用
window.terra = { atlas, stage, marks, pictures, painter, orgs, places }
