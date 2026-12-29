import numpy as np, cv2
R=str(__import__('pathlib').Path(__file__).resolve().parents[3])+'/'; W=np.load(R+'out/near/kazdel/ground.npz'); D=np.load(R+'out/terra_world_d.npz'); V=float(W['V']); r=float(W['res']); X,Y=float(W['X0']),float(W['Y0']); H=W['H']; h,w=H.shape
xx,yy=np.meshgrid(X+(np.arange(w)+.5)*r,Y+(np.arange(h)+.5)*r); r0=float(D['res']); H0=cv2.remap(D['H'].astype(np.float32),((xx-float(D['X0']))/r0-.5).astype(np.float32),((yy-float(D['Y0']))/r0-.5).astype(np.float32),cv2.INTER_CUBIC)*V
d=cv2.GaussianBlur(H-H0,(0,0),.5/r)/V      # 折算成远景的高度单位
print('上限 4；最高抬了',d.max().round(2),'最多压了',d.min().round(2)); 
for n,(x0,x1,y0,y1) in {'南西':(818,872,349,366),'南东':(884,915,345,366),'北边天边':(870,918,276,296),'其余':(812,915,297,348)}.items():
    m=(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1); i=np.argmax(np.where(m,d,-99)); print(n,d[m].max().round(2),'在',xx.ravel()[i].round(1),yy.ravel()[i].round(1),'超过 4 的面积',round(float(((d>4)&m).sum()*r*r),1),'平方单位')
