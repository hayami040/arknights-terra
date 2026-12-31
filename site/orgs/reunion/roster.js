// 名册里写什么：左页是他自己（身份、基础档案、介绍），右页是和他有关系的人，自己人在前，整合运动以外的按去哪国归拢。介绍怎么写见 docs/人物档案/做法.md
import { factsOf, foldRows, loadBios, readingOf, storyOf } from '../../js/story.js'
import { arrow, draw, hex, make } from './parts.js'

const BIOS = await loadBios('reunion')

/** 别国在前、人多的国在前，乌萨斯放最后，没写是哪国的再后；一国之内强度 1 在前（数据本来就这么排） */
export function byNation(ties, own) {
  const groups = new Map()
  for (const tie of ties) groups.set(tie.nation, [...(groups.get(tie.nation) ?? []), tie])
  const rank = ([nation, list]) => (!list[0].place ? 2000 : nation === own ? 1000 : 0) - list.length
  return [...groups].sort((a, b) => rank(a) - rank(b)).map(([nation, list]) => [nation, list.sort((a, b) => a.strength - b.strength)])
}

export function fillRoster(view, name, same = false) {
  const { data, pages, layout } = view
  const bio = BIOS[name]
  const read = readingOf('reunion', name, same)
  const person = view.people.get(name)
  const wide = layout.mode === 'wide'
  const row = (who, other, tie, href) => make('a', { ...(href ? { href } : {}), className: tie.strength === 1 ? 'strong' : '', draggable: false }, hex(who), make('b', { textContent: other }), make('span', { textContent: tie.summary }))
  const inside = view.tiesOf(name).map(tie => {
    const other = tie.a === name ? tie.b : tie.a
    const link = row(view.people.get(other), other, tie, view.href({ person: other, file: true }))
    link.append(arrow('go'))
    return make('li', {}, link)
  })
  const outside = data.outside.filter(tie => tie.a === name)
  const beyond = byNation(outside, data.placeName).flatMap(([nation, list], group) => list.map((tie, i) => {
    const link = row(tie.face ? { name: tie.b, face: true } : null, tie.b, tie, tie.place ? view.href({ place: tie.place, person: tie.person ? tie.b : null }) : null)
    link.append(make('i', { textContent: nation }), ...(tie.place ? [arrow('go')] : []))
    const item = make('li', {}, link)
    Object.assign(item.dataset, { group, ...(tie.place ? {} : { nowhere: '' }) })
    return item
  }))
  // 国名只写在每国露出来的第一行，别的行只给读屏听；一国和一国之间空开一点。收起的展开以后重排一遍
  const nameNations = () => {
    let before = null
    for (const item of beyond) {
      const { group } = item.dataset
      item.classList.toggle('first', !item.hidden && before !== null && group !== before)
      if (item.hidden) continue
      item.querySelector('i').className = group === before || 'nowhere' in item.dataset ? 'quiet' : ''
      before = group
    }
  }
  const list = (items, className) => make('ul', { className }, ...items)
  const mine = list(inside, 'inside')
  const others = list(beyond, 'beyond')
  // 九在龙门还有一半关系，那边有自己的一家，这里只给个去处
  const more = name === '九' ? [make('a', { className: 'else', href: '?n=yan&o=lungmen&p=%E4%B9%9D', draggable: false }, make('span', { textContent: '在龙门的关系' }), make('i', { textContent: '炎' }), arrow('go'))] : []
  const place = [person.role, person.now].filter(Boolean)
  const head = make('header', { className: 'who' },
    make('div', { className: 'portrait' }, ...(person.face ? [make('div', { className: 'card', ariaHidden: 'true' }, make('img', { src: new URL('mark-dark.svg', import.meta.url).href, alt: '' }))] : []), make('div', { className: 'photo' }, hex(person, 'hex large'))),
    make('div', { className: 'about' }, make('div', { className: 'title' }, make('h2', { textContent: name, tabIndex: -1 }), ...(person.full !== name ? [make('span', { textContent: person.full })] : [])), ...(place.length ? [make('div', { className: 'place' }, ...place.map(text => make('span', { textContent: text })))] : []), make('p', { textContent: person.why })))
  const story = bio ? [...[factsOf(bio)].filter(Boolean), storyOf(bio, data, BIOS._words)] : []

  const button = (scroller, side) => {
    const it = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
    it.addEventListener('click', () => scroller.scrollBy({ top: (side === 'down' ? .6 : -.6) * scroller.clientHeight, behavior: view.reducedMotion.matches ? 'auto' : 'smooth' }))
    return it
  }
  const scrolling = (className, kept, ...content) => {
    const list = make('div', { className: 'list', tabIndex: -1 }, ...content)
    const box = make('div', { className }, list)
    box.append(button(list, 'up'), button(list, 'down'))
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    list.addEventListener('scroll', () => { if (list.isConnected) read[kept] = list.scrollTop; mark() }, { passive: true })
    return { box, list, mark, back: () => { list.scrollTop = read[kept] ?? 0; mark() } }
  }
  const ties = make('div', { className: 'ties' }, mine, ...(beyond.length ? [others] : []), ...more)
  head.dataset.late = ties.dataset.late = ''
  for (const part of story) part.dataset.late = ''
  const leaves = wide ? [scrolling('page mine', 'top', head, ...story), scrolling('page others', 'right', ties)] : [scrolling('page single', 'top', head, ...story, ties)]
  if (bio) Object.assign(leaves[0].list, { tabIndex: 0, role: 'region', ariaLabel: `${person.full}的档案` })
  pages.replaceChildren(...leaves.map(leaf => leaf.box))

  // 一行放不下就把名字和国名挨近一点。趁还没收起来量
  const spans = [...ties.querySelectorAll('li span')]
  pages.classList.toggle('snug', false)
  nameNations()
  if (spans.some(span => span.scrollWidth > span.clientWidth)) pages.classList.add('snug')

  const settle = () => {
    nameNations()
    // 右页人少：下半页是空的，纸背透过来淡淡一枚标志
    if (wide) leaves[1].box.classList.toggle('sparse', ties.offsetHeight < leaves[1].list.clientHeight * .52)
    for (const leaf of leaves) leaf.mark()
  }
  const fold = bio && foldRows({ rows: [...inside, ...beyond], read, groups: [mine, others], arrow: arrow('go'), opened: settle })
  if (fold) ties.insertBefore(fold, more[0] ?? null)
  settle()
  for (const leaf of leaves) leaf.back()
}
