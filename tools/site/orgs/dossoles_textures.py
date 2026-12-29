"""青蓝印花布、海面网点板。
  cloth.webp   布：明暗用 Blender 里铺出来的那块（art/orgs/dossoles/cloth.py），底色和印花在这里上。印的是锚、DOSSOLES、扶桑花
  sea.webp     档案后面的海面板：从正上方看的浪和白沫，换成青、蓝两色的网点
在项目文件夹里跑：uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with opencv-python-headless python -I tools/site/orgs/dossoles_textures.py"""
import json, re, cv2, numpy as np
from PIL import Image
OUT='site/orgs/dossoles/img/'; mark=json.load(open('art/orgs/dossoles/mark.json'))
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def smooth(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)

# ---------- 印花 ----------
def rings(d): return [np.array([[float(v) for v in p.split()] for p in q.split('L')]) for q in re.findall(r'M([^Z]+)Z',d)]
def loop(p,n=9):
    """过这些点的一圈圆滑的线"""
    p=np.array(p,float); o=[]
    for i in range(len(p)):
        a,b,c,d=p[i-1],p[i],p[(i+1)%len(p)],p[(i+2)%len(p)]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
PETALS=[[(240,212),(238,150),(285,108),(330,92),(377,100),(394,135),(384,188),(330,215),(272,238)],[(284,292),(310,262),(370,238),(440,229),(462,252),(491,300),(478,332),(450,352),(432,388),(402,397),(365,370),(312,334)],
 [(254,336),(285,362),(312,398),(335,440),(323,482),(309,520),(284,535),(256,519),(243,499),(214,501),(186,479),(181,440),(196,395),(224,350)],[(207,327),(191,366),(171,412),(148,456),(118,467),(90,454),(76,430),(84,392),(73,358),(90,331),(130,315),(182,304)],
 [(196,289),(150,287),(108,289),(103,268),(110,233),(150,231),(186,254)],[(231,226),(207,203),(165,181),(155,160),(171,130),(200,115),(226,113),(233,160)]]
STAMEN=[(246,300),(222,262),(196,232),(166,208),(132,196),(120,186),(96,190),(82,180),(100,172),(104,158),(116,172),(136,182),(172,196),(206,222),(232,254),(252,290)]
HAIR=[((262,268),a,r) for a,r in((-1.55,46),(-1.2,40),(-.42,46),(-.1,38),(.62,46),(1.0,40),(1.75,44),(2.1,40),(2.75,46),(3.05,38),(-2.65,42))]

def place(canvas,polys,at,size,turn,colour,unit,alpha=1.,ss=4):
    """把一组多边形印上去；polys 以 unit 的中心为原点"""
    (cx,cy),span=unit; a=np.radians(turn); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])*size/span
    pts=[((p-[cx,cy])@R.T+at) for p in polys]; al=np.concatenate(pts); x0,y0=np.floor(al.min(0)-2).astype(int); x1,y1=np.ceil(al.max(0)+2).astype(int)
    m=np.zeros(((y1-y0)*ss,(x1-x0)*ss),np.uint8); cv2.fillPoly(m,[np.round((p-[x0,y0])*ss*16).astype(np.int32) for p in pts],255,shift=4)
    m=cv2.resize(m,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32)/255*alpha
    H,W=canvas.shape[:2]; ax0,ay0,ax1,ay1=max(x0,0),max(y0,0),min(x1,W),min(y1,H)
    if ax0>=ax1 or ay0>=ay1: return
    q=m[ay0-y0:ay1-y0,ax0-x0:ax1-x0,None]; s=canvas[ay0:ay1,ax0:ax1]; s+= (hexc(colour)-s)*q

def cloth(W=2400,H=1500):
    u=W/1440; base=np.empty((H,W,3),np.float32); base[:]=hexc('#24c8e2')
    word,anchor=rings(mark['word']),rings(mark['print'])
    rng=np.random.default_rng(8)
    # 斜着错开排，锚和花隔着来；官方那块布就是这样
    step=np.array([[176,46],[-58,150]])*u; k=0
    for j in range(-3,12):
        for i in range(-8,14):
            at=np.array([60,20])*u+step[0]*i+step[1]*j
            if not(-120*u<at[0]<W+120*u and -120*u<at[1]<H+120*u): continue
            t=-14+rng.normal()*2.5
            if (i+j*2)%3==0:
                a=np.radians(t); down=np.array([-np.sin(a),np.cos(a)])
                place(base,anchor,at-down*14*u,60*u,t+8,'#c43740',((234,132),245)); place(base,word,at+down*27*u,74*u,t,'#dccb3c',((234,348),468))
            else:
                r=rng.uniform(0,360); place(base,[loop(p) for p in PETALS],at,78*u,r,'#c43740',((275,310),430))
                hairs=[np.array([(c[0]+np.cos(b)*18-np.sin(b)*w,c[1]+np.sin(b)*18+np.cos(b)*w) for w in(-3,3)]+[(c[0]+np.cos(b)*(18+q),c[1]+np.sin(b)*(18+q))]) for c,b,q in HAIR]
                place(base,hairs,at,78*u,r,'#24c8e2',((275,310),430)); place(base,[loop(STAMEN,5)],at,78*u,r,'#dccb3c',((275,310),430))
    g=np.asarray(Image.open('art/orgs/dossoles/cloth_shade.png').convert('L').resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    g=cv2.GaussianBlur(g,(0,0),2.2*u); low=cv2.GaussianBlur(g,(0,0),260*u); f=g/np.maximum(low,.02); f=(f-np.median(f))/(np.quantile(f,.97)-np.quantile(f,.03))
    dark,lit=np.clip(-f,0,1.4)[...,None],np.clip(f,0,1.2)[...,None]
    out=base*(1-.40*dark**1.15)+(1-base)*.16*lit; out=out*(1-dark*.10*np.array([.9,.2,0],np.float32))
    x=np.arange(W)[None]; y=np.arange(H)[:,None]; weave=((np.sin(x*2.1/u*.9)+np.sin(y*2.1/u*.9))*.004+rng.standard_normal((H,W))*.008).astype(np.float32)
    out=np.clip(out+weave[...,None],0,1); Image.fromarray((out*255).astype(np.uint8)).save(OUT+'cloth.webp',quality=84,method=6)
    print('布 平均','#%02x%02x%02x'%tuple((out.reshape(-1,3).mean(0)*255).astype(int)),'没印花处中位','#%02x%02x%02x'%tuple((np.median(out.reshape(-1,3),0)*255).astype(int)))

def sea(W=1500,H=1500):
    """白沫是一张张破开的网：几层拉歪的细胞纹叠起来。再切成 45 度的网点"""
    rng=np.random.default_rng(21); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    def soft(f,s):
        n=rng.standard_normal((int(H*f)+4,int(W*f)+4)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),1); n=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC); return (n-n.mean())/n.std()*s
    wx,wy=soft(.004,70)+soft(.014,20)+soft(.05,4),soft(.004,70)+soft(.014,20)+soft(.05,4)
    def cells(size,stretch):
        n=int(W*H/size**2*1.6); p=np.c_[rng.uniform(-size*2,(W+size*2),n),rng.uniform(-size*2,(H+size*2)*stretch,n)].astype(np.float32)
        from scipy.spatial import cKDTree
        d,_=cKDTree(p).query(np.c_[(xx+wx).ravel(),((yy+wy)*stretch).ravel()],k=2); return ((d[:,1]-d[:,0])/size).reshape(H,W)
    foam=np.maximum(smooth(.46,.10,cells(235,1.55)+soft(.03,.07)+soft(.1,.05)),.62*smooth(.34,.06,cells(96,1.4)+soft(.05,.07)))
    patch=smooth(-.5,1.1,soft(.0045,1)); swell=smooth(-1.6,1.6,soft(.005,1))
    v=np.clip(.06+.26*swell+foam*(.40+.72*patch),0,1)
    p=12.5; a=np.radians(45); r=(xx*np.cos(a)+yy*np.sin(a))/p; t=(-xx*np.sin(a)+yy*np.cos(a))/p; dot=(np.cos(2*np.pi*r)+np.cos(2*np.pi*t))/4+.5
    m=smooth(-.09,.09,v-(1-dot)*.96-.02)[...,None]; out=hexc('#0a98d2')*(1-m)+hexc('#43eef4')*m
    Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(OUT+'sea.webp',quality=82,method=6); print('海 亮的占',round(float(m.mean()),2))
def field(N=1000,W=1500):
    """海面板没切网点的底，网页里让它动起来再切。和 sea() 一个画法，只是上下左右接得上，铺多大都看不出接缝"""
    rng=np.random.default_rng(33); k=N/W; yy,xx=np.mgrid[0:N,0:N].astype(np.float32)/k
    def soft(f,s):
        n=max(3,round(W*f)); q=np.pad(rng.standard_normal((n,n)).astype(np.float32),6,mode='wrap'); q=cv2.GaussianBlur(q,(0,0),1); m=N/n; q=cv2.resize(q,None,fx=m,fy=m,interpolation=cv2.INTER_CUBIC); o=round(6*m); q=q[o:o+N,o:o+N]; return (q-q.mean())/q.std()*s
    wx,wy=soft(.004,70)+soft(.014,20)+soft(.05,4),soft(.004,70)+soft(.014,20)+soft(.05,4)
    def cells(size,stretch):
        from scipy.spatial import cKDTree
        n=int(W*W/size**2*1.6/stretch); p=rng.uniform(0,W,(n,2)); p=np.concatenate([p+[i*W,j*W] for i in(-1,0,1) for j in(-1,0,1)])*[1,stretch]
        d,_=cKDTree(p).query(np.c_[(xx+wx).ravel(),((yy+wy)*stretch).ravel()],k=2); return ((d[:,1]-d[:,0])/size).reshape(N,N)
    foam=np.maximum(smooth(.46,.10,cells(235,1.55)+soft(.03,.07)+soft(.1,.05)),.62*smooth(.34,.06,cells(96,1.4)+soft(.05,.07)))
    v=np.clip(.06+.26*smooth(-1.6,1.6,soft(.005,1))+foam*(.40+.72*smooth(-.5,1.1,soft(.0045,1))),0,1).astype(np.float32); Image.fromarray((v*255+.5).astype(np.uint8)).save(OUT+'sea-field.webp',quality=90,method=6); print('海面底 平均',round(float(v.mean()),2))
import sys
if __name__=="__main__":
    field() if "field" in sys.argv else sea() if "sea" in sys.argv else cloth() if "cloth" in sys.argv else (sea(),field(),cloth())
