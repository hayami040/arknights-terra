"""画“炎”的三个标题字：yan_a 重檐榫卯、yan_b 单刀、yan_c 烽燧。
跑法：sh art/r.sh art/title/draw.py  （在 arknights-terra 目录下）
做法：在 8 倍画布上用多边形加减（榫缝、台缝都是减出来的），再描出轮廓写成 SVG。"""
import numpy as np, cv2, os
S=8; N=1000*S
HERE=os.path.dirname(os.path.abspath(__file__))
def P(pts): return (np.array(pts,float)*S).round().astype(np.int32)
def blank(): return np.zeros((N,N),np.uint8)
def add(m,pts): cv2.fillPoly(m,[P(pts)],255); return m
def cut(m,pts): cv2.fillPoly(m,[P(pts)],0); return m
def mir(pts): return [(1000-x,y) for x,y in pts]
def both(m,pts,f=add): f(m,pts); f(m,mir(pts))
def slit(m,pts,w):
    """横平竖直的缝，方角。"""
    h=w/2
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        cut(m,[(min(x0,x1)-h,min(y0,y1)-h),(max(x0,x1)+h,min(y0,y1)-h),(max(x0,x1)+h,max(y0,y1)+h),(min(x0,x1)-h,max(y0,y1)+h)])
def bez(p0,p1,p2,p3,n=40):
    t=np.linspace(0,1,n)[:,None]; p0,p1,p2,p3=map(lambda p:np.array(p,float),(p0,p1,p2,p3))
    return [tuple(q) for q in (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3]
def save(m,name,eps=.22):
    cs,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    d=[]
    for c in cs:
        if cv2.contourArea(c)<30*S*S: continue
        c=cv2.approxPolyDP(c,eps*S,True)[:,0,:]/S
        if len(c)<3: continue
        d.append('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in c)+'Z')
    open(f'{HERE}/{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" fill="currentColor"><path fill-rule="evenodd" d="{"".join(d)}"/></svg>\n')
    return m

def grow(m,g): 
    k=int(2*g*S)+1; return cv2.erode(255-m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))   # 离 m 至少 g 的地方
def yan_a():
    """重檐榫卯：撇捺是两层屋檐，檐底一级级出跳；下火的柱头插进上火的卯口，四周留一道榫缝。"""
    G=20; c=408
    top=blank()
    roof=bez((c,96),(c-10,268),(270,352),(70,330))
    both(top,[(500,0),(c,0)]+roof+[(196,396),(196,482),(266,482),(266,424),(338,424),(338,364),(c-G,364),(c-G,300),(500,300)])
    low=blank()
    roof=bez((c,570),(c-16,776),(250,872),(0,838))
    both(low,[(500,300+G),(c,300+G)]+roof+[(136,908),(136,1001),(226,1001),(226,938),(316,938),(316,872),(c,872),(c,806),(500,806)])
    # 点是檐下的斗：上口平，朝柱子收，底边贴着屋面走
    d1=blank(); both(d1,[(176,72),(c-46,72),(c-46,400),(330,400),(214,134),(176,134)]); d1&=grow(top,38)
    d2=blank(); both(d2,[(70,518),(c-46,518),(c-46,850),(300,850),(118,594),(70,594)]); d2&=grow(low,38)&grow(top,34)
    # 捺另起一件，用一道曲尺缝扣在柱上
    slit(top,[(700,196),(552,196),(552,304)],G*.8); slit(low,[(700,690),(552,690),(552,814)],G*.8)
    return top|low|d1|d2

def shear(a,b,hits):
    """从 a 到 b 的崩边：在 (位置, 深) 处断一级，往形内错进去，再接着走。"""
    a=np.array(a,float); b=np.array(b,float); L=np.linalg.norm(b-a); u=(b-a)/L; n=np.array([-u[1],u[0]])
    o=[tuple(a)]; d0=0
    for t,d in hits: o+=[tuple(a+u*L*t+n*d0),tuple(a+u*(L*t+(d-d0)*.45)+n*d)]; d0=d
    return o+[tuple(b)]

def yan_b():
    """单刀：每一笔一刀，一边光，一边崩断。上捺收成短刀，下捺放到底；刀尾顺着走刀方向劈开。"""
    one=lambda *q: add(blank(),sum([list(x) for x in q],[]))
    # 上火
    u1=one([(196,146),(316,92)],shear((334,272),(196,146),[(.45,20)]))
    u2=one([(748,26)],shear((856,98),(610,242),[(.36,20)]))
    u3=one([(420,44),(578,0),(548,214),(470,334),(258,462),(232,450),(336,358),(196,454),(96,526),(330,300),(412,196)])
    u4=one([(574,226),(718,316),(812,412)],shear((716,480),(502,318),[(.5,20)]))
    # 下火
    l1=one([(110,588),(244,520)],shear((312,732),(110,588),[(.38,26)]))
    l2=one([(830,470)],shear((968,560),(650,730),[(.3,28)]))
    l3=one([(400,490),(594,408),(558,690),(440,866),(222,946),(188,928),(368,782),(152,930),(0,1000),(288,806),(390,652)])
    l4=one([(576,694),(764,822),(1000,892),(836,880),(712,834),(838,904),(964,908),(938,930)],shear((790,1000),(486,796),[(.42,30)]))
    m=u3|l3
    for x in (u4,l4,u1,u2,l1,l2): m|=x&grow(m,14)
    return m

def yan_c():
    """烽燧：下火是一座夯土台，缝和门洞分出笔画；上火是台上被风吹斜的焰。"""
    g=30; m=blank()
    # 台：中间一垛高，两边低；墙有收分
    X=lambda y:140-(y-540)*140/460                     # 左墙在高度 y 处的位置
    both(m,[(500,492),(402,492),(402,692),(X(936),936),(X(1000),1000),(392,1000),(412,850),(500,772)])
    both(m,[(X(540),540),(402-g,540),(402-g,676),(X(936-37),936-37)])
    # 焰：几片月牙形的薄刃，都朝上收尖，顺着一个方向的风
    pie=add(blank(),bez((622,0),(590,170),(470,390),(140,500))+bez((140,500),(450,494),(660,356),(622,0)))
    na=add(blank(),bez((578,280),(640,396),(740,462),(910,500))+bez((910,500),(720,524),(600,474),(520,356)))
    m|=pie|(na&grow(pie,20))
    add(m,bez((186,92),(226,190),(296,268),(400,314))+bez((400,314),(240,330),(152,226),(186,92)))
    add(m,bez((856,10),(812,146),(746,236),(640,308))+bez((640,308),(812,296),(890,170),(856,10)))
    return m

if __name__=='__main__':
    ms=[f() for f in (yan_a,yan_b,yan_c)]
    for m,n in zip(ms,('yan_a','yan_b','yan_c')): save(m,n)
    row=np.hstack([cv2.copyMakeBorder(cv2.resize(255-m,(620,620),interpolation=cv2.INTER_AREA),20,20,20,20,cv2.BORDER_CONSTANT,value=255) for m in ms])
    cv2.imwrite(HERE+'/../../out/_try/title/quick.png',row)
