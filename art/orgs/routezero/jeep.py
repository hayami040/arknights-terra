"""越野车的模型：片子 0:42 到 0:44.6 那辆，颜色照活动主界面的橙。只搭车，动作和出图在 drive.py。
单位：米。车头朝 +Y，车尾朝镜头，原点在四个轮子正中的地面上。
build() 返回 car（整车，转向用）、chassis（车身，歪和点头用）、steer（前轮转向）、spin（轮子转）。"""
import math, pathlib, random, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import kit as K

DUST = '#ab8e6e'
R, T = .405, .27                                    # 轮胎半径、宽


def coated(name, colour, rough=.5, spec=.5, coat=0., metal=0., vary=.05, dirt=1., low=.98, chips=None, follow=None, emit=0., grime=0.):
    """漆或塑料外面落一层尘土：越低越厚，朝天的面薄薄一层，棱角磨掉一点漆。土跟着 follow 这件东西走，车动它不动"""
    m, nt, b, _ = K._nodes(name); N, L = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); tc.object = follow; P = tc.outputs['Object']
    def math_(op, a, b_=None, c=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b_, c)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): L(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    def noise(scale, detail=4, rough_=.6, stretch=(1, 1, 1), at=0.):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; mp.inputs['Location'].default_value = (at, at * .7, at * 1.3); L(P, mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough_; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def mixed(fac, a, b_):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(fac, n.inputs['Factor']) if isinstance(fac, bpy.types.NodeSocket) else None
        for i, v in ((6, a), (7, b_)): L(v, n.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[i], 'default_value', (*K.lin(v), 1))
        return n.outputs[2]
    sep = N('ShaderNodeSeparateXYZ'); L(P, sep.inputs[0]); z = sep.outputs[2]; geo = N('ShaderNodeNewGeometry'); up = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], up.inputs[0])
    big, mid, fine = noise(2.6), noise(11, 5, .65, at=3), noise(55, 3, .7, at=7)
    ramp_ = N('ShaderNodeVectorMath'); ramp_.operation = 'SCALE'; ramp_.inputs[0].default_value = K.lin(colour); L(math_('ADD', 1 - vary, math_('MULTIPLY', big, vary * 2)), ramp_.inputs['Scale']); C = ramp_.outputs[0]
    if grime: C = mixed(math_('MULTIPLY', math_('SUBTRACT', mid, .42, clamp=True), grime * 3, clamp=True), C, '#2a211c')
    if chips:
        bev = N('ShaderNodeBevel'); bev.samples = 4; bev.inputs[0].default_value = .016; dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1])
        worn = math_('MULTIPLY', math_('SUBTRACT', math_('SUBTRACT', 1, dot.outputs['Value']), .035, clamp=True), 9, clamp=True); worn = math_('MULTIPLY', worn, math_('MULTIPLY', math_('SUBTRACT', mid, .46, clamp=True), 9, clamp=True)); C = mixed(worn, C, chips)
    # 尘：低处厚，溅上来的一点一点；朝天的面薄薄一层
    height = math_('MULTIPLY', math_('SUBTRACT', low, z, clamp=True), 1.5, clamp=True); cover = math_('MULTIPLY', height, math_('ADD', .12, math_('MULTIPLY', big, 1.35))); cover = math_('MULTIPLY', cover, math_('ADD', .55, math_('MULTIPLY', mid, .9)))
    splash = math_('MULTIPLY', math_('MULTIPLY', math_('SUBTRACT', fine, .60, clamp=True), 12, clamp=True), math_('MULTIPLY', math_('SUBTRACT', low + .12, z, clamp=True), 1.5, clamp=True)); top = math_('MULTIPLY', math_('SUBTRACT', up.outputs[2], .75, clamp=True), math_('MULTIPLY', mid, 1.5)); film = math_('ADD', math_('ADD', cover, math_('MULTIPLY', splash, .45)), math_('ADD', top, .05)); film = math_('MULTIPLY', film, dirt * .82, clamp=True)
    L(mixed(film, C, DUST), b.inputs['Base Color']); L(math_('ADD', rough, math_('MULTIPLY', film, .92 - rough)), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = spec; L(math_('MULTIPLY', math_('SUBTRACT', 1, film, clamp=True), coat), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .12; L(math_('MULTIPLY', math_('SUBTRACT', 1, film, clamp=True), metal), b.inputs['Metallic'])
    bump = N('ShaderNodeBump'); bump.inputs['Strength'].default_value = .16; bump.inputs['Distance'].default_value = .004; L(math_('MULTIPLY', fine, math_('ADD', .25, film)), bump.inputs['Height']); L(bump.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*K.lin(colour), 1); b.inputs['Emission Strength'].default_value = emit
    return m


def build():
    empty = lambda n, at=(0, 0, 0): (lambda o: (K.link(o), setattr(o, 'location', at), o)[2])(bpy.data.objects.new(n, None))
    car, chassis = empty('整车'), empty('车身'); chassis.parent = car; before = set(bpy.data.objects)
    on = dict(follow=chassis)
    body = coated('漆', '#cb4c0c', .34, .5, .55, dirt=.72, chips='#4a3a33', **on); dull = coated('尾门漆', '#b0440f', .5, .5, .2, vary=.12, dirt=.8, chips='#4a3a33', **on); dark = coated('黑塑料', '#1a1919', .58, .4, dirt=.42, low=.90, **on); iron = coated('铁架', '#232425', .42, .5, .15, metal=.2, dirt=.35, chips='#7c7a76', **on); steel = coated('钢件', '#7d7a74', .42, .5, metal=.6, dirt=.7, **on); under = coated('底盘', '#231f1d', .85, .2, dirt=.55, **on)
    seat = coated('座椅', '#3a2f28', .82, .25, vary=.1, dirt=.45, **on); lamp = coated('尾灯', '#b3261c', .16, .6, .6, dirt=.35, emit=.22, **on); amber = coated('转向灯', '#e08a2c', .18, .6, .6, dirt=.35, emit=.16, **on); clear = coated('白灯', '#e6e4da', .15, .6, .6, dirt=.35, **on); glass = K.paint('玻璃', '#9db4bf', rough=.05, alpha=.20, vary=0)
    bag = coated('帆布', '#6b5a41', .95, .1, vary=.14, dirt=.35, grime=.3, **on); blue = coated('蓝箱', '#35749f', .45, .4, dirt=.45, chips='#a9c4d4', **on); lid = coated('箱盖', '#e3ddcd', .5, .4, dirt=.5, grime=.2, **on); blanket = coated('毯子', '#b9a88c', .97, .1, vary=.12, dirt=.3, **on); stripe = coated('毯子条', '#8a4f38', .97, .1, dirt=.3, **on); plate = coated('车牌', '#e8e2d2', .45, .4, dirt=.7, **on); seam = K.paint('缝', '#120f0e', rough=1, vary=0, spec=.1); rope = coated('绳', '#8b7350', .95, .1, dirt=.4, **on)
    box, tube = K.box, K.tube

    # ── 车身：尾板、侧板、门、前舱 ──
    box('尾板', (1.50, .07, .52), (0, -1.62, .86), body, .035); box('地板', (1.5, 3.3, .10), (0, -.1, .62), under, .02)
    for x in (-1, 1):
        box('侧板后', (.07, 1.32, .50), (x * .76, -.98, .86), body, .028); box('侧板前', (.07, .42, .50), (x * .76, .74, .86), body, .028); box('门槛', (.07, 1.02, .13), (x * .757, .15, .675), body, .02)
        box('门', (.065, .86, .385), (x * .765, .115, .925), body, .026); box('门缝底', (.05, .90, .43), (x * .752, .115, .905), seam, .0)
        box('腰线', (.018, 1.30, .022), (x * .797, -.98, 1.02), body, .008); box('门腰线', (.018, .80, .022), (x * .80, .115, 1.02), body, .008)
        box('门把手座', (.02, .15, .06), (x * .803, -.18, .955), dark, .012); box('门把手', (.03, .12, .022), (x * .818, -.18, .962), steel, .009)
        [box('门铰链', (.03, .10, .035), (x * .806, .55, z), dark, .008) for z in (.80, 1.03)]
        box('踏板', (.14, 1.16, .05), (x * .87, .15, .50), dark, .02); [box('踏板撑', (.12, .04, .10), (x * .80, y, .55), under, .01) for y in (-.3, .6)]
        box('油箱盖', (.02, .15, .15), (x * .80, -1.28, .95), dark, .02) if x > 0 else None
        # 前翼子板、引擎盖侧
        box('前翼子板', (.30, 1.12, .06), (x * .80, 1.33, 1.00), body, .025); box('翼子板侧', (.05, .20, .26), (x * .70, .86, .86), body, .02)
        box('前灯座', (.05, .05, .05), (x * .60, 1.93, .93), dark, .01); h = K.lathe('前灯', [(0, .0), (.085, .0), (.095, -.02), (.095, -.06), (0, -.06)], clear, 28); h.rotation_euler = (-math.pi / 2, 0, 0); h.location = (x * .42, 1.95, .94)
        box('前转向灯', (.09, .03, .045), (x * .80, 1.905, .985), amber, .01); box('引擎盖扣', (.03, .07, .05), (x * .665, 1.68, 1.06), dark, .01)
        box('后视镜', (.17, .07, .14), (x * .98, .62, 1.33), dark, .035); box('镜片', (.14, .012, .11), (x * .98, .583, 1.33), glass_mirror(), .02); tube('镜杆', [(x * .79, .63, 1.14), (x * .84, .63, 1.24), (x * .93, .62, 1.30)], .016, dark)
    box('前舱', (1.26, 1.14, .38), (0, 1.33, .88), body, .05); hood = box('引擎盖', (1.30, 1.10, .07), (0, 1.32, 1.09), body, .03); box('引擎盖筋', (.62, .98, .035), (0, 1.33, 1.13), body, .017); box('进气口', (.30, .16, .03), (0, .96, 1.152), dark, .008); box('前围', (1.48, .14, .28), (0, .72, 1.02), body, .04)
    box('格栅', (1.24, .06, .40), (0, 1.915, .87), body, .025); [box('格栅孔', (.055, .03, .24), (-.21 + i * .07, 1.945, .88), seam, .01) for i in range(7)]; box('前杠', (1.66, .17, .15), (0, 2.02, .60), dark, .04); [box('前拖钩', (.05, .12, .07), (x, 2.12, .62), iron, .015) for x in (-.45, .45)]; tube('绞盘护架', [(-.42, 2.05, .66), (-.42, 2.07, .92), (.42, 2.07, .92), (.42, 2.05, .66)], .025, iron)
    box('仪表台', (1.40, .22, .17), (0, .57, 1.14), dark, .04); w = bpy.ops.mesh.primitive_torus_add(major_radius=.17, minor_radius=.016, major_segments=40, minor_segments=10, location=(-.36, .36, 1.22), rotation=(math.radians(66), 0, 0)); w = bpy.context.object; w.data.materials.append(dark); tube('方向盘柱', [(-.36, .36, 1.22), (-.36, .52, 1.15)], .02, dark); box('方向盘辐', (.30, .02, .03), (-.36, .36, 1.22), dark, .008); tube('换挡杆', [(0, .20, .72), (0, .14, 1.0)], .012, iron); K.ball('换挡头', .025, (0, .14, 1.01), dark, sub=2)
    # 尾门：四周一道缝、铰链、把手、压筋
    box('尾门缝', (1.12, .02, .47), (0, -1.652, .87), seam, .012); box('尾门', (1.08, .035, .43), (0, -1.664, .87), dull, .022); [box('压筋', (.90, .02, .03), (0, -1.682, z), dull, .009) for z in (.76, .98)]
    for z in (.73, 1.0): box('铰链', (.16, .035, .05), (.55, -1.69, z), dark, .012); K.lathe('铰链轴', [(0, -.035), (.016, -.035), (.016, .035), (0, .035)], steel, 14, (.635, -1.69, z))
    box('尾门把手', (.12, .03, .045), (-.40, -1.692, .985), dark, .012); box('后杠', (1.62, .17, .15), (0, -1.76, .56), dark, .045); box('后杠面', (1.02, .02, .05), (0, -1.848, .57), dark, .01); [box('拖钩', (.05, .10, .08), (x, -1.87, .52), iron, .015) for x in (-.5, .5)]; box('拖车接口', (.12, .16, .09), (0, -1.80, .46), under, .015)
    ex = K.lathe('排气', [(.026, -.13), (.036, -.13), (.036, .14), (.026, .14)], steel, 22); ex.rotation_euler = (math.pi / 2, 0, 0); ex.location = (-.46, -1.74, .43)
    for x in (-1, 1):
        box('尾灯座', (.14, .06, .23), (x * .675, -1.675, .93), dark, .018); box('尾灯', (.105, .03, .095), (x * .675, -1.712, .975), lamp, .014); box('转向', (.105, .03, .05), (x * .675, -1.712, .895), amber, .012); box('倒车灯', (.105, .03, .035), (x * .675, -1.712, .845), clear, .01); [K.lathe('灯钉', [(0, .0), (.008, .0), (.006, .004), (0, .004)], steel, 10, (x * .675 + d, -1.707, 1.035)).__setattr__('rotation_euler', (math.pi / 2, 0, 0)) for d in (-.052, .052)]
        for y, a in ((-1.02, 0), (1.30, 1)): flare(x, y, dark, seam)
        box('挡泥板', (.24, .015, .26), (x * .90, -1.50, .46), dark, .006)
    box('车牌', (.31, .015, .155), (-.44, -1.705, .775), plate, .01); [box('车牌字', (w_, .006, .062), (-.555 + i * .046, -1.7145, .775), dark, .002) for i, w_ in enumerate((.026, .020, .028, .010, .026, .024))]; [K.ball('车牌钉', .007, (-.44 + d, -1.714, .775 + e), steel, sub=1) for d in (-.13, .13) for e in (-.055, .055)]
    # 备胎
    spare = empty('备胎'); wheel(spare, steel_for(spare), True); spare.location = (.13, -1.83, .99); spare.rotation_euler = (math.pi / 2, .35, 0); box('备胎架', (.34, .09, .34), (.13, -1.71, .98), iron, .02)

    # ── 防滚架、前窗 ──
    for x in (-.66, .66):
        tube('立柱', [(x, -1.52, 1.08), (x * .97, -1.46, 1.60), (x * .94, -1.30, 1.80), (x * .94, -.2, 1.86), (x * .94, .30, 1.84), (x, .62, 1.16)], .035, iron, res=14); tube('中柱', [(x * .99, -.42, 1.06), (x * .94, -.42, 1.85)], .035, iron); tube('斜撑', [(x, -1.50, 1.12), (x * .94, -.46, 1.78)], .026, iron); [box('立柱座', (.11, .11, .02), (x, y, 1.105), iron, .006) for y in (-1.52, -.42)]
    for y, z in ((-1.32, 1.80), (-.42, 1.855), (.30, 1.84)): tube('横梁', [(-.62, y, z), (.62, y, z)], .033, iron)
    [tube('窗框', p, .034, body, smooth=False) for p in ([(-.70, .68, 1.12), (-.65, .52, 1.68), (-.60, .50, 1.74)], [(.70, .68, 1.12), (.65, .52, 1.68), (.60, .50, 1.74)], [(-.61, .50, 1.74), (.61, .50, 1.74)])]; K.plane('风挡', 1.26, .62, (0, .59, 1.45), glass, (16, 0, 0)); [tube('雨刷', [(x, .64, 1.17), (x + .30, .60, 1.33)], .008, dark) for x in (-.42, .14)]; tube('镜', [(0, .50, 1.74), (0, .44, 1.67)], .012, dark); box('内后视镜', (.22, .03, .07), (0, .43, 1.65), dark, .02)
    for x in (-.36, .36):
        box('椅背', (.46, .14, .60), (x, -.22, 1.12), seat, .06, (-9, 0, 0)); [box('椅背缝', (.012, .15, .44), (x + d, -.225, 1.13), dark, .005, (-9, 0, 0)) for d in (-.12, .12)]; box('头枕', (.26, .10, .17), (x, -.27, 1.51), seat, .045); [tube('头枕杆', [(x + d, -.26, 1.38), (x + d, -.27, 1.46)], .008, steel) for d in (-.06, .06)]; box('坐垫', (.46, .46, .15), (x, .03, .82), seat, .05)
    box('后椅背', (1.06, .13, .46), (0, -1.02, 1.06), seat, .06, (-8, 0, 0))

    # ── 货：保温箱、帆布卷、毯子、铲子、绳子 ──
    box('保温箱', (.52, .32, .30), (-.36, -1.30, 1.20), blue, .03); box('箱盖', (.55, .35, .075), (-.36, -1.30, 1.385), lid, .025); box('箱盖槽', (.56, .36, .012), (-.36, -1.30, 1.352), dark, .003); [box('箱扣', (.05, .02, .07), (-.36 + d, -1.475, 1.35), lid, .008) for d in (-.15, .15)]; tube('箱提手', [(-.52, -1.47, 1.42), (-.50, -1.44, 1.47), (-.22, -1.44, 1.47), (-.20, -1.47, 1.42)], .012, lid)
    o = K.lathe('毯子卷', [(0, -.40), (.05, -.402), (.12, -.40), (.135, -.36), (.135, -.24), (.137, -.235), (.137, .235), (.135, .24), (.135, .36), (.12, .40), (.05, .402), (0, .40)], blanket, 36); o.rotation_euler = (0, math.pi / 2, 0); o.location = (.30, -1.30, 1.23); K.ripple(o, .010, 9, 2); [K.lathe('毯子条', [(.1375, d - .018), (.1375, d + .018)], stripe, 36).__setattr__('matrix_world', o.matrix_basis.copy()) for d in (-.31, .31)]
    [tube('绑带', [(.30 + d, -1.30 + .145 * math.cos(a), 1.23 + .145 * math.sin(a)) for a in [i * .449 for i in range(15)]], .010, dark) for d in (-.16, .16)]
    q = box('帆布包', (.62, .34, .24), (.26, -1.27, 1.46), bag, .09, seg=6); K.subdiv(q, 2); K.ripple(q, .02, 7, 3); [tube('包带', [(.26 + d, -1.445, 1.36), (.26 + d, -1.44, 1.50), (.26 + d, -1.36, 1.585), (.26 + d, -1.18, 1.585), (.26 + d, -1.10, 1.48)], .0, rope, flat=(.03, .006)) for d in (-.17, .17)]
    tube('铲柄', [(.60, -1.45, 1.05), (.70, -.6, 1.98)], .016, blanket); tube('绳', [(-.62, -1.56, 1.13), (-.30, -1.60, 1.10), (.05, -1.57, 1.125), (.40, -1.60, 1.10), (.64, -1.56, 1.13)], .010, rope); tube('天线', [(-.70, .8, 1.15), (-.715, .81, 1.6), (-.72, .82, 2.15)], .006, iron); K.ball('天线座', .025, (-.70, .8, 1.12), dark, (1, 1, .8), 2)

    # ── 底盘：桥、差速器、弹簧、传动轴 ──
    for y in (-1.02, 1.30):
        tube('桥', [(-.70, y, .405), (.70, y, .405)], .045, under); K.ball('差速器', .13, (.08, y, .40), under, (1, .9, .9), 3); [K.lathe('弹簧', [(.05 + (.012 if i % 2 else 0), .45 + i * .022) for i in range(9)], under, 16, (x, y, 0)) for x in (-.50, .50)]
    tube('传动轴', [(.04, -1.0, .42), (.04, 1.2, .44)], .035, under); tube('排气管', [(-.40, .8, .48), (-.46, -.6, .46), (-.46, -1.7, .43)], .03, under); box('油箱', (.60, .55, .18), (.18, -1.36 + .85, .50), under, .05)
    for o in set(bpy.data.objects) - before:
        if o.parent is None: o.parent = chassis

    # ── 轮子 ──
    steer, spin = {}, {}
    for name, (x, y) in {'左后': (-.80, -1.02), '右后': (.80, -1.02), '左前': (-.80, 1.30), '右前': (.80, 1.30)}.items():
        a, b = empty(name + '转向', (x, y, R)), empty(name + '转'); a.parent = car; b.parent = a; hold = empty(name + '摆正'); hold.parent = b; hold.rotation_euler = (0, math.pi / 2 * (1 if x > 0 else -1), 0); wheel(hold, steel_for(b)); steer[name], spin[name] = a, b
    return dict(car=car, chassis=chassis, steer=steer, spin=spin)


_mirror = []
def glass_mirror():
    if not _mirror: _mirror.append(K.paint('镜面', '#c6d4dc', rough=.08, metal=.9, vary=0))
    return _mirror[0]


def flare(side, y, mat, seam):
    """轮眉：平顶、两头斜下来的一条，外沿往下折一道边"""
    path = [(-.60, .60), (-.545, .78), (-.43, .94), (-.36, .985), (.36, .985), (.46, .93), (.56, .78), (.61, .62)]; n = len(path); v = []
    for i, (a, z) in enumerate(path):
        p, q = path[max(0, i - 1)], path[min(n - 1, i + 1)]; d = math.hypot(q[0] - p[0], q[1] - p[1]); nx, nz = -(q[1] - p[1]) / d, (q[0] - p[0]) / d
        for x, off in ((.755, .0), (.755, .055), (1.005, .045), (1.03, .02), (1.03, -.055), (1.005, -.055), (.99, -.008)): v.append((side * x, y + a + nx * off, z + nz * off))
    k = 7; f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k)), tuple((n - 1) * k + j for j in range(k))]
    f = [q[::-1] for q in f] if side < 0 else f; o = K.mesh('轮眉', v, f, mat, 38)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); K.bevel(o, .010, 2, 30)
    [K.ball('轮眉钉', .010, (side * 1.032, y + a, z), seam, (.4, 1, 1), 1) for a, z in ((-.50, .84), (-.2, .965), (.2, .965), (.51, .84))]; inner = [(-.57, .60), (-.42, .90), (-.34, .95), (.34, .95), (.44, .90), (.57, .60)]
    K.mesh('轮眉里', [(side * x, y + a, z) for a, z in inner for x in (.55, 1.0)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(inner) - 1)], seam)


def steel_for(follow):
    on = dict(follow=follow, low=9.)                     # 轮子上的土不分高低
    return dict(rubber=coated('轮胎', '#1b1a1a', .84, .25, vary=.10, dirt=.05, **on), tread=coated('胎面', '#201e1d', .9, .2, vary=.12, dirt=.10, **on), rim=coated('钢圈', '#9a968f', .34, .5, metal=.55, dirt=.16, chips='#5b5650', **on), dark=coated('轮孔', '#161515', .8, .3, dirt=.3, **on), nut=coated('螺帽', '#c9c5bb', .25, .5, metal=.8, dirt=.2, **on))


def wheel(g, m, spare=False):
    """一只轮子，轴在 Z：胎面两排错开的花块，胎侧几道棱，五孔钢圈"""
    parts = [K.lathe('胎', [(R * .60, -T * .41), (R * .66, -T * .46), (R * .72, -T * .455), (R * .74, -T * .475), (R * .80, -T * .485), (R * .82, -T * .47), (R * .90, -T * .455), (R * .955, -T * .40), (R * .965, -T * .30), (R * .965, T * .30), (R * .955, T * .40), (R * .90, T * .455), (R * .82, T * .47), (R * .80, T * .485), (R * .74, T * .475), (R * .72, T * .455), (R * .66, T * .46), (R * .60, T * .41)], m['rubber'], 72)]
    n = 26
    for i in range(n):
        a = i * 2 * math.pi / n; half = math.pi / n
        for e, off in ((-1, 0), (1, half)): t = a + off; b = K.box('花块', (.030, .056, T * .26), (R * .975 * math.cos(t), R * .975 * math.sin(t), e * T * .15), m['tread'], .005, seg=1); b.rotation_euler = (0, 0, t + e * .22); parts.append(b)
        for e, off in ((-1, half), (1, 0)): t = a + off; b = K.box('肩块', (.036, .064, T * .20), (R * .962 * math.cos(t), R * .962 * math.sin(t), e * T * .385), m['tread'], .006, seg=1); b.rotation_euler = (0, 0, t); parts.append(b); c = K.box('胎侧块', (.050, .030, .010), (R * .885 * math.cos(t), R * .885 * math.sin(t), e * T * .462), m['rubber'], .003, seg=1); c.rotation_euler = (0, 0, t); parts.append(c)
    parts.append(K.lathe('圈', [(0, T * .30), (R * .13, T * .31), (R * .15, T * .30), (R * .17, T * .22), (R * .30, T * .235), (R * .46, T * .19), (R * .52, T * .10), (R * .545, T * .12), (R * .565, T * .36), (R * .60, T * .42), (R * .635, T * .42), (R * .64, T * .38)], m['rim'], 64)); parts.append(K.lathe('圈里', [(0, -T * .2), (R * .6, -T * .2), (R * .6, -T * .4)], m['dark'], 40))
    for i in range(5):
        a = i * 2 * math.pi / 5; h = K.lathe('孔', [(0, T * .235), (R * .072, T * .235), (R * .082, T * .245), (R * .088, T * .225)], m['dark'], 22); h.location = (R * .385 * math.cos(a), R * .385 * math.sin(a), 0); parts.append(h); b = a + math.pi / 5; h = K.lathe('螺帽', [(0, T * .30), (R * .025, T * .295), (R * .034, T * .27), (R * .034, T * .21)], m['nut'], 6); h.location = (R * .235 * math.cos(b), R * .235 * math.sin(b), 0); parts.append(h)
    h = K.lathe('轴盖', [(0, T * .37), (R * .07, T * .365), (R * .09, T * .34), (R * .095, T * .28)], m['nut'] if not spare else m['dark'], 26); parts.append(h); h = K.box('气门', (.008, .035, .008), (R * .50, 0, T * .24), m['dark'], .002); parts.append(h)
    for o in parts: o.parent = g
