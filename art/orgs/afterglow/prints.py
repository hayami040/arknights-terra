"""人物页右下那幅铜版画的底料：钢琴、长笛、大提琴、谱架，用舞台里同一批模型正着渲，存远近、朝向、受光。刻线、上墨在 prints_ink.py。
用法：Blender -b --factory-startup --python art/orgs/afterglow/prints.py      产物 out/orgs/afterglow/prints/<名字>.npz；接着跑 art/r.sh art/orgs/afterglow/prints_ink.py"""
import pathlib, sys
ROOT = pathlib.Path.cwd() if '__file__' not in globals() else pathlib.Path(__file__).resolve().parents[3]
src = (ROOT / 'art/orgs/afterglow/hall.py').read_text(); cut = lambda a, b: src[src.index(a):src.index(b, src.index(a))]
sys.argv = ['x', '--', 'wide', '1', '8']; __file__ = str(ROOT / 'art/orgs/afterglow/hall.py'); exec(cut('import json', '# ---------- 台面、台口')); exec(cut('def piano(', 'pd = deep(')); exec(cut('def cello(', 'cello((bx'))
from mathutils import Euler
import OpenImageIO as oiio
OUT = ROOT / 'out/orgs/afterglow/prints'; OUT.mkdir(parents=True, exist_ok=True); r = S.render; r.engine = 'CYCLES'; S.cycles.samples = 32; S.cycles.use_denoising = True; r.film_transparent = True; VL = S.view_layers[0]; VL.use_pass_z = VL.use_pass_normal = VL.use_pass_object_index = VL.use_pass_diffuse_direct = True
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', d_.type == 'METAL') for d_ in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print(e)
im = r.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .35, .35, 1)
clay = bpy.data.materials.new('clay'); clay.use_nodes = True; clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.8, .8, .8, 1); clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; clay.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; VL.material_override = clay
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 2.6; sun.angle = .02; so = bpy.data.objects.new('s', sun); col.objects.link(so)
def shot(name, w, h, scale, aim, yaw=0, pitch=0):
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale; o = bpy.data.objects.new('c', c); col.objects.link(o); q = Euler((math.pi / 2 - pitch, 0, yaw)).to_matrix().to_4x4(); o.matrix_world = Matrix.Translation(Vector(aim) + q @ Vector((0, 0, 30))) @ q; S.camera = o; so.rotation_euler = (q.to_3x3() @ Vector((-.62, .58, .55))).to_track_quat('Z', 'Y').to_euler(); r.resolution_x, r.resolution_y = w, h; r.filepath = str(OUT / f'_{name}.exr'); bpy.ops.render.render(write_still=True)
    f = oiio.ImageInput.open(r.filepath); D = {}; k_ = 0
    while f.seek_subimage(k_, 0):
        s = f.spec(); a = f.read_image(k_, 0, 0, s.nchannels, 'float')
        for i, nme in enumerate(s.channelnames): D[nme if '.' in nme else f'{s.getattribute("name")}.{nme}'] = a[..., i]
        k_ += 1
    f.close(); one = lambda key, ch: next(v for n_, v in D.items() if key in n_ and n_.endswith('.' + ch)); np.savez(OUT / f'{name}.npz', depth=next(v for n_, v in D.items() if 'Depth' in n_), normal=np.stack([one('Normal', c_) for c_ in 'XYZ'], -1), light=one('Combined', 'G'), alpha=one('Combined', 'A'), index=next(v for n_, v in D.items() if 'Index' in n_), names=np.array([f'{v}:{k__}' for k__, v in IDX.items()]), scale=scale); pathlib.Path(r.filepath).unlink()
    for q_ in list(col.objects):
        if q_.type in ('MESH', 'CURVE', 'CAMERA'): bpy.data.objects.remove(q_)
piano(0, 0, 6.6, 3.0); shot('piano', 2400, 1900, 8.4, (3.25, 1.5, 2.15), 0, .34)
cello((0, 0, 1.2), .24, 0); shot('cello', 1500, 2500, 3.0, (.14, 0, 1.55), .30, .06)
# 长笛：管身、吹口板、一排按键和拉杆
rod('steel', (-1.9, 0, 0), (1.9, 0, 0), .056, 40); [rod('steel', (a, 0, 0), (b, 0, 0), g, 40) for a, b, g in ((-1.95, -1.88, .070), (-1.60, -1.56, .064), (-1.14, -1.02, .070), (-.99, -.96, .064), (1.10, 1.24, .070), (1.86, 1.92, .064))]; o_ = turned('steel', (0, 0, 0), [(.10, 0), (.15, .010), (.15, .022), (.055, .030)], 40); o_.matrix_world = Matrix.Translation((-1.42, 0, .048)) @ Matrix.Scale(1.35, 4, (1, 0, 0))
o_ = turned('ebony', (0, 0, 0), [(.034, 0), (.034, .004)], 24); o_.matrix_world = Matrix.Translation((-1.42, 0, .078)) @ Matrix.Scale(1.35, 4, (1, 0, 0))
for i, x_ in enumerate((-.86, -.74, -.62, -.46, -.32, -.18, -.02, .14, .30, .44, .58, .72, .86, 1.00, 1.36, 1.50, 1.65)): g = .058 if i % 5 else .040; turned('steel', (x_, 0, .052), [(g * .9, 0), (g * .9, .022), (g, .026), (g, .046), (g * .8, .052), (g * .3, .050)], 28); rod('steel', (x_, -.050, .085), (x_ + .05, -.082, .070), .009, 8)
for z_, y_, a, b in ((.070, -.084, -.92, 1.06), (.088, -.070, -.50, .92), (.070, -.084, 1.30, 1.72)): rod('steel', (a, y_, z_), (b, y_, z_), .010, 12)
for x_ in (-.92, -.54, -.10, .22, .50, .92, 1.06, 1.30, 1.72): rod('steel', (x_, -.040, .040), (x_, -.086, .074), .011, 10); turned('steel', (x_, -.086, .066), [(.004, 0), (.016, .006), (.016, .016), (.004, .022)], 12)
for a, b in ((-.40, -.24), (.62, .78), (.96, 1.10)): tube('steel', [(a, -.055, .098), ((a + b) / 2, -.13, .100), (b, -.16, .080)], .014, 8)
for o in list(col.objects):
    if o.type in ('MESH', 'CURVE'): o.matrix_world = Matrix.Rotation(-math.radians(56), 4, 'Y') @ Matrix.Rotation(-.55, 4, 'X') @ o.matrix_world
shot('flute', 1900, 2500, 3.6, (0, 0, 0), 0, 0)
# 谱架：谱台上摊着谱
def stand_():
    L_ = 1.26; P = [(-.60, 0, L_), (.60, 0, L_), (.66, .2, 1.98), (-.66, .2, 1.98)]; add('desk', P + [(a, b + .016, c) for a, b, c in P], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1)]); tube('gun', [(a, b + .008, c) for a, b, c in P], .014, 8, True); box('gun', -.64, .64, -.10, .02, L_ - .016, L_); box('gun', -.64, .64, -.108, -.092, L_ - .016, L_ + .03)
    on = lambda u, t, e=0: (u, .2 * t - .012 - e, L_ + .02 + .72 * t * .97)
    for a, b in ((-.44, -.005), (.005, .44)): add('paper', [on(a + (b - a) * i / 10, t, .030 * math.sin(math.pi * i / 10)) for t in (.03, .86) for i in range(11)], [(i, i + 1, 12 + i, 11 + i) for i in range(10)], smooth=True); [tube('ebony', [on(a + .05 + (b - a - .1) * i / 6, .12 + .16 * j + .02 * q_, .033 + .030 * math.sin(math.pi * (.1 + .8 * i / 6)) - .028) for i in range(7)], .0014, 4) for j in range(4) for q_ in range(5)]
    rod('steel', (0, 0, L_), (0, 0, .78), .017, 14); rod('gun', (0, 0, .78), (0, 0, .10), .028, 16); turned('gun', (0, 0, .76), [(.028, -.03), (.042, -.02), (.042, .02), (.022, .035)], 18); rod('gun', (.04, 0, .765), (.10, 0, .765), .009, 8); turned('gun', (.112, 0, .745), [(.005, 0), (.024, .008), (.024, .03), (.005, .038)], 14); turned('gun', (0, 0, .46), [(.030, -.035), (.046, -.03), (.046, .03), (.028, .038)], 18)
    for a in (-2.6, -.54, 1.57): f_ = (math.cos(a) * .52, math.sin(a) * .42, .02); rod('gun', (0, 0, .46), f_, .016, 10); rod('gun', (0, 0, .18), [f_[0] * .55, f_[1] * .55, .22], .009, 8); rod('ebony', (f_[0] * .94, f_[1] * .94, .035), (f_[0] * 1.03, f_[1] * 1.03, .012), .022, 10)
stand_(); shot('stand', 1900, 2500, 2.5, (0, 0, 1.0), .16, .16); print('好')
