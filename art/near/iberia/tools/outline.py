"""给朝外的线定走法：写想要的终点和中点的画面位置（1600 宽），解出 out 里的坐标和 curve。
用法 outline.py iberia [--w 1600] '艾丽妮–深巡=980,980/1030,880' …"""
import json,sys,numpy as np
sys.path.insert(0,'art/near/common'); import nation
L,opt,A=nation.args('x')
from overlay import plane,heights,bow
from scipy.optimize import least_squares
Z=np.load(L['wdir']/'render.npz'); D={q:Z[q] for q in('proj','origin','Depth')}; W=dict(np.load(L['ground'])); pz=plane(D); gz=heights(W,L); UP=7*L['S']; k=D['Depth'].shape[1]/1600; V=L['V']; f=L['base_file']; J=json.load(open(f)); R=L.get('out_len',62)*L['S']
for a in A[1:]:
    if '=' not in a: continue
    n,q=a.split('='); e,m=[np.array([float(v) for v in t.split(',')])*k for t in q.split('/')]; na,nb=n.split('–'); p0=np.array(J['people'][na],float); s=np.array([0,.5,1.])
    def pts(u): b=u[:2]; g,hb=bow(p0,b,s,u[2],u[3]); return pz(g,gz(p0)*(1-s)+3*V*s+UP+hb)
    r=least_squares(lambda u:np.concatenate([(pts(u)[2]-e)/k,(pts(u)[1]-m)/k,[(u[3]-.06)*60,u[2]*3]]),[*(p0+[2,20]),0,.06]); u=r.x; ln=np.hypot(*(u[:2]-p0)); print(n,'终点',u[:2].round(1),'弧',u[2:].round(3),'长',round(ln,1),'上限',round(R,1),'误差',np.abs(r.fun[:4]).max().round(1))
    for t in J['out']:
        if t[0]==na and t[1]==nb: t[3]=[round(float(v),1) for v in u[:2]]
    J['curve'][n]=[round(float(u[2]),3),round(float(u[3]),3)]
json.dump(J,open(f,'w'),ensure_ascii=False,indent=1)
