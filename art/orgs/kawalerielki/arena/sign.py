"""看台上的灯牌：六边形的钢壳灯箱，两根立柱。只渲壳和柱子，中间空着放头像。用法：blender -b -P sign.py -- 输出.png [每单位像素，默认 4]
画布 112×150 单位，六边形中心在 (56, 50)，半径 39，一单位就是网页设计稿上的一像素。"""
import bpy, sys, math, pathlib
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import numpy as np
from kit import *  # noqa: E402,F403
argv = sys.argv[sys.argv.index('--') + 1:]; K = float(argv[1]) if len(argv) > 1 else 4; S = bpy.context.scene
hexa = lambda r, z: [[r * math.sin(a), -z, r * math.cos(a)] for a in np.arange(6) * PI / 3]                 # x 右、z 上、镜头从 -y 看
def loft(name, prof, m): v = np.array([p for r, z in prof for p in hexa(r, z)]); f = [[i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j] for i in range(len(prof) - 1) for j in range(6)]; return mesh(name, v, f, m)
shell = Mat('壳'); shell.put(base=(.16, .17, .19), metal=.9, rough=shell.ramp(shell.noise(.12, 6), .3, .7, .26, .46), normal=shell.bump(shell.noise(1.4, 4), .10, .25)); shell = shell.m; dark = solid('暗', (.02, .022, .026), .5, .5); line = glow('边', .80, 8, (.80, .66, .16))
loft('外壳', [(38.4, -9), (39.4, -8), (39.4, 5.2), (38.8, 6.2), (38.0, 6.2), (37.7, 5.6)], shell); loft('灯线', [(37.7, 5.6), (35.2, 5.0)], line); loft('内沿', [(35.2, 5.0), (35.0, 1.0)], dark)
for s in (-1, 1):
    rods('柱', [[s * 15.5, 4, -30]], [[s * 15.5, 4, -96]], 1.45, shell, 12); rods('撑', [[s * 15.5, 4, -47]], [[-s * 15.5, 4, -66]], .75, dark, 8); boxes('抱箍', [[s * 15.5, 2, -40]], [[5, 6, 3.2]], shell)
    for a in (PI / 3, 2 * PI / 3): lathe('钉', (s * 37.6 * math.sin(a), -6.2, 37.6 * math.cos(a)), [(0, 0)], shell, 6) if False else boxes('钉', [[s * 37.5 * math.sin(a) * .985, -6.3, 37.5 * math.cos(a) * .985]], [[1.6, .6, 1.6]], steel if False else shell)
def area(at, to, p, size, c): l = bpy.data.lights.new('面', 'AREA'); l.energy = p; l.size = size; l.color = c; o = bpy.data.objects.new('面', l); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
area((30, -120, 160), (0, 0, 0), 150000, 60, (.80, .92, 1)); area((-140, -60, 40), (0, 0, 0), 120000, 50, (1, .55, .50)); area((140, -60, 20), (0, 0, 0), 120000, 50, (.45, .70, 1)); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .065, 1)
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; c.type = 'ORTHO'; c.ortho_scale = 150; o.location = (0, -300, -25); o.rotation_euler = (PI / 2, 0, 0); c.clip_end = 1000
S.render.engine = 'CYCLES'; S.cycles.samples = 128; S.cycles.use_denoising = True; S.render.film_transparent = True; S.render.resolution_x, S.render.resolution_y = round(112 * K), round(150 * K); S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = argv[0]; bpy.ops.render.render(write_still=True)
