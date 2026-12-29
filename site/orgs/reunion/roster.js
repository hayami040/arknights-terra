// 名册里写什么：左页是他自己和自己人，右页是整合运动以外的人，按去哪国归拢。
import { arrow, draw, hex, make } from './parts.js'

/** 别国在前、人多的国在前，乌萨斯放最后，没写是哪国的再后；一国之内强度 1 在前（数据本来就这么排） */
export function byNation(ties, own) {
  const groups = new Map()
  for (const tie of ties) groups.set(tie.nation, [...(groups.get(tie.nation) ?? []), tie])
  const rank = ([nation, list]) => (!list[0].place ? 2000 : nation === own ? 1000 : 0) - list.length
  return [...groups].sort((a, b) => rank(a) - rank(b)).map(([nation, list]) => [nation, list.sort((a, b) => a.strength - b.strength)])
}

export function fillRoster(view, name) {
  const { data, pages, layout } = view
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
    // 国名只写在每国第一行，别的行只给读屏听
    link.append(make('i', { textContent: nation, className: i || !tie.place ? 'quiet' : '' }), ...(tie.place ? [arrow('go')] : []))
    return make('li', { className: group && !i ? 'first' : '' }, link)
  }))
  const list = (items, className) => make('ul', { className }, ...items)
  const mine = list(inside, 'inside')
  const others = list(beyond, 'beyond')
  // 九在龙门还有一半关系，那边有自己的一家，这里只给个去处
  const more = name === '九' ? [make('a', { className: 'else', href: '?n=yan&o=lungmen&p=%E4%B9%9D', draggable: false }, make('span', { textContent: '在龙门的关系' }), make('i', { textContent: '炎' }), arrow('go'))] : []
  const place = [person.role, person.now].filter(Boolean)
  const head = make('header', { className: 'who' },
    make('div', { className: 'portrait' }, ...(person.face ? [make('div', { className: 'card', ariaHidden: 'true' }, make('img', { src: new URL('mark-dark.svg', import.meta.url).href, alt: '' }))] : []), make('div', { className: 'photo' }, hex(person, 'hex large'))),
    make('div', { className: 'about' }, make('div', { className: 'title' }, make('h2', { textContent: name, tabIndex: -1 }), ...(person.full !== name ? [make('span', { textContent: person.full })] : [])), ...(place.length ? [make('div', { className: 'place' }, ...place.map(text => make('span', { textContent: text })))] : []), make('p', { textContent: person.why })))
  head.dataset.late = mine.dataset.late = others.dataset.late = ''

  // 行高：人少就松、字大，人多就紧。两页一样高
  const u = layout.u
  const room = layout.file.height
  const headRoom = (wide ? 176 : 170) * Math.max(u, .86) + 28 * u
  const tight = wide ? Math.min((room - headRoom - 24 * u) / Math.max(1, inside.length), (room - 60 * u) / Math.max(1, beyond.length)) : 34 * u
  const height = Math.max(25, Math.min(40 * Math.max(1, u), Math.floor(tight * 2) / 2))
  pages.style.setProperty('--row', `${height}px`)
  pages.style.setProperty('--text', `${Math.max(14, (height > 32 * Math.max(1, u) ? 15 : 14) * u)}px`)

  const button = (scroller, side) => {
    const it = make('button', { className: `more ${side}`, type: 'button', tabIndex: -1, ariaHidden: 'true' }, draw('svg', { viewBox: '0 0 12 8', width: 12, height: 8 }, draw('path', { d: side === 'down' ? 'M1 1.5 6 6.5l5-5' : 'M1 6.5 6 1.5l5 5' })))
    it.addEventListener('click', () => scroller.scrollBy({ top: (side === 'down' ? .6 : -.6) * scroller.clientHeight, behavior: view.reducedMotion.matches ? 'auto' : 'smooth' }))
    return it
  }
  const scrolling = (className, ...content) => {
    const list = make('div', { className: 'list', tabIndex: -1 }, ...content)
    const box = make('div', { className }, list)
    box.append(button(list, 'up'), button(list, 'down'))
    const mark = () => {
      list.toggleAttribute('data-more-above', list.scrollTop > 2)
      list.toggleAttribute('data-more-below', list.scrollTop + list.clientHeight < list.scrollHeight - 2)
    }
    list.addEventListener('scroll', mark, { passive: true })
    return [box, mark]
  }
  const empty = !beyond.length && !more.length
  let marks
  if (wide) {
    const [left, one] = scrolling('page mine', head, mine)
    const [right, two] = scrolling('page others', others, ...more)
    right.classList.toggle('empty', empty)
    pages.replaceChildren(left, right)
    marks = [one, two]
  } else {
    const [only, one] = scrolling('page single', head, mine, ...(beyond.length ? [others] : []), ...more)
    pages.replaceChildren(only)
    marks = [one]
  }
  // 一行放不下就小一号，再不行名字和国名挨近一点
  const spans = [...pages.querySelectorAll('li span')]
  const tooLong = () => spans.some(span => span.scrollWidth > span.clientWidth)
  pages.classList.remove('snug')
  if (tooLong()) pages.style.setProperty('--text', `${Math.max(14, 14 * u)}px`)
  if (tooLong()) pages.classList.add('snug')
  for (const mark of marks) mark()
}
