"""破口底下的际崖城旧址，从正上方拍。圆湖，倒在水里的塔、摩天轮残架、断掉的彩色滑道，塌下来的穹顶片，断轨。
依据：Avg_bg_30_g3（倒掉的水上乐园，湖还在）、g9（塌掉的隧道和铁轨）、Avg_30_i01（塔原来的样子）。爆发以后官方没画过，这是拿爆发前的两张图拼的。
用法（经 ruins.sh 排队）：<Blender> -b --factory-startup --python art/orgs/acahualla/ruins.py -- 输出.png [--small]     画面 1020×400 设计稿像素，湖心在左起 500、上起 260"""
import sys, math, random
import bpy
from mathutils import Vector, Matrix
out = sys.argv[sys.argv.index('--') + 1]; small = '--small' in sys.argv; R = random.Random(9)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 40 if small else 96; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = True
    S.cycles.device = 'GPU'
except Exception as e: print(e)
S.render.resolution_x, S.render.resolution_y = (1020, 400) if small else (2040, 800)
U = .01; at = lambda x, y: ((x - 500) * U, (260 - y) * U)                         # 设计稿像素 → 场景，湖心是原点
hexc = lambda s: tuple(((int(s[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)) + (1,)
MAT = {}
def mat(c, rough=.8, metal=0):
    k = (c, rough)
    if k not in MAT: m = bpy.data.materials.new(c); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = hexc(c); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; MAT[k] = m
    return MAT[k]
def mesh(v, f, m, M=None):
    me = bpy.data.meshes.new('m'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('o', me); S.collection.objects.link(o)
    if M: o.matrix_world = M
    return o
CUBE = ([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def box(M, x, y, z, w, d, h, m, tilt=(0, 0, 0)): return mesh(*CUBE, m, M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(tilt[2], 4, 'Z') @ Matrix.Rotation(tilt[1], 4, 'Y') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Diagonal((w, d, h, 1)))
I = Matrix.Identity(4); WHITE, STEEL, DARK = mat('#c9cbc6'), mat('#7f8a8c', .5, .4), mat('#3b4448')
# 地：碎石坡，越往湖边越低
N = 150; vs, fs = [], []; seed = [(R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 6)) for _ in range(40)]
def rough(x, y): return sum(math.sin(x * a * (1 + i * .22) + y * b * (1 + i * .22) + c) / (1 + i * .16) for i, (a, b, c) in enumerate(seed)) / 9
W, H = 12, 6
for j in range(N + 1):
    for i in range(N + 1):
        x, y = (i / N - .5) * W, (j / N - .5) * H; r = math.hypot(x, y) + .05 * math.sin(math.atan2(y, x) * 7); z = min(.20, max(-.35, (r - 1.24) * .30)) + .10 * rough(x * 1.6, y * 1.6) * min(1, max(0, r - 1.15)); vs.append((x, y, z))
for j in range(N):
    for i in range(N): a = j * (N + 1) + i; fs.append((a, a + 1, a + N + 2, a + N + 1))
mesh(vs, fs, mat('#59626a', .95))
ring = [(1.40 * math.cos(t * math.pi / 60) * f, 1.40 * math.sin(t * math.pi / 60) * f, .012 + (f - .86) * .32) for f in (.88, 1) for t in range(120)]; mesh(ring, [(t, (t + 1) % 120, 120 + (t + 1) % 120, 120 + t) for t in range(120)], mat('#8f9290', .95))          # 原来那圈沙岸，蒙了灰
wa = mesh([(1.27 * math.cos(t * math.pi / 60), 1.27 * math.sin(t * math.pi / 60), .03) for t in range(120)], [tuple(range(120))], mat('#1f4a62', .10))
# 塔：断成三截倒下来，每截是框架加一层层楼板
def tower(x, y, a, n, w, z=.16, lean=.0):
    M = Matrix.Translation((*at(x, y), z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(lean, 4, 'Y')
    for i in range(n + 1):
        box(M, i * .13, 0, 0, .030, w * R.uniform(.9, 1.05), w * .8, WHITE if i % 3 else STEEL, (0, R.uniform(-.06, .06), 0))
    for sy in (-1, 1):
        for sz in (-1, 1): box(M, n * .065, sy * w * .48, sz * w * .38, n * .13, .026, .026, STEEL)
    for i in range(n):
        if R.random() < .6: box(M, i * .13 + .065, R.choice((-1, 1)) * w * .49, 0, .15, .012, w * .5, mat('#9aa9ad'), (0, .6 * R.choice((-1, 1)), 0))
tower(452, 270, .42, 7, .42); tower(560, 232, -.55, 4, .34, .20, .12); tower(420, 330, 2.7, 3, .30, .10, -.15)
# 摩天轮：歪在水里，少了一段
M = Matrix.Translation((*at(462, 205), .12)) @ Matrix.Rotation(.45, 4, 'Y') @ Matrix.Rotation(-.25, 4, 'X')
for i in range(26):
    if 17 <= i <= 20: continue
    a = i * math.tau / 26
    for rr in (.42, .34): box(M, rr * math.cos(a), rr * math.sin(a), 0, .022, rr * .25, .022, WHITE, (0, 0, a))
    if i % 3 == 0: box(M, .19 * math.cos(a), .19 * math.sin(a), 0, .36, .010, .010, STEEL, (0, 0, a)); box(M, .46 * math.cos(a), .46 * math.sin(a), 0, .07, .07, .06, mat(R.choice(('#a8604a', '#5f8f96', '#b29a4e'))), (0, .3, a))
# 滑道：几条并排的彩条，从岸上断进水里
for k, c in enumerate(('#b5893f', '#c9c3b2', '#4f7f94', '#8c5a72', '#6f9a86')):
    M = Matrix.Translation((*at(585 + k * 9, 300 + k * 3), .10)) @ Matrix.Rotation(-.95, 4, 'Z')
    for i in range(8 if k % 2 else 11): t = i / 11; box(M, i * .10, .10 * math.sin(t * 2.6), .10 - t * .16, .112, .075, .02, mat(c, .6), (0, .12, .10 * math.cos(t * 2.6)))
# 穹顶的白片：大小不一的弯三角，摔在四周；几栋白房塌了角
for _ in range(58):
    while True:
        x, y = R.uniform(10, 1010), R.uniform(20, 390)
        if math.hypot(x - 500, y - 260) > 165: break
    s = R.uniform(.12, .42); a = R.uniform(0, 6.28); M = Matrix.Translation((*at(x, y), .30 + R.uniform(0, .10))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(R.uniform(-.5, .5), 4, 'X') @ Matrix.Rotation(R.uniform(-.4, .4), 4, 'Y')
    v = [(-s * .5, -s * .5, 0), (s * .55, -s * .42, 0), (s * R.uniform(-.2, .2), s * .7, .05)]; v += [(p[0], p[1], p[2] - .03) for p in v]; mesh(v, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], WHITE if R.random() < .75 else mat('#8fa3ad'), M)
for x, y, a, w, d in ((250, 215, .3, .62, .34), (205, 300, -.2, .46, .40), (330, 130, .8, .52, .30), (720, 170, -.35, .66, .36), (800, 285, .15, .50, .42), (690, 330, .6, .40, .30), (905, 200, -.6, .55, .32), (110, 165, .1, .48, .36)):
    M = Matrix.Translation((*at(x, y), .30)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(R.uniform(-.16, .16), 4, 'Y'); box(M, 0, 0, .06, w, d, .18, WHITE); box(M, w * .12, d * .05, .18, w * .55, d * .7, .12, mat('#aab0ae')); box(M, -w * .3, d * .1, .16, w * .2, d * .5, .015, mat('#4e6a58')); box(M, w * .55, -d * .3, .0, w * .3, d * .4, .05, WHITE, (.5, .3, .4))
# 断轨
def rail(x, y, a, n):
    M = Matrix.Translation((*at(x, y), .27)) @ Matrix.Rotation(a, 4, 'Z')
    for i in range(n): box(M, i * .085, 0, 0, .030, .26, .03, mat('#5a4a3c'), (0, R.uniform(-.1, .1), R.uniform(-.08, .08)))
    for s in (-1, 1): box(M, n * .0425, s * .085, .03, n * .085 * R.uniform(.8, 1), .018, .03, mat('#7a5e4a', .5, .3))
rail(20, 262, .12, 19); rail(222, 368, -.18, 13); rail(790, 372, .22, 22)
for _ in range(900):
    x, y = R.uniform(0, 1020), R.uniform(0, 400)
    if math.hypot(x - 500, y - 260) < 138: continue
    s = R.uniform(.02, .09); box(I, *at(x, y), .22 + rough(at(x, y)[0] * 1.6, at(x, y)[1] * 1.6) * .1 + s * .4, s, s * R.uniform(.5, 1), s * .7, R.choice((WHITE, mat('#6b757b'), DARK, DARK)), (R.uniform(0, 1), R.uniform(0, 1), R.uniform(0, 3)))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 10.2; o = bpy.data.objects.new('c', cam); x, y = at(510, 200); o.location = (x, y, 9); S.collection.objects.link(o); S.camera = o
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.1; sun.angle = .12; sun.color = (.80, .92, 1); o = bpy.data.objects.new('s', sun); o.rotation_euler = Vector((.75, -.60, -.70)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .52, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .32
S.render.filepath = out; bpy.ops.render.render(write_still=True)
