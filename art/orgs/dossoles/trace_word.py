"""标题“多索雷斯”四个字：官方是活动横幅里“多索雷斯假日”的前四个字。原图每个字只有三十来像素，直接描会糊；
拿几种字体的字形逐个对，用对得最准的那一种的字形，按官方的宽高和字距摆正。对照图 docs/次级势力/多索雷斯/检查/标志_对照_字.png"""
import json,cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
im=cv2.imdecode(np.fromfile('references/near/bolivar/活动预告_夏日嘉年华_02.jpg',np.uint8),1)
K=8; a=cv2.resize(im[90:175,1205:1425],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC).astype(np.float32)
m=((a[:,:,2]>150)&(a[:,:,1]>140)&(a[:,:,0]<120)).astype(np.uint8)
m=cv2.warpAffine(m*255,cv2.getRotationMatrix2D((880,340),-6.9,1),(1760,680))>127
m=m.astype(np.uint8); m[400:]=0
B=[(110,378),(378,652),(652,920),(920,1190)]
def crop(ch):
    ys,xs=np.where(ch); return ch[ys.min():ys.max()+1,xs.min():xs.max()+1],(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
off=[]
for l,r in B:
    q=np.zeros_like(m); q[:,l:r]=m[:,l:r]; n,lab,s,_=cv2.connectedComponentsWithStats(q)
    for j in range(1,n):
        if s[j][4]<260: q[lab==j]=0
    off.append(crop(q))
print([o[1] for o in off])
# 试过苹方、兰亭黑、冬青黑，都不像；官方是思源黑体 Heavy。本机装的更纱黑体出自思源，用它的 Bold 外扩一点，粗细对到官方
import os
from fontTools.ttLib import TTCollection
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely import affinity
from shapely.ops import unary_union
f=TTCollection(os.path.expanduser('~/Library/Fonts/Sarasa-SuperTTC.ttc'),lazy=True).fonts[385]; print(f['name'].getDebugName(4))
gs=f.getGlyphSet();cm=f.getBestCmap()
def glyph(ch):
    pen=DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(pen); cs=[]
    for op,v in pen.value:
        if op=='moveTo': cur=[v[0]]
        elif op=='lineTo': cur.append(v[0])
        elif op=='qCurveTo':
            q=[cur[-1],*v]
            for i in range(1,len(q)-1):
                a0=cur[-1];c0=q[i];e=q[i+1] if i==len(q)-2 else ((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)
                cur+=[((1-t)**2*a0[0]+2*t*(1-t)*c0[0]+t*t*e[0],(1-t)**2*a0[1]+2*t*(1-t)*c0[1]+t*t*e[1]) for t in np.linspace(0,1,7)[1:]]
        elif op in('closePath','endPath'): cs.append(cur)
    area=lambda c:sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(c,c[1:]+c[:1]))/2
    big=np.sign(area(max(cs,key=lambda c:abs(area(c)))))
    g=unary_union([Polygon(c).buffer(0) for c in cs if np.sign(area(c))==big])
    return g.difference(unary_union([Polygon(c).buffer(0) for c in cs if np.sign(area(c))!=big]))
def ras(g,h,w,sub=4):
    b=g.bounds; o=np.zeros((h,w),np.uint8); T=lambda r:np.round(np.c_[(np.array(r.coords)[:,0]-b[0])/(b[2]-b[0])*w,(b[3]-np.array(r.coords)[:,1])/(b[3]-b[1])*h]*16).astype(np.int32)
    for p in sorted(getattr(g,'geoms',[g]),key=lambda p:-p.area):
        cv2.fillPoly(o,[T(p.exterior)],1,shift=4)
        for k in p.interiors: cv2.fillPoly(o,[T(k)],0,shift=4)
    return o>0
G=[glyph(c) for c in '多索雷斯']
def score(by):
    r=[]
    for g,(o,_b),k in zip(G,off,range(4)):
        if k==3: continue                      # “斯”的上沿和旁边的黄底连着，不拿来定粗细
        t=ras(g.buffer(by,join_style=2),*o.shape); r.append((t&(o>0)).sum()/(t|(o>0)).sum())
    return np.mean(r)
sc=[(score(b),b) for b in range(-10,40,3)]; print([ (round(float(a),3),b) for a,b in sc]); by=max(sc)[1]
U=f['head'].unitsPerEm; adv=np.mean([off[1][1][0]-off[0][1][0],off[2][1][0]-off[1][1][0]])     # 字距
size=[(o.shape[0])/((g.buffer(by,join_style=2).bounds[3]-g.buffer(by,join_style=2).bounds[1])) for g,(o,_b) in list(zip(G,off))[:3]]; k=np.mean(size); step=adv/k
print('外扩',by,'字距',step/U)
d='';x=0;parts=[]
for g in G:
    parts.append(affinity.translate(affinity.scale(g.buffer(by,join_style=2),1,-1,origin=(0,0)),x,0)); x+=step
al=unary_union(parts); b=al.bounds; s100=100/(b[3]-b[1])
for p in getattr(al,'geoms',[al]):
    for r in [p.exterior,*p.interiors]:
        c=np.array(r.simplify(1.2).coords)[:-1]; d+='M'+'L'.join(f'{(u-b[0])*s100:.1f} {(v-b[1])*s100:.1f}' for u,v in c)+'Z'
json.dump({'d':d,'size':[round((b[2]-b[0])*s100,1),100]},open('art/orgs/dossoles/word.json','w'))
show=np.zeros((680,1760,3),np.uint8); show[...,0]=show[...,2]=m*255
for g,(o,bb) in zip(G,off):
    y1=max(bb[1],66); h=bb[3]-y1; show[y1:bb[3],bb[0]:bb[2],1]=ras(g.buffer(by,join_style=2),h,bb[2]-bb[0])*255
raw=cv2.warpAffine(a.astype(np.uint8),cv2.getRotationMatrix2D((880,340),-6.9,1),(1760,680))
cv2.imwrite('docs/次级势力/多索雷斯/检查/标志_对照_字.png',np.vstack([raw[:420],show[:420]])); print(len(d))
