"""双塔的正面图：真比例，从塔脚到塔尖，正着平看。渲出明暗、朝向、远近、料子的深浅，交给 plate_ink.py 刻成版画、做成徽。
用法：art/orgs/twintowers/plate.sh [塔身宽合多少像素] [采样]        产物 out/orgs/twintowers/plate.npz"""
import math, pathlib, sys, time
import bpy, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); A = sys.argv[sys.argv.index('--') + 1:]; px = float(A[0]) if A else 120; samples = int(A[1]) if len(A) > 1 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; T0 = time.time()
from kit import *; import towers
towers.palette(); W = .25; half = 1.30; X0, X1, Z0, Z1 = -2.95, 3.15, -.06, 9.62                         # 画幅，单位是塔身宽
a, b = (-half * W, 0), (half * W, 0); towers.white(a, W, towers.FULL); towers.black(b, W, towers.FULL); towers.bridge(a, b, W, towers.FULL)
def sun(name, az, el, e): az, el = math.radians(az), math.radians(el); l = bpy.data.lights.new(name, 'SUN'); l.energy = e; l.angle = .05; o = bpy.data.objects.new(name, l); S.collection.objects.link(o); o.rotation_euler = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))).to_track_quat('-Z', 'Y').to_euler(); return l
L1 = sun('sun', 116, 36, 4.); wd = S.world = bpy.data.worlds.new('w'); wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); S.collection.objects.link(cam); S.camera = cam; c.type = 'ORTHO'; w, h = (X1 - X0), (Z1 - Z0); c.ortho_scale = max(w, h) * W * K; cam.location = ((X0 + X1) / 2 * W * K, -40, (Z0 + Z1) / 2 * W * K); cam.rotation_euler = (math.pi / 2, 0, 0); c.clip_end = 200
q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = round(w * px), round(h * px); q.film_transparent = True; q.use_persistent_data = True; y = S.cycles; y.samples = samples; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 3; y.diffuse_bounces = 2
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', True) for d_ in p.devices]; y.device = 'GPU'
V = S.view_layers[0]; im = q.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; out = ROOT / 'out/orgs/twintowers/plate'
import OpenImageIO as oiio
def read(f_):
    f = oiio.ImageInput.open(f_); D = {}; k_ = 0
    while f.seek_subimage(k_, 0):
        s = f.spec(); a_ = f.read_image(k_, 0, 0, s.nchannels, 'float')
        for i, n in enumerate(s.channelnames): D[n if '.' in n else f'{s.getattribute("name")}.{n}'] = a_[..., i]
        k_ += 1
    f.close(); return D
get = lambda D, key, ch: np.stack([next(v for n, v in D.items() if key in n and n.endswith('.' + c_)) for c_ in ch], -1).astype(np.float32); save = {}
for part in ('sun', 'sky'):
    L1.energy = 4. if part == 'sun' else 0; bg.inputs[1].default_value = 1. if part == 'sky' else 0; first = part == 'sun'; V.use_pass_z = V.use_pass_normal = V.use_pass_object_index = V.use_pass_diffuse_color = first; q.filepath = f'{out}_{part}.exr'; bpy.ops.render.render(write_still=True); D = read(q.filepath); save[part] = get(D, 'Combined', 'RGB')
    if first: one = lambda key: next(v for n, v in D.items() if key in n).astype(np.float32); save.update(depth=one('Depth') / K / W, normal=get(D, 'Normal', 'XYZ'), albedo=get(D, 'Diffuse Color', 'RGB') if any('Diffuse Color' in n for n in D) else get(D, 'DiffCol', 'RGB'), index=one('Index'), alpha=next(v for n, v in D.items() if 'Combined' in n and n.endswith('.A')).astype(np.float32))
    pathlib.Path(q.filepath).unlink()
np.savez(str(out) + '.npz', names=np.array([f'{v}:{k_}' for k_, v in IDX.items()]), frame=np.array([X0, X1, Z0, Z1, half]), px=px, **save); print('出图 plate', save['depth'].shape[::-1], round(time.time() - T0), '秒')
