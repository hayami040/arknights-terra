"""双塔和桥。照书 5_020、Avg_bg_44_g8_towersquare、Avg_44_i01、Avg_44_i16、庆典 PV 0:35.2 搭，不取像素。
每座塔的坐标以塔身宽为 1（W），中心在原点，正面朝 -y（朝镜头）。P 里是各层在多高：广场里画面放不下真比例，桥和红布压低；档案那张版画用真比例。"""
import math, random
import numpy as np
from kit import *

SQUARE = dict(shoulder=1.95, swag=.48, bridge=2.36, shaft=6.4, crown=False, skirt=1.18, r=((0, .74), (1.18, .73), (1.45, .665), (1.9, .595), (2.5, .535), (3.4, .50), (6.4, .50)), fold=(1.55, 2.6))
FULL = dict(deep=.19, shoulder=2.75, swag=.72, bridge=4.15, shaft=6.35, crown=True, skirt=1.36, r=((0, .72), (1.36, .72), (1.9, .655), (2.8, .575), (4.0, .515), (5.0, .485), (5.7, .50), (6.35, .56)), fold=(2.1, 3.9))

def palette():
    stone('ivory', '#a08e7c', '#d5c6af', '#efe5d2', (.052, .0225, .0005), stain=.85, grime=.70, stain_color='#33292a', seam=.26, pits=.55)
    stone('ivoryp', '#a89683', '#dccdb6', '#f7eedd', None, stain=.70, grime=.65, stain_color='#382d2b', pits=.45)
    stone('ivoryd', '#5b4d44', '#7f6f61', '#a08e7c', (.046, .0205, .0009), stain=.4, grime=.6)
    stone('carved', '#8d7660', '#cdb99c', '#f3e6cd', None, stain=.18, grime=.90, grain=14, stain_color='#33241c', worn=.6, bump=.018, edge=0)
    stone('annex', '#6d655f', '#968c84', '#b8aea3', (.036, .016, .0008), stain=.5)
    slate('slate', '#1f1a19', '#40362f', '#75634f'); slate('slatec', '#0b0909', '#151110', '#221b19', island=.1); slate('plate', '#191516', '#302826', '#574a41', island=.45, rough=.36)
    stone('bone', '#6f6052', '#a89680', '#dccbb0', None, stain=.35, grime=.7, grain=12, worn=.6, rough=.55); plain('glass', '#c9d6dc', rough=.25); plain('slit', '#ffbf74', 5.); plain('louver', '#f3e2c2', .5)
    cloth('cloth', '#4b1210', '#852721', '#b5442f'); plain('gilt', '#c79a55', rough=.38, metal=.85)

smooth_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

# ---------- 白塔 ----------
CORNERS = [(-.30, -.5), (.30, -.5), (.5, -.30), (.5, .30), (.30, .5), (-.30, .5), (-.5, .30), (-.5, -.30)]
def face_front():
    """正面从左到右：边柱、深槽、平板、细槽、五根圆棱，再对称回来"""
    half = [(0, 0), (.0, .034), (.056, .034), (.064, .026), (.064, -.034), (.084, -.034), (.084, .004), (.092, .012), (.164, .012), (.172, .004), (.172, -.046), (.186, -.046)]; reeds = [(.186 + .0456 * i + .0228 * (1 - math.cos(t)), -.034 + .044 * math.sin(t)) for i in range(5) for t in np.linspace(.10, math.pi - .10, 9)]; return half + reeds + [(.6 - s, d) for s, d in reversed(half)]
def face_side(): h = [(0, 0), (.030, 0), (.030, -.022), (.046, -.022), (.046, .006), (.056, .012)]; return h + [(.2828 - s, d) for s, d in reversed(h)]
def plan(grow=0.):
    out = []
    for i in range(8):
        (x, y), (X, Y) = CORNERS[i], CORNERS[(i + 1) % 8]; L = math.hypot(X - x, Y - y); tx, ty = (X - x) / L, (Y - y) / L
        for s, d in (face_front() if i % 2 == 0 else face_side()): out.append((x + tx * s + ty * (d + grow), y + ty * s - tx * (d + grow)))
    return out
def octa(e, z):
    """八边形一圈，e 往外多大"""
    k = .4142; a, b = .5 + e, .30 + e * k; return [(-b, -a, z), (b, -a, z), (a, -b, z), (a, b, z), (b, a, z), (-b, a, z), (-a, b, z), (-a, -b, z)]

def bundle(B, k, pts, wide, count, thick, twist, r, n=44):
    """一束拧在一起的石筋"""
    P = spline(pts, n); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t, (0, 1., .15)); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6); v = np.cross(t, u); s = np.linspace(0, 1, n); wide = np.interp(s, np.linspace(0, 1, len(wide)), wide)
    for i in range(count):
        a = i * 2 * math.pi / count + r.uniform(-.4, .4) + twist * s * 2 * math.pi + .5 * np.sin(s * r.uniform(5, 11) + r.uniform(0, 6)); q = wide * r.uniform(.55, 1.05); path = P + (np.cos(a) * q)[:, None] * u + (np.sin(a) * q * .7)[:, None] * v; B.tube(k, path, thick * r.uniform(.7, 1.25) * (.55 + .45 * np.sin(np.pi * np.clip(s * .94 + .05, 0, 1)) ** .6) * (.7 + .5 * np.interp(s, [0, .5, 1], [.8, 1, 1.1])), 7)
    return P
def leaf(B, k, p, out, up, L, w, curl, ribs=5, n=13):
    """翻卷的叶子：几根并排的筋，中间的最长，两边的短而外撇；从 p 往 up 长，梢头往 out 卷下来"""
    p, out, up = (np.asarray(e, float) / (1 if i == 0 else max(np.linalg.norm(e), 1e-6)) for i, e in enumerate((p, out, up))); side = np.cross(up, out); side /= max(np.linalg.norm(side), 1e-6); s = np.linspace(0, 1, n)
    for j in range(ribs):
        q = (j / (ribs - 1) - .5) * 2; l = L * (1 - .38 * abs(q) ** 1.5); a = curl * s ** 2.1 * (1 + .12 * q); step = np.cos(a)[:, None] * up + np.sin(a)[:, None] * out + (side * q * .55 * (1 - s)[:, None] if abs(q) > 0 else 0) + side * q * (.35 * s ** 3)[:, None]; P = p + np.cumsum(step, 0) * l / n - out * (q * q * w * .55 * np.sin(np.pi * s))[:, None] + side * (q * w * .30); B.tube(k, P, np.maximum(w * (1.15 / ribs) * (.45 + .75 * np.sin(np.pi * np.clip(s * .80 + .16, 0, 1)) ** .8) * np.where(s > .9, .75, 1), .0025), 6, .8, up=out)

def white(o, W, P):
    T = lambda x, y, z: (o[0] + x * W, o[1] + y * W, z * W); r = random.Random(5); B = Bag(T); hs = P['shoulder']; top = P['shaft']
    ring = plan(); lv = [1.02, 1.6, 2.4, 3.4, 4.6, top]; B.loft('ivory', [[(x, y, z) for x, y in ring] for z in lv])
    # 斜面上加厚的长板：一段段接上去，顶上削斜
    for s in (-1, 1):
        for z0, z1, e in ((.95, hs + .42, .042), (hs + .46, hs + 1.6, .026), (hs + 1.9, hs + 3.1, .036)):
            z1 = min(z1, top - .1)
            if z1 <= z0: continue
            for q in (-1, 1):
                c, d = (s * .4, q * .4), .7071; tx, ty = -s * d, q * d; nx, ny = s * d, q * d; J = lambda a, b, z: T(c[0] + tx * a + nx * b, c[1] + ty * a + ny * b, z); B.box('ivoryp', -.080, .080, -.05, .012 + e, z0, z1, J); B.box('ivoryp', -.080, .080, -.05, .012 + e, z1, z1 + .07, J, (.0, .03)); B.box('ivoryp', -.094, .094, -.05, .018 + e, z1 - .035, z1 - .012, J)
    # 平板上竖着一溜小窗，正中有一两扇亮着；一道道细箍
    for i in range(int((top - 1.5) / .27)):
        z = 1.62 + i * .27
        for x in (-.172, .172):
            if r.random() < .55: continue
            B.box('slit' if r.random() < .10 else 'slatec', x - .008, x + .008, -.516, -.500, z, z + .060); B.box('ivoryp', x - .014, x + .014, -.522, -.500, z + .062, z + .071)
    for z in (1.30,):
        for a, b, e in ((0, .018, .040), (.018, .030, .052), (.030, .040, .034)): B.loft('ivoryp', [octa(e, z + a), octa(e, z + b)], (True, True))
    # 右后角一溜小齿
    for i in range(int((top - 1.2) / .052)):
        for s in (-1, 1): z = 1.2 + i * .052; B.box('ivoryp', s * .522 - .014, s * .522 + .014, -.292, -.262, z, z + .026)
    # 塔脚：放宽的基座、壁龛、檐口
    for z0, z1, e0, e1, k in ((0, .06, .24, .24, 'ivoryp'), (.06, .09, .22, .18, 'ivoryp'), (.09, .86, .16, .14, 'ivory'), (.86, .89, .17, .20, 'ivoryp'), (.89, .93, .215, .215, 'ivoryp'), (.93, 1.04, .20, .05, 'ivoryp')): B.loft(k, [octa(e0, z0), octa(e1, z1)], (True, True))
    for x in np.arange(-.36, .37, .045): B.box('ivoryp', x - .012, x + .012, -.73, -.70, .845, .885)
    def niche(cx, y, z0, h, w, k='ivoryp', dark='slatec'):
        A = [(-w, z0), (-w, z0 + h * .62)] + [(-w * math.cos(t), z0 + h * .62 + h * .38 * math.sin(t) ** .8) for t in np.linspace(.15, math.pi - .15, 11)] + [(w, z0 + h * .62), (w, z0)]; B.add(dark, [(cx + a, y - .004, b) for a, b in A], [tuple(range(len(A)))]); B.tube(k, [(cx + a, y - .012, b) for a, b in A], .014, 6); B.tube(k, [(cx + a * 1.30, y - .006, z0 + (b - z0) * 1.06) for a, b in A], .010, 6)
    for x in (-.30, .30): niche(x, -.652, .16, .56, .052)
    for x in (-.41, -.19, .19, .41): B.lathe('ivoryp', x, -.672, [(.030, .06), (.030, .10), (.019, .12), (.017, .68), (.030, .72), (.034, .76), (.020, .78)], 8); B.lathe('ivoryp', x, -.68, [(.032, .93), (.032, 1.02), (.040, 1.03), (.026, 1.05), (.017, 1.14), (.002, 1.30)], 8)
    # 正门：两层柱、三角楣、拱洞、门楣上的雕花
    for s in (-1, 1):
        for x, y, h in ((.150, -.80, .50), (.205, -.76, .56)): B.lathe('ivoryp', s * x, y, [(.034, 0), (.034, .05), (.021, .07), (.019, h), (.032, h + .03), (.036, h + .06)], 10)
    niche(0, -.735, .0, .56, .105); B.box('ivoryp', -.26, .26, -.84, -.62, .60, .645); B.box('ivoryp', -.28, .28, -.86, -.62, .645, .665)
    B.add('ivoryp', [(-.28, -.85, .665), (.28, -.85, .665), (0, -.85, .90), (-.28, -.64, .665), (.28, -.64, .665), (0, -.64, .90)], [(0, 1, 2), (1, 4, 5, 2), (3, 0, 2, 5), (4, 3, 5)]); B.tube('ivoryp', [(-.30, -.86, .665), (0, -.86, .93), (.30, -.86, .665)], .016, 6)
    # 扶壁：斜着退上去，顶上小尖塔
    for x, y, dx, dy in ((-.50, -.50, -.7071, -.7071), (.50, -.50, .7071, -.7071), (-.56, .10, -1, 0), (.56, .10, 1, 0)):
        tx, ty = -dy, dx; J = lambda a, b, z: T(x + tx * a + dx * b, y + ty * a + dy * b, z)
        for z0, z1, b1 in ((0, .42, .34), (.42, .80, .24), (.80, 1.16, .15)): B.box('ivory', -.045, .045, -.1, b1, z0, z1, J); B.add('ivoryp', [(-.052, -.1, z1), (.052, -.1, z1), (.052, b1 + .012, z1), (-.052, b1 + .012, z1), (-.052, -.1, z1 + .12), (.052, -.1, z1 + .12)], [(3, 2, 1, 0), (2, 3, 4, 5), (0, 1, 5, 4), (1, 2, 5), (3, 0, 4)], J)
        px, py = x + dx * .20, y + dy * .20; B.lathe('ivoryp', px, py, [(.034, .80), (.034, 1.02), (.046, 1.03), (.046, 1.05), (.026, 1.07), (.012, 1.24), (.001, 1.42)], 8)
    # 旁边的灰石方塔和一排细墩
    for x0, x1, y0, h in ((.70, .90, .10, 1.62), (.92, 1.00, .05, .98), (.60, .69, -.30, .86)):
        B.box('annex', x0, x1, y0, y0 + .30, 0, h); B.box('annex', x0 - .012, x1 + .012, y0 - .012, y0 + .31, h - .05, h); B.box('annex', x0 + .02, x1 - .02, y0 + .02, y0 + .28, h, h + .05)
        for i in range(max(1, int((x1 - x0) / .055))): x = x0 + .03 + i * .055; B.box('slatec', x - .006, x + .006, y0 - .004, y0 + .01, .3, h - .12)
    B.out({'ivory': 38, 'ivoryp': 38})

    # 攀在塔上的石雕：两肩两个结，顺着两边淌下来，一道斜过正面
    C = Bag(T); k = 'carved'
    def knot(c, s, q):
        """肩上的石结：两只大卷涡，外面一层层往上往外翻的长叶"""
        for cx, cz, m, t0 in ((c[0] + s * q * .30, c[2] - q * .10, q * .85, math.pi / 2), (c[0] - s * q * .35, c[2] + q * .55, q * .55, math.pi / 2)):
            for y in (-.030, 0, .030): C.tube(k, spline([(cx + s * m * e * math.cos(t0 - t), c[1] - .02 + y - .05 * (1 - e), cz + m * e * math.sin(t0 - t)) for t, e in zip(np.linspace(0, 8.8, 20), np.linspace(1, .14, 20))], 46), np.linspace(q * .15, q * .09, 46), 7)
        for i in range(17): a = -.5 + i * .16; e = r.uniform(.8, 1.2); leaf(C, k, (c[0] + s * q * (.1 + .5 * math.sin(a)), c[1] + r.uniform(-.05, .02), c[2] + q * (-.5 + .5 * math.cos(a))), (s * .9, -.7, -.35), (s * math.sin(a) * .9, -.22, math.cos(a)), q * 1.75 * e, q * .42, r.uniform(1.5, 2.5))
        for i in range(8): leaf(C, k, (c[0] + s * r.uniform(-.3, .5) * q, c[1] - .03, c[2] - q * r.uniform(.4, 1.1)), (s * .6, -1, .1), (s * r.uniform(-.3, .6), -.2, -1), q * r.uniform(1.0, 1.6), q * .34, r.uniform(1.4, 2.4))
    knot((-.50, -.50, hs), -1, .125); knot((.51, -.50, hs + .06), 1, .135)
    low = lambda z: z * (hs / 2.02 if z > 1.2 else 1)
    bundle(C, k, [(-.50, -.52, hs), (-.60, -.42, hs - .22), (-.575, -.40, low(1.62)), (-.62, -.46, 1.36), (-.80, -.52, 1.10), (-.95, -.56, .66), (-1.02, -.58, .28), (-1.12, -.62, 0)], (.045, .05, .055, .08, .12, .13, .14, .17), 17, .021, 1.6, r, 60)
    bundle(C, k, [(-.74, -.50, 1.32), (-.50, -.60, 1.24), (-.22, -.63, 1.10), (.06, -.64, .98), (.32, -.64, .84), (.48, -.62, .70), (.54, -.66, .40)], (.05, .05, .042, .045, .05, .06, .07), 12, .016, 2.2, r, 54)
    bundle(C, k, [(.51, -.50, hs + .04), (.59, -.42, hs - .25), (.555, -.44, low(1.55)), (.53, -.56, 1.24), (.52, -.62, .92), (.62, -.62, .48), (.74, -.64, 0)], (.045, .04, .045, .06, .07, .08, .11), 14, .019, 1.8, r, 56)
    bundle(C, k, [(.12, -.60, 1.36), (.18, -.61, 1.28), (.30, -.62, 1.18), (.46, -.60, 1.10)], (.010, .024, .030, .035), 7, .012, 1.5, r, 34)
    bundle(C, k, [(-.24, -.61, 1.34), (-.34, -.60, 1.27), (-.46, -.58, 1.20)], (.010, .022, .03), 6, .011, 1.5, r, 28)
    for i in range(13): x = -.60 - i * .040; bundle(C, k, [(-.56 - i * .012, -.44, 1.30 - i * .018), (x - .02, -.46 - .02 * (i % 3), .98 - i * .03), (x - .03, -.50 - .03 * (i % 2), .50), (x - .05, -.55 - .02 * (i % 3), 0)], (.02, .03, .035, .05), 5, .014, .8, r, 26)       # 左边撑开的一片裙摆
    for i in range(6): x = .56 + i * .035; bundle(C, k, [(.55, -.44, 1.18 - i * .02), (x, -.47, .85 - i * .03), (x + .03, -.52, .42), (x + .05, -.56, 0)], (.02, .025, .03, .04), 5, .013, .8, r, 24)
    way = [spline(q, 40) for q in ([(-.55, -.55, hs - .1), (-.60, -.50, 1.5), (-.80, -.60, 1.10), (-.98, -.66, .5), (-1.08, -.70, .05)], [(-.70, -.58, 1.30), (-.2, -.68, 1.10), (.36, -.68, .84), (.54, -.70, .4)], [(.56, -.53, hs - .1), (.56, -.52, 1.5), (.55, -.66, 1.0), (.66, -.70, .3)])]
    for w, s in zip(way, (-1, 0, 1)):
        for _ in range(46): j = r.randrange(1, 38); p = w[j] + np.array([r.uniform(-.05, .05), r.uniform(-.03, .02), r.uniform(-.03, .03)]); q = 1.35 - .5 * (p[2] / hs); leaf(C, k, p, (s * .6 + r.uniform(-.8, .8), -1., r.uniform(-.3, .2)), (s * r.uniform(0, .8) + r.uniform(-.4, .4), -.25, r.uniform(-.6, 1)), .105 * q * r.uniform(.7, 1.3), .034 * q * r.uniform(.8, 1.3), r.uniform(1.4, 3.4))
    if P['crown']: crown(C, k, B, r, top)
    carve(C, k, .0068 * W, .009 * W * K, .05 * W * K, 0)
    swags(o, W, hs, P['swag'])

def crown(C, k, B, r, top):
    """塔顶：一圈雕花的领子、敞开的柱亭、拧成一圈的石冠"""
    D = Bag(B.T)
    for i in range(16):
        a = i * math.pi / 8 + .2; q = .56; c = (q * math.cos(a), q * math.sin(a)); bundle(C, k, [(c[0] * .98, c[1] * .98, top - .75 - .28 * (i % 3)), (c[0] * 1.03, c[1] * 1.03, top - .35), (c[0] * 1.10, c[1] * 1.10, top - .02), (c[0] * 1.02, c[1] * 1.02, top + .06)], (.012, .035, .055, .03), 4, .022, 1.2, r, 26)
        for _ in range(3): leaf(C, k, (c[0] * 1.03, c[1] * 1.03, top - r.uniform(0, .35)), (math.cos(a), math.sin(a), -.2), (.3 * math.cos(a), .3 * math.sin(a), 1), r.uniform(.12, .24), .04, r.uniform(1.8, 3.8))
    for z0, z1, e0, e1 in ((top, top + .05, .05, .07), (top + .05, top + .08, .03, .03)): D.loft('ivoryp', [octa(e0, z0), octa(e1, z1)], (True, True))
    z0, z1 = top + .08, top + .66
    for i in range(12):
        a = i * math.pi / 6 + .26; x, y = .43 * math.cos(a), .43 * math.sin(a); D.lathe('ivoryp', x, y, [(.050, z0), (.050, z0 + .04), (.030, z0 + .06), (.027, z1 - .08), (.045, z1 - .04), (.052, z1)], 10)
    D.lathe('ivoryd', 0, 0, [(.24, z0), (.24, z1)], 12); D.loft('ivoryp', [octa(-.01, z1), octa(.03, z1 + .05), octa(.03, z1 + .09)], (True, True))
    for lay, (q, z, m, th) in enumerate(((.49, z1 + .12, 34, .030), (.53, z1 + .19, 36, .034), (.54, z1 + .26, 36, .034), (.50, z1 + .33, 32, .032), (.40, z1 + .39, 24, .032), (.26, z1 + .42, 16, .03))):
        for i in range(m):
            a = i * 2 * math.pi / m + lay * .3; b = a + r.uniform(.7, 1.3); path = [(q * r.uniform(.94, 1.06) * math.cos(t), q * r.uniform(.94, 1.06) * math.sin(t), z + .05 * math.sin((t - a) * 4 + lay) + r.uniform(-.015, .015)) for t in np.linspace(a, b, 6)]; C.tube(k, spline(path, 20), th * np.sin(np.linspace(.3, math.pi - .2, 20)) ** .5, 7)
            if i % 3 == 0: leaf(C, k, (q * math.cos(a), q * math.sin(a), z), (math.cos(a), math.sin(a), -.1), (.5 * math.cos(a), .5 * math.sin(a), .8), r.uniform(.12, .20), .045, r.uniform(1.6, 3.4))
    D.out({'ivoryp': 38})

# ---------- 红布：一小段布料模拟，两头攥在石结里 ----------
def swags(o, W, hs, drop):
    T = lambda p: np.stack([o[0] + p[..., 0] * W, o[1] + p[..., 1] * W, p[..., 2] * W], -1); nu, nv = 121, 49; a, b = np.array([-.50, -.60, hs - .02]), np.array([.51, -.60, hs + .03]); v = np.linspace(0, 1, nv); u = np.linspace(0, 1, nu)
    Lu = (1.17 + (1.52 + (drop - .5) * 1.1 - 1.17) * v) / (nu - 1); Lv = .66 / (nv - 1); pin = lambda c, s: np.stack([c[0] + s * .035 * np.cos(v * 9), c[1] - .035 * np.sin(v * np.pi * 5.5), c[2] - v * .13], -1)
    X = np.zeros((nv, nu, 3)); A, B_ = pin(a, -1), pin(b, 1)
    for i in range(nv): X[i] = A[i] + (B_[i] - A[i]) * u[:, None]; X[i, :, 2] -= 4 * u * (1 - u) * (.18 + drop * v[i]); X[i, :, 1] -= .02 + .015 * np.sin(u * 17 + v[i] * 9)
    V_ = np.zeros_like(X); rng = np.random.default_rng(4)
    def solve(ax, step, rest, st, off):
        """每隔一条边一组，同组互不相连，可以一起算"""
        p, q = [slice(None)] * 2, [slice(None)] * 2; m = X.shape[ax] - step; ids = np.concatenate([np.arange(s, m, 2 * step) for s in range(off * step, (off + 1) * step)]); ids = ids[ids < m]
        if not len(ids): return
        p[ax], q[ax] = ids, ids + step; P_, Q = X[tuple(p)], X[tuple(q)]; d = Q - P_; L = np.linalg.norm(d, axis=-1, keepdims=True); R = rest if ax == 0 else rest[:, None, None]; e = (L - R) / np.maximum(L, 1e-9) * d * .5 * st
        if step > 1: e = np.where(L < R, e, 0)                        # 隔几格的只防折得太死
        X[tuple(p)] = P_ + e; X[tuple(q)] = Q - e
    for it in range(700):
        V_ *= .97; V_[..., 2] -= .00042; V_[..., 1] += .00005; old = X.copy(); X += V_
        for _ in range(5):
            for off in (0, 1): solve(1, 1, Lu, 1., off); solve(0, 1, Lv, 1., off); solve(1, 3, Lu * 2.7, .25, off); solve(0, 3, Lv * 2.6, .25, off)
            front = -.555 - .055 * np.exp(-((X[..., 0]) / .16) ** 2 * 0); X[..., 1] = np.minimum(X[..., 1], front); X[:, 0], X[:, -1] = A, B_
        V_ = np.clip(X - old, -.03, .03)
    def sheet(P_, name='cloth'):
        h, w = P_.shape[:2]; F = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)]; ob = mesh(name, T(P_).reshape(-1, 3), F, smooth=80); U = np.stack(np.meshgrid(np.arange(w) * W * 1.4 / w, np.arange(h) * W * .7 / h), -1).reshape(-1, 2); vi = np.empty(len(ob.data.loops), int); ob.data.loops.foreach_get('vertex_index', vi); ob.data.uv_layers['uv'].data.foreach_set('uv', U[vi].ravel()); s_ = ob.modifiers.new('t', 'SOLIDIFY'); s_.thickness = .009 * W * K; s_.offset = 0; q = ob.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1
    sheet(X)
    # 垂下来的布头：上面攥紧，往下散开，褶子越往下越缓，下边剪成斜的
    for x, z, L, w0, w1, folds, y, lean, cut in ((-.52, hs - .06, .80, .05, .17, 3.2, -.60, .06, .22), (-.44, hs - .10, .46, .05, .13, 2.6, -.63, .05, -.12), (.50, hs - .02, .66, .05, .15, 3.0, -.60, -.02, -.18), (.60, hs - .04, .92, .05, .17, 3.4, -.50, .05, .20)):
        L *= drop / .5 * .92; s, t = np.meshgrid(np.linspace(-.5, .5, 45), np.linspace(0, 1, 50)); w = w0 + (w1 - w0) * t ** .75; q = t * (1 + cut * s * t); sway = .018 * np.sin(t * 4.4 + x * 9); f = np.sin((s + .07 * np.sin(t * 5 + x)) * 2 * np.pi * folds + .8 * t); sheet(np.stack([x + lean * t + s * w + sway + .010 * np.cos(s * 14 + t * 6), y - (.020 + .024 * t ** .6) * f - .01, z - L * q], -1))

# ---------- 黑塔 ----------
def black(o, W, P):
    T = lambda x, y, z: (o[0] + x * W, o[1] + y * W, z * W); r = random.Random(11); B = Bag(T); top, sk = P['shaft'], P['skirt']; zs, rs = zip(*P['r']); R = lambda z: float(np.interp(z, zs, rs)); turn = lambda z: .10 * (z - 1.2); f0, f1 = P['fold']
    def outline(z, g=0.):
        """十六个点：八道棱、八道谷。越往上谷越深"""
        d = .925 - P.get('deep', .135) * float(smooth_(z, f0, f1)); q = R(z) + g; out = []
        for i in range(8):
            a = -math.pi / 2 - math.pi / 8 + i * math.pi / 4 + turn(z) * .22; out.append((q * math.cos(a), q * math.sin(a))); b = a + math.pi / 8 + .10 * float(smooth_(z, f0, f1)); out.append((q * d * math.cos(b), q * d * math.sin(b)))
        return out
    # 里面一根暗芯，外面一层层石片
    lv = np.linspace(.0, top, 34); B.loft('slatec', [[(x, y, z) for x, y in outline(z, -.052)] for z in lv])
    p = .0445; n = int((top - sk - .05) / p)
    for j in range(n):
        z = sk + .05 + j * p; A, C_ = outline(z), outline(z + p * .62); wob = r.uniform(-.004, .004)
        for i in range(16):
            (x0, y0), (x1, y1) = A[i], A[(i + 1) % 16]; (X0, Y0), (X1, Y1) = C_[i], C_[(i + 1) % 16]; m = 2 if math.hypot(x1 - x0, y1 - y0) < .16 else 3; cuts = [0, *sorted((e + r.uniform(-.25, .25)) / m for e in range(1, m)), 1]
            for a, b in zip(cuts, cuts[1:]):
                if r.random() < .010: continue
                lip = .010 + wob + r.uniform(-.005, .007); dz = r.uniform(-.002, .002); th = p * r.uniform(.52, .62); e = .0; q = [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)]; Q = [(X0 + (X1 - X0) * a, Y0 + (Y1 - Y0) * a), (X0 + (X1 - X0) * b, Y0 + (Y1 - Y0) * b)]; g = lambda c, k: (c[0] * (1 + k / max(math.hypot(*c), .1)), c[1] * (1 + k / max(math.hypot(*c), .1)))
                V = [(*g(q[0], lip), z + dz), (*g(q[1], lip), z + dz), (*g(q[1], -.07), z + dz + .004), (*g(q[0], -.07), z + dz + .004), (*g(Q[0], lip - .008), z + dz + th), (*g(Q[1], lip - .008), z + dz + th), (*g(Q[1], -.07), z + dz + th + .006), (*g(Q[0], -.07), z + dz + th + .006)]; B.add('slate', V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)])
    # 腰裙：两三圈往外翻的大石甲，缝里透一条条亮
    for z, q, m, L, w, tilt in ((sk + .10, .78, 17, .30, .30, .28), (sk - .04, .80, 15, .34, .34, .20), (sk - .20, .78, 15, .36, .32, .10)):
        for i in range(m):
            a = i * 2 * math.pi / m + z * 3 + r.uniform(-.06, .06); c, s = math.cos(a), math.sin(a); g = r.uniform(.94, 1.06); B.shard('plate', (c * q * .84, s * q * .84, z - L * .45), (c * q * (1.0 + tilt * g * .5), s * q * (1.0 + tilt * g * .5), z + L * .50 * g), (-s, c, r.uniform(-.12, .12)), w * g, .07, .62, .85)
    for i in range(26):
        a = -math.pi / 2 + (i - 12.5) * .115
        if i % 4 == 3: continue
        for j in range(4): z = sk - .02 - j * .058; q = .745; B.box('louver' if (i * 7 + j * 3) % 5 < 2 else 'bone', -.030, .030, -.012, .012, z, z + .020, (lambda c, s, q: lambda x, y, zz: T(c * (q - y) - s * x, s * (q - y) + c * x, zz))(math.cos(a), math.sin(a), q))
    # 塔脚：八面高窄的尖拱深龛，中间立肋
    for i in range(16):
        a = -math.pi / 2 + i * math.pi / 8; c, s = math.cos(a), math.sin(a); J = (lambda c, s: lambda x, y, z: T(c * (.72 - y) - s * x, s * (.72 - y) + c * x, z))(c, s); h = sk - .28
        B.box('plate', -.152, .152, .0, .05, 0, h + .12, J)
        for x in (-.146, .146): B.box('slate', x - .022, x + .022, -.06, .03, 0, h * .96, J); B.box('slate', x - .022, x + .022, -.06, .03, h * .96, h * .96 + .10, J, (.018, .03)); B.box('bone', x - .027, x + .027, -.066, .03, h * .60, h * .62, J)
        for w, y, th, k in ((.105, -.030, .013, 'bone'), (.080, -.016, .010, 'slate')): A = [(-w, 0), (-w, h * .60)] + [(-w * (1 - t), h * .60 + h * .30 * math.sin(t * math.pi / 2)) for t in np.linspace(.1, 1, 6)]; A = A + [(-x, z) for x, z in reversed(A[:-1])]; B.tube(k, [(x, y, z) for x, z in A], th, 6, T=J)
        B.box('slatec', -.10, .10, -.006, .02, 0, h * .84, J); B.tube('slate', [(0, -.012, 0), (0, -.012, h * .62)], .009, 5, T=J); B.lathe('bone', 0, -.03, [(.034, h * .66), (.036, h * .67), (.0, h * .672)], 8, T=J)
    # 正面的星形罩、两根细长的针、底下带玫瑰窗的山花门
    cx, cy, cz = 0, -.92, sk + .15
    for i in range(9): a = i * 2 * math.pi / 9 + .5; L = (.25, .17, .21)[i % 3]; B.shard('bone', (cx, cy, cz), (cx + L * math.cos(a), cy - .05 - .05 * (i % 2), cz + L * .80 * math.sin(a)), (-math.sin(a), 0, math.cos(a)), .080, .05, .24, .7)
    for i in range(7): a = i * 2 * math.pi / 7; B.shard('bone', (cx, cy + .02, cz + .02), (cx + .24 * math.cos(a), cy + .24 * math.sin(a) * .7, cz - .13), (-math.sin(a), math.cos(a), 0), .16, .03, .5, .5)
    for x, h in ((-.075, .72), (.070, .82)): B.lathe('bone', x, -.86, [(.026, cz - .3), (.022, cz + .06), (.030, cz + .08), (.017, cz + .12), (.012, cz + h * .6), (.0015, cz + h)], 7)
    B.box('slate', -.20, .20, -.92, -.70, 0, .50); B.add('bone', [(-.23, -.93, .50), (.23, -.93, .50), (0, -.93, .84), (-.23, -.70, .50), (.23, -.70, .50), (0, -.70, .84)], [(0, 1, 2), (1, 4, 5, 2), (3, 0, 2, 5)]); B.tube('bone', [(-.25, -.94, .49), (0, -.94, .88), (.25, -.94, .49)], .018, 6)
    for q, th in ((.092, .012), (.055, .008)): B.tube('bone', [(q * math.cos(t), -.945, .60 + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)], th, 6)
    for i in range(8): a = i * math.pi / 4; B.tube('bone', [(.02 * math.cos(a), -.945, .60 + .02 * math.sin(a)), (.09 * math.cos(a), -.945, .60 + .09 * math.sin(a))], .006, 5)
    A = [(-.09, 0), (-.09, .28)] + [(-.09 * (1 - t), .28 + .15 * math.sin(t * math.pi / 2)) for t in np.linspace(.1, 1, 6)]; A = A + [(-x, z) for x, z in reversed(A[:-1])]; B.add('slatec', [(x, -.925, z) for x, z in A], [tuple(range(len(A)))]); [B.tube('bone', [(x * k_, -.93, z * (1 + (k_ - 1) * .4)) for x, z in A], .012, 6) for k_ in (1, 1.35)]
    # 围着塔的尖塔：矮柱、翻檐、凹下去的长针
    def pin(x, y, h, q, body=.46, twin=0, k='bone'):
        z = h * body; B.lathe('slate', x, y, [(q * 1.3, 0), (q * 1.15, z * .5), (q * 1.30, z * .52), (q * .95, z * .55), (q * .9, z * .92)], 8, .39)
        B.lathe(k, x, y, [(q * .92, z * .90), (q * 1.75, z * 1.0), (q * 1.80, z * 1.03), (q * 1.05, z * 1.09), (q * .78, z + (h - z) * .22), (q * .50, z + (h - z) * .48), (q * .28, z + (h - z) * .76), (.0015, h)], 8, .39)
        for i in range(8): a = i * math.pi / 4 + .39; B.tube(k, [(x + q * 1.7 * math.cos(a), y + q * 1.7 * math.sin(a), z * .99), (x + q * 1.75 * math.cos(a), y + q * 1.75 * math.sin(a), z * 1.06), (x + q * 1.5 * math.cos(a), y + q * 1.5 * math.sin(a), z * 1.13)], q * .14, 5)
        for t in (.30, .55): B.lathe(k, x, y, [(q * (1 - t) * .78, z + (h - z) * t), (q * (1 - t) * 1.12, z + (h - z) * (t + .008)), (q * (1 - t) * .74, z + (h - z) * (t + .02))], 8, .39)
        if twin: B.lathe(k, x + twin, y + .03, [(q * .7, 0), (q * .7, z * 1.0), (q * 1.1, z * 1.04), (q * .5, z * 1.12), (.001, z + (h - z) * .80)], 7)
    up = sk / 1.18
    for x, y, h, q, bd, tw in ((-.98, -.50, 1.92, .058, .55, .0), (-.74, -.40, 2.36, .070, .56, .085), (.78, -.40, 2.44, .072, .54, -.085), (1.16, -.42, 1.98, .062, .50, .0), (-.90, .25, 1.60, .05, .6, 0), (1.02, .35, 1.75, .05, .6, 0)): pin(x, y, h * up, q, bd, tw)
    for x in (-.46, .46):                                                                    # 前面两根：一圈圈的箍、一截透亮的灯室、细针
        z1, z2, z3 = .86 * up, 1.16 * up, 1.62 * up; y = -.80; B.lathe('bone', x, y, [q for i in range(13) for q in ((.046, z1 * (.35 + i * .05)), (.058, z1 * (.35 + i * .05) + .012), (.046, z1 * (.35 + i * .05) + .026))], 10); B.lathe('slate', x, y, [(.060, 0), (.052, z1 * .36)], 8); B.lathe('glass', x, y, [(.026, z1), (.026, z2)], 8)
        for i in range(6): a = i * math.pi / 3; B.lathe('bone', x + .036 * math.cos(a), y + .036 * math.sin(a), [(.007, z1), (.007, z2)], 5)
        B.lathe('bone', x, y, [(.052, z2 - .01), (.058, z2 + .01), (.036, z2 + .04), (.018, z2 + .16), (.001, z3)], 8)
    # 右边一大片石刃，左边一只弯钩；都叠几层
    for i, (k, q, w, t) in enumerate((('plate', (1.62, .02, 2.02), .42, .11), ('bone', (1.50, -.03, 1.88), .27, .10), ('plate', (1.36, -.07, 1.60), .22, .08), ('slate', (1.22, -.10, 1.30), .20, .07))): B.shard(k, (.74, .0 - i * .03, .42), (q[0], q[1], q[2] * up), (-.75, .12, .55), w, t, .42, .62)
    for k, pts, w in (('plate', [(-.70, -.1, .55), (-.92, -.12, .86), (-1.12, -.14, 1.14), (-1.34, -.16, 1.50)], .085), ('slate', [(-.72, -.2, .35), (-.90, -.22, .60), (-1.02, -.24, .86), (-1.12, -.26, 1.02)], .06)): P_ = spline([(x, y, z * up) for x, y, z in pts], 16); B.tube(k, P_, np.maximum(w * (1 - np.linspace(0, 1, 16) ** 1.3), .003), 4, .45, up=(0, 1, 0))
    for i in range(22): a = r.uniform(math.pi * 1.02, math.pi * 1.98); c, s = math.cos(a), math.sin(a); q = r.uniform(.76, .90); h = r.uniform(.3, .78) * up; B.shard(r.choice(('plate', 'slate', 'slate')), (c * q, s * q, 0), (c * (q + r.uniform(.08, .26)), s * (q + r.uniform(.05, .2)), h), (-s, c, 0), r.uniform(.10, .2), .06, .3, .7)
    if P['crown']: spires(B, r, top, R)
    B.out({'bone': 35, 'glass': 60})

def spires(B, r, top, R):
    """黑塔的顶：翻开的爪、第二节塔身、又一圈爪、一束针"""
    def claws(z, q, m, L, w, k):
        for i in range(m): a = i * 2 * math.pi / m + z; c, s = math.cos(a), math.sin(a); g = r.uniform(.75, 1.15); P_ = spline([(c * q * .8, s * q * .8, z - L * .5), (c * q * 1.06, s * q * 1.06, z), (c * q * 1.22, s * q * 1.22, z + L * .5 * g), (c * q * 1.14, s * q * 1.14, z + L * g)], 12); B.tube(k, P_, np.maximum(w * np.sin(np.linspace(.5, math.pi, 12)), .003), 5, .5, up=(-s, c, 0))
    claws(top, .54, 14, .42, .055, 'plate'); claws(top + .05, .46, 11, .55, .045, 'bone')
    prof = [(.50, top), (.44, top + .12), (.30, top + .30), (.27, top + .75), (.36, top + .95), (.34, top + 1.02), (.20, top + 1.12), (.17, top + 1.5)]; B.lathe('slatec', 0, 0, prof, 12); p = .05
    for j in range(int(.6 / p)): z = top + .30 + j * p; B.lathe('slate', 0, 0, [(.27, z), (.315, z), (.30, z + p * .55), (.27, z + p * .55)], 10, .3 + j * .02)
    claws(top + .92, .34, 12, .46, .045, 'plate'); claws(top + 1.0, .28, 9, .60, .036, 'bone')
    B.lathe('bone', 0, 0, [(.13, top + 1.1), (.14, top + 1.45), (.10, top + 1.52), (.075, top + 1.9), (.045, top + 2.35), (.0015, top + 3.0)], 8)
    for i in range(7): a = i * 2 * math.pi / 7; q = .15; B.lathe('bone', q * math.cos(a), q * math.sin(a), [(.035, top + 1.1), (.032, top + 1.4), (.045, top + 1.42), (.022, top + 1.5), (.0015, top + r.uniform(1.9, 2.45))], 6)

# ---------- 桥 ----------
def bridge(a, b, W, P):
    """a、b 两座塔的中心。白的一头：檐口线脚和卷草托座；黑的一头：一丛石刃"""
    z = P['bridge']; L = (b[0] - a[0]) / W; x0, x1 = .50, L - P_r(P, z) * .93; mid = x0 + (x1 - x0) * .56; T = lambda x, y, zz: (a[0] + x * W, a[1] + (b[1] - a[1]) * (x / L) + y * W, (z + zz) * W); r = random.Random(8); B = Bag(T)
    B.box('ivoryp', x0 - .05, mid, -.105, .105, -.055, -.018); B.box('ivoryp', x0 - .05, mid, -.125, .125, -.018, .0); B.box('ivoryp', x0 - .05, mid, -.090, .090, -.085, -.055); B.box('ivoryp', x0 - .05, mid + .02, -.115, .115, -.040, -.030)
    B.box('plate', mid - .02, x1 + .1, -.095, .095, -.075, -.005); B.box('slate', mid - .02, x1 + .1, -.112, .112, -.022, .0); B.box('slate', mid, x1, -.06, .06, -.12, -.075)
    for y in (-.108, .108):
        n = int((x1 - x0) / .030)
        for i in range(n): x = x0 + (i + .5) * (x1 - x0) / n; k = 'ivoryp' if x < mid else 'slate'; B.lathe(k, x, y, [(.0085, 0), (.0055, .010), (.009, .026), (.005, .042), (.0085, .052)], 6)
        for i in range(8): x = x0 + (i + .5) * (x1 - x0) / 8; k = 'ivoryp' if x < mid else 'slate'; B.box(k, x - .013, x + .013, y - .013, y + .013, 0, .078)
        B.box('ivoryp', x0, mid, y - .013, y + .013, .052, .064); B.box('slate', mid, x1, y - .013, y + .013, .052, .064)
    B.out({'ivoryp': 40}); C = Bag(T); k = 'carved'
    for y in (-.07, .07):
        bundle(C, k, [(x0 - .02, y, -.50), (x0 + .06, y, -.40), (x0 + .26, y, -.25), (x0 + .44, y, -.14), (x0 + .60, y, -.09)], (.02, .035, .03, .025, .015), 5, .024, 1.4, r, 34)
        for q, (cx, cz, s) in enumerate(((x0 + .13, -.18, .085), (x0 + .32, -.135, .055), (x0 + .12, -.42, .05))): C.tube(k, spline([(cx + s * m * math.cos(t), y, cz + s * m * math.sin(t)) for t, m in zip(np.linspace(0, 8.5, 18), np.linspace(1, .18, 18))], 40), .016, 7)
        for i in range(9): x = .05 + i * .058; leaf(C, k, (x0 + x, y, -.47 + .64 * x + .02), (.6, r.uniform(-.5, .5), -1), (1, r.uniform(-.2, .2), .55), r.uniform(.12, .19) * (1.15 - x), .036, r.uniform(1.8, 3.0))
        for _ in range(6): x = r.uniform(.0, .34); leaf(C, k, (x0 + x, y * 1.4, .02), (1, 0, -.2), (r.uniform(-.1, .5), 0, 1), r.uniform(.08, .17) * (1.2 - x), .024, r.uniform(1.6, 3.4))
    carve(C, k, .0060 * W, .006 * W * K, .04 * W * K, 0); D = Bag(T)
    for i in range(20):
        a_ = r.uniform(-1, 1); up = r.choice((-1, -1, 1)); root = (x1 + .16, r.uniform(-.10, .10), up * r.uniform(-.02, .10) - .03); tip = (x1 - r.uniform(.12, .52), r.uniform(-.24, .24), up * r.uniform(.08, .40) - .03); D.shard(r.choice(('plate', 'plate', 'slate', 'bone')) if i > 3 else 'plate', root, tip, (.4, r.uniform(-.5, .5), up), r.uniform(.08, .16), .045, .35, .8)
    for q, w in (((x1 - .40, -.16, -.56), .13), ((x1 - .20, -.20, -.44), .12), ((x1 - .24, -.14, .34), .11), ((x1 - .10, -.18, .42), .10), ((x1 - .62, -.12, -.20), .08)): D.shard('plate', (x1 + .12, -.05, -.04), q, (1, .2, .5), w, .05, .36, .7)
    D.out()
def P_r(P, z): return float(np.interp(z, *zip(*P['r'])))
