"""纸底下那一条圣骏堡楼影：用近景那座城的教堂、钟楼、工业塔、板楼，一件件排成一排，从正前方平着拍。教堂和推进前看到的是同一座。
用法：art/orgs/autonomy/render.sh skyline [--w 4400]；上墨在 ink.py"""
import bpy, math, pathlib, random, sys
import numpy as np
from mathutils import Vector
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'out/orgs/autonomy'; sys.path[:0] = [str(ROOT / 'art/near/common'), str(ROOT / 'art/near/ursus')]
import city_junburg as J; from citykit import M
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; WPX = int(A[A.index('--w') + 1]) if '--w' in A else 2200
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.film_transparent = True
m0 = bpy.data.materials.new('墨'); m0.use_nodes = True; m0.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .55, .55, 1); m0.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
lit = bpy.data.materials.new('窗'); lit.use_nodes = True; lit.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.9, .9, .9, 1)
r = random.Random(7); TILT = math.tan(math.radians(4)); U = lambda x, y=0: J.UV(x, y)
def put(build, at, tall, x, depth=0):
    """build(m) 在原点堆一件；高 tall 像素，中心在横向 x 像素（0～2200）"""
    m = M(); build(m); P = np.concatenate([np.array(v) for v, f in m.d.values()]); z0 = J.DECK; P = P[P[:, 2] >= z0 - .02]; s = tall / 100 / (P[:, 2].max() - z0); cx = (P[:, 0].min() + P[:, 0].max()) / 2
    for k, (v, f) in m.d.items(): me = bpy.data.meshes.new(k); me.from_pydata([((a - cx) * s + (x - 1100) / 100, b * s + depth, (c - z0) * s - depth * TILT) for a, b, c in v], [], f); me.materials.append(lit if k in ('glow', 'glow2', 'white', 'lamp') else m0); o = bpy.data.objects.new(k, me); S.collection.objects.link(o)
fin = lambda h: (lambda w: lambda m: J.finblock(m, r, 0, 0, w, .12, h))(r.choice((.13, .17, .24, .30))); tower = lambda m: J.itower(m, r, 0, 0, .61, 1.2); slim = lambda m: J.slim(m, 0, 0, .46, 1.0); cool = lambda m: J.cooling(m, 0, 0, .19, .34); crane = lambda m: J.crane(m, 0, 0, .41, .4, .17); stack = lambda m: J.stacks(m, 0, 0, .33); clock = lambda m: J.clock(m, 0, 0, .32)
def court(h, w=.25): return lambda m: J.court(m, r, -w / 2, w / 2, -.08, .08, h, .10, '=')
put(lambda m: J.church(m, r), 0, 172, 822)                                      # 教堂：1440 的窗口里在左边三分之一处
for b, t, x, d in ((clock, 74, 716, -1), (clock, 62, 936, -1), (fin(.30), 88, 1010, 1), (fin(.46), 150, 1066, 2), (fin(.26), 78, 1130, 0), (tower, 132, 1190, 1), (fin(.22), 66, 1256, 0), (cool, 82, 1330, 2), (cool, 70, 1402, 2), (fin(.5), 138, 1470, 1), (fin(.28), 86, 1540, 0), (slim, 154, 1602, 1), (fin(.34), 104, 1662, 1), (crane, 128, 1730, 2), (fin(.24), 80, 1790, 0), (fin(.42), 126, 1862, 1), (stack, 120, 1936, 2), (fin(.3), 90, 1998, 0), (fin(.5), 146, 2072, 1), (tower, 140, 2146, 2), (fin(.3), 92, 2190, 0),
                   (fin(.26), 78, 640, 1), (slim, 118, 586, 2), (fin(.4), 112, 528, 1), (fin(.24), 70, 462, 0), (tower, 136, 398, 2), (fin(.34), 96, 332, 1), (cool, 78, 258, 2), (fin(.28), 84, 190, 0), (fin(.48), 140, 122, 1), (stack, 110, 60, 2), (fin(.3), 92, 10, 0)): put(b, 0, t, x, d * 3)
for i in range(34): put(court(r.uniform(.10, .20), r.choice((.3, .42, .55))), 0, r.uniform(26, 52), i * 68 + r.uniform(-20, 20), -5)
for i in range(26): put(fin(r.uniform(.2, .4)), 0, r.uniform(48, 84), i * 88 + r.uniform(-30, 30), 9) if abs(i * 88 - 822) > 110 else None          # 前面一排矮楼，把脚下填实
sun = bpy.data.lights.new('光', 'SUN'); sun.energy = 3.2; sun.angle = .2; o = bpy.data.objects.new('光', sun); o.rotation_euler = (math.radians(58), 0, math.radians(-48)); S.collection.objects.link(o)
w = bpy.data.worlds.new('天'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .35; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
c = bpy.data.cameras.new('镜头'); cam = bpy.data.objects.new('镜头', c); S.collection.objects.link(cam); S.camera = cam; c.type = 'ORTHO'; c.ortho_scale = 22; c.clip_end = 200; p = math.radians(4); cam.location = (0, -60 * math.cos(p), 60 * math.sin(p) + 1.0); cam.rotation_euler = (math.pi / 2 - p, 0, 0)
S.render.resolution_x = WPX; S.render.resolution_y = round(WPX * 200 / 2200); S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = str(OUT / 'skyline.png'); bpy.ops.render.render(write_still=True); print('出图', S.render.filepath)
