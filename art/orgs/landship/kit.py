"""罗德岛本舰里面几层的料子和家当。decks.py、hull.py 用。
尺寸按米写，1 米 = 船身坐标 U（比真的放大到 3.75 倍：真按比例，一张床在屏幕上不到一个像素）。
料子都是算出来的：漆有深浅、棱上磨白、缝里积灰；地面有板缝、旧痕、反光。物件的棱用 Bevel 节点磨圆，模型本身都是直角。"""
import bpy, math, random
U = .0125
lin = lambda h: tuple((v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2], 16)/255 for i in (1, 3, 5)))
poly = lambda n, r, a=0, x=0, y=0: [(x+r*math.cos(a+i*2*math.pi/n), y+r*math.sin(a+i*2*math.pi/n)) for i in range(n)]
def rrect(w, d, r, n=5):
    """圆角长方形，中心在原点"""
    return [(cx+r*math.cos(a+i*math.pi/2/n), cy+r*math.sin(a+i*math.pi/2/n)) for cx, cy, a in ((w/2-r, -d/2+r, -math.pi/2), (w/2-r, d/2-r, 0), (-w/2+r, d/2-r, math.pi/2), (-w/2+r, -d/2+r, math.pi)) for i in range(n+1)]

# ---------- 料子 ----------
class Sh:
    """搭材质节点的小工具"""
    def __init__(s, name):
        m = s.m = bpy.data.materials.new(name); m.use_nodes = True; s.t = m.node_tree; s.p = s.t.nodes['Principled BSDF']; s.geo = s.t.nodes.new('ShaderNodeNewGeometry'); s.pos = s.geo.outputs['Position']
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, str): sock.default_value = (*lin(v), 1)
        elif v is not None: sock.default_value = v
    def n(s, kind, out=0, props=(), **kw):
        n = s.t.nodes.new('ShaderNode'+kind)
        for k, v in dict(props).items(): setattr(n, k, v)
        for k, v in kw.items(): s.put(n.inputs[int(k[1:]) if k[0] == '_' and k[1:].isdigit() else k.replace('_', ' ')], v)
        return n.outputs[out]
    def math(s, op, a, b=0., c=0., clamp=False): return s.n('Math', 0, dict(operation=op, use_clamp=clamp), _0=a, _1=b, _2=c)
    def ramp(s, v, a, b, c, d): return s.n('MapRange', 0, dict(clamp=True), _0=v, _1=a, _2=b, _3=c, _4=d)
    def mix(s, f, a, b, how='MIX'): return s.n('Mix', 2, dict(data_type='RGBA', blend_type=how), _0=f, _6=a, _7=b)
    def noise(s, scale, detail=4., stretch=None, rough=.55):
        v = s.pos if not stretch else s.n('VectorMath', 0, dict(operation='MULTIPLY'), _0=s.pos, _1=stretch)
        return s.n('TexNoise', 0, Vector=v, Scale=scale, Detail=detail, Roughness=rough)
    def times(s, c, v): return s.mix(1., c, s.n('CombineColor', 0, Red=v, Green=v, Blue=v), 'MULTIPLY')
    def xyz(s): n = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.pos, n.inputs[0]); return n.outputs
    def bevel(s, r): return s.n('Bevel', 0, dict(samples=4), Radius=r)
    def ao(s, d): return s.n('AmbientOcclusion', 1, dict(samples=6), Distance=d)
    def worn(s, r, scale=70.):
        """棱上磨掉漆的地方：磨圆以后的朝向和原来的差多少"""
        b = s.bevel(r); d = s.n('VectorMath', 1, dict(operation='DOT_PRODUCT'), _0=b, _1=s.geo.outputs['Normal']); e = s.ramp(d, .995, .90, 0., 1.)
        return b, s.math('MULTIPLY', e, s.ramp(s.noise(scale, 3.), .42, .58, 0., 1.), clamp=True)
def paint(name, colour, rough=.55, metal=0., wear='#b4b7b0', much=.55, dirt=.62, var=.10, r=.0009, spec=.5):
    """上了漆的件"""
    s = Sh(name); c = s.times(colour, s.ramp(s.noise(11.), .3, .7, .80, 1.12)); c = s.times(c, s.ramp(s.noise(150., 3.), .3, .7, .91, 1.07))
    if var: c = s.times(c, s.ramp(s.geo.outputs['Random Per Island'], 0., 1., 1-var, 1+var))
    b, e = s.worn(r); c = s.mix(s.math('MULTIPLY', e, much), c, wear) if much else c
    c = s.times(c, s.ramp(s.ao(.011), .25, .95, 1-dirt, 1.)) if dirt else c
    s.put(s.p.inputs['Base Color'], c); s.put(s.p.inputs['Roughness'], s.ramp(s.noise(38.), .3, .7, max(.05, rough-.10), min(1, rough+.12))); s.put(s.p.inputs['Metallic'], metal); s.put(s.p.inputs['Specular IOR Level'], spec); s.put(s.p.inputs['Normal'], b); return s.m
def floor(name, colour, tile=(2.4, 2.4), gap=.05, rough=.34, tint=.10, seam=.45, scuff=.5, off=0., wear='#9aa3a5', line=None):
    """板拼的地：每块深浅差一点，缝是暗的，人走过的地方磨亮，带一点反光"""
    s = Sh(name); k = 1/U; v = s.n('VectorMath', 0, dict(operation='MULTIPLY'), _0=s.pos, _1=(k, k, k)); T = s.t.nodes.new('ShaderNodeTexBrick'); T.offset = off; T.squash = 1
    for a, b in (('Vector', v), ('Scale', 1.), ('Mortar Size', gap/2), ('Mortar Smooth', .2), ('Bias', 0.), ('Brick Width', tile[0]), ('Row Height', tile[1]), ('Color1', (1-tint,)*3+(1,)), ('Color2', (1+tint,)*3+(1,)), ('Mortar', (seam,)*3+(1,))): s.put(T.inputs[a], b)
    c = s.mix(1., colour, T.outputs[0], 'MULTIPLY'); c = s.times(c, s.ramp(s.noise(16., 5.), .3, .7, .82, 1.12)); long = s.noise(30., 5., (1., 5., 1.), .7)
    c = s.mix(s.ramp(long, .56, .74, 0., .30*scuff), c, wear); c = s.times(c, s.ramp(s.noise(210., 2.), .3, .7, .93, 1.05)); c = s.times(c, s.ramp(s.ao(.016), .2, .95, .38, 1.))
    s.put(s.p.inputs['Base Color'], c); s.put(s.p.inputs['Roughness'], s.math('ADD', s.ramp(long, .35, .7, rough+.10, rough-.08), s.math('MULTIPLY', T.outputs[1], .3))); s.put(s.p.inputs['Normal'], s.n('Bump', 0, Strength=.35, Distance=.0006, Height=s.math('SUBTRACT', 1., T.outputs[1]))); return s.m
def hazard(name, a='#c99b2e', b='#1d1f1e', w=.9, rough=.55):
    """黄黑斜条"""
    s = Sh(name); x, y, z = s.xyz(); t = s.math('FRACT', s.math('DIVIDE', s.math('ADD', s.math('ADD', x, y), z), w*U)); c = s.mix(s.math('GREATER_THAN', t, .5), a, b); c = s.mix(s.ramp(s.noise(90., 4.), .54, .66, 0., .7), c, '#5b5a52'); c = s.times(c, s.ramp(s.ao(.011), .25, .95, .5, 1.)); s.put(s.p.inputs['Base Color'], c); s.put(s.p.inputs['Roughness'], rough); return s.m
def lines(name, colour, rough=.5, gone=.60):
    """地上刷的线：磨掉一些"""
    s = Sh(name); t = s.ramp(s.noise(80., 5.), gone, gone+.10, 1., .15); s.put(s.p.inputs['Base Color'], colour); s.put(s.p.inputs['Roughness'], rough); s.put(s.p.inputs['Alpha'], t); return s.m
def grate(name, colour='#6a6f6e', step=.34):
    """格栅走道：缝里是黑的"""
    s = Sh(name); x, y, _ = s.xyz(); g = lambda v: s.math('GREATER_THAN', s.math('FRACT', s.math('DIVIDE', v, step*U)), .42); m = s.math('MAXIMUM', s.math('MULTIPLY', g(x), .6), g(y)); s.put(s.p.inputs['Base Color'], s.mix(m, '#0c0e10', colour)); s.put(s.p.inputs['Roughness'], .5); s.put(s.p.inputs['Metallic'], .4); return s.m
def glow(name, colour, power):
    s = Sh(name); s.put(s.p.inputs['Base Color'], '#101214'); s.put(s.p.inputs['Emission Color'], colour); s.put(s.p.inputs['Emission Strength'], power); return s.m
def screen(name, colour, power, ink='#0b1a22'):
    """屏幕：几块亮、几块暗，一行行的字糊成条"""
    s = Sh(name); x, y, z = s.xyz(); q = s.n('CombineXYZ', 0, X=s.math('ADD', x, s.math('MULTIPLY', y, .7)), Y=z); T = s.t.nodes.new('ShaderNodeTexBrick'); T.offset = .37
    for a, b in (('Vector', q), ('Scale', 1/U), ('Mortar Size', .030), ('Brick Width', .43), ('Row Height', .105), ('Color1', (.16,)*3+(1,)), ('Color2', (1.25,)*3+(1,)), ('Mortar', (.05,)*3+(1,))): s.put(T.inputs[a], b)
    c = s.mix(1., colour, T.outputs[0], 'MULTIPLY'); c = s.mix(.22, c, colour); s.put(s.p.inputs['Base Color'], ink); s.put(s.p.inputs['Roughness'], .2); s.put(s.p.inputs['Emission Color'], c); s.put(s.p.inputs['Emission Strength'], power); return s.m
def leaf(name, a, b, c):
    s = Sh(name); q = s.geo.outputs['Random Per Island']; k = s.mix(s.ramp(q, 0., .6, 0., 1.), a, b); k = s.mix(s.ramp(q, .72, .8, 0., 1.), k, c); s.put(s.p.inputs['Base Color'], s.times(k, s.ramp(s.noise(60.), .3, .7, .7, 1.2))); s.put(s.p.inputs['Roughness'], .5); s.put(s.p.inputs['Subsurface Weight'], .0); return s.m
def many(name, colours, rough=.6, dirt=.5, much=.3):
    """同一种件，每件换一个颜色：书、箱子、瓶子"""
    s = Sh(name); r = s.t.nodes.new('ShaderNodeValToRGB'); s.t.links.new(s.geo.outputs['Random Per Island'], r.inputs[0]); e = r.color_ramp; e.interpolation = 'CONSTANT'
    for i, h in enumerate(colours):
        p = e.elements[i] if i < 2 else e.elements.new(i/len(colours)); p.position = i/len(colours); p.color = (*lin(h), 1)
    b, w = s.worn(.0009); c = s.times(r.outputs[0], s.ramp(s.noise(24.), .3, .7, .78, 1.12)); c = s.mix(s.math('MULTIPLY', w, much), c, '#c2beb0'); c = s.times(c, s.ramp(s.ao(.011), .25, .95, 1-dirt, 1.)); s.put(s.p.inputs['Base Color'], c); s.put(s.p.inputs['Roughness'], rough); s.put(s.p.inputs['Normal'], b); return s.m
def pane(name, colour='#9fd2d6', see=.84):
    """玻璃：几乎透明，斜着看有一点反光"""
    s = Sh(name); o = s.t.nodes['Material Output']; g = s.n('BsdfGlossy', 0, Color=colour, Roughness=.12); t = s.n('BsdfTransparent', 0); s.t.links.new(s.n('MixShader', 0, _0=see, _1=g, _2=t), o.inputs[0]); return s.m
def cloth(name, colour, rough=.92):
    s = Sh(name); s.put(s.p.inputs['Base Color'], s.times(s.times(colour, s.ramp(s.noise(45., 4.), .3, .7, .78, 1.14)), s.ramp(s.ao(.010), .2, .95, .45, 1.))); s.put(s.p.inputs['Roughness'], rough); s.put(s.p.inputs['Normal'], s.bevel(.0016)); return s.m

STOCK = {
    # 结构
    'steel': lambda n: paint(n, '#667077', .50, .2), 'steel2': lambda n: paint(n, '#505a60', .55, .2), 'wall': lambda n: paint(n, '#7b858a', .56, var=.09), 'wall_w': lambda n: paint(n, '#8a8070', .62, var=.07), 'wall_g': lambda n: paint(n, '#8d9d9a', .5, var=.06), 'wall_o': lambda n: paint(n, '#6d7065', .6, var=.08),
    'cut': lambda n: paint(n, '#d3d8d4', .5, much=.2, dirt=.1, var=.02), 'dark': lambda n: paint(n, '#262d32', .6, var=.12), 'black': lambda n: paint(n, '#14181b', .6, much=.25), 'white': lambda n: paint(n, '#c6cbc8', .42, much=.15, dirt=.5, var=.03), 'grey': lambda n: paint(n, '#828a8b', .5), 'chrome': lambda n: paint(n, '#b6bfc2', .26, .85, much=.1, var=.04),
    'yellow': lambda n: paint(n, '#c5962b', .48, wear='#6d6a5e', much=.8), 'orange': lambda n: paint(n, '#c0622a', .5, wear='#77736a', much=.7), 'blue': lambda n: paint(n, '#2f5c79', .5), 'red': lambda n: paint(n, '#9a3a2b', .5), 'copper': lambda n: paint(n, '#7d5236', .40, .7, much=.7, dirt=.8, var=.14), 'green_m': lambda n: paint(n, '#4c6456', .5),
    'haz': lambda n: hazard(n), 'grate': lambda n: grate(n), 'line_y': lambda n: lines(n, '#d6a634'), 'line_w': lambda n: lines(n, '#c9d0cf'), 'line_o': lambda n: lines(n, '#cc7a35'), 'pane': lambda n: pane(n), 'pane_g': lambda n: pane(n, '#b8f2e2', .80),
    # 地
    'f_deck': lambda n: floor(n, '#474e53', (3, 1.5), .07, .46, .08, off=.5), 'f_hall': lambda n: floor(n, '#2f3941', (2.5, 2.5), .06, .30, .07), 'f_way': lambda n: floor(n, '#46545e', (2.0, 3.4), .06, .24, .06, scuff=.8), 'f_office': lambda n: floor(n, '#4b4a48', (1.2, 1.2), .03, .62, .12, .7, .2), 'f_med': lambda n: floor(n, '#455456', (1.8, 1.8), .045, .30, .08, .45, .35), 'f_can': lambda n: floor(n, '#85783a', (2.2, 2.2), .03, .34, .08, .7),
    'f_wood': lambda n: floor(n, '#7a5636', (2.6, .26), .03, .42, .22, .5, .3, .37), 'f_soil': lambda n: floor(n, '#55503f', (1.0, 1.0), .04, .8, .16, .6, .1), 'f_eng': lambda n: floor(n, '#30332e', (2.4, 2.4), .07, .34, .12, .4, .9), 'f_store': lambda n: floor(n, '#3f3c36', (2.8, 2.8), .06, .50, .10, .5, .7), 'f_train': lambda n: floor(n, '#4a5459', (1.6, 1.6), .06, .5, .12, .5, .4), 'f_dark': lambda n: floor(n, '#23292e', (1.2, 1.2), .05, .26, .10, .5, .4),
    # 软的
    'rug_r': lambda n: cloth(n, '#7c3f34'), 'rug_b': lambda n: cloth(n, '#3d5568'), 'rug_y': lambda n: cloth(n, '#9a7a35'), 'sofa': lambda n: cloth(n, '#3c5260'), 'sofa_o': lambda n: cloth(n, '#8d5a2e'), 'sheet': lambda n: cloth(n, '#a9b6bd'), 'pillow': lambda n: cloth(n, '#d9d9d2'), 'curtain': lambda n: cloth(n, '#a4bcb8'), 'mat': lambda n: cloth(n, '#34566a', .8), 'soil': lambda n: cloth(n, '#2f281f'),
    'quilts': lambda n: many(n, ['#5a7688', '#8a5a44', '#6c7a58', '#8f7d4c', '#575f77', '#7d4f5c', '#9a9a8e'], .92, much=0), 'wood': lambda n: paint(n, '#8a623c', .5, wear='#b58d5f'), 'wood_l': lambda n: paint(n, '#b99a6a', .42, wear='#d6c196'),
    # 成堆的小件
    'books': lambda n: many(n, ['#7f3b32', '#c4b692', '#35566c', '#59694a', '#9a7434', '#d2cec1', '#3b3f47']), 'crates': lambda n: many(n, ['#7b6a4c', '#4f6068', '#a5732f', '#6a6e64', '#8a4c2f', '#53595a'], much=.6), 'boxes': lambda n: many(n, ['#ab8a5e', '#97774f', '#bba078', '#86694a']), 'bottles': lambda n: many(n, ['#cfe6ea', '#7fb8c6', '#d9a24a', '#a7c98c', '#e6e2d6', '#b4584a'], .25), 'cans': lambda n: many(n, ['#a5442f', '#b98a2f', '#3f6a80', '#7a8587', '#4f6b4f'], .4), 'seat': lambda n: paint(n, '#2c4a60', .45, much=.1), 'papers': lambda n: many(n, ['#d8d6cb', '#c9c7b8', '#e2e1da', '#9fb4bd'], .9, much=0),
    'leaf1': lambda n: leaf(n, '#2f6b2a', '#62a03c', '#a6c052'), 'leaf2': lambda n: leaf(n, '#1d5637', '#3f8a57', '#7cba74'), 'leaf3': lambda n: leaf(n, '#4d7a2c', '#93b548', '#d6a040'), 'bark': lambda n: paint(n, '#5a4631', .9, much=0),
    # 亮的
    'lamp_c': lambda n: glow(n, '#dcefff', 9), 'lamp_w': lambda n: glow(n, '#ffd49a', 8), 'lamp_m': lambda n: glow(n, '#dcfff4', 11), 'lamp_y': lambda n: glow(n, '#ffe59a', 8), 'lamp_o': lambda n: glow(n, '#ff9540', 9), 'fire': lambda n: glow(n, '#ff8a2e', 14), 'spark': lambda n: glow(n, '#d8efff', 60), 'led_r': lambda n: glow(n, '#ff4a30', 9), 'led_g': lambda n: glow(n, '#5dffb0', 6), 'led_b': lambda n: glow(n, '#58c8ff', 7),
    'scr_bg': lambda n: glow(n, '#0f4354', 1.1), 'scr_hi': lambda n: glow(n, '#a8f2ff', 3.6), 'scr_mid': lambda n: glow(n, '#3aa3ba', 1.8), 'scr_warn': lambda n: glow(n, '#ffae45', 4.2), 'blind': lambda n: glow(n, '#cfe2f4', 1.5),
    'scr': lambda n: screen(n, '#6fd6ea', 3.2), 'scr_w': lambda n: screen(n, '#cfe9ef', 2.6), 'scr_o': lambda n: screen(n, '#ffb35a', 2.8),
}
SHINES = ('lamp_', 'scr', 'led_', 'fire', 'spark', 'blind')          # 自己会亮的料子；名字后面带“内”的是选中时要开灯的那间舱里的
def material(name):
    m = bpy.data.materials.get('舱_'+name)
    if not m:
        k = name.removesuffix('内'); m = STOCK[k]('舱_'+name)
        if k.startswith(SHINES): m['亮度'] = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value; m['种'] = k; m['内'] = name.endswith('内')
    return m
def switch(lights, how, GLARE=1.45):
    """开关灯。how：开、关、亮（只开选中那间）、火（炉火和焊花的那一下）"""
    T = {'开': dict(lamp=(1, 1), scr=(1, 1), led=(1, 1), fire=(1, 1), spark=(0, 0)), '关': dict(lamp=(.015, .015), scr=(.10, .10), led=(.7, .7), fire=(.42, .42), spark=(0, 0)), '亮': dict(lamp=(1.25, .16), scr=(1.25, .30), led=(1, .8), fire=(1, .5), spark=(0, 0)), '火': dict(lamp=(1, 1), scr=(1, 1), led=(1, 1), fire=(1.7, 1.7), spark=(1, 1))}[how]
    kind = lambda k: 'lamp' if k == 'blind' else k.split('_')[0]
    for m in bpy.data.materials:
        if '亮度' in m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = m['亮度']*T[kind(m['种'])][0 if m['内'] else 1]
    P = {'开': (1, 1), '关': (.012, .012), '亮': (GLARE, .16), '火': (1, 1)}[how]
    for o in lights: l = o.data; k = l['种']; l.energy = l['瓦']*(T[k][0 if l['内'] else 1] if k in ('fire', 'spark') else P[0 if l['内'] else 1])

# ---------- 攒面 ----------
class B:
    """按料子攒面，最后一种料子出一个网格。at(x, y, z, a) 之后的东西都按那个原点、转角放；单位米"""
    def __init__(s, seed=1): s.d = {}; s.lamps = []; s.st = [(0, 0, 0, 1, 0, U)]; s.r = random.Random(seed)
    def at(s, x, y, z=0, a=0, k=1):
        """原点按上一层的米算；配 with 用"""
        X, Y, Z, c, q, u = s.st[-1]; s.st.append((X+u*(c*x-q*y), Y+u*(q*x+c*y), Z+u*z, c*math.cos(a)-q*math.sin(a), q*math.cos(a)+c*math.sin(a), u*k)); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.st.pop()
    def p(s, x, y, z): X, Y, Z, c, q, u = s.st[-1]; return (X+u*(c*x-q*y), Y+u*(q*x+c*y), Z+u*z)
    def add(s, k, V, F): W, G = s.d.setdefault(k, ([], [])); n = len(W); W += [s.p(*v) for v in V]; G += [tuple(i+n for i in f) for f in F]
    def prism(s, k, P, z0, z1, top=None, taper=1.):
        n = len(P); cx, cy = sum(p[0] for p in P)/n, sum(p[1] for p in P)/n; s.add(k, [(x, y, z0) for x, y in P]+[(cx+(x-cx)*taper, cy+(y-cy)*taper, z1) for x, y in P], [tuple(range(n))[::-1], *([] if top else [tuple(range(n, 2*n))])]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
        if top: s.add(top, [(cx+(x-cx)*taper, cy+(y-cy)*taper, z1) for x, y in P], [tuple(range(n))])
    def b(s, k, x0, x1, y0, y1, z0, z1, top=None): s.prism(k, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, top)
    def c(s, k, x, y, z, w, d, h, a=0, top=None):
        """中心 (x, y)、底 z、宽 w 深 d 高 h"""
        q, r = math.cos(a), math.sin(a); s.prism(k, [(x+q*i*w/2-r*j*d/2, y+r*i*w/2+q*j*d/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z, z+h, top)
    def cy(s, k, x, y, r, z0, z1, n=16, taper=1., top=None): s.prism(k, poly(n, r, 0, x, y), z0, z1, top, taper)
    def flat(s, k, P, z=.02): s.add(k, [(x, y, z) for x, y in P], [tuple(range(len(P)))])
    def strip(s, k, x0, x1, y0, y1, z=.02): s.flat(k, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z)
    def frame(s, k, x0, x1, y0, y1, w=.12, z=.02): s.strip(k, x0, x1, y0, y0+w, z); s.strip(k, x0, x1, y1-w, y1, z); s.strip(k, x0, x0+w, y0+w, y1-w, z); s.strip(k, x1-w, x1, y0+w, y1-w, z)
    def tube(s, k, P, r, n=6, closed=False):
        """沿一串点的圆管"""
        m = len(P); V = []; F = []
        for i, q in enumerate(P):
            a, b = (P[i-1], P[(i+1) % m]) if closed else (P[max(0, i-1)], P[min(m-1, i+1)]); t = [b[j]-a[j] for j in range(3)]; l = math.sqrt(sum(v*v for v in t)) or 1; t = [v/l for v in t]
            u = (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0); e = (t[1]*u[2]-t[2]*u[1], t[2]*u[0]-t[0]*u[2], t[0]*u[1]-t[1]*u[0]); l = math.sqrt(sum(v*v for v in e)); e = [v/l for v in e]; f = (t[1]*e[2]-t[2]*e[1], t[2]*e[0]-t[0]*e[2], t[0]*e[1]-t[1]*e[0])
            V += [tuple(q[j]+r*(math.cos(h)*e[j]+math.sin(h)*f[j]) for j in range(3)) for h in (g*2*math.pi/n for g in range(n))]
        for i in range(m if closed else m-1): j = (i+1) % m; F += [(i*n+g, i*n+(g+1) % n, j*n+(g+1) % n, j*n+g) for g in range(n)]
        if not closed: F += [tuple(range(n))[::-1], tuple(range((m-1)*n, m*n))]
        s.add(k, V, F)
    def lie(s, k, x, y, z, r, l, n=14, axis='x', cap=None):
        """横躺的圆筒"""
        P = poly(n, r); f = (lambda t, u, v: (x+t, y+u, z+v)) if axis == 'x' else (lambda t, u, v: (x+u, y+t, z+v)); s.add(k, [f(-l/2, u, v) for u, v in P]+[f(l/2, u, v) for u, v in P], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]); s.add(cap or k, [f(-l/2, u, v) for u, v in P]+[f(l/2, u, v) for u, v in P], [tuple(range(n))[::-1], tuple(range(n, 2*n))])
    def lamp(s, colour, watt, x, y, z, w, d, down=True, spread=170):
        """真的出光的面：朝下一块长方形"""
        X, Y, Z = s.p(x, y, z); _, _, _, c, q, u = s.st[-1]; s.lamps.append(dict(at=(X, Y, Z), a=math.atan2(q, c), colour=colour, watt=watt, w=w*u, d=d*u, spread=spread)); return s
    def spot(s, colour, watt, x, y, z, size=.2): s.lamps.append(dict(at=s.p(x, y, z), colour=colour, watt=watt, point=size*s.st[-1][5])); return s
    def split(s, room):
        """会亮的面按在不在 room（x0, x1, y0, y1）里分成两份料子，灯才能一间一间地开"""
        for k in [k for k in s.d if k.startswith(SHINES)]:
            V, F = s.d.pop(k); two = {}
            for f in F: x, y = (sum(V[i][j] for i in f)/len(f) for j in (0, 1)); two.setdefault(k+('内' if room[0] <= x <= room[1] and room[2] <= y <= room[3] else ''), []).append(f)
            for q, G in two.items(): m = {}; W = []; s.d[q] = (W, [tuple(m[i] if i in m else (m.setdefault(i, len(W)), W.append(V[i]))[0] for i in f) for f in G])
    def finish(s, coll, tag='', room=(9, 9, 9, 9)):
        """出网格和灯。灯带上 room（在哪个部门的舱里），选中时那几盏调亮"""
        out = []; s.split(room)
        for k, (V, F) in s.d.items():
            me = bpy.data.meshes.new(k); me.from_pydata(V, [], F); me.update(); me.materials.append(material(k)); o = bpy.data.objects.new(tag+k, me); coll.objects.link(o); out.append(o)
        for q in s.lamps:
            l = bpy.data.lights.new('灯', 'POINT' if 'point' in q else 'AREA'); l.energy = l['瓦'] = q['watt']; l.color = lin(q['colour'])
            if 'point' in q: l.shadow_soft_size = q['point']
            else: l.shape = 'RECTANGLE'; l.size, l.size_y = q['w'], q['d']; l.spread = math.radians(q['spread'])
            o = bpy.data.objects.new('灯', l); o.location = q['at']; o.rotation_euler = (0, 0, q.get('a', 0)); x, y = q['at'][:2]; l['内'] = room[0] <= x <= room[1] and room[2] <= y <= room[3]; l['种'] = 'fire' if q['colour'] in ('#ff8a2e', '#ff9a40') else 'spark' if q['colour'] == '#bfe4ff' else 'lamp'; coll.objects.link(o); out.append(o)
        return out

# ---------- 结构件 ----------
def cutwall(b, x0, y0, x1, y1, h=2.0, t=.22, k='wall', doors=(), lampside=0):
    """切开的隔墙，顶上一道亮的断面。doors 是沿墙从起点数的 (位置, 宽)"""
    l = math.hypot(x1-x0, y1-y0); a = math.atan2(y1-y0, x1-x0); q = 0
    with b.at(x0, y0, 0, a):
        for d, w in [*sorted(doors), (l+1, 2)]:
            e = min(l, d-w/2)
            if e-q > .05: b.b(k, q, e, -t/2, t/2, 0, h); b.b('cut', q, e, -t/2, t/2, h, h+.06); b.b('dark', q, e, -t/2-.03, t/2+.03, 0, .16)
            if e < l: [b.c('yellow' if k == 'wall_o' else 'chrome', x, 0, 0, .14, t+.16, h+.22) for x in (e, d+w/2)]; b.strip('line_w', e+.1, d+w/2-.1, -.05, .05, .025)
            q = d+w/2
def glasswall(b, x0, x1, y, h=2.3, k='steel', doors=(), step=2.4, tint='pane'):
    """朝镜头的隔墙：下面矮的一截实墙，上面细框玻璃，看得过去"""
    q = x0
    for d, w in [*sorted(doors), (x1+9, 2)]:
        e = min(x1, d-w/2)
        if e-q > .2:
            b.b(k, q, e, y-.09, y+.09, 0, .5); b.b('cut', q, e, y-.09, y+.09, .5, .56); b.b(k, q, e, y-.05, y+.05, h, h+.10); n = max(1, round((e-q)/step)); b.b(tint, q, e, y-.01, y+.01, .56, h)
            for i in range(n+1): b.c(k, q+(e-q)*i/n, y, .5, .10, .10, h-.5)
        if e < x1: [b.c('chrome', x, y, 0, .13, .2, h+.14) for x in (e, d+w/2)]; b.c('chrome', d, y, h+.02, w, .2, .14)
        q = d+w/2
def hullwall(b, x0, x1, y, h=3.9, k='wall', lamps='lamp_c', step=3.0, colour='#d6ebff', watt=0, pipes=True, every=3, skip=()):
    """最外面的高墙（在远的那一侧）：一块块墙板、壁柱、管子、灯带"""
    n = max(1, round((x1-x0)/step)); w = (x1-x0)/n; b.b('dark', x0, x1, y+.05, y+.45, 0, h); b.b('cut', x0-.1, x1+.1, y-.12, y+.45, h, h+.09)
    for i in range(n):
        a = x0+i*w; b.b(k, a+.08, a+w-.08, y-.02, y+.10, .30, h*.48); b.b(k, a+.08, a+w-.08, y-.02, y+.10, h*.52, h-.35); b.c('steel2', a, y-.05, 0, .26, .30, h)
        if i % every == 1 and i not in skip: b.b('black', a+w*.14, a+w*.86, y-.12, y-.02, h*.70, h*.80); b.b(lamps, a+w*.17, a+w*.83, y-.16, y-.12, h*.72, h*.78)
        elif i % every == 0: [b.b('dark', a+w*.25, a+w*.75, y-.06, y-.02, h*.60+j*.16, h*.60+j*.16+.08) for j in range(5)]
        if watt and i % every == 1: b.lamp(colour, watt, a+w/2, y-.9, h*.92, w*.8, .5)
    b.b('dark', x0, x1, y-.06, y+.1, 0, .28)
    if pipes: [b.tube(m, [(x0, y-.20-.02*j, h-.28-.26*j), (x1, y-.20-.02*j, h-.28-.26*j)], r) for j, (m, r) in enumerate((('grey', .10), ('copper', .07)))]
def sidewall(b, x, y0, y1, h=3.9, k='wall', step=3.0, lamps='lamp_c'):
    """右端的高墙，朝船头的那面看得见"""
    n = max(1, round((y1-y0)/step)); w = (y1-y0)/n; b.b('dark', x+.05, x+.45, y0, y1, 0, h); b.b('cut', x-.12, x+.45, y0-.1, y1+.45, h, h+.09)
    for i in range(n):
        a = y0+i*w; b.b(k, x-.02, x+.10, a+.08, a+w-.08, .30, h*.48); b.b(k, x-.02, x+.10, a+.08, a+w-.08, h*.52, h-.35); b.c('steel2', x-.05, a, 0, .30, .26, h)
        if i % 2: b.b(lamps, x-.10, x-.04, a+w*.2, a+w*.8, h*.72, h*.78)
    b.tube('grey', [(x-.2, y0, h-.28), (x-.2, y1, h-.28)], .10)
def rail(b, P, h=1.0, k='yellow', step=1.8):
    """栏杆"""
    for (x, y), (X, Y) in zip(P, P[1:]):
        l = math.hypot(X-x, Y-y); n = max(1, round(l/step)); [b.c(k, x+(X-x)*i/n, y+(Y-y)*i/n, 0, .07, .07, h) for i in range(n+1)]; [b.tube(k, [(x, y, z), (X, Y, z)], .045, 4) for z in (h, h*.52)]
def column(b, x, y, h=3.4, w=.9, k='steel', haz=True):
    """方柱：切断的柱子顶上露出断面"""
    b.c(k, x, y, 0, w, w, h); b.c('cut', x, y, h, w, w, .08); b.c('dark', x, y, 0, w+.24, w+.24, .22)
    if haz: b.c('haz', x, y, .3, w+.06, w+.06, .7)
    [b.c('dark', x+i*w*.5, y, 1.2, .05, w*.5, h-1.6) for i in (-1, 1)]; b.c('dark', x, y-w*.5, 1.2, w*.5, .05, h-1.6)
def lift(b, x, y, w=6.4, d=6.4, glowing='lamp_c', load=None):
    """贯穿几层的大升降平台（书 6_060）：四根立柱、导轨、黄黑边，井口的灯"""
    with b.at(x, y):
        b.b('black', -w/2, w/2, -d/2, d/2, 0, .03); b.b('grate', -w/2+.5, w/2-.5, -d/2+.5, d/2-.5, .03, .16); b.frame('haz', -w/2, w/2, -d/2, d/2, .5, .17); b.frame('line_y', -w/2-.5, w/2+.5, -d/2-.5, d/2+.5, .12, .02)
        for i in (-1, 1):
            for j in (-1, 1): b.c('yellow', i*w/2, j*d/2, 0, .42, .42, 4.3); b.c('cut', i*w/2, j*d/2, 4.3, .42, .42, .06); b.c('dark', i*(w/2-.24), j*d/2, .2, .12, .24, 4.0); b.c(glowing, i*(w/2-.30), j*(d/2), 1.4, .06, .14, 1.8)
        b.b('steel', -w/2, w/2, d/2-.12, d/2+.12, 3.5, 3.8); b.b('steel', -w/2, w/2, d/2-.12, d/2+.12, 1.9, 2.1)
        [b.tube('dark', [(i*w*.22, d/2, .2), (i*w*.22, d/2, 4.2)], .07) for i in (-1, 1)]; b.lamp('#dfefff', .035, 0, 0, 3.6, w*.7, d*.5)
def stairs(b, x, y, a=0, w=1.4, n=8, up=2.2, k='yellow'):
    with b.at(x, y, 0, a):
        for i in range(n): b.b('steel2', i*.34, i*.34+.34, -w/2, w/2, up*(i+1)/n-.08, up*(i+1)/n)
        for j in (-1, 1): b.tube(k, [(0, j*w/2, .9), (n*.34, j*w/2, up+.9)], .05, 4); b.tube(k, [(0, j*w/2, 0), (n*.34, j*w/2, up-.05)], .08, 4); [b.tube(k, [(i*n*.34/3, j*w/2, up*i/3), (i*n*.34/3, j*w/2, up*i/3+.9)], .04, 4) for i in range(4)]
def slab(b, P, th=2.4, rib=2.6, lamps=('lamp_c', 11.), seed=3):
    """甲板的断面：上下两块钢板夹着肋板、电缆架、水管；隔一段一盏小灯。P 是船身坐标的轮廓，逆时针"""
    r = random.Random(seed); Q = [(x/U, y/U) for x, y in P]; n = len(Q)
    def inset(t):
        o = []
        for i in range(n):
            (ax, ay), (bx, by), (cx, cy) = Q[i-1], Q[i], Q[(i+1) % n]; l1, l2 = math.hypot(bx-ax, by-ay), math.hypot(cx-bx, cy-by); o.append((bx-(by-ay)/l1*t-(cy-by)/l2*t, by+(bx-ax)/l1*t+(cx-bx)/l2*t))
        return o
    b.prism('steel', Q, -.42, -.02, 'f_deck'); b.prism('dark', inset(.55), -th+.3, -.42); b.prism('steel2', Q, -th, -th+.34); b.prism('cut', inset(-.05), -.20, -.10)
    for i in range(n):
        (x, y), (X, Y) = Q[i], Q[(i+1) % n]; l = math.hypot(X-x, Y-y)
        with b.at(x, y, 0, math.atan2(Y-y, X-x)):              # x 沿边，-y 朝外
            m = max(1, round(l/rib))
            for j in range(m+1): b.c('steel', l*j/m, .26, -th+.3, .16, .5, th-.72)
            [b.tube(k, [(.3, .34, z), (l-.3, .34, z)], q, 6) for k, z, q in (('copper', -.80, .10), ('grey', -1.06, .08), ('grey', -1.28, .06), ('orange', -1.52, .05))]
            for j in range(m):
                a = l*(j+.5)/m; k = r.random()
                if k < .20: b.c('grey', a, .22, -1.62, rib*.5, .34, .8)
                elif k < .34: b.c('dark', a, .2, -1.7, rib*.62, .3, 1.0); [b.c('black', a, .05, -1.6+.16*q, rib*.54, .04, .07) for q in range(6)]
                elif k < .40: b.c('haz', a, .2, -1.1, rib*.4, .3, .5)
            if lamps and l > 6:
                for j in range(int(l/lamps[1])): a = (j+.5)*l/int(l/lamps[1]); b.c('black', a, .1, -.72, 1.3, .22, .24); b.c(lamps[0], a, -.02, -.69, 1.1, .06, .13); b.spot('#cfe6ff', .0035, a, -.5, -.9, .3)

# ---------- 家具 ----------
def chair(b, x, y, a=0, k='seat'):
    with b.at(x, y, 0, a): b.c(k, 0, 0, .44, .50, .50, .08); b.c(k, 0, -.25, .55, .48, .07, .55); b.cy('dark', 0, 0, .05, .08, .44, 6); b.c('dark', 0, 0, .03, .56, .08, .06); b.c('dark', 0, 0, .03, .08, .56, .06)
def monitor(b, x, y, z, w=.72, h=.44, a=0, k='scr'):
    with b.at(x, y, z, a): b.c('black', 0, 0, .16, w, .05, h); b.b(k, -w/2+.03, w/2-.03, -.045, -.026, .19, .16+h-.03); b.c('dark', 0, .03, 0, .06, .05, .2); b.c('dark', 0, .03, 0, .26, .18, .03)
def desk(b, x, y, a=0, w=1.8, d=.85, k='grey', screens=1, seat='seat', scr='scr'):
    """人背对镜头坐，屏幕朝镜头"""
    r = b.r
    with b.at(x, y, 0, a):
        b.c(k, 0, 0, .70, w, d, .06); b.c('dark', -w/2+.06, 0, 0, .07, d*.9, .70); b.c('steel2', w/2-.28, .05, .04, .46, d*.8, .64); [b.c('grey', w/2-.28, -.31, .10+.2*i, .40, .03, .16) for i in range(3)]
        for i in range(screens): q = (i-(screens-1)/2); monitor(b, q*.76, .18, .76, a=-q*.28, k=scr)
        b.c('black', 0, -.16, .765, .46, .16, .02); b.c('papers', -w*.34, -.08, .765, .24, .32, .02+r.random()*.10, r.uniform(-.3, .3)); r.random() < .6 and b.cy('cans', w*.36, -.1, .05, .765, .90, 8)
        if seat: chair(b, r.uniform(-.1, .1), -.82, r.uniform(-.4, .4), seat)
def shelf(b, x, y, a=0, w=1.8, h=1.9, d=.42, rows=4, k='steel2', fill='books'):
    r = b.r
    with b.at(x, y, 0, a):
        b.c(k, 0, d/2-.02, 0, w, .04, h); [b.c(k, i*w/2, 0, 0, .05, d, h) for i in (-1, 1)]
        for j in range(rows+1): b.c(k, 0, 0, j*(h-.04)/rows, w, d, .045)
        for j in range(rows):
            q = -w/2+.08
            while q < w/2-.12:
                e = r.uniform(.06, .13) if fill in ('books', 'bottles') else r.uniform(.24, .42)
                if q+e < w/2-.05 and r.random() < .90: b.c(fill, q+e/2, -.02, j*(h-.04)/rows+.045, e*.92, d*.72, (h/rows-.06)*r.uniform(.60, .92))
                q += e
def sofa(b, x, y, a=0, w=2.2, k='sofa'):
    with b.at(x, y, 0, a): b.c(k, 0, 0, .12, w, .92, .32); b.c(k, 0, .38, .3, w, .22, .58); [b.c(k, i*(w/2-.1), 0, .12, .22, .92, .50) for i in (-1, 1)]; [b.c(k, (i-.5)*(w-.44)/max(1, round(w/.9))-(w-.44)/2+(w-.44)/max(1, round(w/.9)), -.06, .44, (w-.5)/max(1, round(w/.9)), .72, .12) for i in range(round(w/.9))]
def plant(b, x, y, s=1., k='leaf1', pot='white'):
    if pot: b.cy(pot, x, y, .26*s, 0, .42*s, 10, 1.15); b.cy('soil', x, y, .25*s, .40*s, .43*s, 10)
    foliage(b, x, y, .45*s if pot else .1, .55*s, 26, k)
def foliage(b, x, y, z, r, n, k='leaf1', size=.26, flat=.9):
    """一丛叶子：一片片小叶贴着一个球往外张"""
    q = b.r
    for _ in range(n):
        h, v = q.uniform(0, 2*math.pi), q.uniform(-.25, 1.); c = math.sqrt(max(0, 1-v*v)); d = (c*math.cos(h), c*math.sin(h), v); e = r*q.uniform(.55, 1.); o = (x+d[0]*e, y+d[1]*e, z+r*flat*.55+d[2]*e*flat); t = (-math.sin(h), math.cos(h), 0); w = (d[0]*.7, d[1]*.7, .55-.8*q.random()); l = size*q.uniform(.7, 1.35)
        b.add(k, [tuple(o[i]-t[i]*l*.32 for i in range(3)), tuple(o[i]+w[i]*l*.5-t[i]*l*.12 for i in range(3)), tuple(o[i]+w[i]*l for i in range(3)), tuple(o[i]+w[i]*l*.45+t[i]*l*.34 for i in range(3)), tuple(o[i]+t[i]*l*.3 for i in range(3))], [(0, 1, 2, 3, 4)])
def bed(b, x, y, a=0, k='quilts'):
    """宿舍的单人床，床头在 -x"""
    with b.at(x, y, 0, a): b.c('wood', 0, 0, .14, 2.1, 1.05, .22); b.c('pillow', 0, 0, .36, 2.0, .98, .12); b.c(k, .28, 0, .40, 1.46, 1.06, .15); b.c('pillow', -.76, 0, .48, .36, .66, .12); b.c('wood', -1.05, 0, 0, .08, 1.1, .92)
def container(b, x, y, a=0, l=4.6, w=2.0, h=2.1, k='crates', z=0):
    """货柜：波纹侧板"""
    with b.at(x, y, z, a):
        b.c(k, 0, 0, .1, l, w, h); [b.c('dark', i*(l/2-.06), j*(w/2-.06), 0, .16, .16, h+.14) for i in (-1, 1) for j in (-1, 1)]; n = int(l/.32); [b.c('dark', -l/2+.3+i*(l-.6)/n, -w/2-.012, .28, .10, .03, h-.36) for i in range(n+1)]; [b.c('dark', -l/2-.012, -w/2+.3+i*(w-.6)/4, .28, .03, .1, h-.36) for i in range(5)]
def crate(b, x, y, z=0, s=.9, a=0, k='crates'):
    with b.at(x, y, z, a): b.c(k, 0, 0, 0, s, s*.86, s*.72); b.c('dark', 0, 0, s*.33, s+.02, s*.88, .05); [b.c('grey', i*(s/2-.08), 0, 0, .07, s*.9, s*.75) for i in (-1, 1)]
def rack(b, x, y, l=6., h=3.0, d=1.1, a=0, rows=3, fill='boxes'):
    """货架：橙梁蓝柱，托盘上码箱子"""
    r = b.r; n = max(1, round(l/2.2)); w = l/n
    with b.at(x, y, 0, a):
        for i in range(n+1): [b.c('blue', -l/2+i*w, j*(d/2-.05), 0, .12, .10, h) for j in (-1, 1)]; [b.tube('blue', [(-l/2+i*w, -d/2+.05, z), (-l/2+i*w, d/2-.05, z+.7)], .03, 4) for z in (.3, 1.3)]
        for j in range(rows):
            z = .12+j*(h-.3)/rows
            for q in (-1, 1): b.b('orange', -l/2, l/2, q*(d/2-.05)-.05, q*(d/2-.05)+.05, z, z+.13)
            for i in range(n):
                if r.random() < .88:
                    e = -l/2+i*w+.12; b.b('wood', e, e+w-.24, -d/2+.05, d/2-.05, z+.13, z+.20)
                    while e < -l/2+(i+1)*w-.4: u = r.uniform(.42, .8); u = min(u, -l/2+(i+1)*w-.12-e); r.random() < .9 and b.b(fill if r.random() < .75 else 'crates', e+.02, e+u-.02, -d/2+.1, d/2-.12, z+.20, z+.20+(h/rows-.42)*r.uniform(.5, 1)); e += u
def console(b, x, y, a=0, w=2.6, scr='scr'):
    """操作台：斜面、一排键、几块屏"""
    with b.at(x, y, 0, a):
        b.c('steel2', 0, 0, 0, w, .9, .72); b.add('dark', [(-w/2, -.5, .72), (w/2, -.5, .72), (w/2, .1, .98), (-w/2, .1, .98), (-w/2, .45, .98), (w/2, .45, .98), (-w/2, .45, .72), (w/2, .45, .72)], [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 7, 6), (0, 3, 4, 6), (1, 7, 5, 2)])
        n = int(w/.86); [monitor(b, (i-(n-1)/2)*.84, .24, .96, .78, .50, 0, scr) for i in range(n)]; [b.c(b.r.choice(['led_b', 'led_r', 'led_g', 'lamp_o', 'grey', 'grey']), -w/2+.2+i*.17, -.24, .80, .07, .07, .07) for i in range(int((w-.3)/.17))]
def server(b, x, y, a=0, w=.8, h=2.2):
    r = b.r
    with b.at(x, y, 0, a): b.c('black', 0, 0, 0, w, .9, h); [b.c('dark', 0, -.46, .14+i*.17, w*.86, .03, .13) for i in range(int((h-.2)/.17))]; [b.c(r.choice(['led_b', 'led_g', 'led_b', 'led_r']), -w*.34+r.random()*w*.6, -.485, .18+i*.17, .05, .02, .04) for i in range(int((h-.2)/.17)) if r.random() < .8]

# ---------- 大件 ----------
def loft(b, k, S, n=5, ends=True):
    """一串圆角长方形截面串起来：机身、车身。S 每项 (x, 宽, 高, 中心高, 圆角)"""
    V = []; m = 4*(n+1); F = []
    for x, w, h, z, r in S: V += [(x, y, z+v) for y, v in rrect(w, h, min(r, w/2-.001, h/2-.001), n)]
    for i in range(len(S)-1): F += [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for j in range(m)]
    if ends: F += [tuple(range(m))[::-1], tuple(range((len(S)-1)*m, len(S)*m))]
    b.add(k, V, F)
def wing(b, k, P, z, t=.12, dz=0):
    """薄翼片：P 是平面轮廓，外端抬高 dz"""
    y0 = max(abs(p[1]) for p in P); f = lambda y: z+dz*abs(y)/y0; n = len(P); b.add(k, [(x, y, f(y)) for x, y in P]+[(x, y, f(y)+t) for x, y in P], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
def aircraft(b, x, y, a=0, k=1.):
    """飞行器：双发倾转涵道，罗德岛的灰漆加一道黄"""
    with b.at(x, y, 0, a, k):
        loft(b, 'white', [(-5.6, .5, .5, 1.45, .2), (-4.9, 1.3, 1.1, 1.4, .4), (-3.2, 2.0, 1.75, 1.55, .6), (0, 2.2, 2.0, 1.65, .6), (2.6, 2.0, 1.8, 1.7, .6), (4.6, .9, .9, 2.05, .3), (6.2, .5, .5, 2.3, .2)]); loft(b, 'black', [(-5.0, .9, .5, 1.80, .2), (-4.0, 1.5, .8, 1.98, .3), (-2.7, 1.6, .7, 2.18, .3), (-2.3, .9, .3, 2.45, .1)])
        wing(b, 'grey', [(-1.4, -4.6), (.6, -4.6), (1.4, 0), (.6, 4.6), (-1.4, 4.6), (-1.6, 0)], 2.45, .18, .25); wing(b, 'grey', [(5.0, -2.0), (6.3, -2.0), (6.4, 2.0), (5.0, 2.0)], 2.45, .10)
        for j in (-1, 1):
            b.c('yellow', 6.0, j*1.9, 2.4, .9, .10, 1.4); b.strip('yellow', -1.0, .2, j*3.2-.25, j*3.2+.25, 2.86)
            with b.at(-.4, j*5.4, 2.65): P = poly(22, 1.5); I = poly(22, 1.22); n = 22; b.add('dark', [(u, v, -.28) for u, v in P]+[(u, v, .30) for u, v in P]+[(u, v, .30) for u, v in I]+[(u, v, -.28) for u, v in I], [f for i in range(n) for f in ((i, (i+1) % n, n+(i+1) % n, n+i), (n+i, n+(i+1) % n, 2*n+(i+1) % n, 2*n+i), (2*n+i, 2*n+(i+1) % n, 3*n+(i+1) % n, 3*n+i))]); b.cy('grey', 0, 0, .28, -.2, .32, 10); [b.c('grey', .62*math.cos(h), .62*math.sin(h), .02, 1.15, .16, .05, h) for h in (i*math.pi/3+.3 for i in range(6))]
            b.c('dark', -3.4, j*.8, 0, .16, .16, .8); b.cy('black', -3.4, j*.8, .3, 0, .22, 10); b.c('dark', 2.2, j*1.1, 0, .16, .16, .9); b.cy('black', 2.2, j*1.1, .34, 0, .24, 10)
        b.c('led_r', 6.2, 0, 2.62, .16, .16, .12); b.c('lamp_c', -5.75, 0, 1.3, .1, .3, .16)
def drone(b, x, y, z=0, a=0, k=1.):
    """四旋翼货运无人机"""
    with b.at(x, y, z, a, k):
        loft(b, 'white', [(-1.0, .3, .2, .62, .08), (-.6, .7, .42, .62, .14), (.5, .8, .5, .62, .16), (1.0, .4, .3, .64, .1)]); b.c('yellow', .1, 0, .87, .5, .4, .04); b.c('led_b', -1.02, 0, .56, .04, .2, .08)
        for i in (-1, 1):
            for j in (-1, 1): b.tube('dark', [(i*.4, j*.3, .66), (i*1.05, j*1.05, .78)], .06, 6); b.cy('dark', i*1.05, j*1.05, .12, .70, .92, 8); b.tube('grey', [(i*1.05+.62*math.cos(h), j*1.05+.62*math.sin(h), .86) for h in (q*2*math.pi/16 for q in range(16))], .045, 5, True); b.c('black', i*1.05, j*1.05, .92, 1.1, .09, .02, .6*i+j)
        for j in (-1, 1): b.tube('dark', [(-.7, j*.55, .03), (.7, j*.55, .03)], .04, 5); [b.tube('dark', [(i*.4, j*.3, .5), (i*.45, j*.55, .03)], .035, 5) for i in (-1, 1)]
def truck(b, x, y, a=0, body='white', kind='van'):
    """罗德岛的车：厢式救护车或平板卡车，车头朝 -x"""
    with b.at(x, y, 0, a):
        for i in (-1.75, 1.55): [b.lie('black', i, j*1.0, .48, .48, .36, 16, 'y', 'dark') for j in (-1, 1)]
        b.c('dark', 0, 0, .42, 5.3, 1.9, .3)
        if kind == 'van': loft(b, body, [(-2.75, 1.9, .8, 1.05, .2), (-2.3, 2.1, 1.1, 1.2, .2), (-1.7, 2.1, 2.0, 1.65, .25), (2.6, 2.1, 2.1, 1.7, .2), (2.75, 1.9, 1.9, 1.7, .2)]); loft(b, 'black', [(-2.36, 1.7, .1, 1.80, .04), (-1.72, 1.82, .75, 2.16, .1), (-1.66, 1.82, .75, 2.18, .1)]); [b.b('black', -1.5, -.6, j*1.07-.02, j*1.07+.02, 1.7, 2.35) for j in (-1, 1)]; [b.b('yellow', -2.2, 2.6, j*1.065-.015, j*1.065+.015, 1.18, 1.34) for j in (-1, 1)]; b.c('led_b', -1.2, 0, 2.72, .3, 1.1, .12)
        else: loft(b, body, [(-2.75, 1.9, 1.0, 1.1, .2), (-2.4, 2.1, 1.9, 1.6, .25), (-1.2, 2.1, 1.9, 1.6, .2)]); b.b('black', -2.62, -2.3, -.85, .85, 1.75, 2.3); b.b('steel', -1.0, 2.75, -1.05, 1.05, .74, .92); b.b('steel', 2.65, 2.75, -1.05, 1.05, .92, 1.4)
        [b.c('lamp_c', -2.80, j*.7, .95, .06, .32, .16) for j in (-1, 1)]; [b.c('led_r', 2.80, j*.8, 1.0, .04, .2, .2) for j in (-1, 1)]
def forklift(b, x, y, a=0):
    with b.at(x, y, 0, a): b.c('yellow', .3, 0, .3, 1.7, 1.05, .7); b.c('dark', .95, 0, .3, .5, 1.0, .95); [b.lie('black', i, j*.5, .28, .28, .22, 12, 'y') for i in (-.45, .9) for j in (-1, 1)]; b.c('black', .35, 0, 1.0, .5, .5, .1); [b.tube('dark', [(-.35, j*.48, 1.0), (-.25, j*.48, 2.1), (.75, j*.48, 2.1), (.95, j*.48, 1.2)], .05) for j in (-1, 1)]; b.c('dark', .25, 0, 2.08, 1.1, 1.05, .07); [b.c('steel', -.7, j*.32, 0, .12, .12, 2.6) for j in (-1, 1)]; [b.c('chrome', -1.25, j*.28, .12, 1.1, .12, .06) for j in (-1, 1)]; crate(b, -1.25, 0, .18, .95)
def arm(b, x, y, P, k='yellow'):
    """工业机械臂（书 2_009）：黄黑底座，两节大臂。P 是肩、肘、腕三个点"""
    b.cy('haz', x, y, .75, 0, .5, 18); b.cy('steel', x, y, .55, .5, .9, 16); Q = [(x+u, y+v, w) for u, v, w in P]
    for (p, q), r in zip(zip(Q, Q[1:]), (.24, .18, .12)): b.tube(k, [p, q], r, 8); b.lie('dark', *p, r*1.5, r*3, 12, 'y')
    b.lie('dark', *Q[-1], .2, .4, 10, 'y'); b.tube('grey', [Q[-1], (Q[-1][0], Q[-1][1], Q[-1][2]-.45)], .06)
def machine(b, x, y, a=0, w=2.8, d=1.7, h=2.0, k='green_m'):
    """机床：罩壳、观察窗里有光、操作屏"""
    with b.at(x, y, 0, a): b.c('dark', 0, 0, 0, w+.1, d+.1, .22); b.c(k, 0, 0, .22, w, d, h-.22); b.c('white', 0, 0, h, w*.98, d*.96, .10); b.b('black', -w*.36, w*.12, -d/2-.03, -d/2+.02, .75, 1.6); b.b('scr_w', -w*.32, w*.08, -d/2-.045, -d/2-.03, .85, 1.5); b.c('grey', w*.34, -d/2-.12, .95, .5, .2, .62); b.b('scr', w*.34-.2, w*.34+.2, -d/2-.24, -d/2-.22, 1.2, 1.5); b.c('haz', 0, -d/2-.02, .24, w, .04, .18); b.cy('led_g', w*.4, d*.3, .06, h+.1, h+.5, 8); b.lie('grey', -w*.2, .2, h+.28, .2, w*.4, 10)
def bench(b, x, y, a=0, w=2.4, lamp=True):
    """工作台：洞洞板、台钳、散着的工具"""
    r = b.r
    with b.at(x, y, 0, a):
        b.c('wood', 0, 0, .78, w, .85, .08); [b.c('steel', i*(w/2-.1), 0, 0, .10, .75, .78) for i in (-1, 1)]; b.c('steel2', w*.2, .05, .2, w*.5, .7, .5); b.c('steel2', 0, .42, .86, w, .04, .95)
        [b.c(r.choice(['chrome', 'orange', 'dark', 'yellow', 'red']), -w/2+.2+i*.23, .385, 1.05+r.random()*.35, .07, .03, r.uniform(.2, .42)) for i in range(int((w-.3)/.23))]; [b.c(r.choice(['crates', 'cans', 'chrome', 'dark']), r.uniform(-w*.45, w*.45), r.uniform(-.3, .25), .86, r.uniform(.12, .4), r.uniform(.1, .25), r.uniform(.05, .28), r.uniform(-.5, .5)) for _ in range(5)]
        if lamp: b.c('lamp_w', 0, .36, 1.84, w*.7, .10, .05)
def locker(b, x, y, a=0, n=5, k='blue'):
    with b.at(x, y, 0, a):
        for i in range(n): q = (i-(n-1)/2)*.62; b.c(k, q, 0, .08, .59, .55, 1.95); b.c('dark', q, -.285, 1.55, .32, .02, .20); b.c('chrome', q+.2, -.29, .95, .04, .03, .18)
def whiteboard(b, x, y, a=0, w=2.6, k='scr_w'):
    with b.at(x, y, 0, a): b.c('grey', 0, 0, .9, w, .06, 1.35); b.b('white' if k is None else k, -w/2+.06, w/2-.06, -.05, -.03, .96, 2.19); [b.c('dark', i*w*.4, 0, 0, .07, .5, .9) for i in (-1, 1)]
def hanger(b, x0, x1, y, h=3.5, k='white', n=2, lamp='lamp_c', colour='#dcebff', watt=.03, w=1.9, posts=True):
    """灯架：两头立柱、一根横梁，灯管吊在梁底下——天花板拆掉了，灯要看得见挂在哪"""
    if posts: [b.c(k, x, y, 0, .16, .16, h) for x in (x0, x1)]
    b.b(k, x0, x1, y-.07, y+.07, h-.16, h)
    for i in range(n): x = x0+(x1-x0)*(i+.5)/n; [b.tube('dark', [(x+j*w*.35, y, h-.16), (x+j*w*.35, y, h-.42)], .02, 4) for j in (-1, 1)]; b.c('white', x, y, h-.50, w, .26, .09); b.c(lamp, x, y, h-.54, w*.95, .18, .04); b.lamp(colour, watt, x, y, h-.60, w, .3)

def bigscreen(b, x0, x1, y, z0, z1, kind):
    """墙上的大屏：地图、船的平面图、曲线、一行行字。都是真画上去的，不是花纹"""
    r = b.r; w, h = x1-x0, z1-z0; b.b('black', x0-.12, x1+.12, y, y+.25, z0-.12, z1+.12); b.b('scr_bg', x0, x1, y-.02, y, z0, z1); Y = y-.04
    def seg(p, q, t, k):
        (a, c), (e, f) = [(x0+u*w, z0+v*h) for u, v in (p, q)]; l = math.hypot(e-a, f-c) or 1; n = (-(f-c)/l*t/2, (e-a)/l*t/2); b.add(k, [(a-n[0], Y, c-n[1]), (e-n[0], Y, f-n[1]), (e+n[0], Y, f+n[1]), (a+n[0], Y, c+n[1])], [(0, 1, 2, 3)])
    def path(P, t, k, shut=False): [seg(p, q, t, k) for p, q in zip(P, P[1:]+(P[:1] if shut else []))]
    if kind == 'map':
        [seg((0, i/5), (1, i/5), .02, 'scr_mid') for i in range(1, 5)]; [seg((i/8, 0), (i/8, 1), .02, 'scr_mid') for i in range(1, 8)]
        for s in (1., .74, .5): path([(.46+s*(.40+.07*math.sin(3*a+1)+.04*math.sin(7*a))*math.cos(a), .5+s*(.38+.06*math.sin(4*a)+.05*math.sin(5*a+2))*math.sin(a)) for a in (i*math.pi/20 for i in range(40))], .06 if s == 1 else .035, 'scr_hi' if s == 1 else 'scr_mid', True)
        for u, v in ((.34, .56), (.58, .40), (.52, .70)): [seg((u-.02, v), (u+.02, v), .16, 'scr_warn')]
        path([(.34, .56), (.45, .48), (.58, .40)], .05, 'scr_warn')
    elif kind == 'plan':
        S = [(-.67, -.35), (.60, -.35), (.60, -.41), (.93, -.41), (.93, .37), (.62, .37), (.62, .42), (-.67, .42), (-.67, .144), (-.27, .144), (-.27, -.083), (-.67, -.083)]; f = lambda x, v: (.5+(x-.13)*.54, .5+v*.95); path([f(*q) for q in S], .07, 'scr_hi', True)
        for q in (-.05, .05): seg(f(-.25, q), f(.9, q), .035, 'scr_mid')
        for x in (-.23, .1, .16, .52, .76): seg(f(x, -.33), f(x, .33), .035, 'scr_mid')
        seg(f(.2, .19), f(.48, .19), .55, 'scr_mid'); seg(f(.56, -.19), f(.72, -.19), .45, 'scr_warn')
    elif kind == 'graph':
        for k, (a, c, m) in zip(('scr_hi', 'scr_mid', 'scr_warn'), ((.62, .16, 0), (.42, .12, 2), (.30, .08, 4))): path([(.05+.9*i/24, a+c*math.sin(i*.5+m)*math.cos(i*.21+m)+r.uniform(-.02, .02)) for i in range(25)], .05, k)
        [seg((.06+i*.044, .05), (.06+i*.044, .05+r.uniform(.03, .16)), .10, 'scr_mid') for i in range(20)]
    else:
        for i in range(9):
            u = .06
            while u < .62: e = r.uniform(.05, .22); seg((u, .90-i*.10), (min(.66, u+e), .90-i*.10), .09, 'scr_hi' if i == 0 or r.random() < .2 else 'scr_mid'); u += e+.03
            if r.random() < .3: break
        [seg((.74, .16+i*.12), (.74+r.uniform(.06, .2), .16+i*.12), .16, r.choice(['scr_mid', 'scr_hi', 'scr_mid', 'scr_warn'])) for i in range(6)]
def unit(b, x, y, w, d, h, a=0, k='grey'):
    """外沿平台上的机组：百叶、顶上的风扇、检修门、接出去的管子"""
    r = b.r
    with b.at(x, y, 0, a):
        b.c('dark', 0, 0, 0, w+.12, d+.12, .18); b.c(k, 0, 0, .18, w, d, h-.18); b.c('cut', 0, 0, h, w+.06, d+.06, .06)
        [b.c('dark', -w*.22, -d/2-.02, .4+i*.17, w*.42, .05, .09) for i in range(max(1, int((h-.6)/.17)))]; b.c('steel', w*.26, -d/2-.02, .36, w*.30, .05, h-.62); b.c('yellow', w*.36, -d/2-.06, h*.5, .06, .05, .3); b.c(r.choice(['led_g', 'led_b', 'lamp_o']), w*.26, -d/2-.06, h-.26, .18, .04, .08)
        n = max(1, int(w/1.25))
        for i in range(n): q = -w/2+(i+.5)*w/n; b.cy('dark', q, 0, min(.5, d*.34), h+.06, h+.16, 16); b.cy('black', q, 0, min(.42, d*.28), h+.16, h+.17, 16); [b.c('steel', q, 0, h+.17, min(.8, d*.54), .05, .03, t) for t in (0, math.pi/3, 2*math.pi/3)]
        b.tube(r.choice(['copper', 'grey']), [(w/2, d*.2, h*.6), (w/2+.35, d*.2, h*.6), (w/2+.35, d*.2, .1)], .09, 8)
