"""新沃尔西尼真城的总场景。法院在 court.py（用户定下，不再动），路口在 street.py，另外七家、教堂和普通街区在 houses.py。
用法：render.sh 输出.png day|night [--w 1440] [--spp 64] [--crop x0,y0,x1,y1 画面比例，只渲这一块] [--lit court,city,…] [--clean 不立牌子]
给网页出图另有几个开关，不写就和定稿的样图一模一样：--over 1.1111 四周多渲一圈（镜头不动，视野放宽）；--tall 竖窗：市政厅、营地搬到北边，镜头单独取；--jobs 单子.json 搭一次场景出一串图，见 jobs.py。
同名 .json 是每块牌子在画面哪里、多大。"""
import bpy, sys, math, random, pathlib, json
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(HERE)]
import kit, court, street
from kit import G, stone, paving, asphalt, paint, plain, lin
A = sys.argv[sys.argv.index('--') + 1:]; OUT, NIGHT = pathlib.Path(A[0]).resolve(), A[1] == 'night'; opt = lambda k, d: A[A.index(k) + 1] if k in A else d
W, SPP, LIT = int(opt('--w', 1440)), int(opt('--spp', 64)), opt('--lit', '').split(','); TALL, OVER, JOBS = '--tall' in A, float(opt('--over', 1)), opt('--jobs', None); GROUP = {}; TMP = ROOT / 'out/orgs/nuova/town'
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = SPP; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .015; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 8; s.cycles.sample_clamp_indirect = 6
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
s.cycles.device = 'GPU'; s.render.resolution_x, s.render.resolution_y = W, round(W * (1180 / 820 if TALL else .625)); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .15 if not NIGHT else .35
if '--crop' in A: b = [float(v) for v in opt('--crop', '').split(',')]; s.render.use_border = True; s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = b[0], b[2], 1 - b[3], 1 - b[1]

# ── 料子 ──
S1, S2, S3 = ('#8f8375', '#ab9f90', '#c6bbab'), ('#a2978a', '#bfb4a5', '#d6ccbd'), ('#6f655a', '#887c70', '#a0958a')
MAT = dict(stone=stone('石', S1), stonel=stone('浅石', S2, (2.2, 1.0), seed=2), stoned=stone('深石', S3, (2.4, .95), seed=5), pink=stone('粉石', ('#957665', '#b2917f', '#c8aa99'), joint=0, streak=.4, seed=3), step=stone('台阶', ('#978b7d', '#ab9f91', '#bfb4a6'), (4.6, 9), .03, .15, .8, seed=7, rough=.66), inner=stone('廊里', ('#5d5248', '#74685c', '#8a7e71'), (2.4, 1.1), seed=9), ball=stone('石球', S2, (9, 9), 0, .2, .7),
    slab=stone('光石', S1, joint=0, streak=.42, seed=4), slabl=stone('光浅石', S2, joint=0, streak=.42, seed=6), slabd=stone('光深石', ('#7d7164', '#968a7c', '#b0a495'), joint=0, streak=.42, seed=8), riser=stone('立面', ('#5d544a', '#6d6358', '#7d7266'), joint=0, streak=.2),
    roof=paving('屋面', ('#6d6861', '#7a746c', '#878178'), (5.6, 3.6), .55, .05), floor=paving('廊地', ('#51473e', '#655a4f', '#796d60'), (1.6, 1.6), .5), walk=paving('人行道', ('#71685e', '#81776b', '#928879'), (3.6, 2.4), .62), curb=stone('路缘', S2, (9, 9), 0, .1, .4),
    asphalt=asphalt('柏油', .34 if NIGHT else 0), line=paint('标线', '#d9d2c3', .40), star=paint('红星', '#c4111a', .27, str(TMP / 'decal_star.png'), (-56, -14, 56, 14)), word=paint('街名', '#e2d6bf', .33, str(TMP / 'decal_word.png'), (-56, -14, 56, 14)),
    iron=plain('铁', '#17181a', .38, .6, .2, .5), lead=plain('铅', '#33363a', .45, .7), metal=plain('白铁', '#8b8f91', .42, .55, .3, 1.0, dirt=.6), bronze=plain('铜', '#6b4a2b', .36, .8, .3, .4), door=plain('铜门', '#241a12', .40, .5, .3, .5), void=plain('洞', '#0b0a0a', .9), gutter=plain('沟', '#3a3733', .6), planter=stone('花箱', S3, (9, 9), 0, .2, .6), leaf=plain('叶', '#3d4a26', .7, 0, .35, .15),
    signal=plain('信号黄', '#d99a14', .34, 0, .15, .2), signgreen=plain('路名牌', '#1d5a3c', .4), orange=plain('橙箱', '#d9830f', .42, 0, .2, .3), cloth=plain('伞布', '#dd8a2e', .8, 0, .2, .3), tablecloth=plain('桌布', '#d9cbb0', .8),
    taxi=plain('出租黄', '#e0a012', .22, 0, .1), black=plain('黑车', '#0d0d10', .14, .2, .05), cream=plain('米车', '#cfc5b2', .24, 0, .08), grey=plain('灰车', '#6d7276', .24, .3, .08), glass=plain('车窗', '#10141a', .06, 0, .05), tyre=plain('轮胎', '#0e0e0e', .8), chrome=plain('镀铬', '#c9ccd0', .16, 1),
    coat1=plain('大衣1', '#1f2226', .85), coat2=plain('大衣2', '#6b4a33', .85), coat3=plain('大衣3', '#8a8175', .85), coat4=plain('大衣4', '#5a1a20', .85), trouser=plain('裤', '#1a191a', .85), skin=plain('肤', '#b98a6c', .6), hat=plain('帽', '#15151a', .8), steel=plain('钢架', '#2a2b2e', .40, .7, .2, .4), plate=plain('牌', '#141314', .45),
    bulb=plain('灯罩', '#ffb45c' if NIGHT else '#dfe6ea', .2, 0, 0, 1, 34 if NIGHT else .15), slot=plain('墩缝', '#ffcf8e' if NIGHT else '#1b1815', .5, 0, 0, 1, 7 if NIGHT else 0), high=plain('横窗', '#ffb25a' if NIGHT else '#1c2126', .12, 0, .1, .8, 2.4 if NIGHT else 0), head=plain('车灯', '#fff0d0' if NIGHT else '#dcdcd8', .15, 0, 0, 1, 22 if NIGHT else 0), tail=plain('尾灯', '#c01015', .2, 0, 0, 1, 7 if NIGHT else .1), taxisign=plain('顶灯', '#ffd98a', .3, 0, 0, 1, 8 if NIGHT else .2))
for n, c, on in (('red', '#ff2a1a', 26), ('amber', '#ffb020', 26), ('green', '#37e0a0', 26)): MAT[n] = plain(n, {'red': '#3d0d0b', 'amber': '#3f2b08', 'green': '#0b2f23'}[n], .25); MAT[n + 'on'] = plain(n + '亮', c, .3, 0, 0, 1, on if NIGHT else 5)
def skylight():
    n = kit.N('天窗'); x, y, z = n.split(n.pos); q = n.noise(3.2, 4)
    if NIGHT: n.b.inputs['Emission Strength'].default_value = 1.35; n.set(n.b.inputs['Emission Color'], n.ramp(q, (.3, '#c4762a'), (.7, '#ffce8a')))
    return n.done(n.ramp(q, (.3, '#26323a'), (.7, '#4a5a62')), .10, None, 0, .8)
MAT['skylight'] = skylight()

# ── 法院、路口 ──
CX, CY = -45.5, street.R + 7.4 + court.D / 2 + 7.44; g, INFO = court.build(CX, CY); g.put(MAT, '法院', (CX, CY, 0)); FRONT = CY + INFO['front']
street.ground(TMP).put(MAT, '地'); street.furniture(FRONT).put(MAT, '街'); bpy.data.objects['街bulb'].visible_shadow = False      # 灯在罩子里面，罩子不能挡光

# ── 另外七家、教堂、普通街区 ──
import houses as Hs
from kit import N
def lime(name, tones, seed): return stone(name, tones, joint=0, streak=.5, seed=seed)
def glasspane(name, on, warm=('#c98440', '#ffbe72'), size=3.4):
    """玻璃：夜里亮着的有深有浅，像屋里真有人和帘子；on 是多亮，0 就是黑玻璃"""
    n = N(name); x, y, z = n.split(n.pos); q = n.noise(size, 1, .4); c = n.ramp(n.noise(2.5, 3), (.3, '#1b242c'), (.7, '#3a4853'))
    if on: n.b.inputs['Emission Strength'].default_value = on; n.set(n.b.inputs['Emission Color'], n.ramp(q, (.30, warm[0]), (.66, warm[1])))
    return n.done(c, .10, None, 0, .6)
def grass():
    n = N('草'); q, m, f = n.noise(5, 5, .6), n.noise(1.1, 6, .7), n.noise(.18, 3, .8); c = n.ramp(n.add(n.mul(q, .5), n.mul(m, .3), n.mul(f, .2)), (.34, '#a08c64'), (.42, '#7d7a42'), (.58, '#68703a'), (.72, '#8d8a48')); return n.done(n.mix(.4, c, n.ramp(f, (.3, .6), (.7, 1.1)), 'MULTIPLY'), .95, n.bump(n.add(m, n.mul(f, .8)), .12))
MAT.update(lime=lime('街石', ('#9e9181', '#beb09f', '#dbcdbb'), 11), limel=lime('街石浅', ('#b4a798', '#d3c6b5', '#ede1cf'), 12), limed=lime('街石深', ('#817569', '#9b8e7f', '#b6a798'), 13), rust=stone('基座石', ('#938678', '#b1a393', '#cdbfae'), (2.1, .82), .05, .5, seed=14), grey=lime('灰石', ('#79746f', '#97908a', '#b3aca3'), 15), greyl=lime('灰石浅', ('#9a948c', '#b8b1a8', '#d3cac1'), 16),
    brick=stone('红砖', ('#894938', '#ad5e49', '#ce7962'), (.62, .24), .022, .35, seed=17), brickl=lime('砖拱', ('#965441', '#b16955', '#ca816b'), 18), brickd=stone('褐砖', ('#553b33', '#6b4f44', '#836456'), (.62, .24), .022, .35, seed=19), old=stone('老石墙', ('#94826a', '#b4a187', '#d4c0a6'), (1.1, .5), .05, .5, seed=20), plum=lime('绛墙', ('#442c39', '#5a3d4b', '#6f515f'), 21), ink=plain('墨墙', '#201d22', .7, 0, .25, 2, dirt=.5), inkl=plain('墨墙棱', '#353138', .6),
    slate=stone('石板瓦', ('#4f5159', '#666b73', '#80858d'), (.6, .45), .03, .3, seed=22, rough=.55), tile=plain('红瓦', '#bc5936', .75, 0, .32, .8, dirt=.6), tilec=plain('陶', '#a5583a', .7, 0, .25, .5, dirt=.5), patina=plain('铜绿', '#6a9485', .55, .3, .25, .8), copper=plain('紫铜', '#c46a3d', .28, .9, .15, .8), gold=plain('金漆', '#a67a35', .38, .7, .2, .6),
    wood=plain('木', '#5a4632', .75, 0, .3, .4), plank=plain('水塔木', '#6a4f38', .8, 0, .35, .35, dirt=.4), oak=plain('桶木', '#94653e', .6, 0, .3, .35, dirt=.4), crate=plain('木箱', '#b08d5e', .8, 0, .3, .3), mahog=plain('红木', '#552921', .32, 0, .25, .5, dirt=.5), mahogl=plain('红木线', '#5e3026', .3), frame=plain('窗框', '#1c1b1c', .45, .2), shutter=plain('白百叶', '#b9b3a6', .6, 0, .15, .5), shutterg=plain('绿百叶', '#4b6451', .65, 0, .2, .5),
    terrace=paving('露台', ('#98877b', '#ad9d90', '#c3b2a4'), (1.2, 1.2), .4, .04, 0), roofd=paving('屋面深', ('#535159', '#64636d', '#76747f'), (4.0, 2.4), .5, .05), roofb=paving('屋面褐', ('#6e6157', '#807266', '#928477'), (3.4, 2.2), .5, .05), yard=paving('天井', ('#494541', '#59534e', '#68615b'), (2, 1.4), .6),
    grass=grass(), tuft1=plain('草丛1', '#717136', .9), tuft2=plain('草丛2', '#8d8942', .9), tuft3=plain('草丛3', '#58602d', .9), soil=plain('土', '#584532', .95, 0, .3, .5), vine=plain('藤', '#6d7f42', .8, 0, .3, .3), vined=plain('藤深', '#4f6130', .8, 0, .3, .3), grape=plain('葡萄', '#3b1c33', .5), cypress=plain('柏', '#2e4127', .9, 0, .35, .35),
    truckw=plain('白卡车', '#fefffb', .35, 0, .12, 1.2, dirt=.4), truckg=plain('灰卡车', '#a1a8a9', .4, 0, .15, 1.2, dirt=.4), truckg2=plain('灰卡车2', '#bec0ba', .4, 0, .15, 1.2, dirt=.4), truckd=plain('底盘', '#25282a', .5, .2), graf1=plain('喷漆1', '#7d8790', .5, 0, .4, .7), graf2=plain('喷漆2', '#74525c', .5, 0, .4, .7), tentb=plain('蓝帐', '#3976a2', .7, 0, .15, .8), tentb2=plain('蓝帐2', '#4c8693', .7, 0, .15, .8), tentd=plain('帐杆', '#1c2f3d', .6), tentr=plain('红帐', '#a93d2a', .75, 0, .2, .8), chair=plain('折椅', '#2f3b33', .8),
    awnred=plain('红篷', '#96281e', .8, 0, .2, .6), awncream=plain('米篷', '#cfc09c', .8, 0, .2, .6), awngreen=plain('绿篷', '#3a5b46', .8, 0, .2, .6), velvet=plain('黑绒', '#0f0c11', .95, 0, .3, .3), carpet=plain('红毯', '#6a1218', .95), flagr=plain('绛旗', '#6d1a20', .85), flagw=plain('米旗', '#c9bda4', .85), clo1=plain('布1', '#26324a', .9), clo2=plain('布2', '#6d2129', .9), clo3=plain('布3', '#c4b99f', .9), clo4=plain('布4', '#4b5236', .9), clo5=plain('布5', '#8d6a36', .9), suit1=plain('衣1', '#20242c', .85), suit2=plain('衣2', '#54402f', .85), suit3=plain('衣3', '#5b1f25', .85))
MAT['zinc'] = plain('锌板', '#7f878b', .42, .35, .28, 1.4, dirt=.5)
def glow(name, c, day, on, off=.02): return {k: plain(name + k, c, .4, 0, .1, .6, v) for k, v in (('day', day), ('on', on), ('off', off))}
P_ = {**{k: {'day': glasspane(k + 'day', d), 'on': glasspane(k + 'on', o), 'off': glasspane(k + 'off', f)} for k, d, o, f in (('w1', .0, 1.25, .0), ('s1', .30, 1.7, .04), ('saw', .0, .62, .0))}, 'lampy': glow('灯泡', '#ffc56e', 1.3, 24), 'sheet': glow('字板', '#ffe2ae', .9, 5.5), 'poster': glow('海报', '#b8794c', .5, 2.4), 'boxlight': glow('灯箱', '#d8c39a', .5, 3.4), 'dial': glow('钟面', '#f0d6a4', .12, .72, .30), 'thead': glow('卡车灯', '#fff0d0', .1, 14), 'ttail': glow('卡车尾灯', '#b01414', .05, 3)}
MAT.update(w0=glasspane('黑窗', 0), wx=glasspane('别家的窗', .28 if NIGHT else 0, ('#a8662c', '#d9914a')), s0=glasspane('别家的店', .17 if NIGHT else .06, ('#a87a48', '#d8a868')))
OFF = {'city': (56, 85), 'truck': (136, 130), 'estate': (8, -16), 'band': (4, -16)} if TALL else {}              # 竖窗：哪几家搬到哪
def house(key, g): st = 'day' if not NIGHT else 'on' if key in LIT else 'off'; GROUP.setdefault(key, []).extend(g.put({**MAT, **{k: v[st] for k, v in P_.items()}}, key, (*OFF.get(key, (0, 0)), 0)))
for key, f in (('city', Hs.cityhall), ('venice', Hs.venice), *(() if TALL else (('church', Hs.church),)), ('wine', Hs.winery), ('estate', Hs.estate), ('band', Hs.theatre), ('tailor', Hs.tailor), ('truck', Hs.camp)): house(key, f())
BLOCKS = (((118, 16, 180, 52, 15), 0), ((13.5, 65, 60, 101, 18), 1), ((70, 67, 128, 101, 18), 0), ((138, 64, 190, 100, 18), 0), ((13.5, 111, 98, 155, 23), 0), ((110, 111, 190, 155, 22), 0), ((-190, 16, -129, 52, 15), 0), ((-130, 66, -82, 102, 18), 0), ((-190, 70, -140, 104, 17), 0), ((-72, 67, -13.5, 103, 18), 1), ((-185, 114, -120, 158, 21), 0), ((-110, 114, -13.5, 158, 22), 0),
    ((62, -42, 106, -18.0, 8.2), 1), ((114, -42, 170, -18.0, 9), 1), ((13.5, -92, 50, -57.5, 8.6), 1), ((62, -96, 118, -65.5, 8.6), 1), ((-136, -96, -83, -60, 8.4), 1), ((-78, -120, -13.5, -83, 7.6), 0))
if TALL: BLOCKS = (((82, 16, 130, 52, 15), 0), ((-130, 16, -80, 52, 15), 0), ((-130, 62, -76, 126, 17), 0), ((-13.5 - 60, 143, -13.5, 174, 19), 1), ((13.5, 128, 74, 168, 19), 0), ((80, 62, 130, 120, 17), 0), ((80, 128, 130, 168, 20), 0), ((-130, 134, -80, 172, 20), 0), ((-130, 180, -76, 220, 21), 0), ((-70, 180, -13.5, 220, 21), 0), ((13.5, 176, 74, 216, 21), 0), ((80, 176, 130, 216, 21), 0), ((62, -42, 106, -18.0, 8.2), 1), ((13.5, -92, 50, -60, 8.6), 1), ((62, -96, 118, -65.5, 8.6), 1), ((13.5, -140, 50, -102, 8.4), 0), ((58, -140, 110, -104, 8.4), 0), ((-130, -58, -80, -18, 8.4), 1), ((-130, -110, -86, -66, 8.4), 1), ((-76, -150, -13.5, -106, 7.6), 0))
for i, (a, shop) in enumerate(BLOCKS): house('fill', Hs.block(100 + i, *a, bool(shop)))
TOWERS = ((-42, 128, 16, 15, 92, 'lime', 'limel'), (36, 130, 15, 14, 78, 'grey', 'greyl'), (88, 90, 12.5, 12, 58, 'lime', 'limel'), (-104, 88, 12, 12, 54, 'limed', 'lime'), (158, 86, 13, 13, 66, 'grey', 'greyl'), (-162, 88, 13, 12, 60, 'grey', 'greyl'))
if TALL: TOWERS = ((-42, 158, 16, 15, 70, 'lime', 'limel'), (44, 148, 15, 14, 62, 'grey', 'greyl'), (104, 92, 12.5, 12, 58, 'lime', 'limel'), (-104, 92, 12, 12, 54, 'limed', 'lime'))
for i, a in enumerate(TOWERS): house('fill', Hs.tower(300 + i, *a))
MAT['tree1'], MAT['tree2'] = plain('树1', '#4d5f35', .85, 0, .35, .5, dirt=.5), plain('树2', '#5f6a38', .85, 0, .35, .5, dirt=.5)
gr = Hs.greens(TALL); street.walkers(gr, OFF); house('green', gr)

# ── 光 ──
TAG = ''
def tag(key): global TAG; TAG = key; return key in LIT or bool(JOBS)            # 按单子出图时八家的灯都建好，由 jobs.py 开关
def light(kind, at, to, e, col, **k):
    dx, dy = OFF.get(TAG, (0, 0)); at, to = (at[0] + dx, at[1] + dy, at[2]), (to[0] + dx, to[1] + dy, to[2])
    l = bpy.data.lights.new('灯', kind); l.energy = e; l.color = col; [setattr(l, a, v) for a, v in k.items()]; o = bpy.data.objects.new('灯', l); o.location = at; o.rotation_euler = (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o); GROUP.setdefault('灯' + TAG, []).append(o); return o
az, el = math.radians(-50), math.radians(33); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); side = Vector((math.cos(az), math.sin(az), 0))
light('SUN', d * 100, (0, 0, 0), .16 if NIGHT else 8.8, (.50, .64, 1) if NIGHT else (1, .80, .57), angle=math.radians(.5 if not NIGHT else 3))
wd = bpy.data.worlds.new('天'); s.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (.050, .100, .25, 1) if NIGHT else (.27, .39, .62, 1); b.inputs[1].default_value = .42 if NIGHT else .60
away = Vector((-math.sin(az), math.cos(az), 0))                                # 影子倒过去的方向
def shade(a, b, t0=-420, t1=420, up=900):
    """画外的高楼、云投下来的影子：地面上横着离路口 a 到 b 米、顺着影子方向 t0 到 t1 米的一块。只挡太阳"""
    v = [side * p + away * q + d * up for p, q in ((a, t0), (b, t0), (b, t1), (a, t1))]; me = bpy.data.meshes.new('挡'); me.from_pydata([tuple(q) for q in v], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('挡', me); s.collection.objects.link(o); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
# 光只留给法院和路口：左下几家在一栋高楼的影子里（影子到大街边为止），右上几家在另一片影子里，远处和右下全暗
if not NIGHT: [shade(*q) for q in ((-420, -84), (-70, -64), (-54, 420, -420, -39), (-15, 420, 44, 420), (-62, 420, 62, 420), (30, 420), *(((-84.5, -61, 62, 420),) if TALL else ()))]
else:
    warm = (1, .66, .34)
    for x, y, z in street.LAMPS: light('POINT', (x, y, z - .5), (x, y, 0), 150, (1, .60, .28), shadow_soft_size=.22)
    for x, y, a in street.HEADS: light('SPOT', (x, y, .55), (x + 10 * math.cos(a), y + 10 * math.sin(a), -.2), 500, (1, .86, .66), spot_size=.9, spot_blend=.8, shadow_soft_size=.1)
    if tag('court'):                                                          # g6：每根柱子脚下一盏往上打，廊里一点暖光
        for i in range(INFO['m']): u = CX - INFO['px'] + INFO['span'] * (i + .5) / INFO['m']; yy = CY + INFO['y0']; light('SPOT', (u, yy + .1, INFO['base'] + .25), (u, yy + 1.7, INFO['base'] + 12), 2600, warm, spot_size=1.15, spot_blend=.8, shadow_soft_size=.12)
        for i in range(5): u = CX - 28 + i * 14; light('POINT', (u, CY + INFO['y0'] + 5.2, INFO['base'] + 9), (u, 0, 0), 2600, warm, shadow_soft_size=.8)
        for sx in (-1, 1): light('SPOT', (CX + sx * 26, CY + INFO['y0'] - 5.8, .5), (CX + sx * 25.4, CY + INFO['y0'] + 1, 15), 2600, warm, spot_size=.95, spot_blend=.9, shadow_soft_size=.15)
        light('AREA', (CX, CY + INFO['y0'] - 1.4, INFO['eave'] - 2.6), (CX, CY + INFO['y0'] - 20, 0), 2200, warm, size=40, size_y=.6, shape='RECTANGLE')
        light('AREA', (CX, FRONT - 5, 1.2), (CX, CY + INFO['y0'], 17), 5200, warm, size=52, size_y=1.2, shape='RECTANGLE')       # 门前一排地灯，把整个正面托起来
        for i in range(7): u = CX - 24 + i * 8; light('SPOT', (u, CY + INFO['y0'] - 2.0, INFO['eave'] + .3), (u, CY + INFO['y0'] + 1.4, INFO['eave'] + 9), 120, warm, spot_size=1.5, spot_blend=.9, shadow_soft_size=.1)
    up = lambda x, y, z, h, e, w=1.0: light('SPOT', (x, y, z), (x, y + 1.3, z + h), e, warm, spot_size=w, spot_blend=.85, shadow_soft_size=.12)
    if tag('city'): [up(-106 + i * 4.1, 16.6, .3, 8, 520) for i in range(7)]; [up(-104.5 + i * 2.9, 28.4, 13.0, 7, 170) for i in range(7)]; light('AREA', (-94.4, 15.4, 7.2), (-94.4, 14.5, 0), 420, warm, size=9, size_y=1, shape='RECTANGLE')
    if tag('venice'): [up(a + 2.3 + i * 4.7, 17.0, 6.2, 7, 360) for a in (20, 40, 60) for i in range(3)]; [light('AREA', (a + 7, 16.6, 5.0), (a + 7, 12.0, 0), 520, warm, size=12, size_y=.8, shape='RECTANGLE') for a in (20, 40, 60)]; [light('POINT', (x, 27, 4.6), (x, 0, 0), 420, warm, shadow_soft_size=.3) for x in (37, 57)]
    if tag('wine'): [light('POINT', (-63.5 + i * 4.89, -38.9, 5.6), (0, 0, 0), 110, warm, shadow_soft_size=.15) for i in range(9)]; light('AREA', (-44, -39, 7.5), (-44, -43, 0), 900, warm, size=42, size_y=1.2, shape='RECTANGLE')
    if tag('estate'): [light('POINT', (x, -60.2, 3.4), (0, 0, 0), 150, warm, shadow_soft_size=.15) for x in (-72, -65, -58, -52)]; light('AREA', (-62, -59.6, 5), (-62, -65, 0), 500, warm, size=24, size_y=1, shape='RECTANGLE')
    if tag('band'): light('AREA', (-30, -65.2, 4.3), (-30, -65.2, 0), 900, (1, .72, .40), size=12.5, size_y=3, shape='RECTANGLE'); light('AREA', (-30, -67.4, 5.0), (-30, -74, 1.0), 900, (1, .74, .44), size=12, size_y=.8, shape='RECTANGLE'); [up(-39 + i * 3.6, -64.0, 5.9, 5, 150) for i in range(6)]
    if tag('tailor'): [light('POINT', (22.6 + i * 5.96, -41.2, 2.6), (0, 0, 0), 80, warm, shadow_soft_size=.2) for i in range(5)]; light('AREA', (34.5, -41.5, 4.0), (34.5, -45, 0), 700, warm, size=28, size_y=1, shape='RECTANGLE')
    if tag('truck'):
        light('POINT', (-88.6, -38.4, 2.4), (0, 0, 0), 420, (1, .62, .30), shadow_soft_size=.2); light('POINT', (-94.0, -25.2, 2.6), (0, 0, 0), 260, (1, .66, .34), shadow_soft_size=.2); [light('POINT', (x, y, .8), (0, 0, 0), 60, (1, .7, .4), shadow_soft_size=.3) for x, y in ((-101.6, -28.4), (-79, -39.6))]
        [light('SPOT', (x, y, 1.1), (x + 8 * math.cos(a), y + 8 * math.sin(a), 0), 420, (1, .88, .7), spot_size=.8, spot_blend=.8, shadow_soft_size=.1) for x, y, a in Hs.THEAD[::3]]

# ── 镜头、牌子 ──
tag(''); PITCH = 50; pr = math.radians(PITCH); v = Vector((0, -math.cos(pr), math.sin(pr))); cam = bpy.data.cameras.new('镜头'); co = bpy.data.objects.new('镜头', cam); s.collection.objects.link(co); s.camera = co; cam.clip_end = 9000; co.location = Vector((-2, -1, 0)) + v * 398; co.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); cam.angle = 2 * math.atan(math.tan(math.radians(16)) * OVER); 
if TALL: co.location = Vector((0, 13, 0)) + v * 560; cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2 * math.atan(84 / 560 * OVER)
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view
quat = co.rotation_euler.to_quaternion(); HR = 6.0; where = {}
if '--clean' not in A:
    SEATS = {'斥罪': (CX, CY + .7, INFO['roof'] + .1), '卢娜': (0, 50, street.ROAD), **Hs.SEAT, '忍冬': (80, 2.6, street.ROAD), '铃兰': (94.5, 2.6, street.ROAD), '拉普兰德': (0, -46, street.ROAD), '甘比诺': (72, -49.5, 0), '卡彭': (86.5, -49.5, 0)}
    if TALL: SEATS.update({'忍冬': (58.5, 2.6, street.ROAD), '铃兰': (72.5, 2.6, street.ROAD), '甘比诺': (55.5, -55.5, 0), '卡彭': (68.8, -55.5, 0)}); SEATS.update({n: (x + OFF[k][0], y + OFF[k][1], z) for k, who in (('city', ['伺夜']), ('truck', ['伊雷妮', '索默尔']), ('estate', ['露彼娜']), ('band', ['复奏'])) for n in who for x, y, z in [SEATS[n]]})
    for n, (x, y, z) in SEATS.items():
        c = Vector((x, y, z + HR * math.cos(pr) + 2.3)); q = G(); hexa = lambda R, t: [tuple(quat @ Vector((math.cos(math.pi / 2 + i * math.pi / 3) * R, math.sin(math.pi / 2 + i * math.pi / 3) * R, t)) + c) for i in range(6)]
        q.loft('steel@.05', [hexa(HR, -.55), hexa(HR, 0)]); q.loft('plate', [hexa(HR * .93, 0), hexa(HR * .93, .03)]); back = c + quat @ Vector((0, 0, -.6))
        if z > 1:                                                               # 屋顶上的：两榀三角钢架，底下压着横梁
            for sx in (-1, 1):
                u = x + sx * HR * .55; lo = c + quat @ Vector((sx * HR * .55, -HR * .66, -.6)); hi = c + quat @ Vector((sx * HR * .55, HR * .55, -.6)); q.tube('steel', [(u, lo.y, z), tuple(lo)], .13, 6); q.tube('steel', [(u, hi.y + 2.2, z), tuple(hi)], .13, 6); q.tube('steel', [(u, lo.y, z + .25), (u, hi.y + 2.2, z + .25)], .12, 6); q.tube('steel', [tuple(lo), (u, hi.y + 2.2, z + .3)], .08, 5); [q.cbox('steel', u, yy, z, .7, .7, .14) for yy in (lo.y, hi.y + 2.2)]
            for h in (-.45, .1): a_, b_ = [c + quat @ Vector((e * HR * .55, HR * h, -.62)) for e in (-1, 1)]; q.tube('steel', [tuple(a_), tuple(b_)], .09, 5)
        else: q.lathe('iron', x, y, [(1.1, z), (1.1, z + .22), (.5, z + .42), (.2, z + .6)], 18); lo = c + quat @ Vector((0, -HR * .8, -.5)); q.tube('steel', [(x, y, z + .3), tuple(lo)], .19, 8)
        GROUP.setdefault('牌', []).extend(q.put(MAT, n)); u, e = world_to_camera_view(s, co, c), world_to_camera_view(s, co, quat @ Vector((HR, 0, 0)) + c); where[n] = [u.x, 1 - u.y, e.x - u.x]
        TAG = '牌'
        if NIGHT: light('AREA', tuple(c + quat @ Vector((0, HR * 1.15, 2.6))), tuple(c + quat @ Vector((0, -HR * .3, 0))), 60, (1, .80, .56), size=6, size_y=.5, shape='RECTANGLE')
SG = {'新沃尔西尼法院': (CX, FRONT - 3.4, 0) if TALL or JOBS else None, **Hs.SIGN}
for k, n in (('city', '新沃尔西尼市政厅'), ('truck', '卡车互助会'), ('estate', '维尔蒂酒庄'), ('band', '黑绒幕乐团'), ('venice', '威尼斯家族')): SG[n] = (SG[n][0] + OFF.get(k, (0, 0))[0], SG[n][1] + OFF.get(k, (0, 0))[1], 0)
if TALL: SG['威尼斯家族'] = (38.5, 12.7, 0)          # 右边站着忍冬，往左让开
for n, at in SG.items():
    if at: u = world_to_camera_view(s, co, Vector(at)); where[n] = [u.x, 1 - u.y, 0]
json.dump(where, open(OUT.with_suffix('.json'), 'w'), ensure_ascii=False)
if JOBS: import jobs; jobs.run(globals()); sys.exit(0)
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '16'; s.render.filepath = str(OUT); print('面数', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.render.render(write_still=True); print('出图', OUT)
