"""档案那座吊屏：钢壳、一圈灯带、黑屏、吊索。照 Avg_bg_bg_arena_2.png（两面一个转角、上面灯带、厚边框）和红松林 PV 1:02.8。灭、亮各一张，底透明。
用法：Blender -b -P 吊屏.py -- <wide|tall> <off|on> 输出.png 几倍"""
import bpy, json, math, pathlib, random, sys
from mathutils import Vector
key, mood, out, times = sys.argv[sys.argv.index('--') + 1:][:4]; H = pathlib.Path(__file__).parent; D = json.load(open(H / '_吊屏.json'))[key]; W, HH = D['size']; on = mood == 'on'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_denoising = True; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = round(W * float(times)), round(HH * float(times)); sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'AgX'
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print(e)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.02, .022, .027, 1)
def mat(name, col, rough, metal=0, emit=None, power=0, grain=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if grain: t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = grain; t.inputs['Detail'].default_value = 8; r = n.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough * .7; r.inputs['To Max'].default_value = min(1, rough * 1.5); n.links.new(t.outputs['Fac'], r.inputs['Value']); n.links.new(r.outputs['Result'], b.inputs['Roughness'])
    return m
steel, bolt, cable, black = mat('steel', (.16, .175, .19), .42, .85, grain=3), mat('bolt', (.45, .47, .5), .3, 1), mat('cable', (.10, .11, .12), .5, .8), mat('black', (.013, .013, .009), .75)
def ribbon():
    """灯带：左红右蓝，一格格灯珠"""
    m = bpy.data.materials.new('ribbon'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.01, .01, .012, 1); b.inputs['Roughness'].default_value = .3
    if on:
        c = n.nodes.new('ShaderNodeTexCoord'); s = n.nodes.new('ShaderNodeSeparateXYZ'); r = n.nodes.new('ShaderNodeValToRGB'); n.links.new(c.outputs['Generated'], s.inputs['Vector']); n.links.new(s.outputs['X'], r.inputs['Fac']); e = r.color_ramp.elements; e[0].color = (.70, .008, .010, 1); e[1].color = (.004, .20, .62, 1); a = e.new(.40); a.color = (.30, .010, .022, 1); a = e.new(.60); a.color = (.040, .04, .17, 1); n.links.new(r.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
    return m
def mesh(V, F, m, loc=(0, 0, 0), rot=0):
    d = bpy.data.meshes.new('m'); d.from_pydata([tuple(v) for v in V], [], F); d.materials.append(m); o = bpy.data.objects.new('m', d); o.location = loc; o.rotation_euler = (0, math.radians(rot), 0); sc.collection.objects.link(o); return o
def plate(q, thick, turn=0, pivot=0):
    """turn 是真的转多少度：横向先拉宽，转过去以后看着还是原来的宽"""
    c = math.cos(math.radians(turn)); mesh([((a - pivot) / c, b, z if z >= 0 else -thick) for a, b, z in q['v']], q['f'], steel, (pivot, 0, 0), turn)
TURN = -20; piv = (362 - W / 2) / 100
plate(D['right'], .7)
if D['left']: plate(D['left'], .5, TURN, piv)
flat = lambda P, z, m, tilt: mesh([(a, b, z + (math.tan(math.radians(-TURN)) * (a - piv) if tilt else 0)) for a, b in P][::-1], [(0, 1, 2, 3)], m)
for i, q in enumerate(D['ribbons']): flat(q, -.05, ribbon(), i == 1)
for i, q in enumerate(D['screens']): flat(q, -.09, black, i == 1 and key == 'wide')
R = random.Random(3)
for px, py in ([(378, 74), (1374, 74 + 9), (378, 800), (1360, 791), (870, 76), (870, 797), (346, 78), (346, 798), (92, 100), (100, 764)] if key == 'wide' else [(48, 85), (772, 85), (62, 1078), (758, 1078), (410, 85), (410, 1078)]):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.034, depth=.06, location=((px - W / 2) / 100, (HH / 2 - py) / 100, .05)); bpy.context.object.data.materials.append(bolt)
for a, b in D['hang']:
    for dx in (-.045, .045): d = bpy.data.curves.new('c', 'CURVE'); d.dimensions = '3D'; d.bevel_depth = .018; q = d.splines.new('POLY'); q.points.add(1); q.points[0].co = (a[0] + dx, a[1], -.2, 1); q.points[1].co = (b[0] + dx, b[1], -.2, 1); d.materials.append(cable); sc.collection.objects.link(bpy.data.objects.new('c', d))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a[0], a[1] + .05, -.12)); o = bpy.context.object; o.scale = (.34, .20, .22); o.data.materials.append(steel); b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .03
def area(loc, sx, sy, e, col=(1, 1, 1)): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
k = 1 if on else .55
black.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .12
area((0, 9, 5), 12, 1.6, 900 * k, (.9, .95, 1)); area((-11, 0, 4), 2, 9, 700 * k, (1, .16, .12)); area((11, 0, 4), 2, 9, 700 * k, (.08, .45, 1)); area((0, -8, 5), 12, 1, 160 * k, (.7, .85, 1))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(W, HH) / 100; o = bpy.data.objects.new('c', cam); o.location = (0, 0, 30); sc.collection.objects.link(o); sc.camera = o
sc.render.filepath = str(pathlib.Path(out).resolve()); bpy.ops.render.render(write_still=True)
