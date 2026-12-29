// __代号__ 界面的自测，由 check.mjs 自动找到、一起跑。各家都要过的在 org_checks.mjs，这里只写这一家是谁、画面上的东西怎么找，和它自己特有的几样。
import { standardTests } from './org_checks.mjs'

export const org = {
  id: '__代号__',
  short: '骨架',
  people: 5,
  ties: __线数__,
  hero: '银灰',
  partner: '崖心',
  other: '初雪',
  limits: { open: .08, filed: .12 },
  probe: `{
    link: (v, name) => v.face.get(name).link,
    things: v => [...v.face.keys()].map(name => [name, v.faceBox(name), 'fixed']),
    filed: (v, name) => v.file && v.person === name && v.filed.value === 1,
    progress: v => ({ open: v.open.value, filed: v.filed.value }),
  }`,
}

export const tests = { ...standardTests(org) }
