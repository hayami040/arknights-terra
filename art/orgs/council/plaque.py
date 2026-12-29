"""没有官方头像的人用的牌：一块六角的胡桃木，边上刻一圈山形纹，中间嵌着自家的家徽（珐琅，微微鼓起）。图案、颜色没改，只是做成了实物。
家徽的形状取 snow_crests.py 描出来的 out/orgs/council/snow/crests.npz（和雪地里那枚同一份矢量）。
用法：art/orgs/council/plaque.sh      产物 out/orgs/council/plaque/<家>.png，再转成 site/orgs/council/img/plaque-<家>.webp"""
import math, pathlib, sys
import bpy, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from kit import S, col
INK = dict(temple='#ead9ba', silverash='#a2e4da', browntail='#e17d44', pailrloche='#82a64b', karlan='#dfe6ee'); OUT = ROOT / 'out/orgs/council/plaque'; OUT.mkdir(parents=True, exist_ok=True); masks = np.load(ROOT / 'out/orgs/council/snow/crests.npz')
W, H = 1., 1.1547; NX, NY = 900, 1040; x, y = np.meshgrid(np.linspace(-W / 2, W / 2, NX), np.linspace(-H / 2, H / 2, NY)); X, Y = np.abs(x), np.abs(y); inside = np.minimum(W / 2 - X, (H / 2 - Y - X * math.tan(math.pi / 6)) * math.cos(math.pi / 6))          # 离边多远
ramp = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def blur(a, s):                                                # Blender 里没有 scipy：可分离的高斯
    r = int(s * 3) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); f = lambda v: np.apply_along_axis(lambda q: np.convolve(np.pad(q, r, 'edge'), k, 'valid'), 0, v); return f(f(a).T).T
ang = np.arctan2(x, y); side = ((ang + math.pi / 6) % (math.pi / 3)) - math.pi / 6; along = np.tan(side) * (W / 2 - inside) if True else 0
def band():                                                    # 边上一圈山形：每条边九座山，刻进去的
    a = np.arctan2(y, x); s = ((a + math.pi / 6) % (math.pi / 3)) - math.pi / 6; u = np.tan(s) / math.tan(math.pi / 6) * 4.5; t = np.abs((u % 1) - .5) * 2; v = (inside - .044) / .046; on = (v > 0) & (v < 1); return on * (1 - ramp(np.abs(v - t) * .8, .10, .24)), on
zig, on = band(); base = .030 * ramp(inside, 0, .030) - .020 * ramp(inside, .034, .041) + .010 * ramp(inside, .096, .102) - .016 * ramp(inside, .110, .120) + zig * .011
for k_, sock in (('wood', None),): pass
def walnut():
    n = N('walnut'); tone, h = grain(n, n.y + 3.1, n.x * 1.0 + n.y * .06, 2.7, 2.6, .30); q = n.noise(n.vec(n.x * 9., n.y * 9., 1.), 5, .65); wood = n.shade(n.ramp(tone * .9 + .04, (.16, '#1d120b'), (.42, '#38241a'), (.70, '#5a3d2b'), (.94, '#7d5a42')), q * .5 + .70); wood = n.shade(wood, n.v)
    chip = n.noise(n.vec(n.x * 26., n.y * 26., 4.), 5, .7); en = n.new('ShaderNodeRGB'); en.outputs[0].default_value = (1, 1, 1, 1); n.ink = en; col_ = n.shade(en.outputs[0], q * .30 + chip * .16 + .92); bare = chip.step(.70, .76) * n.u.step(.99, .55); m = n.u.step(.42, .58); c = n.mix(m * (1. - bare), wood, col_); n.done(c, .44 - m * .20 + q * .14, h=h * (1. - m), deep=.0025, edge=0, coat=m * .75 + .15, glaze=.10 + chip * .10, spec=.5); return n
n = walnut(); f = np.arange(NX * NY).reshape(NY, NX); F = np.stack([f[:-1, :-1], f[:-1, 1:], f[1:, 1:], f[1:, :-1]], -1).reshape(-1, 4)
def slab(key):
    m = masks[key].astype(np.float32)[::-1] / 255; N_ = m.shape[0]; s = dict(silverash=.76, browntail=.72, karlan=.72, temple=.80, pailrloche=.80)[key]; dy = dict(silverash=.03).get(key, 0.); u, v = (x / s + .5) * (N_ - 1), ((y - dy) / s + .5) * (N_ - 1); ok = (u > 0) & (u < N_ - 2) & (v > 0) & (v < N_ - 2); i, j = np.clip(u, 0, N_ - 2).astype(int), np.clip(v, 0, N_ - 2).astype(int); big = m[j, i] * ok
    r = blur(big, 1.6); dome = np.sqrt(np.clip(blur(big, 7), 0, 1)); foot = np.clip(blur(big, 5) - big * 1.0, 0, 1); z = base + ramp(r, .35, .65) * (.012 + .016 * dome) - foot * .010; hole = blur(np.clip(-(z - blur(z, 14)), 0, 1), 3); dark = np.clip(1 - hole * 60, .42, 1) * (.80 + .20 * ramp(inside, .02, .2)); me = bpy.data.meshes.new(key); V = np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); keep = (inside.ravel()[F] > -.001).all(-1); G_ = F[keep]; me.loops.add(G_.size); me.loops.foreach_set('vertex_index', G_.ravel().astype(np.int32)); me.polygons.add(len(G_)); me.polygons.foreach_set('loop_start', np.arange(0, G_.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(G_), True)); me.update(calc_edges=True); me.materials.append(n.m); lay = me.uv_layers.new(name='uv'); lay.data.foreach_set('uv', np.stack([r.ravel(), dark.ravel()], -1)[G_.ravel()].astype(np.float32).ravel()); o = bpy.data.objects.new(key, me); col.objects.link(o); return o
def area(p, c, at, size): d = bpy.data.lights.new('l', 'AREA'); d.energy = p; d.color = lin(c); d.size = size; o = bpy.data.objects.new('l', d); col.objects.link(o); o.location = at; o.rotation_euler = (-Vector(at)).to_track_quat('-Z', 'Y').to_euler()
area(34, '#ffe6c8', (-.9, 1.5, 1.5), .7); area(9, '#bcd4e6', (1.6, -.6, 1.3), 1.2); area(7, '#fff2e2', (.3, 1.9, .55), .5); S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .06, 1)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = H; cam = bpy.data.objects.new('c', c); col.objects.link(cam); cam.location = (0, 0, 3); S.camera = cam; q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = 520, 600; q.film_transparent = True; q.image_settings.file_format = 'PNG'; q.image_settings.color_mode = 'RGBA'; y_ = S.cycles; y_.samples = 96; y_.use_denoising = True; S.view_settings.view_transform = 'Standard'
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', d_.type == 'METAL') for d_ in p.devices]; y_.device = 'GPU'
except Exception as e: print('用处理器渲', e)
for key in A or INK:
    n.ink.outputs[0].default_value = rgb(INK[key]); o = slab(key); q.filepath = str(OUT / f'{key}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o); print('渲好', key, flush=True)
