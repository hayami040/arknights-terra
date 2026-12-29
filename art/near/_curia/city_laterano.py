"""拉特兰主城。外形是远景那三格地砖并起来的轮廓（trefoil），不能改。照官方图搭：
Avg_bg_26_g1 大教堂正面（垂下来的白布、八角玻璃顶、玻璃高楼、鱼鳞拱廊、独立石柱），Avg_bg_26_g10 天台（圣像的菱形羽翼、M 形斜框、尖针、斜白板），Avg_bg_61_g1 左右两边（螺旋坡道、细立板、蓝孟莎顶）。
太阳北偏东 20 度、高 55 度：朝南的面往后倒不到 33 度就在影子里，所以布褶整体往后倒 31 度左右，每道褶子的东侧面吃到太阳。"""
from citykit import *
MAT = {
    'drape': ('#f6f1e6', .6, .08), 'saint': ('#eef1ee', .6, .05),                                # 这两个颜色只给大教堂的布和圣像，上色时靠它们认。第三个数是借来的一点亮：朝南的面全在影子里，不借就不是全图最亮
    'dfold': ('#97a1ab', .8, 0), 'dside': ('#ced1d3', .8, 0),                                                                 # 布褶之间的沟、褶子朝西的背光侧
    'wall': ('#e9e6dc', .75, 0), 'wallw': ('#ccced0', .8, 0), 'warm': ('#d8d4c8', .75, 0), 'warmw': ('#bfbdb8', .8, 0), 'cool': ('#cfd3d4', .75, 0), 'coolw': ('#b2b9c0', .8, 0),   # 三种白墙，各带一档朝西的暗面
    'trim': ('#ebe8df', .7, 0), 'deck': ('#c6c5bd', .85, 0), 'deck2': ('#a4abb0', .85, 0), 'win': ('#5b6d80', .5, 0), 'hole': ('#46535f', .8, 0), 'door': ('#030304', 1, 0),
    'blue': ('#3d5a86', .6, 0), 'blue2': ('#4a6a97', .6, 0), 'cyan': ('#4c7fa3', .55, 0), 'glass': ('#6fa9bd', .35, 0), 'glass2': ('#93c3cd', .35, 0),
    'street': ('#aeb4ba', .8, 0), 'pave': ('#b2b6b7', .85, 0), 'plaza': ('#d5d1c6', .7, 0), 'seam': ('#a8a79f', .8, 0), 'water': ('#8c9ca8', .25, 0), 'pool': ('#7c9bb1', .25, 0), 'court': ('#8f958f', .9, 0), 'grass': ('#728033', .95, 0),
    'tree': ('#55632c', .95, 0), 'tree2': ('#66763a', .95, 0), 'beige': ('#d6c6a2', .75, 0), 'plate': ('#7d8790', .6, 0),
    'tower': ('#97a3af', .8, 0), 'stain': ('#c3c7c8', .85, 0), 'hull': ('#5b6570', .7, 0), 'hulld': ('#343c45', .8, 0), 'wheel': ('#8a96a2', .6, 0), 'halo': ('#f6d169', .5, 1.1)}
R3 = math.sqrt(3) / 2; rad = math.radians
CEN = [(0, .5), (-.5 * R3, -.25), (.5 * R3, -.25)]                                               # 北格、西南格、东南格
SX = .238                                                                                        # 圣像的 x（y 是 0）
def trefoil(s=1.0):
    P = [(0, 1), (-.5 * R3, .75), (-.5 * R3, .25), (-R3, 0), (-R3, -.5), (-.5 * R3, -.75), (0, -.5), (.5 * R3, -.75), (R3, -.5), (R3, 0), (.5 * R3, .25), (.5 * R3, .75)]
    return [(x * s, y * s) for x, y in P]

# ---------- 平面几何 ----------
lerp = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
def area(P): return sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) / 2
def cent(P): return (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
def inset(P, t):
    """每条边往里收 t（可以给一串，每条边一个；负数往外）"""
    n = len(P); t = [t] * n if isinstance(t, (int, float)) else t; L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y) or 1e-9; L.append((x - (Y - y) / l * t[i], y + (X - x) / l * t[i], (X - x) / l, (Y - y) / l))
    for i in range(n):
        x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c
        if abs(k) < 1e-6: o.append((u, v)); continue
        s = ((u - x) * d - (v - y) * c) / k; o.append((x + a * s, y + b * s))
    return o
def okay(P, Q):
    """收进去以后还是个正常的多边形吗：每条边方向没翻"""
    n = len(P); return all((Q[(i + 1) % n][0] - Q[i][0]) * (P[(i + 1) % n][0] - P[i][0]) + (Q[(i + 1) % n][1] - Q[i][1]) * (P[(i + 1) % n][1] - P[i][1]) > 0 for i in range(n))
def clip(P, p, n, o=0):
    """留下 (q-p)·n >= o 的那一半"""
    R = []; f = lambda q: (q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1] - o
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; u, v = f(a), f(b)
        if u >= 0: R.append(a)
        if (u >= 0) != (v >= 0): R.append(lerp(a, b, u / (u - v)))
    return R
def clean(P, e=.004): return [p for i, p in enumerate(P) if math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > e]
def chamfer(P, c):
    """尖角削平，像街角的楼。每个角给一串点：没削的一个，削了的两个"""
    o = []; n = len(P)
    for i in range(n):
        a, b, d = P[i - 1], P[i], P[(i + 1) % n]; u = (a[0] - b[0], a[1] - b[1]); v = (d[0] - b[0], d[1] - b[1]); lu, lv = math.hypot(*u), math.hypot(*v)
        if (u[0] * v[0] + u[1] * v[1]) / (lu * lv) > .2: k = min(c, lu * .3, lv * .3); o.append([(b[0] + u[0] / lu * k, b[1] + u[1] / lu * k), (b[0] + v[0] / lv * k, b[1] + v[1] / lv * k)])
        else: o.append([b])
    return o
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def norm(p, q): l = math.hypot(q[0] - p[0], q[1] - p[1]) or 1e-9; return ((q[1] - p[1]) / l, -(q[0] - p[0]) / l)      # 逆时针多边形的外法线

# ---------- 基本形 ----------
TONE = {'wall': 'wallw', 'warm': 'warmw', 'cool': 'coolw'}
def loft(m, k, P, z0, Q, z1, cap=None):
    n = len(P); m.add(k, [(*p, z0) for p in P] + [(*q, z1) for q in Q], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.add(cap or k, [(*q, z1) for q in Q], [tuple(range(n))])
def mass(m, P, z0, z1, k='wall', top='deck'):
    """直墙的体块：朝西的几面用暗一档的墙色，体面一眼分得开"""
    for p, q in edges(P): m.add(k if norm(p, q)[0] > -.15 else TONE.get(k, k), [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, 1, 2, 3)])
    m.add(top, [(*p, z1) for p in P], [tuple(range(len(P)))])
def rect(x, y, w, d, a=0): c, s = math.cos(a), math.sin(a); return [(x + c * i * w / 2 - s * j * d / 2, y + s * i * w / 2 + c * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def ring(m, k, P, t, z, h):
    I = inset(P, t); n = len(P)
    for i in range(n): j = (i + 1) % n; m.prism(k, [P[i], P[j], I[j], I[i]], z, z + h)
def quad(m, k, p, q, z0, z1, e=.0008):
    """贴在墙 p→q 外面的一块"""
    n = norm(p, q); m.add(k, [(p[0] + n[0] * e, p[1] + n[1] * e, z0), (q[0] + n[0] * e, q[1] + n[1] * e, z0), (q[0] + n[0] * e, q[1] + n[1] * e, z1), (p[0] + n[0] * e, p[1] + n[1] * e, z1)], [(0, 1, 2, 3)])
def ball(m, k, x, y, z, r, rz=None, n=8, half=False):
    rz = rz or r; J = 4; T = [(math.pi / 2) * j / J for j in range(J)] if half else [-math.pi / 2 + math.pi * (j + .5) / (J + 1) for j in range(J + 1)]; v = [(x + r * math.cos(t) * math.cos(2 * math.pi * i / n), y + r * math.cos(t) * math.sin(2 * math.pi * i / n), z + rz * math.sin(t)) for t in T for i in range(n)] + [(x, y, z + rz)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(T) - 1) for i in range(n)] + [((len(T) - 1) * n + i, (len(T) - 1) * n + (i + 1) % n, len(T) * n) for i in range(n)]; m.add(k, v, f)
def turn(m, k, x, y, S, n=16, sx=1, sy=1, flute=0):
    """一摞圆截面：S = [(半径, 高)…]；flute 让半径一凸一凹，像石柱的凹槽或袍子的褶"""
    v = [(x + r * sx * (1 - flute * (i % 2)) * math.cos(2 * math.pi * i / n), y + r * sy * (1 - flute * (i % 2)) * math.sin(2 * math.pi * i / n), z) for r, z in S for i in range(n)]; m.add(k, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(S) - 1) for i in range(n)] + [tuple(range((len(S) - 1) * n, len(S) * n))])
def spike(m, k, x, y, z, w, h, d=None): m.prism(k, rect(x, y, w, d or w), z, z + h, .12)
def tree(m, r, x, y, z, s): k = 'tree' if r.random() < .65 else 'tree2'; ball(m, k, x, y, z + s * .95, s, s * 1.05, 7); ball(m, k, x + s * .45, y - s * .35, z + s * .7, s * .62, None, 6)
def arch(w, s, n=8, pt=False):
    """拱的外轮廓，从左脚到右脚，(横, 高)：w 半宽，s 起拱高；pt 尖拱"""
    if pt: R = 2 * w; a = [(w - R * math.cos(t), s + R * math.sin(t)) for t in [rad(60) * i / (n // 2) for i in range(n // 2 + 1)]]; return [(-w, 0)] + a + [(-x, z) for x, z in a[-2::-1]] + [(w, 0)]
    return [(-w, 0)] + [(-w * math.cos(math.pi * i / n), s + w * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(w, 0)]
def vault(m, k, kt, F, A, v0, v1, z=0):
    """拱形的实心块：F(横, 外, 高) 把局部坐标换成城里的坐标；前脸 k，拱背 kt"""
    n = len(A); m.add(kt, [F(u, v0, z + h) for u, h in A] + [F(u, v1, z + h) for u, h in A], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); m.add(k, [F(u, v1, z + h) for u, h in A], [tuple(range(n))[::-1]]); m.add(k, [F(u, v0, z + h) for u, h in A], [tuple(range(n))])
def hoop(m, k, F, A, B, v0, v1, z=0):
    """拱圈：外轮廓 A、内轮廓 B，点数一样"""
    n = len(A)
    for P, a, b in ((A, v0, v1), (B, v1, v0)): m.add(k, [F(u, a, z + h) for u, h in P] + [F(u, b, z + h) for u, h in P], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    m.add(k, [F(u, v1, z + h) for u, h in A] + [F(u, v1, z + h) for u, h in B], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
frame = lambda x, y, a: (lambda u, v, z: (x + math.cos(a) * u + math.sin(a) * v, y + math.sin(a) * u - math.cos(a) * v, z))          # a 是墙的走向，外是右手边

# ---------- 街区 ----------
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 9 + y * 5 + s) + math.sin(y * 11 - x * 6 + s * 2.3))
def windows(m, p, q, z, h, r, arc=True):
    """一面墙上的窗：底层一排拱洞，上面一层层竖窗"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int((L - .008) / .0145); fl = max(1, int((h - .020) / .019))
    if n < 1: return
    for i in range(n):
        t = lambda s: lerp(p, q, ((L - n * .0145) / 2 + (i + .5) * .0145 + s) / L)
        if arc: quad(m, 'hole', t(-.0042), t(.0042), z + .001, z + .0135)
        for j in range(fl): z0 = z + .0205 + j * .019; quad(m, 'win', t(-.0032), t(.0032), z0, z0 + .0105)
def roof(m, r, Q, z, kind, k, op, deep=False):
    """op 是每条边露不露在外面：露的往里收成坡，和邻居共用的墙不收"""
    n = len(Q); P_ = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in edges(Q)); D = 4 * area(Q) / P_ if n != 4 or all(op) else math.hypot(Q[0][0] - Q[3][0], Q[0][1] - Q[3][1]); T = lambda t, w=0: inset(Q, [t if o else w for o in op]); C = T(-.003); m.prism('trim', C, z - .0035, z + .001); bl = r.choice(('blue', 'blue', 'blue', 'blue2', 'blue2', 'cyan')) if not deep else 'blue'
    if kind == 'gable' and n == 4 and op[0] and not op[1]:
        a, b, c, d = C; h = D * .42; e, f = lerp(d, a, .5), lerp(b, c, .5); v = [(*a, z), (*b, z), (*c, z), (*d, z), (*e, z + h), (*f, z + h)]; m.add(bl, v, [(0, 1, 5, 4), (2, 3, 4, 5)]); m.add(k, v, [(1, 2, 5), (3, 0, 4)])
    elif kind in ('gable', 'mans'):
        t = min(.0090, D * .28); t = t if okay(Q, T(t)) else .002; h = r.uniform(.012, .017); loft(m, bl, T(-.001), z + .001, T(t), z + h, 'blue2' if r.random() < .8 or deep else 'deck2'); I = T(D * .36, .008)
        if D > .024 and r.random() < .35 and okay(Q, T(D * .40, .012)): mass(m, I, z + h, z + h + .007, k, 'trim')
    else:
        ring(m, 'trim', C, .0062, z, .0055); m.prism('deck' if r.random() < .55 else 'deck2', T(.002), z - .001, z + .0018); I = T(D * .30, .009)
        if okay(Q, T(D * .34, .014)) and r.random() < .8:
            h = r.uniform(.010, .017)
            if r.random() < .45: loft(m, bl, I, z + .001, inset(I, .004) if okay(I, inset(I, .006)) else I, z + h, 'blue2')
            else: mass(m, I, z, z + h, k, 'trim')
    if n == 4 and kind != 'flat' and not op[1]: c = lerp(lerp(Q[1], Q[2], .5), lerp(Q[0], Q[3], .5), .08); m.box('trim', *c, z, .0075, .0075, D * .40 + .012, math.atan2(Q[1][1] - Q[0][1], Q[1][0] - Q[0][0]))
def house(m, r, Q, z, h, kind, k, op=(1, 0, 1, 0), deep=False):
    mass(m, Q, z, z + h, k, 'deck'); roof(m, r, Q, z + h, kind, k, op, deep)
    for i, (p, q) in enumerate(edges(Q)):
        if op[i] and norm(p, q)[1] < -.3: windows(m, p, q, z, h, r, len(Q) != 4 or i == 0 or all(op))
def foot(p, a, b): dx_, dy_ = b[0] - a[0], b[1] - a[1]; t = ((p[0] - a[0]) * dx_ + (p[1] - a[1]) * dy_) / (dx_ * dx_ + dy_ * dy_); return t, (a[0] + dx_ * t, a[1] + dy_ * t)
def block(m, r, P, z, h0, blue, D=.027, green=.35, deep=False):
    """一个街区：转角各一栋，中间沿街一排方正的楼，里面是院子；太小的就是一栋。deep：圣像翅膀背后那一片，屋顶全用深蓝，给翅膀垫底"""
    m.prism('pave', P, -.02, z); C0 = clean(inset(P, .0045)); n = len(C0); K = chamfer(C0, .018); I = inset(C0, D); k0 = r.choice(('wall', 'wall', 'warm', 'cool')); pick = lambda: k0 if r.random() < .6 else r.choice(('wall', 'warm', 'cool')); kind = lambda: r.choice(('mans', 'mans', 'gable')) if r.random() < blue else 'flat'
    ok = okay(C0, I) and area(I) > .0004; F = []
    if ok:
        for i in range(n): p, q = C0[i], C0[(i + 1) % n]; a, A = foot(I[i], p, q); b, B = foot(I[(i + 1) % n], p, q); F.append((A, B)); ok = ok and b > a - .02
    if not ok: Q = [q for c in K for q in c]; house(m, r, Q, z, h0 * r.uniform(1.0, 1.45), 'mans' if r.random() < blue else 'flat', k0, [1] * len(Q), deep); return
    g = r.random() < green; m.prism('grass' if g else 'court', I, z - .01, z + .001); kd = kind()
    for i in range(n):
        c = K[i]; Q = clean([F[i - 1][1]] + c + [F[i][0]] + [I[i]], .0015); house(m, r, Q, z, h0 * r.uniform(1.0, 1.30), kd if r.random() < .5 else 'mans' if r.random() < blue + .15 else 'flat', pick(), [1] * (len(Q) - 2) + [0, 0], deep)
        p, q, s, u = F[i][0], F[i][1], I[(i + 1) % n], I[i]; L = math.hypot(q[0] - p[0], q[1] - p[1]); T = [0]
        if L < .006: continue
        while T[-1] < 1 - 1e-6: t = r.choice((.026, .032, .040, .055, .080)) / L; T.append(1 if T[-1] + t * 1.5 > 1 else T[-1] + t)
        kd = kind(); h = h0 * r.uniform(.8, 1.15)
        for a, b in zip(T, T[1:]):
            if r.random() < .55: h = h0 * r.uniform(.68, 1.25)
            if r.random() < .5: kd = kind()
            house(m, r, [lerp(p, q, a), lerp(p, q, b), lerp(u, s, b), lerp(u, s, a)], z, h, kd, pick(), (1, 0, 1, 0), deep)
    if g or r.random() < .3: x, y = cent(I); [tree(m, r, x + r.uniform(-.010, .010), y + r.uniform(-.008, .008), z, r.uniform(.008, .011)) for _ in range(3)]
DIR = [rad(30), rad(90), rad(150)]
def carve(r, P, A0, w):
    """把一片地按三个方向（都和六边形的边平行）一刀刀切成街区"""
    if area(P) < A0(*cent(P)) * r.uniform(.85, 1.45): return [P]
    best = None
    for a in DIR:
        n = (-math.sin(a), math.cos(a)); S = [p[0] * n[0] + p[1] * n[1] for p in P]; e = (max(S) - min(S)) * r.uniform(.8, 1.2)
        if best is None or e > best[0]: best = (e, n, min(S) + (max(S) - min(S)) * r.uniform(.42, .58))
    _, n, c = best; o = (n[0] * c, n[1] * c); A, B = clip(P, o, n, w / 2), clip(P, o, (-n[0], -n[1]), w / 2); w2 = max(.013, w * .8); return [q for X in (A, B) if len(X) > 2 and area(X) > .0009 for q in carve(r, clean(X), A0, w2)]

# ---------- 点睛的楼 ----------
def dome(m, x, y, z, s, h=.05):
    """蓝色半球顶：方座、一圈柱子的鼓座、半球、小亭"""
    mass(m, rect(x, y, s * 2.3, s * 2.3, rad(30)), z, z + h, 'wall', 'deck'); ring(m, 'trim', rect(x, y, s * 2.36, s * 2.36, rad(30)), .005, z + h, .005); turn(m, 'hole', x, y, [(s * .78, z + h), (s * .78, z + h + s * .55)]); turn(m, 'trim', x, y, [(s * .98, z + h + s * .55), (s * .98, z + h + s * .68)])
    for i in range(12): t = i * math.pi / 6; m.box('trim', x + s * .88 * math.cos(t), y + s * .88 * math.sin(t), z + h, .0062, .0062, s * .56, t)
    ball(m, 'cyan', x, y, z + h + s * .68, s * .90, s * .84, 14, True); turn(m, 'trim', x, y, [(s * .17, z + h + s * 1.46), (s * .17, z + h + s * 1.75), (.001, z + h + s * 2.15)], 8)
def temple(m, x, y, z, s):
    """圆柱小神殿"""
    for i in range(3): turn(m, 'pave' if i % 2 else 'trim', x, y, [(s * (1.3 - .1 * i), z + i * .005), (s * (1.3 - .1 * i), z + .005 + i * .005)])
    turn(m, 'hole', x, y, [(s * .55, z + .015), (s * .55, z + .05)]); turn(m, 'trim', x, y, [(s * 1.03, z + .05), (s * 1.03, z + .060)]); turn(m, 'blue2', x, y, [(s * .98, z + .060), (.002, z + .083)])
    for i in range(10): t = i * math.pi / 5; m.prism('trim', poly(6, .0042, 0, x + s * .88 * math.cos(t), y + s * .88 * math.sin(t)), z + .015, z + .05)
def belfry(m, x, y, z, s, h):
    """方钟楼（广场图中间远处）：竖长窗，四角小塔带蓝尖顶，中间蓝四坡顶"""
    a = rad(30); P = rect(x, y, s, s, a); mass(m, P, z, z + h, 'warm', 'deck'); ring(m, 'trim', inset(P, -.003), .006, z + h * .62, .005); ring(m, 'trim', inset(P, -.003), .007, z + h, .008)
    for p, q in edges(P):
        if norm(p, q)[1] < 0:
            for t in (.24, .5, .76): c = lerp(p, q, t); e = lerp(p, q, t + .0042 / s); b = lerp(p, q, t - .0042 / s); quad(m, 'hole', b, e, z + h * .68, z + h * .93); quad(m, 'win', b, e, z + h * .30, z + h * .52)
    for p in inset(P, .002): m.prism('trim', poly(6, .0095, 0, *p), z, z + h + .026); m.prism('blue', poly(6, .0105, 0, *p), z + h + .026, z + h + .050, .05)
    loft(m, 'blue', inset(P, .008), z + h + .006, inset(P, s * .36), z + h + .034); spike(m, 'trim', x, y, z + h + .03, .006, .040)
def ribbed(m, x, y, z, w, d, h, a, k='cool'):
    """竖条密的板楼（天台图右边）：一片片外挑的竖肋，顶上一块机房"""
    P = rect(x, y, w, d, a); mass(m, P, z, z + h, k, 'deck'); n = max(4, round(w / .0145))
    for s in (0, 2):
        p, q = P[s], P[s + 1]; b = norm(p, q); quad(m, 'win', p, q, z + .012, z + h - .006, .0004)
        for i in range(n + 1): c = lerp(p, q, i / n); m.box('trim', c[0] + b[0] * .003, c[1] + b[1] * .003, z, .0062, .010, h + .006, a)
    ring(m, 'trim', inset(P, -.002), .006, z + h, .006); mass(m, rect(x, y, w * .5, d * .5, a), z + h, z + h + .016, k, 'trim')
def eem(m, x, y, z, a, w, h, n, gap, sh=.045, sec=.022, k='trim'):
    """连着的 M：几副斜立的门形框并排，(a 是框面的走向)"""
    F = frame(x, y, a); b = sec
    for i in range(n):
        v = (i - (n - 1) / 2) * gap; o = -.10 * h; us = (i - (n - 1) / 2) * sh
        A = [(-w / 2, 0), (-w * .13, h), (w * .13, h), (w / 2, 0)]; B = [(-w / 2 + b, 0), (-w * .13 + b * .62, h - b), (w * .13 - b * .62, h - b), (w / 2 - b, 0)]; G = lambda u, vv, zz, us=us: F(u + us, vv + o * zz / h, z + zz)
        hoop(m, k, G, A, B, v - b * .7, v + b * .7); m.add('coolw', [G(u, v - b * .7, q) for u, q in A] + [G(u, v - b * .7, q) for u, q in B], [(4 + j, 5 + j, j + 1, j) for j in range(3)])
def slats(m, x, y, z, a, n, h, r, gap=.013, k='cool'):
    """成排的细立板"""
    for i in range(n): u = (i - (n - 1) / 2) * gap; m.box(k, x + math.cos(a) * u, y + math.sin(a) * u, z, .0066, .011, h * r.uniform(.8, 1.12), a)

# ---------- 城墙和底盘 ----------
def rampart(m, r):
    O = trefoil(1.015); K = inset(O, .007); I = inset(O, .052); n = len(O); ZT = .108
    m.prism('street', I, -.03, 0)
    for i in range(n):
        j = (i + 1) % n; p, q = O[i], O[j]; N = norm(p, q); L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); wk = 'wall' if N[0] > -.15 else 'warm'; at = lambda t, e=0: (p[0] + (q[0] - p[0]) * t + N[0] * e, p[1] + (q[1] - p[1]) * t + N[1] * e)
        m.prism('wallw' if wk == 'wall' else 'warmw', [K[i], K[j], I[j], I[i]], -.10, ZT - .006); m.prism('deck', [K[i], K[j], I[j], I[i]], ZT - .006, ZT - .004)      # 墙芯，凹下去的面
        A, B = inset(O, -.003), inset(O, .010); m.prism('trim', [A[i], A[j], B[j], B[i]], ZT - .008, ZT + .006); A, B = inset(O, .046), I; m.prism('trim', [A[i], A[j], B[j], B[i]], ZT - .02, ZT + .001)          # 外侧的亮边、里侧的矮沿
        if N[1] > .3: m.prism(wk, [O[i], O[j], K[j], K[i]], -.10, ZT - .008); 
        k = 6; b = 1 / k
        m.prism(wk, [O[i], O[j], K[j], K[i]], .062, ZT - .008); m.prism(wk, [O[i], O[j], K[j], K[i]], -.10, -.078)                                                  # 上下两道实带，中间是竖条
        for s in range(k):
            c = int(L * b / .0165)
            for w in range(c):
                t = (s + (w + .5) / c) * b
                if N[1] < .3: m.box(wk, *at(t, -.0035), -.08, .0085, .007, .144, a)
            if N[1] < .3:
                for w in r.sample(range(c), 3): t = (s + (w + 1) / c) * b; d = r.choice((.016, .024, .034)); e = .0026 / L; quad(m, 'stain', at(t - e), at(t + e), ZT - .008 - d, ZT - .008, .0006)          # 雨痕：从墙头往下，对着竖条的缝
            if s and N[1] < .3: x, y = at(s * b, .001); m.box(wk, x, y, -.10, .021, .022, .150, a); c4 = [at(s * b - .0105 / L, .012), at(s * b + .0105 / L, .012), at(s * b + .0105 / L, -.004), at(s * b - .0105 / L, -.004)]; m.add('trim', [(*c4[0], .050), (*c4[1], .050), (*c4[2], .074), (*c4[3], .074)], [(0, 1, 2, 3)]); m.add(wk, [(*c4[0], .050), (*c4[3], .074), (*c4[3], .050)], [(0, 1, 2)]); m.add(wk, [(*c4[1], .050), (*c4[2], .050), (*c4[2], .074)], [(0, 1, 2)])
        if N[1] > .3:
            c = int(L / .030)
            for w in range(c): u, v = (w + .5) / c, (w + 1) / c; e = -.0535; m.box('warm', *at(v, e), 0, .009, .006, .088, a); F = frame(*at(u, e + .001), a + math.pi); A = arch(.0075, .040, 6); m.add('stain', [F(g, .001, h) for g, h in A], [tuple(range(len(A)))[::-1]])
        # 底盘：往里收的金属带，凹槽里一个个大轮
        H, U = inset(O, .010), inset(O, .034); m.prism('hull', [O[i], O[j], U[j], U[i]], -.106, -.098); m.prism('hulld', [U[i], U[j], I[j], I[i]], -.34, -.10); hp, hq = H[i], H[j]
        if N[1] < .3:
            for s in range(12):
                c = lerp(hp, hq, (s + .5) / 12); m.box('hull', *lerp(hp, hq, s / 12), -.34, .012, .026, .238, a); F = frame(*c, a); v = [F(.0205 * math.cos(t), .004, -.128 + .0205 * math.sin(t)) for t in [2 * math.pi * e / 10 for e in range(10)]]; w = [F(.0205 * math.cos(t), -.016, -.128 + .0205 * math.sin(t)) for t in [2 * math.pi * e / 10 for e in range(10)]]; m.add('wheel', v + w, [tuple(range(10))[::-1]] + [(e, (e + 1) % 10, 10 + (e + 1) % 10, 10 + e) for e in range(10)]); m.add('hulld', [F(.0075 * math.cos(t), .0045, -.128 + .0075 * math.sin(t)) for t in [2 * math.pi * e / 8 for e in range(8)]], [tuple(range(8))[::-1]])
            m.prism('hull', [H[i], H[j], U[j], U[i]], -.34, -.150)
    for i, (x, y) in enumerate(O):                                                                # 转角：略厚的六角墩
        re = i in (2, 6, 10); s = .958 if not re else .93; x, y = x * s, y * s
        if not re: P = poly(6, .043, 0 if i % 1 else rad(30), x, y); mass(m, P, -.10, ZT + .016, 'wall', 'deck'); ring(m, 'trim', inset(P, -.002), .008, ZT + .012, .010)
def gate(m, x, y, a, w, h, z0, tower=True):
    """城门楼：a 是门面的走向，外是右手边"""
    F = frame(x, y, a); P = [F(-w / 2, .020, 0)[:2], F(w / 2, .020, 0)[:2], F(w / 2, -.045, 0)[:2], F(-w / 2, -.045, 0)[:2]]; mass(m, P, z0, h, 'wall', 'deck'); ring(m, 'trim', inset(P, -.003), .008, h - .006, .010)
    for v in (.0208, -.0458):
        if v > 0 and z0 > -.05: continue
        A, B = arch(w * .25, .045 - (z0 if v > 0 else 0)), arch(w * .19, .045 - (z0 if v > 0 else 0)); z = z0 if v > 0 else 0; vault(m, 'trim', 'trim', F, A, v * .98, v * 1.03, z); m.add('hole', [F(u, v * 1.05, z + q) for u, q in B], [tuple(range(len(B)))[::-1] if v > 0 else tuple(range(len(B)))])
    if tower:
        for s in (-1, 1): c = F(s * w * .56, -.010, 0)[:2]; Q = rect(*c, .034, .056, a); mass(m, Q, z0, h + .034, 'wall', 'deck'); ring(m, 'trim', inset(Q, -.003), .008, h + .030, .008)

# ---------- 大教堂 ----------
XC, Y0, ZD, RUN = -.150, .562, .336, .220                                                        # 布的中线 x、挂起来的地方 y、挂多高、往外摊开多远
def dy(u, z): h = min(1, max(0, z / ZD)); return Y0 + .050 * u * u - RUN * (1 - h) ** 1.06
def dx(u, z): h = min(1, max(0, z / ZD)); return XC + u * (.176 - .024 * h) + (.045 * (1 - h) ** 2 * max(0, u - .55) / .45 if u > 0 else -.020 * (1 - h) ** 2 * max(0, -u - .6) / .4)
def strand(m, k, C, W, shape, cap=True, dark=()):
    """沿一条中线（x,y,z）放样：W 每站的 (半宽, 深)，shape 是截面 [(横, 深)…]，从东到西。深的方向永远垂直于中线；dark 是哪几条面用背光色"""
    n = len(shape); v = []
    for i, (x, y, z) in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]; ty, tz = b[1] - a[1], b[2] - a[2]; l = math.hypot(ty, tz) or 1e-9; ny, nz = tz / l, -ty / l; w, d = W[i]
        if ny > 0 and nz < 0: ny, nz = -ny, -nz
        v += [(x + s * w, y + ny * q * d, z + nz * q * d) for s, q in shape]
    f = lambda i: [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(C) - 1)]; m.add(k, v, [q for i in range(n - 1) if i not in dark for q in f(i)] + ([tuple(range(n))] if cap else []))
    if dark: m.add('dside', v, [q for i in dark for q in f(i)])
FOLD = [(1, -.1), (.78, .28), (-.12, 1), (-.52, .92), (-1, -.1)]                                 # 一道褶：东侧长长一面斜着朝太阳，西侧短而陡
FLAT = [(1, -.1), (.86, .50), (.30, 1), (-.62, .80), (-.92, .45), (-1, -.1)]                            # 宽而平的一片
HOODS = [(1, -.1), (.92, .55), (.62, 1), (.34, .62), (.10, .30), (-.10, .42), (-.34, .66), (-.62, 1), (-.92, .55), (-1, -.1)]          # 正中那道：两股夹一道凹槽，像披着的兜帽
def drape(m, r):
    Z = [ZD, ZD * .85, ZD * .68, ZD * .5, ZD * .32, ZD * .16, 0]; U = [-1 + i / 12 for i in range(25)]
    m.add('dfold', [(dx(u, z), dy(u, z) + .004, z) for z in Z for u in U], [(j * 25 + i, (j + 1) * 25 + i, (j + 1) * 25 + i + 1, j * 25 + i + 1) for j in range(len(Z) - 1) for i in range(24)])
    for u in (-1, 1):                                                                             # 布的两侧收口
        for a, b in zip(Z, Z[1:]): m.add('drape', [(dx(u, a), dy(u, a), a), (dx(u, b), dy(u, b), b), (dx(u, b), Y0 + .12, b), (dx(u, a), Y0 + .12, a)], [(0, 1, 2, 3)])
    L = [(-.965, .060, .98, FOLD), (-.84, .085, 1, FLAT), (-.725, .042, .95, FOLD), (-.625, .070, 1, FOLD), (-.525, .040, .93, FOLD), (.015, .052, 1, FOLD), (.10, .036, .94, FOLD), (.205, .082, 1.01, FLAT), (.315, .040, .95, FOLD), (.405, .058, 1, FOLD), (.50, .036, .93, FOLD), (.625, .100, 1, FLAT), (.745, .038, .95, FOLD), (.83, .056, 1, FOLD), (.95, .072, .97, FLAT)]
    for u, w, t, shape in L:                                                                      # 十五道从屋顶翻下来的长褶：有窄而尖的，也有宽而平的
        zt = ZD * t; w *= .176; H = [zt, zt * .93, zt * .8, zt * .62, zt * .45, zt * .28, zt * .13, 0]; b = r.uniform(-.02, .02); f = r.uniform(1.9, 2.4) if shape is FOLD else r.uniform(1.0, 1.2)
        C = [(dx(u, zt), Y0 + .050 * u * u + .055, zt), (dx(u, zt), Y0 + .050 * u * u + .020, zt + .003)] + [(dx(u + b * (1 - z / zt), z), dy(u, z), z) for z in H]
        W = [(w * .55, w * .5), (w * .9, w * 1.0)] + [(w * (.92 + .30 * (1 - z / zt) ** 2), w * f * (.95 + .25 * (1 - z / zt))) for z in H]; strand(m, 'drape', C, W, shape, True, (3,) if shape is FOLD else (3, 4))
    for u, t, w in ((-.93, .55, .030), (-.66, .34, .024), (.13, .30, .026), (.42, .44, .030), (.74, .58, .034), (.99, .80, .040)):          # 下摆：上尖下宽的一片片，往外摊开
        H = [ZD * t * q for q in (1, .7, .4, .15, 0)]; strand(m, 'drape', [(dx(u, z) + .010 * (1 - z / (ZD * t)), dy(min(u, 1), z) - .010 - .008 * (1 - z / (ZD * t)), z) for z in H], [(.002 + w * (1 - z / (ZD * t)), .006 + .012 * (1 - z / (ZD * t))) for z in H], FLAT, True, (4,))
    for u0, n, zt, dz in ((.055, 5, .56, -.06), (.52, 4, .40, -.05), (-.77, 3, .36, .06)):        # 半截的褶，一根比一根低，像管风琴
        for i in range(n): u = u0 + i * .050; t = (zt + dz * i) * ZD; H = [t, t * .6, t * .25, 0]; C = [(dx(u, z), dy(u, z) - .014, z) for z in H]; m.add('drape', [(dx(u, t) + s * .0040, dy(u, t) - .014 + q, t) for s, q in ((-1, -.012), (1, -.012), (1, .016), (-1, .016))], [(0, 1, 2, 3)]); strand(m, 'drape', C, [(.0040, .012)] * 4, [(1, -1), (1, 1), (-1, 1), (-1, -1)], False)
    u = -.27; x = lambda z: dx(u, z)                                                              # 兜帽
    H = [(ZD + .050, .004, .028, .024), (ZD + .030, -.022, .037, .040), (ZD - .02, -.030, .042, .050), (ZD * .80, -.028, .043, .050), (ZD * .62, -.024, .036, .044), (ZD * .45, -.020, .032, .042), (ZD * .30, -.016, .038, .042), (ZD * .15, -.010, .050, .042), (0, -.004, .060, .040)]
    C = [(x(ZD), Y0 + .110, ZD + .006), (x(ZD), Y0 + .060, ZD + .040)] + [(x(z), dy(u, z) + e, z) for z, e, _, _ in H]; strand(m, 'drape', C, [(.018, .010), (.026, .018)] + [(w, d) for _, _, w, d in H], HOODS, True, (3, 4, 7, 8))
    # 尖拱门，三层拱线一层层往里退
    px, py = x(0), dy(u, 0) - .058; F = frame(px, py, 0); m.prism('drape', [(px - .050, py + .020), (px + .050, py + .020), (px + .050, py + .06), (px - .050, py + .06)], 0, .055, .8)
    A = [arch(w, s, 10, True) for w, s in ((.042, .046), (.034, .042), (.031, .041), (.024, .036), (.0215, .035), (.0155, .030))]
    for i in range(3): hoop(m, 'drape', F, A[2 * i], A[2 * i + 1], -.03, .012 - i * .008)
    for i in range(2): hoop(m, 'dfold', F, A[2 * i + 1], A[2 * i + 2], -.03, .001 - i * .008)
    m.add('door', [F(a, -.012, b) for a, b in A[5]], [tuple(range(len(A[5])))[::-1]])          # 推进用：门是敞开的，里面黑，去掉两根立柱（官方图 Avg_26_i02 就是这样）。每一档都这样
def louvre(m, P, z0, z1, k='trim', gap=.018):
    """墙上一道道横线"""
    z = z0 + gap
    while z < z1 - .008: ring(m, k, inset(P, -.0015), .004, z, .0035); z += gap
def cathedral(m, r):
    m.prism('plaza', [(-.385, .345), (-.35, .322), (.035, .322), (.105, .36), (.105, .77), (-.385, .77)], -.01, .010); m.prism('trim', [(-.345, .305), (.03, .305), (.105, .355), (.105, .5), (-.345, .5)], -.01, .006)
    B = [(XC - .150, Y0 + .02), (XC + .152, Y0 + .02), (XC + .152, .770), (XC - .150, .770)]; mass(m, B, 0, ZD - .004, 'wall', 'deck'); ring(m, 'trim', B, .010, ZD - .004, .008)
    gx, gy = XC + .012, .690; O = poly(8, .118, rad(22.5), gx, gy); M_ = poly(8, .086, rad(22.5), gx, gy); T = poly(8, .040, rad(22.5), gx, gy); m.prism('trim', poly(8, .126, rad(22.5), gx, gy), ZD - .01, ZD + .010)      # 压扁的八角形玻璃顶
    for i in range(8): j = (i + 1) % 8; k = 'glass' if i % 2 else 'glass2'; m.add(k, [(*O[i], ZD + .010), (*O[j], ZD + .010), (*M_[j], ZD + .034), (*M_[i], ZD + .034)], [(0, 1, 2, 3)]); m.add('glass2' if i % 2 else 'glass', [(*M_[i], ZD + .034), (*M_[j], ZD + .034), (*T[j], ZD + .046), (*T[i], ZD + .046)], [(0, 1, 2, 3)]); m.beam('trim', (*O[i], ZD + .010), (*M_[i], ZD + .034), .005, .003); m.beam('trim', (*M_[i], ZD + .034), (*T[i], ZD + .046), .005, .003); m.beam('trim', (*M_[i], ZD + .033), (*M_[j], ZD + .033), .005, .003)
    m.prism('trim', T, ZD + .040, ZD + .050)
    for x, y, w, d, h, k in ((-.326, .660, .056, .17, .290, 'wall'), (-.340, .575, .050, .08, .195, 'cool')): P = rect(x, y, w, d); mass(m, P, 0, h, k, 'deck'); louvre(m, P, h * .45, h, 'trim', .020); ring(m, 'trim', P, .006, h, .005)      # 左肩两级
    P = [(-.002, .590), (.076, .600), (.076, .750), (-.002, .750)]; mass(m, P, 0, .322, 'cool', 'deck2'); ring(m, 'trim', inset(P, -.003), .008, .316, .010)                    # 右边平顶副楼：一排齿饰、几个小窗
    for p, q in edges(P)[:2]:
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / .0115); [quad(m, 'win', lerp(p, q, (i + .25) / n), lerp(p, q, (i + .75) / n), .288, .300) for i in range(n)]; [quad(m, 'win', lerp(p, q, t - .05), lerp(p, q, t + .05), .245, .262) for t in (.25, .55, .8)]
    P = [(.008, .520), (.084, .530), (.084, .605), (.008, .605)]; m.add('wall', [(*P[0], 0), (*P[1], 0), (*P[1], .195), (*P[0], .235)], [(0, 1, 2, 3)]); m.add('wall', [(*P[1], 0), (*P[2], 0), (*P[2], .195), (*P[1], .195)], [(0, 1, 2, 3)]); m.add('trim', [(*P[0], .235), (*P[1], .195), (*P[2], .195), (*P[3], .235)], [(0, 1, 2, 3)]); [quad(m, 'win', lerp(P[0], P[1], t), lerp(P[0], P[1], t + .09), z, z + .010) for t, z in ((.3, .16), (.62, .13), (.45, .11), (.8, .15))]
    P = [(.000, .455), (.106, .475), (.106, .56), (.000, .56)]; mass(m, P, 0, .118, 'cool', 'deck'); ring(m, 'trim', inset(P, -.002), .006, .116, .006)
    for i in range(9): c = lerp(P[0], P[1], (i + .5) / 9); m.box('cool', c[0], c[1] - .002, 0, .005, .006, .112, .19)
    m.beam('beige', (.000, .380, 0), (.100, .405, 0), .010, .022); m.beam('beige', (.000, .350, 0), (.092, .372, 0), .014, .010)
    # 玻璃高楼：一片玻璃夹在高低错开的白板里，中段一道白色设备层
    x, y = -.030, .820; P = rect(x, y, .066, .060); mass(m, P, 0, .60, 'glass', 'trim'); ring(m, 'trim', P, .006, .60, .006)
    for i in range(6):
        for j in range(19):
            if (i * 3 + j * 5 + i * j) % 4 < 2 and not 9 <= j <= 11: p, q = lerp(P[0], P[1], (i + .12) / 6), lerp(P[0], P[1], (i + .88) / 6); quad(m, 'glass2', p, q, .055 + j * .0285, .055 + j * .0285 + .022)
    m.box('trim', x, y - .001, .318, .070, .066, .060); quad(m, 'win', (x - .030, y - .034), (x + .030, y - .034), .362, .372, .0006); m.box('cool', x, y - .003, .312, .060, .066, .008)
    for ox, w, d, h, k in ((-.054, .034, .070, .545, 'wall'), (-.034, .008, .050, .575, 'cool'), (.045, .018, .066, .515, 'warm'), (.066, .018, .056, .480, 'wall')): P = rect(x + ox, y + .004, w, d); mass(m, P, 0, h, k, 'trim')
    for x, y, w, d, h, k in ((-.352, .735, .052, .058, .245, 'warm'), (-.262, .795, .062, .052, .330, 'cool'), (-.172, .835, .056, .060, .255, 'wall')): plate(m, x, y, w, d, h, k)
def plate(m, x, y, w, d, h, k):
    """左后方的白板楼：横线、顶上一圈小齿"""
    P = rect(x, y, w, d); mass(m, P, 0, h, k, 'deck'); louvre(m, P, .05, h - .035, 'trim', .0165); ring(m, 'trim', inset(P, -.003), .006, h - .004, .010)
    for p, q in edges(P)[:2]: n = max(3, int(math.hypot(q[0] - p[0], q[1] - p[1]) / .0105)); [quad(m, 'win', lerp(p, q, (i + .25) / n), lerp(p, q, (i + .75) / n), h - .028, h - .014) for i in range(n)]

# ---------- 广场 ----------
def arcade(m, C):
    """弯的拱廊：两面都是叠三层的鱼鳞拱。C 是中线上的点（等距）"""
    for i in range(len(C) - 1):
        for j, (w, s, d, z) in enumerate(((.0168, .015, .0125, 0), (.0168, .012, .0078, .0225), (.0168, .010, .0032, .0445))):
            a, b = C[i], C[i + 1]
            if j == 1:
                if i + 2 >= len(C): continue
                a, b = lerp(C[i], C[i + 1], .5), lerp(C[i + 1], C[i + 2], .5)
            x, y = lerp(a, b, .5); F = frame(x, y, math.atan2(b[1] - a[1], b[0] - a[0])); A = arch(w, s, 8); vault(m, 'warm' if j % 2 else 'wall', 'trim', F, A, -d, d, z)
            o = arch(w * .60, s * .95, 6); [m.add('hole', [F(u, v * (d + .0006), z + h) for u, h in o], [tuple(range(len(o)))[::-1] if v > 0 else tuple(range(len(o)))]) for v in (1, -1)]
def spline(P, sp):
    """过几个点的顺滑曲线，等距取点"""
    Q = []; n = len(P)
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for k in range(24): t = k / 24; Q.append(tuple(.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    Q.append(P[-1]); o = [Q[0]]; acc = 0
    for a, b in zip(Q, Q[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); acc += L
        if acc >= sp: o.append(b); acc = 0
    return o
def band(m, k, c, r0, r1, a0, a1, z, n=40):
    A = [rad(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; v = [(c[0] + q * math.cos(t), c[1] + q * math.sin(t), z) for t in A for q in (r0, r1)]; m.add(k, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)])
def square(m, r):
    H = [(0, 1), (-.5 * R3, .75), (-.5 * R3, .25), (0, 0), (.5 * R3, .25), (.5 * R3, .75)]; Q = inset(H, [.07, .062, .034, .034, .07, .07]); P = clip(clip(Q, (0, .5), (0, -1)), (.17, 0), (-1, 0)); m.prism('plaza', P, -.02, .003)
    for i in range(8): y = .07 + i * .055; q = clip(clip(P, (0, y), (0, 1)), (0, y + .0045), (0, -1)); len(q) > 2 and m.add('seam', [(*p, .0036) for p in q], [tuple(range(len(q)))])
    for i in range(9): x = -.36 + i * .06; q = clip(clip(P, (x, 0), (1, 0)), (x + .0045, 0), (-1, 0)); len(q) > 2 and m.add('seam', [(*p, .0036) for p in q], [tuple(range(len(q)))])
    c = (-.10, .62); band(m, 'water', c, .385, .428, 232, 303, .0044); band(m, 'trim', c, .428, .434, 232, 303, .005); band(m, 'water', c, .470, .486, 245, 292, .0044)
    arcade(m, spline([(-.376, .400), (-.372, .30), (-.335, .245), (-.270, .206), (-.195, .165), (-.120, .116)], .0335)); arcade(m, spline([(.108, .440), (.122, .35), (.112, .265), (.080, .185), (.036, .120)], .0335))
    x, y = -.322, .318                                                                            # 独立石柱：四级方台阶、方座、带凹槽的圆柱
    for i in range(4): s = .100 - i * .017; m.box('beige' if i % 2 else 'trim', x, y, i * .009, s, s, .009)
    z = .036; m.box('trim', x, y, z, .040, .040, .052); m.box('plate', x, y - .0203, z + .010, .026, .002, .030); m.box('trim', x, y, z + .052, .050, .050, .007); m.box('trim', x, y, z + .059, .040, .040, .006); turn(m, 'trim', x, y, [(.0175, z + .065), (.0175, z + .072), (.0148, z + .076), (.0125, .325), (.0125, .330), (.018, .342), (.018, .346)], 20, flute=.16); m.box('trim', x, y, .346, .038, .038, .009)
    for x, y in ((.078, .300), (.060, .215)): m.box('beige', x, y, 0, .024, .024, .006); m.box('trim', x, y, .006, .016, .016, .022); turn(m, 'trim', x, y, [(.0065, .028), (.0045, .046), (.0060, .054), (.003, .062)], 8)          # 右边两尊基座上的石像

# ---------- 圣像 ----------
def saint(m, r):
    x, y = SX, 0.; m.prism('plaza', poly(36, .182, 0, x, y), -.02, .004); band(m, 'seam', (x, y), .166, .171, 0, 360, .0046)
    for a, b, h in ((.150, .150, .020), (.143, .143, .026)): turn(m, 'trim', x, y, [(a, -.01), (b, h)], 32)
    band(m, 'pool', (x, y), .112, .138, 0, 360, .0268, 48); turn(m, 'trim', x, y, [(.116, 0), (.112, .042)], 28); m.prism('deck2', poly(28, .110, 0, x, y), .04, .0425)
    rr = lambda z: .046 + .062 * (1 - min(1, (z - .04) / .31)) ** 1.9
    turn(m, 'tower', x, y, [(rr(q), q) for q in (.04, .06, .09, .13, .18, .24, .30, .355)], 18)          # 上细下粗的塔身
    for s in range(3):                                                                            # 三道螺旋坡道，从左下往右上绕
        a0 = rad(150 + 120 * s); N = 40; T = [(a0 + rad(400) * i / N, .046 + .295 * i / N) for i in range(N + 1)]
        for (a, z), (b, w) in zip(T, T[1:]): e = lambda t, h, q: (x + (rr(h) + q) * math.cos(t), y + (rr(h) + q) * math.sin(t)); p = [(*e(a, z, -.012), z), (*e(a, z, .013), z), (*e(b, w, .013), w), (*e(b, w, -.012), w)]; m.add('saint', p + [(u, v, c + .013) for u, v, c in p], [(4, 5, 6, 7), (1, 2, 6, 5), (3, 2, 1, 0)])
    m.box('saint', x, y, .335, .104, .104, .040, 0, .94); m.box('cool', x, y, .37, .078, .078, .068); ring(m, 'saint', rect(x, y, .086, .086), .008, .434, .006)          # 方塔，蓝顶
    [quad(m, 'win', (x + s - .005, y - .039), (x + s + .005, y - .039), .392, .418) for s in (-.022, 0, .022)]; loft(m, 'cyan', rect(x, y, .088, .088), .440, rect(x, y, .054, .054), .474); m.box('saint', x, y, .47, .052, .052, .105, 0, .9)
    for i in range(20):                                                                           # 四周高低不一的细长白板
        t = rad(18 * i + r.uniform(-5, 5)); R = r.choice((.052, .060, .066, .088, .104, .116) if math.sin(t) > -.25 else (.066, .092, .104, .116)); h = {.052: r.uniform(.54, .66), .060: r.uniform(.46, .62), .066: r.uniform(.40, .54), .088: r.uniform(.22, .38), .104: r.uniform(.14, .28), .092: r.uniform(.18, .30), .116: r.uniform(.10, .20)}[R]; h = min(h, .36) if math.sin(t) < -.25 else h; m.box('saint', x + R * math.cos(t), y + R * math.sin(t), .042, .0078, .0110, h - .042, 0)
    F = frame(x + .088, y - .052, rad(20)); vault(m, 'saint', 'saint', F, [(-.004, 0), (-.012, .075), (-.004, .045), (.010, .018), (.034, .004), (.034, 0)], -.004, .012, .042)          # 塔脚右边那片翘起来的白帆
    Z = .555                                                                                      # 披袍的人像：袍子到肩、垂下来的宽袖、头
    turn(m, 'saint', x, y, [(.041, Z - .072), (.0375, Z - .045), (.033, Z), (.029, Z + .04), (.0255, Z + .08), (.0240, Z + .115), (.029, Z + .150), (.034, Z + .178), (.030, Z + .195), (.013, Z + .208), (.0085, Z + .214)], 18, 1, .82, .16)
    for s in (-1, 1): loft(m, 'saint', [(x + s * a, y + b) for a, b in ((.050, -.016), (.068, -.008), (.064, .008), (.044, .010))][::s], Z + .118, [(x + s * a, y + b) for a, b in ((.018, -.016), (.036, -.008), (.034, .010), (.014, .012))][::s], Z + .196)
    ball(m, 'saint', x, y - .002, Z + .228, .0140, .0175, 10); turn(m, 'saint', x, y + .005, [(.018, Z + .200), (.0165, Z + .225), (.013, Z + .240), (.004, Z + .249)], 10)
    H = poly(20, .0255, 0, x, y); [m.beam('halo', (*H[i], .832), (*H[(i + 1) % 20], .832), .0060, .0055) for i in range(20)]
    # 菱形的白板羽翼：都在一块往后仰的面上，既朝着观众又吃得到太阳
    be = rad(13); o = (x, y - .004, Z + .165); P3 = lambda a, b, c=0: (o[0] + a, o[1] + b * math.cos(be) - c * math.sin(be), o[2] + b * math.sin(be) + c * math.cos(be))
    def kite(cx, cy, ang, L, w, f=.62, c=0):
        """中心 (cx,cy)、朝向 ang、长 L、宽 w；f 是最宽处离身子多远"""
        u = (math.cos(ang), math.sin(ang)); q = [(-L / 2, 0), (-L / 2 + f * L, -w / 2), (L / 2, w * .10), (-L / 2 + f * L * .86, w / 2)]; q = [(cx + a * u[0] - b * u[1], cy + a * u[1] + b * u[0]) for a, b in q]
        q = q if area(q) > 0 else q[::-1]; m.add('saint', [P3(a, b, c + .003) for a, b in q] + [P3(a, b, c - .003) for a, b in q], [(0, 1, 2, 3), (7, 6, 5, 4)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)])
    rod = lambda a, b: m.beam('cool', P3(*a, -.006), P3(*b, -.006), .0042, .0042)
    for s in (-1, 1):
        M_ = lambda a: a if s > 0 else math.pi - a; k = 1 if s < 0 else .97
        kite(s * .105, -.040, M_(rad(-27)), .150 * k, .046, .66, .004); kite(s * .052, -.068, M_(rad(-62)), .078, .030, .6, -.004)          # 贴着身子的两片大的
        kite(s * .138, .010, M_(rad(4)), .082, .024); kite(s * .122, .062, M_(rad(36)), .086, .027, .55); kite(s * .084, .040, M_(rad(28)), .034, .017, .5); kite(s * .160, .036, M_(rad(18)), .030, .015, .5)
        rod((s * .02, .010), (s * .100, .008)); rod((s * .02, .016), (s * .088, .040)); rod((s * .03, .022), (s * .160, .036))

# ---------- 总装 ----------
def rows(r, Q, d, sides, cuts, gap=.016):
    """沿多边形 Q 的几条边排一圈街坊：深 d，cuts 是每条边切成几段的位置"""
    I = inset(Q, d); n = len(Q); o = []
    for i in sides:
        c = r.choice(cuts); p, q, s, u = Q[i], Q[(i + 1) % n], I[(i + 1) % n], I[i]
        for a, b in zip(c, c[1:]): o.append(inset([lerp(p, q, a), lerp(p, q, b), lerp(u, s, b), lerp(u, s, a)], [0, gap / 2, 0, gap / 2]))
    return o
def split(L, p, a, w):
    """一条直街把街坊切开"""
    n = (-math.sin(a), math.cos(a)); o = []
    for P in L:
        for s in (1, -1): q = clean(clip(P, p, (n[0] * s, n[1] * s), w / 2)); len(q) > 2 and area(q) > .0009 and o.append(q)
    return o
def town(m, r):
    g = random.Random(23)                                                                         # 街坊怎么分单独用一套随机数，改房子不会挪动街道
    hexa = lambda c: [(c[0] + .5 * math.cos(rad(90 + 60 * i)), c[1] + .5 * math.sin(rad(90 + 60 * i))) for i in range(6)]; W, S = .070, .036          # 离城墙、离大街多远
    C1, C2, C3 = ((0, .36, .70, 1), (0, .5, 1), (0, .30, .64, 1)), ((0, .55, 1), (0, .45, 1), (0, 1)), ((0, 1),); N = 0
    for c, sd, reg in ((CEN[1], [W, W, W, W, S, S], 'sw'), (CEN[2], [S, S, W, W, W, W], 'se')):
        Q = hexa(c); sd = [W, W, W, W, S, S] if reg == 'sw' else [S, W, W, W, W, S]; Q = inset(Q, sd); L = rows(g, Q, .086, range(6), C1); Q2 = inset(Q, .102); L += rows(g, Q2, .078, range(6), C2); Q3 = inset(Q2, .092); L += rows(g, Q3, .052, range(6), C3, .012); core = inset(Q3, .064)
        L = [q for P in L for q in (split([P], c, 0, .026) if (P[0][0] - c[0]) * (1 if reg == 'sw' else -1) > -.02 else [P])]
        for P in L:
            if min(math.hypot(x - SX, y) for x, y in P) < .192: x, y = cent(P); l = math.hypot(x - SX, y); P = clean(clip(P, (SX, 0), ((x - SX) / l, y / l), .194))
            if len(P) < 3 or area(P) < .0012: continue
            N += 1; place(m, r, P, reg)
        spot(m, r, core, *c, 'dome' if reg == 'sw' else 'school')
    n30 = (-math.sin(rad(30)), math.cos(rad(30))); Q = inset(hexa(CEN[0]), [W, W, S, S, W, W]); L = rows(g, Q, .082, (4, 5, 0), C1); rest = clip(clip(inset(Q, .097), (.150, 0), (1, 0)), (0, 0), n30, .1); L += carve(g, rest, lambda x, y: .012, .016)
    for P in L:
        P = clip(P, (0, 0), n30, .1) if cent(P)[0] > 0 else P; P = clip(P, (.150, 0), (1, 0)) if cent(P)[1] < .80 else clip(P, (0, .885), (0, 1))
        if len(P) > 2 and area(P) > .0012 and cent(P)[0] > -.12: place(m, r, clean(P), 'ne')
MARK = {(-.584, -.081): 'belfry', (-.488, -.116): 'ribbed2', (-.177, -.306): 'temple', (-.235, -.392): 'park', (.505, -.087): 'ribbed', (.322, -.442): 'dome2', (.753, -.129): 'slab', (.322, .468): 'dome3', (-.079, -.139): 'eem2', (.113, -.209): 'eem', (.362, -.374): 'park', (-.605, -.407): 'dome3'}
def place(m, r, P, reg):
    x, y = cent(P); kind = next((v for q, v in MARK.items() if math.hypot(q[0] - x, q[1] - y) < .012), None)
    if kind: spot(m, r, P, x, y, kind); return
    q = wave(x, y); h0 = .032 + .010 * q if reg == 'ne' else .044 + .030 * q; block(m, r, P, .004, h0, .95 if reg == 'ne' else .28 + .45 * wave(x, y, 5), .0265, .35, reg == 'ne')
def spot(m, r, P, x, y, kind):
    """街区里留出来的小广场，各放一件点睛的东西"""
    z = .004; m.prism('plaza' if kind != 'park' else 'grass', P, -.02, z); I = inset(P, .016)
    if kind == 'dome': dome(m, x, y, z, .042, .058)
    elif kind == 'dome2': dome(m, x, y, z, .034, .052)
    elif kind == 'dome3': dome(m, x, y, z, .026, .030)
    elif kind == 'temple': temple(m, x, y, z, .030)
    elif kind == 'belfry': belfry(m, x, y, z, .052, .150)
    elif kind == 'ribbed': ribbed(m, x, y, z, .150, .040, .140, rad(-30))
    elif kind == 'ribbed2': ribbed(m, x, y, z, .150, .040, .118, rad(30), 'warm')
    elif kind == 'school': school(m, r, x, y, z)
    elif kind == 'slab':
        for s in (0, 1): X, Y = x - .075 + s * .056, y - .060 + s * .020; v = [(X, Y, 0), (X + .040, Y, 0), (X + .040, Y + .022, 0), (X, Y + .022, 0)]; m.add('trim', v + [(a + .070, b + .060, .215 - s * .040) for a, b, _ in v], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    elif kind == 'eem': eem(m, x + .005, y, z, rad(-12), .100, .205, 3, .040, .040, .021)
    elif kind == 'eem2': eem(m, x, y, z, rad(-12), .076, .130, 3, .034, .030, .016)
    if kind in ('dome', 'dome2', 'temple', 'belfry', 'park', 'dome3'):
        for p, q in edges(I):
            L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / .030); [tree(m, r, *lerp(p, q, (i + .5) / n), z, r.uniform(.009, .0125)) for i in range(n) if kind == 'park' or r.random() < .55]
def school(m, r, x, y, z):
    """学校：一排高白柱的门廊，前面一条直路，两边各一排绿树"""
    P = rect(x, y + .040, .110, .036); mass(m, P, z, z + .052, 'wall', 'deck'); roof(m, r, P, z + .052, 'mans', 'wall', [1] * 4); m.box('trim', x, y + .012, z, .076, .030, .006); quad(m, 'hole', (x - .034, y + .0215), (x + .034, y + .0215), z + .006, z + .050); m.box('trim', x, y + .010, z + .052, .080, .026, .008)
    for i in range(7): m.prism('trim', poly(8, .0042, 0, x - .033 + i * .011, y + .002), z + .006, z + .052)
    m.box('trim', x, y + .035, z + .066, .018, .018, .020); m.box('street', x, y - .045, z, .022, .085, .0012)
    for s in (-1, 1): [tree(m, r, x + s * .024, y - .015 - i * .022, z, .0115) for i in range(4)]; m.box('grass', x + s * .030, y - .045, z, .030, .085, .001)
def build(m):
    r = random.Random(17); rampart(m, r)
    for a, b in (((0, 0), (0, -.47)), ((0, 0), (-.40, .231)), ((0, 0), (.40, .231))):              # 三条大街：中间一道浅色，两边行道树
        m.beam('pave', (*a, -.002), (*b, -.002), .012, .0035); L = math.hypot(b[0] - a[0], b[1] - a[1]); n = norm(a, b); k = int(L / .034)
        for i in range(k):
            for s in (-1, 1): c = lerp(a, b, (i + .5) / k); q = (c[0] + n[0] * s * .021, c[1] + n[1] * s * .021); math.hypot(q[0] - SX, q[1]) > .19 and math.hypot(*q) > .05 and tree(m, r, *q, 0, .0095)
    square(m, r); cathedral(m, r); drape(m, r); saint(m, r); town(m, r)
    gate(m, 0, -.503, 0, .080, .128, -.10); gate(m, -.425, .245, rad(210 + 90), .066, .118, 0, False); gate(m, .425, .245, rad(60), .066, .118, 0, False)
    needles(m, r)
def needles(m, r):
    """城里到处都是的白色尖针，和成排的细立板"""
    for x, y, h, w in ((-.10, -.18, .30, .013), (-.33, -.36, .22, .011), (-.52, .06, .24, .012), (-.76, -.12, .20, .011), (-.66, -.44, .19, .011), (-.27, -.52, .20, .011), (-.38, -.05, .26, .012), (-.57, -.30, .17, .010), (-.24, .02, .18, .010), (.12, -.38, .25, .012), (.24, -.27, .18, .010), (.40, -.55, .21, .011), (.54, -.44, .18, .010), (.70, -.42, .22, .011), (.52, .02, .22, .011), (.70, .00, .17, .010), (.36, -.22, .28, .013), (.355, .30, .16, .010), (.20, .84, .16, .010), (.10, .93, .20, .011), (-.30, -.20, .16, .010), (.62, -.12, .24, .012), (-.12, -.44, .16, .010), (.17, -.50, .17, .010)): spike(m, 'cool' if h < .2 else 'trim', x, y, 0, w, h)
    for x, y, a, n, h in ((-.73, -.19, 90, 6, .12), (-.30, -.135, 90, 5, .12), (.10, -.30, 90, 5, .12), (.60, -.12, 150, 6, .12), (-.46, -.58, 150, 5, .11), (.74, -.27, 90, 6, .12), (.25, .70, 150, 5, .09)): slats(m, x, y, 0, rad(a), n, h, r)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没列的材质', set(m.d) - set(MAT), '没用的', set(MAT) - set(m.d)); print('最高', max(p[2] for v, _ in m.d.values() for p in v), '最低', min(p[2] for v, _ in m.d.values() for p in v), '最远', max(math.hypot(p[0], p[1]) for v, _ in m.d.values() for p in v))
