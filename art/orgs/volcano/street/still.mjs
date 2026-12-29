// 静帧：底图上叠头像、名字、灯串、标题，和网页里将来的样子一样。用法：
//   node art/orgs/volcano/street/still.mjs 底图 输出.png                        首屏
//   node art/orgs/volcano/street/still.mjs 底图 输出.png 锡兰 [沙漏]             点了锡兰；再写一个名字，就是指着他俩那串灯，挂出那句话
import { readFileSync, writeFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { closeBrowser, openPage } from '../../../../tools/site/browser.mjs'
import { LOGOS } from '../../../../site/orgs/volcano/logos.js'
const here = new URL('./', import.meta.url), site = new URL('../../../../site/', import.meta.url), json = f => JSON.parse(readFileSync(f)), [,, back, out, who, other] = process.argv
const seats = json(new URL('seats.json', here)), ropes = json(new URL('ropes.json', here)), data = json(new URL('data/orgs/volcano.json', site)), people = Object.fromEntries(data.people.map(p => [p.name, p]))
const near = new Set(who ? [who, ...data.ties.filter(t => t.a === who || t.b === who).flatMap(t => [t.a, t.b])] : Object.keys(seats)), uri = (f, type) => `data:${type};base64,${readFileSync(f).toString('base64')}`
const BLANK = { city: '#a92b39', bar: '#f6e6cf', street: '#f6e6cf' }, SPOT = { city: [26, 32.5, 48, 41.3], bar: [12.5, 20, 75, 75], street: [12, 19.5, 76, 76] }
const logo = (n, [x, y, w, h]) => `<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="${LOGOS[n].box.join(' ')}" color="#f7ecda">${LOGOS[n].body}</svg>`
const sign = (n, i) => {
  const q = seats[n], p = people[n], [x, y] = q.at, mark = data.sections[p.section].mark, H = 'M50 0 100 28.8V86.2L50 115 0 86.2V28.8Z', s = q.r / 57.5
  return `<div class="sign ${near.has(n) ? '' : 'off'} ${n === who ? 'me' : ''}" style="left:${x}px;top:${y}px"><svg class="hex" viewBox="0 0 100 115" width="${100 * s}" height="${115 * s}"><clipPath id="c${i}"><path d="${H}"/></clipPath><g clip-path="url(#c${i})"><rect width="100" height="115" fill="${p.face ? '#7d2430' : BLANK[mark]}"/>${p.face ? `<image href="${uri(new URL(`orgs/volcano/people/${n}.webp`, site), 'image/webp')}" x="-3" y="4.5" width="106" height="106"/>` : logo(mark, SPOT[mark])}</g></svg>
  <p style="top:${q.r + 6}px;width:${q.w}px;height:${q.h - 2}px"><b>${n}</b><span>${n === who ? '档案 ›' : p.role}</span></p></div>`
}
const page = await openPage({ width: 1440, height: 900, density: 2 })
const tie = other && data.ties.find(t => [t.a, t.b].includes(who) && [t.a, t.b].includes(other))
writeFileSync(new URL(`../../../../out/orgs/volcano/street/still_${process.pid}.html`, import.meta.url), `<!doctype html><html lang="zh"><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}body{width:1440px;height:900px;overflow:hidden;font:400 14px/1.5 "PingFang SC",sans-serif;-webkit-font-smoothing:antialiased;color:#2b1819;position:relative;background:url("${pathToFileURL(resolve(back))}") 0 0/1440px 900px}
canvas{position:absolute;inset:0;width:1440px;height:900px}.sign{position:absolute}.hex{position:absolute;transform:translate(-50%,-50%);display:block}.sign p{position:absolute;left:0;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;justify-content:center}.sign b{font-size:16px;line-height:19px;font-weight:600;white-space:nowrap}.sign span{font-size:12px;line-height:16px;white-space:nowrap;color:#6a4a43}
.off .hex{filter:brightness(.42) saturate(.7)}.off b{color:#d9c3c8;font-weight:500}.off span{color:#b397a3}.me span{color:#a81f2c;font-weight:600}
h1{position:absolute;left:44px;top:36px;display:flex;align-items:center;gap:14px;font-size:30px;font-weight:700;line-height:1;color:#fff;text-shadow:0 1px 10px rgba(12,24,70,.45)}h1 svg{width:50px;height:43px;filter:drop-shadow(0 1px 6px rgba(12,24,70,.4))}
.leave{position:absolute;left:36px;top:862px;font-size:14px;line-height:24px;color:${who ? '#ffe9dc' : '#4a2f2a'};${who ? 'text-shadow:0 1px 6px rgba(30,8,40,.7)' : ''}}
.say{position:absolute;transform:translate(-50%,0);padding:9px 16px 10px;background:#fff1d6;border-radius:6px;text-align:center;box-shadow:0 0 0 2px #2c2428,0 8px 24px rgba(20,4,40,.45);color:#2b1819}.say b{display:block;font-size:12px;font-weight:500;color:#6a4a43}.say i{position:absolute;top:-13px;width:1.5px;height:13px;background:#2c2428}
</style>${Object.keys(seats).map(sign).join('')}<canvas width="2880" height="1800"></canvas><h1><svg viewBox="${LOGOS.city.box.join(' ')}">${LOGOS.city.body}</svg>新汐斯塔</h1><div class="leave">‹ 回到汐斯塔</div>
<script>const seats=${JSON.stringify(seats)},ropes=${JSON.stringify(ropes)},who=${JSON.stringify(who ?? null)},other=${JSON.stringify(other ?? null)},tie=${JSON.stringify(tie ?? null)};
const g=document.querySelector('canvas').getContext('2d');g.scale(2,2);
const rope=q=>{const L=Math.hypot(q.q[0]-q.p[0],q.q[1]-q.p[1]);return t=>[q.p[0]+(q.q[0]-q.p[0])*t,q.p[1]+(q.q[1]-q.p[1])*t+q.sag*L*4*t*(1-t)]};
if(who)for(const q of ropes.filter(q=>q.a===who||q.b===who)){const f=rope(q),N=120,P=Array.from({length:N+1},(_,i)=>f(i/N)),hot=!other||q.a===other||q.b===other,strong=q.s===1;let L=0;const D=[0];for(let i=1;i<=N;i++)D.push(L+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));
  g.globalAlpha=hot?1:.45;g.lineCap='round';g.beginPath();P.forEach((p,i)=>i?g.lineTo(...p):g.moveTo(...p));g.strokeStyle='#22121f';g.lineWidth=strong?2.2:1.6;g.stroke();for(const p of[P[0],P[N]]){g.beginPath();g.arc(p[0],p[1],2.6,0,7);g.fillStyle='#22121f';g.fill()}
  const gap=strong?12:15,r=strong?3.1:2.1,n=Math.max(2,Math.round(L/gap));for(let i=0,k=0;i<n;i++){const d=(i+.5)*L/n;while(D[k+1]<d)k++;const t=(d-D[k])/(D[k+1]-D[k]),x=P[k][0]+(P[k+1][0]-P[k][0])*t,y=P[k][1]+(P[k+1][1]-P[k][1])*t+r+1.6;
    g.globalCompositeOperation='lighter';const R=strong?17:11,s=g.createRadialGradient(x,y,0,x,y,R);s.addColorStop(0,'rgba(255,190,96,'+(strong?.55:.42)+')');s.addColorStop(.35,'rgba(255,150,80,.16)');s.addColorStop(1,'rgba(255,130,80,0)');g.fillStyle=s;g.fillRect(x-R,y-R,2*R,2*R);g.globalCompositeOperation='source-over';g.fillStyle='#22121f';g.fillRect(x-1,y-r-1.6,2,2.4);g.beginPath();g.ellipse(x,y,r*.86,r*1.08,0,0,7);g.fillStyle='#ffd27a';g.fill();g.beginPath();g.arc(x,y+r*.1,r*.56,0,7);g.fillStyle='#fffaf0';g.fill()}
  g.globalAlpha=1;if(tie&&hot){const e=document.createElement('div');e.className='say';e.innerHTML='<i></i><i></i><b>'+tie.a+'和'+tie.b+'</b>'+tie.summary;document.body.append(e);const w=e.offsetWidth,h=e.offsetHeight;let best=null;
    for(let i=15;i<=105;i++){const p=P[i],x=Math.min(1440-w/2-20,Math.max(w/2+20,p[0])),top=Math.max(...P.filter(v=>Math.abs(v[0]-x)<w/2+4).map(v=>v[1]))+15,box=[x-w/2-8,top-4,x+w/2+8,top+h+8];let c=Math.abs(i-60)*.4+(top-p[1])*.6;for(const n in seats){const s=seats[n],r=[s.at[0]-Math.max(s.w/2,s.r),s.at[1]-s.r-4,s.at[0]+Math.max(s.w/2,s.r),s.at[1]+s.r+50];c+=Math.max(0,Math.min(box[2],r[2])-Math.max(box[0],r[0]))*Math.max(0,Math.min(box[3],r[3])-Math.max(box[1],r[1]))*.2}if(!best||c<best.c)best={c,x,top}}
    e.style.left=best.x+'px';e.style.top=best.top+'px';[...e.querySelectorAll('i')].forEach((v,k)=>{const at=best.x-w/2+w*(k?.86:.14),y=P.reduce((a,b)=>Math.abs(b[0]-at)<Math.abs(a[0]-at)?b:a)[1];v.style.left=(k?86:14)+'%';v.style.height=best.top-y+'px';v.style.top=y-best.top+'px'});document.body.append(e)}}
</script></html>`)
await page.send('Page.navigate', { url: new URL(`../../../../out/orgs/volcano/street/still_${process.pid}.html`, import.meta.url).href }); await new Promise(d => setTimeout(d, 900)); await page.shot(resolve(out)); await new Promise(d => setTimeout(d, 250)); await page.shot(resolve(out)); if (page.problems.length) console.log(page.problems.join('\n')); await page.close(); await closeBrowser(); console.log('好了', out)
