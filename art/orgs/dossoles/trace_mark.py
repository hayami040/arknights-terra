"""“锚加 DOSSOLES”的矢量。照假日宣传片 0:38.2 那张 430 像素宽的正面白图量，不是直接描边：
圆环是两个同心圆；锚左右对称，转正后取左右平均再描；字是 Impact 的字形逐个对到位；圆环和底下的浪都是“圆减去字和锚外扩一圈”。
在项目文件夹里跑：uv run --no-project --python 3.12 --with pillow --with numpy --with opencv-python-headless --with potracer --with shapely --with fonttools --with scipy python -I art/orgs/dossoles/trace_mark.py
出 art/orgs/dossoles/mark.json（两段路径）、site/orgs/dossoles/badge.svg、docs/次级势力/多索雷斯/检查/标志_对照_锚.png"""
import json, cv2, numpy as np, potrace
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.optimize import minimize
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
img=cv2.imread('references/orgs/dossoles/pv/假日_原尺寸_锚两张_榜单_路线图.jpg'); a=img[160:820,640:1280]
K=4; w=cv2.resize(a.min(2).astype(np.float32),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); m=cv2.GaussianBlur(w,(0,0),K*.5)>150
OX,OY=56.0,185.7            # 标志左上角在裁图里的位置；下面的坐标都从它算
C,Ro,Ri,GAP=(234.3,215.2),215.2,157.0,13.6
def raster(g,scale=K,size=(660,640)):
    out=np.zeros((size[0]*scale,size[1]*scale),np.uint8)
    for p in sorted(getattr(g,'geoms',[g]),key=lambda p:-p.area):
        if p.is_empty: continue
        f=lambda r:np.round((np.array(r.coords)+[OX,OY])*scale*16).astype(np.int32)
        cv2.fillPoly(out,[f(p.exterior)],255,shift=4)
        for h in p.interiors: cv2.fillPoly(out,[f(h)],0,shift=4)
    return out>0
# ---- 锚
n,l,s,_=cv2.connectedComponentsWithStats(m.astype('uint8'))
at=lambda x,y:l[int((y+OY)*K),int((x+OX)*K)]
A=(l==at(245,147)).astype(np.float32)
ring=np.array([347.0,49.0])
def upright(ang,cx,cy,off):
    M=cv2.getRotationMatrix2D(((cx+OX)*K,(cy+OY)*K),ang,1); M[:,2]+=[1000-(cx+OX)*K+off,400-(cy+OY)*K]; return M
def lop(p):
    M=upright(p[0],347+p[1],49,0); q=cv2.warpAffine(A,M,(2000,2200)); return ((q[:,1:]-q[:,1:][:,::-1])**2).mean()
best=min(((lop((g,d)),g,d) for g in np.arange(40,52,.5) for d in np.arange(-3,3.1,1)),key=lambda t:t[0])
print('锚的轴',best)
r=minimize(lop,[best[1],best[2]],method='Nelder-Mead',options=dict(xatol=.02,fatol=1e-9)); ang,dx=r.x; print('细调',r.x,r.fun)
M=upright(ang,347+dx,49,0); q=cv2.warpAffine(A,M,(2000,2200)); q[:,1:]=(q[:,1:]+q[:,1:][:,::-1])/2
q=cv2.GaussianBlur(q,(0,0),K*1.1)>.5; q[:, :1000]=q[:,1001:][:,::-1][:, :1000][:, -1000:] if False else q[:,:1000]
def polys(mask,tol,step=10):
    out=[]
    for c in potrace.Bitmap(mask).trace(turdsize=200,alphamax=1.1,opttolerance=tol):
        pts=[(c.start_point.x,c.start_point.y)]
        for g in c.segments:
            p0=np.array(pts[-1])
            if g.is_corner: pts+= [(g.c.x,g.c.y),(g.end_point.x,g.end_point.y)]
            else:
                c1,c2,e=[np.array((v.x,v.y)) for v in (g.c1,g.c2,g.end_point)]
                pts+=[tuple((1-t)**3*p0+3*t*(1-t)**2*c1+3*t*t*(1-t)*c2+t**3*e) for t in np.linspace(0,1,step+1)[1:]]
        out.append(Polygon(pts).buffer(0))
    out.sort(key=lambda p:-p.area); g=out[0]
    for p in out[1:]: g=g.difference(p) if g.contains(p.representative_point()) else g.union(p)
    return g
g=polys(~q,8)               # 这个库把 0 当墨
inv=cv2.invertAffineTransform(M); G=affinity.affine_transform(g,[inv[0,0],inv[0,1],inv[1,0],inv[1,1],inv[0,2],inv[1,2]]); G=affinity.translate(affinity.scale(G,1/K,1/K,origin=(0,0)),-OX,-OY)
G=max(getattr(G,'geoms',[G]),key=lambda p:p.area)
rc=np.array([347+dx,49]); G=G.union(Point(rc).buffer(43.2,64)).difference(Point(rc).buffer(23,64)).union(Point(rc).buffer(9.4,64))
# ---- 字
F=TTFont('/System/Library/Fonts/Supplemental/Impact.ttf'); gs=F.getGlyphSet(); cm=F.getBestCmap()
def glyph(ch):
    pen=DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(pen); cs=[];cur=[]
    for op,args in pen.value:
        if op=='moveTo': cur=[args[0]]
        elif op=='lineTo': cur.append(args[0])
        elif op=='qCurveTo':
            pts=[cur[-1],*args]; 
            for i in range(1,len(pts)-1):
                p0=cur[-1]; c0=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                cur+=[((1-t)**2*p0[0]+2*t*(1-t)*c0[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*c0[1]+t*t*e[1]) for t in np.linspace(0,1,9)[1:]]
        elif op in('closePath','endPath'): cs.append(Polygon(cur).buffer(0))
    cs.sort(key=lambda p:-p.area); g=cs[0]
    for p in cs[1:]: g=g.symmetric_difference(p)
    return g
edges=[0,61.5,65.5,127,128.5,188.5,189.5,250,252,313.8,318,361,361,408,407,468]       # 每个字的左右，量的
letters=[]
target=m.astype(np.uint8)
for i,ch in enumerate('DOSSOLES'):
    g=glyph(ch); b=g.bounds; L0,R0=edges[2*i],edges[2*i+1]; T0,B0=(295,401.5) if ch in 'OS' else (297.4,400)
    def put(p): return affinity.translate(affinity.scale(g,(p[1]-p[0])/(b[2]-b[0]),-(p[3]-p[2])/(b[3]-b[1]),origin=(b[0],b[3])),p[0]-b[0],p[2]-b[3])
    win=np.s_[int((285+OY)*K):int((410+OY)*K),int((L0-3+OX)*K):int((R0+3+OX)*K)]
    cost=lambda p:np.mean(raster(put(p))[win]!=(target[win]>0))
    p=[L0,R0,T0,B0]
    if ch!='D':
        for st in(1.5,.7,.35):
            for k in range(4):
                p[k]=min((cost([*p[:k],v,*p[k+1:]]),v) for v in np.arange(p[k]-2*st,p[k]+2.01*st,st))[1]
    letters.append(put(p)); print(ch,[round(float(v),1) for v in p],'不同 %.1f%%'%(cost(p)*100))
letters=unary_union(letters)
# ---- 圆
hole=unary_union([G,letters]).buffer(GAP,16)
disc=Point(C).buffer(Ro,128)
ringp=disc.difference(Point(C).buffer(Ri,128)).intersection(box(-9,-9,999,300)).difference(hole)
wave=disc.intersection(box(-9,398,999,999)).difference(letters.buffer(11.4,16))
big=lambda g,t:unary_union([p for p in getattr(g,'geoms',[g]) if p.area>t])
ringp,wave=big(ringp,300),big(wave,300)
def d(g):
    o=''
    for p in sorted(getattr(g,'geoms',[g]),key=lambda p:-p.area):
        for r in [p.exterior,*p.interiors]:
            c=np.array(r.simplify(.12).coords)[:-1]; o+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in c)+'Z'
    return o
full=[ringp,G,letters,wave]; W,H=468,431
json.dump({'full':''.join(map(d,full)),'anchor':d(ringp)+d(G),'print':d(G),'word':d(letters),'size':[W,H]},open('art/orgs/dossoles/mark.json','w'))
mine=raster(unary_union(full),K); ref=m.copy(); ref[:int((OY-3)*K)]=0; ref[int((436+OY)*K):]=0
show=np.stack([np.where(ref,255,0),np.where(mine,255,0),np.where(ref,255,0)],-1).astype('uint8')
cv2.imwrite('docs/次级势力/多索雷斯/检查/标志_对照_锚.png',np.hstack([cv2.resize(a,None,fx=2,fy=2),cv2.resize(show,(1280,1320),interpolation=cv2.INTER_AREA)]))
dist=cv2.distanceTransform((~cv2.Canny((ref*255).astype('uint8'),50,150).astype(bool)).astype('uint8'),cv2.DIST_L2,5)/K
e=cv2.Canny((mine*255).astype('uint8'),50,150)>0; e[:, :int((66+OX)*K)][int((290+OY)*K):]=0     # D 被绿条压着，不算
D=dist[e]; print('边差：中位 %.2f，九成五 %.2f，最大 %.1f 像素'%(np.median(D),np.quantile(D,.95),D.max()),'路径长',len(json.load(open('art/orgs/dossoles/mark.json'))['full']))
# ---- 近景名字底下的徽记
import pathlib
b=json.load(open('art/orgs/dossoles/mark.json'))
pathlib.Path('site/orgs/dossoles/badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><path fill="#f6eedd" fill-rule="evenodd" d="{b["full"]}"/></svg>\n')
