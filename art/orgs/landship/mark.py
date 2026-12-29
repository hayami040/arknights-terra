"""船身上漆的塔楼徽记：实心塔楼加一圈细三角（官方“夜幕”场景里舱楼墙上就是这么漆的）。英文小得读不出来，不画。出 art/orgs/landship/mark.png"""
import json, cv2, numpy as np
R=str(__import__('pathlib').Path(__file__).resolve().parent)+'/'; P=json.load(open(R+'decals.json'))['tower']; N=1024; U=4
xs=[q[0] for p in P for q in p]; ys=[q[1] for p in P for q in p]; h=.66*N; k=h/(max(ys)-min(ys)); cx=(max(xs)+min(xs))/2; base=.865*N
m=np.zeros((N*U,N*U),np.uint8); cv2.fillPoly(m,[np.round(np.array([((x-cx)*k+N/2,(y-max(ys))*k+base) for x,y in p])*U*16).astype(np.int32) for p in P],255,shift=4)
T=np.array([(.5,.035),(.975,.90),(.025,.90)])*N*U; t=np.zeros_like(m); cv2.polylines(t,[np.round(T*16).astype(np.int32)],True,255,round(.015*N*U),cv2.LINE_AA,4)
gap=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.055*N*U)|1,)*2)); t[gap>0]=0
out=cv2.resize(np.maximum(m,t),(N,N),interpolation=cv2.INTER_AREA); cv2.imwrite(R+'mark.png',out)
