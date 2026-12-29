# 青蓝布：真的铺一块布，在几处捏住往里收，压出长褶，侧面一盏大灯。只出明暗（灰），颜色和印花在 textures.py 里上。
# Blender -b -P cloth.py -- 出图.png
import bpy,sys,math,random
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
NX,NY=112,70; W,H=3.6,2.25
me=bpy.data.meshes.new('c'); V=[((i/NX-.5)*W,(j/NY-.5)*H,.012+.004*math.sin(i*.31+j*.17)) for j in range(NY+1) for i in range(NX+1)]
F=[(j*(NX+1)+i,j*(NX+1)+i+1,(j+1)*(NX+1)+i+1,(j+1)*(NX+1)+i) for j in range(NY) for i in range(NX)]
me.from_pydata(V,[],F); uv=me.uv_layers.new()
for p in me.polygons:
    for li in p.loop_indices:
        v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(v.x/W+.5,v.y/H+.5)
ob=bpy.data.objects.new('c',me); sc.collection.objects.link(ob)
# 捏的地方：(x,y) 往 (dx,dy) 拉
PULL=[((-1.75,.2),(.17,-.06)),((-1.3,-1.05),(.05,.16)),((-.3,-1.1),(-.1,.13)),((1.7,.95),(-.16,-.05)),((.9,1.08),(.06,-.15)),((1.75,-.5),(-.17,.07)),((.8,-1.1),(.1,.13)),((-1.0,1.08),(-.05,-.12))]
pin=ob.vertex_groups.new(name='pin'); keys=[]
for (x,y),d in PULL:
    ids=[v.index for v in me.vertices if (v.co.x-x)**2+(v.co.y-y)**2<.05**2]; pin.add(ids,1,'REPLACE'); keys.append((ids,d))
hooks=[]
for k,(ids,d) in enumerate(keys):
    e=bpy.data.objects.new(f'e{k}',None); sc.collection.objects.link(e); e.location=me.vertices[ids[0]].co
    m=ob.modifiers.new(f'h{k}','HOOK'); m.object=e; m.vertex_indices_set(ids)
    e.keyframe_insert('location',frame=1); e.location=e.location+Vector((*d,.05)); e.keyframe_insert('location',frame=34); e.location.z-=.04; e.keyframe_insert('location',frame=46)
bpy.context.view_layer.update()
for m in ob.modifiers:
    if m.type=='HOOK': m.matrix_inverse=(m.object.matrix_world.inverted()@ob.matrix_world)
c=ob.modifiers.new('cloth','CLOTH'); s=c.settings; s.quality=5; s.mass=.25; s.tension_stiffness=25; s.compression_stiffness=25; s.shear_stiffness=8; s.bending_stiffness=2.2; s.vertex_group_mass='pin'; s.air_damping=2
c.point_cache.frame_end=80; c.collision_settings.distance_min=.004
bpy.ops.mesh.primitive_plane_add(size=8); fl=bpy.context.object; fl.modifiers.new('col','COLLISION'); fl.collision.cloth_friction=12
sub=ob.modifiers.new('s','SUBSURF'); sub.levels=0; sub.render_levels=3
for p in me.polygons: p.use_smooth=True
mt=bpy.data.materials.new('m'); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.6,.6,.6,1); b.inputs['Roughness'].default_value=.75
for k in('Sheen Weight',):
    if k in b.inputs: b.inputs[k].default_value=.3
me.materials.append(mt)
for f in range(1,61): sc.frame_set(f)
def area(loc,size,power,at=(0,0,0)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((-3.2,2.6,1.7),1.2,150); area((2,-1,5),5,60)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=3.2; co=bpy.data.objects.new('c',cam); co.location=(0,0,5); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
sc.render.resolution_x,sc.render.resolution_y=1600,1000; sc.render.image_settings.color_mode='BW'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
