// 建筑档案交给外壳（site/js/places.js）的两样东西：近景上的提示、档案的画面。约定写在 docs/次级势力/加一家要动什么.md。
//   placeMark(建筑, 地址, [图宽, 图高])   近景上的热点，一个真链接，见 marks.js
//   mount({ root, data, href, frame, picture, reducedMotion })   档案的画面，见 view.js；怎么摆在 layout.js

export { placeMark } from './marks.js'
export { mount } from './view.js'
