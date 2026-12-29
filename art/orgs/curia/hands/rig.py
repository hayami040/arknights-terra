"""第一步：从 Blender 官方人体基础模型里取出左手和小臂，装骨骼，算每个点跟着哪根骨头动。
<Blender> -b --factory-startup --disable-autoexec --python rig.py -- 模型.blend 输出文件夹
模型：https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip（CC0），解开放在 references/orgs/curia/人体基础模型_blender官方/
关节位置 J 是正对手掌拍一张 1000×1000 的图（一格 0.25 毫米）点出来的，再穿过手指取中心"""
import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
f,out=sys.argv[sys.argv.index('--')+1:]
with bpy.data.libraries.load(f) as (a,b): b.objects=['GEO-body_male_realistic']
S=bpy.context.scene
for o in list(S.objects): bpy.data.objects.remove(o)
g=b.objects[0]; S.collection.objects.link(g); g.location=(0,0,0); g.modifiers[0].levels=3; bpy.context.view_layer.update()
me=g.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
n=len(me.vertices); V=np.empty(n*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float)
fc=np.empty(len(me.polygons)*4,np.int32); me.polygons.foreach_get('vertices',fc); fc=fc.reshape(-1,4)
tip=V[V[:,0].argmax()]
# 手臂那一侧、离指尖 32 厘米以内、且和指尖连着
ok=(np.linalg.norm(V-tip,axis=1)<.32)&(V[:,0]>.18)
lab=np.where(ok,np.arange(n),-1); fk=fc[ok[fc].all(1)]
par=np.arange(n)
import collections
adj=np.concatenate([fk[:,[0,1]],fk[:,[1,2]],fk[:,[2,3]],fk[:,[3,0]]])
seen=np.zeros(n,bool); seen[V[:,0].argmax()]=True
while True:
    m=seen[adj[:,0]]^seen[adj[:,1]]
    if not m.any(): break
    seen[adj[m].ravel()]=True
fk=fk[seen[fk].all(1)]; new=np.cumsum(seen)-1; V=V[seen]; fk=new[fk]; print('手和小臂',len(V),len(fk),V.min(0).round(3),V.max(0).round(3))
H=V[np.linalg.norm(V-tip,axis=1)<.17]; c=H.mean(0); u,s,vt=np.linalg.svd(H-c,full_matrices=False); print('主轴',vt.round(3).tolist(),s)
ax,ay,az=vt
if (V.mean(0)-c)@ax>0: ax=-ax            # ax 指向指尖，az 是手掌朝的方向
az=np.cross(ax,ay); r,u,nz=np.cross(ax,az),ax,az; c=c+nz; F=fk
bv=BVHTree.FromPolygons([Vector(v) for v in V],F.tolist())
def hit(px,py,mid=True,back=0.):
    o=c+r*(px-500)*.00025-u*(py-500)*.00025; h=[]; p=Vector(o); d=Vector(-nz)
    while True:
        q,n,i,t=bv.ray_cast(p,d)
        if q is None: break
        h.append(np.array(q)); p=q+d*1e-5
    return (h[0]+h[1])/2 if len(h)>1 else None
J={'wrist':(545,830),'elbow':(560,985),
 'i':[(400,500),(363,372),(343,296),(334,212)],'m':[(487,488),(477,328),(463,235),(454,138)],'r':[(577,496),(582,345),(578,262),(570,167)],'p':[(655,520),(710,378),(733,310),(744,260)],
 't':[(425,770),(296,676),(248,566),(196,497)]}
P={k:(hit(*v) if isinstance(v,tuple) else [hit(*q) for q in v]) for k,v in J.items()}
for k,v in P.items(): print(k,np.round(v,4).tolist())
for k in 'imrpt': print(k,'节长毫米',[round(float(np.linalg.norm(b-a))*1000,1) for a,b in zip(P[k],P[k][1:])])
S=bpy.context.scene
for o in list(S.objects): bpy.data.objects.remove(o)
m=bpy.data.meshes.new('h'); m.from_pydata(V.tolist(),[],F.tolist()); h=bpy.data.objects.new('h',m); S.collection.objects.link(h)
a=bpy.data.armatures.new('a'); A=bpy.data.objects.new('a',a); S.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
def bone(n,x,y): b=a.edit_bones.new(n); b.head,b.tail=Vector(x),Vector(y)
bone('fore',P['elbow'],P['wrist'])
for k in 'imrp':
    s=P['wrist']+(P[k][0]-P['wrist'])*.22; bone(k+'0',s,P[k][0])
    for j in range(3): bone(f'{k}{j+1}',P[k][j],P[k][j+1])
for j in range(3): bone(f't{j+1}',P['t'][j],P['t'][j+1])
bpy.ops.object.mode_set(mode='OBJECT'); h.select_set(True); A.select_set(True); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
names=[g.name for g in h.vertex_groups]; W=np.zeros((len(V),len(names)))
for i,v in enumerate(m.vertices):
    for g in v.groups: W[i,g.group]=g.weight
s=W.sum(1); print('没有权重的点',int((s<1e-6).sum()),names); W/=np.maximum(s,1e-9)[:,None]
np.savez(out+'/rig.npz',V=V,F=F,W=W,names=names,n=nz,wrist=P['wrist'],elbow=P['elbow'],**{k:np.array(P[k]) for k in 'imrpt'})
