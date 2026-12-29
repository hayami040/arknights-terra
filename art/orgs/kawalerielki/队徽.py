"""四枚立体金属队徽。照 Avg_ac13_6…9.png 左边那枚金徽：厚片、一道宽倒角、各片前后错开、金面上有亮有暗的大块反光、边上一圈黑影。
用法：Blender -b -P 队徽.py -- <nearl|union|pinus|armorless> <lit|dark|sweep> 输出.png [边长]"""
import bpy, json, math, pathlib, sys
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; key, mood, out = A[:3]; size = int(A[3]) if len(A) > 3 else 1100
H = pathlib.Path(__file__).parent; L = json.load(open(H / '标志.json'))[key]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 160 if size > 900 else 64; sc.cycles.use_denoising = True; sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = size; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure = .55 if key == 'nearl' else .25
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print(e)
# 料子：底色、粗糙、第二种料子（菱格的红珐琅、铁上的刃口）
LOOK = dict(nearl=((1., .63, .23), .15, -17), union=((.74, .88, .77), .27, -17), pinus=((.90, .90, .88), .20, 17), armorless=((.36, .43, .44), .24, 17))[key]
def metal(name, col, rough, brushed=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = rough
    t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 7; t.inputs['Detail'].default_value = 6; c = n.nodes.new('ShaderNodeTexCoord'); g = n.nodes.new('ShaderNodeMapping'); g.inputs['Scale'].default_value = (.6, 40, 1) if brushed else (1, 1, 1); n.links.new(c.outputs['Object'], g.inputs['Vector']); n.links.new(g.outputs['Vector'], t.inputs['Vector'])
    r = n.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough * .75; r.inputs['To Max'].default_value = rough * 1.35; n.links.new(t.outputs['Fac'], r.inputs['Value']); n.links.new(r.outputs['Result'], b.inputs['Roughness'])
    if brushed: u = n.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .10; u.inputs['Distance'].default_value = .02; n.links.new(t.outputs['Fac'], u.inputs['Height']); n.links.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
main = metal('main', LOOK[0], LOOK[1], key == 'union'); side = metal('side', tuple(v * .35 for v in LOOK[0]), .35)
red = bpy.data.materials.new('red'); red.use_nodes = True; b = red.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.55, .012, .016, 1); b.inputs['Roughness'].default_value = .42; b.inputs['Specular IOR Level'].default_value = .25; b.inputs['Coat Weight'].default_value = .12
M = json.load(open(H / '_网格.json'))[key]; root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
def plate(q, thick, z, mat, tilt=(0, 0), lift=1.):
    d = bpy.data.meshes.new('p'); d.from_pydata([(a, b, c * lift if c >= 0 else -thick) for a, b, c in q['v']], [], q['f']); d.materials.append(mat); o = bpy.data.objects.new('p', d); o.location = (0, 0, z); o.rotation_euler = (*[math.radians(v) for v in tilt], 0); o.parent = root; sc.collection.objects.link(o)
for q in M['solids']:
    a = q['area']; cx, cy = q['at']; z, t, thick = 0, (0, 0), .20
    if key == 'nearl':                                   # 中间的盾最靠前；马头和两翼在后，往外侧偏一点，照出来的亮暗才不一样；剑压在最上面
        if a > .3 and abs(cx) < .3: z, thick = .09, .26
        elif abs(cx) > .3 and a > .08: z, t = -.02, (0, -5 if cx > 0 else 6)
        elif a < .02: z, thick = .12, .14
    if key == 'union': z = .10 if abs(cx) < .4 and cy < -.05 else 0
    if key == 'armorless': thick = .13
    plate(q, thick, z, main, t)
for q in M['holes']: plate(q, .04, -.075, red)            # 盾牌镂空的菱格里填红珐琅
root.rotation_euler = (math.radians(7), math.radians(-LOOK[2]), 0)
def card(loc, look, sx, sy, stops, power, col=(1, 1, 1), turn=0):
    """一块只照人不露面的灯板：横着分几段亮暗，金属面上才有成块的反光"""
    m = bpy.data.materials.new('c'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial'); e = n.nodes.new('ShaderNodeEmission'); r = n.nodes.new('ShaderNodeValToRGB'); s = n.nodes.new('ShaderNodeSeparateXYZ'); c = n.nodes.new('ShaderNodeTexCoord'); n.links.new(c.outputs['Generated'], s.inputs['Vector']); n.links.new(s.outputs['X'], r.inputs['Fac']); n.links.new(r.outputs['Color'], e.inputs['Color']); n.links.new(e.outputs['Emission'], o.inputs['Surface']); e.inputs['Strength'].default_value = power
    while len(r.color_ramp.elements) < len(stops): r.color_ramp.elements.new(.5)
    for q, (at, v) in zip(r.color_ramp.elements, stops): q.position = at; q.color = (*[v * k for k in col], 1)
    d = bpy.data.meshes.new('c'); d.from_pydata([(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)], [], [(0, 1, 2, 3)]); d.materials.append(m); q = bpy.data.objects.new('c', d); q.location = loc; v = (Vector(look) - Vector(loc)).to_track_quat('Z', 'Y').to_euler(); v.z += math.radians(turn); q.rotation_euler = v; q.visible_camera = False; sc.collection.objects.link(q)
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True; world.node_tree.nodes['Background'].inputs[0].default_value = (.03, .033, .04, 1)
s = 1 if LOOK[2] < 0 else -1; lit = dict(lit=1, dark=.05, sweep=.0)[mood]
if lit:
    # 正面的大平面照出来的是这块：一道亮、一道暗、再一片中间调，斜着
    card((s * 5.6, 1.6, 8), (0, 0, 0), 9, 9, [(0, .42), (.22, .62), (.40, 1), (.53, .88), (.59, .10), (.63, .14), (.70, .62), (1, .85)], (3.4 if key != 'armorless' else 4.2) * lit, (1, .97, .92), 38 * s)
    card((-s * 7, 5, 3), (0, 0, 0), 3, 10, [(0, 0), (.3, 1), (.7, 1), (1, 0)], 7 * lit); card((0, 9, 1.5), (0, 0, 0), 12, 2, [(0, .2), (.5, 1), (1, .2)], 8 * lit); card((0, -8, 2), (0, 0, 0), 9, 1.6, [(0, .2), (.5, 1), (1, .2)], 2.2 * lit, (1, .5, .4) if s > 0 else (.4, .7, 1))
    card((-s * 9, -1, -1.5), (0, 0, 0), 3, 9, [(0, .4), (.5, 1), (1, .4)], 4.5 * lit, (1, .20, .16) if s > 0 else (.08, .45, 1))
if mood == 'dark': card((-s * 9, 2, -2), (0, 0, 0), 2, 9, [(0, .4), (.5, 1), (1, .4)], 5, (1, .3, .25) if s > 0 else (.25, .6, 1)); card((s * 8, 5, -2), (0, 0, 0), 2, 9, [(0, .4), (.5, 1), (1, .4)], 2.4)
if mood == 'sweep': card((s * 5.6, 1.6, 8), (0, 0, 0), 9, 9, [(0, 0), (.44, 0), (.5, 1), (.56, 0), (1, 0)], 9, (1, 1, 1), 38 * s)
cam = bpy.data.cameras.new('c'); cam.lens = 100; o = bpy.data.objects.new('c', cam); o.location = (0, 0, 7.6); sc.collection.objects.link(o); sc.camera = o
sc.render.filepath = str(pathlib.Path(out).resolve()); bpy.ops.render.render(write_still=True)
