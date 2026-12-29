"""多利的小羊：先导 PV 1:40 里飘在晚霞里的那些。三个角度渲成一条，合成时缩小了撒在天上。用法：sheep.sh"""
import bpy, math, random, pathlib, sys
from mathutils import Vector, noise
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]; OUT = HERE.parents[3] / 'out/orgs/volcano/street/sheep.png'
import kit; kit.HAZE.update(near=1e6)
from kit import G, plain, lin
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = True; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
s.cycles.device = 'GPU'; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = 768, 256; s.view_settings.view_transform = 'Khronos PBR Neutral'
MAT = dict(wool=plain('羊毛', '#f7dfe4', .95), face=plain('脸', '#3a2430', .7), horn=plain('角', '#a07a5e', .5))
def blob(g, k, c, r, n=20, m=14, amp=0., f=3.): g.grid(k, [[tuple(Vector(c) + Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), -math.cos(a))) * (r * (1 + amp * noise.noise(Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))) * f + Vector(c) * 3)))) for b in [2 * math.pi * j / n for j in range(n + 1)]] for a in [math.pi * i / m for i in range(m + 1)]])
for q in range(3):
    r = random.Random(q); g = G(); blob(g, 'wool', (0, 0, 0), .92, 40, 28, .12, 2.6)
    for i in range(90): z = 1 - 2 * (i + .5) / 90; a = i * 2.399; w = math.sqrt(1 - z * z); blob(g, 'wool', (w * math.cos(a) * .86, w * math.sin(a) * .80, z * .80), r.uniform(.20, .30), 12, 9, .15)
    blob(g, 'face', (1.0, -.1, .12), .30); blob(g, 'face', (1.20, -.12, -.02), .20)
    for e in (-1, 1): g.tube('horn', [(.98 - .20 * math.cos(t) * 1.0, -.1 + e * (.26 + .05 * t), .24 + .20 * math.sin(t)) for t in [i * .45 for i in range(12)]], [.085 - .005 * i for i in range(12)], 8); [g.tube('face', [(x, e * .34 - .05, -.70), (x + .10 * (1 if x > 0 else -1), e * .38 - .05, -1.22)], .085, 8) for x in (-.42, .46)]
    [setattr(f, 'use_smooth', True) for o in g.put(MAT, f'羊{q}', ((q - 1) * 3.4, 0, 0), (-.5, .35, -1.1)[q]) for f in o.data.polygons]
def light(to, e, c, size): l = bpy.data.lights.new('灯', 'AREA'); l.energy = e; l.color = c; l.size = size; o = bpy.data.objects.new('灯', l); o.location = to; o.rotation_euler = Vector(to).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
light((7, 5, 4), 900, (1, .62, .62), 5); light((-6, -9, 5), 420, (.75, .55, 1), 6); w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#c98ac8'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
c = bpy.data.cameras.new('镜头'); o = bpy.data.objects.new('镜头', c); s.collection.objects.link(o); s.camera = o; o.location = (0, -20, 0); o.rotation_euler = (math.pi / 2, 0, 0); c.type = 'ORTHO'; c.ortho_scale = 10.2; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.render.filepath = str(OUT); bpy.ops.render.render(write_still=True); print('出图', OUT)
