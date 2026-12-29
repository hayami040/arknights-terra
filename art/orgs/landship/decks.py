"""罗德岛本舰里面三层：甲板 1 舰桥下层（精英干员）、2 中层（医疗部、宿舍、食堂、植物园）、3 下层（工程部、仓库、锅炉）。
依据：书 6_061、6_062 写的和画的，《罗德岛：明日》的舱室实景，官方分层图 Avg_60_i20（一层隔成几十间、中间一条通长的走廊）。哪间摆在哪、摆几件是自己定的。
单位米（1 米 = kit.U），x 船头负、船尾正；y 负是左舷（朝观众）。人站的位置在 site/orgs/landship/seats.js，乘 80 就是这里的米。
三层共用：通长走廊 y -4 到 4；大升降平台在 (8, 0)，三层对齐（书 6_060：“顶层甲板通过大型升降平台与其他甲板层级相连”）。"""
import json, math, pathlib, random
import bpy
from kit import *
import kit
HULL = [(-.67, -.35), (.60, -.35), (.60, -.41), (.93, -.41), (.93, .37), (.62, .37), (.62, .42), (-.67, .42), (-.67, .144), (-.27, .144), (-.27, -.083), (-.67, -.083)]
def decal(coll, name, x, y, wide, k, z=.05):
    """官方标志嵌在地面上，字头朝船的远侧。x、y、wide 是米"""
    P = json.loads((pathlib.Path(__file__).parent/'decals.json').read_text())[name]; xs, ys = [q[0] for p in P for q in p], [q[1] for p in P for q in p]; f = wide*U/(max(xs)-min(xs)); mx, my = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'
    for p in P:
        q = c.splines.new('POLY'); q.points.add(len(p)-1); q.use_cyclic_u = True
        for a, (u, v) in zip(q.points, p): a.co = ((u-mx)*f, (my-v)*f, 0, 1)
    c.materials.append(material(k)); o = bpy.data.objects.new(name, c); o.location = (x*U, y*U, z*U); coll.objects.link(o); return o
def ground(b, k, x0, x1, y0, y1, z=.02): b.b(k, x0, x1, y0, y1, -.02, z)
def spine(b, x1, k='f_way', lamps='lamp_c'):
    """通长走廊：反光的地、两侧橙边、贴地的灯带（官方背景 corridor_4）"""
    ground(b, k, -21, x1, -4, 4, .03); [b.strip('line_o', -21, x1, j*3.72-.10, j*3.72+.10, .04) for j in (-1, 1)]; [b.strip('line_w', x, x+2.2, -.06, .06, .04) for x in range(-20, int(x1)-3, 5) if not 3 < x < 13]
    lift(b, 8, 0, glowing=lamps)
def edges(b, P, gaps=()):
    """甲板外沿的栏杆"""
    for (x, y), (X, Y) in zip(P, P[1:]): rail(b, [(x, y), (X, Y)], 1.0, 'grey', 2.6)

# ================= 第一层 =================
def deck1(b, coll):
    r = b.r; slab(b, HULL, seed=1); spine(b, 72.8)
    hullwall(b, -18.8, 72.8, 27.2, step=3.05, watt=.022, every=3); sidewall(b, 72.8, -26.4, 27.2)
    # 情报中心：背墙一排大屏，两排操作台，机柜
    ground(b, 'f_dark', -18.8, 3.6, 4.2, 27.0); cutwall(b, -18.8, 4.2, -18.8, 27, 2.6); cutwall(b, 3.8, 4.2, 3.8, 27, 2.2); glasswall(b, -18.7, 3.7, 4.2, doors=[(-9, 2.2)])
    for i in range(5): w = 3.6; x = -16.2+i*4.05; bigscreen(b, x-w/2, x+w/2, 26.5, 1.1, 3.4, ('text', 'graph', 'map', 'plan', 'text')[i])
    b.lamp('#7fdcf2', .11, -8, 25.2, 2.4, 19, 1.4)
    for x in (-14.6, -10.4, -6.2, -2.0): console(b, x, 20.6, 0, 3.4); chair(b, x-.8, 19.4, .2); chair(b, x+.8, 19.4, -.3)
    for x in (-15.6, -11.2, -6.8): console(b, x, 14.6, 0, 3.4); chair(b, x-.8, 13.4, .2); chair(b, x+.7, 13.4, -.2)
    [server(b, .4+j*1.0, 22.6-i*3.2) for i in range(4) for j in range(3)]; [server(b, -17.6+j, 8.6) for j in range(4)]
    b.cy('steel2', -4.2, 9.6, 2.1, 0, .7, 28, .8); b.cy('black', -4.2, 9.6, 1.9, .7, .8, 28); b.cy('scr', -4.2, 9.6, 1.7, .8, .84, 28); b.spot('#7fdcf2', .02, -4.2, 9.6, 1.8, .8); [b.c('line_o', -4.2+3*math.cos(h), 9.6+3*math.sin(h), .0, .3, .3, .05) for h in (i*math.pi/4 for i in range(8))]
    # 精英干员会议厅：长桌、椅子、背墙的屏
    ground(b, 'f_office', 12.4, 41.6, 4.2, 27.0); cutwall(b, 12.2, 4.2, 12.2, 27, 2.2); cutwall(b, 41.8, 4.2, 41.8, 27, 2.2); glasswall(b, 12.3, 41.7, 4.2, doors=[(18, 2.4), (36, 2.4)]); b.strip('rug_b', 15.6, 38.4, 8.4, 22.4, .035); b.frame('line_y', 15.6, 38.4, 8.4, 22.4, .10, .045)
    T = [(27+7.4*math.copysign(abs(math.cos(h))**.6, math.cos(h)), 15.2+2.5*math.copysign(abs(math.sin(h))**.6, math.sin(h))) for h in (i*2*math.pi/40 for i in range(40))]; b.prism('dark', [(27+(x-27)*.78, 15.2+(y-15.2)*.7) for x, y in T], 0, .72); b.prism('wood', T, .72, .84); b.prism('scr', [(27+(x-27)*.42, 15.2+(y-15.2)*.4) for x, y in T], .84, .87)
    for i in range(7): x = 21+i*2.0; chair(b, x, 11.7, r.uniform(-.2, .2)); chair(b, x, 18.7, math.pi+r.uniform(-.2, .2)); [b.c('papers', x+r.uniform(-.2, .2), y, .84, .3, .4, .03, r.uniform(-.3, .3)) for y in (13.4, 17)]
    chair(b, 18.6, 15.2, -math.pi/2); chair(b, 35.4, 15.2, math.pi/2)
    bigscreen(b, 20.6, 27.6, 26.5, 1.0, 3.5, 'map'); bigscreen(b, 28.2, 33.4, 26.5, 1.0, 3.5, 'text'); b.lamp('#d8f2f8', .05, 27, 25.4, 2.4, 12, 1.0); [plant(b, x, y, 1.5) for x, y in ((13.6, 25.6), (40.4, 25.6), (13.6, 6), (40.4, 6))]; shelf(b, 16, 26, 0, 2.6); shelf(b, 37.8, 26, 0, 2.6)
    hanger(b, 17, 37, 12.6, 3.7, n=4, watt=.030); hanger(b, 17, 37, 18.4, 3.7, n=4, watt=.030)
    # 军械库：洞洞板上的武器、工作台、柜子
    ground(b, 'f_store', 42, 72.6, 4.2, 27.0); glasswall(b, 42, 72.6, 4.2, doors=[(48, 2.4), (62, 2.4)]); cutwall(b, 57.4, 12, 57.4, 27, 2.2)
    for x in (45, 49.2, 53.4, 60.6, 64.8, 69):
        b.b('steel2', x-1.8, x+1.8, 26.4, 26.7, .5, 3.0); b.c('lamp_c', x, 26.2, 3.02, 3.2, .16, .08); b.lamp('#dcebff', .014, x, 25.6, 3.1, 3.2, .3)
        for i in range(8): z = r.uniform(.8, 1.2); b.c(r.choice(['dark', 'black', 'grey', 'chrome']), x-1.5+i*.43, 26.3, z, .10, .08, r.uniform(.9, 1.7)); b.c(r.choice(['orange', 'dark', 'grey']), x-1.5+i*.43, 26.28, z+.2, .2, .1, .24)
    for x in (46, 51.6, 62.4, 68): bench(b, x, 20.4, 0, 3.2); [crate(b, x-1.4+i*1.1, 16.4+r.uniform(-.3, .3), 0, .9, r.uniform(-.2, .2)) for i in range(3)]
    locker(b, 45.4, 10.4, 0, 7); locker(b, 52, 10.4, 0, 7); locker(b, 70, 10.4, 0, 7, 'steel2'); [b.c('mat', 60+i*2.4, 8, .4, 2.0, .7, .12) for i in range(3)]
    hanger(b, 44, 56, 14, 3.6, n=2, watt=.028); hanger(b, 59, 71.6, 14, 3.6, n=2, watt=.028)
    # 休息室：木地板、暖灯、沙发、吧台
    ground(b, 'f_wood', -18.8, 11.8, -26.2, -4.2); cutwall(b, -18.8, -26.2, -18.8, -4.2, 2.0, k='wall_w'); cutwall(b, 12, -26.2, 12, -4.2, 2.0, k='wall_w'); glasswall(b, -18.7, 11.9, -4.2, doors=[(-6, 2.4)]); b.b('wall_w', -18.8, 12, -26.5, -26.2, 0, .7); b.b('cut', -18.8, 12, -26.5, -26.2, .7, .76)
    b.strip('rug_r', -16.6, -8.4, -23, -12, .04); b.frame('rug_y', -16.6, -8.4, -23, -12, .35, .045); sofa(b, -12.5, -12.6, 0, 4.4); sofa(b, -16, -17.4, math.pi/2, 3.4, 'sofa_o'); sofa(b, -9, -17.4, -math.pi/2, 3.4, 'sofa_o'); b.c('wood_l', -12.5, -17.4, 0, 2.8, 1.6, .5); [b.c('books', -13.3+i*.5, -17.4+r.uniform(-.4, .4), .5, .3, .4, .06+.05*i, r.random()) for i in range(4)]
    b.b('wood', 1.0, 10.8, -8.2, -7.2, 0, 1.15); b.b('wood_l', .8, 11, -8.5, -7.1, 1.15, 1.25); [b.cy('sofa_o', 1.8+i*1.7, -9.6, .34, .72, .86, 12) or b.cy('dark', 1.8+i*1.7, -9.6, .06, 0, .72, 6) for i in range(6)]; shelf(b, 3.6, -5.2, 0, 4.4, 2.4, .5, 4, 'wood', 'bottles'); shelf(b, 8.6, -5.2, 0, 4.0, 2.4, .5, 4, 'wood', 'bottles'); b.b('lamp_w', 1, 10.8, -5.42, -5.36, 2.42, 2.50); b.lamp('#ffcf90', .045, 6, -6.4, 2.6, 9, .5)
    [(b.cy('wood_l', x, y, .8, .70, .78, 20), b.cy('dark', x, y, .07, 0, .7, 8), [chair(b, x+1.15*math.cos(h), y+1.15*math.sin(h), h+math.pi/2, 'sofa') for h in (.5, 2.4, 4.4)]) for x, y in ((2.6, -14.6), (7.6, -15.4), (4.8, -20.8), (9.4, -22))]
    b.c('green_m', -2.6, -22, .7, 3.2, 1.7, .14); b.c('wood', -2.6, -22, .84, 3.4, .10, .1); [b.c('wood', -2.6+i*1.4, -22+j*.7, 0, .16, .16, .7) for i in (-1, 1) for j in (-1, 1)]; [plant(b, x, y, 1.7, 'leaf2') for x, y in ((-17.6, -5.6), (-17.6, -24.8), (10.8, -25), (-1.2, -5.8))]; shelf(b, -14.4, -5.2, 0, 4, 2.0, fill='books')
    for x, y in ((-12.5, -17.4), (-2.6, -22), (5, -18)): b.lamp('#ffc98a', .05, x, y, 3.8, 5, 3)
    hanger(b, -17.4, -7.6, -15, 3.6, 'wood', 2, 'lamp_w', '#ffc98a', .03); hanger(b, 1, 11, -18, 3.6, 'wood', 2, 'lamp_w', '#ffc98a', .03)
    # 中庭：地上嵌 E.O.，两侧陈列柜
    ground(b, 'f_hall', 12.2, 43.8, -26.2, -4.0, .03); b.frame('line_w', 13.4, 42.6, -25.2, -5.2, .12, .04); decal(coll, 'eoSolid', 28, -14.8, 22, 'grey', .045); cutwall(b, 44, -26.2, 44, -4.2, 2.0)
    [column(b, x, y, 3.8, 1.0) for x, y in ((14.6, -6), (24, -6), (32.6, -6), (41.8, -6))]
    for x in (19.2, 28.3, 37.2): b.c('steel2', x, -6.0, 0, 4.2, 1.1, .8); b.b('pane', x-2, x+2, -6.5, -5.5, .8, 1.9); b.c('lamp_c', x, -5.52, 1.86, 3.8, .06, .06); [b.c(r.choice(['orange', 'chrome', 'white', 'red', 'yellow']), x-1.5+i*.75, -6, .8, .3, .24, r.uniform(.3, .8)) for i in range(5)]; b.lamp('#e4f2ff', .012, x, -6.2, 1.9, 4, .8)
    b.b('steel', 12.2, 44, -26.5, -26.2, 0, .6); b.b('cut', 12.2, 44, -26.5, -26.2, .6, .66); [b.c('sofa', x, -24.6, .3, 3.4, .8, .16) or b.c('dark', x, -24.6, 0, 3.0, .5, .3) for x in (24, 31)]
    for x in (19, 28.3, 37.4): b.lamp('#d7e8fb', .055, x, -13, 4.2, 6, 4)
    [b.strip('lamp_c', x-.06, x+.06, -24.6, -5.8, .05) for x in (13.9, 42.1)]
    # 训练场：垫子、白方块掩体、靶子
    ground(b, 'f_train', 44.2, 72.6, -26.2, -4.2); glasswall(b, 44.2, 72.7, -4.2, doors=[(50, 2.4)]); b.b('steel', 44, 72.8, -26.5, -26.2, 0, .6); b.b('cut', 44, 72.8, -26.5, -26.2, .6, .66); b.strip('mat', 46, 56, -23.6, -13.6, .05); b.frame('line_w', 46.4, 55.6, -23.2, -14, .12, .06); b.flat('line_w', poly(28, 2.4, 0, 51, -18.6), .062); b.flat('mat', poly(28, 2.2, 0, 51, -18.6), .066)
    for x, y, w, d, h in ((59, -8, 2.4, 1.2, 1.3), (62.4, -10.4, 1.3, 1.3, 2.0), (65.2, -7.6, 3.0, 1.1, 1.0), (69.4, -11, 1.4, 2.6, 1.6), (59.6, -14.4, 1.2, 2.4, 1.1), (64.4, -15.2, 2.6, 1.2, 1.4), (69, -18, 1.4, 1.4, 2.2), (60.4, -20.6, 2.8, 1.1, 1.0), (47, -8.6, 1.4, 1.4, 1.8), (50.6, -10.2, 2.6, 1.1, 1.0)): b.c('white', x, y, .05, w, d, h); b.c('orange', x, y, .05+h*.5, w+.02, d+.02, .1)
    for x in (61.2, 66.8, 70.8): b.cy('dark', x, -5.4, .07, 0, 1.2, 6); b.c('white', x, -5.4, 1.1, .8, .12, 1.0); b.c('red', x, -5.48, 1.45, .3, .04, .3)
    hanger(b, 45.4, 71.6, -11.8, 3.8, n=5, watt=.030); hanger(b, 57.4, 71.6, -19, 3.8, n=3, watt=.030)
    [b.strip('line_y', 57.4, 72.4, y-.06, y+.06, .05) for y in (-12.8, -17, -22.6)]
    # 走廊
    for x in (-16, -6, 18, 28, 38, 48, 58, 68): b.lamp('#dcecff', .030, x, 0, 3.4, 5, 1.0)
    for x in (22, 34, 46, 58, 70): b.c('steel2', x, 3.4, 0, 2.2, .7, .5); plant(b, x+1.9, 3.3, 1.2)
    # 船尾外沿的平台
    rail(b, [(48.4, -32.2), (73.8, -32.2), (73.8, 29)], 1.05, 'yellow', 2.4); [unit(b, x, -29.5, w, 2.0, h, 0, k) for x, w, h, k in ((51.4, 3.0, 1.5, 'grey'), (55.6, 2.2, 1.1, 'steel'), (59.8, 3.6, 1.8, 'grey'), (64.6, 2.4, 1.3, 'white'), (69.4, 3.4, 1.5, 'steel'))]; [b.tube(k, [(49, y, .3), (72.6, y, .3)], q) for k, y, q in (('copper', -27.6, .16), ('grey', -28.0, .12))]
    offices(b, -52, -23.2, -26.4, -8); hangar(b, -52, -23.2, 12.8, 32)
def fore(b, x0, x1, y0, y1, k='wall', lamps='lamp_c', h=3.6, near=.6):
    """船头两叉上的舱：远侧和右侧高墙，近侧和左侧矮墙"""
    hullwall(b, x0, x1, y1, h, k, lamps, 2.9, pipes=False); b.b('steel', x0-.25, x1+.25, y0-.3, y0, 0, near); b.b('cut', x0-.25, x1+.25, y0-.3, y0, near, near+.06); b.b('steel', x0-.3, x0, y0, y1, 0, near); b.b('cut', x0-.3, x0, y0, y1, near, near+.06); cutwall(b, x1, y0, x1, y1, h*.72, .3, k, doors=[(2.2, 2.0), (y1-y0-2.6, 2.0)])
def offices(b, x0, x1, y0, y1):
    """各部门办公室（书 6_061；《明日》3:38 的屋子：长桌、台灯、墙上钉满图纸的板、百叶窗）"""
    r = b.r; ground(b, 'f_office', x0, x1, y0, y1); fore(b, x0, x1, y0, y1); n = 4; w = (x1-x0)/n
    for i in range(n):
        a = x0+i*w; i and cutwall(b, a, y1-8.2, a, y1, 2.2); m = a+w/2; b.strip(['rug_b', 'rug_y', 'rug_r', 'rug_b'][i], a+1.1, a+w-1.1, y1-6.6, y1-2.2, .035)
        b.b('grey', m-2.4, m-.2, y1-.20, y1-.10, 1.2, 2.7); [b.b('papers', m-2.3+j*.42, m-2.3+j*.42+.32, y1-.24, y1-.20, 1.3+r.random()*.5, 2.0+r.random()*.5) for j in range(5)]; b.b('white', m+.3, m+2.6, y1-.14, y1-.08, 1.1, 2.75); [b.b('blind', m+.4, m+2.5, y1-.22, y1-.16, 1.22+j*.25, 1.22+j*.25+.12) for j in range(6)]
        desk(b, m, y1-4.4, 0, 3.0, 1.2, 'wood', 2); shelf(b, a+1.3, y1-.7, 0, 1.6, 2.0); plant(b, a+w-1.0, y1-1.1, 1.5); [b.c('boxes', a+1+j*.8, y1-7.2, 0, .7, .6, .5+.2*j) for j in range(2)]; b.c('lamp_w', m-1.2, y1-4.2, 1.25, .5, .16, .06); b.spot('#ffe0b0', .010, m-1.1, y1-4.6, 1.6, .3); b.lamp('#e6eeff', .020, m, y1-3.4, 3.3, 3.4, 1.6)
    glasswall(b, x0, x1, y1-8.4, 2.2, doors=[(x0+w*(i+.5), 1.8) for i in range(n)])
    for i in range(6): desk(b, x0+3+i*4.6, y0+5.6, 0, 2.2, 1.0, 'grey', 1+i % 2); desk(b, x0+3+i*4.6, y0+2.0, 0, 2.2, 1.0, 'grey', 1+(i+1) % 2)
    [b.c('blue', x0+5.3+i*4.6, y0+3.9, 0, .10, 6.4, 1.25) for i in range(5)]; [b.b('cut', x0+5.25+i*4.6, x0+5.35+i*4.6, y0+.7, y0+7.1, 1.25, 1.30) for i in range(5)]
    hanger(b, x0+.6, x1-1, y0+3.6, 3.4, n=6, watt=.018, w=2.6)
def hangar(b, x0, x1, y0, y1):
    """飞行器库（书 6_061 “飞行器库”）：停着一架飞行器、几架无人机，头顶一道行车"""
    r = b.r; ground(b, 'f_store', x0, x1, y0, y1); fore(b, x0, x1, y0, y1, lamps='lamp_c'); cx, cy = x0+10.4, (y0+y1)/2-.6
    b.frame('line_y', x0+1.4, x0+19.2, y0+1.4, y1-2.2, .22, .035); b.strip('line_y', x0+1.4, x0+19.2, cy-.08, cy+.08, .035); b.flat('line_w', poly(36, 4.4, 0, cx, cy), .036); b.flat('f_store', poly(36, 4.1, 0, cx, cy), .040); aircraft(b, cx, cy, .10, 1.12)
    [drone(b, x1-5.6, y, .45, .2, 1.35) for y in (y0+3.2, y0+7.8, y0+12.4)]; [(b.b('steel2', x1-7.4, x1-3.8, y-1.7, y+1.7, 0, .42), b.frame('haz', x1-7.5, x1-3.7, y-1.8, y+1.8, .24, .43)) for y in (y0+3.2, y0+7.8, y0+12.4)]
    [bench(b, x0+3+i*3.2, y1-1.2, 0, 2.8) for i in range(3)]; locker(b, x0+15, y1-.8, 0, 6, 'steel2'); [crate(b, x0+2.6+(i % 4)*1.1, y0+2.6+(i//4)*1.2, 0, .95, r.uniform(-.1, .1)) for i in range(7)]; [b.cy('red' if i % 2 else 'cans', x1-1.6, y0+2+i*.8, .32, 0, 1.0, 12) for i in range(4)]; forklift(b, x1-10.4, y0+3, .4)
    b.b('yellow', x0+.6, x1-1.2, cy-.22, cy+.22, 4.4, 4.9); [b.c('steel', x, cy, 0, .4, .6, 4.4) for x in (x0+.8, x1-1.4)]; b.c('dark', x0+15.6, cy, 3.9, 1.3, 1.1, .6); b.tube('chrome', [(x0+15.6, cy, 3.9), (x0+15.6, cy, 2.6)], .05); [b.b('haz', x-.02, x+.6, cy-.23, cy+.23, 4.4, 4.92) for x in (x0+.6, x1-1.9)]
    [b.lamp('#d9ecff', .045, x, cy, 4.3, 5, 3) for x in (x0+5, x0+13, x1-5)]; [b.c('lamp_c', x, cy, 4.34, 2.4, .2, .06) for x in (x0+5, x0+11, x1-6)]

# ================= 第二层 =================
def dorms(b, x0, x1, y0, y1, seed):
    """干员宿舍：中间走道，两边各四间，每间的布置、灯色都不一样"""
    r = random.Random(seed); ground(b, 'f_wood', x0, x1, y0, y1); fore(b, x0, x1, y0, y1, 'wall_w', 'lamp_w'); n = 4; w = (x1-x0)/n; m = (y0+y1)/2; ground(b, 'f_way', x0, x1, m-1.3, m+1.1, .035); [b.strip('line_o', x0, x1, y-.06, y+.06, .045) for y in (m-1.2, m+1.0)]
    for row, (a0, a1) in enumerate(((m+1.2, y1), (y0, m-1.4))):
        glasswall(b, x0, x1, a0 if row == 0 else a1, 2.1, 'wood', [(x0+w*(i+.5)+(1.6 if i % 2 else -1.6), 1.4) for i in range(n)], 1.8)
        for i in range(n):
            a = x0+i*w; i and cutwall(b, a, a0, a, a1, 2.1, k='wall_w'); d = a1-a0; flip = r.random() < .5; X = lambda v: a+(w-v if flip else v); f = math.pi if flip else 0
            b.strip(r.choice(['rug_r', 'rug_b', 'rug_y']), a+2.2, a+w-1.6, a0+1.8, a1-2.0, .04); bed(b, X(1.7), a1-1.1, f); r.random() < .8 and bed(b, X(1.7), a0+1.3, f)
            desk(b, X(5.2), a1-1.0, 0, 1.9, .8, 'wood_l', 1, 'sofa_o', r.choice(['scr', 'scr_w', 'scr_o'])); shelf(b, X(3.6), a1-.5, 0, 1.3, 2.0, k='wood'); r.random() < .7 and plant(b, X(w-.8), a0+1.1, 1.3, r.choice(['leaf1', 'leaf2'])); r.random() < .6 and sofa(b, X(5.2), a0+2.6, math.pi if r.random() < .5 else 0, 2.0, r.choice(['sofa', 'sofa_o'])); b.c('wood', X(3.3), a0+1.2, 0, .6, .6, .55); b.cy('lamp_w', X(3.3), a0+1.2, .17, .62, .92, 10, .7)
            warm = r.choice(['#ffc27a', '#ffd09a', '#ffb871', '#ffdcb4']); lit = r.random() < .84; b.lamp(warm, .036 if lit else .006, a+w/2, (a0+a1)/2, 3.4, 3.6, 2.4); lit and b.spot(warm, .009, X(3.3), a0+1.2, 1.3, .3)
def canteen(b, x0, x1, y0, y1):
    """食堂（书 6_061 和官方背景）：黄绿的光、黄地、木面长桌、蓝椅子、后面一道亮着的厨房、螺旋楼梯"""
    r = b.r; ground(b, 'f_can', x0, x1, y0, y1, .03); hullwall(b, x0, x1, y1, 3.9, 'wall_o', 'lamp_y', 3.0, '#ffe9a0', .02); cutwall(b, x0, y0, x0, y1, 2.0, k='wall_o'); cutwall(b, x1, y0, x1, y1, 2.4, k='wall_o'); glasswall(b, x0, x1, y0, 2.2, doors=[(x0+6, 3), (x1-7, 3)]); [b.strip('line_y', x0+.6, x1-.6, y-.10, y+.10, .045) for y in (y0+1.4, y1-6.4)]
    b.b('chrome', x0+7, x1-2, y1-4.6, y1-3.6, 0, 1.05); b.b('wood_l', x0+6.8, x1-1.8, y1-4.9, y1-3.5, 1.05, 1.14); b.b('chrome', x0+7, x1-2, y1-1.5, y1-.4, 0, 1.1); [b.c('dark', x0+8.4+i*2.6, y1-.95, 1.1, 1.5, .7, .12) for i in range(8) if x0+9+i*2.6 < x1-2]; b.b('chrome', x0+8, x1-3, y1-1.7, y1-.3, 2.5, 3.0); b.b('lamp_y', x0+8.2, x1-3.2, y1-1.74, y1-1.68, 2.56, 2.64); b.lamp('#fff0b8', .12, (x0+x1)/2+2, y1-2.6, 2.9, x1-x0-9, 1.2)
    [b.c(r.choice(['chrome', 'white', 'cans', 'orange']), x0+7.6+i*.95, y1-4.2, 1.14, .6, .6, r.uniform(.1, .4)) for i in range(int((x1-x0-10)/.95))]
    X = x0+3.4; Y = y1-3.4                                      # 螺旋楼梯
    b.cy('white', X, Y, .20, 0, 4.4, 10); W = 14; f = lambda q: math.pi*.9+q*.46
    for i in range(W): h = f(i); b.prism('white', [(X, Y), (X+1.9*math.cos(h), Y+1.9*math.sin(h)), (X+1.9*math.cos(h+.52), Y+1.9*math.sin(h+.52))], .24+i*.27, .34+i*.27); b.tube('chrome', [(X+1.85*math.cos(h+.2), Y+1.85*math.sin(h+.2), .3+i*.27), (X+1.85*math.cos(h+.2), Y+1.85*math.sin(h+.2), 1.2+i*.27)], .03, 4)
    b.tube('chrome', [(X+1.85*math.cos(f(q*.25)+.2), Y+1.85*math.sin(f(q*.25)+.2), 1.2+q*.25*.27) for q in range(W*4-3)], .06, 6)
    nx, ny = 5, 4; dx, dy = (x1-x0-2.4)/nx, (y1-y0-9.0)/ny
    for i in range(nx):
        for j in range(ny):
            x, y = x0+1.4+(i+.5)*dx, y0+2.2+(j+.5)*dy; b.c('wood_l', x, y, .70, dx*.74, 1.25, .08); [b.c('chrome', x+q*dx*.26, y, 0, .10, .95, .70) for q in (-1, 1)]
            for q in range(4): u = x-dx*.28+q*dx*.187; [r.random() < .93 and chair(b, u+r.uniform(-.06, .06), y+s*1.12+r.uniform(-.1, .1), (0 if s < 0 else math.pi)+r.uniform(-.25, .25)) for s in (-1, 1)]; r.random() < .55 and (b.c('white', u, y+r.choice((-.3, .3)), .78, .46, .32, .04), b.cy('cans', u+.1, y+.1, .07, .78, .95, 8))
    [hanger(b, x0+1.6, x1-1.6, y0+2.2+(j+.5)*dy, 3.7, n=5, lamp='lamp_y', colour='#ffe690', watt=.032, w=2.4, k='grey') for j in (0, 2)]
def garden(b, x0, x1, y0, y1):
    """植物园（官方背景 rhodesgreenhouse）：白框玻璃房、花池、小树、弯木长椅、橙色的雕塑"""
    r = b.r; ground(b, 'f_soil', x0, x1, y0, y1, .03); cutwall(b, x0, y0, x0, y1, 1.2, k='wall_g'); cutwall(b, x1, y0, x1, y1, 1.2, k='wall_g'); m = (x0+x1)/2
    def bed_(P, trees=(), n=60, h=.55, kinds=('leaf1', 'leaf2', 'leaf3')):
        b.prism('white', P, 0, h, 'soil'); xs, ys = [p[0] for p in P], [p[1] for p in P]
        for _ in range(int(n*2.4)):
            x, y = r.uniform(min(xs)+.2, max(xs)-.2), r.uniform(min(ys)+.2, max(ys)-.2)
            if C.inside((x, y), P): foliage(b, x, y, h, r.uniform(.42, .95), 26, r.choice(kinds), r.uniform(.30, .52))
        for x, y, z, q, k in trees:
            top = (x+r.uniform(-.3, .3), y+r.uniform(-.2, .2), h+z); b.tube('bark', [(x, y, h), (x+r.uniform(-.2, .2), y, h+z*.5), top], .13, 6)
            for _ in range(11): u, v = r.uniform(-q, q)*.75, r.uniform(-q, q)*.75; b.tube('bark', [(x, y, h+z*.55), (x+u*.8, y+v*.8, h+z)], .05, 4); foliage(b, x+u, y+v, h+z-.45+r.uniform(-.35, .75), q*r.uniform(.55, .85), 60, k, .40)
    import citykit as C
    bed_([(x0+.8, y1-5.4), (m-2, y1-4.0), (m-2, y1-.6), (x0+.8, y1-.6)], [(x0+3, y1-2.4, 2.8, 1.5, 'leaf1'), (x0+7.4, y1-2.2, 2.2, 1.2, 'leaf2')], 46); bed_([(m+1.4, y1-4.0), (x1-.8, y1-5.8), (x1-.8, y1-.6), (m+1.4, y1-.6)], [(m+4.8, y1-2.2, 2.6, 1.4, 'leaf2'), (x1-3.2, y1-2.8, 3.0, 1.6, 'leaf1')], 46)
    bed_([(x0+.8, y0+.8), (x0+9, y0+.8), (x0+10.6, y0+4.6), (x0+4, y0+7.6), (x0+.8, y0+7.0)], [(x0+3.2, y0+4.6, 1.9, 1.3, 'leaf3')], 60, .45); bed_([(x1-10, y0+.8), (x1-.8, y0+.8), (x1-.8, y0+8), (x1-5.6, y0+8.4), (x1-11, y0+4.4)], [(x1-3, y0+4.8, 2.0, 1.3, 'leaf1')], 64, .45); bed_(poly(18, 2.3, 0, m-.4, (y0+y1)/2-.4), [(m-.4, (y0+y1)/2-.4, 2.6, 1.7, 'leaf2')], 16, .5)
    for x, y, a in ((m-6.4, (y0+y1)/2+.4, .5), (m+5.6, (y0+y1)/2+1.2, 2.5), (m-1, y0+3.2, .1)): 
        with b.at(x, y, 0, a): P = [(1.9*math.cos(h), 1.2*math.sin(h)) for h in (q*math.pi/12+.2 for q in range(11))]; [b.c('wood_l', (P[i][0]+P[i+1][0])/2, (P[i][1]+P[i+1][1])/2, .32, .62, .66, .12, math.atan2(P[i+1][1]-P[i][1], P[i+1][0]-P[i][0])) for i in range(10)]; [b.c('dark', *P[i], 0, .12, .4, .32) for i in (1, 5, 9)]
    with b.at(m+7.4, (y0+y1)/2-1.2): b.cy('dark', 0, 0, .5, 0, .2, 12); b.tube('orange', [(0, 0, .2), (.2, 0, 1.2), (-.3, .1, 2.1), (.5, 0, 2.9)], .10, 6); b.add('orange', [(-1.0, 0, 2.2), (-.2, .3, 2.0), (.6, .1, 2.6), (1.3, -.2, 3.5), (.4, -.3, 3.0), (-.5, -.2, 2.6)], [(0, 1, 2, 3, 4, 5)])
    H = 4.4; n = 7; [b.c('white', x0+.2+(x1-x0-.4)*i/n, y1-.15, 0, .14, .14, H) for i in range(n+1)]; [b.tube('white', [(x0+.2, y1-.15, z), (x1-.2, y1-.15, z)], .06, 4) for z in (1.6, 3.0, H)]; b.b('pane_g', x0+.2, x1-.2, y1-.16, y1-.13, .1, H)
    [b.c('white', x, y0+.15, 0, .14, .14, 1.1) for x in (x0+.2+(x1-x0-.4)*i/n for i in range(n+1))]; b.tube('white', [(x0+.2, y0+.15, 1.1), (x1-.2, y0+.15, 1.1)], .06, 4)
    for i in range(0, n+1, 2): x = x0+.2+(x1-x0-.4)*i/n; b.tube('white', [(x, y1-.15, H), (x, y1-6.5, H+.7)], .06, 4)
    b.tube('white', [(x0+.2, y1-6.5, H+.7), (x1-.2, y1-6.5, H+.7)], .06, 4); [b.c('lamp_m', x0+3+(x1-x0-6)*i/3, y1-6.5, H+.52, 1.6, .12, .05) for i in range(4)]
    [b.lamp('#f3ffdc', .16, x0+(x1-x0)*q, (y0+y1)/2+2, 5.2, 7, 7) for q in (.22, .5, .78)]
def ward(b, x, y, a=0, busy=True):
    """一张病床和它的家当（《明日》2:38、2:50）：护栏床、监护仪、输液架、地上的橙框"""
    r = b.r
    with b.at(x, y, 0, a):
        b.c('grey', 0, 0, .22, 1.2, 2.1, .1); [b.cy('dark', i*.45, j*.85, .10, 0, .22, 8) for i in (-1, 1) for j in (-1, 1)]; b.c('white', 0, 0, .46, 1.15, 2.3, .10); b.c('sheet', 0, -.15, .56, 1.05, 1.8, .13); b.c('pillow', 0, .82, .56, .72, .42, .18); [b.tube('white', [(i*.60, -.6, .60), (i*.60, -.6, .92), (i*.60, .5, .92), (i*.60, .5, .60)], .035, 5) for i in (-1, 1)]; b.c('white', 0, 1.16, .5, 1.1, .06, .62); b.c('white', 0, -1.16, .5, 1.1, .06, .38)
        b.tube('chrome', [(.95, .9, 0), (.95, .9, 2.1)], .03, 5); b.c('pillow', .95, .84, 1.6, .22, .06, .36); b.cy('dark', .95, .9, .25, 0, .06, 10)
        b.c('white', -1.05, .7, 0, .5, .5, 1.0); monitor(b, -1.05, .7, 1.0, .5, .4, 0, 'scr' if busy else 'scr_w'); b.frame('line_o', -1.7, 1.5, -1.7, 1.5, .09, .045)
def curtain(b, x, y0, y1, h=2.3):
    """拉到一半的帘子：波浪形的布，挂在细杆上"""
    n = 22; P = [(x+.12*math.sin(i*1.9), y0+(y1-y0)*i/n) for i in range(n+1)]; b.add('curtain', [(u, v, .25) for u, v in P]+[(u, v, h) for u, v in P], [(i, i+1, n+2+i, n+1+i) for i in range(n)]); b.tube('chrome', [(x, y0-.4, h+.05), (x, y1+.2, h+.05)], .035, 5); [b.tube('chrome', [(x, y, 0), (x, y, h+.05)], .03, 5) for y in (y0-.4,)]
def halo(b, x, y, w, d, h=3.5, watt=.05, frame=True):
    """住院部那种圆角长方形灯圈（书 6_061），吊在细框架上"""
    if frame: [b.c('white', x+i*(w/2+.5), y+.2, 0, .14, .14, h+.4) for i in (-1, 1)]; b.b('white', x-w/2-.5, x+w/2+.5, y+.13, y+.27, h+.24, h+.40); [b.tube('chrome', [(x+i*w*.3, y+.2, h+.24), (x+i*w*.3, y+j*d*.42, h)], .02, 4) for i in (-1, 1) for j in (-1, 1)]
    P = [(x+u, y+v, h) for u, v in rrect(w, d, min(w, d)*.45, 5)]; b.tube('white', [(u, v, z+.10) for u, v, z in P], .13, 6, True); b.tube('lamp_m', P, .095, 6, True); b.lamp('#dcfff2', watt, x, y, h-.15, w*.9, d*.9)
def labs(b, x, y, a=0, w=3.4):
    """实验台：水槽、试剂架、显微镜、亮着的培养箱"""
    r = b.r
    with b.at(x, y, 0, a): b.c('white', 0, 0, 0, w, 1.1, .82); b.c('steel2', 0, 0, .82, w+.1, 1.2, .06); [b.c('grey', -w/2+.5+i*.8, -.56, .12, .7, .03, .6) for i in range(int(w/.8))]; b.c('chrome', 0, .30, 1.35, w*.9, .30, .04); [b.c('chrome', i*w*.44, .3, .88, .04, .3, .5) for i in (-1, 0, 1)]; [b.cy('bottles', -w*.42+i*.17, .30+r.uniform(-.06, .06), .055, z, z+r.uniform(.14, .30), 8) for z in (.88, 1.39) for i in range(int(w*.84/.17)) if r.random() < .85]; b.c('white', w*.28, -.2, .88, .4, .4, .5); b.b('led_b', w*.28-.14, w*.28+.14, -.42, -.40, 1.0, 1.28); b.cy('dark', -w*.2, -.2, .14, .88, 1.0, 10); b.tube('dark', [(-w*.2, -.1, 1.0), (-w*.2, -.12, 1.35), (-w*.2, -.3, 1.4)], .05)
def deck2(b, coll):
    r = b.r; slab(b, HULL, seed=2); spine(b, 72.8); dorms(b, -52, -23.2, -26.4, -8, 5); dorms(b, -52, -23.2, 12.8, 32, 9); canteen(b, -18.8, 11.4, 4.6, 32); garden(b, -18.8, 11.4, -26.4, -4.8)
    hullwall(b, 12.8, 72.8, 27.2, 3.9, 'wall_g', 'lamp_m', 3.0, '#dcfff2', .018); sidewall(b, 72.8, -26.4, 27.2, 3.9, 'wall_g', lamps='lamp_m'); ground(b, 'f_med', 12.8, 72.6, 4.2, 27, .03); cutwall(b, 12.6, 4.2, 12.6, 27, 2.4, k='wall_g'); glasswall(b, 12.8, 72.6, 4.2, 2.3, 'white', [(20, 2.6), (44, 5), (66, 2.6)], tint='pane_g')
    # 住院部：靠墙一排床，帘子隔开；中间地上嵌医疗部的雪花
    for i in range(12): x = 15.4+i*4.8; ward(b, x, 24.0, 0, i % 3 != 1); i < 11 and curtain(b, x+2.4, 22.2, 26.4)
    for i in range(4): ward(b, 16.6+i*4.6, 15.4, math.pi if i % 2 else 0); ward(b, 57.4+i*4.6, 15.4, 0)
    [halo(b, x, 17.6, 7.2, 3.0, 3.6, .044) for x in (20, 32.2, 56, 67.6)]; halo(b, 44, 12.6, 9.5, 4.2, 3.9, .05); decal(coll, 'medical', 44, 11.6, 13, 'white', .045); b.frame('line_o', 34.6, 53.4, 6.2, 18.6, .12, .044)
    with b.at(44, 20.0): P = [(5*math.cos(h), 1.8*math.sin(h)) for h in (math.pi+q*math.pi/14 for q in range(15))]; [b.c('white', (P[i][0]+P[i+1][0])/2, (P[i][1]+P[i+1][1])/2, 0, 1.15, .6, 1.05, math.atan2(P[i+1][1]-P[i][1], P[i+1][0]-P[i][0])) for i in range(14)]; [monitor(b, x, -.7, 1.05, .7, .45, 0, 'scr') for x in (-2, 0, 2)]; [chair(b, x, .4, math.pi) for x in (-1.6, 1.4)]
    [column(b, x, 7.6, 3.9, 1.0, 'wall_g', False) for x in (26, 34, 54, 62)]
    # 近侧一排屋子：手术室、化验室、影像室、诊室
    ground(b, 'f_med', 12.8, 72.6, -26.2, -4.2, .03); glasswall(b, 12.8, 72.6, -4.2, 2.3, 'white', [(24, 2.6), (40, 2.6), (54, 2.6), (68, 2.6)], tint='pane_g'); b.b('white', 12.6, 72.8, -26.5, -26.2, 0, .6); b.b('cut', 12.6, 72.8, -26.5, -26.2, .6, .66); [cutwall(b, x, -26.2, x, -4.2, 2.1, k='wall_g', doors=[(16, 1.8)]) for x in (12.6, 29, 46.6, 60.4)]
    with b.at(23.6, -11.4): b.c('chrome', 0, 0, .3, .5, .6, .6); b.c('white', 0, 0, .9, 1.0, 2.6, .12); b.c('sheet', 0, 0, 1.02, .9, 2.3, .10); b.frame('line_o', -3.4, 3.4, -3.6, 3.6, .10, .05); [(b.tube('white', [(i*2.6, 1.6, 0), (i*2.6, 1.6, 3.4), (i*.9, .4, 3.5), (i*.7, .2, 2.9)], .08, 6), b.cy('white', i*.7, .2, .62, 2.72, 2.9, 18), b.cy('lamp_m', i*.7, .2, .5, 2.69, 2.72, 18)) for i in (-1, 1)]; b.lamp('#f2fffb', .035, 0, .2, 2.6, 1.6, 1.2); [(b.c('white', x, y, 0, .7, .6, 1.1), monitor(b, x, y, 1.1, .7, .5)) for x, y in ((-2.4, .6), (2.3, -.4))]; b.c('chrome', 1.6, 1.8, .8, 1.4, .6, .05); [b.c('chrome', 1.6+i*.6, 1.8, 0, .05, .5, .8) for i in (-1, 1)]
    [labs(b, x, y, 0, 4.0) for x in (33.4, 39.4) for y in (-8.0, -13.4, -22.6)]; labs(b, 44.4, -14, math.pi/2, 6); shelf(b, 33, -5.2, 0, 4.4, 2.2, fill='bottles'); shelf(b, 38, -5.2, 0, 4.4, 2.2, fill='bottles'); [chair(b, x, y-1.3, r.uniform(-.5, .5), 'white') for x in (32.8, 39.8) for y in (-8, -13.4)]
    with b.at(53.4, -11.6):                                    # 影像室：圆环扫描机
        n = 28; A, I = poly(n, 1.75), poly(n, .82); b.add('white', [(u, -.6, 1.75+v) for u, v in A]+[(u, .6, 1.75+v) for u, v in A]+[(u, .6, 1.75+v) for u, v in I]+[(u, -.6, 1.75+v) for u, v in I], [f for i in range(n) for f in ((i, (i+1) % n, n+(i+1) % n, n+i), (n+i, n+(i+1) % n, 2*n+(i+1) % n, 2*n+i), (2*n+i, 2*n+(i+1) % n, 3*n+(i+1) % n, 3*n+i), (3*n+i, 3*n+(i+1) % n, (i+1) % n, i))]); b.tube('led_b', [(u*1.12, -.63, 1.75+v*1.12) for u, v in I], .05, 5, True); b.c('white', 0, -2.4, .4, 1.0, 4.2, .5); b.c('sheet', 0, -2.4, .92, .8, 4.0, .08); b.frame('line_o', -3.2, 3.2, -5.4, 2.4, .10, .05); console(b, -4.2, 3.2, 0, 2.6)
    [desk(b, x, -9.4, 0, 2.2, 1.0, 'white', 2, 'white') for x in (64.2, 69)]; [shelf(b, x, -5.2, 0, 3.4, 2.0) for x in (63, 67.4)]; ward(b, 70, -16, 0); ward(b, 64, -17, 0); [plant(b, x, y, 1.5, 'leaf2') for x, y in ((61.6, -5.6), (71.6, -5.8), (30.2, -5.4), (13.8, 5.6), (71.4, 5.6), (35.6, 5.4), (52.4, 5.4))]
    for x, y in ((20.4, -11), (36.8, -11), (53.4, -11), (66.6, -11), (20.4, -21), (36.8, -21), (53.4, -21), (66.6, -21)): b.lamp('#e2fff6', .020, x, y, 4.0, 6, 3)
    for x in (18, 30, 42, 54, 66): hanger(b, x-3.4, x+3.4, -15.6, 3.5, n=2, lamp='lamp_m', colour='#e2fff6', watt=.014)
    for x in (-16, -6, 18, 28, 38, 48, 58, 68): b.lamp('#e0f6ff', .028, x, 0, 3.4, 5, 1.0)
    [b.c('sofa', x, 3.2, .3, 3.0, .8, .14) or b.c('white', x, 3.2, 0, 2.6, .5, .3) for x in (26, 36, 52, 62)]
    rail(b, [(48.4, -32.2), (73.8, -32.2), (73.8, 29)], 1.05, 'white', 2.4); [plant(b, x, -29.6, 1.7, r.choice(['leaf1', 'leaf2'])) for x in (50.4, 57.6, 64.8, 72)]; [b.c('wood_l', x, -29.4, .36, 3.2, .8, .12) or b.c('dark', x, -29.4, 0, 2.6, .4, .36) for x in (54, 61.2, 68.4)]

# ================= 第三层 =================
def turbine(b, x, y, l=11, R=1.75):
    """涡轮机组（书 6_062：源石锅炉给驱动履带的涡轮供能）：横躺的机壳、法兰、管子、检修台"""
    with b.at(x, y):
        b.c('steel2', 0, 0, 0, l+1, 3.4, .55); b.c('haz', 0, -1.72, .1, l+1, .06, .35); z = .5+R
        for x0, x1, q, k in ((-.5, -.34, .72, 'grey'), (-.34, -.06, .96, 'green_m'), (-.06, .22, .80, 'grey'), (.22, .5, .60, 'copper')): b.lie(k, (x0+x1)/2*l, 0, z, R*q, (x1-x0)*l, 28); [b.lie('steel', e*l, 0, z, R*q*1.08, .22, 28) for e in (x0+.02, x1-.02)]
        [b.lie('dark', (-.30+i*.045)*l, 0, z, R*.985, .10, 28) for i in range(5)]; [b.lie('yellow', q*l, 0, z, R*.995, .14, 28) for q in (-.085,)]; b.lie('lamp_o', -.505*l, 0, z, R*.42, .10, 20); b.lie('dark', -.51*l, 0, z, R*.16, .16, 14)
        [b.tube('copper', [(q*l, -.5, z+R*.7), (q*l, -.5, z+R+.7), (q*l+1.2, -.5, z+R+.7), (q*l+1.2, 1.9, z+R+.7), (q*l+1.2, 1.9, .3)], .16, 8) for q in (-.26, .06, .3)]; [b.cy('grey', q*l, -1.2, .30, .55, 1.5, 12) for q in (-.42, .16, .40)]
        [b.c('dark', q*l, 0, .5, .5, R*1.7, R*.7) for q in (-.40, .0, .34)]; b.c('steel', .36*l, -1.95, .55, 1.5, .3, 1.3); b.b('scr_o', .36*l-.6, .36*l+.6, -2.13, -2.10, 1.0, 1.7)
def boiler(b, x, y, R=3.5, h=4.6):
    """高能源石锅炉：立筒、铆接的箍、看火孔、炉门里的火、环形走台"""
    b.cy('haz', x, y, R+.5, 0, .35, 36); b.cy('copper', x, y, R, .35, h, 36); [b.cy('dark', x, y, R+.10, z, z+.22, 36) for z in (.9, 2.3, 3.7)]; [b.c('chrome', x+(R+.12)*math.cos(t), y+(R+.12)*math.sin(t), z+.06, .14, .14, .10, t) for z in (.9, 2.3, 3.7) for t in (i*2*math.pi/22 for i in range(22))]
    b.cy('steel', x, y, R, h, h+.7, 36, .62); b.cy('dark', x, y, R*.62, h+.7, h+.85, 28); b.cy('fire', x, y, R*.42, h+.85, h+.90, 28); b.cy('steel2', x, y, R*.50, h+.85, h+1.15, 28, 1., None) if False else None; [b.c('dark', x, y, h+.88, R*.98, .12, .10, t) for t in (0, math.pi/3, 2*math.pi/3)]
    for t in (-math.pi*.5, -math.pi*.86, -math.pi*.14):
        with b.at(x, y, 0, t): b.c('dark', R+.02, 0, 1.15, .5, 1.7, 1.05); b.c('fire', R+.26, 0, 1.28, .06, 1.3, .75); [b.c('black', R+.31, q*.32, 1.28, .05, .08, .75) for q in (-1, 0, 1)]
        b.spot('#ff8a2e', .035, x+(R+1.1)*math.cos(t), y+(R+1.1)*math.sin(t), 1.6, .4)
    b.spot('#ff9a40', .05, x, y, h+1.8, .8)
def workshop(b, x0, x1, y0, y1):
    """工坊（书 2_009）：机械臂、工作台、焊着的机架、机床"""
    r = b.r; ground(b, 'f_eng', x0, x1, y0, y1, .03); cutwall(b, x0, y0, x0, y1, 2.0, k='wall_o'); cutwall(b, x1, y0, x1, y1, 2.0, k='wall_o', doors=[(y1-y0-5, 3)]); glasswall(b, x0, x1, y1, 1.4, 'yellow', [(x0+8, 4)], tint='pane'); b.b('steel', x0, x1, y0-.3, y0, 0, .5); b.b('haz', x0, x1, y0-.31, y0+.01, .5, .62)
    [bench(b, x0+3+i*3.6, y1-1.6, 0, 3.0) for i in range(3)]; machine(b, x1-3, y1-3, 0); machine(b, x1-7, y1-3, 0, k='blue'); machine(b, x1-11, y1-3, 0, 2.6, k='white')
    cx, cy = x0+14.6, y0+9.4; b.frame('haz', cx-5.4, cx+5.4, cy-4.4, cy+4.2, .3, .045); b.c('steel2', cx, cy, 0, 4.6, 2.6, .6); loft(b, 'grey', [(cx-2.0, 1.2, .8, 1.2, .2), (cx-1.2, 1.7, 1.5, 1.5, .3), (cx+1.0, 1.7, 1.5, 1.5, .3), (cx+1.9, 1.1, .9, 1.3, .2)]) if False else None
    with b.at(cx, cy, .6): loft(b, 'grey', [(-1.7, 1.1, .8, .7, .2), (-1.0, 1.6, 1.4, .95, .3), (.9, 1.6, 1.4, .95, .3), (1.7, 1.0, .8, .8, .2)]); [b.lie('black', i, j*.95, .35, .35, .3, 12, 'y') for i in (-1, 0, 1) for j in (-1, 1)]; b.c('orange', 0, 0, 1.6, .9, .8, .3); b.c('led_r', -.4, -.42, 1.7, .2, .03, .1)
    arm(b, cx-4.0, cy+2.4, [(0, 0, 1.0), (.6, -.5, 3.4), (2.6, -1.7, 3.0)]); arm(b, cx+4.0, cy+2.2, [(0, 0, 1.0), (-.8, .2, 3.2), (-2.2, -1.2, 2.6)], 'orange'); b.c('spark', cx-1.4, cy+.7, 2.32, .16, .16, .16); b.spot('#bfe4ff', .22, cx-1.4, cy-.2, 3.0, .1)
    [crate(b, x0+2.2+(i % 3)*1.2, y0+2.4+(i//3)*1.3, 0, 1.0, r.uniform(-.1, .1)) for i in range(6)]; [b.lie('chrome', x1-4, y0+2+i*.4, .3+.36*(i % 2), .18, 5.4, 12) for i in range(5)]; b.c('dark', x1-4, y0+2.8, 0, .3, 2.6, .24)
    b.cy('dark', x1-3.4, y0+8, 1.0, .1, .9, 20); b.cy('copper', x1-3.4, y0+8, .85, .16, .84, 20); [b.cy('wood', x1-3.4, y0+8, 1.15, z, z+.1, 20) for z in (0, .9)]
    hanger(b, x0+1, x1-1, y0+13, 3.8, 'yellow', 5, 'lamp_c', '#eef0d8', .028, 2.4); hanger(b, x0+1, x0+8.6, y0+5.6, 3.6, 'yellow', 1, 'lamp_c', '#eef0d8', .028, 2.4)
def bay(b, x0, x1, y0, y1):
    """登舰区（书 6_062）：黄黑柱脚、停着车、朝外放下的坡道"""
    r = b.r; ground(b, 'f_store', x0, x1, y0, y1, .03); [column(b, x, y, 3.8, 1.2) for x, y in ((x0+3, y1-2.4), (x1-3, y1-2.4), ((x0+x1)/2, y1-2.4))]; [b.frame('line_y', x0+3+i*7.4, x0+9.4+i*7.4, y0+6, y1-4.4, .16, .045) for i in range(3)]; b.strip('line_w', x0+1, x1-1, y0+4.4, y0+4.6, .045)
    truck(b, x0+6.2, y0+12.6, -math.pi/2+.03, 'white', 'van'); truck(b, x0+13.6, y0+12.2, -math.pi/2-.02, 'green_m', 'flat'); container(b, x0+13.6, y0+13.0, -math.pi/2, 3.3, 1.9, 1.7, 'crates', .95); forklift(b, x0+20.6, y0+10, 1.9); [crate(b, x0+19.6+(i % 2)*1.2, y0+14+(i//2)*1.2, 0, 1.05) for i in range(4)]; crate(b, x0+20.2, y0+14.4, .78, .9, .2)
    b.b('steel', x0, x0+6, y0-.3, y0, 0, .5); b.b('steel', x1-6, x1, y0-.3, y0, 0, .5); b.b('haz', x0+6, x1-6, y0-.2, y0+.9, .03, .08); [b.c('yellow', x, y0+.2, 0, .5, .8, 2.6) for x in (x0+6, x1-6)]; [b.c('lamp_o', x, y0-.24, 2.3, .3, .06, .22) for x in (x0+6, x1-6)]
    hanger(b, x0+1, x1-1, y0+12, 4.0, 'grey', 4, 'lamp_c', '#f0efdc', .030, 2.6); hanger(b, x0+1, x1-1, y0+5, 4.0, 'grey', 4, 'lamp_c', '#f0efdc', .024, 2.6)
def power(b, x0, x1, y0, y1):
    """电力线路中枢（书 6_062）：配电柜、变压器、电缆盘"""
    r = b.r; ground(b, 'grate', x0, x1, y0, y1, .03); cutwall(b, x0, y0, x0, y1, 2.0, k='wall_o', doors=[(y1-y0-5, 3)]); cutwall(b, x1, y0, x1, y1, 2.4, k='wall_o'); b.b('steel', x0, x1, y0-.3, y0, 0, .5); b.b('haz', x0, x1, y0-.31, y0+.01, .5, .62)
    for i in range(9): x = x0+2+i*2.0; b.c('grey', x, y1-1.6, 0, 1.9, 1.2, 2.4); b.b('dark', x-.7, x+.7, y1-2.24, y1-2.2, .3, 1.3); b.b('scr_o' if i % 3 == 1 else 'scr', x-.5, x+.5, y1-2.25, y1-2.2, 1.6, 2.0); [b.c(r.choice(['led_g', 'led_r', 'lamp_o', 'led_g']), x-.5+j*.33, y1-2.24, 2.12, .10, .05, .10) for j in range(4)]
    for x, y in ((x0+4.4, y0+8.4), (x0+11.2, y0+8.6), (x0+18, y0+8.4)):
        with b.at(x, y): b.c('haz', 0, 0, 0, 4.6, 3.0, .25); b.c('green_m', 0, 0, .25, 3.4, 2.0, 1.9); [b.c('steel', -1.5+i*.33, j*1.15, .4, .10, .34, 1.6) for i in range(10) for j in (-1, 1)]; [(b.cy('white', -1+i, 0, .22, 2.15, 2.4, 12), b.cy('white', -1+i, 0, .16, 2.4, 2.9, 12), b.cy('white', -1+i, 0, .24, 2.6, 2.7, 12), b.cy('copper', -1+i, 0, .07, 2.9, 3.2, 8)) for i in range(3)]
        [b.tube('dark', [(x-1+i, y, 3.2), (x-1+i, y+2.6, 3.6), (x-1+i, y1-1.6, 2.5)], .06, 5) for i in range(3)]
    [(b.lie('wood', x0+3+i*3.4, y0+2.4, 1.05, 1.05, .12, 20, 'y'), b.lie('wood', x0+3+i*3.4, y0+3.5, 1.05, 1.05, .12, 20, 'y'), b.lie(k, x0+3+i*3.4, y0+2.95, 1.05, .8, 1.0, 20, 'y')) for i, k in enumerate(('orange', 'dark', 'copper', 'dark', 'orange'))]
    hanger(b, x0+1, x1-1, y0+13, 3.8, 'yellow', 4, 'lamp_c', '#e8eed8', .027, 2.2); hanger(b, x0+1, x1-1, y0+5.4, 3.8, 'yellow', 3, 'lamp_c', '#e8eed8', .024, 2.2)
def store(b, x0, x1, y0, y1, kind):
    """船头两叉：物流处理中心；无人机仓库和耗材仓库（书 6_062）"""
    r = b.r; ground(b, 'f_store', x0, x1, y0, y1); fore(b, x0, x1, y0, y1, 'wall_o', 'lamp_w'); 
    if kind == 'cargo':
        [container(b, x0+3.4+i*5.2, y1-2.0, 0, z=.0) for i in range(5)]; [container(b, x0+3.4+i*5.2+r.uniform(-.3, .3), y1-2.0, 0, z=2.24) for i in (0, 1, 3)]; [container(b, x0+4+i*5.4, y1-5.8, 0) for i in (0, 3)]
        b.b('steel2', x0+1, x1-3.4, y0+7.0, y0+8.6, .5, .72); b.b('black', x0+1, x1-3.4, y0+7.15, y0+8.45, .72, .78); [b.c('steel', x0+1.4+i*2.4, y0+7.8, 0, .2, 1.4, .5) for i in range(10)]; [crate(b, x0+2+i*2.3, y0+7.8+r.uniform(-.1, .1), .78, r.uniform(.8, 1.1), r.uniform(-.2, .2), 'boxes' if i % 2 else 'crates') for i in range(10)]; b.b('orange', x0+13.4, x0+15.4, y0+6.7, y0+8.9, .5, 2.5); b.b('black', x0+13.35, x0+15.45, y0+7.1, y0+8.5, .8, 2.0)
        forklift(b, x0+6, y0+3.6, .3); forklift(b, x1-5, y0+4, 2.6); [crate(b, x0+11+(i % 5)*1.3, y0+2.2+(i//5)*1.4, 0, 1.1, r.uniform(-.06, .06)) for i in range(10)]; [crate(b, x0+11.4+i*1.4, y0+2.9, .8, .95, r.uniform(-.2, .2)) for i in range(4)]; b.frame('line_y', x0+9.8, x0+18, y0+1, y0+5.2, .16, .035)
    else:
        [rack(b, x0+13, y, 24, 3.3, 1.3) for y in (y1-1.2, y1-6.0)]; rack(b, x0+8, y1-10.8, 14, 2.6, 1.3, rows=2)
        for i in range(4): b.b('steel2', x0+17.4, x1-2.4, y1-11.7+0*i, y1-10.0, .1+i*.0, .16) if i == 0 else None; drone(b, x0+18.4+(i % 2)*4.4, y0+7.0-(i//2)*4.0, .3, .1, 1.45); b.b('steel2', x0+18.4+(i % 2)*4.4-1.7, x0+18.4+(i % 2)*4.4+1.7, y0+7.0-(i//2)*4.0-1.6, y0+7.0-(i//2)*4.0+1.6, 0, .28)
        [b.cy('cans', x0+2+(i % 6)*.95, y0+2+(i//6)*1.0, .40, 0, 1.15, 14) for i in range(15)]; forklift(b, x0+11.6, y0+4.4, 2.9); [crate(b, x0+9.4+i*1.3, y0+1.8, 0, 1.0) for i in range(4)]
    [hanger(b, x0+1, x1-1.6, y, 4.3, 'grey', 4, 'lamp_w', '#ffd6a0', .034, 2.6) for y in (y0+4.6, y0+12.4)]
def deck3(b, coll):
    r = b.r; slab(b, HULL, seed=3, lamps=('lamp_o', 13.)); spine(b, 61.6, 'f_eng'); [b.frame('line_y', x, x+6, -3, 3, .16, .05) for x in (-16, 18, 30, 44)]; store(b, -52, -23.2, -26.4, -8, 'cargo'); store(b, -52, -23.2, 12.8, 32, 'drone')
    hullwall(b, -18.8, 61.4, 27.2, 3.9, 'wall_o', 'lamp_w', 3.0, '#ffe2b0', .016); [b.tube(k, [(-18.6, y, z), (64, y, z)], q, 8) for k, y, z, q in (('copper', 26.3, 3.0, .26), ('grey', 26.2, 2.3, .18), ('orange', 26.3, 1.86, .10))]
    # 远侧：机加工间、三台涡轮
    ground(b, 'f_eng', -18.8, 61.4, 4.2, 27, .03); cutwall(b, -18.8, 4.2, -18.8, 27, 2.4, k='wall_o'); cutwall(b, 12.6, 12, 12.6, 27, 2.2, k='wall_o'); rail(b, [(-18.6, 4.3), (3.8, 4.3)]); rail(b, [(12.6, 4.3), (61.4, 4.3)])
    [machine(b, -15.6+i*4.6, 23.6, 0, 3.0, 1.8, 2.2, k) for i, k in enumerate(('green_m', 'blue', 'green_m', 'white', 'green_m'))]; [machine(b, -15+i*5.2, 14.6, 0, 2.8, 1.7, 1.9, k) for i, k in enumerate(('white', 'green_m', 'blue'))]; [bench(b, x, 9.0, 0, 3.2) for x in (-15.6, -11.4, -7.2)]; [b.lie('chrome', 5+j*.2, 20+i*.42, .3+.4*(i % 2), .19, 6, 12) for i in range(6) for j in (0,)]; [crate(b, 3+i*1.3, 8.4, 0, 1.0, r.uniform(-.1, .1)) for i in range(5)]
    [turbine(b, x, y) for x, y in ((22.5, 21.4), (38.5, 21.4), (54, 21.4), (30, 12.0), (46.4, 12.0))]
    b.b('grate', 14, 61, 16.2, 17.4, 1.7, 1.8); [b.c('steel', 14.6+i*5.1, 16.8, 0, .2, 1.0, 1.7) for i in range(10)]; 
    with b.at(0, 0, 1.8): rail(b, [(14, 16.25), (61, 16.25)], .95); rail(b, [(14, 17.35), (61, 17.35)], .95)
    stairs(b, 13.0, 9.6, math.pi/2, 1.4, 8, 1.7)
    [hanger(b, x0, x1, y, 4.6, 'grey', n, 'lamp_c', '#eef2dc', .030, 2.6) for x0, x1, y, n in ((-17.6, 3, 18.6, 4), (-17.6, 3, 11, 3), (14, 60.6, 24.6, 6), (14, 60.6, 8.6, 6))]
    # 近侧：工坊、登舰区、电力中枢
    workshop(b, -18.8, 12.2, -26.2, -4.2); bay(b, 12.4, 37.4, -26.2, -4.2); power(b, 37.8, 61.4, -26.2, -4.2)
    for x in (-14, 0, 18, 30, 42, 54): b.lamp('#fff0d0', .030, x, 0, 3.6, 5, 1.2)
    # 船尾锅炉房
    ground(b, 'grate', 61.8, 73.6, -31, 28.8, .03); cutwall(b, 61.6, -30, 61.6, 27.2, 3.0, .3, 'wall_o', doors=[(30, 5)]); b.b('dark', 73.4, 73.8, -31, 28.8, 0, 4.2); b.b('cut', 73.35, 73.85, -31, 28.8, 4.2, 4.3); b.b('dark', 61.6, 73.8, 28.6, 29, 0, 4.2); b.b('cut', 61.6, 73.8, 28.6, 29, 4.2, 4.3)
    [boiler(b, 67.8, y) for y in (-21.5, -7.0, 7.5, 21.5)]; [b.tube('copper', [(67.8, y+3.4, 3.2), (67.8, y+7.2, 3.2), (67.8, y+10.8, 3.2)], .5, 12) for y in (-21.5, -7.0, 7.5)]; [b.tube('grey', [(64.4, y, 4.0), (62.6, y, 4.0), (62.6, y, 5.0), (58, y, 5.0), (58, y, 3.2)], .30, 10) for y in (21.5, 9)]
    rail(b, [(48.4, -32.2), (73.8, -32.2)], 1.05); [unit(b, x, -29.5, w, 2.0, h, 0, k) for x, w, h, k in ((50.8, 3.0, 1.7, 'green_m'), (54.8, 2.2, 1.2, 'grey'), (58.6, 2.8, 1.6, 'green_m'))]
ROOM = {1: (-.235, .91, -.335, .345), 2: (.158, .91, -.335, .345), 3: (-.235, .77, -.335, .345)}          # 各部门的舱，和网页 layout.js 的 ROOMS 一样
def build(k, coll):
    b = B(40+k); {1: deck1, 2: deck2, 3: deck3}[k](b, coll); return b.finish(coll, f'层{k}_', ROOM[k])
