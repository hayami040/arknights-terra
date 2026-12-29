"""罗德岛本舰的船身（上）、履带底盘（底）、合着的整艘（合）、履带下面的沙地（地）。造型从近景那艘船的模型取（art/near/rhodes/city_ship.py，只读），这里换料子、打灯、切出舰桥、补断面和甲板上的小件。
灯分几路各拍一遍（月、一、二、常、橙），hull_mix.py 再按倍数合起来：选中时亮哪一块、关灯时剩多少、履带呼吸多亮，改倍数就行，不用重拍。
  月 天光和冷白的侧光    一 舰桥那块的灯（甲板中段的泛光灯、地灯，切开的舰桥里面）    二 S.W.E.E.P. 那块（船尾）    常 黄柱、侧墙灯    橙 履带缝里的光"""
import bmesh, bpy, math, random
from mathutils import Vector, noise
import citykit, city_ship as C
import kit
from kit import B, Sh, lin, material, poly, U
SHOTS = {'上': '月一二常', '底': '月橙', '合': '月一二常橙', '地': '月橙'}
OPEN = (-.100, .300, -.42, -.150, .262, .350)                     # 左舷切开的口子：舰桥。x、y、z 从到
GLOW = {}                                                          # 会发光的料子：{(材质, 路): 原来的强度}
BEACON = [(-.327, -.366, .4622), (.986, .220, .5062), (.845, .042, .5732), (.905, -.286, .5232), (-.418, .338, .5631)]          # 红色航标灯的灯罩中心。图里是暗的，网页让它们慢闪

MARK = (-.2985, -.2205, .2915, .3665)                              # 左舷墙上漆的塔楼徽记：x、z 从到。官方“夜幕”场景里舱楼墙上就漆着一个；漆在这一段是自己定的（旁边是亮着的舰桥，两盏墙灯照着，也没有人和名字挡住）
BOARD = (-.3170, -.2020, .2850, .3725, -.3745)                     # 徽记漆在一块铆上去的平钢板上：这段墙有横沟、有管子，直接漆会把塔楼切碎。x、z 从到，板面的 y
import pathlib
# ---------- 漆 ----------
def marked(s, c, z, x, y):
    """浅色漆刷的徽记：用坐标贴上去，板缝、凹凸照样在，磨掉一些"""
    x0, x1, z0, z1 = MARK; T = s.t.nodes.new('ShaderNodeTexImage'); T.image = bpy.data.images.load(str(pathlib.Path(__file__).parent/'mark.png'), check_existing=True); T.image.colorspace_settings.name = 'Non-Color'; T.extension = 'CLIP'; T.interpolation = 'Cubic'
    s.t.links.new(s.n('CombineXYZ', 0, X=s.ramp(x, x0, x1, 0., 1.), Y=s.ramp(z, z0, z1, 0., 1.)), T.inputs[0])
    inside = s.math('MULTIPLY', s.math('MULTIPLY', s.math('GREATER_THAN', x, x0), s.math('LESS_THAN', x, x1)), s.math('MULTIPLY', s.math('GREATER_THAN', z, z0), s.math('LESS_THAN', z, z1))); wall = s.math('MULTIPLY', s.math('LESS_THAN', y, -.335), inside)
    left = s.math('MULTIPLY', s.ramp(s.noise(115., 6., None, .72), .60, .66, 1., .25), s.ramp(s.noise(28., 4.), .35, .65, .80, 1.)); return s.mix(s.math('MULTIPLY', s.math('MULTIPLY', T.outputs[0], wall), left), c, '#c9c6b8')
def coat(name, colour, rough=.58, panel=None, streak=.55, chip=.35, bare='#8d8b82', edge=.7, mud=0., metal=0., wet=0., dirt=.6, var=.05, r=.0012, mark=False):
    """露天的旧漆：板与板深浅不同、棱上磨白、掉漆露底、雨水往下淌的痕、缝里积灰；mud 是下半截沾的沙，wet 是积过水的地方反光"""
    s = Sh(name); x, y, z = s.xyz(); q = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(s.geo.outputs['Normal'], q.inputs[0]); up = s.math('GREATER_THAN', s.math('ABSOLUTE', q.outputs[2]), .6); bow = s.math('GREATER_THAN', s.math('ABSOLUTE', q.outputs[0]), .7)
    pick = lambda f, a, b: s.math('ADD', s.math('MULTIPLY', a, f), s.math('MULTIPLY', b, s.math('SUBTRACT', 1., f)))
    c = s.times(colour, s.ramp(s.noise(7., 6., None, .62), .3, .7, .82, 1.12)); c = s.times(c, s.ramp(s.noise(95., 4.), .3, .7, .88, 1.09)); c = s.times(c, s.ramp(s.geo.outputs['Random Per Island'], 0., 1., 1-var, 1+var))
    if panel:
        T = s.t.nodes.new('ShaderNodeTexBrick'); T.offset = .43; T.squash = 1.6; T.squash_frequency = 3
        for a, b in (('Vector', s.n('CombineXYZ', 0, X=pick(bow, y, x), Y=pick(up, y, z))), ('Scale', 1.), ('Mortar Size', .0007), ('Mortar Smooth', .1), ('Bias', 0.), ('Brick Width', panel[0]), ('Row Height', panel[1]), ('Color1', (.80,)*3+(1,)), ('Color2', (1.14,)*3+(1,)), ('Mortar', (.42,)*3+(1,))): s.put(T.inputs[a], b)
        c = s.mix(1., c, T.outputs[0], 'MULTIPLY')
    if streak:
        side = s.math('SUBTRACT', 1., up); n = s.noise(1., 5., (105., 105., 7.), .62); m = s.math('MULTIPLY', s.ramp(n, .50, .70, 0., streak), side, clamp=True); c = s.mix(m, c, '#241f1b'); n2 = s.noise(1., 4., (150., 150., 11.), .6); c = s.mix(s.math('MULTIPLY', s.ramp(n2, .62, .74, 0., streak*.45), side), c, '#8a7f70')
        c = s.mix(s.math('MULTIPLY', s.ramp(s.noise(13., 6., None, .68), .53, .68, 0., streak*.62), up), c, '#2a2824')
    b, e = s.worn(r, 55.)
    if mark: c = marked(s, c, z, x, y)
    if chip: k = s.ramp(s.noise(130., 5., None, .7), .665-.05*chip, .70-.05*chip, 0., 1.); near = s.ramp(s.noise(16., 3.), .46, .62, .15, 1.); c = s.mix(s.math('MULTIPLY', k, near), c, '#35312d')
    c = s.mix(s.math('MULTIPLY', e, edge), c, bare); c = s.times(c, s.ramp(s.ao(.012), .2, .95, 1-dirt, 1.))
    if mud: c = s.mix(s.math('MULTIPLY', s.ramp(z, -.05, .075, mud, 0.), s.ramp(s.noise(38., 6., None, .65), .34, .62, .25, 1.)), c, '#7d5d3e')
    f = s.ramp(s.noise(42.), .3, .7, max(.08, rough-.12), min(1, rough+.14)); f = s.math('ADD', f, s.math('MULTIPLY', up, .16))
    if wet:                                                       # 湿痕宽、水面窄：先洇暗一圈，中间才是能映出灯的水；顺着船身方向拉长，水往低处聚
        q = s.math('ADD', s.math('MULTIPLY', s.noise(1., 5., (5.2, 10.5, 6.), .55), .72), s.math('MULTIPLY', s.noise(1., 4., (21., 34., 20.), .6), .28)); damp = s.math('MULTIPLY', s.ramp(q, .475, .560, 0., 1.), up); water = s.math('MULTIPLY', s.ramp(q, .545, .580, 0., wet), up)
        c = s.times(c, s.ramp(damp, 0., 1., 1., .56)); f = pick(damp, .34, f); f = pick(water, .075, f)
    s.put(s.p.inputs['Base Color'], c); s.put(s.p.inputs['Roughness'], f); s.put(s.p.inputs['Metallic'], metal); s.put(s.p.inputs['Specular IOR Level'], s.ramp(up, 0., 1., .5, .22)); s.put(s.p.inputs['Normal'], b); return s.m
def shine(name, colour, power, group):
    m = kit.glow(name, colour, power); GLOW[m, group] = power; return m
def ink(name):
    """柱子上的黑字：掉漆的地方露出底下的黄"""
    s = Sh(name); t = s.ramp(s.noise(120., 5., None, .7), .60, .64, 0., .85); s.put(s.p.inputs['Base Color'], s.mix(t, '#0d0d0c', '#7d5c1d')); s.put(s.p.inputs['Roughness'], .8); return s.m
MINE = {
    'roof': lambda n: coat(n, '#6f6a60', .56, (.052, .036), .75, .5), 'roof2': lambda n: coat(n, '#635f57', .58, (.040, .030), .75, .5), 'roofs': lambda n: coat(n, '#4a4741', .7, streak=.3, chip=0), 'rim': lambda n: coat(n, '#6a665d', .56, (.060, .033), .75, .45), 'rim2': lambda n: coat(n, '#5d5a54', .58, (.048, .030), .7, .45),
    'edge': lambda n: coat(n, '#77736a', .5, None, .4, .9, '#a7a398', .8), 'edge2': lambda n: coat(n, '#5b5f61', .5, None, .4, .7, '#8f9391', .7), 'edged': lambda n: coat(n, '#434a4e', .5, None, .4, .6, '#7b8182', .7),
    'deck': lambda n: coat(n, '#4d4f4b', .48, (.070, .046), .7, .5, wet=.8), 'deck2': lambda n: coat(n, '#43453f', .5, (.044, .032), .7, .5, wet=.9), 'deck3': lambda n: coat(n, '#554c41', .52, (.040, .034), .7, .6, wet=.8), 'grid': lambda n: coat(n, '#6b655a', .6, None, .5, .5, var=.16), 'grid2': lambda n: coat(n, '#575249', .62, None, .5, .5, var=.16), 'seam': lambda n: coat(n, '#282a29', .8, streak=.2, chip=0, edge=0), 'seaml': lambda n: coat(n, '#5c5d57', .7, streak=.3, chip=.4),
    'board': lambda n: coat(n, '#4b4e4f', .56, None, .7, .5, mark=True), 'hull': lambda n: coat(n, '#565758', .54, (.046, .024), .95, .6), 'hull2': lambda n: coat(n, '#474a4c', .56, (.034, .020), .9, .6), 'deep': lambda n: coat(n, '#33373a', .6, None, .7, .4), 'dark': lambda n: coat(n, '#2f3539', .54, None, .6, .5, '#6d7475'), 'black': lambda n: coat(n, '#181a1b', .6, None, .4, .3, '#4e5354', .5), 'void': lambda n: coat(n, '#090b0c', .9, streak=0, chip=0, edge=0, dirt=0),
    'track': lambda n: coat(n, '#24272a', .7, None, .3, .4, '#6b6a64', .5, .9), 'shoe': lambda n: coat(n, '#3b3e3f', .5, None, .3, .5, '#9b978c', .9, .9, .35), 'road': lambda n: coat(n, '#33373a', .6, (.09, .05), .5, .4, wet=.9), 'road2': lambda n: coat(n, '#2b2f32', .62, (.07, .05), .5, .4, wet=.8),
    'yellow': lambda n: coat(n, '#c58f22', .46, None, .85, 1.0, '#6b655a', .85), 'worn': lambda n: coat(n, '#7d5f28', .62, None, .6, .9, '#6b655a', .8), 'ink': ink, 'rust': lambda n: coat(n, '#6b4630', .75, (.03, .02), .7, .8), 'rustd': lambda n: coat(n, '#3a3026', .8, None, .6, .4), 'crate': lambda n: coat(n, '#8d5b28', .66, None, .5, .7, '#b09a7a', .6, var=.18),
    'white': lambda n: coat(n, '#a9a89f', .5, None, .7, .5, '#c9c7bd', .3), 'pale': lambda n: coat(n, '#86847b', .55, None, .7, .5, '#b5b2a6', .4), 'line': lambda n: coat(n, '#8d8d86', .6, None, .4, 1.0), 'steel': lambda n: coat(n, '#8a9193', .30, None, .4, .3, '#b9bfc0', .4, metal=.8), 'capped': lambda n: coat(n, '#262c31', .7, (.05, .035), 0, .4, dirt=.7), 'beacon': lambda n: coat(n, '#5a1b14', .25, None, 0, 0, edge=0),
    'lamp': lambda n: shine(n, '#ff9a3c', 3.4, '橙'), 'ember': lambda n: shine(n, '#c0601a', .9, '橙'), 'stern': lambda n: shine(n, '#ffe0b0', 3, '常'), 'dlamp': lambda n: shine(n, '#ff9340', 3, '一'), 'cold': lambda n: shine(n, '#dfe8ff', 2.4, '一'), **{f'red{i}': (lambda n, e=e: shine(n, '#d8401f', e*3, '常')) for i, e in enumerate((.28, .24, .19, .145, .10, .065, .035))},
    'mud_hull2': lambda n: coat(n, '#4a4b49', .6, (.034, .020), .8, .7, mud=.75), 'mud_hull': lambda n: coat(n, '#55554f', .58, (.046, .024), .8, .7, mud=.75), 'mud_dark': lambda n: coat(n, '#2f3437', .56, None, .5, .5, mud=.7), 'mud_deep': lambda n: coat(n, '#303335', .62, None, .5, .4, mud=.6), 'mud_edge2': lambda n: coat(n, '#666661', .52, None, .4, .8, '#a29e92', .8, .6), 'mud_edged': lambda n: coat(n, '#484c4c', .52, None, .4, .7, '#8d8b82', .7, .7),
    'g_way': lambda n: shine(n, '#ff8f33', 5, '一'), 'g_flood': lambda n: shine(n, '#dfeaff', 7, '一'), 'g_flood2': lambda n: shine(n, '#dfeaff', 7, '二'), 'g_way2': lambda n: shine(n, '#ff8f33', 5, '二'), 'g_wall': lambda n: shine(n, '#ffd9a4', 10, '常'), 'g_pill': lambda n: shine(n, '#ffc56a', 12, '常'),
}
def paintof(key, low=False):
    key = 'mud_'+key if low and 'mud_'+key in MINE else key; return bpy.data.materials.get('船_'+key) or MINE[key]('船_'+key)

# ---------- 出网格 ----------
def put(coll, name, V, F, m, lo=None, hi=None, hole=None, cap=None):
    """按高度切开；hole 是挖掉的一块；cap 给切口封一个断面"""
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); b = bmesh.new(); b.from_mesh(me); every = lambda: b.verts[:]+b.edges[:]+b.faces[:]
    for z, side in ((lo, 1), (hi, -1)):
        if z is None: continue
        g = bmesh.ops.bisect_plane(b, geom=every(), plane_co=(0, 0, z), plane_no=(0, 0, side), clear_inner=True)
        if cap and side < 0: f = bmesh.ops.holes_fill(b, edges=[e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge)], sides=0)['faces']; [setattr(q, 'material_index', 1) for q in f]
    if hole:
        x0, x1, y0, y1, z0, z1 = hole
        for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y1, 0), (0, 1, 0)), ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1))): bmesh.ops.bisect_plane(b, geom=every(), plane_co=co, plane_no=no)
        gone = [f for f in b.faces if x0 < (c := f.calc_center_median()).x < x1 and y0 < c.y < y1 and z0 < c.z < z1]; bmesh.ops.delete(b, geom=gone, context='FACES')
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me); b.free(); me.materials.append(m)
    if cap: me.materials.append(cap)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); return o
def ship(coll, tag, funcs, lo=None, hi=None, hole=None, low=False):
    m = citykit.M(); k = C.Kit(m)
    for f in funcs: getattr(C, f)(k)
    return [put(coll, f'{tag}_{key}', V, F, paintof(key, low), lo, hi, hole, paintof('capped') if low and hi else None) for key, (V, F) in m.d.items()]
def lamp(coll, group, at, colour, watt, size=.005, to=None, wide=None, kind='POINT', cone=70, soft=.6):
    l = bpy.data.lights.new('灯', kind); l.energy = l['底'] = watt; l['路'] = group; l.color = lin(colour); o = bpy.data.objects.new('灯', l); o.location = at; o.visible_camera = False; coll.objects.link(o)
    if kind == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = size, wide or size
    elif kind == 'SUN': l.angle = math.radians(size)
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = math.radians(cone); l.spot_blend = soft
    if to: o.rotation_euler = (Vector(to)-Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    return o
def own(objs, group, mirror=True):
    """kit 出的件：灯归到一路，发光的料子复制一份归到同一路"""
    done = {}
    for o in objs:
        if o.type == 'LIGHT': o.data['底'] = o.data['瓦']; o.data['路'] = group; o.visible_camera = False; o.visible_glossy = mirror; continue          # 灯本身不入画；玻璃前面的灯也不许在玻璃上照出来，不然是一个个白球
        m = o.data.materials[0]; p = m.node_tree.nodes.get('Principled BSDF')
        if p and p.inputs['Emission Strength'].default_value > 0:
            if m not in done: q = done[m] = m.copy(); q.name = m.name+'_'+group; GLOW[q, group] = p.inputs['Emission Strength'].default_value
            o.data.materials[0] = done[m]
    return objs
def raw(seed): b = B(seed); b.st = [(0, 0, 0, 1, 0, 1)]; return b          # 直接按船身坐标放，不换算成米

# ---------- 断面 ----------
def section(b, P, z, th, rib=2.2, seed=1, lamps=True):
    """切开的边：上下两块钢板夹着肋板和管线，和甲板断面（kit.slab）同一种画法。P 是一段段边（船身坐标，朝外的一侧在行进方向右边），z 是上皮高"""
    r = random.Random(seed)
    for (x, y), (X, Y) in P:
        l = math.hypot(X-x, Y-y)/U
        with b.at(x/U, y/U, z/U, math.atan2(Y-y, X-x)):
            b.b('steel', 0, l, -.10, .6, -.22, .02); b.b('cut', 0, l, -.14, -.02, -.10, .0); b.b('wall', 0, l, .20, .6, -th, -.22); b.b('steel2', 0, l, -.06, .6, -th, -th+.22); b.b('cut', 0, l, -.09, -.02, -th+.06, -th+.14); n = max(1, round(l/rib))
            for j in range(n+1): b.c('steel', l*j/n, .10, -th+.2, .16, .36, th-.42)
            [b.tube(k, [(.1, .16, h), (l-.1, .16, h)], q, 6) for k, h, q in (('copper', -.22-(th-.44)*.35, .09), ('grey', -.22-(th-.44)*.72, .07))]
            for j in range(n):
                a = l*(j+.5)/n; k = r.random()
                if k < .22: b.c('grey', a, .06, -th+.3, rib*.5, .22, th-.62)
                elif k < .36: b.c('dark', a, .05, -th+.3, rib*.6, .2, th-.62); [b.c('black', a, -.06, -th+.36+.16*q, rib*.5, .03, .07) for q in range(int((th-.7)/.16))]
                elif lamps and k < .50: b.c('lamp_w', a, .0, -.36, .8, .06, .09)

# ---------- 舰桥 ----------
def slant(b, k, x, y0, y1, z0, z1, w, t, dx=0):
    """斜着的方柱：脚在 (x, y0, z0)，头在 (x+dx, y1, z1)"""
    b.add(k, [(x+i*w/2, y0+j*t/2, z0) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[(x+dx+i*w/2, y1+j*t/2, z1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def desk(b, x, y, z=0, a=0, w=3.4, seats=2):
    """一段操作台：屏上是真画的几行字、一道曲线，不用花纹（花纹放大就是一面砖墙）"""
    r = b.r
    with b.at(x, y, z, a):
        kit.console(b, 0, 0, 0, w, 'scr_bg'); n = int(w/.86)
        for i in range(n):
            q = (i-(n-1)/2)*.84; k = r.random()
            for j in range(3): e = r.uniform(.14, .40); b.b('scr_hi' if j == 0 else 'scr_mid', q-.33, q-.33+e, .180, .194, 1.47-j*.12, 1.52-j*.12)
            if k < .4: b.b('scr_warn', q+.14, q+.32, .180, .194, 1.20, 1.36)
            elif k < .8: [b.b('scr_hi', q+.06+g*.09, q+.11+g*.09, .180, .194, 1.18, 1.18+r.uniform(.06, .26)) for g in range(3)]
        for i in range(seats): kit.chair(b, (i-(seats-1)/2)*1.6, -1.15, r.uniform(-.45, .45), 'white')
def bridge(coll):
    """指挥舰桥（书 6_061 第一张图；官方背景 bg_bridge、bg_rhodesupperdeck）：往外斜的落地窗、橙色斜柱、两层：下层一排排操作台和指挥台，二楼一条带黄栏杆的走廊，楼梯接下来。
    镜头俯视 17 度，口子上沿会挡住里面：深 Y 米的地方，看得见的最高处只有 H-.337*Y。二楼和大屏都照这条线摆，摆深了、摆高了就看不见。"""
    b = B(77); r = b.r; x0, x1, _, y1, z0, z1 = OPEN; W, D, H = (x1-x0)/U, 15.2, (z1-z0-.006)/U; E, F, K = 4.7, 2.62, 8.6          # 二楼的边沿有多深、多高，二楼背墙有多深
    with b.at(x0/U, -.349/U, (z0+.006)/U):
        # 壳：地、背墙、两头的墙、天花
        b.b('f_dark', 0, W, -.1, D, -.45, 0); b.b('steel2', 0, W, K, K+.3, 0, H); [b.b('steel2', x, x+.3, 0, K, 0, H) for x in (0, W-.3)]; b.b('black', 0, W, 1.2, D, H-.12, H); [b.strip('line_o', .6, W-.6, y-.05, y+.05, .02) for y in (1.0, 4.35)]
        for x in (6.2, 12.6, 19.0, 25.4): b.b('lamp_c', x-1.5, x+1.5, .62, .78, .012, .03)                      # 地上的灯带
        # 二楼：楼板、亮边、栏杆、一排操作台、背墙上的屏
        b.b('steel', .3, W-.3, E, K, F-.30, F, 'f_deck'); b.b('cut', .3, W-.3, E-.06, E, F-.16, F-.02); b.b('lamp_c', .8, W-5.4, E-.05, E+.05, F-.37, F-.30); [b.b('dark', x, x+.14, E+.1, K, F-.52, F-.30) for x in [1.2+i*2.4 for i in range(12)]]
        with b.at(0, 0, F): kit.rail(b, [(.4, E+.10), (W-4.3, E+.10)], 1.0, 'yellow', 1.55); kit.rail(b, [(W-2.7, E+.10), (W-.4, E+.10)], 1.0, 'yellow', 1.55)
        [desk(b, 3.0+i*4.7, 6.9, F, 0, 2.6, 0) for i in range(5)]
        for i, k in enumerate(('graph', 'text', 'plan', 'map', 'text')): kit.bigscreen(b, 1.0+i*5.7, 5.9+i*5.7, K-.02, F+.15, F+1.6, k)
        # 楼梯：从二楼下到窗前
        with b.at(W-3.5, 1.2, 0, math.pi/2):
            n = 9; L = E-1.2
            for i in range(n): b.b('steel', i*L/n, (i+1)*L/n, -.75, .75, F*(i+1)/n-.09, F*(i+1)/n); b.b('cut', i*L/n-.01, i*L/n+.05, -.75, .75, F*(i+1)/n-.05, F*(i+1)/n+.01)
            for q in (-.78, .78): b.tube('yellow', [(0, q, 1.0), (L, q, F+1.0)], .055, 5); b.tube('steel', [(0, q, .0), (L, q, F-.05)], .10, 5); [b.tube('yellow', [(i*L/3, q, F*i/3), (i*L/3, q, F*i/3+1.0)], .045, 4) for i in range(4)]
        # 下层：窗前一排面朝窗的操作台，后面一排；中间高起一级的指挥台
        [desk(b, x, 2.35, 0, math.pi, 3.2, 0) for x in (2.6, 7.6, 24.0)]; [desk(b, x, 3.55, 0, 0, 3.2, 2) for x in (4.9, 22.4)]; [kit.chair(b, x+q, 3.35, math.pi+r.uniform(-.4, .4), 'white') for x in (2.6, 7.6) for q in (-.8, .8)]
        m = W*.47
        with b.at(m, 2.75):
            b.cy('steel', 0, 0, 3.0, 0, .20, 40, 1., 'f_hall'); b.tube('lamp_c', [(3.0*math.cos(h), 3.0*math.sin(h), .12) for h in (i*math.pi/20 for i in range(40))], .045, 5, True); b.cy('steel2', 0, 0, 1.55, .20, .95, 28, .84); b.cy('black', 0, 0, 1.62, .95, 1.05, 32); b.cy('scr_bg', 0, 0, 1.48, 1.05, 1.07, 32)
            P = [(-.67, -.35), (.60, -.35), (.60, -.41), (.93, -.41), (.93, .37), (.62, .37), (.62, .42), (-.67, .42), (-.67, .144), (-.27, .144), (-.27, -.083), (-.67, -.083)]; q = [((x-.13)*1.42, y*1.5) for x, y in P]          # 台面上亮着这艘船自己的平面图
            for z, k, w in ((1.10, 'scr_hi', .035), (1.34, 'scr_mid', .022), (1.56, 'scr_mid', .022)): b.tube(k, [(x, y, z) for x, y in q], w, 4, True)
            b.tube('scr_mid', [(1.36*math.cos(h), 1.36*math.sin(h), 1.09) for h in (i*math.pi/16 for i in range(32))], .022, 4, True); b.c('scr_warn', .5, -.1, 1.10, .14, .14, .5)
            [kit.chair(b, 2.25*math.cos(h), 2.25*math.sin(h)+0, h+math.pi/2, 'white') for h in (.15, 2.95)]
        b.spot('#6fd6ea', .030, m, 2.3, 2.3, .6)
        # 吊着的两组大屏（bg_bridge）：挂在天花的杆子上，朝着窗
        for x, k in ((W*.285, ('map', 'graph', 'text')), (W*.665, ('plan', 'text', 'graph'))):
            [b.tube('dark', [(x+q, 3.55, H-.12), (x+q, 3.55, 4.4)], .06, 5) for q in (-1.2, 1.2)]; kit.bigscreen(b, x-1.7, x+1.7, 3.45, 3.05, 4.65, k[0]); kit.bigscreen(b, x-1.7, x-.10, 3.45, 2.05, 2.85, k[1]); kit.bigscreen(b, x+.10, x+1.7, 3.45, 2.05, 2.85, k[2]); b.lamp('#7fdcf2', .020, x, 2.6, 3.2, 3.0, .8)
        # 右头整面墙的态势图，左头一排机柜
        with b.at(W-.34, 2.55, 0, -math.pi/2): kit.bigscreen(b, -1.9, 1.9, 0, 2.9, 5.1, 'map'); [kit.server(b, -1.6+i*.85, -.15, 0, .8, 2.3) for i in range(5)]
        # 橙色斜柱：柱脚在里、柱头往外；二楼底下再斜撑一根
        for i in range(5):
            x = 3.2+i*6.4; slant(b, 'orange', x, 2.0, -.15, 0, H, .78, .9, .9); slant(b, 'steel2', x-.44, 2.15, .0, 0, H, .10, .8, .9); slant(b, 'steel2', x+.44, 2.15, .0, 0, H, .10, .8, .9); b.c('dark', x, 2.0, 0, 1.3, 1.5, .25); i < 4 and slant(b, 'orange', x+2.6, 6.2, E+.2, 0, F-.3, .30, .36)
        # 落地窗：细框，上面往外探
        f = lambda z: -.10-.42*z/H; n = 10
        for i in range(n+1): x = W*i/n; slant(b, 'steel', x, f(0), f(H), 0, H, .10, .14)
        for z in (.05, 3.5, H-.08): b.b('steel', 0, W, f(z)-.06, f(z)+.06, z-.04, z+.05)
        b.add('pane', [(0, f(0), 0), (W, f(0), 0), (W, f(H), H), (0, f(H), H)], [(0, 1, 2, 3)])
        # 光：窗前天花上几条冷白灯，二楼和楼板底下各一排，柱子上暖一点
        for x in (5, 12, 20, 27): b.b('lamp_c', x-1.7, x+1.7, 2.6, 2.84, H-.2, H-.13); b.lamp('#d9ecff', .058, x, 2.7, H-.3, 3.4, .8); b.lamp('#ffd9a8', .022, x, 7.0, F+2.4, 3.4, .8); b.lamp('#cfe8ff', .022, x, 6.2, F-.5, 3.4, .6)
        [b.spot('#ffd9b0', .034, 1.0+i*6.4, -1.5, 3.4, .5) for i in range(5)]
        # 口子四边的断面
        b.b('steel', -.5, 0, -.5, .5, -.6, H+.3); b.b('cut', -.5, 0, -.58, -.5, -.6, H+.3); b.b('steel', W, W+.5, -.5, .5, -.6, H+.3); b.b('cut', W, W+.5, -.58, -.5, -.6, H+.3); b.b('cut', -.5, W+.5, -.62, -.50, H, H+.22); b.b('haz', 0, W, -.60, -.50, H+.24, H+.52)
    section(b, [((x0-.005, -.356), (x1+.005, -.356))], z0+.004, 1.0, 2.2, 5)
    return own(b.finish(coll, '舰桥_'), '一', False)

# ---------- 甲板上 ----------
def topside(coll):
    """泛光灯、一排排地灯、侧墙灯、航标灯的灯罩；停机坪上的飞行器和无人机"""
    o = []; Z = C.ZD; G = {}
    def L(*a, **k): o.append(lamp(coll, *a, **k))
    def bit(k, x, y, z, w, d, h, a=0): G.setdefault(k, raw(1)).c('q', x, y, z, w, d, h, a)
    for x in [-.235+.0595*i for i in range(12)]:                  # 沿甲板两道白线的地灯（bg_49_g15：一串暖光往远处排过去）
        for y in (-.0815, .0735): bit('dark', x, y, Z, .0066, .0066, .0018); bit('g_way', x, y, Z+.0018, .0034, .0034, .0014); L('一', (x, y, Z+.009), '#ff9c45', .0040, .003)
    for x, y, tx, ty, g in ((-.262, -.262, -.10, -.10, '一'), (.140, -.272, .10, -.06, '一'), (.440, -.215, .30, -.03, '一'), (-.20, .330, -.08, .12, '一'), (.150, .262, .10, .10, '一'), (.420, .236, .28, .13, '一'), (.500, -.165, .62, -.30, '二'), (.905, -.115, .80, -.25, '二'), (.600, .165, .66, .02, '二'), (.708, .06, .60, 0, '二')):
        z = Z if g == '一' else (.372 if y < -.1 else .43); h = .052 if g == '一' else .040; d = math.atan2(ty-y, tx-x)
        bit('dark', x, y, z, .008, .008, .004); bit('edged', x, y, z, .0030, .0030, h); bit('dark', x, y, z+h, .005, .012, .007, d); bit('g_flood' if g == '一' else 'g_flood2', x+.0030*math.cos(d), y+.0030*math.sin(d), z+h+.0015, .0012, .0100, .0040, d)
        L(g, (x+.007*math.cos(d), y+.007*math.sin(d), z+h+.004), '#dfeaff', .75 if g == '一' else .50, .006, (tx, ty, z), kind='SPOT', cone=112, soft=.9)
    for x, y in ((.60, -.285), (.70, -.285), (.80, -.285), (.88, -.27), (.61, -.12), (.72, -.12), (.84, -.12)): bit('dark', x, y, .372, .0066, .0066, .0018); bit('g_way2', x, y, .3738, .0034, .0034, .0014); L('二', (x, y, .381), '#ff9c45', .0040, .003)
    for x in (-.69, -.60, -.50, -.40, -.15, .335, .415, .50): bit('dark', x, -.3685, .366, .012, .010, .005); bit('g_wall', x, -.3695, .3645, .009, .006, .0016); L('常', (x, -.373, .362), '#ffd9a4', .055, .004, (x, -.352, .28), kind='SPOT', cone=120, soft=.8)
    for x in (.60, .68, .76, .84, .905): bit('dark', x, -.346, .355, .012, .010, .005); bit('g_wall', x, -.347, .3535, .009, .006, .0016); L('常', (x, -.351, .351), '#ffd9a4', .045, .004, (x, -.330, .27), kind='SPOT', cone=120, soft=.8)
    # 徽记的底板：四边压条、一圈铆钉，上沿两盏灯往下照着
    x0, x1, z0, z1, f = BOARD; bit('board', (x0+x1)/2, f+.003, z0, x1-x0, .006, z1-z0); [bit('edge2', (x0+x1)/2, f-.0004, z, x1-x0+.002, .006, .0022) for z in (z0-.001, z1-.001)]; [bit('edge2', x, f-.0004, z0, .0022, .006, z1-z0) for x in (x0, x1)]
    [bit('edge', x0+.005+i*(x1-x0-.010)/7, f-.0008, z, .0022, .0016, .0022) for i in range(8) for z in (z0+.0036, z1-.0060)]; [bit('edge', x, f-.0008, z0+.0036+i*(z1-z0-.0096)/5, .0022, .0016, .0022) for i in range(1, 5) for x in (x0+.005, x1-.005)]
    for x in (-.286, -.233): bit('dark', x, f-.0055, z1+.0030, .012, .012, .005); bit('g_wall', x, f-.0075, z1+.0014, .009, .006, .0016); L('常', (x, f-.0110, z1-.0005), '#ffe6c4', .060, .004, (x, f+.002, z0+.010), kind='SPOT', cone=125, soft=.8)
    for x, y, z in BEACON: bit('dark', x, y, z-.0042, .008, .008, .0014); bit('beacon', x, y, z-.0028, .0056, .0056, .0056); bit('dark', x, y, z+.0028, .0066, .0066, .0012)
    for i in range(8): a = i*math.pi/4+.2; x, y = C.PX+.0665*math.cos(a), C.PY+.0665*math.sin(a); bit('g_pill', x, y, .176, .007, .007, .0022, a); L('常', (x, y, .182), '#ffb95a', .32, .004, (C.PX+.050*math.cos(a), C.PY+.050*math.sin(a), .42), kind='SPOT', cone=70, soft=1.)
    for k, q in G.items(): o.append(put(coll, '灯具_'+k, *q.d['q'], paintof(k)))
    b = B(5)
    with b.at(.2565/U, .1430/U, (Z+.0042)/U): kit.aircraft(b, .027/U, 0, .42, .40)
    with b.at(0, 0, Z/U): kit.container(b, .415/U, .012/U, math.pi/2, 2.2, 1.0, .9); kit.container(b, .432/U, .012/U, math.pi/2, 2.2, 1.0, .9)
    return o+own(b.finish(coll, '停机坪_'), '一')
HEM = [((-.754, .424), (-.754, .166)), ((-.754, -.106), (-.754, -.320)), ((-.754, -.320), (-.718, -.357)), ((-.718, -.357), (OPEN[0]-.006, -.357)), ((OPEN[1]+.006, -.357), (.549, -.357)), ((.549, -.342), (.930, -.342))]          # 船身切开的底边，只做看得见的几段

# ---------- 履带 ----------
def drive(coll):
    """看得出怎么传动、怎么减震：驱动轮和螺栓、行走架上的液压缸、履带之间的横轴、油管"""
    T = ((-.72, -.50), (-.485, -.33), (-.17, -.015), (.005, .16), (.20, .355), (.37, .525), (.63, .785)); G = {}
    def g(k): return G.setdefault(k, raw(2))
    for x0, x1 in T:
        for x in (x0+.012, x1-.012): g('edge2').lie('q', x, -.4335, .0065, .0135, .012, 18, 'y'); g('dark').lie('q', x, -.4400, .0065, .0085, .010, 14, 'y'); [g('steel').lie('q', x+.0105*math.cos(a), -.4405, .0065+.0105*math.sin(a), .0016, .004, 6, 'y') for a in (i*math.pi/4 for i in range(8))]
        m = max(3, round((x1-x0-.03)/.030)); X = [x0+.017+(x1-x0-.034)*i/(m-1) for i in range(m)]          # 下面一排负重轮，两只一组吊在平衡臂上
        for i, x in enumerate(X): g('hull2').lie('q', x, -.4240, -.0245, .0128, .012, 18, 'y'); g('dark').lie('q', x, -.4305, -.0245, .0098, .004, 18, 'y'); g('edge2').lie('q', x, -.4325, -.0245, .0042, .006, 10, 'y'); [g('steel').lie('q', x+.0070*math.cos(a), -.4330, -.0245+.0070*math.sin(a), .0011, .003, 6, 'y') for a in (j*math.pi/3 for j in range(6))]
        for i in range(0, m-1, 2): a, b = X[i], X[i+1]; c = (a+b)/2; g('hull').tube('q', [(a, -.4350, -.0245), (c, -.4350, -.0105), (b, -.4350, -.0245)], .0030, 6); g('edge2').lie('q', c, -.4355, -.0105, .0045, .006, 10, 'y')
        n = 2 if x1-x0 < .17 else 3
        for i in range(n): x = x0+(x1-x0)*(i+.5)/n; g('hull').tube('q', [(x-.012, -.424, .044), (x-.005, -.402, .058)], .0062, 10); g('steel').tube('q', [(x-.005, -.402, .058), (x+.003, -.376, .074)], .0036, 10); g('black').tube('q', [(x+.014, -.428, .046), (x+.018, -.436, .054), (x+.010, -.420, .066), (x+.006, -.38, .073)], .0016, 5)
        g('hull2').tube('q', [(x0+.03, -.429, .0475), (x1-.03, -.429, .0475)], .0030, 6); [g('yellow').c('q', x, -.4335, .044, .010, .003, .006) for x in (x0+.045, x1-.045)]
    for (a, b0), (c, d) in zip(T, T[1:]):
        if c-b0 < .05: g('dark').tube('q', [(b0-.01, -.395, .012), (c+.01, -.395, .012)], .010, 12)
    return [put(coll, '传动_'+k, *q.d['q'], paintof(k, True)) for k, q in G.items()]
def ambers(coll): return [lamp(coll, '橙', (X, -.50, .035), '#ff9a44', w, .03) for X, w in ((-.61, .10), (-.41, .16), (-.09, .18), (.08, .13), (.28, .13), (.45, .16), (.71, .13))]+[lamp(coll, '橙', (X, -.452, -.012), '#ff8c34', .05, .02) for X in (-.41, -.09, .45, .71)]
def moon(coll):
    """月光：右后方一道冷白勾棱；船尾左舷低低擦过来一道，把侧墙的竖肋和板缝刮出来；正面一点点补"""
    o = []
    for rot, col, e, soft in (((66, 0, 158), '#cfe0fa', 1.25, 5), ((70, 0, 150), '#dbe8ff', .13, 7), ((76, 0, 58), '#a9c4e6', 1.5, 8), ((56, 0, -30), '#8aa8cc', .5, 30)): q = lamp(coll, '月', (0, 0, 3), col, e, soft, kind='SUN'); q.rotation_euler = [math.radians(v) for v in rot]; q.visible_glossy = e == .13; o.append(q)          # 不让积水照出月亮，不然一滩滩白得像雪
    return o

# ---------- 沙地 ----------
SAND = -.0475
def height(x, y):
    """荒原的沙：大的起伏、风纹、履带压出来的辙（从履带前后都露出一截）"""
    n = lambda f: noise.fractal(Vector((x*f+3.1, y*f+7.7, .3)), 1., 2., 5); h = .010*n(2.3)+.0036*n(9)+.0012*n(40); rip = .0011*math.sin((x*.35+y+.05*n(3))*2*math.pi/.021)*max(0, n(4)+.35); h += rip
    for y0, y1 in ((-.440, -.338), (.390, .475)):
        d = min(y-y0, y1-y)
        if d > -.03:
            wide = max(0, min(1, (d+.004)/.008)); h = h*(1-wide*.85)-.0055*wide
            if d > 0: h += .0026*wide*(1 if ((x+.0009*n(20))/.0145) % 1 < .48 else -.6)*(1 if abs(y-(y0+y1)/2) > .006 else .3)*(.6+.4*n(12))
            else: h += .0065*math.exp(-((d+.012)/.009)**2)*(.7+.6*n(14))
    return SAND-.0005+h
def ground(coll):
    X0, X1, Y0, Y1, d = -1.28, 1.30, -1.02, .95, .0032; nx, ny = int((X1-X0)/d), int((Y1-Y0)/d); V = [(X0+i*d, Y0+j*d, height(X0+i*d, Y0+j*d)) for j in range(ny+1) for i in range(nx+1)]; F = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    s = Sh('沙'); c = s.mix(s.ramp(s.noise(6., 6.), .35, .65, 0., 1.), '#76634c', '#a08a68'); c = s.times(c, s.ramp(s.noise(300., 3.), .3, .7, .72, 1.18)); c = s.mix(s.ramp(s.noise(60., 6., None, .7), .60, .70, 0., .55), c, '#463c30'); c = s.times(c, s.ramp(s.ao(.010), .3, .95, .55, 1.)); s.put(s.p.inputs['Base Color'], c); s.put(s.p.inputs['Roughness'], .95); s.put(s.p.inputs['Specular IOR Level'], .15); s.put(s.p.inputs['Normal'], s.n('Bump', 0, Strength=.5, Distance=.0012, Height=s.noise(260., 4.)))
    o = [put(coll, '沙地', V, F, s.m)]; [setattr(q, 'use_smooth', True) for q in o[0].data.polygons]; r = random.Random(4)
    k = coat('石', '#5d4a3a', .9, None, 0, .3, '#8a7560', .5, .5); b = bmesh.new()
    for i in range(130):
        x, y = r.uniform(-1.0, 1.05), r.choice((r.uniform(-.80, -.47), r.uniform(-.80, -.47), r.uniform(-.33, .38), r.uniform(.5, .7))); q = r.choice((.004, .005, .006, .008, .012, .018)) if i > 5 else r.uniform(.020, .034); g = bmesh.ops.create_icosphere(b, subdivisions=2 if q < .015 else 3, radius=q)['verts']; e = [r.uniform(.7, 1.25) for _ in range(3)]; w = Vector((r.random()*9, r.random()*9, 0)); z = height(x, y)
        for v in g: v.co *= 1+.55*noise.noise(v.co/q*1.1+w); v.co = Vector((v.co.x*e[0]+x, v.co.y*e[1]+y, v.co.z*e[2]*.72+z+q*.18))
    me = bpy.data.meshes.new('石'); b.to_mesh(me); b.free(); me.materials.append(k); q = bpy.data.objects.new('石', me); coll.objects.link(q); return o+[q]

# ---------- 拍 ----------
LOW, BODY = ['tracks', 'under', 'crossbeam'], ['gantry', 'pods', 'deck', 'rims', 'wall', 'stern', 'crane']
def build(n, coll):
    if n == '上': b = B(8); section(b, HEM, .287, 1.9, 2.4, 2); return ship(coll, '身', BODY, .285, None, OPEN)+ship(coll, '桅', ['masts'], .285, .56)+ship(coll, '柱', ['pillar'], .1335)+bridge(coll)+topside(coll)+own(b.finish(coll, '断面_'), '常')+moon(coll)
    if n == '底': return ship(coll, '底', LOW, None, .075, None, True)+drive(coll)+ambers(coll)+moon(coll)
    if n == '合': return ship(coll, '合底', LOW, None, None, None, True)+drive(coll)+ship(coll, '合身', BODY+['pillar', 'runway'], None, None, OPEN)+ship(coll, '合桅', ['masts'], None, .56)+bridge(coll)+topside(coll)+ambers(coll)+moon(coll)
    if n == '地':
        o = ground(coll); q = ship(coll, '影', LOW, None, None, None, True)+ship(coll, '影身', ['pods', 'deck', 'wall', 'stern', 'runway'], None, .30)
        for m in q: m.visible_camera = False          # 履带和船身只投影，不出现
        return o+q+ambers(coll)+moon(coll)
def shoot(n, v, s, take, only=None):
    """一路灯拍一张：out/orgs/landship/v_上_月.npy …"""
    sky = s.world.node_tree.nodes['Background'].inputs[1]; was = sky.default_value; T = s.world.node_tree
    # 水面映出来的天是夜里的天，比照亮船身用的天光暗得多：不然每滩水都是一块白
    path, dim, out = T.nodes.new('ShaderNodeLightPath'), T.nodes.new('ShaderNodeMath'), T.nodes.new('ShaderNodeMath'); dim.operation, out.operation = 'MULTIPLY_ADD', 'MULTIPLY'; dim.inputs[1].default_value, dim.inputs[2].default_value = -.86, 1.; T.links.new(path.outputs['Is Glossy Ray'], dim.inputs[0]); T.links.new(dim.outputs[0], out.inputs[0]); T.links.new(out.outputs[0], sky); sky = out.inputs[1]
    for l in bpy.data.lights:
        if '满' in l: l.energy = 0
    for g in SHOTS[n]:
        if only and g not in only: continue
        for l in bpy.data.lights:
            if '路' in l: l.energy = l['底'] if l['路'] == g else 0
        for (m, q), e in GLOW.items(): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e if q == g else 0
        sky.default_value = .34 if g == '月' else 0; take(f'{v}_{n}_{g}')
    [T.nodes.remove(q) for q in (path, dim, out)]; T.nodes['Background'].inputs[1].default_value = was
