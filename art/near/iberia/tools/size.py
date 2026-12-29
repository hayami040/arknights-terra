import sys,numpy as np
sys.path.insert(0,'art/near/common'); import nation
L,opt,A=nation.args('x')
from overlay import plane,heights
Z=np.load(L['wdir']/'render.npz'); D={q:Z[q] for q in('proj','origin','Depth')}; pz=plane(D); gz=heights(dict(np.load(L['ground'])),L); k=3200/D['Depth'].shape[1]
for n,q in {**L['cities'],**L['hamlets']}.items():
    x,y=q['at'];r=q['r'];z=gz(q['at']); o=pz([[x,y]],z)[0]; e=pz([[x+r,y]],z)[0]; nn=pz([[x,y-r]],z)[0]; u=pz([[x,y]],z+r)[0]; print(n,'脚下高',round(z,1),'画面',np.round(o/ (D['Depth'].shape[1]/1600)),'东',round(np.hypot(*(e-o))*k),'北',round(np.hypot(*(nn-o))*k),'上',round(np.hypot(*(u-o))*k),'8像素=',round(8/(np.hypot(*(e-o))*k),3))
