"""分块量鲜度：盐地、枯草、粉岩、湿滩、城、海各多浓、各占多少。用法 fresh.py iberia [--w 1600] """
import sys,numpy as np,cv2
sys.path.insert(0,'art/near/common'); import nation
L,opt,A=nation.args('x')
from overlay import view
from PIL import Image
from thick import lum
exec(open('art/near/common/compose.py').read().split('def fresh(q):')[1].join(['def fresh(q):','']).split('def save')[0]) if 0 else None
def fresh(q):
    M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]);M2=np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.7827717662,-.808675766]]);c=np.where(q<=.04045,q/12.92,((q+.055)/1.055)**2.4);Q=np.cbrt(c@M1.T)@M2.T;return np.hypot(Q[...,1],Q[...,2])
C=np.asarray(Image.open(L['wdir']/'base.png'),float)/255; Z=np.load(L['wdir']/'render.npz'); D={k:Z[k] for k in('proj','origin','Depth','Position','Object Index')}; W=dict(np.load(L['ground'])); px,at,mx,my=view(D,W); idx=np.round(D['Object Index']).astype(int); f=fresh(C); l=lum(C); own=at('own')>.5; land=idx==1
def p(n,m): print(f'{n:8s} 占全图 {m.mean():5.1%}  鲜度 {f[m].mean():.3f}  亮度 {l[m].mean():.2f}') if m.any() else None
p('海',idx==2); s,a,g,w,r=(at(q) for q in('salt','alk','grass','wet','reef')); o=own&land
p('盐漠',o&(s>.5)); p('盐碱地',o&(a>.5)&(s<=.5)&(w<.5)); p('枯草',o&(g>.4)&(a<=.5)); p('湿滩',o&(w>.5)); p('其余土',o&(a<=.5)&(g<=.4)&(w<=.5)&(s<=.5)); p('礁石',(r>.5)&~own&land); p('邻国',land&~own&(r<=.5))
for n,i in {**{n:10+i for i,n in enumerate(L['cities'])},**{n:20+i for i,n in enumerate(L['hamlets'])}}.items(): p(n,idx==i)
