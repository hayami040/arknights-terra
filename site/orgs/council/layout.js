// 每样东西摆在哪。大殿、人、家名都站在同一个舞台上：横的 1440×900，竖的 820×1180，整张等比放进窗口、居中，谁也不单独拉宽。
// 大殿的图比舞台大一圈（pad：左 上 右 下），窗口多出来的地方由那一圈填。返回的都是页面像素。
// 位置在 docs/次级势力/三族议会/线框/ 里试出来的，那边的 出图.sh hits、wires 会查谁压着谁。

const STAGES = {
  wide: {
    size: [1440, 900],
    pad: [360, 200, 360, 200],
    // 每个人六边形的中心和半径
    faces: { 初雪: [720, 318, 56], 阿德颂: [584, 336, 39.5], 耶拉: [856, 336, 39.5], 前任大长老: [584, 456, 39.5], 阿克托斯: [452, 404, 54], 古罗: [318, 344, 39.5], 佩尔罗契家老家主: [176, 340, 39.5], 瓦莱丝: [328, 462, 39.5], 雪猎: [188, 484, 39.5], 菈塔托丝: [410, 694, 64], 休露丝: [242, 630, 39.5], 尤卡坦: [98, 646, 39.5], 莫希: [286, 781, 39.5], '卢卡·布朗陶': [551, 776, 39.5], 银灰: [993, 393, 54], 崖心: [1097, 324, 39.5], 切斯特: [1097, 490, 39.5], '奥拉维尔·希瓦艾什': [1259, 329, 39.5], '伊丽莎白·希瓦艾什': [1238, 502, 39.5], 灵知: [1040, 694, 64], 锏: [1215, 651, 39.5], 讯使: [1178, 779, 39.5], 角峰: [1361, 639, 39.5] },
    // 家名：从哪一点起、往哪边排
    titles: { temple: [720, 440, 'middle'], pailrloche: [96, 262, 'left'], silverash: [1344, 262, 'right'], browntail: [60, 574, 'left'], karlan: [1380, 574, 'right'] },
  },
  tall: {
    size: [820, 1180],
    pad: [256, 340, 256, 340],
    faces: { 初雪: [410, 294, 50], 阿德颂: [286, 300, 39.5], 耶拉: [534, 300, 39.5], 前任大长老: [352, 424, 39.5], 阿克托斯: [240, 486, 46], 古罗: [52, 456, 39.5], 佩尔罗契家老家主: [64, 577, 39.5], 瓦莱丝: [158, 626, 39.5], 雪猎: [65, 705, 39.5], 菈塔托丝: [240, 880, 48], 休露丝: [58, 860, 39.5], 尤卡坦: [58, 970, 39.5], 莫希: [160, 1010, 39.5], '卢卡·布朗陶': [266, 1022, 39.5], 银灰: [580, 486, 46], 崖心: [762, 460, 39.5], 切斯特: [652, 652, 39.5], '奥拉维尔·希瓦艾什': [762, 570, 39.5], '伊丽莎白·希瓦艾什': [756, 714, 39.5], 灵知: [580, 880, 48], 锏: [762, 860, 39.5], 讯使: [762, 970, 39.5], 角峰: [660, 1010, 39.5] },
    titles: { temple: [410, 408, 'middle'], pailrloche: [36, 392, 'left'], silverash: [784, 392, 'right'], browntail: [36, 796, 'left'], karlan: [784, 796, 'right'] },
  },
}

export function layoutFor(width, height) {
  const mode = width / height < 1.12 ? 'tall' : 'wide'
  const { size: [w, h], pad, faces, titles } = STAGES[mode]
  const u = Math.min(width / w, height / h)
  const [left, top] = [(width - w * u) / 2, (height - h * u) / 2]
  const place = ([x, y]) => [left + x * u, top + y * u]
  const tall = mode === 'tall'
  const [read, small] = [Math.max(16, Math.round(16 * u)), Math.max(14, Math.round(14 * u))]          // 正文、单子的字号，取整数，一行才排得下整 38 个字
  return {
    mode, u, width, height,
    hall: [left - pad[0] * u, top - pad[1] * u, (w + pad[0] + pad[2]) * u, (h + pad[1] + pad[3]) * u],
    faces: Object.fromEntries(Object.entries(faces).map(([name, [x, y, r]]) => [name, { x: place([x, y])[0], y: place([x, y])[1], r: r * u }])),
    titles: Object.fromEntries(Object.entries(titles).map(([key, [x, y, side]]) => [key, { x: place([x, y])[0], y: place([x, y])[1], side }])),
    // 雪地铺在哪、那枚家徽的图铺在哪（左 上 宽 高），和 out/orgs/council/snow/rects.json 一致
    page: [0, 0, (tall ? 1332 : 2160) * u, (tall ? 1860 : 1300) * u],
    seal: [0, 0, (tall ? 370 : 669) * u, (tall ? 370 : 649) * u],
    // 天窗落下来的那束光：中心、上下、上下各多宽
    shaft: (([x, top, foot, ...wide]) => ({ which: 'shaft', x: place([x, 0])[0], top: place([0, top])[1], foot: place([0, foot])[1], wide: wide.map(w => w * u) }))(tall ? [410, -20, 560, 150, 250] : [720, -20, 660, 185, 330]),
    // 档案：家徽压在哪、头像停在哪、字和单子占哪。档案铺满窗口，从左上角量起
    crest: tall ? { x: 150 * u, y: 150 * u, size: 210 * u } : { x: 270 * u, y: 250 * u, size: 380 * u },
    portrait: tall ? { x: 362 * u, y: 138 * u, r: 72 * u } : { x: 126 * u, y: 582 * u, r: 72 * u },
    who: face => (tall
      ? { left: (face ? 444 : 300) * u, top: 74 * u, width: width - (face ? 444 : 300) * u - 36 * u }
      : { left: (face ? 208 : 64) * u, top: 514 * u, width: (face ? 330 : 440) * u }),
    read, small,
    // 名字那一栏最低写到哪：横窗到窗口底边留一点，竖窗到单子上沿为止
    floor: tall ? 320 * u : height - 28 * u,
    // 介绍和单子一样宽：一行正好 38 个字。上下居中，长到放不下才顶满：关系少的人，字也落在画面中段，不挤在顶上。
    // tallest 是里面的字有多高，under 是名字那一栏写到哪（竖窗里字多时，单子往下让）
    list: (tallest, under) => {
      const [first, last] = tall ? [Math.max(320 * u, under + 24 * u), height - 136] : [64 * u, height - 40 * u]
      const room = last - first
      const high = Math.min(room, tallest)
      const wide = Math.min(tall ? width - 80 * u : width - 672 * u, read * 38 + 16)
      return { left: tall ? (width - wide) / 2 : 640 * u, top: tall ? first : first + (room - high) / 2, width: wide, height: high }
    },
  }
}
