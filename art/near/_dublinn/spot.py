"""最后停在哪：拿第 4 档的渲染，按镜头投影裁出停下那一刻的画面，量多少和正中同一种颜色。用法：art/r.sh art/near/_dublinn/spot.py"""
import sys,numpy as np
sys.path.insert(0,'art/near/_push')
import push_lib as P
from PIL import Image
r=np.load('out/near/_dublinn/view_4/1600/render.npz');W=P.world(r);im=np.asarray(Image.open('out/near/_dublinn/view_4/1600/base.png').convert('RGB')).astype(float)
R=[]
for h in(.70,.66,.62):
  half=round(1600*h/5.75/2);tall=round(half/1.6)
  for y in range(612,646,2):
    for x in range(1110,1240,5):
      q=im[y-tall:y+tall,x-half:x+half];m=np.median(q.reshape(-1,3),0);R.append((float((np.abs(q-m).max(-1)<=12).mean()),h,x,y))
for h in(.70,.66,.62):
  s,_,x,y=max(a for a in R if a[1]==h);half=round(1600*h/5.75/2);tall=round(half/1.6);q=im[y-tall:y+tall,x-half:x+half];m=np.median(q.reshape(-1,3),0)
  print('h',h,'像素',x,y,'落点',W[y,x].round(3),'差12以内',round(s*100,1),'中位','#%02x%02x%02x'%tuple(int(v) for v in m),'和#111515差20以内',round(float((np.abs(q-np.array([17,21,21])).max(-1)<=20).mean())*100,1))
  if s>=.97: break
Image.fromarray(q.astype('uint8')).resize((1440,900),3).save('docs/次级势力/深池和塔拉/线框/src/进入3.jpg',quality=90)
