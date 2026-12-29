"""近景的 Blender 场景：照 art/scene.py 改的，地形换成近景那份，城换成 masses.py 的体块。镜头方向和太阳直接读定稿 art/c/terra_c.json，这里只能改站在哪、看哪、镜头多宽。
用法：art/near/render.sh 输出.npz 名单.json [--w 1600] [--samples 24] [--only 代号 只看这一座：镜头位置不变，把那一块放大，和成品里看到的角度一模一样]"""
import bpy, sys, json, math, pathlib, importlib.util, numpy as np
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ART = HERE.parent; sys.path[:0] = [str(HERE), str(ART)]; import kit as K, masses
A = sys.argv[sys.argv.index('--') + 1:]; opt = lambda n, d=None: A[A.index('--' + n) + 1] if '--' + n in A else d
FAR = json.load(open(ART / 'c/terra_c.json')); L = json.load(open(HERE / 'yan.json')); V = json.load(open(A[1])); L['cities'].update({k: {**L['cities'][k], **q} for k, q in V.get('cities', {}).items()}); W = np.load(opt('world', ART.parent / 'out/near/world.npz')); H = W['H']; res, X0, Y0 = (float(W[k]) for k in ('res', 'X0', 'Y0')); c0 = V['camera']; cx, cy = c0['target']
def ground(x, y): return float(H[int((y - Y0) / res), int((x - X0) / res)])
s = K.reset('CYCLES', int(opt('samples', 24))); s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; w = int(opt('w', 1600)); s.render.resolution_x = w; s.render.resolution_y = round(w * .625); s.render.resolution_percentage = 100

def terrain():
    st = 1 if w > 2000 else 2; h = H[::st, ::st]; c = W['C'][::st, ::st]; n, m = h.shape; X, Y = np.meshgrid(X0 + (np.arange(m) * st + .5) * res - cx, cy - (Y0 + (np.arange(n) * st + .5) * res)); me = bpy.data.meshes.new('地'); co = np.stack([X, Y, h], -1).reshape(-1, 3).astype(np.float32); i = np.arange(n * m).reshape(n, m); q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c, np.ones((n, m, 1), np.float32)], -1).ravel()); o = bpy.data.objects.new('地', me); K.link(o); o.pass_index = 1
    mt, nt, b, _ = K._nodes('地'); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'C'; nt.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .15; me.materials.append(mt)
def sea(): bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, 0)); o = bpy.context.object; o.pass_index = 2; o.data.materials.append(K.paint('海', FAR['sea'], rough=.2, vary=0))
def light():
    az, el = math.radians(FAR['sun']['az']), math.radians(FAR['sun']['el']); d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); l = bpy.data.lights.new('太阳', 'SUN'); l.energy = FAR['sun']['energy']; l.color = FAR['sun']['color']; l.angle = math.radians(1.2); o = bpy.data.objects.new('太阳', l); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); K.link(o)
    wd = bpy.data.worlds.new('天'); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (*K.lin(FAR['sky']), 1); bg.inputs[1].default_value = FAR['sky_energy']
def camera():
    p, y = math.radians(FAR['camera']['pitch']), math.radians(FAR['camera']['yaw']); d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); cam = bpy.data.cameras.new('镜头'); o = bpy.data.objects.new('镜头', cam); K.link(o); o.location = d * c0['dist']; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.angle = math.radians(c0['fov']); cam.clip_start = 1; cam.clip_end = 6000; s.camera = o; return o
def city(i, n, q):
    if (HERE / f'city_{n}.py').exists(): import citykit; mod = importlib.import_module('city_' + n); m = citykit.M(); mod.build(m); MT = mod.MAT
    else: m = masses.M(); getattr(masses, n)(m); wall, deep, glow = masses.PAL[n]; col = dict(wall=wall, deep=deep, glow=glow, red='#c8432c', rock='#4c5a5c', snow='#cdd6da', lake='#6b8296', deck='#b9bdb8'); MT = {k: (c, .7, (.5 if n == 'dahuang' else 2.2) if k == 'glow' else .16 if k == 'red' else 0) for k, c in col.items()}
    r, hz = q['r'], q.get('hz', 1); a = math.radians(q.get('rot', 0)); x, y = q['at']; z = max(.3, float(np.percentile([ground(x + r * f * math.cos(t), y + r * f * math.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70)))); ob = bpy.data.objects
    for k, (v, f) in m.d.items(): me = bpy.data.meshes.new(n + k); me.from_pydata([((X * math.cos(a) - Y * math.sin(a)) * r + x - cx, (X * math.sin(a) + Y * math.cos(a)) * r + cy - y, Z * r * hz + z) for X, Y, Z in v], [], f); me.update(); o = ob.new(n + k, me); K.link(o); o.pass_index = 10 + i; me.materials.append(K.paint(n + k, MT[k][0], rough=MT[k][1], vary=.03, emit=MT[k][2]))
def zoom(cam, q):
    from bpy_extras.object_utils import world_to_camera_view; bpy.context.view_layer.update(); x, y = q['at']; u = world_to_camera_view(s, cam, Vector((x - cx, cy - y, ground(x, y) + q['r'] * q.get('zh', .22)))); e = world_to_camera_view(s, cam, Vector((x - cx + q['r'], cy - y, ground(x, y)))); z = 1 / (2.75 * abs(e.x - u.x)); c = cam.data; w0 = 2 * math.tan(c.angle / 2); c.angle = 2 * math.atan(w0 / z / 2); c.shift_x = (u.x - .5) * z; c.shift_y = (u.y - .5) * z * r_.resolution_y / r_.resolution_x; print('放大', round(z, 2), '倍；成品 3200 宽时这一框宽', round(3200 / z), '像素')
r_ = s.render; only = opt('only'); light(); terrain(); sea(); [city(i, n, q) for i, (n, q) in enumerate(L['cities'].items()) if not only or n == only]; [city(10 + i, n, q) for i, (n, q) in enumerate(V.get('hamlets', {}).items()) if not only or n == only]; cam = camera(); only and zoom(cam, {**L['cities'], **V.get('hamlets', {})}[only]); vl = bpy.context.view_layer
for a in ('normal', 'position', 'object_index', 'diffuse_color', 'emit'): setattr(vl, 'use_pass_' + a, True)
vl.use_pass_z = True; out = pathlib.Path(A[0]).resolve(); r = s.render; ims = r.image_settings
if hasattr(ims, 'media_type'): ims.media_type = 'MULTI_LAYER_IMAGE'
ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'; r.filepath = str(out.with_suffix('.exr')); bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio
f = oiio.ImageInput.open(str(out.with_suffix('.exr'))); D = {}; k = 0
while f.seek_subimage(k, 0):
    sp = f.spec(); a = f.read_image(k, 0, 0, sp.nchannels, 'float'); g = {}
    for i, c in enumerate(sp.channelnames): g.setdefault(c.rsplit('.', 1)[0], []).append((c.rsplit('.', 1)[1], i))
    for n, ch in g.items(): o = {x: i for x, i in ch}; key = next((q for q in ('RGBA', 'RGB', 'XYZ', 'Z', 'X', 'V') if all(z in o for z in q)), None); D[n.split('.')[-1]] = a[..., [o[z] for z in (key or ''.join(o))]].squeeze().astype(np.float32)
    k += 1
D['proj'] = np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=r.resolution_x, y=r.resolution_y) @ cam.matrix_world.inverted(), np.float32); D['origin'] = np.array([cx, cy], np.float32); np.savez(out, **D); out.with_suffix('.exr').unlink(); print('出图', {n: v.shape for n, v in D.items()})
