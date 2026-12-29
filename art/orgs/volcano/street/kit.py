"""风情街的零件和料子。单位米；+X 右（东），+Y 往画面里（北），Z 朝上，街面 z=0。镜头在 (0,0,10) 正对 +Y。
G、N 从新沃尔西尼那套抄来（art/orgs/nuova/town/kit.py），这里多了：远处的雾写进料子、一块块不同色（each）、圆角外形往外扩（rr、skirt）、水、玻璃、瓷砖、木板。"""
import bpy, math, random, pathlib, importlib.util
from mathutils import Vector
_ = importlib.util.spec_from_file_location('nuova_kit', pathlib.Path(__file__).resolve().parents[2] / 'nuova/town/kit.py'); K0 = importlib.util.module_from_spec(_); _.loader.exec_module(K0); lin = K0.lin
HAZE = {'colour': '#bcd9ee', 'near': 75., 'far': 900., 'power': 1.0}

class G(K0.G):
    def grid(s, k, P):
        """P 是一行行的点，连成一张面"""
        n = len(P[0]); s.add(k, [p for r in P for p in r], [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n - 1)])
    def skirt(s, k, shape, prof, caps=(False, True)):
        """shape(往外多少) 给一圈点；prof 是 (往外, 高) 一串，从下到上：招牌檐、线脚都用它"""
        s.loft(k, [[(x, y, z) for x, y in shape(o)] for o, z in prof], caps)
    def put(s, mats, name='', at=(0, 0, 0), turn=0, smooth=()):
        out = K0.G.put(s, mats, name, at, turn)
        for o in out:
            key = o.name.split('.')[0]
            if any(key.startswith(name + q) for q in smooth): [setattr(p, 'use_smooth', True) for p in o.data.polygons]
        return out

class N(K0.N):
    def each(n):
        """每一小块（没连着的一片面）一个随机数"""
        g = n.new('ShaderNodeNewGeometry'); return g.outputs['Random Per Island']
    def fog(n, shader, amount=None):
        d = n.new('ShaderNodeCameraData').outputs['View Distance']; f = n.sub(1, n.op('EXPONENT', n.mul(n.op('MAXIMUM', n.sub(d, HAZE['near']), 0), -1 / HAZE['far']))) if amount is None else amount
        lp = n.new('ShaderNodeLightPath').outputs['Is Camera Ray']; e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(HAZE['colour']), 1); e.inputs[1].default_value = HAZE['power']
        m = n.new('ShaderNodeMixShader'); n.set(m.inputs[0], n.mul(f, lp)); n.t.links.new(shader, m.inputs[1]); n.t.links.new(e.outputs[0], m.inputs[2]); out = next(q for q in n.t.nodes if q.type == 'OUTPUT_MATERIAL'); n.t.links.new(m.outputs[0], out.inputs[0]); return n.m
    def done(n, colour, rough, normal=None, metal=0, spec=None, fog=None):
        K0.N.done(n, colour, rough, normal, metal, spec); return n.fog(n.b.outputs[0], fog)

def rr(x0, y0, x1, y1, r=(0, 0, 0, 0), n=8):
    """圆角矩形；r 依次是左前、右前、右后、左后。返回 shape(往外多少)，点数不变，能直接 loft"""
    r = r if isinstance(r, (tuple, list)) else (r,) * 4
    def shape(o=0):
        P = []
        for (cx, cy, a0), q in zip(((x0, y0, 180), (x1, y0, 270), (x1, y1, 0), (x0, y1, 90)), r):
            sx, sy = (1 if cx == x0 else -1), (1 if cy == y0 else -1); R = max(q, .02) + (o if q else 0); R = max(R, .02); ox, oy = cx + sx * q, cy + sy * q
            if not q: ox, oy = cx - sx * o + sx * R, cy - sy * o + sy * R
            P += [(ox + R * math.cos(math.radians(a0 + 90 * i / n)), oy + R * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
        return P
    return shape
def smooth(P, n=6):
    """一圈控制点抹成圆顺的闭合曲线"""
    out = []; m = len(P)
    for i in range(m):
        a, b, c, d = (Vector(P[(i + k) % m]) for k in (-1, 0, 1, 2))
        for j in range(n): t = j / n; out.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out
def grow(P, o):
    """闭合曲线往外扩 o"""
    m = len(P); area = sum(P[i][0] * P[(i + 1) % m][1] - P[(i + 1) % m][0] * P[i][1] for i in range(m)); s = 1 if area > 0 else -1; out = []
    for i in range(m): t = (Vector(P[(i + 1) % m]) - Vector(P[i - 1])).normalized(); out.append((P[i][0] + t.y * o * s, P[i][1] - t.x * o * s))
    return out
def along(P, step, close=True):
    """沿折线每隔 step 取一点，连同朝外的角度"""
    Q = [Vector(p) for p in P] + ([Vector(P[0])] if close else []); L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(Q, Q[1:])]; n = max(1, round(L[-1] / step)); out = []; k = 0
    for i in range(n + (0 if close else 1)):
        d = L[-1] * i / n
        while k < len(L) - 2 and L[k + 1] < d: k += 1
        u = (d - L[k]) / max(L[k + 1] - L[k], 1e-9); p = Q[k].lerp(Q[k + 1], u); t = (Q[k + 1] - Q[k]).normalized(); out.append((p.x, p.y, math.atan2(t.y, t.x)))
    return out

# ── 料子 ──
def paint(name, c, rough=.45, vary=.18, wear=.25, dirt=.45, bare='#cbb9a6', spec=.5, metal=0.):
    """刷了漆的墙板、铁皮：深浅不匀、棱上磨白、雨水往下淌的脏、角落积灰"""
    n = N(name); uv, top = n.uv(); a, f = n.noise(1.7, 5, .62), n.noise(.16, 4, .7); q = n.mix(vary * 2, c, n.ramp(a, (.30, .68), (.70, 1.12)), 'MULTIPLY'); drip = n.ramp(n.noise(.5, 5, .65, None, (1, 1, .08)), (.50, 1.0), (.74, .66)); q = n.mix(n.mul(n.sub(1, top), dirt), q, drip, 'MULTIPLY')
    q = n.mix(dirt, q, n.ramp(n.ao(.9), (.15, '#5b4a4c'), (.7, '#ffffff')), 'MULTIPLY'); bev = n.new('ShaderNodeBevel', samples=4); bev.inputs[0].default_value = .035; d = n.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); n.set(d.inputs[0], bev.outputs[0]); n.set(d.inputs[1], n.nor); edge = n.ramp(n.add(d.outputs['Value'], n.mul(n.sub(f, .5), .10)), (.90, 1.0), (.985, 0.0)); q = n.mix(n.mul(edge, wear), q, bare)
    return n.done(q, n.add(rough - .08, n.mul(f, .16)), n.bump(f, .004), metal, spec)
def plain(name, c, rough=.5, metal=0, vary=.12, size=1.0, spec=None):
    n = N(name); return n.done(n.mix(vary * 2, c, n.ramp(n.noise(size, 4, .65), (.3, .6), (.7, 1.1)), 'MULTIPLY'), rough, None, metal, spec)
def glow(name, c, power, seen=None):
    """发光的：power 是照亮四周的，seen 是镜头看到的亮度（不写就一样）"""
    n = N(name); e = n.new('ShaderNodeEmission'); n.set(e.inputs[0], c)
    if seen is None: e.inputs[1].default_value = power
    else: lp = n.new('ShaderNodeLightPath').outputs['Is Camera Ray']; n.set(e.inputs[1], n.add(n.mul(lp, seen), n.mul(n.sub(1, lp), power)))
    return n.fog(e.outputs[0])
def chrome(name='chrome', c='#cfd6da', rough=.16):
    n = N(name); s = n.noise(.25, 3, .6, None, (1, 1, .1)); return n.done(c, n.add(rough, n.mul(s, .12)), n.bump(n.noise(1.1, 2), .01), 1.)
def stucco(name, tones, dirt=.5, rough=.82):
    n = N(name); uv, top = n.uv(); a, f, g = n.noise(2.6, 5, .6), n.noise(.30, 5, .72), n.noise(.05, 2, .8); c = n.ramp(n.add(n.mul(a, .6), n.mul(f, .4)), (.32, tones[0]), (.52, tones[1]), (.72, tones[2])); drip = n.ramp(n.noise(.6, 5, .62, None, (1, 1, .06)), (.48, 1.0), (.74, .62))
    c = n.mix(n.mul(n.sub(1, top), dirt), c, drip, 'MULTIPLY'); c = n.mix(dirt, c, n.ramp(n.ao(1.2), (.12, '#5e5450'), (.72, '#ffffff')), 'MULTIPLY'); return n.done(c, rough, n.bump(n.add(n.mul(f, .5), n.mul(g, .3)), .02))
def tile(name, a, b, size=.5, gap=.012, rough=.18, tint=.1, checker=False, grout='#b9b0a4', turn=0.):
    """瓷砖或地砖；checker 是黑白格那种两色相间，turn 是斜着铺"""
    n = N(name); uv, top = n.uv()
    if turn: m = n.new('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); n.set(m.inputs['Vector'], uv); m.inputs['Angle'].default_value = turn; uv = m.outputs[0]
    t, g = n.bricks(size, size, gap, uv, 0.0, .1); f = n.noise(.6, 4, .7); c = a
    if checker: k = n.new('ShaderNodeTexChecker'); n.set(k.inputs[0], uv); k.inputs['Scale'].default_value = 1 / size; c = n.mix(k.outputs[1], a, b)
    c = n.mix(tint * 2, c, n.ramp(t, (0., .72), (1., 1.1)), 'MULTIPLY'); c = n.mix(.3, c, n.ramp(f, (.3, .7), (.7, 1.05)), 'MULTIPLY'); c = n.mix(n.mul(g, .8), c, grout); c = n.mix(.35, c, n.ramp(n.ao(.8), (.1, .35), (.7, 1.0)), 'MULTIPLY'); return n.done(c, n.add(rough, n.mul(g, .5), n.mul(f, .10)), n.bump(n.mul(g, -1), .012))
def wood(name, tones, rough=.62, along_=(1, 1, 1), wet=0.):
    """木板：每块一个深浅，顺着板子的木纹、裂口、踩旧了的灰"""
    n = N(name); e = n.each(); r = n.new('ShaderNodeVectorMath', operation='ADD'); n.set(r.inputs[0], n.pos); n.set(r.inputs[1], n.join(n.mul(e, 37.), n.mul(e, 11.), 0)); g = n.noise(.10, 6, .68, r.outputs[0], along_); w = n.noise(1.6, 4, .6); cr = n.noise(.05, 3, .8, r.outputs[0], along_)
    c = n.ramp(n.add(n.mul(e, .46), n.mul(g, .40), n.mul(w, .14)), (.24, tones[0]), (.50, tones[1]), (.78, tones[2])); c = n.mix(n.mul(n.ramp(cr, (.62, 0.0), (.70, 1.0)), .55), c, tones[3]); c = n.mix(.5, c, n.ramp(n.ao(.25), (.1, .30), (.7, 1.0)), 'MULTIPLY'); return n.done(c, n.sub(rough, n.mul(w, wet)), n.bump(n.add(g, n.mul(cr, -.6)), .012))
def glass(name, tint='#bfe0dd', see=.86, wave=.004):
    """店面玻璃：看得进去，也映天"""
    n = N(name); fr = n.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; b = n.bump(n.noise(1.6, 2), wave); n.set(fr.inputs['Normal'], b); t = n.new('ShaderNodeBsdfTransparent'); n.set(t.inputs[0], tint); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; n.set(g.inputs['Normal'], b)
    m = n.new('ShaderNodeMixShader'); n.set(m.inputs[0], n.add(n.mul(fr.outputs[0], 1.25), 1 - see)); n.t.links.new(t.outputs[0], m.inputs[1]); n.t.links.new(g.outputs[0], m.inputs[2]); return n.fog(m.outputs[0])
def pane(name, on, warm=('#c98440', '#ffc47a'), dark=('#22333f', '#4d6c7c')):
    """不用看进去的窗：白天映天，夜里里头有灯"""
    n = N(name); e = n.each(); c = n.ramp(n.add(n.mul(n.noise(2.5, 3), .6), n.mul(e, .4)), (.3, dark[0]), (.7, dark[1]))
    if on: lit = n.op('GREATER_THAN', e, .34); n.set(n.b.inputs['Emission Strength'], n.mul(lit, n.mul(n.add(.45, n.mul(e, .8)), on))); n.set(n.b.inputs['Emission Color'], n.ramp(n.noise(1.8, 1, .4), (.32, warm[0]), (.66, warm[1])))
    return n.done(c, .06, n.bump(n.noise(1.2, 2), .003), 0, .9)
def water(name, tint, deep, ripple=.05, big=1.4, rough=.015):
    """池水：水面映天，往下看得见池底；阳光能穿过去"""
    n = N(name); a = n.noise(big, 3, .5, None, (1, .7, 1), .6); b_ = n.noise(big * .33, 3, .55, None, (1, .75, 1), .8); c = n.noise(big * .11, 2, .5); b = n.bump(n.add(n.mul(a, .9), n.mul(b_, .42), n.mul(c, .12)), ripple); fr = n.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.33; n.set(fr.inputs['Normal'], b)
    t = n.new('ShaderNodeBsdfTransparent'); lp = n.new('ShaderNodeLightPath').outputs['Is Shadow Ray']; n.set(t.inputs[0], n.mix(lp, tint, '#e9fbfa')); d = n.new('ShaderNodeBsdfDiffuse'); n.set(d.inputs[0], deep); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rough; n.set(g.inputs['Normal'], b)
    k = n.new('ShaderNodeMixShader'); n.set(k.inputs[0], n.mul(n.sub(1, lp), .30)); n.t.links.new(t.outputs[0], k.inputs[1]); n.t.links.new(d.outputs[0], k.inputs[2]); m = n.new('ShaderNodeMixShader'); n.set(m.inputs[0], n.mul(fr.outputs[0], n.sub(1, lp))); n.t.links.new(k.outputs[0], m.inputs[1]); n.t.links.new(g.outputs[0], m.inputs[2]); return n.fog(m.outputs[0])
def poolfloor(name, a, b, line, web=.55, size=.6, lit=0):
    """池底：小方砖，上面晃着一张水光的网"""
    n = N(name); uv, top = n.uv(); w = n.new('ShaderNodeVectorMath', operation='ADD'); nn = n.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .7; nn.inputs['Detail'].default_value = 3; n.set(nn.inputs['Vector'], n.pos); n.set(w.inputs[0], uv); n.set(w.inputs[1], n.vmul(nn.outputs[1], .45)); t, g = n.bricks(size, size, .035, w.outputs[0], 0., .2); c = n.mix(n.mul(t, .5), a, b); c = n.mix(n.mul(g, .55), c, line)
    def net(s, seed):
        v = n.new('ShaderNodeTexVoronoi', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = s; v.inputs['Smoothness'].default_value = .35; q = n.new('ShaderNodeVectorMath', operation='ADD'); n.set(q.inputs[0], n.pos); n.set(q.inputs[1], n.vmul(nn.outputs[1], 2.2)); q2 = n.new('ShaderNodeVectorMath', operation='ADD'); n.set(q2.inputs[0], q.outputs[0]); q2.inputs[1].default_value = (seed, seed, 0); n.set(v.inputs['Vector'], q2.outputs[0]); return n.ramp(v.outputs[0], (.45, 0.0), (.86, 1.0))
    k = n.add(n.mul(net(.42, 0), .7), n.mul(net(.75, 9), .5)); c = n.mix(1., c, n.ramp(k, (.05, .70), (.42, 1.05), (.85, 1.0 + web * 2)), 'MULTIPLY'); c2 = n.mix(n.ramp(k, (.55, 0.0), (1.0, .55)), c, '#eafff6'); n.set(n.b.inputs['Emission Color'], n.mix(1., c2, n.ramp(n.noise(9, 2), (.30, .35), (.72, 1.25)), 'MULTIPLY')); n.b.inputs['Emission Strength'].default_value = lit; return n.done(c2, .8)
def leaf(name, a, b, c, gloss=.42):
    n = N(name); e = n.each(); q = n.ramp(n.add(n.mul(e, .6), n.mul(n.noise(.8, 3), .4)), (.28, a), (.5, b), (.74, c)); m = n.done(q, gloss, None, 0, .4); n.b.inputs['Subsurface Weight'].default_value = 0; t = n.new('ShaderNodeBsdfTranslucent'); n.set(t.inputs[0], n.mix(.5, q, '#b6d24a')); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .28; n.t.links.new(n.b.outputs[0], mx.inputs[1]); n.t.links.new(t.outputs[0], mx.inputs[2]); n.fog(mx.outputs[0]); return n.m
def stripes(name, colours, width, axis='x', rough=.75):
    n = N(name); x, y, z = n.split(n.pos); v = {'x': x, 'y': y, 'z': z}[axis]; f = n.op('FLOORED_MODULO', n.op('FLOOR', n.op('DIVIDE', v, width)), 2.); return n.done(n.mix(.25, n.mix(f, colours[0], colours[1]), n.ramp(n.noise(.8, 4), (.3, .75), (.7, 1.05)), 'MULTIPLY'), rough)
def flags(name):
    """广场：一块块米白石板，色差明显，池边泼出来的水、踩出来的灰、缝里的沙"""
    n = N(name); x, y, _ = n.split(n.pos); t, g = n.bricks(1.25, .82, .022, n.join(x, y), .5, .2); big, mid, f = n.noise(7, 4), n.noise(1.4, 6, .66), n.noise(.12, 4, .8); c = n.ramp(n.add(n.mul(t, .42), n.mul(mid, .58)), (.22, '#cdb6a4'), (.48, '#ead8c5'), (.78, '#fbf0e0')); c = n.mix(.4, c, n.ramp(f, (.3, .78), (.7, 1.05)), 'MULTIPLY'); c = n.mix(.45, c, n.ramp(big, (.32, .86), (.68, 1.05)), 'MULTIPLY'); pink = n.ramp(n.noise(4, 2), (.55, 0.), (.60, 1.)); c = n.mix(n.mul(n.mul(pink, n.op('GREATER_THAN', t, .62)), .55), c, '#d99a86')
    wet = n.ramp(n.add(n.noise(3.2, 5, .6), n.mul(n.sub(t, .5), .06)), (.56, 0.), (.63, 1.)); c = n.mix(n.mul(wet, .26), c, '#9a8578'); c = n.mix(n.mul(g, .62), c, '#8d7b6d'); c = n.mix(.55, c, n.ramp(n.ao(1.3), (.12, .38), (.75, 1.)), 'MULTIPLY'); return n.done(c, n.sub(.66, n.mul(wet, .52)), n.bump(n.add(n.mul(g, -1), n.mul(f, .22), n.mul(t, .3)), .018))
def lit(make, power, colour):
    """把一种料子变成自己微微发亮的（傍晚池子里有灯）"""
    def f(name, *a, **k): m = make(name, *a, **k); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*lin(colour), 1); b.inputs['Emission Strength'].default_value = power; return m
    return f
