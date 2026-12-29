"""把想要的画面位置（1600 宽）换成地图坐标，写进 people 和 fixed。用法 place.py [--draft] 名=x,y ..."""
import json,sys,numpy as np,pathlib
sys.path.insert(0,'art/near/common'); import nation
L,opt,A=nation.args('x')
from overlay import plane,heights
Z=np.load(L['wdir']/'render.npz'); D={q:Z[q] for q in('proj','origin','Depth')}; W=dict(np.load(L['ground'])); pz=plane(D); gz=heights(W,L); UP=7*L['S']; k=D['Depth'].shape[1]/1600
f=L['base_file']; J=json.load(open(f)); J.setdefault('people',{})
for a in A[1:]:
    if '=' not in a: continue
    n,p=a.split('='); t=np.array([float(v) for v in p.split(',')])*k; q=np.array(L['camera']['target'],float)
    for _ in range(60):
        z=gz(q)+UP; p0=pz([q],z)[0]; Jm=np.stack([(pz([q+e],z)[0]-p0) for e in np.eye(2)],1); q=q+.8*np.linalg.solve(Jm,t-p0)
    J['people'][n]=[round(float(v),2) for v in q]; g=gz(q); print(n,J['people'][n],'高',round(g,1)); 
    if n not in J['fixed']: J['fixed'].append(n)
json.dump(J,open(f,'w'),ensure_ascii=False,indent=1)
