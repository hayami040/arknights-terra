"""黄颜料：几笔从左上往右下刷过青蓝布，露出三个角。一张灰图拼着三样：
  上整幅    盖住了多少（毛边、干刷的缝）
  下左半幅  这一点第几成时被刷到（开场照它一点点盖上去，退出倒着收）
  下右半幅  深、中、浅三档黄里的哪一档
宽窗、竖窗各一张。另出一张拼好的静态图，没有显卡画布时用。
在项目文件夹里跑：art/r.sh tools/site/orgs/dossoles_paint.py        出 site/orgs/dossoles/img/paint-*.png/webp"""
import cv2, numpy as np
from PIL import Image
OUT='site/orgs/dossoles/img/'
ANGLE=35                                    # 刷子走的方向，往右下多少度；官方城区图量的
YEL=[(0xFF,0xD0,0x04),(0xFF,0xE0,0x1C),(0xFF,0xC5,0x08)]

def smooth(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def norm(a): a=a-np.median(a); return a/np.std(a)

class Sheet:
    def __init__(s,W,H,u,seed):
        s.W,s.H,s.u=W,H,u; s.rng=np.random.default_rng(seed)
        y,x=np.mgrid[0:H,0:W].astype(np.float32); s.x,s.y=x/u,y/u          # 设计稿像素
        s.w,s.h=W/u,H/u
        a=np.radians(ANGLE); s.along=s.x*np.cos(a)+s.y*np.sin(a); s.across=-s.x*np.sin(a)+s.y*np.cos(a)
    def streak(s,angle,length,width):
        """往一个方向拉长的杂点：毛一根根走过去的痕迹。长宽是设计稿像素"""
        u=s.u; D=int(np.hypot(s.W,s.H))+8; k=max(1,int(width*u/1.6)); n=s.rng.standard_normal((D//k+2,D//(4*k)+2)).astype(np.float32)
        n=cv2.GaussianBlur(n,(0,0),sigmaX=max(.4,length*u/(4*k)),sigmaY=max(.4,width*u/k),borderType=cv2.BORDER_REFLECT); n=cv2.resize(n,(D,D),interpolation=cv2.INTER_CUBIC)
        M=cv2.getRotationMatrix2D((D/2,D/2),-angle,1); M[:,2]+=[s.W/2-D/2,s.H/2-D/2]
        return norm(cv2.warpAffine(n,M,(s.W,s.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
    def side(s,p,q):
        """离直线 pq 多远，往布那边是负的"""
        (x0,y0),(x1,y1)=p,q; L=np.hypot(x1-x0,y1-y0); return ((s.x-x0)*(y1-y0)-(s.y-y0)*(x1-x0))/L

def make(name,W,H,u,edges,bands,seed):
    s=Sheet(W,H,u,seed)
    long1,long2=s.streak(ANGLE,150,1.5),s.streak(ANGLE,320,5)
    comb=s.streak(ANGLE-23,15,.85); comb2=s.streak(ANGLE-20,34,1.9)      # 毛边上斜着戳出去的短毛
    slow=s.streak(ANGLE,150,34); lump=s.streak(ANGLE,60,9)
    grain=norm(cv2.GaussianBlur(s.rng.standard_normal((H,W)).astype(np.float32),(0,0),.75*u))
    cover=np.ones((H,W),np.float32)
    for kind,p,q,sign in edges:
        d=-s.side(p,q)*sign
        if kind=='side':          # 顺着刷子的边：短毛，边里面还有几道干刷的缝
            reach=4.6*comb+5*comb2+12*slow+2.4*grain
            c=smooth(-1.1,1.1,(d-reach)/1.1)
            dry=smooth(120,6,d)*1.25-.25+lump*.42+slow*.30+long2*.18
            gap=smooth(1.18,1.42,dry+comb*.20+comb2*.12+grain*.10)*smooth(-10,16,d)*smooth(150,95,d)
            c=c*(1-gap)
            fleck=smooth(2.55,2.75,comb*.7+comb2*.75+grain*.75)*smooth(-95,-5,d)
            c=np.maximum(c,fleck)
        else:                     # 收笔的边：一根根长毛，长短不一
            reach=24*long1+20*long2+18*slow+5*comb+2*grain
            c=smooth(-1.3,1.3,(d-reach)/1.3)
            fade=smooth(150,-20,d); c=c*(1-smooth(1.0,1.5,fade*1.25+long1*.34+grain*.12)*smooth(170,110,d))
        cover=np.minimum(cover,c)
    # 几笔：每一笔盖一条，往前走；毛尖先到
    n=len(bands); arrive=np.zeros((H,W),np.float32); tone=np.zeros((H,W),np.float32)
    lo,hi=s.across.min(),s.across.max(); sl,sh=s.along.min(),s.along.max()
    pos=(s.across-lo)/(hi-lo)+.011*long2+.006*long1+.010*slow
    run=(s.along-sl)/(sh-sl)
    for k,(edge,shade,start,turn) in enumerate(bands):
        here=pos>=edge
        t=run if turn else 1-run
        when=start+.42*(t+.045*long2+.030*long1+.02*slow)
        arrive=np.where(here,when,arrive); tone=np.where(here,shade,tone)
    arrive=np.clip(arrive,0.004,1)
    # 深、中、浅三档记成 0.2、0.5、0.8，再压几道浅痕；画的时候在三种黄之间连着取，压缩出一点误差也看不出
    mark=np.clip(.035*long2+.022*long1+.03*slow,-.5,.5); level=np.choose(tone.astype(int),[.5,.8,.2]); level=cv2.GaussianBlur(level.astype(np.float32),(0,0),.8*u)+mark*.42
    # 拼成一张灰图：上面整幅是“盖住多少”，下面左右各半幅是“第几成刷到”和“哪一档黄”。不分三个通道存：压缩时颜色只留四分之一，毛边会起麻点
    half=lambda q:cv2.resize(q.astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_AREA)
    atlas=np.vstack([cover,np.hstack([half(arrive),half(np.clip(level,0,1))])]); Image.fromarray((atlas*255).round().astype(np.uint8)).save(OUT+f'paint-{name}.webp',quality=90,method=6)
    Y=np.array(YEL,np.float32); t=np.clip(level,0,1)[...,None]; col=np.where(t<.5,Y[2]+(Y[0]-Y[2])*smooth(.2,.5,t),Y[0]+(Y[1]-Y[0])*smooth(.5,.8,t))*(1+mark[...,None]*.22)
    rgba=np.dstack([np.clip(col,0,255),cover*255]).astype(np.uint8); Image.fromarray(rgba).save(OUT+f'paint-{name}-still.webp',quality=88,method=6)
    print(name,W,H,'布露 %.1f%%'%((1-cover).mean()*100),'中、浅、深各占',[round(float((tone==i).mean()),2) for i in range(3)])

if __name__=='__main__':
    make('wide',2400,1500,2400/1440,[('side',(1112,0),(1440,266),1),('side',(0,574),(450,900),-1),('end',(1440,716),(1168,900),1)],
         [(-9,0,.00,1),(.24,1,.13,0),(.37,0,.20,1),(.53,2,.30,0),(.66,0,.38,1),(.83,1,.50,0)],3)
    make('tall',1230,1770,1.5,[('side',(590,0),(820,170),1),('side',(0,900),(215,1180),-1),('end',(820,1050),(700,1180),1)],
         [(-9,0,.00,1),(.22,1,.13,0),(.36,0,.20,1),(.52,2,.30,0),(.68,0,.38,1),(.84,1,.50,0)],5)
