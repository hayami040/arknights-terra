"""火：流体模拟，火从肋骨下、台面、翼尖和眼眶里窜上来。脊背和头不当火源，不然火把骨架盖住。
Blender -b --factory-startup --python burn.py -- <骨架文件夹> <存哪> <格子数> <帧数> [head]
写 head 只算头上的火：地方小、格子细，火舌才分得出来；整座像那一份里头附近的火由 square.py 关掉。
燃烧慢火才长：burning_rate .25、浮力 7；快了就短，像棉花。"""
import bpy, sys, math, os, time, numpy as np
from mathutils import Vector as V, noise
A = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT, RES, N = A[:4]; HEAD = 'head' in A[4:]; RES, N = int(RES), int(N); S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
P_ = math.radians(55); fw = V((0, math.cos(P_), -math.sin(P_))); up = V((0, math.sin(P_), math.cos(P_))); eye = V((0, 0, 24))
def cv(X, Y, z): d = fw + V((1, 0, 0)) * ((X - 720) / 1250) - up * ((Y - 450) / 1250); return eye + d * ((24 - z) / -d.z)
def at(x, y, z): return cv(720 + (x - 810) * .82, .82 * y + 16, z)
px = lambda z: .82 * (24 - z) / math.sin(P_) / 1250
VS, FS, WS = [], [], []
def ridge(q, k): return noise.noise(q * .55 + V((3, k, 7))) + .5 * noise.noise(q * 1.4 + V((k, 0, 0)))
Q = np.load(f'{SRC}/skull.npz')['v']; L_ = np.load(f'{SRC}/skull_local.npz')['v']
if HEAD: from mathutils.kdtree import KDTree; T_ = KDTree(len(Q[::20])); [T_.insert(q, i) for i, q in enumerate(Q[::20])]; T_.balance()
for part in ('skull',) if HEAD else ('trunk', 'withers', 'left', 'leftwing', 'right', 'rightwing', 'claw'):
    z = np.load(f'{SRC}/{part}.npz'); me = bpy.data.meshes.new(part); me.from_pydata(z['v'].tolist(), [], z['f'].tolist()); o = bpy.data.objects.new(part, me); S.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .05 if HEAD else .12
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); k = len(VS); mid = at(846, 206, 8.35), at(827, 486, 7.0)
    for v in e.vertices:
        q = v.co.copy(); s = max(0, min(1, (q.y - mid[1].y) / (mid[0].y - mid[1].y))); ax = mid[1].x + (mid[0].x - mid[1].x) * s; side = abs(q.x - ax); r = ridge(q, 1); w = max(0, min(1, (r + .10) * 3))
        if HEAD:          # 眉骨和角根、眼眶里、下颌；嘴尖和鼻梁不冒火，留着看那道亮
            u, v, _ = L_[T_.find(q)[1] * 20]; r = noise.noise(q * 2.2 + V((5, 1, 2))) + .4 * noise.noise(q * 5); w = max(0, min(1, (r + .02) * 3.2)) * (1. if v > .38 and u < .42 else .8 if .12 < u < .55 and -.05 < v < .2 else .9 if v < -.12 and .15 < u < .85 else .5 if u < .12 else 0)
        elif part == 'trunk': w *= max(0, min(1, (side - .55) / .3)) * (q.z < 7.2) if q.y < mid[0].y + .2 else .7 * w
        elif part == 'withers': w = max(0, min(1, (r + .05) * 3)) * max(0, min(1, (q.z - 8.9) / .8)) * .85
        elif part in ('leftwing', 'rightwing'): w = max(0, min(1, (r - .02) * 3.4)) * .9
        elif part in ('left', 'right'): w = max(0, min(1, (r + .02) * 3)) * (.9 if q.z > 3.6 else .22)
        else: w *= .4
        VS.append(tuple(q)); WS.append(w)
    FS += [tuple(i + k for i in f.vertices) for f in e.polygons]; bpy.data.objects.remove(o)
me = bpy.data.meshes.new('fuel'); me.from_pydata(VS, [], FS); fuel = bpy.data.objects.new('fuel', me); S.collection.objects.link(fuel); g = fuel.vertex_groups.new(name='burn'); [g.add([i], w, 'REPLACE') for i, w in enumerate(WS) if w > .01]; fuel.hide_render = True; print('火源', len(VS), '点')
def pad(c, r, n=18, seed=0):
    v = [tuple(c)] + [(c.x + r * math.cos(t * 2 * math.pi / n) * (1 + .3 * noise.noise(V((t * .7, seed, 0)))), c.y + r * math.sin(t * 2 * math.pi / n) * (1 + .3 * noise.noise(V((t * .7, 0, seed)))), c.z) for t in range(n)]; m = bpy.data.meshes.new('pad'); m.from_pydata(v, [], [(0, 1 + t, 1 + (t + 1) % n) for t in range(n)]); o = bpy.data.objects.new('pad', m); S.collection.objects.link(o); o.hide_render = True; return o
pads = [] if HEAD else [pad(at(x, y, 1.82), r * px(1.8), seed=i) for i, (x, y, r) in enumerate(((690, 400, 54), (640, 330, 44), (765, 325, 48), (770, 420, 34), (600, 420, 34), (555, 470, 24), (960, 365, 58), (1015, 315, 44), (930, 300, 46), (1005, 440, 36), (930, 445, 36), (850, 250, 44), (720, 262, 34), (980, 258, 34)))]
high = [] if HEAD else [pad(at(x, y, z), r * px(z), seed=40 + i) for i, (x, y, z, r) in enumerate(((846, 176, 7.2, 46), (800, 196, 6.2, 40), (892, 196, 6.2, 40), (760, 216, 4.6, 40), (935, 214, 4.6, 42), (846, 128, 8.8, 26)))]          # 肩后那一大片往上窜的火
def flow(o, amount, dist, vg=None, size=1.1, rush=2.5):
    m = o.modifiers.new('f', 'FLUID'); m.fluid_type = 'FLOW'; f = m.flow_settings; f.flow_type = 'FIRE'; f.flow_behavior = 'INFLOW'; f.fuel_amount = amount; f.temperature = 1.4; f.surface_distance = dist; f.volume_density = 0; f.use_plane_init = True; f.subframes = 2; f.use_initial_velocity = True; f.velocity_coord = (0, 0, rush)
    f.use_texture = True; t = bpy.data.textures.new('n', 'CLOUDS'); t.noise_scale = .8; t.contrast = 2.4; t.intensity = .95; f.noise_texture = t; f.texture_map_type = 'AUTO'; f.texture_size = size; f.texture_offset = 0; f.keyframe_insert('texture_offset', frame=1); f.texture_offset = N * .22; f.keyframe_insert('texture_offset', frame=N + 1)
    if vg: f.density_vertex_group = vg
flow(fuel, 1.0, 1.2, 'burn', *((.45, .8) if HEAD else ())); [flow(q, 1.5, 1.0) for q in pads]; [flow(q, 1.3, 1.0, rush=3.2) for q in high]
X0, X1 = -9.3, 10.6; Y0, Y1 = at(845, 640, 4).y - 1.2, at(845, 215, 1.7).y + 6.5; Z0, Z1 = .8, 15.2
if HEAD: (X0, Y0, Z0), (X1, Y1, Z1) = (Q.min(0) - .45).tolist(), (Q.max(0) + np.array([.45, .9, 2.4])).tolist()
bpy.ops.mesh.primitive_cube_add(size=1, location=((X0 + X1) / 2, (Y0 + Y1) / 2, (Z0 + Z1) / 2)); D = bpy.context.object; D.name = 'dom'; D.scale = (X1 - X0, Y1 - Y0, Z1 - Z0); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
d = D.modifiers.new('f', 'FLUID'); d.fluid_type = 'DOMAIN'; d = d.domain_settings; d.domain_type = 'GAS'; d.resolution_max = RES; d.use_noise = True; d.noise_scale = 2; d.noise_strength = 1.1; d.noise_pos_scale = 2; d.use_adaptive_domain = False
d.vorticity = .12; d.alpha = 0; d.beta = 7; d.burning_rate = .55 if HEAD else .25; d.flame_smoke = 0; d.flame_vorticity = .35; d.flame_ignition = 1.2; d.flame_max_temp = 2.6; d.time_scale = 1.1 if HEAD else 1.5; d.cfl_condition = 4; d.timesteps_max = 3
for q in ('front', 'back', 'left', 'right', 'top', 'bottom'): setattr(d, 'use_collision_border_' + q, q == 'bottom')
d.cache_directory = OUT; d.cache_type = 'ALL'; d.cache_frame_start = 1; d.cache_frame_end = N; S.frame_start = 1; S.frame_end = N; d.cache_data_format = 'OPENVDB'; d.openvdb_cache_compress_type = 'BLOSC'
OUT = os.path.abspath(OUT); d.cache_directory = OUT; os.makedirs(OUT, exist_ok=True); os.chdir(OUT); t = time.time();          # 流体那一套会在当前文件夹里留一个 waveletNoiseTile.bin，让它落在结果旁边
bpy.context.view_layer.objects.active = D; D.select_set(True); bpy.ops.fluid.bake_all(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o is not D]; bpy.ops.wm.save_as_mainfile(filepath=OUT + '/dom.blend')          # square.py 从这里把火拿进场景
print('烘完', RES, N, round(time.time() - t), '秒', flush=True)
