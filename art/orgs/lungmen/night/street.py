"""龙门夜街第三版（2026-12-29，只重做路面、远处招牌、橱窗，机位、街宽、牌子位置照 ../layout.json 不变）。
照剧情背景 lmstreet_1：路面大片是黑的，水洼边是碎的，倒影拖成竖条，车道线清楚；招牌大小悬殊、写着真的字；店里照家具主题 龙门食坊。
料子工具借 art/orgs/nuova/town/kit.py（N 搭料子、G 攒面）。单位是米：+X 右，+Y 往街里，+Z 上，路面 z=0。
用法：art/orgs/lungmen/night/render.sh wide|tall 倍数 采样 哪几遍(逗号隔开) [--crop x0,y0,x1,y1（0 到 1）] [--cpu 显卡内存被别的渲染挤满时用处理器]
产物 out/orgs/lungmen/night/<wide|tall>_<遍>.npz"""
import bpy, json, math, pathlib, random, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path.insert(0, str(ROOT / 'art/orgs/nuova/town')); sys.dont_write_bytecode = True
from kit import N, G, lin, paving
A = sys.argv[sys.argv.index('--') + 1:]; which, zoom, spp = A[0], float(A[1]), int(A[2]); PASSES = A[3].split(','); CROP = [float(v) for v in A[A.index('--crop') + 1].split(',')] if '--crop' in A else None
L = json.loads((pathlib.Path(__file__).resolve().parents[1] / 'layout.json').read_text())[which]; TEX = ROOT / 'out/orgs/lungmen/night/tex'; OUT = ROOT / 'out/orgs/lungmen/night'
W, H = L['size']; VX, VY = L['vp']; F, EYE, HALF = L['focal'], L['eye'], L['half']; WALL = HALF + L['walk']; WALK = .17
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; R = random.Random(41); M, EM = {}, []; g = G(); UV = {}

# ---------- 料子 ----------
def emit(m, power, group='base', colour=None): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = power; EM.append((b.inputs['Emission Strength'], power, group)); colour and setattr(b.inputs['Emission Color'], 'default_value', (*lin(colour), 1))
def lampmat(name, c, power, group='base'): n = N(name); n.done('#0a0a0c', .4); emit(n.m, power, group, c); M[name] = n.m
def simple(name, a, b=None, rough=.6, metal=0, size=.8, bump=0, spec=.5, dirt=.5, k=(1, 1, 1)):
    n = N(name); q = n.noise(size, 6, .66, None, k); f = n.noise(size * .12, 4, .75); c = n.mix(n.ramp(n.add(n.mul(q, .7), n.mul(f, .3)), (.36, 0.), (.64, 1.)), a, b or a)
    if dirt: c = n.mix(dirt, c, n.ramp(n.ao(.7), (.15, .22), (.8, 1.)), 'MULTIPLY')
    M[name] = n.done(c, n.add(rough - .08, n.mul(f, .16)), n.bump(n.add(n.mul(q, .5), n.mul(f, .5)), bump) if bump else None, metal, spec)
def wall(name, dark, light, tile=None, wet=.5):
    """楼的外墙：小瓷砖或抹灰，窗台底下往下淌的黑道子，墙根返潮"""
    n = N(name); uv, top = n.uv(); mid, fine = n.noise(2.2, 6, .66), n.noise(.22, 5, .75); c = n.ramp(n.add(n.mul(mid, .62), n.mul(fine, .38)), (.34, dark), (.66, light)); h = n.mul(fine, .35)
    if tile: t, gap = n.bricks(*tile, .012, uv, .5, .2); c = n.mix(.40, c, n.ramp(t, (0, .62), (1, 1.10)), 'MULTIPLY'); c = n.mix(n.mul(gap, .55), c, '#0b0b0e'); h = n.add(h, n.mul(gap, -.7))
    drip = n.ramp(n.noise(.42, 6, .66, None, (1, 1, .06)), (.44, 1.), (.62, .34)); c = n.mix(.62, c, drip, 'MULTIPLY'); c = n.mix(.6, c, n.ramp(n.ao(1.1), (.2, .28), (.85, 1.)), 'MULTIPLY')
    M[name] = n.done(c, n.sub(.70, n.mul(n.ramp(n.noise(.5, 5, .6, None, (1, 1, .1)), (.45, 0.), (.62, 1.)), wet * .5)), n.bump(h, .02))
def road():
    """湿柏油：石子颗粒把倒影拉成竖条；低的地方积水，水面是平的，边是碎的；车道线磨掉一些，补过的几块颜色深"""
    n = N('road'); x, y, _ = n.split(n.pos); ax = n.op('ABSOLUTE', x); grit, peb, fine, mid = n.noise(.030, 2, .85), n.noise(.085, 3, .8), n.noise(.42, 6, .74), n.noise(2.4, 6, .66)
    c = n.ramp(n.add(n.mul(grit, .34), n.mul(peb, .30), n.mul(mid, .36)), (.36, '#040507'), (.52, '#0c0d10'), (.70, '#1d1e22'))
    t, gap = n.bricks(3.1, 9.7, .02, n.join(n.add(x, 1.3), y), .37, .1); patch = n.ramp(t, (.70, 0.), (.72, 1.)); c = n.mix(n.mul(patch, .55), c, '#0d0e11'); c = n.mix(n.mul(gap, n.mul(patch, .8)), c, '#040405')
    near = lambda at, r: n.ramp(n.op('ABSOLUTE', n.sub(n.add(ax, n.mul(n.sub(mid, .5), .5)), at)), (0, 1.), (r, 0.)); rut = n.add(near(HALF * .19, .55), near(HALF * .60, .60)); gut = n.ramp(n.op('DIVIDE', ax, HALF), (.86, 0.), (.985, 1.))
    low = n.add(n.mul(n.noise(3.4, 5, .58, None, (1, .55, 1)), .74), n.mul(n.noise(.62, 6, .72, None, (1, .7, 1)), .26), n.mul(rut, .050), n.mul(gut, .15)); pool = n.ramp(low, (.548, 0.), (.560, 1.)); damp = n.ramp(low, (.38, .15), (.55, 1.))
    def band(at, w, dash=None):
        m = n.ramp(n.op('ABSOLUTE', n.sub(x, at)), (w / 2 - .008, 1.), (w / 2 + .008, 0.)); return n.mul(m, n.op('LESS_THAN', n.op('FRACT', n.op('DIVIDE', y, dash[0])), dash[1])) if dash else m
    a = HALF * .36; white = n.op('MINIMUM', n.add(band(-a - .14, .10), band(-a + .14, .10), band(a, .20, (7.4, .62))), 1); yellow = n.op('MINIMUM', n.add(*[band(s * (HALF - q), .085) for s in (-1, 1) for q in (.42, .66)]), 1)
    keep = n.ramp(n.add(n.mul(n.noise(.9, 7, .78), .55), n.mul(peb, .45)), (.40, 0.), (.47, 1.)); white, yellow = n.mul(white, keep), n.mul(yellow, keep); c = n.mix(n.mul(damp, .42), c, '#050608'); c = n.mix(n.mul(white, .95), c, '#a4a7ad'); c = n.mix(n.mul(yellow, .9), c, '#96701c'); c = n.mix(n.mul(pool, .72), c, '#030304'); dry = n.sub(1, pool); wave = n.noise(.17, 4, .62, None, (.22, 1, 1)); mid0 = lambda q, a: n.mul(n.mul(n.sub(q, .5), a), dry); h = n.add(mid0(grit, .50), mid0(peb, .55), mid0(wave, 2.6), n.mul(dry, .06), n.mul(n.noise(.42, 2, .5, None, (.4, 1, 1)), .05))
    rough = n.add(n.mul(n.add(n.sub(.24, n.mul(damp, .155)), n.mul(n.op('MAXIMUM', white, yellow), .30)), dry), n.mul(pool, .018)); M['road'] = n.done(c, rough, n.bump(h, .0075), 0, .55)
def screen(name, img, power, group='base', alpha=False, rough=.32, glossy=None):
    """贴图自己发光；glossy 给一个数时，水里、玻璃里映出来的是这张图，照到墙上的是均匀的平均色，不出噪点"""
    n = N(name); u = n.new('ShaderNodeUVMap'); i = n.new('ShaderNodeTexImage', interpolation='Cubic', extension='EXTEND'); i.image = bpy.data.images.load(str(TEX / img)); n.set(i.inputs[0], u.outputs[0]); n.done(n.mix(.86, i.outputs[0], '#050507'), rough); n.set(n.b.inputs['Emission Color'], i.outputs[0]); emit(n.m, power, group)
    if alpha: n.set(n.b.inputs['Alpha'], i.outputs[1])
    M[name] = n.m
def paper(name, img): n = N(name); u = n.new('ShaderNodeUVMap'); i = n.new('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP'); i.image = bpy.data.images.load(str(TEX / img)); n.set(i.inputs[0], u.outputs[0]); n.set(n.b.inputs['Alpha'], i.outputs[1]); M[name] = n.done(i.outputs[0], .7)
def pane():
    """店面玻璃：看得进去，斜着看有一层反光"""
    m = bpy.data.materials.new('pane'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); mix = t.nodes.new('ShaderNodeMixShader'); lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; pw = t.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 4.5; t.links.new(lw.outputs['Facing'], pw.inputs[0]); f = t.nodes.new('ShaderNodeMapRange'); f.inputs[3].default_value = .03; f.inputs[4].default_value = .55; t.links.new(pw.outputs[0], f.inputs[0]); a = t.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value = (.93, .95, .95, 1); b = t.nodes.new('ShaderNodeBsdfAnisotropic' if False else 'ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .03; t.links.new(f.outputs[0], mix.inputs[0]); t.links.new(a.outputs[0], mix.inputs[1]); t.links.new(b.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], o.inputs[0]); M['pane'] = m
road(); pane(); M['walk'] = paving('walk', ('#1a1b1f', '#212226', '#2a2b2f'), (.90, .60), .62, .018)
for i, (a, b, t) in enumerate((('#1d2230', '#39404f', (.20, .10)), ('#2a2523', '#4c433d', None), ('#1b2a2c', '#35494a', (.15, .15)), ('#2b2028', '#4a3942', (.22, .075)), ('#23252c', '#44474f', None))): wall(f'wall{i}', a, b, t)
simple('trim', '#2a2d36', '#454851', .7, bump=.01); simple('steel', '#24262d', '#3c3f47', .36, .8); simple('frame', '#3a3d44', '#565a61', .42, .7); simple('dark', '#08090c', '#101116', .5); simple('ac', '#6a6c6a', '#8b8b85', .5, .1, dirt=.8); simple('pipe', '#33363e', '#4a4038', .5, .3); simple('curb', '#4a4b4f', '#6a6b6e', .6, bump=.01)
simple('shut', '#4a5058', '#6a7078', .38, .65, size=1.4, k=(1, 1, .15)); simple('yellow', '#b98a1c', '#8a6414', .45); simple('glass', '#050609', None, .05, .1, dirt=0, spec=.8); simple('board', '#0c0c10', '#17171c', .45, .3); simple('car', '#0d0e12', None, .16, .5, dirt=0); simple('cab', '#c07c1c', None, .22, .1, dirt=.2); simple('tyre', '#0a0a0b', None, .8); simple('chrome', '#8a8c90', None, .2, 1, dirt=0)
simple('redwood', '#3c130d', '#5e2114', .42, size=.5, k=(1, 1, .2)); simple('wood', '#4a2a15', '#6f4322', .5, size=.6, k=(.25, .25, 1)); simple('darkwood', '#1e100a', '#331b10', .42, size=.5); simple('ochre', '#8a5a34', '#a8744a', .8, bump=.006); simple('cream', '#a89878', '#c4b698', .7); simple('tilew', '#a9b0ae', '#c2c8c5', .22, dirt=.6); simple('floor', '#4a3a2c', '#64503c', .3); simple('floorw', '#8b908f', '#a2a7a5', .2)
simple('bamboo', '#a87a3c', '#c89a58', .55, size=.1, k=(1, 1, 5)); simple('pot', '#7c8086', '#a4a8ac', .26, .9); simple('duck', '#7a2a0c', '#a8481a', .22, size=.12, spec=.7); simple('china', '#b8b4a8', '#d0ccc0', .2); simple('brass', '#a87c30', None, .3, .9); simple('green', '#1f5a34', '#2d7a48', .6); simple('leaf', '#1a3a1c', '#2f5a2a', .6, size=.2); simple('crate', '#7a5a34', '#96764a', .8, size=.3); simple('orange', '#c8641a', '#d87a24', .5, size=.05); simple('herb', '#6a5630', '#8a7444', .9, size=.08); simple('redplastic', '#a8241c', None, .35); simple('tassel', '#a01f18', None, .8); simple('cloth', '#1d3f4a', '#2a5866', .85, size=.4)
PACK = []
for i, c in enumerate(('#b93a2c', '#d8a32a', '#2c6db0', '#3a9160', '#d9d4c6', '#7c3a78', '#d06a2a', '#23808c', '#e2c65a', '#a32746')): simple(f'pk{i}', c, None, .35, dirt=.3); PACK.append(f'pk{i}')
for n_, c, p in (('warm', '#ffb765', 17), ('lantern', '#ff9a3c', 3.4), ('tube', '#e4f2ff', 13), ('tubeg', '#dcffe9', 10), ('redlamp', '#ff5a34', 14), ('bulb', '#ffd49a', 60), ('fridge', '#d4ecff', 2.2), ('crt', '#6fa6d8', 1.6), ('goose', '#ffcf96', 26), ('lamp', '#dce8ff', 19), ('tail', '#ff2412', 26), ('taxisign', '#ffd27a', 5), ('head', '#fff0d6', 34), ('beacon', '#ff2034', 18), ('far', '#ffc884', .9), ('far2', '#8cc4ff', .9), ('far3', '#ffe4b4', .8), ('strip_c', '#4db4ff', 2.0), ('strip_w', '#bcd8ff', 1.6), ('strip_r', '#ff344a', 2.4), ('dimwin', '#ffc27c', .8)): lampmat(n_, c, p)
NEON = {'linwan': (1.7, 4.6), 'xiaoye': (3.0, 1.35), 'jiulou': (1.75, 6.0), 'bingshi': (3.0, 1.4), 'mian': (1.5, 3.9), 'majiang': (1.35, 3.1), 'haixian': (4.3, 1.45), 'ya': (1.9, 3.0), 'luguan': (1.2, 3.3)}
BOX = {'cha': (2.7, 1.15), 'zhongbiao': (1.15, 3.6), 'yao': (1.25, 4.2), 'shaola': (1.3, 3.4), 'lifa': (2.5, 1.05), 'chongyin': (2.8, 1.1), 'wujin': (2.6, 1.0), 'zhusu': (1.0, 2.6)}; BILL = {'bill_blue': (7.6, 4.8), 'bill_red': (6.4, 4.2), 'bill_fin': (1.5, 15), 'bill_white': (3.6, 5.6)}
for k in NEON: screen('s_' + k, k + '.png', 3.9)
for k in BOX: screen('s_' + k, k + '.png', 1.1 if k != 'wujin' else .4)
for k in BILL: screen('s_' + k, k + '.png', .85)
for k in ('p_jiaozi', 'p_yao', 'p_zahuo', 'p_xiu', 'p_mian', 'p_dan'):
    n = N(k); u = n.new('ShaderNodeUVMap'); i = n.new('ShaderNodeTexImage', interpolation='Cubic'); i.image = bpy.data.images.load(str(TEX / (k + '.png'))); n.set(i.inputs[0], u.outputs[0]); M[k] = n.done(i.outputs[0], .42)
    if k == 'p_dan': n.set(n.b.inputs['Emission Color'], i.outputs[0]); emit(n.m, .34)
for k in ('menu_a', 'menu_b', 'notice'): paper(k, k + '.png')
screen('windows', 'windows.png', 1.15)

# ---------- 攒面 ----------
def quad(k, P, uv=((0, 0), (1, 0), (1, 1), (0, 1))): v, t = UV.setdefault(k, ([], [])); v += P; t += uv
def flat(k, x0, x1, y, z0, z1, uv=((0, 0), (1, 0), (1, 1), (0, 1))): quad(k, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], uv)                    # 正对镜头的一块
class Side:
    """贴着一侧楼面的坐标：u 往楼里是正，v 顺着街，z 朝上"""
    def __init__(s, side): s.s = side
    def x(s, u): return s.s * (WALL + u)
    def box(s, k, u0, u1, v0, v1, z0, z1): a, b = sorted((s.x(u0), s.x(u1))); g.box(k, a, min(v0, v1), min(z0, z1), b, max(v0, v1), max(z0, z1))
    def face(s, k, u, v0, v1, z0, z1, uv=None):                                                         # 朝街的一块贴图，从街上看字是正的
        a, b = (v1, v0) if s.s > 0 else (v0, v1); quad(k, [(s.x(u), a, z0), (s.x(u), b, z0), (s.x(u), b, z1), (s.x(u), a, z1)], uv or ((0, 0), (1, 0), (1, 1), (0, 1)))
    def cross(s, k, v, u0, u1, z0, z1): a, b = sorted((s.x(u0), s.x(u1))); flat(k, a, b, v, z0, z1)     # 横在店里、正对镜头的一块
    def round(s, k, u, v, prof, n=18): g.lathe(k, s.x(u), v, prof, n)
    def rod(s, k, a, b, r, n=6): g.tube(k, [(s.x(a[0]), a[1], a[2]), (s.x(b[0]), b[1], b[2])], r, n)
BR = random.Random(9)
def bush(p, u, v, z, h, n):                                                     # 盆栽：一片片往外弯的叶子
    for _ in range(n):
        a = BR.uniform(0, 6.283); l = h * BR.uniform(.55, 1.1); w = l * BR.uniform(.07, .12); e = BR.uniform(.25, 1.0); c, s = math.cos(a), math.sin(a); X, Y = p.x(u), v; P = [(l * e * t * .8, z + l * (t - .55 * e * t * t), w * math.sin(math.pi * min(1, t * .9 + .1))) for t in (0, .3, .6, .85, 1)]
        V = [q for r, zz, ww in P for q in ((X + c * r - s * ww, Y + s * r + c * ww, zz), (X + c * r + s * ww, Y + s * r - c * ww, zz))]; g.add('leaf', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)])
CELL = lambda i: (lambda c, r: ((c / 4, 1 - (r + 1) / 4), ((c + 1) / 4, 1 - (r + 1) / 4), ((c + 1) / 4, 1 - r / 4), (c / 4, 1 - r / 4)))(i % 4, i // 4)

# ---------- 店 ----------
D = 4.2
def shell(p, a, b, wallk, floork, low=None):
    p.box('dark', D, D + .1, a, b, WALK, 3.25); p.box(wallk, D - .03, D, a, b, WALK, 3.2); p.box(wallk, 0, D, b - .02, b + .05, WALK, 3.2); p.box(wallk, 0, D, a - .05, a + .02, WALK, 3.2); p.box(floork, 0, D, a, b, WALK, WALK + .02); p.box('cream' if wallk != 'tilew' else 'tilew', 0, D, a, b, 3.2, 3.3)
    if low: p.box(low, D - .07, D - .02, a, b, WALK, 1.25); p.box(low, 0, D, b - .07, b, WALK, 1.25); p.box('darkwood', 0, D, b - .10, b, 1.23, 1.30); p.box('darkwood', D - .10, D, a, b, 1.23, 1.30)
def front(p, a, b, door=.5, sill=.55, k='frame', parts=3):
    """门面：矮墙、窗框、一扇开着的门洞"""
    dv0 = a + (b - a) * door - .55; dv1 = dv0 + 1.1
    for v0, v1 in ((a, dv0), (dv1, b)):
        if v1 - v0 < .4: continue
        p.box('trim', -.02, .14, v0, v1, WALK, WALK + sill); p.box(k, -.04, .10, v0, v1, WALK + sill, WALK + sill + .06); m = max(1, round((v1 - v0) / 1.25))
        for i in range(m + 1): v = v0 + (v1 - v0) * i / m; p.box(k, -.03, .07, v - .028, v + .028, WALK + sill, 3.0)
        p.box(k, -.03, .07, v0, v1, 2.42, 2.48); p.box('pane', .02, .03, v0, v1, WALK + sill, 3.0)
    p.box(k, -.04, .10, a, b, 2.98, 3.08)
def lantern(p, u, v, z, s=1.0):                                                  # 六角宫灯：亮芯、六根木骨、红穗子
    p.round('lantern', u, v, [(.10 * s, z - .40 * s), (.155 * s, z - .30 * s), (.155 * s, z), (.10 * s, z + .10 * s)], 6)
    for i in range(6): q = math.pi / 3 * i; x, y = .165 * s * math.cos(q), .165 * s * math.sin(q); g.tube('darkwood', [(p.x(u) + x, v + y, z - .32 * s), (p.x(u) + x, v + y, z + .02 * s)], .012 * s, 4)
    p.round('redwood', u, v, [(.19 * s, z + .02 * s), (.21 * s, z + .05 * s), (.06 * s, z + .16 * s)], 6); p.round('redwood', u, v, [(.12 * s, z - .44 * s), (.19 * s, z - .33 * s), (.17 * s, z - .30 * s)], 6); p.round('tassel', u, v, [(.03, z - .80 * s), (.022, z - .44 * s)], 6); p.rod('dark', (u, v, z + .14 * s), (u, v, 3.2), .008, 4)
def steamers(p, u, v, z, n): [p.round('bamboo', u, v, [(.21, z + i * .125), (.215, z + i * .125 + .10), (.20, z + i * .125 + .105)], 18) for i in range(n)]; p.round('bamboo', u, v, [(.215, z + n * .125), (.19, z + n * .125 + .05), (.03, z + n * .125 + .08)], 18)
def pot(p, u, v, z, r, h): p.round('pot', u, v, [(r, z), (r, z + h), (r * 1.06, z + h + .01), (r * .9, z + h + .05), (.04, z + h + .09), (.04, z + h + .13), (.01, z + h + .14)], 20)
def stool(p, u, v, k='redwood'): p.round(k, u, v, [(.17, .60), (.18, .62), (.18, .66), (.01, .67)], 14); [p.rod(k, (u + .13 * c, v + .13 * s_, .60), (u + .17 * c, v + .17 * s_, WALK), .018, 5) for c, s_ in ((1, 1), (1, -1), (-1, 1), (-1, -1))]
def table(p, u, v): p.box('wood', u - .42, u + .42, v - .42, v + .42, .86, .91); [p.box('redwood', u + a - .03, u + a + .03, v + b - .03, v + b + .03, WALK, .86) for a in (-.35, .35) for b in (-.35, .35)]; p.round('china', u + .1, v - .1, [(.05, .91), (.11, .97), (.10, .965)], 12); p.round('china', u - .2, v + .12, [(.05, .91), (.05, 1.02), (.02, 1.03)], 10); [stool(p, u + a, v + b) for a, b in ((-.68, 0), (.68, 0), (0, -.68), (0, .68))]
def goods(p, u0, u1, v0, v1, z, hmin=.12, hmax=.28, along='u', d=.16):
    """架子上一排货：高矮、颜色都不一样，几处空着"""
    q = (u0 if along == 'u' else v0); e = (u1 if along == 'u' else v1)
    while q < e - .06:
        w = R.uniform(.07, .17); rep = R.randint(1, 4); k = R.choice(PACK); h = R.uniform(hmin, hmax); round_ = R.random() < .35
        for _ in range(rep):
            if q + w > e: break
            if R.random() < .94:
                if along == 'u': p.round(k, q + w / 2, (v0 + v1) / 2, [(w * .44, z), (w * .44, z + h * .7), (w * .2, z + h * .82), (w * .2, z + h)], 8) if round_ else p.box(k, q + .004, q + w - .004, v0, v1, z, z + h)
                else: p.round(k, (u0 + u1) / 2, q + w / 2, [(w * .44, z), (w * .44, z + h * .7), (w * .2, z + h * .82), (w * .2, z + h)], 8) if round_ else p.box(k, u0, u1, q + .004, q + w - .004, z, z + h)
            q += w
        q += R.choice((0, 0, .02, .09))
def eatery(p, a, b, menu='menu_a'):
    shell(p, a, b, 'ochre', 'floor', 'redwood'); front(p, a, b, .60, .75, 'darkwood')
    p.cross(menu, b - .09, .35, 3.75, 1.72, 2.90); p.cross(menu, b - .085, .35, 3.75, 1.72, 2.90); p.face(menu, D - .06, a + .4, b - .5, 1.75, 2.85)
    for u, v in ((.75, a + 1.0), (.75, a + 2.6), (.75, b - .8), (2.5, a + 1.2), (2.5, b - 1.4)): lantern(p, u, v, 2.78, 1.15)
    v1 = a + (b - a) * .60 - .6; p.box('steel', .16, .85, a + .15, v1, WALK, 1.0); p.box('pot', .13, .90, a + .1, v1 + .05, 1.0, 1.05); steamers(p, .48, a + .5, 1.05, 5); steamers(p, .50, a + 1.0, 1.05, 3); pot(p, .50, a + 1.62, 1.05, .26, .34); pot(p, .50, a + 2.2, 1.05, .20, .24)
    for i in range(6): p.round('duck', .30, a + .30 + i * .40, [(.02, 2.40), (.045, 2.36), (.05, 2.30), (.042, 2.22), (.07, 2.16), (.10, 2.09), (.122, 2.00), (.122, 1.92), (.10, 1.83), (.06, 1.77), (.02, 1.745)], 20) if i % 5 != 3 else 0; p.rod('pot', (.30, a + .30 + i * .40, 2.40), (.30, a + .30 + i * .40, 2.50), .008, 4)
    p.rod('pot', (.30, a + .1, 2.50), (.30, v1, 2.50), .014, 6); p.box('warm', .50, .58, a + .2, v1 - .1, 2.90, 2.94)
    for u, v in ((1.75, b - 1.05), (3.2, b - 1.05), (2.3, a + 2.2)): table(p, u, v)
def herbs(p, a, b):
    shell(p, a, b, 'cream', 'floor', 'darkwood'); front(p, a, b, .5, .55, 'darkwood')
    for i in range(12):                                                         # 百子柜：正对街的一面墙全是小抽屉
        for j in range(6): u = .30 + i * .31; z = .55 + j * .24; p.box('wood', u, u + .285, b - .34, b - .10, z, z + .215); p.round('brass', u + .1425, b - .345, [(.022, z + .09), (.022, z + .12)], 8)
    p.box('darkwood', .25, 4.05, b - .33, b - .06, WALK, 2.05)
    for z in (2.08, 2.50): p.box('darkwood', .25, 4.05, b - .34, b - .06, z, z + .035); [p.round(R.choice(('china', 'china', 'green', 'pot')), .42 + i * .235, b - .20, [(.075, z + .035), (.09, z + .10), (.085, z + .25), (.05, z + .28), (.055, z + .32), (.01, z + .34)], 20) for i in range(16) if R.random() < .9]
    p.box('darkwood', 1.5, 2.1, a + .5, b - 1.0, WALK, 1.05); p.box('wood', 1.44, 2.16, a + .45, b - .95, 1.05, 1.10); p.round('brass', 1.8, a + 1.4, [(.10, 1.10), (.02, 1.13), (.02, 1.42), (.16, 1.43), (.17, 1.45)], 14)
    for i in range(13): v = a + .35 + i * (b - a - .8) / 12; p.round('herb', .55 + .25 * (i % 2), v, [(.015, 2.95), (.05, 2.86), (.10, 2.62), (.06, 2.46), (.09, 2.36)], 7)
    for v in (a + 1.2, b - 1.3): p.round('green', 1.8, v, [(.03, 2.62), (.07, 2.58), (.24, 2.42), (.25, 2.40)], 16); p.round('bulb', 1.8, v, [(.05, 2.40), (.06, 2.44), (.01, 2.50)], 10); p.rod('dark', (1.8, v, 2.6), (1.8, v, 3.2), .01, 4)
    p.box('warm', .2, 4.0, b - .42, b - .38, 2.98, 3.02); p.box('warm', .22, .27, a + .3, b - .3, 2.92, 2.95)
def mart(p, a, b):
    shell(p, a, b, 'tilew', 'floorw'); front(p, a, b, .42, .35, 'frame')
    for v in (a + 1.0, (a + b) / 2, b - 1.0): p.box('tubeg', .5, D - .4, v - .05, v + .05, 3.12, 3.18)
    p.box('frame', .15, 4.1, b - .72, b - .05, WALK, 2.35)                      # 冰柜：一排玻璃门，里面亮
    for i in range(5):
        u = .22 + i * .775; p.box('fridge', u, u + .70, b - .16, b - .14, .42, 2.12); p.box('pane', u, u + .70, b - .74, b - .735, .40, 2.14); p.box('frame', u + .70, u + .775, b - .76, b - .70, WALK, 2.35)
        for z in (.42, .84, 1.26, 1.68): p.box('frame', u, u + .70, b - .62, b - .16, z - .02, z); goods(p, u + .02, u + .69, b - .60, b - .50, z, .20, .33)
    for u in (1.15, 2.55):
        p.box('frame', u - .03, u + .03, a + .5, b - 1.5, WALK, 1.65)
        for z in (.35, .72, 1.09, 1.42): p.box('frame', u - .28, u + .28, a + .5, b - 1.5, z - .02, z); goods(p, u - .27, u - .12, a + .52, b - 1.52, z, .12, .27, 'v'); goods(p, u - .28, u + .28, a + .48, a + .56, z, .12, .27)
def grocer(p, a, b):
    shell(p, a, b, 'cream', 'floor'); front(p, a, b, .5, 0.0, 'frame') if False else p.box('frame', -.04, .10, a, b, 2.98, 3.08)
    for z in (.75, 1.20, 1.65, 2.10, 2.55): p.box('wood', .3, 4.0, b - .36, b - .06, z - .03, z); goods(p, .32, 3.98, b - .30, b - .18, z, .18, .36); p.box('wood', D - .36, D - .06, a + .2, b - .4, z - .03, z); goods(p, D - .30, D - .18, a + .22, b - .42, z, .18, .36, 'v')
    for i in range(4):                                                          # 门口斜摆的果筐，上面吊红灯罩
        v = a + .35 + i * (b - a - .7) / 4; w = (b - a - .7) / 4 - .08
        for j in range(3):
            u0 = -.95 + j * .48; z = .50 + j * .22; p.box('crate', u0, u0 + .46, v, v + w, z - .20, z); k = ('orange', 'green', 'pk0', 'pk8', 'leaf')[(i + j * 2) % 5]
            for q in range(5):
                for t in range(3): p.round(k, u0 + .08 + t * .15, v + .10 + q * (w - .2) / 4, [(.02, z - .02), (.07, z + .02), (.075, z + .06), (.03, z + .12)], 8)
        p.box('crate', -.95, .45, v, v + w, WALK, .30)
        p.round('redplastic', -.35, v + w / 2, [(.03, 2.42), (.06, 2.38), (.20, 2.20), (.205, 2.18)], 16); p.round('redlamp', -.35, v + w / 2, [(.05, 2.16), (.07, 2.21), (.01, 2.28)], 10); p.rod('dark', (-.35, v + w / 2, 2.4), (-.35, v + w / 2, 3.1), .008, 4)
    for i in range(9): v = a + .4 + i * (b - a - .8) / 8; [p.box(PACK[(i * 3 + q) % 10], .14, .17, v - .09, v + .09, 2.72 - q * .22, 2.90 - q * .22) for q in range(R.randint(2, 4))]
    p.box('warm', .6, 3.8, (a + b) / 2 - .04, (a + b) / 2 + .04, 3.12, 3.17)
def repair(p, a, b):
    shell(p, a, b, 'cream', 'floor'); front(p, a, b, .45, .60, 'steel')
    for z in (.70, 1.30, 1.90, 2.45):
        p.box('steel', .3, 4.0, b - .60, b - .06, z - .03, z); u = .34
        while u < 3.6:
            w = R.uniform(.34, .62); h = R.uniform(.30, .46); p.box(R.choice(('board', 'darkwood', 'cream', 'cloth')), u, u + w, b - .56, b - .10, z, z + h); p.box('crt' if R.random() < .34 else 'glass', u + .05, u + w * .74, b - .572, b - .56, z + .05, z + h - .05); [p.round('brass', u + w * .87, b - .575, [(.02, z + q), (.02, z + q + .035)], 6) for q in (.08, .16)]; u += w + R.uniform(.02, .12)
    p.box('wood', .3, 1.0, a + .4, b - 1.5, .95, 1.0); [p.box(PACK[i % 10], .4 + (i % 3) * .2, .52 + (i % 3) * .2, a + .5 + i * .3, a + .66 + i * .3, 1.0, 1.0 + R.uniform(.08, .3)) for i in range(7)]
    p.round('green', .7, a + 1.4, [(.02, 1.62), (.05, 1.60), (.15, 1.48)], 14); p.round('bulb', .7, a + 1.4, [(.03, 1.47), (.035, 1.50), (.01, 1.53)], 8); p.box('tube', 1.0, 3.6, (a + b) / 2 - .03, (a + b) / 2 + .03, 3.12, 3.16)
def closed(p, a, b):
    for i in range(40): z = WALK + i * .0745; p.box('shut', .04 + .022 * (i % 2), .12, a, b, z, z + .0725)
    p.box('steel', 0, .16, a, b, WALK, WALK + .10); p.box('steel', -.02, .20, a, a + .08, WALK, 3.1); p.box('steel', -.02, .20, b - .08, b, WALK, 3.1); v = a + (b - a) * R.uniform(.3, .6); p.face('notice', .03, v - .75, v + .75, 1.35, 1.97); p.box('dark', .02, .18, a, b, 3.1, 3.3)
SHOP = {'eatery': (eatery, 'p_jiaozi'), 'noodle': (lambda p, a, b: eatery(p, a, b, 'menu_b'), 'p_mian'), 'herbs': (herbs, 'p_yao'), 'mart': (mart, 'p_dan'), 'grocer': (grocer, 'p_zahuo'), 'repair': (repair, 'p_xiu'), 'closed': (closed, None)}
ROW = {1: ['mart', 'eatery', 'closed', 'grocer', 'herbs', 'closed', 'repair', 'noodle', 'closed', 'mart'], -1: ['closed', 'herbs', 'grocer', 'closed', 'mart', 'noodle', 'closed', 'repair', 'grocer', 'closed']}
def shops(side, y0, y1, w0, i0):
    """一栋楼底下的铺面：柱子、门匾、匾上的射灯、挑出来的铁皮檐"""
    p = Side(side); n = max(1, round((y1 - y0) / 5.0)); w = (y1 - y0) / n
    for i in range(n):
        a, b = y0 + i * w + .28, y0 + (i + 1) * w - .28; kind = ROW[side][(i0 + i) % 10] if y1 > 6 else 'closed'; f, plate = SHOP[kind]; f(p, a, b); p.box(w0, -.02, D + .2, y0 + i * w, a, 0, 4.3); p.box(w0, -.02, D + .2, b, y0 + (i + 1) * w, 0, 4.3); p.box(w0, 0, D + .2, a, b, 3.3, 4.3)
        if plate:
            m = min((b - a) / 2 - .1, 2.2); c = (a + b) / 2; p.box('board', -.10, 0, c - m - .06, c + m + .06, 3.36, 4.16); p.face(plate, -.105, c - m, c + m, 3.40, 4.12)
            if kind != 'mart':
                for q in (-.6, 0, .6): v = c + q * m; p.rod('steel', (0, v, 4.22), (-.52, v, 4.42), .014, 5); p.round('steel', -.55, v, [(.02, 4.45), (.05, 4.42), (.095, 4.33)], 10); p.round('goose', -.55, v, [(.05, 4.325), (.05, 4.34)], 8)
        if kind in ('closed', 'grocer', 'repair'): [p.box('steel', -1.25 + q * .25, -.98 + q * .25, a - .05, b + .05, 3.02 + q * .055, 3.04 + q * .055) for q in range(5)]; [p.rod('steel', (0, v, 2.75), (-1.2, v, 3.02), .016, 5) for v in (a + .1, b - .1)]
        if kind == 'closed' and plate is None: p.box('board', -.06, 0, a + .3, b - .3, 3.42, 4.10)
    p.box('trim', -.42, 0, y0, y1, 4.30, 4.46); p.box('trim', -.46, -.40, y0, y1, 4.26, 4.52)
    return n

# ---------- 楼 ----------
def facade(side, y0, y1, h, w0, style):
    p = Side(side); z0 = 4.46; fl = 3.05; nf = int((h - z0 - .4) / fl); p.box(w0, .32, 13, y0, y1, z0, h); lit = lambda: R.random() < (.20 if y0 < 30 else .30)
    if style == 'modern':
        p.box('glass', .06, .30, y0 + .1, y1 - .1, z0, h - .2); n = max(3, round((y1 - y0) / 1.5)); [p.box('frame', -.08, .08, y0 + (y1 - y0) * i / n - .04, y0 + (y1 - y0) * i / n + .04, z0, h) for i in range(n + 1)]
        for j in range(nf + 1):
            z = z0 + j * fl; p.box('trim', -.03, .10, y0, y1, z, z + .62)
            for i in range(n):
                if R.random() < .20: a = y0 + (y1 - y0) * i / n + .05; p.face('windows', .05, a, a + (y1 - y0) / n - .1, z + .64, z + fl - .04, CELL(R.choice((3, 5, 7, 11))))
        p.box('trim', -.2, .4, y0, y1, h, h + .5); return
    n = max(2, round((y1 - y0) / R.uniform(2.3, 2.9))); w = (y1 - y0) / n; ww = w * (.80 if style == 'ribbon' else R.uniform(.52, .62)); wh = 1.35; cage = R.random() < .5
    for j in range(nf + 1):
        z = z0 + j * fl; top = min(z + fl, h); p.box(w0, 0, .32, y0, y1, z, z + .92)
        if z + .92 + wh < top: p.box(w0, 0, .32, y0, y1, z + .92 + wh, top)
        for i in range(n + 1): c = y0 + i * w; r0, r1 = max(y0, c - (w - ww) / 2), min(y1, c + (w - ww) / 2); p.box(w0, 0, .32, r0, r1, z + .92, z + .92 + wh)
        p.box('trim', -.05, 0, y0, y1, z - .08, z + .06)
        for i in range(n):
            a, b = y0 + i * w + (w - ww) / 2, y0 + (i + 1) * w - (w - ww) / 2; zb = z + .92; zt = zb + wh; on = lit(); p.box('trim', -.09, .05, a - .06, b + .06, zb - .07, zb)
            if on: p.face('windows', .26, a, b, zb, zt, CELL(R.randrange(16)))
            p.box('pane' if on else 'glass', .18, .19, a, b, zb, zt); m = 3 if style == 'ribbon' else 2
            for q in range(m + 1): v = a + (b - a) * q / m; p.box('frame', .13, .20, v - .025, v + .025, zb, zt)
            for q in (zb, zb + wh * .68, zt - .05): p.box('frame', .13, .20, a, b, q, q + .045)
            if R.random() < .46:
                v = R.uniform(a, max(a + .02, b - .80)); p.box('ac', -.46, -.06, v, v + .78, zb - .72, zb - .18); p.round('dark', -.465, v + .3, [(.0, 0), (.0, 0)], 3) if False else p.box('dark', -.47, -.46, v + .08, v + .54, zb - .67, zb - .23); [p.box('ac', -.478, -.47, v + .08, v + .54, zb - .64 + q * .08, zb - .625 + q * .08) for q in range(5)]; p.rod('steel', (0, v + .1, zb - .74), (-.44, v + .1, zb - .74), .015, 4); p.rod('steel', (0, v + .68, zb - .74), (-.44, v + .68, zb - .74), .015, 4); p.rod('pipe', (-.02, v + .84, zb - .5), (-.02, v + .84, z - .9), .02, 5)
            if cage and R.random() < .55:
                for q in range(8): v = a + (b - a) * q / 7; p.rod('steel', (-.02, v, zb), (-.40, v, zb), .010, 4); p.rod('steel', (-.40, v, zb), (-.40, v, zt), .010, 4)
                for q in (zb, zb + wh / 2, zt): p.rod('steel', (-.40, a, q), (-.40, b, q), .012, 4)
                if R.random() < .5: p.round('china', -.24, a + .3, [(.09, zb + .02), (.12, zb + .20)], 8); bush(p, -.24, a + .3, zb + .2, .30, 16)
            elif R.random() < .16 and y0 < 60:                                  # 晾衣杆
                p.rod('bamboo', (0, a + .2, zb + .1), (-1.5, a + .2, zb + .32), .018, 5)
                for q in range(4): u = -.35 - q * .30; k = R.choice(('cloth', 'cream', 'pk0', 'pk2')); g.box(k, *sorted((p.x(u), p.x(u + .24)))[:1], a + .19, zb - .45, sorted((p.x(u), p.x(u + .24)))[1], a + .215, zb + .14)
    for q in range(R.randint(2, 4)): c = R.uniform(y0 + .3, y1 - .3); p.rod('pipe', (-.08, c, 4.5), (-.08, c, h), R.choice((.05, .07)), 7); [p.box('pipe', -.17, 0, c - .1, c + .1, z0 + 3 * k, z0 + 3 * k + .06) for k in range(int((h - z0) / 3))]
    p.box('trim', -.22, .3, y0, y1, h, h + .5)
for side in (-1, 1):
    y = 9.0 - 10.4; i = 0; k = -2; heights = random.Random(7 + side)
    while y < 134:
        w = 10.4 if y < 28 else (10.0 if heights.random() < .5 else 15.0); far = max(0, y) / 110; st = 'modern' if (y > 46 and i % 3 == 1) else heights.choice(('punch', 'ribbon', 'punch')); w0 = f'wall{(i * 2 + (side > 0)) % 5}'
        k += shops(side, y, y + w - .06, w0, k) if y < 74 else (Side(side).box(w0, 0, 13, y, y + w - .06, 0, 4.46) or [Side(side).box(R.choice(('dimwin', 'far3', 'far2')), -.02, 0, y + q * 2.5 + .3, y + q * 2.5 + 2.1, .9, 2.8) for q in range(int(w / 2.5)) if R.random() < .6] and 0)
        facade(side, y, y + w - .06, heights.uniform(28, 46) + 14 * far * heights.random(), w0, st); y += w; i += 1

# ---------- 招牌：每块都从楼面伸钢架挂出来。x、top 是 1440 图上的像素，d 是离镜头多远 ----------
HANG = [('linwan', -1, 33, 447, 150), ('cha', -1, 40, 489, 318), ('jiulou', -1, 45, 519, 112), ('ya', -1, 50, 537, 258), ('haixian', -1, 52, 557, 216), ('zhongbiao', -1, 58, 560, 128), ('bingshi', -1, 66, 577, 392), ('yao', -1, 74, 613, 396), ('lifa', -1, 86, 611, 436),
        ('shaola', 1, 33, 966, 206), ('chongyin', 1, 36, 907, 346), ('mian', 1, 43, 907, 214), ('xiaoye', 1, 48, 858, 312), ('luguan', 1, 55, 868, 232), ('zhusu', 1, 62, 857, 352), ('wujin', 1, 70, 818, 398), ('majiang', 1, 80, 822, 420), ('bill_red', 1, 104, 752, 388), ('bill_blue', -1, 98, 629, 386),
        ('mian', -1, 118, 641, 400), ('zhongbiao', 1, 122, 784, 404), ('linwan', 1, 100, 806, 432)] if which == 'wide' else [
    ('linwan', -1, 33, 234, 198), ('cha', -1, 42, 256, 353), ('bingshi', -1, 66, 312, 391), ('yao', -1, 74, 345, 416), ('bill_blue', -1, 98, 344, 455),
    ('shaola', 1, 33, 541, 192), ('mian', 1, 43, 527, 316), ('luguan', 1, 55, 500, 352), ('xiaoye', 1, 48, 488, 418), ('chongyin', 1, 37, 518, 458), ('bill_red', 1, 104, 417, 450)]
for k, side, d, sx, sy in HANG:
    w, h = (NEON | BOX | BILL)[k]; x0 = (sx - VX) * d / F; x1 = x0 + w; z1 = EYE + (VY - sy) * d / F; z0 = z1 - h; t = .16 if k in NEON else .24; g.box('board@.02', x0, d, z0, x1, d + t, z1); m = .02; flat('s_' + k, x0 + m, x1 - m, d - .004, z0 + m, z1 - m)
    inner = x0 if side < 0 else x1; wallx = side * WALL
    for z in ((z0 + h * .22, z1 - h * .18) if h > 1.2 else (z0 + h * .3, z1 - .1)): g.box('steel', min(inner, wallx), d + t * .3, z - .035, max(inner, wallx), d + t * .3 + .07, z + .035)
    far_ = x1 if side < 0 else x0; g.tube('steel', [(wallx, d + t / 2, z1 + min(2.2, w * .7)), (far_ + side * w * .2, d + t / 2, z1)], .022, 4)

# ---------- 街面 ----------
g.box('road', -HALF, -12, -.2, HALF, 152, 0)
for s in (-1, 1):
    g.box('walk', *sorted((s * (HALF + .16), s * (WALL + .4)))[:1], -12, 0, sorted((s * (HALF + .16), s * (WALL + .4)))[1], 138, WALK); y = -12
    while y < 138: g.box('curb@.015', min(s * HALF, s * (HALF + .16)), y, -.15, max(s * HALF, s * (HALF + .16)), y + .985, WALK + .005); y += 1.0
    for y in (16, 35, 54): c = s * (HALF + .72); g.tube('steel', [(c, y, WALK), (c, y, 8.25)], [.09, .055], 10); g.lathe('steel', c, y, [(.17, WALK), (.17, .5), (.10, .62)], 10); g.box('steel', min(c, c - s * 2.6), y - .04, 8.2, max(c, c - s * 2.6), y + .04, 8.28); a, b = sorted((c - s * 2.6, c - s * 1.45)); g.box('steel', a - .04, y - .16, 8.19, b + .04, y + .16, 8.27); g.box('lamp', a, y - .13, 8.13, b, y + .13, 8.19)
    for i in range(28):
        y = 7.2 + i * 1.5; X = s * (HALF + .33)
        if s > 0 and y < 22: g.tube('yellow', [(X, y, WALK), (X, y, 1.12)], .032, 8); [g.tube('yellow', [(X, y, q), (X, y + 1.5, q)], .026, 8) for q in (.62, 1.12)]
        elif i % 2 == 0: g.lathe('dark', X, y, [(.10, WALK), (.095, 1.02), (.06, 1.07)], 12); [g.lathe('yellow', X, y, [(.101, q), (.101, q + .07)], 12) for q in (.74, .89)]
for x, y in ((-1.1, 14.5), (3.9, 22.0), (-4.6, 31.0), (1.2, 44.0)): g.lathe('steel', x, y, [(.36, .001), (.36, .012), (.33, .012), (.33, .004), (.05, .006)], 28); [g.cbox('steel', x, y + q * .11, .004, .5 - abs(q) * .09, .045, .009) for q in range(-2, 3)]
for s in (-1, 1):
    for y in (12.5, 27, 42): [g.box('steel', s * (HALF - .30) - .16, y + q * .06, .001, s * (HALF - .30) + .16, y + q * .06 + .032, .014) for q in range(10)]
# 铺子门口的东西：啤酒箱、塑料凳、花盆、纸箱
def props(side):
    p = Side(side); r = random.Random(3 + side)
    for y in ((15.0, 20.2, 27.5, 35.5, 46) if side > 0 else (12.6, 19.8, 26.0, 33.0, 41.5)):
        [p.box(r.choice(('redplastic', 'pk7', 'pk2')), -.62 + .02 * q, -.22 + .02 * q, y, y + .42, WALK + q * .30, WALK + q * .30 + .28) for q in range(r.randint(2, 4))]; p.box('crate', -.60, -.12, y + .52, y + 1.0, WALK, WALK + .40); p.round('redplastic', -.95, y + .3, [(.17, WALK), (.13, .56), (.14, .58), (.01, .59)], 10); p.round('china', -.38, y - .4, [(.14, WALK), (.20, .52)], 10); bush(p, -.38, y - .4, .50, .72, 46)
for s in (-1, 1): props(s)
def car(x, y, taxi):
    h, Lg, Wd = G(), 4.6, 1.8; body = 'cab' if taxi else 'car'; prof = [(-.5, .30), (-.5, .82), (-.42, .94), (.16, .95), (.46, .84), (.5, .72), (.5, .30)]; h.loft(body + '@.08', [[(q * Wd / 2, a * Lg, z) for a, z in prof] for q in (-1, 1)]); cab = [(-.36, .94), (-.27, 1.44), (.05, 1.46), (.19, .95)]; h.loft('glass@.03', [[(q * (Wd / 2 - .08 - (.15 if z > 1.2 else 0)), a * Lg, z) for a, z in cab] for q in (-1, 1)]); h.loft(body + '@.04', [[(q * (Wd / 2 - .22), a * Lg, z) for a, z in ((-.28, 1.43), (-.27, 1.51), (.04, 1.53), (.055, 1.45))] for q in (-1, 1)])
    for a in (-.31, .31):
        for q in (-1, 1): h.tube('tyre', [(q * (Wd / 2 - .18), a * Lg, .32), (q * (Wd / 2 + .01), a * Lg, .32)], .32, 14)
    for q in (-1, 1): h.box('tail', q * .66 - .17, -Lg / 2 - .02, .66, q * .66 + .17, -Lg / 2 + .02, .82)
    h.box('chrome@.02', -Wd / 2 + .05, -Lg / 2 - .08, .36, Wd / 2 - .05, -Lg / 2 + .02, .50); h.box('china', -.26, -Lg / 2 - .025, .56, .26, -Lg / 2, .68); taxi and h.cbox('taxisign', 0, -.1, 1.53, .7, .26, .2)
    for k, (V, F_) in h.d.items(): g.add(k, [(x + a, y + Lg / 2 + b, c) for a, b, c in V], F_)
for i, (x, y) in enumerate(L['cars']): car(x, y, i == 0)

# ---------- 尽头：主楼和它后面的楼群，形状照旧；主楼正面加两根立杆，龙首的横梁落在上面 ----------
E = 150; tw = L['tower'] * E / F; T = random.Random(23)
def scraper(x, w, y, d, h, hero=False):
    g.box('glass', x - w / 2, y, 0, x + w / 2, y + d, h); n = 12 if hero else max(4, int(w / 2.4)); [g.box('frame', x - w / 2 + (i + .5) * w / n - .14, y - .3, 0, x - w / 2 + (i + .5) * w / n + .14, y + .02, h) for i in range(n)]; f = 3.6
    for j in range(2, int(h / f) - 1):
        g.box('trim', x - w / 2, y - .16, j * f, x + w / 2, y + .02, j * f + .5); a = 0
        while a < n:
            m = T.randint(1, 3)
            m = min(m, max(1, 7 - a)) if hero else m
            if T.random() < (.24 if hero else .20) and not (hero and (VY - (j * f + 3 - EYE) * F / E < L['signs']['gov'][1] + L['signs']['gov'][3] + 20 or 6 < a < 9)): c = T.choice(('far', 'far', 'far2', 'far3')); [g.box(c, x - w / 2 + (q + .5) * w / n + .22, y - .06, j * f + .9, x - w / 2 + (q + 1.5) * w / n - .22, y - .02, j * f + 2.3) for q in range(a, min(n - 1, a + m))]
            a += m
    if hero:
        for s in (-1, 1): g.box('strip_c', s * w * .49 - .12, y - .46, h * .12, s * w * .49 + .12, y - .34, h * .96); k_ = L['signs']['gov'][2] / 300; g.box('frame', s * 110 * k_ * E / F - .3, y - 1.4, EYE + (VY - L['signs']['gov'][1] - 140 * k_) * E / F, s * 110 * k_ * E / F + .3, y - .3, h); g.box('glass', *sorted((s * w * .5, s * w * .7))[:1], y + 4, 0, sorted((s * w * .5, s * w * .7))[1], y + w * .65, h * .86)
        [g.box('frame', x - w / 2 - q * w * .02, y - q * w * .02, h + q * w * .025, x + w / 2 + q * w * .02, y + w * .8 + q, h + (q + 1) * w * .025) for q in range(6)]
    elif T.random() < .5: s = x + T.choice((-1, 1)) * w * .47; g.box(T.choice(('strip_c', 'strip_w', 'strip_r')), s - .15, y - .4, h * .3, s + .15, y - .3, h * .97)
    if not hero and h > 58: g.box('beacon', x - .4, y - .2, h + .2, x + .4, y + .6, h + 1)
top = EYE + (VY - L['roof']) * E / F; scraper(0, tw, E, tw * .8, top, True)
for a, w, b, h in ((-.95, 18, 14, 1.12), (.98, 20, 18, 1.06), (-.52, 16, 38, 1.24), (.55, 17, 42, 1.20), (-1.55, 22, 26, .96), (1.52, 21, 30, 1.15), (0, 22, 68, 1.32)): scraper(a * tw, w, E + b, 16, top * h)
w, h, a, b = (2.0, 20.5, 747, 236) if which == 'wide' else (1.8, 17, 419, 208); x0 = (a - VX) * 147 / F; z1 = EYE + (VY - b) * 147 / F; flat('s_bill_fin', x0, x0 + w, 147, z1 - h, z1); g.box('board', x0, 147.02, z1 - h, x0 + w, E, z1)

# 街尾横过去的那条路：一排小店的光、红绿灯、迎面来的车灯
for i in range(26): x = -15 + i * 1.18; T.random() < .7 and g.box(T.choice(('far', 'far3', 'far2', 'dimwin')), x, 143.9, .5, x + T.uniform(.5, 1.0), 144, T.uniform(1.6, 3.0))
for i in range(9): x = T.uniform(-14, 14); z = T.uniform(3.6, 9); g.box(T.choice(('strip_r', 'strip_c', 'far', 'strip_w')), x, 143.8, z, x + T.uniform(.8, 2.4), 143.9, z + T.uniform(.3, .8))
for x, y in ((-3.4, 118), (-3.0, 104)): [g.box('head', x + q, y, .62, x + q + .3, y + .05, .80) for q in (-.8, .5)]

# ---------- 四块组织牌：照到墙上的是平均色，映在水里和玻璃里的是牌子本身 ----------
ORG = {'lgd': ('#48c8d2', 5.0, 2.2), 'pl': ('#3a5cf0', 5.0, 2.6), 'lee': ('#b8d040', 2.2, 3.4), 'gov': ('#bed0ff', .8, 1.1)}
for k, (c, pd, pg) in ORG.items():
    x, y, w, h = L['signs'][k]; h = h * 200 / 188 if k == 'gov' else h; cx = x + w / 2; d = E - 6 if k == 'gov' else (WALL - .9) * F / abs(cx - VX); u = d / F; m = bpy.data.materials.new('org_' + k); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); mix = t.nodes.new('ShaderNodeMixShader'); lp = t.nodes.new('ShaderNodeLightPath'); a = t.nodes.new('ShaderNodeEmission'); a.inputs[0].default_value = (*lin(c), 1); b = t.nodes.new('ShaderNodeEmission'); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(TEX / f'org_{k}.png')); uvn = t.nodes.new('ShaderNodeUVMap'); t.links.new(uvn.outputs[0], i.inputs[0]); ge = t.nodes.new('ShaderNodeNewGeometry'); bk = t.nodes.new('ShaderNodeMix'); bk.data_type = 'RGBA'; t.links.new(ge.outputs['Backfacing'], bk.inputs[0]); t.links.new(i.outputs[0], bk.inputs[6]); bk.inputs[7].default_value = (0, 0, 0, 1); t.links.new(bk.outputs[2], b.inputs[0]); t.links.new(lp.outputs['Is Glossy Ray'], mix.inputs[0]); t.links.new(a.outputs[0], mix.inputs[1]); t.links.new(b.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], o.inputs[0]); EM.append((a.inputs[1], pd, k)); EM.append((b.inputs[1], pg, k)); M['org_' + k] = m
    flat('org_' + k, (x - VX) * u, (x + w - VX) * u, d, EYE - (y + h - VY) * u, EYE - (y - VY) * u)

for o in g.put(M):                                                       # 圆的东西（灯、锅、罐、鸭）面上抹平，方的棱照旧
    me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(37))
for k, (V, T_) in UV.items():
    me = bpy.data.meshes.new(k); me.from_pydata(V, [], [(i, i + 1, i + 2, i + 3) for i in range(0, len(V), 4)]); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [c for q in T_ for c in q]); me.materials.append(M[k]); o = bpy.data.objects.new(k, me); S.collection.objects.link(o)
    if k.startswith('org_'): o.visible_camera = False; o.visible_shadow = False
print('面数', sum(len(o.data.polygons) for o in S.objects if o.type == 'MESH'))
w_ = bpy.data.worlds.new('w'); S.world = w_; w_.use_nodes = True; bg = w_.node_tree.nodes['Background']; bg.inputs[0].default_value = (*lin('#1a2446'), 1)
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); S.collection.objects.link(cam); S.camera = cam; cam.location = (0, 0, EYE); cam.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36 * F / W; c.shift_x = -(VX - W / 2) / W; c.shift_y = (VY - H / 2) / W; c.clip_end = 700
q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = round(W * zoom), round(H * zoom)
if CROP: q.use_border = q.use_crop_to_border = True; q.border_min_x, q.border_max_x, q.border_min_y, q.border_max_y = CROP[0], CROP[2], 1 - CROP[3], 1 - CROP[1]
y = S.cycles; y.samples = spp; y.use_denoising = True; y.max_bounces = 6; y.transparent_max_bounces = 12; y.sample_clamp_indirect = 6; y.caustics_reflective = y.caustics_refractive = False; y.use_light_tree = True; y.use_adaptive_sampling = True; y.adaptive_threshold = .015
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; y.device = 'CPU' if '--cpu' in A else 'GPU'
except Exception as e: print('用处理器', e)
S.view_settings.view_transform = 'Raw'; V = S.view_layers[0]; V.use_pass_z = True; V.use_pass_position = True
import OpenImageIO as oiio
for name in PASSES:
    for sock, power, group in EM: sock.default_value = power if group == name else 0
    bg.inputs[1].default_value = .07 if name == 'base' else 0; out = OUT / f'{which}_{name}{"_crop" if CROP else ""}'; im = q.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; q.filepath = str(out) + '.exr'; bpy.ops.render.render(write_still=True); f = oiio.ImageInput.open(str(out) + '.exr'); B = {}; k = 0
    while f.seek_subimage(k, 0):
        s_ = f.spec(); a = f.read_image(k, 0, 0, s_.nchannels, 'float'); [B.__setitem__(nm, a[..., i]) for i, nm in enumerate(s_.channelnames)]; k += 1
    f.close(); pick = lambda t_, ch: np.stack([next(v for nm, v in B.items() if t_ in nm and nm.endswith('.' + c_)) for c_ in ch], -1); ex = dict(depth=next(v for nm, v in B.items() if 'Depth' in nm).astype(np.float32), pos_z=next(v for nm, v in B.items() if 'Position' in nm and nm.endswith('.Z')).astype(np.float16)) if name == 'base' else {}
    np.savez(str(out) + '.npz', rgb=pick('Combined', 'RGB').astype(np.float16), **ex); pathlib.Path(str(out) + '.exr').unlink(); print('出图', name, B[next(iter(B))].shape)
