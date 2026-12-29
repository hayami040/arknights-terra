"""把几个形各拍一张小样，看长相。blender -b --python look.py -- 名,名 输出.png"""
import sys, math, pathlib, numpy as np, bpy
A = sys.argv[sys.argv.index('--') + 1:]; ROOT = pathlib.Path(__file__).resolve().parents[4]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .33, .3, 1)
names = A[0].split(',')
for i, n in enumerate(names):
    for j, t in enumerate((0, 40)):
        d = np.load(ROOT / f'out/orgs/menat/hall/shape_{n}.npz'); me = bpy.data.meshes.new(n); me.from_pydata(d['v'].tolist(), [], d['f'].tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); o.location = ((i * 2 + j) * 1.3, 0, 0); o.rotation_euler.z = math.radians(t)
W = len(names) * 2 * 1.3; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = W; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = (W / 2 - .65, -8, .5); o.rotation_euler = (math.pi / 2, 0, 0); S.camera = o
l = bpy.data.lights.new('l', 'SUN'); l.energy = 4; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.rotation_euler = (math.radians(50), 0, math.radians(-50)); S.world = bpy.data.worlds.new('w'); S.world.color = (.25, .25, .28)
S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x, S.render.resolution_y = 1600, round(1600 * 1.2 / W); S.render.filepath = A[1]; bpy.ops.render.render(write_still=True)
