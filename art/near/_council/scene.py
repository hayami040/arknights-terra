"""近景的 Blender 场景：地形、海、太阳、镜头、城。镜头的俯角朝向和太阳方向读远景，本国只能改站在哪、看哪、镜头多宽、太阳多高多强什么颜色。
用法：art/near/common/render.sh <国> [--w 1600] [--samples 24] [--draft 粗体块加共用地形] [--tag 取景代号] [--only 城的代号 只看这一座]
城：有 city_<代号>.py 就用它，没有就用 blocks.py 里同名的函数，再没有就用通用粗体块。本国有 scene_hook.py 时，渲染前会调用里面的 build(api)（接口见说明书第 8 节）"""
import bpy, sys, json, math, pathlib, importlib, types, numpy as np
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
if not (pathlib.Path(__file__).resolve().parent / 'nation.py').exists(): sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'common'))
import nation; L, opt, A = nation.args(__doc__); import kit as K, citykit, blocks_common, fine, skin
if not L['ground'].exists(): nation.die(f'还没有地形，先跑 go.sh {L["dir"]} ground' + (' --draft' if L['draft'] else ''))
W = np.load(L['ground']); H = W['H']; res, X0, Y0 = (float(W[k]) for k in ('res', 'X0', 'Y0')); c0 = L['camera']; cx, cy = c0['target']; S, V = L['S'], L['V']; HERE = L['home_dir']; only = opt('only'); w = L['w']; SMOOTH = json.load(open(HERE / 'push.json')).get('smooth', [])
if abs(float(W['S']) - S) > 1e-6 or abs(float(W['V']) - V) > 1e-6 or [int(X0), int(Y0)] != [int(q) for q in L['crop'][:2]]: nation.die('镜头改过，地形还是旧镜头的：先重跑 ground')
if not L['draft'] and (HERE / 'terrain.py').exists() and (HERE / 'terrain.py').stat().st_mtime > L['ground'].stat().st_mtime: print('注意：terrain.py 比 ground.npz 新，地形可能是旧的')
floor = 0. if L['has_sea'] else -1e9
def ground(x, y): return float(H[min(max(int((y - Y0) / res), 0), H.shape[0] - 1), min(max(int((x - X0) / res), 0), H.shape[1] - 1)])
s = K.reset('CYCLES', int(opt('samples', '24'))); s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.render.resolution_x = w; s.render.resolution_y = round(w * .625); s.render.resolution_percentage = 100
BASE = json.load(open(L['ground'].parent / 'base.json')) if (L['ground'].parent / 'base.json').exists() else {}
for n, q in {**L['cities'], **L['hamlets']}.items():
    if n in BASE: q.setdefault('base', BASE[n])
INDEX = {**{n: 10 + i for i, n in enumerate(L['cities'])}, **{n: 20 + i for i, n in enumerate(L['hamlets'])}}

def terrain():
    st = 1 if w > 2000 else 2; h = H[::st, ::st]; c = W['C'][::st, ::st]; n, m = h.shape; X, Y = np.meshgrid(X0 + (np.arange(m) * st + .5) * res - cx, cy - (Y0 + (np.arange(n) * st + .5) * res)); me = bpy.data.meshes.new('地'); co = np.stack([X, Y, h], -1).reshape(-1, 3).astype(np.float32); i = np.arange(n * m).reshape(n, m); q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c, np.ones((n, m, 1), np.float32)], -1).ravel()); o = bpy.data.objects.new('地', me); K.link(o); o.pass_index = 1
    mt, nt, b, _ = K._nodes('地'); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'C'; nt.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .15; me.materials.append(mt); return o
def sea(): bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, 0)); o = bpy.context.object; o.pass_index = 2; o.data.materials.append(K.paint('海', L['far']['sea'], rough=.2, vary=0)); return o
def light():
    az, el = math.radians(L['SUN']['az']), math.radians(L['SUN']['el']); d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); l = bpy.data.lights.new('太阳', 'SUN'); l.energy = L['SUN']['energy']; l.color = L['SUN']['color']; l.angle = math.radians(L['SUN'].get('angle', 1.2)); o = bpy.data.objects.new('太阳', l); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); K.link(o)
    wd = bpy.data.worlds.new('天'); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (*K.lin(L['SKY']), 1); bg.inputs[1].default_value = L['SKY_E']; return o
def camera():
    p, y = math.radians(L['pitch']), math.radians(L['yaw']); d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); cam = bpy.data.cameras.new('镜头'); o = bpy.data.objects.new('镜头', cam); K.link(o); o.location = d * c0['dist']; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.angle = math.radians(c0['fov']); cam.clip_start = 1 * min(S, 1); cam.clip_end = 6000; s.camera = o; return o
def base(q):
    """城落在多高：近景里量出来的（ground.py 写在 base.json）；没有就现量，脚下一圈地势的第 sit 个百分位"""
    if 'base' in q: return max(.3 * V if L['has_sea'] else -1e9, q['base'])
    r, (x, y) = q['r'], q['at']; return max(.3 * V if L['has_sea'] else -1e9, float(np.percentile([ground(x + r * f * math.cos(t), y + r * f * math.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70))))
HERO = json.load(open(HERE / 'push.json'))['city']; skin.start()
def dress(me, k, lo):
    """走近了看的那座城：记下每个顶点在料里的位置，圆的东西磨圆"""
    a = me.attributes.new('lo', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array(lo, np.float32).ravel()); k in skin.SMOOTH and (me.shade_smooth(), me.set_sharp_from_angle(angle=math.radians(skin.SMOOTH[k])))
def city(n, q):
    if q.get('hook'): return
    near = False
    f = HERE / f'city_{n}.py'; B = importlib.import_module('blocks') if (HERE / 'blocks.py').exists() else None
    if f.exists() and (not L['draft'] or '--models' in A): mod = importlib.import_module('city_' + n); near = n == HERO; m = fine.M() if near else citykit.M(); mod.build(m); MT = mod.MAT
    elif B and hasattr(B, n): m = B.M(); getattr(B, n)(m); wall, deep, glow = B.PAL[n]; col = dict(wall=wall, deep=deep, glow=glow, red='#c8432c', rock='#4c5a5c', snow='#cdd6da', lake='#6b8296', deck='#b9bdb8'); MT = {k: (c, .7, 2.2 if k == 'glow' else .16 if k == 'red' else 0) for k, c in col.items()}
    else: m = citykit.M(); MT = blocks_common.build(m, n, q)
    faces = sum(len(f_) for _, f_ in m.d.values()); faces > 2500000 and print('注意：', n, '有', faces, '个面，超过 250 万')
    r, hz = q['r'], q.get('hz', 1); a = math.radians(q.get('rot', 0)); x, y = q['at']; z = base(q); ob = bpy.data.objects
    for k, (v, f_) in m.d.items(): me = bpy.data.meshes.new(n + k); me.from_pydata([((X * math.cos(a) - Y * math.sin(a)) * r + x - cx, (X * math.sin(a) + Y * math.cos(a)) * r + cy - y, Z * r * hz + z) for X, Y, Z in v], [], f_); me.update(); near and dress(me, k, m.lo[k]); n in SMOOTH and (me.shade_smooth(), me.set_sharp_from_angle(angle=math.radians(34))); o = ob.new(n + k, me); K.link(o); o.pass_index = INDEX[n]; me.materials.append(skin.make(k, MT[k]) if near else K.paint(n + k, MT[k][0], rough=MT[k][1], vary=.03, emit=MT[k][2]))
def zoom(cam, q):
    from bpy_extras.object_utils import world_to_camera_view; bpy.context.view_layer.update(); x, y = q['at']; u = world_to_camera_view(s, cam, Vector((x - cx, cy - y, ground(x, y) + q['r'] * q.get('zh', .22)))); e = world_to_camera_view(s, cam, Vector((x - cx + q['r'], cy - y, ground(x, y)))); z = 1 / (2.75 * abs(e.x - u.x)); c = cam.data; w0 = 2 * math.tan(c.angle / 2); c.angle = 2 * math.atan(w0 / z / 2); c.shift_x = (u.x - .5) * z; c.shift_y = (u.y - .5) * z * s.render.resolution_y / s.render.resolution_x; print('放大', round(z, 2), '倍；成品 3200 宽时这一框宽', round(3200 / z), '像素')

SUN = light(); LAND = terrain(); SEA = sea() if L['has_sea'] else None
for n, q in {**L['cities'], **L['hamlets']}.items():
    if not only or n == only: city(n, q)
cam = camera()
if (HERE / 'scene_hook.py').exists(): import scene_hook; scene_hook.build(types.SimpleNamespace(bpy=bpy, K=K, scene=s, L=L, S=S, V=V, sun=SUN, land=LAND, sea=SEA, cam=cam, only=only, draft=L['draft'], ground=ground, base=base, index=INDEX, world=lambda x, y: (x - cx, cy - y), M=citykit.M))
if only: only in INDEX or nation.die(f'没有叫 {only} 的城，有：{list(INDEX)}'); zoom(cam, {**L['cities'], **L['hamlets']}[only])
vl = bpy.context.view_layer; bpy.context.view_layer.update()
for a in ('normal', 'position', 'object_index', 'diffuse_color', 'emit'): setattr(vl, 'use_pass_' + a, True)
vl.use_pass_z = True; out = L['out_dir'] / f'h_{only}' / (opt('name', 'v') + '.npz') if only else L['wdir'] / 'render.npz'; out.parent.mkdir(parents=True, exist_ok=True); r = s.render; ims = r.image_settings
if hasattr(ims, 'media_type'): ims.media_type = 'MULTI_LAYER_IMAGE'
ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'; r.filepath = str(out.with_suffix('.exr')); bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio
f = oiio.ImageInput.open(str(out.with_suffix('.exr'))); D = {}; k = 0
while f.seek_subimage(k, 0):
    sp = f.spec(); a = f.read_image(k, 0, 0, sp.nchannels, 'float'); g = {}
    for i, c in enumerate(sp.channelnames): g.setdefault(c.rsplit('.', 1)[0], []).append((c.rsplit('.', 1)[1], i))
    for n, ch in g.items(): o = {x: i for x, i in ch}; key = next((q for q in ('RGBA', 'RGB', 'XYZ', 'Z', 'X', 'V') if all(z in o for z in q)), None); D[n.split('.')[-1]] = a[..., [o[z] for z in (key or ''.join(o))]].squeeze().astype(np.float32)
    k += 1
f.close(); D.pop('Noisy Image', None)
suns = [o for o in s.objects if o.type == 'LIGHT' and o.data.type == 'SUN' and not o.hide_render]; far = []          # 真的量一遍：太阳从哪来、镜头朝哪看，给检查用
for o in suns: d = o.matrix_world.to_3x3() @ Vector((0, 0, 1)); far.append([math.degrees(math.atan2(d.x, d.y)) % 360, math.degrees(math.asin(max(-1, min(1, d.z)))), o.data.energy])
d = cam.matrix_world.to_3x3() @ Vector((0, 0, 1)); D['suns'] = np.array(far, np.float32).reshape(-1, 3); D['look'] = np.array([math.degrees(math.asin(d.z)), math.degrees(math.atan2(d.x, -d.y))], np.float32); D['camera'] = np.array([cx, cy, c0['dist'], c0['fov']], np.float64); D['sig'] = np.array(nation.sig(L))
D['proj'] = np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=r.resolution_x, y=r.resolution_y) @ cam.matrix_world.inverted(), np.float32); D['origin'] = np.array([cx, cy], np.float32); np.savez(out, **D); out.with_suffix('.exr').unlink(); print('出图', out.relative_to(nation.ROOT), {n: v.shape for n, v in D.items() if v.ndim > 1 and v.shape[0] > 9})
