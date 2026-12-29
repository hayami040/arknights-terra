"""米纳特哈玛仪的大厅：倒悬的巨大晶体、两排石柱、镜子一样的地面，现在的十三个人各是一块六角水晶，千年前的三位在晶体里。
依据：AS-9 END“一颗庞大的晶体倒悬在建筑穹顶上，随着它闪烁的光芒，厅堂中浮现出许多如同水中倒影般的人像”；AS-9 BEG“光线在如镜面般光滑的墙体与支柱间游走”。
对照：Avg_bg_53_g13_invertedpyramid（大厅、晶体、柱子、地砖）、Avg_bg_53_g6_museum_core（光束、石料）、宣传片 0:38 到 0:42（六角水晶、玻璃座、蓝光）。只对照，不取像素。
用法：art/orgs/menat/hall/hall.sh 输出名 day|night [--view wide|tall] [--zoom 倍数] [--spp 采样] [--lit 名,名|all] [--empty 没有人只有石墩] [--air 只拍光柱] [--mask 地面] [--zones 哪里是窗、火、晶体]
      走到水晶跟前那一屏：--booth 名字|空，[--page 纸底在第几行] [--only paper|rod 只拍它的形状]     产物 out/orgs/menat/hall/<输出名>.npy"""
import math, os, pathlib, sys, time
import bpy, numpy as np
T0 = time.time(); HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; A = sys.argv[sys.argv.index('--') + 1:]; opt = lambda k, d='': A[A.index(k) + 1] if k in A else d
NAME, MODE = A[0], A[1]; ZOOM, SPP = float(opt('--zoom', '.6')), int(opt('--spp', '48')); LIT = [s for s in opt('--lit').split(',') if s]; CROP = [float(v) for v in opt('--crop').split(',')] if opt('--crop') else None; NO = opt('--no').split(','); NIGHT = MODE == 'night'; EMPTY = '--empty' in A; BOOTH = opt('--booth'); ONLY = opt('--only')
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, str(HERE))
from kit import *
from kit import S, col
import plan
P = plan.VIEWS[opt('--view', 'wide')]; P.F, P.EYE = plan.F, plan.EYE
if LIT == ['all']: LIT = plan.PEOPLE_ORDER
if BOOTH: LIT = [BOOTH]
OUT = ROOT / 'out/orgs/menat/hall'; FACE = ROOT / 'references/people/avatar'; R = np.random.default_rng(5); pi = math.pi
depth = lambda sy: P.F * P.EYE / (sy - P.Y0)                          # 画面第几行的地面离镜头多远
at = lambda sx, sy, d: Vector(((sx - P.mid) * d / P.F, d, P.EYE - (sy - P.Y0) * d / P.F))

# ---------- 料子 ----------
def slab_floor():
    """地面：斜铺的方砖，褐的亮、灰的哑，磨得像镜子；砖缝、细划痕，低处薄薄一层水"""
    n = N('floor'); s = 1.9; a, b = (n.x + n.y) / s, (n.x - n.y) / s; i, j = a.floor, b.floor; own = n.white(i + .3, j + .7); odd = ((i * .5).frac * 2.) * ((j * .5).frac * 2.); ea, eb = ((a.frac - .5).abs) * s, ((b.frac - .5).abs) * s; seam = (s * .5 - ea).step(.014, .004).most((s * .5 - eb).step(.014, .004))
    vein = n.noise(n.vec(n.x * .9 + own * 30., n.y * .9, own * 7.), 7, .62, .5); fine = n.noise(n.vec(n.x * 22., n.y * 22., 2.), 5, .72); big = n.noise(n.vec(n.x * .16, n.y * .12, 4.), 4, .55); wet = (big + fine * .05).step(.47, .60)
    grey = n.ramp(vein * .7 + own * .34, (.2, '#2b2a28'), (.5, '#4a4843'), (.8, '#6f6b62')); brown = n.ramp(vein * .7 + own * .34, (.2, '#2a1a10'), (.5, '#4b301e'), (.8, '#71492c')); c = n.mix(odd, grey, brown); c = n.shade(c, 1. - seam * .8); c = n.shade(c, 1. - wet * .35)
    scratch = n.noise(n.vec((n.x + n.y * .4) * 60., (n.y - n.x * .4) * 1.4, 7.), 3, .6); rough = (1. - wet) * (.10 + fine * .10 + scratch * .07 + (1. - odd) * .05) + wet * .015 + seam * .25; ripple = n.noise(n.vec(n.x * 1.4, n.y * .9, 9.), 3, .5)
    n.done(c, rough, h=(fine * .4 + own * 1.1 - seam * 5.) * (1. - wet * .95) + ripple * wet * .9, deep=.0022, edge=0, spec=.75)
def marble(name):
    """黑底金筋的大理石，抛得很亮：石墩和台子"""
    n = N(name); o = n.rand * 40.; p = lambda k: n.vec(n.x * k + o, n.y * k, n.z * k); w = n.noise(p(1.3), 6, .62, .9); v1 = (w - .5).abs.step(.0075, .0) * n.noise(p(.8), 3).step(.44, .60); w2 = n.noise(p(3.6), 5, .6, .7); v2 = (w2 - .52).abs.step(.006, .0) * n.noise(p(1.1), 3).step(.48, .62); q = n.noise(p(2.4), 5, .6); dust = n.noise(p(7.), 5, .7)
    c = n.ramp(q, (.25, '#0c0b0e'), (.55, '#17161b'), (.85, '#2a2830')); c = n.mix(v1 * .70, c, '#9c7f4e'); c = n.mix(v2 * .5, c, '#d9d2c2'); n.done(c, .13 + dust * .12, h=dust, deep=.0004, edge=.014, spec=.6, coat=.8, glaze=.05 + dust.step(.45, .8) * .10)
def stone(name, *t, rough=.42, scale=1., cut=.0, shine=0., spec=.5):
    """石料：颗粒、层理、一点点水渍；cut 大于 0 是凿出来的平行细纹（g13 墙上那种）"""
    n = N(name); p = lambda k, o=0.: n.vec(n.x * k * scale + o, n.y * k * scale, n.z * k * scale); q = n.noise(p(.7), 7, .66, .4); bed = n.noise(n.vec(n.x * .25 * scale, n.y * .25 * scale, n.z * 3.4 * scale), 5, .6); fine = n.noise(p(24.), 5, .74); drip = n.noise(n.vec(n.x * 2.6, n.y * 2.6, n.z * .16), 4, .6)
    c = n.shade(n.ramp(q * .55 + bed * .32 + n.rand * .16, *t), fine * .45 + drip * .35 + .62); h = fine + q * 2.
    if cut: h = h + (((n.x * .5 + n.z * 1.3 + q * .35) * cut).frac - .5).abs * 3.
    n.done(c, rough - q * .14 + fine * .10, h=h, deep=.006 if not cut else .016, edge=.02, spec=spec, coat=shine, glaze=.12 + fine * .12)
slab_floor(); stone('pale', (.22, '#6d6558'), (.5, '#a0957f'), (.8, '#cfc4ab')); stone('wall', (.22, '#4a4439'), (.5, '#746a58'), (.8, '#9f9379'), cut=2.6, rough=.34, shine=.25); stone('ceil', (.22, '#28251f'), (.5, '#443e33'), (.8, '#645b4a'), rough=.5)
stone('dark', (.22, '#141416'), (.5, '#26262a'), (.8, '#46454a'), rough=.26, shine=.45, scale=2.); marble('block'); stone('sun', (.22, '#5a3317'), (.5, '#8d5527'), (.8, '#b87a3c'), rough=.42, shine=.1)
stone('curb', (.22, '#575247'), (.5, '#827a69'), (.8, '#aba18a'), rough=.24, shine=.5); stone('groove', (.22, '#1f1c18'), (.5, '#37322a'), (.8, '#554d40'), rough=.30, shine=.35, cut=9.)
plain('brass', '#a8843f', .30, 1., vary=.5); plain('soot', '#0b0b0d', .7)
def emit(name, colour, power, only=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o, e = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb(colour); e.inputs[1].default_value = power; t.links.new(e.outputs[0], o.inputs[0]); M[name] = m; IDX[name] = len(IDX) + 1; return m
def skylight(name, power):
    """穹顶的天光：一格格的玻璃，每格亮度不同，靠边带青；水晶里亮的切面照的就是它"""
    n = N(name); a, b = n.x / 2.4, n.y / 2.4; own = n.white(a.floor, b.floor); bar = ((a.frac - .5).abs.step(.44, .47)).most((b.frac - .5).abs.step(.44, .47)); q = n.noise(n.vec(n.x * .22, n.y * .22, 3.), 4, .6); c = n.ramp(q * .7 + own * .4, (.25, '#06352f'), (.48, '#1f7f6e'), (.66, '#7fd8c2'), (.84, '#f2fffb')); e = n.new('ShaderNodeEmission'); n.link(c, e.inputs[0]); n.put((1. - bar * .85) * power, e.inputs[1]); n.link(e.outputs[0], n.t.nodes['Material Output'].inputs['Surface']); M[name] = n.m; IDX[name] = len(IDX) + 1
def water(name, power):
    """高处那一带青色的玻璃：外面是河水，光一片片晃，靠水晶的地方亮"""
    n = N(name); p = lambda k: n.vec((n.x + n.y) * k, n.z * k * 1.6, (n.x - n.y) * k); a = n.cells(p(.75), 'Distance', 'DISTANCE_TO_EDGE'); q = n.noise(p(.35), 4, .6, .8); w = (1. - a.step(.0, .22)) * q.step(.35, .7); near = (n.y - 26.).abs.step(34., 0.) * .8 + .35; g = (n.z - 8.6).step(-.4, 2.8)
    c = n.ramp(q * .55 + w * .45 + g * .18, (.18, '#0f4a48'), (.45, '#2f8a80'), (.72, '#7fd0bf'), (.95, '#e2fff4')); t = n.t; e = n.new('ShaderNodeEmission'); n.link(c, e.inputs[0]); n.put(near * power, e.inputs[1]); n.link(e.outputs[0], t.nodes['Material Output'].inputs['Surface']); M[name] = n.m; IDX[name] = len(IDX) + 1
def glass(name, tint, ior=1.5, split=.03, rough=0., thick=None, inner=0., rib=0.):
    """玻璃：三种颜色各折一点点，边上带彩虹；影子当成透明的，光能照过去。thick 是光走多少米吃掉一半颜色"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); new, link = t.nodes.new, t.links.new; o = new('ShaderNodeOutputMaterial'); last = None; c = lin(tint) if isinstance(tint, str) else tint
    for i in range(3):
        g = new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value = tuple((1. if j == i else 0.) for j in range(3)) + (1,) if thick else tuple((c[j] if j == i else 0.) for j in range(3)) + (1,); g.inputs['IOR'].default_value = ior + split * (i - 1); g.inputs['Roughness'].default_value = rough
        if last: a = new('ShaderNodeAddShader'); link(last, a.inputs[0]); link(g.outputs[0], a.inputs[1]); last = a.outputs[0]
        else: last = g.outputs[0]
    lp, tr, mx = new('ShaderNodeLightPath'), new('ShaderNodeBsdfTransparent'), new('ShaderNodeMixShader'); tr.inputs[0].default_value = (*[.5 + .5 * v for v in c], 1); link(lp.outputs['Is Shadow Ray'], mx.inputs[0]); link(last, mx.inputs[1]); link(tr.outputs[0], mx.inputs[2]); link(mx.outputs[0], o.inputs['Surface'])
    if thick:
        v = new('ShaderNodeVolumeAbsorption'); v.inputs['Color'].default_value = (*c, 1); v.inputs['Density'].default_value = 1 / thick; e = new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin('#2fc9a8'), 1); e.inputs[1].default_value = inner; a = new('ShaderNodeAddShader'); link(v.outputs[0], a.inputs[0]); link(e.outputs[0], a.inputs[1]); link(a.outputs[0], o.inputs['Volume'])
    M[name] = m; IDX[name] = len(IDX) + 1; return m
glass('gem', '#5fd3ba', 1.52, .035, thick=9., inner=.0035 if NIGHT else .0045); glass('gem2', '#9ff0dc', 1.40, .05); glass('clear', '#f3effb', 1.47, .022); glass('violet', '#c9a6e6', 1.50, .03)

# ---------- 大厅 ----------
def mesh(m, name, scale, loc, turn=0., flat=False, ratio=None):
    d = np.load(OUT / f'shape_{name}.npz'); me = bpy.data.meshes.new(name); v, f = d['v'], d['f']; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', [not flat] * len(me.polygons)); me.materials.append(M[m])
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.scale = (scale,) * 3; o.location = loc; o.rotation_euler.z = turn; o.pass_index = IDX[m]
    if ratio: k = o.modifiers.new('d', 'DECIMATE'); k.ratio = ratio
    return o
HALF, BACK, TOP = 17.5, 60., 15.5
box('floor', -60, 60, -4, BACK + 2, -.4, 0)
both = lambda f: [f(s) for s in (-1, 1)]
sb = lambda m, s, x0, x1, *r, **k: box(m, *sorted((s * x0, s * x1)), *r, **k)
def side(s):
    sb('wall', s, HALF, HALF + 1.5, 10, BACK, 0, 8.6); sb('wall', s, HALF, HALF + 1.5, 10, BACK, 11.2, TOP); sb('teal', s, HALF + .55, HALF + .60, 10, BACK, 8.6, 11.2); sb('pale', s, HALF - .25, HALF, 10, BACK, 8.35, 8.6, bev=.03); sb('pale', s, HALF - .25, HALF, 10, BACK, 11.2, 11.45, bev=.03)
    sb('dark', s, HALF - 5.4, HALF, 14, BACK - 2, 0, .42, bev=.04); sb('dark', s, HALF - 5.0, HALF, 14, BACK - 2, .42, .72, bev=.04)
    for i in range(-5, 9):                                                # 一排瓶形石柱
        y = 31.5 + i * 3.35; x = s * (HALF - 3.1); turned('dark', (x, y, .72), [(0, 0), (.62, 0), (.62, .28), (.30, .34), (.20, .62), (.25, 1.05), (.52, 1.75), (.70, 2.25), (.66, 2.62), (.44, 3.05), (.36, 3.5), (.40, 5.2), (.50, 7.3), (.50, 7.42), (.44, 7.5), (0, 7.5)], 40)
        turned('brass', (s * (HALF - 5.2), y + 1.6, .72), [(0, 0), (.10, 0), (.07, .05), (.03, .12), (.03, .55), (.13, .66), (.15, .72), (.0, .70)], 20); turned('flame', (s * (HALF - 5.2), y + 1.6, 1.42), [(.0, 0), (.055, .04), (.06, .09), (.03, .20), (.0, .30)], 14)
water('teal', .22 if NIGHT else 1.0); emit('flame', '#ffb35c', 26 if NIGHT else 16); emit('door', '#fff1d8', .12 if NIGHT else 9.); skylight('sky', (.55 if NIGHT else 1.75) * (1. if P.W > 1000 else .55))
both(side)
both(lambda s: [sb('dark', s, HALF - .02, HALF + .2, 12 + i * 3.35, 12.16 + i * 3.35, 8.6, 11.2) for i in range(15)]); [box('dark', x - .08, x + .08, BACK - .1, BACK + .2, 8.6, 11.2) for x in np.arange(-15.4, 15.5, 3.08)]
box('wall', -HALF - 1, HALF + 1, BACK, BACK + 1, 0, 8.6); box('wall', -HALF - 1, HALF + 1, BACK, BACK + 1, 11.2, TOP); box('teal', -HALF, HALF, BACK + .5, BACK + .55, 8.6, 11.2); box('pale', -HALF, HALF, BACK - .25, BACK, 8.35, 8.6, .03)
arc = [(12.4 * math.cos(pi * i / 72), 12.4 * math.sin(pi * i / 72)) for i in range(73)]; o = prism('sun', arc, -.16, 0, .03); o.matrix_world = Matrix.Translation((0, BACK - .02, 0)) @ Matrix.Rotation(pi / 2, 4, 'X')                                     # 墙上那轮半圆的赭色太阳
box('door', -1.6, 1.6, BACK - .20, BACK - .18, 0, 3.8); both(lambda s: sb('pale', s, 1.6, 2.6, BACK - 1.2, BACK, 0, 4.6, bev=.05)); box('pale', -2.9, 2.9, BACK - 1.4, BACK, 4.6, 5.3, .05)
both(lambda s: (mesh('pale', 'robed', 8.6, (s * 9.6, BACK - 6.2, .6), s * -.12, ratio=.10, flat=True), sb('dark', s, 7.8, 11.4, BACK - 8.2, BACK - 4, 0, .62, bev=.05)))
both(lambda s: (mesh('dark', 'cat', 3.3, (s * 7.25, 34.5, 1.5), s * -.35, ratio=.12, flat=True), sb('pale', s, 6.2, 8.3, 33.3, 36.4, 0, 1.2, bev=.05), sb('pale', s, 6.0, 8.5, 33.1, 36.6, 1.2, 1.5, bev=.05)))
def petals(s):                                                         # 地上水滴形的白石，嵌在刻了细沟的黑石带里（g13 左下）
    x0, x1 = 4.4, 11.6; sb('groove', s, x0, x1, 8, 52, 0, .012); sb('curb', s, x0 - .34, x0, 8, 52, 0, .09, bev=.02); sb('curb', s, x1, x1 + .16, 8, 52, 0, .05, bev=.02)
    for i in range(14):
        y = 10.4 + i * 3.1; L_, w = 6.3, .86; pts = []
        for k in range(48): t = 2 * pi * k / 48; u = .5 - .5 * math.cos(t); pts.append((s * (x0 + .35 + L_ * u), y + math.copysign(1, math.sin(t)) * w * math.sqrt(max(0, u)) * (1 - u) ** .92 * 1.75))
        prism('curb', pts, .010, .030)
both(petals)
for i in range(6): r = 7.0 + i * 1.05; z = 12.6 + i * .46; [box('ceil', -HALF - 1, HALF + 1, a, b, z, z + .46, .02) for a, b in ((4, 26 - r), (26 + r, BACK + 1))]; both(lambda s: sb('ceil', s, r, HALF + 1, 26 - r, 26 + r, z, z + .46, bev=.02))
box('sky', -14, 14, 12, 40, 16.2, 16.25)

# ---------- 倒悬的水晶 ----------
if '晶体' not in NO:
    tx, ty, td = P.tip; tip = at(tx, ty, td); H_ = 13.4 - tip.z; w = H_ * .70; turn = math.radians(17)
    def pyr(m, tip_, h, w_, top=None, cap=0.):
        q = [Vector((a * w_, b * w_, h)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Rz = Matrix.Rotation(turn, 3, 'Z'); v = [tip_] + [tip_ + Rz @ p_ for p_ in q]; return add(m, v, [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (1, 2, 3, 4)], 0)
    pyr('gem', tip, H_, w)
    for k, z in ((.30, .34), (.52, .52), (.76, .70)): pyr('gem2', tip + Vector((0, 0, H_ * z * .52)), H_ * k * .86, w * k * .60)               # 里头一层套一层的切面

# ---------- 六角水晶 ----------
HX = lambda r, y=0.: [Vector((r * math.sin(pi * k / 3), y, r * math.cos(pi * k / 3))) for k in range(6)]
def slabhex(m, c, r, front, back, y0, y1, ym):
    """六棱柱：正面小一圈，斜切一道宽边，再往后是直的"""
    v = [c + p_ for p_ in HX(r * front, y0) + HX(r, ym) + HX(r, y1) + HX(r * back, y1 + (ym - y0))]; f = [tuple(range(6)), tuple(range(23, 17, -1))] + [(a * 6 + (k + 1) % 6, a * 6 + k, a * 6 + 6 + k, a * 6 + 6 + (k + 1) % 6) for a in range(3) for k in range(6)]; return add(m, v, f, r * .012, seg=2)
def ring(m, c, r0, r1, y): v = [c + p_ for p_ in HX(r0, y) + HX(r1, y)]; return add(m, v, [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)])
def portrait(name, bright):
    m = bpy.data.materials.new('face_' + name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o, e, i = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(FACE / f'头像_{name}.png')); i.interpolation = 'Cubic'
    k = t.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[6].default_value = rgb('#3b2a52'); t.links.new(i.outputs['Alpha'], k.inputs[0]); t.links.new(i.outputs['Color'], k.inputs[7]); t.links.new(k.outputs[2], e.inputs[0]); e.inputs[1].default_value = bright; t.links.new(e.outputs[0], o.inputs[0]); M['face_' + name] = m; IDX['face_' + name] = 200; return m
def veil(name, colour, amount):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o, e, tr, mx = (t.nodes.new('ShaderNode' + k_) for k_ in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'MixShader')); e.inputs[0].default_value = rgb(colour); mx.inputs[0].default_value = amount; t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); M[name] = m; IDX[name] = len(IDX) + 1
def ink(name, colour, power, grain=.006):
    """激光内雕：一层细细的白点，转过去的边上点子密"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); nw, lk = t.nodes.new, t.links.new; o, e, tr, mx, lw, nz, mr, g, vm = (nw('ShaderNode' + k_) for k_ in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'MixShader', 'LayerWeight', 'TexWhiteNoise', 'Math', 'NewGeometry', 'VectorMath')); vm.operation = 'SNAP'; vm.inputs[1].default_value = (grain,) * 3; lk(g.outputs['Position'], vm.inputs[0]); lk(vm.outputs[0], nz.inputs['Vector']); lw.inputs[0].default_value = .45; a_ = nw('ShaderNodeMath'); a_.operation = 'MULTIPLY_ADD'; lk(lw.outputs['Facing'], a_.inputs[0]); a_.inputs[1].default_value = .95; a_.inputs[2].default_value = .27; mr.operation = 'LESS_THAN'; lk(nz.outputs['Value'], mr.inputs[0]); lk(a_.outputs[0], mr.inputs[1]); lk(mr.outputs[0], mx.inputs[0]); lk(tr.outputs[0], mx.inputs[1]); lk(e.outputs[0], mx.inputs[2]); lk(mx.outputs[0], o.inputs[0]); e.inputs[0].default_value = rgb(colour); e.inputs[1].default_value = power; M[name] = m; IDX[name] = len(IDX) + 1
def glow(name, a_, b_, power, k_=3.1):
    """水晶背后透出来的紫：上亮下暗，中间浑一点"""
    n = N(name); q = n.noise(n.vec(n.x * k_, n.y * k_, n.z * k_), 2, .5); e = n.new('ShaderNodeEmission'); n.link(n.ramp(q, (.36, a_), (.64, b_)), e.inputs[0]); e.inputs[1].default_value = power; n.link(e.outputs[0], n.t.nodes['Material Output'].inputs['Surface']); M[name] = n.m; IDX[name] = len(IDX) + 1
glow('glow', '#5b2f78', '#f0dcff', .012 if NIGHT else 1.15); glow('glow_on', '#5a34b4', '#efe2ff', 2.0); glow('glow_file', '#5a34b0', '#e9dcff', 1.35, 9.); glow('foot_file', '#3a2a78', '#a493e8', .7); emit('line_file', '#f1ecff', 1.5); glow('oglow_file', '#0d5a4c', '#b9ffe9', 1.15, 9.); glow('ofoot_file', '#0f4a40', '#7fe0c8', .6); emit('oline_file', '#d6fff4', 1.5); emit('ofilm', '#0b3b34', .8); ink('oink_file', '#d9fff5', 1.6, .0022); ink('ink_file', '#efeaff', 1.5, .0022); glow('foot', '#2a1c3c', '#b9a3d6', .01 if NIGHT else .55); glow('foot_on', '#3a2a78', '#b7a6f6', 1.2); glass('facet', '#efe0fb', 1.62, .05)
emit('line', '#f4eefc', .05 if NIGHT else .95); emit('line_on', '#f1ecff', 3.2); emit('film', '#4a3566', .02 if NIGHT else .30); emit('film_on', '#5b3f8a', .55); ink('ink', '#f2ecff', .06 if NIGHT else 1.25); ink('ink_on', '#e9e6ff', 2.6); ink('inkb', '#f2ecff', .06 if NIGHT else 1.45, .0070); ink('inkb_on', '#e9e6ff', 2.8, .0070); ink('old', '#c9fff0', .30 if NIGHT else 1.25); ink('old_on', '#d6fff4', 3.4); veil('oldfilm', '#04241f', .62); emit('oldline', '#a8f3e0', .17 if NIGHT else .9); emit('oldline_on', '#c6fff0', 3.2)
def cut(c, r, y0, ym, front):
    """正面那圈斜边切成一个个三角小面，深浅不同，转一点角度就换亮暗"""
    v = []; f = []
    for k in range(6):
        a, b = 2 * pi * k / 6, 2 * pi * (k + 1) / 6; P_ = lambda t, rr_, y_: c + Vector((rr_ * math.sin(t), y_, rr_ * math.cos(t))); m_ = (a + b) / 2; flat = math.cos(pi / 6); i0 = len(v)
        v += [P_(a, r * front, y0), P_(b, r * front, y0), P_(a, r, ym), P_(b, r, ym), P_(m_, r * flat, ym + r * .02), P_(a * .72 + b * .28, r * (front * .52 + .48) * .94, (y0 + ym) / 2 - r * .035), P_(a * .28 + b * .72, r * (front * .52 + .48) * .94, (y0 + ym) / 2 - r * .035), P_(m_, r * front * flat, y0)]
        f += [(i0, i0 + 2, i0 + 5), (i0 + 2, i0 + 4, i0 + 5), (i0 + 4, i0 + 6, i0 + 5), (i0 + 4, i0 + 3, i0 + 6), (i0 + 3, i0 + 1, i0 + 6), (i0 + 1, i0 + 7, i0 + 6), (i0 + 7, i0 + 5, i0 + 6), (i0 + 7, i0, i0 + 5)]
    return add('facet', v, f)
def crystal(name, cx, cy, r, ground):
    OLD = set(col.objects); on = not NIGHT or name in LIT; feet = P.floor[ground]; rise = P.dais[ground][2] if ground in P.dais else 0; d = depth(feet + rise) ; k = d / P.F; c = at(cx, cy, d); rr = r * k; base = P.EYE - (feet - P.Y0) * k; tag = '_on' if NIGHT and on else ''; face = os.path.exists(FACE / f'头像_{name}.png'); y = lambda v_: Vector((0, v_ * rr, 0))
    if EMPTY: top = c.z - rr * 1.10; half_w = max(rr * .98, (len(name) * P.size[1] / 2 + (12 if P.W > 1000 else 5)) * k); box('block', c.x - half_w, c.x + half_w, c.y - rr * .62, c.y + rr * .62, base, top, .02); return (c, rr)
    slabhex('clear', c, rr * .995, .86, .90, -.17 * rr, .24 * rr, -.06 * rr); cut(c, rr, -.20 * rr, -.05 * rr, .83)
    v = [c + p_ for p_ in HX(rr * .955, .17 * rr) + HX(rr * .955, .0)]; add('glow' + tag, v, [tuple(range(6))] + [(j_, (j_ + 1) % 6, 6 + (j_ + 1) % 6, 6 + j_) for j_ in range(6)]); ring('glow' + tag, c + y(-.040), .985 * rr, .80 * rr, 0); ring('line' + tag, c + y(-.2065), .825 * rr, .79 * rr, 0); inner = .785 * rr
    v = [c + y(-.2050) + p_ for p_ in HX(inner)]; uv = [((p_ - c).x / (2 * inner) + .5, (p_ - c).z / (2 * inner) + .5) for p_ in v]
    if face: portrait(name, 1. if on else .03); add('face_' + name, v, [tuple(range(6))], uv=uv)
    else: add('film' + tag, [p_ + y(.05) for p_ in v], [tuple(range(6))]); engrave(name, c + y(-.215), inner, ('inkb' if ground in ('historian', 'museum') else 'ink') + tag)
    zt = c.z - rr * .70; wb = rr * .60
    for w_, dp, z0, z1 in ((1., .34, .24, 0.), (1.20, .46, .40, .24)): box('clear', c.x - wb * w_, c.x + wb * w_, c.y - rr * dp, c.y + rr * dp, zt - rr * z0, zt - rr * z1 + .001, rr * .035)
    box('foot' + tag, c.x - wb * .98, c.x + wb * .98, c.y + rr * .24, c.y + rr * .25, zt - rr * .36, zt - rr * .06)
    [setattr(o_, 'visible_glossy', False) for o_ in col.objects if ground in ('historian', 'museum') and o_ not in OLD]; top = zt - rr * .40; half_w = max(rr * .98, (len(name) * P.size[1] / 2 + (12 if P.W > 1000 else 5)) * k); dd = rr * .62; box('block', c.x - half_w, c.x + half_w, c.y - dd, c.y + dd, base, top, .02); return (c, rr)
# ---------- 内雕：没有头像的人，各是一件原文里有的东西 ----------
def engrave(name, c, r, m, deep=None):
    """在半径 r 的六角里刻一件东西；c 是中心，东西往里压扁，免得顶出玻璃"""
    before = set(col.objects); T = {'塞尼德': scrolls, '佩佩的父亲': letter, '祖拜尔的姐姐': diadem, '阿雅吉': radio, '阿雅妮': hook, '米奥': lambda m_: form(m_, 'cat', 1.30, 38), '沃奥': lambda m_: form(m_, 'jackal', .98, 0), '缇缇的父亲': book, '贝赫努': lyre, '路加萨尔古斯': crown, '祖拜尔': gemstone}[name]; T(m); new = [o for o in col.objects if o not in before]; bpy.context.view_layer.update()
    X = Matrix.Translation(c) @ Matrix.Diagonal((r, r * .16, r, 1))
    for o in new: o.matrix_world = X @ o.matrix_world; o.visible_shadow = False
def form(m, n, s, turn): o = mesh(m, n, s, (0, 0, -s * .5), math.radians(turn))
def line(m, p, w=.02, loop=False): return tube(m, p, w, 8, loop)
def arcs(cx, cz, r, a, b, n=24, y=0., rz=None): return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), y, cz + (rz or r) * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def scrolls(m):
    for x, z, t, l in ((-.02, -.36, 0, .96), (.0, -.06, 8, .90), (.02, .25, -10, .82)):
        a = math.radians(t); u = Vector((math.cos(a), 0, math.sin(a))); q = Vector((x, 0, z)); rod(m, q - u * l / 2, q + u * l / 2, .135, 28)
        for e in (-1, 1): rod(m, q + u * e * l / 2, q + u * e * (l / 2 + .10), .035, 14); rod(m, q + u * e * (l / 2 + .09), q + u * e * (l / 2 + .13), .065, 16)
        rod(m, q - u * .05, q + u * .05, .150, 28)
def letter(m):
    line(m, [(-.56, 0, -.34), (.56, 0, -.34), (.56, 0, .38), (-.56, 0, .38)], .032, True); line(m, [(-.56, 0, .38), (0, 0, -.06), (.56, 0, .38)], .026); line(m, [(-.56, 0, -.34), (-.14, 0, .05)], .012); line(m, [(.56, 0, -.34), (.14, 0, .05)], .012); turned(m, (0, 0, 0), [(0, 0), (.17, 0), (.19, .05), (.15, .09), (.12, .09), (.11, .06), (0, .06)], 36).matrix_world = Matrix.Translation((0, -.05, -.06)) @ Matrix.Rotation(pi / 2, 4, 'X')
def diadem(m):
    line(m, arcs(0, .46, .74, 200, 340, 40, rz=.60), .036); line(m, arcs(0, .35, .72, 203, 337, 40, rz=.60), .018); gemcut(m, (0, 0, -.26), .20, .34)
    for i in (-3, -2, -1, 1, 2, 3): a = math.radians(270 + i * 19); x, z = .74 * math.cos(a), .46 + .60 * math.sin(a); gemcut(m, (x, 0, z - .11), .075, .13)
    for q in (-1, 1): line(m, [(q * .13, 0, .08), (q * .20, 0, .34), (q * .06, 0, .52)], .026); line(m, [(q * .03, 0, .08), (0, 0, .60)], .018)
def gemcut(m, p, w, h): v = [(p[0] - w, p[1], p[2]), (p[0], p[1] - w, p[2]), (p[0] + w, p[1], p[2]), (p[0], p[1] + w, p[2]), (p[0], p[1], p[2] + h * .6), (p[0], p[1], p[2] - h)]; return add(m, v, [(a, (a + 1) % 4, 4) for a in range(4)] + [((a + 1) % 4, a, 5) for a in range(4)])
def gemstone(m):
    s_ = .62; v = [(0, 0, -.66)] + [(s_ * math.sin(t), s_ * math.cos(t), .34) for t in np.radians([20, 110, 200, 290])]
    for i in range(1, 5): line(m, [v[0], v[i]], .018); line(m, [v[i], v[i % 4 + 1]], .018)
    w_ = [tuple(np.array(v[0]) * (1 - k) + np.array(p_) * k) for k in (.45, .72) for p_ in v[1:]]
    for i in range(2): line(m, w_[i * 4:i * 4 + 4], .009, True)
    add(m, [(x * .5, y_, z * .5 + .02) for x, y_, z in v], [(0, i % 4 + 1, i) for i in range(1, 5)] + [(1, 2, 3, 4)])
def radio(m):
    box(m, -.25, .25, -.1, .1, -.56, .28, .06); rod(m, (.16, 0, .28), (.16, 0, .72), .028, 12); rod(m, (.16, 0, .70), (.16, 0, .77), .045, 12); rod(m, (-.10, 0, .28), (-.10, 0, .37), .06, 18)
    for i in range(5): line(m, [(-.15, -.14, -.42 + i * .07), (.15, -.14, -.42 + i * .07)], .012)
    line(m, [(-.16, -.14, .02), (.16, -.14, .02), (.16, -.14, .18), (-.16, -.14, .18)], .012, True)
def hook(m):
    line(m, [(.06, 0, .74), (-.03, 0, .52), (.05, 0, .30), (0, 0, .12)], .020); line(m, arcs(0, .14, .06, 0, 360, 24), .022, True); rod(m, (0, 0, .08), (0, 0, -.26), .036, 14)
    for q in (-1, 0, 1): e = [(q * .30 + (q or .0) * .30 * math.cos(t) * 1 + (0 if q else .0), (-.22 * (1 - math.cos(t)) if not q else 0), -.24 - .32 * math.sin(t)) for t in np.linspace(pi, .1, 16)] if q else None; e and line(m, [(q * .30 - q * .30 * math.cos(t), 0, -.24 - .30 * math.sin(t)) for t in np.linspace(0, pi * .92, 18)], .030)
    for q in (-1, 1): gemcut(m, (q * .60, 0, -.26), .06, .06)
def book(m):
    for q in (-1, 1):
        P_ = lambda u, z: (q * u * .62, 0, z + .13 * math.sin(u * pi * .9) - .05 * u); line(m, [P_(0, -.42), *[P_(i / 12, -.42) for i in range(13)], *[P_(1 - i / 12, .34) for i in range(13)]], .020, True)
        for j in range(5): line(m, [P_(.16 + .7 * i / 10, .22 - j * .12) for i in range(11 if j < 4 else 7)], .010)
        line(m, [(q * u * .66, 0, -.48 + .13 * math.sin(u * pi * .9) - .05 * u) for u in np.linspace(0, 1, 13)], .014)
    line(m, [(0, 0, -.50), (0, 0, .36)], .024)
def lyre(m):
    for q in (-1, 1): line(m, [(q * .20, 0, -.30), (q * .44, 0, -.10), (q * .50, 0, .16), (q * .36, 0, .40), (q * .38, 0, .60)], .042); gemcut(m, (q * .38, 0, .62), .07, .10)
    rod(m, (-.46, 0, .46), (.46, 0, .46), .034, 14); turned(m, (0, 0, 0), [(0, -.10), (.26, -.10), (.32, 0), (.26, .10), (0, .10)], 40).matrix_world = Matrix.Translation((0, 0, -.40)) @ Matrix.Rotation(pi / 2, 4, 'X') @ Matrix.Diagonal((1, .72, 1, 1))
    for i in range(5): x = (i - 2) * .085; line(m, [(x * .8, -.1, -.46), (x, 0, .46)], .008)
def crown(m):
    for z, w in ((-.30, .026), (.02, .020)): line(m, arcs(0, z, .56, 0, 360, 56, rz=.10), w, True)
    for i in range(18): t = 2 * pi * i / 18; x, y_ = .56 * math.cos(t), -math.sin(t); z = .10 * math.sin(t); e = 2 * pi * (i + .5) / 18; line(m, [(x, 0, .02 + z), (.60 * math.cos(e), 0, .30 + .10 * math.sin(e)), (.56 * math.cos(t + pi / 9), 0, .02 + .10 * math.sin(t + pi / 9))], .012)
    for q in (-1, 1): line(m, [(q * .16, 0, .24), (q * .27, 0, .72), (q * .42, 0, .22)], .022)
    for i in range(7): gemcut(m, (.54 * math.cos(math.radians(200 + i * 23.3)), -.1, -.16 + .10 * math.sin(math.radians(200 + i * 23.3))), .045, .07)
SPOT = {}
if '人' not in NO:
    for name, (cx, cy, r, ground) in P.people.items(): SPOT[name] = crystal(name, cx, cy, r, ground)
if '晶体' not in NO and not EMPTY:
    for name, (cx, cy, r) in P.past.items():
        d = td - w * (at(cx, cy, td).z - tip.z) / H_ - 1.1; k = d / P.F; c_ = at(cx, cy, d); rr = r * k; tag = '_on' if NIGHT and name in LIT else ''; OLD = set(col.objects); add('oldfilm', [c_ + p_ + Vector((0, .3 * rr, 0)) for p_ in HX(rr * .955)], [tuple(range(6))]); ring('oldline' + tag, c_, rr, rr * .955, 0); ring('oldline' + tag, c_, rr * .87, rr * .853, 0); engrave(name, c_, rr * .82, 'old' + tag); [setattr(o_, k_, False) for o_ in col.objects if o_ not in OLD for k_ in ('visible_shadow', 'visible_glossy', 'visible_transmission', 'visible_diffuse')]
for g_, (x0, x1, h) in P.dais.items():
    y = P.floor[g_]; d = depth(y + h); k = d / P.F; z = h * k; box('block', (x0 - P.mid) * k, (x1 - P.mid) * k, d - 1.0, d + 1.5, 0, z, .025); box('block', (x0 - P.mid) * k - .16, (x1 - P.mid) * k + .16, d - 1.0, d + 1.7, 0, z * .10, .01)

# ---------- 档案：水晶跟前，旁边铜架上挂着导览页 ----------
PAGE = [float(opt('--page') or P.file.most)] if BOOTH else None                                            # --page 纸底在第几行
if PAGE:
    G = {**vars(P.file)}; gd = G['d']; gk = gd / P.F; off = Vector((G['cam'], 0, 0)); pt = lambda sx, sy, d=gd: at(sx, sy, d) + Vector((G['cam'], 0, 0)); gx, gy, gr = G['crystal']; cd = gd + G['back']; c_ = pt(gx, gy, cd); rr = gr * cd / P.F; low = P.H + 520; y_ = lambda v_: Vector((0, v_ * rr, 0)); who = BOOTH; SHEET = ONLY or '--page' in A; OLDONE = who in P.past
    def paper(name):
        """旧棉纸：米白，四周一圈更白的毛边，有纤维、浅水渍；uv 的 u、v 是离左上角多少米"""
        n = N(name); W_, H__ = (G['paper'][1] - G['paper'][0]) * gk, (PAGE[0] - G['bar'] - 12) * gk; ex = (n.u.least(W_ - n.u)).least(n.v.least(H__ - n.v)); fib = n.noise(n.vec(n.u * 210., n.v * 34., 1.), 5, .72).step(.56, .80); fib2 = n.noise(n.vec(n.u * 40., n.v * 190., 7.), 5, .72).step(.60, .82); mott = n.noise(n.vec(n.u * 5., n.v * 5., 3.), 6, .62); grain_ = n.noise(n.vec(n.u * 420., n.v * 420., 5.), 3, .7); stain = n.noise(n.vec(n.u * 1.7, n.v * 1.7, 9.), 4, .6, 1.2); ragged = n.noise(n.vec(n.u * 70., n.v * 70., 2.), 5, .7)
        rim = (ex + (ragged - .5) * .012).step(.030, .022); c = n.ramp(mott * .6 + stain * .4, (.25, '#d2c5b2'), (.5, '#e2d8c8'), (.78, '#efe7da')); c = n.mix(rim, c, '#f6ecdd'); c = n.shade(c, grain_ * .22 + .82); c = n.mix(fib * .22, c, '#8f7758'); c = n.mix(fib2 * .20, c, '#fff8ea'); n.done(c, .82, h=grain_ + fib * 1.5 + fib2 * 1.3 + rim * 1.8 + mott * 2., deep=.0011, edge=0, sheen=.15, tint='#fff0d8', spec=.25)
        cut_ = (ex + (ragged - .5) * .010).step(.0030, .0034); t = n.t; mx, tr = n.new('ShaderNodeMixShader'), n.new('ShaderNodeBsdfTransparent'); n.link(cut_, mx.inputs[0]); n.link(tr.outputs[0], mx.inputs[1]); n.link(n.b.outputs[0], mx.inputs[2]); n.link(mx.outputs[0], t.nodes['Material Output'].inputs['Surface'])
    x0, x1 = G['paper']; y0, y1 = G['bar'] + 12, PAGE[0]; nx, ny = 160, 120; v, uv = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            a, b = i / nx, j / ny; q_ = pt(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b); bow = .030 * math.sin(b * pi) * (.6 + .4 * math.cos(a * 2.2)) + .006 * math.sin(a * 9 + b * 3) * b * (1 - b) * 3; side_ = .030 * (abs(a - .5) * 2) ** 6 * math.sin(b * pi); v.append(q_ + Vector((0, -bow - side_, 0))); uv.append(((x1 - x0) * a * gk, (y1 - y0) * b * gk))
    if SHEET: paper('paper'); sheet = add('paper', v, [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(ny) for i in range(nx)], uv=uv, smooth=True)
    for sx in G['posts']: turned('brass', tuple(pt(sx, low)), [(0, 0), (.020, 0), (.020, (low - G['bar'] + 14) * gk), (.030, (low - G['bar'] + 16) * gk), (.034, (low - G['bar'] + 22) * gk), (.026, (low - G['bar'] + 30) * gk), (.012, (low - G['bar'] + 34) * gk), (0, (low - G['bar'] + 35) * gk)], 28)
    rod('brass', pt(G['posts'][0] - 12, G['bar']), pt(G['posts'][1] + 12, G['bar']), .015, 24)
    for sy, w_ in (((y1 - 1, .017),) if SHEET else ()): rod('brass', pt(x0 - 14, sy), pt(x1 + 14, sy), w_, 24); [turned('brass', tuple(pt(sx, sy)), [(0, -.020), (.026, -.020), (.030, 0), (.026, .020), (0, .020)], 20).__setattr__('matrix_world', Matrix.Translation(pt(sx, sy)) @ Matrix.Rotation(pi / 2, 4, 'Y')) for sx in (x0 - 14, x1 + 14)]
    for sx in np.linspace(x0 + 60, x1 - 60, 5 if P.W > 1000 else 4): o = box('brass', -.030, .030, -.012, .010, -.055, .030, .006); o.location = pt(sx, G['bar'] + 8) + Vector((0, -.012, 0)); rod('brass', pt(sx, G['bar'] + 22) + Vector((0, -.032, 0)), pt(sx, G['bar'] + 22) + Vector((0, -.022, 0)), .008, 16)
    GL, LN, FT = ('oglow_file', 'oline_file', 'ofoot_file') if OLDONE else ('glow_file', 'line_file', 'foot_file')
    if who != '空':
        slabhex('clear', c_, rr * .995, .86, .90, -.17 * rr, .24 * rr, -.06 * rr); cut(c_, rr, -.20 * rr, -.05 * rr, .83); v = [c_ + p_ for p_ in HX(rr * .955, .17 * rr) + HX(rr * .955, .0)]; add(GL, v, [tuple(range(6))] + [(j_, (j_ + 1) % 6, 6 + (j_ + 1) % 6, 6 + j_) for j_ in range(6)]); ring(GL, c_ + y_(-.040), .985 * rr, .80 * rr, 0); ring(LN, c_ + y_(-.2065), .825 * rr, .795 * rr, 0); inner = .79 * rr; v = [c_ + y_(-.2050) + p_ for p_ in HX(inner)]
        if os.path.exists(FACE / f'头像_{who}.png'): add('face_' + who, v, [tuple(range(6))], uv=[((p_ - c_).x / (2 * inner) + .5, (p_ - c_).z / (2 * inner) + .5) for p_ in v])
        else: add('ofilm' if OLDONE else 'film_on', [p_ + y_(.05) for p_ in v], [tuple(range(6))]); engrave(who, c_ + y_(-.215), inner, 'oink_file' if OLDONE else 'ink_file')
        zt = c_.z - rr * .70; wb = rr * .60
        for w_, dp, z0, z1 in ((1., .34, .24, 0.), (1.20, .46, .40, .24)): box('clear', c_.x - wb * w_, c_.x + wb * w_, c_.y - rr * dp, c_.y + rr * dp, zt - rr * z0, zt - rr * z1 + .001, rr * .035)
        box(FT, c_.x - wb * .98, c_.x + wb * .98, c_.y + rr * .24, c_.y + rr * .25, zt - rr * .36, zt - rr * .06)
    zt = c_.z - rr * .70; top = zt - rr * .40; box('block', c_.x - rr * 1.12, c_.x + rr * 1.12, c_.y - rr * .66, c_.y + rr * .66, 0, top, .008)
# ---------- 光 ----------
def lamp(kind, power, colour, where, aim, **kw):
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = lin(colour)
    for k, v in kw.items(): setattr(d, k, v)
    o = bpy.data.objects.new('l', d); col.objects.link(o); o.location = where; o.rotation_euler = (Vector(aim) - Vector(where)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
BEAMS = [((17.2, 49 - i * 4.6, 10.6), (-7.0 - i * .4, 40 - i * 4.6, 0)) for i in range(4)]             # 太阳从右边那排高窗斜着射进来
def beams(power): return [lamp('SPOT', power * (1 - .12 * i), '#ffeccd', a_, b_, spot_size=.105, spot_blend=.35, shadow_soft_size=.12) for i, (a_, b_) in enumerate(BEAMS)]
if not NIGHT:
    beams(150000); lamp('AREA', 5200, '#dfe9ff', (0, 26, 12.2), (0, 26, 0), size=13); lamp('AREA', 13000, '#ffe9cc', (-15, 2, 13), (2, 24, 0), size=9); lamp('AREA', 6500, '#cfe0f4', (15, 0, 10), (2, 22, 1), size=8); lamp('AREA', 15000, '#ffeed2', (0, 47, 12.2), (0, 60, 3), size=14)
else:
    o = lamp('POINT', 520, '#58e0c8', tuple(at(P.tip[0], P.tip[1] - 54, 26.)), (0, 26, 0), shadow_soft_size=.3); o.visible_transmission = o.visible_glossy = False; lamp('AREA', 420, '#6f7dff', (0, 4, 13), (0, 24, 0), size=14); lamp('AREA', 500, '#5a68d8', (0, 44, 12.2), (0, 60, 3), size=14); lamp('AREA', 300, '#39d6b8', (0, 26, 12.2), (0, 26, 0), size=12)
def gobo(power, where, size, tint):
    """水晶尖底下打到地上的那片碎光，边上带彩"""
    o = lamp('SPOT', power, '#ffffff', where, (where[0], where[1], 0), spot_size=size, spot_blend=.9, shadow_soft_size=.02); d = o.data; d.use_nodes = True; t = d.node_tree; nw, lk = t.nodes.new, t.links.new; e = t.nodes['Emission']; tc, mp = nw('ShaderNodeTexCoord'), nw('ShaderNodeMapping'); lk(tc.outputs['Normal'], mp.inputs[0]); mp.inputs['Scale'].default_value = (3.2, 3.2, .1); cc = nw('ShaderNodeCombineColor'); lk(cc.outputs[0], e.inputs['Color'])
    for i in range(3): v = nw('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 1.9; ad = nw('ShaderNodeVectorMath'); ad.inputs[1].default_value = (.030 * i, .022 * i, 0); lk(mp.outputs[0], ad.inputs[0]); lk(ad.outputs[0], v.inputs['Vector']); r_ = nw('ShaderNodeMapRange'); r_.interpolation_type = 'SMOOTHERSTEP'; lk(v.outputs['Distance'], r_.inputs[0]); r_.inputs[1].default_value = .17; r_.inputs[2].default_value = .0; r_.inputs[3].default_value = .05 * tint[i]; r_.inputs[4].default_value = 2.2 * tint[i]; lk(r_.outputs[0], cc.inputs[i])
    return o
gobo(1500 if NIGHT else 9000, tuple(at(P.tip[0], P.tip[1] - 34, 26.)), 2.5, (.55, 1., .92) if NIGHT else (.85, 1., .95))
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (*((.004, .005, .010) if NIGHT else (.055, .058, .064)), 1)

if PAGE:
    gx0 = G['cam']; lamp('SPOT', 1250, '#fff1de', (gx0 - .9, .9, 7.4), tuple(pt((G['paper'][0] + G['paper'][1]) / 2 - 98, G['bar'] + 246)), spot_size=1.05, spot_blend=1., shadow_soft_size=.10); lamp('AREA', 16, '#cdd4ff', (gx0 - 2.6, 1.6, 5.2), tuple(c_), size=1.2); lamp('AREA', 40, '#a9bcff', (gx0 - 1.4, 6.4, 6.0), tuple(c_), size=1.0)
# ---------- 镜头 ----------
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); col.objects.link(cam); S.camera = cam; cam.location = (0, 0, P.EYE); cam.rotation_euler = (pi / 2, 0, 0); l_, t_, r_, b_ = P.pad; fw, fh = P.W + l_ + r_, P.H + t_ + b_; big = max(fw, fh); c.sensor_fit = 'HORIZONTAL' if fw >= fh else 'VERTICAL'; c.sensor_width = c.sensor_height = 36; c.lens = P.F / big * 36; c.shift_x = ((-l_ + fw / 2) - P.mid) / big; c.shift_y = -((-t_ + fh / 2) - P.Y0) / big; c.clip_start = .1; c.clip_end = 300
if PAGE: cam.location.x = P.file.cam; c.dof.use_dof = not ONLY; c.dof.focus_distance = P.file.d - .06 + (0 if '--page' in A else P.file.back); c.dof.aperture_fstop = .55 if P.W > 1000 else .8; c.dof.aperture_blades = 6
q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = round(fw * ZOOM), round(fh * ZOOM); y = S.cycles; y.samples = SPP; y.use_adaptive_sampling = True; y.adaptive_threshold = .02; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_use_gpu = True; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = 'ACCURATE'; y.max_bounces = 14; y.diffuse_bounces = 3; y.glossy_bounces = 5; y.transmission_bounces = 12; y.transparent_max_bounces = 12; y.sample_clamp_indirect = 6; y.caustics_reflective = False; y.caustics_refractive = False; y.use_light_tree = True
if CROP: q.use_border = q.use_crop_to_border = True; q.border_min_x, q.border_max_x = (CROP[0] + l_) / fw, (CROP[2] + l_) / fw; q.border_max_y, q.border_min_y = 1 - (CROP[1] + t_) / fh, 1 - (CROP[3] + t_) / fh
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', d_.type == 'METAL') for d_ in p.devices]; y.device = 'GPU'
if NIGHT and '晶体' not in NO: emit('core', '#c9fff2', 60.); q_ = tip + Vector((0, 0, .30)); gemcut('core', q_ + Vector((0, 0, .1)), .16, .34)
def flat(f):                                                         # 每样东西涂成一个纯色，f 按料子的名字给颜色
    tints = {}
    for o in list(S.objects):
        if o.type in ('MESH', 'CURVE') and o.data.materials: h_ = f(o.data.materials[0].name) or '#000000'; tints.setdefault(h_, emit('flat' + h_, h_, 1.)); o.data.materials.clear(); o.data.materials.append(tints[h_])
    y.use_denoising = False
if '--mask' in A: flat(lambda n_: '#ffffff' if n_ in ('floor', 'groove', 'curb') else None)           # 地面：网页里画光线的倒影要用
if '--zones' in A: flat(lambda n_: {'teal': '#ff0000', 'flame': '#00ff00', 'gem': '#0000ff', 'gem2': '#0000ff'}.get(n_))
if ONLY:                                                               # 纸（连夹子）或底下那根铜杆的形状
    bottom = pt(0, y1 - 1).z
    for o in list(S.objects):
        if o.type in ('MESH', 'CURVE'): zz = [(o.matrix_world @ Vector(c_)).z for c_ in o.bound_box]; mid_ = sum(zz) / 8; front = abs((o.matrix_world @ Vector(o.bound_box[0])).y - gd) < .3; n_ = o.data.materials[0].name if o.data.materials else ''; is_ = front and ((ONLY == 'paper' and (n_ == 'paper' or (n_ == 'brass' and abs(mid_ - pt(0, G['bar'] + 6).z) < .05 and max(zz) - min(zz) < .12 and o.dimensions.x < .1))) or (ONLY == 'rod' and n_ == 'brass' and abs(mid_ - bottom) < .02)); o['shape'] = 1 if is_ else 0
    for o in list(S.objects):
        if o.type in ('MESH', 'CURVE') and not o['shape']: o.hide_render = True
    q.film_transparent = True; q.image_settings.color_mode = 'RGBA'
if '--air' in A:                                                       # 只拍空气里的光柱：东西全涂黑，罩一层薄雾
    b_ = bpy.data.materials.new('k'); b_.use_nodes = True; b_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1); b_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
    for o in list(S.objects):
        if o.type in ('MESH', 'CURVE'):
            if o.data.materials and o.data.materials[0].name in ('sky', 'teal', 'gem2', 'clear', 'facet') or o.name.startswith(('gem', 'old')): o.hide_render = True; continue
            o.data.materials.clear(); o.data.materials.append(b_)
        elif o.type == 'LIGHT': o.hide_render = True
    if NIGHT: lamp('SPOT', 26000, '#7ff0dc', (.1, 26, 15.4), (.1, 26, 0), spot_size=.62, spot_blend=.8, shadow_soft_size=.3)
    else:
        beams(300000); lamp('SPOT', 60000, '#d9fff4', (0, 26, 12.4), (0, 26, 0), spot_size=.62, spot_blend=.9, shadow_soft_size=.3)
    f_ = bpy.data.materials.new('fog'); f_.use_nodes = True; t_ = f_.node_tree; t_.nodes.clear(); a_ = t_.nodes.new('ShaderNodeVolumeScatter'); a_.inputs['Density'].default_value = .012; a_.inputs['Anisotropy'].default_value = .25; o_ = t_.nodes.new('ShaderNodeOutputMaterial'); t_.links.new(a_.outputs[0], o_.inputs['Volume']); M['fog'] = f_; IDX['fog'] = 199; box('fog', -HALF + .05, HALF - .05, 6, BACK - .3, .01, 15.4); y.denoising_input_passes = 'RGB'; y.max_bounces = 1; y.volume_bounces = 0; y.adaptive_threshold = .01; S.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
S.view_settings.view_transform = 'Raw' if opt('--raw') else 'Standard'; im = q.image_settings
im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.color_mode = 'RGBA' if ONLY else 'RGB'; q.filepath = str(OUT / f'{NAME}.exr'); t1 = time.time(); print('搭好', round(t1 - T0), '秒，', len(S.objects), '件', flush=True); bpy.ops.render.render(write_still=True); import OpenImageIO as oiio; f_ = oiio.ImageInput.open(q.filepath); np.save(OUT / f'{NAME}.npy', f_.read_image('float')[..., :4 if ONLY else 3].astype(np.float16)); f_.close(); pathlib.Path(q.filepath).unlink(); print('出图', NAME, round(time.time() - t1), '秒', flush=True)
