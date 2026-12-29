"""罗德岛本舰拆开的样子：近景那艘船的模型（只读），照真的漆和灯来拍，切成抬起来的船身、三层甲板、履带，各一张带透明的图；另拍一张合着的整艘，开场用。
项目文件夹里：art/orgs/landship/ship.sh [w] [t] [--only 上,层1] [--samples 96] [--half] [--how 开,关,亮,火] [--box 左,下,右,上 只拍一小块]      出在 out/orgs/landship/，再跑 grade.py 调色、转成网页图
船身坐标：X 船头 -1、船尾 +1；Y 负是左舷（朝观众）；Z 离地；1 = 300 米。镜头是正交的，网页里 layout.js 用同一套角度算人站在哪。"""
import bpy, bmesh, math, pathlib, random, sys
R = pathlib.Path(__file__).resolve().parents[3]; OUT = R/'out/orgs/landship'; OUT.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(pathlib.Path(__file__).parent), str(R/'art/near/common'), str(R/'art/near/rhodes')]
sys.dont_write_bytecode = True
import decks, hull
args = sys.argv[sys.argv.index('--')+1:]
opt = lambda n, d=None: args[args.index('--'+n)+1] if '--'+n in args else d
CAM = {'w': dict(a=24.8, e=17, s=507, w=1440, h=600), 't': dict(a=22, e=33, s=350, w=820, h=560)}
s = bpy.context.scene
for o in list(s.collection.all_objects): bpy.data.objects.remove(o)
lin = lambda h: tuple((v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2], 16)/255 for i in (1, 3, 5)))
def keep_npy(f):
    """exr 转成 npy，外面的脚本好读"""
    import numpy as np, OpenImageIO as oiio
    i = oiio.ImageInput.open(str(f)); a = i.read_image(0, 0, 0, 4, 'half'); i.close(); np.save(f.with_suffix('.npy'), a); f.unlink()
if '--convert' in args: [keep_npy(f) for f in OUT.glob('*.exr')]; raise SystemExit

SETS = {**{n: (lambda n=n: hull.build(n, s.collection)) for n in hull.SHOTS},
        **{f'层{k}': (lambda k=k: decks.build(k, s.collection)) for k in (1, 2, 3)}}
if '--box' in args: s.render.use_border = True; s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = map(float, opt('box').split(','))          # 试拍时只拍一小块：左、下、右、上，占画面几成
s.render.engine = 'CYCLES'; half = '--half' in args; s.cycles.samples = int(opt('samples', 24 if half else 96)); s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('不用显卡', e)
# 天光：夜里的深蓝；一道冷白的光从右后方斜着来（近景的太阳也是北偏东、很低），棱靠它勾出来；正面再补一点，左舷不死黑
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#5f7fa6'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
for rot, col, e, soft in (((58, 0, 150), '#dcebff', 2.3, 6), ((52, 0, -38), '#9fc0dd', .95, 25)):
    l = bpy.data.lights.new('光', 'SUN'); l.energy = e; l['满'] = e; l.color = lin(col); l.angle = math.radians(soft); o = bpy.data.objects.new('光', l); o.rotation_euler = [math.radians(v) for v in rot]; s.collection.objects.link(o)
want = opt('only'); parts = {n: f() for n, f in SETS.items() if not want or n in want.split(',')}
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); s.collection.objects.link(cam); s.camera = cam; cd.type = 'ORTHO'; cd.clip_end = 100
for v in [a for a in args if a in CAM] or CAM:
    q = CAM[v]; a, e = math.radians(q['a']), math.radians(q['e']); cd.ortho_scale = q['w']/q['s']
    f = (math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), -math.sin(e)); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = q['w'], q['h'], 100 if half else 200
    cam.rotation_euler = (math.pi/2-e, 0, -a)
    for n in parts:
        for m, os in parts.items():
            for o in os: o.hide_render = m != n
        for l in bpy.data.lights:
            if '满' in l: l.energy = l['满']*(.30 if n.startswith('层') else 1.25)          # 甲板本来盖在船里面，太阳照不进来
        z = {'上': .345, '底': .06, '合': .06, '地': .06}.get(n, 0); cam.location = tuple(-20*c+d for c, d in zip(f, (0, 0, z)))
        if n in hull.SHOTS:                                       # 船身、底盘、整艘、沙地：几路灯各拍一遍，再跑 hull_mix.py 合
            def take(name): s.render.filepath = str(OUT/f'{name}.exr'); bpy.ops.render.render(write_still=True); keep_npy(OUT/f'{name}.exr'); print('拍好', name, flush=True)
            hull.shoot(n, v, s, take, opt('light')); continue
        for how in (([h for h in opt('how', '开').split(',') if h != '火' or n == '层3']) if n.startswith('层') else ['开']):          # 里面几层的灯：开、关、亮（只开选中那间）、火（炉火和焊花最亮的一下，只有第三层）
            if n.startswith('层'): decks.switch([o for o in parts[n] if o.type == 'LIGHT'], how, 1.05 if n == '层2' else 1.2); [setattr(l, 'energy', l['满']*(.07 if how == '关' else .16 if how == '亮' else .30)) for l in bpy.data.lights if '满' in l]; w.node_tree.nodes['Background'].inputs[1].default_value = .20 if how == '关' else .42
            name = f'{v}_{n}'+('' if how == '开' else how); s.render.filepath = str(OUT/f'{name}.exr'); bpy.ops.render.render(write_still=True); keep_npy(OUT/f'{name}.exr'); print('拍好', name, flush=True)
