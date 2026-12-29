"""Blender：地形、海、光、镜头，加上 places/ 里的城。出一份各种信息的 npz，给描绘和墨线两种画法用。
用法：blender -b --factory-startup --python scene.py -- 输出.npz [--w 1600] [--samples 48] [--places yumen,longmen|none] [--only yumen 只拍这一座，镜头拉近] [--crop]"""
import bpy, sys, json, math, pathlib, importlib.util, numpy as np
from mathutils import Vector, Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import kit as K
A = sys.argv[sys.argv.index('--') + 1:]; opt = lambda n, d=None: A[A.index('--' + n) + 1] if '--' + n in A else d
L = json.load(open(opt('layout', HERE / 'layout.json'))); W = np.load(opt('world', HERE.parent / 'out/world.npz')); H = W['H']; res = float(W['res']); X0, Y0 = float(W['X0']), float(W['Y0'])
cx, cy = L['camera']['target']                                                      # 世界坐标：东是 +X，北是 +Y，原点在镜头看的地方，1 单位 = 官方图 1 像素
def world(x, y): return x - cx, cy - y
def ground(x, y):
    u, v = (x - X0) / res - .5, (y - Y0) / res - .5; i, j = int(v), int(u); a, b = v - i, u - j; return float((H[i, j] * (1 - b) + H[i, j + 1] * b) * (1 - a) + (H[i + 1, j] * (1 - b) + H[i + 1, j + 1] * b) * a)
s = K.reset('CYCLES', int(opt('samples', 48))); s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2
w = int(opt('w', 1600)); s.render.resolution_x = w; s.render.resolution_y = round(w * L['size'][1] / L['size'][0]); s.render.resolution_percentage = 100

def terrain():
    st = 1 if w > 2000 else 2; h = H[::st, ::st]; c = W['C'][::st, ::st]; n, m = h.shape; xs = X0 + (np.arange(m) * st + .5) * res - cx; ys = cy - (Y0 + (np.arange(n) * st + .5) * res); X, Y = np.meshgrid(xs, ys)
    me = bpy.data.meshes.new('地'); co = np.stack([X, Y, h], -1).reshape(-1, 3).astype(np.float32); i = np.arange(n * m).reshape(n, m); q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c, np.ones((n, m, 1), np.float32)], -1).ravel()); o = bpy.data.objects.new('地', me); K.link(o); o.pass_index = 1
    mt, nt, b, _ = K._nodes('地'); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'C'; nt.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .15; me.materials.append(mt); return o
def sea():
    bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, 0)); o = bpy.context.object; o.name = '海'; o.pass_index = 2; mt, nt, b, _ = K._nodes('海'); b.inputs['Base Color'].default_value = (*K.lin(L.get('sea', '#1f4a55')), 1); b.inputs['Roughness'].default_value = L.get('sea_rough', .16)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 6; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; bp.inputs['Distance'].default_value = .6; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); o.data.materials.append(mt)
def light():
    az, el = math.radians(L['sun']['az']), math.radians(L['sun']['el']); d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); l = bpy.data.lights.new('太阳', 'SUN'); l.energy = L['sun'].get('energy', 4.6); l.color = L['sun'].get('color', (1, .80, .58)); l.angle = math.radians(1.2); o = bpy.data.objects.new('太阳', l); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); K.link(o)
    wd = bpy.data.worlds.new('天'); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (*K.lin(L.get('sky', '#8fa6c4')), 1); bg.inputs[1].default_value = L.get('sky_energy', .85)
def camera(tx=0, ty=0, tz=0, dist=None, fov=None):
    c = L['camera']; dist = dist or c['dist']; p, y = math.radians(c['pitch']), math.radians(c['yaw']); d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); cam = bpy.data.cameras.new('镜头'); o = bpy.data.objects.new('镜头', cam); K.link(o); o.location = Vector((tx, ty, tz)) + d * dist; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.angle = math.radians(fov or c['fov']); cam.clip_end = 6000; s.camera = o; return o
def load(n):
    f = HERE / 'places' / (n + '.py'); sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); before = set(bpy.data.objects); r = m.build(K); x, y = L['places'][n]['at']; wx, wy = world(x, y); r.location = (wx, wy, ground(x, y)); sc = L['places'][n].get('scale', 1); r.rotation_euler[2] = math.radians(L['places'][n].get('rot', 0)); r.scale = (-sc if L['places'][n].get('mirror') else sc, sc, sc); i = 10 + list(L['places']).index(n)
    for o in set(bpy.data.objects) - before: o.pass_index = i
def people():
    """人站的地方立一块看不见的牌子，只留下影子"""
    for n, p in L.get('people', {}).items():
        f = HERE.parent / 'out/people' / (n + '.png')
        if not f.exists(): continue
        im = bpy.data.images.load(str(f)); a = im.size[0] / im.size[1]; h = p['h']; (x, y), z = world(*p['at']), max(0, ground(*p['at'])); fx = p.get('foot', [.5, .985])[0]; w_ = h * a
        o = K.mesh('影_' + n, [(-w_ * fx, 0, 0), (w_ * (1 - fx), 0, 0), (w_ * (1 - fx), 0, h), (-w_ * fx, 0, h)], [(0, 1, 2, 3)], None, uvs=None) if False else None
        me = bpy.data.meshes.new('影_' + n); me.from_pydata([(-w_ * fx, 0, 0), (w_ * (1 - fx), 0, 0), (w_ * (1 - fx), 0, h), (-w_ * fx, 0, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
        o = bpy.data.objects.new('影_' + n, me); K.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(-28); m = bpy.data.materials.new('影_' + n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); df = nt.nodes.new('ShaderNodeBsdfDiffuse'); mx = nt.nodes.new('ShaderNodeMixShader'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(df.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0]); me.materials.append(m); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
light(); only = opt('only'); T = terrain(); sea(); want = opt('places', 'all'); have = [n for n in L['places'] if (HERE / 'places' / (n + '.py')).exists()]; ns = [only] if only else [] if want == 'none' else have if want == 'all' else want.split(',')
for n in ns: load(n)
if not only and '--nopeople' not in A: people()
if only: x, y = L['places'][only]['at']; wx, wy = world(x, y); camera(wx, wy, 4, L['places'][only]['r'] * 5.2, 34)
else: camera()
vl = bpy.context.view_layer
for a in ('normal', 'position', 'diffuse_color', 'diffuse_direct', 'object_index', 'emit', 'ambient_occlusion'): setattr(vl, 'use_pass_' + a, True)
vl.use_pass_z = True; out = pathlib.Path(A[0]).resolve(); r = s.render; ims = r.image_settings
if hasattr(ims, 'media_type'): ims.media_type = 'MULTI_LAYER_IMAGE'
ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'; r.filepath = str(out.with_suffix('.exr')); bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio
f = oiio.ImageInput.open(str(out.with_suffix('.exr'))); D = {}; k = 0
while True:
    if not f.seek_subimage(k, 0): break
    sp = f.spec(); a = f.read_image(k, 0, 0, sp.nchannels, 'float'); names = list(sp.channelnames); g = {}
    for i, c in enumerate(names): g.setdefault(c.rsplit('.', 1)[0], []).append((c.rsplit('.', 1)[1], i))
    for n, ch in g.items(): o = {x: i for x, i in ch}; key = next((q for q in ('RGBA', 'RGB', 'XYZ', 'Z', 'X', 'V') if all(z in o for z in q)), None); D[n.split('.')[-1]] = a[..., [o[z] for z in (key or ''.join(o))]].squeeze().astype(np.float32)
    k += 1
cam = s.camera; pm = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=r.resolution_x, y=r.resolution_y) @ cam.matrix_world.inverted(); D['proj'] = np.array(pm, np.float32); D['origin'] = np.array([cx, cy], np.float32); np.savez(out, **D); out.with_suffix('.exr').unlink(); print('出图', {n: v.shape for n, v in D.items()})
