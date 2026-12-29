"""大厅两边的木作：上了黑漆的木柱、柱脚、卷轴架。hall.py 用。
照先导 PV 1:44、1:46.4：柱子一边两根方棱，中间一束细圆棱，外边一块宽平板；柱脚是几块带斜口的厚木拼的，中间一道深缝；架子是没上漆的褐色木头，立柱上隔一段箍一道。
木头的样子分三层：底下是木头（年轮、纤维、棕眼），上面一层黑漆，漆在棱角和受潮的地方磨掉，露出褐色；再加几道顺着木纹的干裂。
坐标和 hall.py 一样：x 往右，y 往里，z 往上；1 个单位是最近那幅布上 100 个底稿像素"""
import bpy, math, random

INDEX = 5                                                                                     # 木作在编号图里的号，调色时单独提亮


def lacquer(Mat, lin, name, worn=.5, tone=('#08090b', '#131619', '#22272a'), under=('#2b1a0f', '#75502f'), gloss=.30, seed=0., grain=1., edge=.030, lie=False):
    """漆木。worn 漆磨掉多少；tone 漆的暗、中、亮；under 底下木头的深浅；gloss 漆面多粗糙；grain 木纹多明显；lie 横放的料，木纹顺着 x 走"""
    m = Mat(name); L = m.link

    def value(v): n = m.new('Value'); n.outputs[0].default_value = v; return n.outputs[0]

    def op(kind, a, b=None, c=None, clamp=False):
        n = m.new('Math', operation=kind, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]

    def step(v, a, b, lo=0., hi=1.):
        n = m.new('MapRange', interpolation_type='SMOOTHSTEP'); L(v, n.inputs[0])
        for i, q in enumerate((a, b, lo, hi)): n.inputs[i + 1].default_value = q
        return n.outputs[0]

    # 每根料自己的位置错开一点，木纹才不会从一根连到下一根
    where = m.new('NewGeometry'); info = m.new('ObjectInfo'); away = m.new('VectorMath', operation='SCALE'); away.inputs[0].default_value = (37., 19., 53.); L(info.outputs['Random'], away.inputs['Scale'])
    place = m.new('VectorMath', operation='ADD'); spot = where.outputs['Position']
    if lie: t = m.new('SeparateXYZ'); L(spot, t.inputs[0]); j = m.new('CombineXYZ'); L(t.outputs[2], j.inputs[0]); L(t.outputs[1], j.inputs[1]); L(t.outputs[0], j.inputs[2]); spot = j.outputs[0]
    L(spot, place.inputs[0]); L(away.outputs[0], place.inputs[1])

    def noise(scale, along, detail=5, rough=.6, off=0.):
        q = m.new('Mapping'); q.inputs['Scale'].default_value = (1, 1, along); q.inputs['Location'].default_value = (seed + off, off * 1.7, off * .3); L(place.outputs[0], q.inputs[0])
        n = m.new('TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; L(q.outputs[0], n.inputs['Vector']); return n.outputs[0]

    # 年轮：横着的位置被长波纹推歪，再取一圈圈；近看是一道道疏密不匀的山形纹
    axis = m.new('SeparateXYZ'); L(place.outputs[0], axis.inputs[0])
    across = op('ADD', op('MULTIPLY', axis.outputs[0], 1.), op('MULTIPLY', axis.outputs[1], .55))
    bent = op('ADD', across, op('MULTIPLY', op('SUBTRACT', noise(1.05, .085, 3, .5), .5), .80))
    turn = op('MULTIPLY', bent, 15.); saw = op('FRACT', turn); late = step(saw, .15, .92)                 # 一圈里从浅慢慢变深，到头忽然断开：早材、晚材
    ring = op('MULTIPLY', late, step(saw, 1., .93))
    fibre = noise(46, .022, 6, .62, 3.); fine = noise(120, .016, 3, .55, 7.); pore = step(noise(95, .028, 2, .5, 11.), .655, .72)
    broad = noise(1.6, .22, 5, .62, 17.)

    figure = op('ADD', op('MULTIPLY', ring, .27), op('ADD', op('MULTIPLY', fibre, .74), op('MULTIPLY', fine, .34)))              # 大约 .3 到 1.1
    crackline = op('ABSOLUTE', op('SUBTRACT', noise(2.6, .045, 4, .55, 23.), .5)); crack = op('MULTIPLY', step(crackline, .0052, .0012), step(noise(.8, .30, 2, .5, 29.), .54, .64))

    # 哪里磨掉了漆：棱角、挨着地的一截、手常碰的几片；边上碎成一丝丝，顺着木纹
    bevel = m.new('Bevel', samples=6); bevel.inputs['Radius'].default_value = edge
    facing = m.new('VectorMath', operation='DOT_PRODUCT'); L(bevel.outputs[0], facing.inputs[0]); L(where.outputs['Normal'], facing.inputs[1]); rim = step(facing.outputs['Value'], .985, .86)
    rub = op('ADD', op('MULTIPLY', rim, .62), op('MULTIPLY', step(broad, .50, .78), .50))
    bare = step(op('ADD', rub, op('MULTIPLY', op('SUBTRACT', figure, .66), 1.5)), .92 - worn * .66, 1.16 - worn * .66)

    coat = m.ramp(op('ADD', op('MULTIPLY', op('SUBTRACT', figure, .66), 1.15 * grain), op('ADD', .42, op('MULTIPLY', op('SUBTRACT', broad, .5), .55)), clamp=True), (.05, tone[0]), (.45, tone[1]), (.95, tone[2]))
    wood = m.ramp(op('MULTIPLY', figure, .85, clamp=True), (.22, under[0]), (.85, under[1]))
    mix = m.new('Mix', data_type='RGBA'); L(bare, mix.inputs[0]); L(coat, mix.inputs[6]); L(wood, mix.inputs[7])
    dark = m.new('Mix', data_type='RGBA', blend_type='MULTIPLY'); L(op('MAXIMUM', op('MULTIPLY', crack, .92), op('MULTIPLY', pore, .5 * grain)), dark.inputs[0]); L(mix.outputs[2], dark.inputs[6]); dark.inputs[7].default_value = lin('#14100c')

    b = m.new('BsdfPrincipled'); L(dark.outputs[2], b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = .5
    L(op('ADD', op('ADD', gloss, op('MULTIPLY', bare, .30)), op('ADD', op('MULTIPLY', op('SUBTRACT', fibre, .5), .34), op('MULTIPLY', op('SUBTRACT', broad, .5), .22)), clamp=True), b.inputs['Roughness'])
    L(op('MULTIPLY', op('SUBTRACT', 1., bare), .28), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .20
    height = op('SUBTRACT', op('ADD', op('MULTIPLY', figure, .55 * grain), op('MULTIPLY', bare, -.35)), op('ADD', op('MULTIPLY', crack, 2.6), op('MULTIPLY', pore, .45)))
    m.bump(height, .0075, b); L(b.outputs[0], m.out.inputs[0]); return m.m


def scroll_paper(Mat, lin):
    """卷起来的纸：侧面有卷边的细线，圆头看得见一层层"""
    m = Mat('卷'); L = m.link; c = m.new('TexCoord'); sep = m.new('SeparateXYZ'); L(c.outputs['Object'], sep.inputs[0])
    far = m.new('Math', operation='SQRT'); s = m.new('Math', operation='ADD'); parts = []
    for i in (0, 1): q = m.new('Math', operation='MULTIPLY'); L(sep.outputs[i], q.inputs[0]); L(sep.outputs[i], q.inputs[1]); L(q.outputs[0], s.inputs[i])
    L(s.outputs[0], far.inputs[0]); k = m.new('Math', operation='MULTIPLY'); k.inputs[1].default_value = 330; L(far.outputs[0], k.inputs[0]); w = m.new('Math', operation='SINE'); L(k.outputs[0], w.inputs[0])
    layers = m.ramp(m.new('MapRange').outputs[0], (0, '#000000'), (1, '#ffffff')); rng = layers.node.inputs[0].links[0].from_node; L(w.outputs[0], rng.inputs[0]); rng.inputs[1].default_value = -1
    old = m.ramp(m.tex(3.4, 6, .62), (.28, '#4a3d29'), (.52, '#7d6c4e'), (.78, '#a08d69'))
    dark = m.new('Mix', data_type='RGBA', blend_type='MULTIPLY'); dark.inputs[0].default_value = .42; L(old, dark.inputs[6]); L(layers, dark.inputs[7])
    b = m.new('BsdfPrincipled'); L(dark.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; b.inputs['Specular IOR Level'].default_value = .25; m.bump(w.outputs[0], .0025, b); L(b.outputs[0], m.out.inputs[0]); return m.m


class Joinery:
    """at、U 是 hall.py 的换算；floor、top 是地面和看不见的顶"""

    def __init__(self, Mat, lin, col, at, U, floor, top):
        self.at, self.U, self.floor, self.top = at, U, floor, top
        self.group = bpy.data.collections.new('木作'); col.children.link(self.group); self.rnd = random.Random(8)
        self.shaft = lacquer(Mat, lin, '柱', .42)
        self.panel = lacquer(Mat, lin, '柱面', .30, tone=('#090b0d', '#14181b', '#22282c'), gloss=.34, seed=5., grain=1.1)
        self.post = lacquer(Mat, lin, '方棱', .62, tone=('#101213', '#232627', '#3a3d3c'), gloss=.36, seed=9.)
        self.foot = lacquer(Mat, lin, '柱脚', .66, tone=('#0c0d0e', '#1a1c1d', '#2e3131'), gloss=.42, seed=13., edge=.036)
        self.sill = lacquer(Mat, lin, '矮座', .72, tone=('#0c0d0e', '#1a1c1d', '#2e3131'), gloss=.42, seed=15., edge=.036, lie=True)
        self.deep = lacquer(Mat, lin, '缝里', .1, tone=('#040505', '#08090a', '#0d0f10'), gloss=.6, seed=17.)
        self.board = lacquer(Mat, lin, '层板', .95, tone=('#1a120b', '#2c1d11', '#40291a'), under=('#2b1a0e', '#7a5230'), gloss=.46, seed=23., lie=True); self.shelf = lacquer(Mat, lin, '架', .95, tone=('#1a120b', '#2c1d11', '#40291a'), under=('#2b1a0e', '#7a5230'), gloss=.46, seed=21.)
        self.strap = lacquer(Mat, lin, '箍', .7, tone=('#1b1712', '#332b20', '#4d4231'), under=('#3a2b1a', '#8a6c45'), gloss=.36, seed=25.)
        self.paper = scroll_paper(Mat, lin); self.core = lacquer(Mat, lin, '卷芯', .9, under=('#26170b', '#5c3d22'), seed=29.)

    def add(self, name, v, f, mat, bevel=0., smooth=False):
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat); me.update(); o = bpy.data.objects.new(name, me); o.pass_index = INDEX; self.group.objects.link(o)
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(f)); me.set_sharp_from_angle(angle=math.radians(34))
        if bevel: b = o.modifiers.new('倒角', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(25); b.harden_normals = False
        return o

    def prism(self, name, outline, a, b, mat, flat='z', bevel=.012, smooth=False):
        """一圈轮廓拉直了。flat='z'：轮廓在 (x, y)，从高 a 到高 b；flat='y'：轮廓在 (x, z)，从 y=a 到 y=b"""
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(outline, outline[1:] + outline[:1])); outline = outline if (area > 0) == (flat == 'z') else outline[::-1]; n = len(outline)
        v = [(x, y, a) for x, y in outline] + [(x, y, b) for x, y in outline] if flat == 'z' else [(x, a, z) for x, z in outline] + [(x, b, z) for x, z in outline]
        return self.add(name, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, bevel, smooth)

    def box(self, name, x0, x1, y0, y1, z0, z1, mat, bevel=.012): return self.prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, 'z', bevel)

    def pillar(self, X, z, wide, deep, side, parts):
        """X 是朝厅里那条边，往外 wide 个底稿像素。parts 从里往外：(哪种, 占几成宽)；方 = 方棱，束 = 一束细圆棱，板 = 宽平板，缝 = 深缝"""
        x, y, _ = self.at(X, 0, z); w = wide * z / self.U; go = lambda t: x + side * w * t; t = 0.; low = self.floor + 1.18
        self.box('柱身', *sorted((go(.004), go(1))), y + .10, y + deep, low - .1, self.top, self.deep, 0)
        for kind, share in parts:
            a, b = t, t + share; t = b
            if kind == '方': self.box('方棱', *sorted((go(a), go(b))), y - .10, y + .3, low, self.top, self.post, .014)
            elif kind == '板':
                self.box('平板', *sorted((go(a), go(b))), y - .012, y + .3, low, self.top, self.panel, .010)
            elif kind == '束':                                                                # 粗细相间的圆棱，像一把扎起来的木条
                share_of = [1.0, .42, .42, 1.25, .42, .75, .42, .42, 1.0][:max(3, min(9, round((b - a) * w / .055)))]; total = sum(share_of); s = a
                for r in share_of:
                    e = s + (b - a) * r / total; p, q = sorted((go(s), go(e))); half = (q - p) / 2; out = min(half * .95, .05) * (1.25 if r > .9 else .9); s = e; c = (p + q) / 2
                    self.prism('圆棱', [(p + half * .06, y + .16)] + [(c - half * .94 * math.cos(math.pi * k / 10), y + .02 - out * math.sin(math.pi * k / 10)) for k in range(11)] + [(q - half * .06, y + .16)], low, self.top, self.shaft, 'z', 0, True)
        self.foot_of(go, x, w, y, deep, side)

    def foot_of(self, go, x, w, y, deep, side):
        """柱脚：上半截四块竖料，中间一道深缝；下半截往外撇，斜着拼；最底下一块矮座。外形的宽窄高低和原来那三级一样"""
        F = self.floor; out = lambda t, o: x + side * (w * t) + (-side if t < .5 else side) * o                                     # t 0 是里边，1 是外边；o 往外多出多少
        self.box('脚芯', *sorted((out(0, .10), out(1, .10))), y - .10, y + deep, F, F + 1.22, self.deep, 0)
        top, waist, bottom = F + 1.235, F + .60, F + .17; Y0, Y1 = y - .30, y + deep
        n = max(1, round(w / 1.15))                                                                                             # 宽的柱脚多拼几组，每组的样子不变
        for g in range(n):
            a, b = g / n, (g + 1) / n; T = lambda s: a + (b - a) * s; first, last = g == 0, g == n - 1; lo, hi = (.15 if first else -.012), (.15 if last else -.012); wide_lo, wide_hi = (.40 if first else -.012), (.40 if last else -.012); X = lambda s, o=0.: out(T(s), o) if s in (0, 1) else x + side * w * T(s)
            up = [((0, lo), .20), (.215, .405), (.595, .785), (.80, (1, hi))]; at_ = lambda q: X(*q) if isinstance(q, tuple) else X(q)
            for i, (p, q) in enumerate(up):
                p0, q0 = at_(p), at_(q); cut = .07 * side; tall = top - (.0 if i in (0, 3) else .05)
                shape = [(p0, waist), (q0, waist), (q0, tall), (p0, tall)]
                if i == 1: shape = [(p0, waist), (q0 - cut * 1.3, waist), (q0, waist + .16), (q0, tall - .1), (q0 - cut, tall), (p0, tall)]
                if i == 2: shape = [(p0 + cut * 1.3, waist), (q0, waist), (q0, tall), (p0 + cut, tall), (p0, tall - .1), (p0, waist + .16)]
                self.prism('脚上', shape, Y0 + (.0 if i in (0, 3) else .02), Y1, self.foot, 'y', .014)
            for i, (s0, s1, e0, e1) in enumerate((((0, lo), .20, (0, wide_lo), .11), (.215, .43, .125, .47), (.57, .785, .53, .875), (.80, (1, hi), .89, (1, wide_hi)))):
                p, q, r, s = map(at_, (s0, s1, e1, e0)); self.prism('脚下', [(p, waist - .018), (q, waist - .018), (r, bottom), (s, bottom)], Y0 - .03, Y1, self.foot, 'y', .014)
        self.box('座', *sorted((out(0, .46), out(1, .46))), y - .60, y + deep, F, F + .155, self.sill, .016)

    def shelves(self, X0, X1, z, deep=1.6, post=0):
        """卷轴架。post 不是 0：外边立一根褐色木柱（宽几个底稿像素），隔一段箍一道"""
        rnd = self.rnd; F = self.floor; x0, y, _ = self.at(X0, 0, z); x1 = self.at(X1, 0, z)[0]; step = 1.15; h = F + .9
        self.box('架背', x0 - (1.6 if X1 < 400 else 0), x1 + (1.6 if X1 > 400 else 0), y + deep, y + deep + .2, F, self.top, self.shelf, 0)
        if post:
            w = post * z / self.U; self.box('架柱', x1 - w, x1, y - .16, y + .4, F, self.top, self.shelf, .014); self.box('架柱棱', x1 - w - .035, x1 - w, y - .06, y + .4, F, self.top, self.shelf, .008); k = F + 1.55
            while k < self.top: self.box('箍', x1 - w - .05, x1 + .02, y - .20, y + .3, k, k + .30, self.strap, .016); k += 1.9
            x1 -= w
        while h < 15:
            self.box('层板', x0, x1, y, y + deep, h - .055, h + .045, self.board, .010); self.box('层板口', x0, x1, y - .03, y, h - .075, h + .06, self.board, .008); x = x0 + .16
            while x < x1 - .15:
                n = rnd.choice((1, 2, 2, 3, 3)); rad = rnd.uniform(.12, .16)
                for j in range(n):
                    if rnd.random() < .12: continue
                    where = (x + rnd.uniform(-.012, .012), y + deep * .45 + rnd.uniform(-.12, .1), h + .045 + rad + j * rad * 1.9)
                    self.roll(where, rad, deep * .8, self.paper, 28, .010); self.roll((where[0], where[1] - deep * .4 - .03, where[2]), rad * .30, .12, self.core, 16, .008)
                    self.roll((where[0], where[1] - deep * .22, where[2]), rad * 1.02, .035, self.core, 28, 0)               # 扎卷子的带子
                x += rad * 2.12
            h += step

    def roll(self, where, radius, depth, mat, sides, bevel):
        bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=depth, location=where, rotation=(math.pi / 2, 0, self.rnd.uniform(0, 6.28) * 0)); o = bpy.context.object; o.data.materials.append(mat); o.pass_index = INDEX
        for c in list(o.users_collection): c.objects.unlink(o)
        self.group.objects.link(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
        if bevel: b = o.modifiers.new('倒角', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
