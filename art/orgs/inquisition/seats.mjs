// 把 site/orgs/inquisition/layout.js 里的坐标写成 json，给 hall.py 用。node art/orgs/inquisition/seats.mjs
import { writeFileSync } from 'node:fs'
import { HALLS } from '../../../site/orgs/inquisition/layout.js'
writeFileSync(new URL('_seats.json', import.meta.url), JSON.stringify(HALLS))
