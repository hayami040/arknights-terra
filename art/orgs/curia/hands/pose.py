"""第二步：把真手模型摆成托铳的姿势。art/r.sh pose.py 文件夹 1.15（手放大多少）
拟合官方 0:18.97 那一格量到的指尖、指身、手掌下沿。单位米，朝 -y，坐标和 statue.py 一致"""
import os
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
PX,CZ=.002,.55
def proj(p):
    f=9/(9+p[...,1]); return np.stack([960+p[...,0]*f/PX,164+(1.86-CZ-(p[...,2]-CZ)*f)/PX],-1)
def unproj(x,y,d): k=(9+d)/9; return np.array([(x-960)*PX*k,d,CZ+(1.86-(y-164)*PX-CZ)*k])
nrm=lambda v:v/np.linalg.norm(v)
class Rig:
    def __init__(s,path):
        z=np.load(path,allow_pickle=True); s.V,s.F,s.W=z['V'],z['F'],z['W']; s.names=[str(n) for n in z['names']]; s.n=nrm(z['n'])
        s.J={k:z[k] for k in 'imrpt'}; s.w0=z['wrist']; s.e0=z['elbow']; ax=nrm(s.e0-s.w0); q=np.clip((s.V-s.w0)@ax,0,None); h=np.clip(q/.05,0,1); h=h*h*(3-2*h); c=s.w0+q[:,None]*ax; s.V=np.where(q[:,None]>0,c+(s.V-c)*(1-.40*h)[:,None],s.V); s.u=nrm(s.J['m'][0]-s.w0); s.n=nrm(s.n-s.u*(s.n@s.u)); s.r=np.cross(s.u,s.n)
        s.B=np.stack([s.r,s.u,s.n],1); s.flex={}
        for k in 'imrp':
            a,b=s.J[k][0],s.J[k][-1]; s.flex[k]=nrm(np.cross(nrm(b-a),s.n))
        for k in 'imrpt':                                                                  # 末节整块硬动，指甲不被扯皱
            a,b=s.J[k][2],s.J[k][3]; i=s.names.index(k+'3'); h=np.clip(((s.V-a)@nrm(b-a)+.001)/.006,0,1)*(s.W[:,[s.names.index(k+c) for c in '23']].sum(1)>.6); h=(h*h*(3-2*h))[:,None]; o=np.zeros_like(s.W); o[:,i]=1; s.W=s.W*(1-h)+o*h
        d=nrm(s.J['t'][3]-s.J['t'][1]); pad=nrm(.66*s.r+.60*s.u+.45*s.n); s.flex['t']=nrm(np.cross(d,pad)); s.opp=nrm(np.cross(nrm(s.J['t'][1]-s.J['t'][0]),s.n))
    def mats(s,q,size):
        """q：手腕位置3 转向3，四指各(张合,掌指,近节,远节)，掌骨收拢2，拇指(张,对掌,拧,掌指,指间)，手腕弯2"""
        g=Ro.from_rotvec(q[3:6]).as_matrix(); M={}
        def about(R,c): T=np.eye(4); T[:3,:3]=R; T[:3,3]=c-R@c; return T
        def rot(ax,a): return Ro.from_rotvec(ax*a).as_matrix()
        i=6
        for j,k in enumerate('imrp'):
            ab,f1,f2,f3=q[i:i+4]; i+=4; P=s.J[k]; cup={'i':0,'m':0,'r':q[22]*.6,'p':q[22]}[k]
            T=about(rot(s.r,cup),s.w0+(P[0]-s.w0)*.22); M[k+'0']=T
            T=T@about(rot(s.n,ab)@rot(s.flex[k],f1),P[0]); M[k+'1']=T
            T=T@about(rot(s.flex[k],f2),P[1]); M[k+'2']=T
            T=T@about(rot(s.flex[k],f3),P[2]); M[k+'3']=T
        P=s.J['t']; ta,to,tw,t2,t3=q[23:28]
        T=about(rot(nrm(P[1]-P[0]),tw)@rot(s.opp,to)@rot(s.n,ta),P[0]); M['t1']=T
        T=T@about(rot(s.flex['t'],t2),P[1]); M['t2']=T
        T=T@about(rot(s.flex['t'],t3),P[2]); M['t3']=T
        M['fore']=about(rot(s.r,q[28])@rot(s.n,q[29]),s.w0)
        G=np.eye(4); G[:3,:3]=g@s.B.T*size; G[:3,3]=q[:3]-G[:3,:3]@s.w0
        return {k:G@v for k,v in M.items()}
    def joints(s,M):
        ap=lambda T,p:T[:3,:3]@p+T[:3,3]; o={}
        for k in 'imrpt':
            P=s.J[k]; b=[k+'1',k+'1',k+'2',k+'3']; o[k]=np.array([ap(M[b[j]],P[j]) for j in range(4)])
        o['elbow']=ap(M['fore'],s.e0); return o
    def skin(s,M,V,W):
        A=np.stack([M[n] for n in s.names]); T=np.einsum('vb,bij->vij',W,A[:,:3]); return np.einsum('vij,vj->vi',T[:,:,:3],V)+T[:,:,3]
def rbox(p,c,h,r): 
    q=np.abs(p-c)-(np.array(h)-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
GY=-.335; Zg=lambda y:unproj(960,y,GY)[2]
def gun(p,side):
    """到铳的距离。side 1：画面右边（两根管），-1：画面左边（枪托和机匣）"""
    yz=p[:,1:]
    if side<0: a,b=Zg(396),Zg(408); return rbox(yz,np.array([GY,(a+b)/2]),(.0165,(a-b)/2),.006)
    a=rbox(yz,np.array([GY,Zg(400.2)]),(.0075,.0064),.006); b=rbox(yz,np.array([GY,Zg(405.5)]),(.0065,.0058),.0055); return np.minimum(a,b)
# 第 18 格放大 9 倍以后读的点：指尖最高处、指身中线（画面坐标）
TH=eval(os.environ.get('TH','[(876.8,410.4),(866,413),(853,418),.15,.1]'))          # 左手拇指：指尖、指间关节、掌指关节，后两个是弯多少
T={-1:{'i':[(894.4,409.7),(891.7,420.2),(888.3,431.3)],'m':[(912.2,406.3),(908.9,418),(903.5,430)],'r':[(922.8,408.6),(919.4,420.2),(912.5,430)],'p':[(930.6,409.1),(929.3,415.5),(927.2,421.3),(922.8,427.5),(917.0,431.5)],'t':[*TH[:3]]},
    1:{'p':[(1000.3,411),(1002.0,417),(1004.6,422.4),(1009.2,427.6),(1014.6,431.0)],'r':[(1014.8,408),(1018.9,418),(1026.2,428.6)],'m':[(1024.4,400.4),(1028.9,411.3),(1034.4,426.9)],'i':[(1039.4,400.2),(1044.4,410.2),(1050.6,419.7)],'t':[(1058.0,410.5),(1065.8,416.0),(1073,422)]}}
LOW=436.5
def seg(p,a,b):
    u=b-a; t=np.clip(((p-a)@u)/max(u@u,1e-9),0,1); return np.linalg.norm(p-a-t*u)
LIM=[(-.35,.35),(-.2,1.5),(0,1.7),(0,1.1)]
REST=[0,.6,.5,.3]
def fit(rig,side,size,seed=0,verbose=0):
    t={k:[np.array([1920-x if side<0 else x,y],float) for x,y in v] for k,v in T[side].items()}          # 左边那只在镜子里拟合，最后翻回来
    pick=np.random.default_rng(1).permutation(len(rig.V))[:3500]; Vs,Ws=rig.V[pick],rig.W[pick]
    fore=Ws[:,rig.names.index('fore')]>.5; dom=np.array([rig.names[i][0] for i in Ws.argmax(1)]); prox=np.array([rig.names[i][1:] in('0','1','2') for i in Ws.argmax(1)])
    lo=[.02,-.252,1.20,-9,-9,-9]; hi=[.30,-.10,1.42,9,9,9]
    for _ in 'imrp': lo+=[a for a,b in LIM]; hi+=[b for a,b in LIM]
    lo+=[-.02,-.9 if side<0 else -.6,-.15,-.9,-.1,-.1,-.7,-.4]; hi+=[.30,.8,1.3,.9,.9,1.2,.7,.4]
    u=nrm(np.array([-.35,-.9,-.15])); n=np.array([0,-.15,1.]); n=nrm(n-u*(n@u)); R0=np.stack([np.cross(u,n),u,n],1)
    q0=np.array([.165,-.215,Zg(424),*Ro.from_matrix(R0).as_rotvec(),*[0,.7,.6,.3]*4,.12,0,.2,0,.2,.3,0,0]); rg=np.random.default_rng(seed); q0=np.clip(q0+rg.normal(0,.08,len(q0))*(np.arange(len(q0))>2)*(seed>0),np.array(lo)+1e-4,np.array(hi)-1e-4)
    def res(q,full=False):
        M=rig.mats(q,size); J=rig.joints(M); e=[]
        for k in 'imrpt':
            if k!='t': e.append(np.clip(J[k][3][1]+.3535,0,None)*1000/1.5)             # 指尖一定在铳前面
            p=proj(J[k]); d=nrm(p[3]-p[2]); tip=p[3]+d*0; want=t[k][0]+np.array([0,2.2]); e+=list((tip-want)/(.6 if k!='t' else 1.5))
            for w in (t[k][1:] if k!='t' else []): e.append(min(seg(w,p[j],p[j+1]) for j in range(3))/(.35 if k=='p' else .8))
        e+=[np.clip(q[20]-.55,0,None)/.12]                                          # 小指是一条顺的弧，中间关节不折
        a,b,c=J['t'][1:]; e+=(list((proj(b)-t['t'][1])/1.1)+list((proj(a)-t['t'][2])/3)) if side<0 else [np.clip(c[1]-b[1]+.018,0,None)*1000/3]             # 拇指从外侧斜着伸上来，和食指同一个倾斜方向
        X=rig.skin(M,Vs,Ws); hand=~fore; Y=proj(X[hand]); g=gun(X,side); e.append((np.sort(Y[:,1])[-12:].mean()-LOW)/.8)
        back=X[(X[:,1]>GY+.02)&(X[:,1]<-.15)]; e.append(np.clip(398.5-np.sort(proj(back)[:,1])[:12].mean(),0,None)/.8 if len(back)>12 else 0.)             # 铳后面的手腕不能高过铳
        e.append(np.sqrt((np.clip(-g[hand],0,None)**2).sum())*1000/1.2)                    # 不穿进铳里
        for m in (hand&(dom!='t')&prox, (dom=='t')): e.append(np.clip(np.sort(g[m])[:8].mean()-.0005,0,None)*1000/2.5)       # 手指内侧、拇指都要挨着铳
        el=J['elbow']-q[:3]; e+=list((nrm(el)-nrm(np.array([.05,.99,.09])))*8)            # 小臂往袖子里去
        i=6
        for k in 'imrp': e+=[q[i]/.18,(q[i+1]-.75)/.9,(q[i+2]-.6)/.7,(q[i+3]-.62*q[i+2])/.15]; i+=4
        for a in (7,11,15): e+=[(q[a]-q[a+4])/.45,(q[a+1]-q[a+5])/.45]                         # 相邻两指弯得差不多
        e+=[(q[22]-.12)/.15,*(q[23:28]-np.array([0,.25,0,TH[4],TH[3]] if side<0 else [0,.25,0,.2,.35]))/np.array([.6,.7,.4,.2,.2] if side<0 else [.6,.7,.4,.5,.5]),*(q[28:30]/.6),(q[1]+.215)/.04]
        return (np.array(e),M,J,g,Y) if full else np.array(e)
    s=least_squares(res,q0,bounds=(lo,hi),max_nfev=60,x_scale=np.r_[[.01]*3,[.1]*27]); return s,res(s.x,True),t
if __name__=='__main__':
    import sys,time
    from concurrent.futures import ProcessPoolExecutor
    out=sys.argv[1]; size=float(sys.argv[2]); rig=Rig(out+'/rig.npz'); t0=time.time()
    jobs=[(sd,k) for sd in(-1,1) for k in range(5)]
    with ProcessPoolExecutor(10) as ex: R=list(ex.map(fit,[rig]*10,[j[0] for j in jobs],[size]*10,[j[1] for j in jobs]))
    res={}
    for sd in(-1,1):
        c=[(r[0].cost,r) for j,r in zip(jobs,R) if j[0]==sd]; c.sort(key=lambda v:v[0]); s,(e,M,J,g,Y),t=c[0][1]; res[sd]=s.x
        print('左' if sd<0 else '右','代价',[round(v[0],1) for v in c],'穿入最深毫米',round(float(-g.min()*1000),2))
        for k in 'imrpt': print(' ',k,'指尖差',np.round(proj(J[k])[3]-t[k][0]-[0,2.2],1),'中线差',[round(min(seg(w,proj(J[k])[a],proj(J[k])[a+1]) for a in range(3)),1) for w in t[k][1:]])
        q=s.x; print('  四指度数(张合,掌指,近,远)',np.degrees(q[6:22]).round().astype(int).reshape(4,4).tolist(),'拇指',np.degrees(q[23:28]).round().astype(int).tolist(),'腕',np.degrees(q[28:30]).round().tolist(),'位置',q[:3].round(3).tolist())
    np.savez(out+'/pose.npz',L=res[-1],R=res[1],size=size); print(round(time.time()-t0,1),'秒')
    z=np.load(out+'/pose.npz'); size=float(z['size']); VV=[]; FF=[]
    for k,q in(('L',z['L']),('R',z['R'])):
        M=rig.mats(q,size); X=rig.skin(M,rig.V,rig.W); F=rig.F
        if k=='L': X=X*[-1,1,1]; F=F[:,::-1]
        FF.append(F+sum(map(len,VV))); VV.append(X)
    np.savez(out+'/hands.npz',V=np.concatenate(VV),F=np.concatenate(FF))
