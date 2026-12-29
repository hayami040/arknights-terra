"""安魂教堂（司提望区安魂教堂）：城外草地上孤零零一座一层高的旧石教堂，照 Avg_bg_26_g5_laterano_chapelout.png。
左边一长截平顶带栏杆、一排大圆拱洞，右边三分之一处一座方钟塔，塔右后方是两坡顶的正厅、横厅和一段矮的披屋；左前方一根方锥尖杆，套一个带放射刺的光环；南面是开白花的墓园。
半径 1 约 219 像素。官方图是斜着看的，两面墙都露，所以教堂往顺时针转了 TURN 度；改成 0 就是正面朝南。"""
from citykit import *
MAT = {'stone': ('#b3a48e', .85, 0), 'stone2': ('#c2b9a9', .85, 0), 'stone3': ('#9c8b75', .85, 0), 'soot': ('#837a6e', .9, 0), 'trim': ('#c9c0b0', .8, 0), 'reveal': ('#857868', .9, 0), 'dark': ('#4b4a48', .9, 0), 'ochre': ('#ab8a5e', .85, 0), 'rust': ('#a5745a', .85, 0), 'rust2': ('#b0937c', .85, 0),
       'tile': ('#625a51', .85, 0), 'tile2': ('#534d47', .85, 0), 'tile3': ('#6f665a', .85, 0), 'rtile': ('#7d5a47', .85, 0), 'deck': ('#6f6a61', .9, 0), 'deck2': ('#5f5b55', .9, 0), 'moss': ('#61634a', .9, 0), 'cap': ('#978d7d', .85, 0), 'cap2': ('#82796b', .85, 0), 'red': ('#8c3530', .8, 0),
       'spire': ('#beb6ab', .7, 0), 'spire2': ('#d3cdc3', .7, 0), 'halo': ('#ecd09c', .6, .6), 'grave': ('#b9b4a8', .8, 0), 'path': ('#b0a792', .9, 0), 'flower': ('#f1eee4', .8, 0),
       'tree': ('#5a6a35', .95, 0), 'tree2': ('#6d7b42', .95, 0), 'sage': ('#74805a', .95, 0), 'bush': ('#42552f', .95, 0), 'ivy': ('#38563c', .95, 0), 'trunk': ('#5f5443', .95, 0)}
TURN, AT = -16, (.10, .11)                                                                       # 教堂转几度、中心放哪
SPIRE = (-.40, -.20)                                                                            # 尖杆立在哪
BLOOM = 11000                                                                                    # 墓园白花的疏密：越大越密，0 就只剩碑脚下那几粒
GZ = ((.076, .013, -.022, -.027, -.046, -.052, -.061, -.069, -.082, -.078, -.072, -.083, -.082),
      (.030, -.024, -.036, -.054, -.058, -.053, -.054, -.064, -.074, -.080, -.082, -.089, -.092),
      (-.055, -.062, -.071, -.059, -.036, -.021, -.014, -.012, -.031, -.050, -.092, -.092, -.098),
      (-.073, -.081, -.051, -.021, -.012, -.007, -.014, -.011, -.008, -.030, -.065, -.087, -.084),
      (-.080, -.070, -.014, -.010, -.006, -.008, -.011, -.003, -.006, -.013, -.037, -.072, -.076),
      (-.059, -.053, -.017, -.010, -.011, -.011, -.013, -.012, .003, -.010, -.025, -.061, -.073),
      (-.074, -.047, -.011, -.007, -.006, -.010, -.003, .005, .002, -.002, -.006, -.048, -.070),
      (-.086, -.060, -.013, .003, .006, .002, .008, .011, .003, .001, -.003, -.044, -.069),
      (-.094, -.066, -.020, 0, .002, .004, .001, .004, .001, -.009, .001, -.036, -.056),
      (-.098, -.078, -.031, -.003, -.004, .001, -.001, -.001, 0, .002, .004, -.021, -.058),
      (-.082, -.071, -.048, -.022, -.002, -.001, -.005, 0, .008, .032, .029, -.001, -.066),
      (-.073, -.065, -.051, -.022, .006, .026, .027, .025, .011, .007, .002, -.031, -.060),
      (-.078, -.069, -.060, -.040, -.001, -.001, .025, .021, .013, -.001, -.019, -.039, -.061))
def gz(x, y):
    """脚下的草地比 z=0 高低多少：从 ground.npz 量下来的，两格之间取平均"""
    u, v = min(max((x + 1.2) / .2, 0), 11.999), min(max((y + 1.2) / .2, 0), 11.999); i, j = int(u), int(v); u -= i; v -= j; return (GZ[j][i] * (1 - u) + GZ[j][i + 1] * u) * (1 - v) + (GZ[j + 1][i] * (1 - u) + GZ[j + 1][i + 1] * u) * v

class Loc(M):
    """转过角度的小坐标系：u 沿正面往东，v 往里"""
    def __init__(s, m, x, y, a): s.m, s.x, s.y, s.c, s.s = m, x, y, math.cos(a), math.sin(a)
    def at(s, u, v): return s.x + u * s.c - v * s.s, s.y + u * s.s + v * s.c
    def add(s, k, v, f): s.m.add(k, [(*s.at(p[0], p[1]), p[2]) for p in v], f)

class Face:
    """一面墙：s 沿墙走、z 往上、o 往外。a=0 朝南，90 朝东，-90 朝西"""
    def __init__(f, m, x, y, a): f.m, f.x, f.y, f.c, f.s = m, x, y, math.cos(math.radians(a)), math.sin(math.radians(a))
    def p(f, s, z, o=0): return f.x + f.c * s + f.s * o, f.y + f.s * s - f.c * o, z
    def poly(f, k, P, o=0): f.m.add(k, [f.p(s, z, o) for s, z in P], [tuple(range(len(P)))])
    def quad(f, k, s0, s1, z0, z1, o=0): s1 - s0 > 1e-5 and f.poly(k, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], o)
    def block(f, k, s0, s1, z0, z1, o0, o1):
        P = [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]; f.m.add(k, [f.p(s, z, o1) for s, z in P] + [f.p(s, z, o0) for s, z in P], [(0, 1, 2, 3), (3, 2, 6, 7), (4, 5, 1, 0), (1, 5, 6, 2), (4, 0, 3, 7)])

_R = random.Random(7); _T = [[_R.random() for _ in range(64)] for _ in range(64)]
def vn(x, y):
    """平滑的随机起伏，0～1"""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: _T[b & 63][a & 63]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
fb = lambda x, y: .55 * vn(x, y) + .30 * vn(x * 2.1 + 9, y * 2.1 + 5) + .15 * vn(x * 4.3 + 3, y * 4.3 + 17)
def skin(m, P, s0, s1, z0, z1, pick, ds=.014, dz=.012, jit=.38):
    """把一块面切成三四个像素大的小片，角都错开一点，按 pick(s, z) 给每片挑颜色（None 就露出底下的墙）：旧石头的斑驳、水渍、屋瓦都靠它"""
    n, k = max(1, round((s1 - s0) / ds)), max(1, round((z1 - z0) / dz)); G = {}
    def at(i, j):
        a, b = _T[(j * 7 + 3) & 63][(i * 5 + j) & 63] - .5, _T[(i * 3 + 11) & 63][(j * 5 + i * 2) & 63] - .5; return P(s0 + (s1 - s0) * (i + (a * 2 * jit if 0 < i < n else 0)) / n, z0 + (z1 - z0) * (j + (b * 2 * jit if 0 < j < k else 0)) / k)
    for i in range(n):
        for j in range(k):
            q = pick(s0 + (s1 - s0) * (i + .5) / n, z0 + (z1 - z0) * (j + .5) / k)
            if q: G.setdefault(q, []).extend((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)))
    for q, V in G.items(): m.add(q, V, [(i, i + 1, i + 2, i + 3) for i in range(0, len(V), 4)])
def old(f, s0, s1, z0, z1, ops=(), rust=(), o=.0016, plain=True, seed=0., soot=1.):
    """旧墙：灰白、土黄、发黑一块块渗着，檐下往下淌黑水印，rust 是几处橙褐水渍 (s, z, 半径 s, 半径 z)。plain=False 只画水渍，用在大石块上面"""
    def pick(s, z):
        for c, w, lo, sp in ops:
            if abs(s - c) < w + .010 and lo - .01 < z < sp + math.sqrt(max((w + .012) ** 2 - (s - c) ** 2, 0)): return None
        n = fb(s * 17 + seed, z * 15 + seed * 1.7); q = max((math.exp(-((s - a) / b) ** 2 - ((z - c) / d) ** 2) for a, c, b, d in rust), default=0) * (.45 + 1.1 * n)
        if q > .60: return 'rust'
        if q > .46: return 'rust2'
        k = vn(s * 55 + seed, z * 5) * (.55 + .45 * (z - z0) / (z1 - z0)) * soot
        if k > .60: return 'soot'
        if not plain: return None
        return 'stone2' if n > .60 else 'stone3' if n < .40 else 'soot' if z < .045 and n < .52 else None
    skin(f.m, lambda s, z: f.p(s, z, o), s0, s1, z0, z1, pick)

def arc(c, w, z, n=10): return [(c - w * math.cos(math.pi * i / n), z + w * math.sin(math.pi * i / n)) for i in range(n + 1)]
def arcade(f, k, s0, s1, z0, z1, ops, deep=.05, ends=True):
    """一面开了圆拱洞的墙。ops：(中心, 半宽, 洞底, 起拱高)。墙后面要空出 deep 这么深；ends 是两头封不封"""
    s = s0
    for c, w, lo, sp in ops:
        A = arc(c, w, sp); O = [(c - w, lo)] + A + [(c + w, lo)]; f.quad(k, s, c - w, z0, z1); f.quad(k, c - w, c + w, z0, lo); s = c + w
        for (a, b), (d, e) in zip(A, A[1:]): f.poly(k, [(a, b), (d, e), (d, z1), (a, z1)])
        for (a, b), (d, e) in zip(O, O[1:] + O[:1]): f.m.add('reveal', [f.p(a, b), f.p(d, e), f.p(d, e, -deep), f.p(a, b, -deep)], [(0, 1, 2, 3)])
        f.poly('dark', O[::-1], -deep + .002)
    f.quad(k, s, s1, z0, z1); [f.block(k, a, b, z0, z1, -deep - .01, -.001) for a, b in ((s0, s0 + .012), (s1 - .012, s1)) if ends]
def hood(f, k, c, w, lo, sp, t=.018, o=.012, n=10):
    """拱洞外面一圈凸出来的线脚，连到地"""
    I, E = [(c - w, lo)] + arc(c, w, sp, n) + [(c + w, lo)], [(c - w - t, lo)] + arc(c, w + t, sp, n) + [(c + w + t, lo)]
    for (a, b), (d, e), (A, B), (D, G) in zip(I, I[1:], E, E[1:]): f.m.add(k, [f.p(a, b, o), f.p(d, e, o), f.p(D, G, o), f.p(A, B, o), f.p(D, G, -.002), f.p(A, B, -.002)], [(0, 1, 2, 3), (3, 2, 4, 5)])
def fan(f, r, c, w, sp, t=.045, o=.007, n=9):
    """拱上一圈放射的大石块"""
    for i in range(n):
        a, b = (math.pi * (i + j) / n for j in (.06, .94)); T = t * (1.25 if i == n // 2 else r.uniform(.85, 1.1)); f.poly(('stone2', 'stone', 'trim')[i % 3], [(c - R * math.cos(q), sp + R * math.sin(q)) for q, R in ((a, w), (a, w + T), (b, w + T), (b, w))], o)
def courses(f, r, s0, s1, z0, z1, h=.031, o=.006, ops=(), w=.06, gap=.006, rust=(), seed=0., clear=.020, above=.020):
    """一层一层的大石块，层与层之间留缝，到洞边就收住（clear 是洞两侧让开多少，above 是拱上面让开多少）；上面再淌水渍"""
    n = max(1, round((z1 - z0) / h)); h = (z1 - z0) / n
    for i in range(n):
        z = z0 + i * h; cut = [(c, q + clear if z + h < sp + .004 else math.sqrt(max((q + above) ** 2 - max(z - sp, 0) ** 2, 0))) for c, q, lo, sp in ops if z < sp + q + above]; E = [s0] + [v for c, q in cut for v in (c - q, c + q)] + [s1]
        for A, B in zip(E[::2], E[1::2]):
            s = A; first = True
            while B - s > .012:
                e = min(B, s + w * (r.uniform(.4, .7) if first and i % 2 else r.uniform(.8, 1.25))); first = False
                if B - e < w * .4: e = B
                q = fb((s + e) * 7 + seed, z * 14 + 3) + r.uniform(-.14, .14); f.block('stone2' if q > .56 else 'stone3' if q < .42 else 'stone', s, e - .004, z + gap / 2, z + h - gap / 2, 0, o * r.uniform(.7, 1.2)); s = e
    old(f, s0, s1, z0, z1, ops, rust, o * 1.35, False, seed + 4)
def rail(c, p, q, z, n, h=.044):
    """石栏杆：几个墩子，中间一根根小柱，上面压一条扶手"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); at = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); c.beam('trim', (*p, z + h - .012), (*q, z + h - .012), .024, .013); c.beam('stone', (*p, z), (*q, z), .022, .008)
    for i in range(n + 1): c.box('stone2', *at(i / n), z, .040, .034, h + .008, a); c.box('trim', *at(i / n), z + h + .008, .046, .040, .012, a, .45)
    for i in range(n):
        k = max(1, round((L / n - .04) / .029))
        for j in range(k): c.box('stone2', *at((i + (.02 + (L / n - .04) * (j + .5) / k) / (L / n)) / n), z + .006, .014, .014, h - .016, a)
def gable(c, x, y, z, w, d, rise, a, k, over=.018, wall='stone'):
    """两坡顶：屋脊顺着 w；两头的三角山墙一起做"""
    q = Loc(c, x, y, a); W, D = w / 2 + over, d / 2 + over; e = z - over * rise / (d / 2); t = .014; H = z + rise; q.add(k, [(-W, -D, e + t), (W, -D, e + t), (W, 0, H + t), (-W, 0, H + t), (W, D, e + t), (-W, D, e + t)], [(0, 1, 2, 3), (3, 2, 4, 5)])
    q.add('trim', [(-W, -D, e), (W, -D, e), (W, -D, e + t), (-W, -D, e + t), (W, D, e), (-W, D, e), (-W, D, e + t), (W, D, e + t), (W, 0, H), (W, 0, H + t), (-W, 0, H), (-W, 0, H + t)], [(0, 1, 2, 3), (4, 5, 6, 7), (1, 8, 9, 2), (8, 4, 7, 9), (10, 0, 3, 11), (5, 10, 11, 6)])
    q.add(wall, [(-w / 2, -d / 2, z - .002), (-w / 2, d / 2, z - .002), (-w / 2, 0, H), (w / 2, -d / 2, z - .002), (w / 2, d / 2, z - .002), (w / 2, 0, H)], [(1, 0, 2), (3, 4, 5)]); q.box('tile2', 0, 0, H + t - .006, 2 * W, .016, .012); return q
def tiles(P, m, s0, s1, seed=0., rust=.70, base='tile'):
    """瓦：顺坡一行行，深浅跟着起伏走，几处发锈。P(s, t)：t 从檐口 0 到屋脊 1"""
    def pick(s, t): n = fb(s * 11 + seed, t * 3 + seed); return 'rtile' if n > rust + (.04 if int(s * 60) % 3 else -.02) else 'moss' if n < .24 else ({'tile': 'tile3', 'tile3': 'cap2'}[base] if n > .52 else {'tile': 'tile2', 'tile3': 'tile'}[base]) if (int(t * 7) % 2 == 0) == (n > .42) else None
    skin(m, P, s0, s1, 0, 1, pick, .018, 1 / 7, .16)
def slopes(q, w, d, z, rise, seed, over=.018, rust=.70, base='tile'):
    """给 gable 做好的两坡顶铺瓦"""
    W, D = w / 2 + over, d / 2 + over; e = z - over * rise / (d / 2) + .0155; H = z + rise + .0155
    for g in (-1, 1): tiles(lambda s, t: (s, g * D * (1 - t), e + (H - e) * t), q, -W, W, seed + g * 3, rust, base)
def blob(m, r, k, x, y, z, R, h=1., n=8, rough=.16):
    """一团叶子：压扁的、鼓鼓囊囊的球"""
    V = [(x, y, z - R * h)]; g = 4
    for j in range(1, g):
        t = math.pi * j / g; o = r.uniform(0, 1)
        for i in range(n): a = 2 * math.pi * (i + o) / n; q = R * r.uniform(1 - rough, 1 + rough); V.append((x + q * math.sin(t) * math.cos(a), y + q * math.sin(t) * math.sin(a), z - q * h * math.cos(t)))
    V.append((x, y, z + R * h)); e = len(V) - 1; m.add(k, V, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for j in range(g - 2) for i in range(n)] + [(1 + (g - 2) * n + i, 1 + (g - 2) * n + (i + 1) % n, e) for i in range(n)])
def tree(m, r, x, y, R, H, ks=('tree', 'tree', 'tree2')):
    """圆头大树：树干加十来团叶子，上面的小、下面的大"""
    g = gz(x, y); m.prism('trunk', poly(6, R * .13, 0, x, y), -.3, g + H * .5, .7)
    for i in range(22): t = i / 21; a = i * 2.4 + r.uniform(-.4, .4); q = R * (.68 * (1 - t) ** .5 + .04); blob(m, r, r.choice(ks), x + q * math.cos(a), y + q * math.sin(a), g + H * (.32 + .56 * t), R * r.uniform(.30, .46) * (1 - .2 * t), .85, 9, .2)
def bush(m, r, x, y, R, k='bush', n=3, h=.8):
    for i in range(n): a = r.uniform(0, 6.28); q = R * .55 * (i > 0); b = R * r.uniform(.55, .95) * (1 if i else 1.1); X, Y = x + q * math.cos(a) * 1.4, y + q * math.sin(a) * .8; blob(m, r, k, X, Y, gz(X, Y) + b * h * .45, b, h, 7)

def halo(m, x, y, z, R, t, n, k, L=.055):
    """平套着的光环：圆环加一圈放射的短刺"""
    N, S = 48, 6; V = []
    for i in range(N):
        a = 2 * math.pi * i / N; V += [(x + (R + t / 2 * math.cos(b)) * math.cos(a), y + (R + t / 2 * math.cos(b)) * math.sin(a), z + t / 2 * math.sin(b)) for b in (2 * math.pi * j / S for j in range(S))]
    m.add(k, V, [(i * S + j, ((i + 1) % N) * S + j, ((i + 1) % N) * S + (j + 1) % S, i * S + (j + 1) % S) for i in range(N) for j in range(S)])
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n; c, s = math.cos(a), math.sin(a); l = R + L * (1.4 if i % 2 else .8); b = t * .36; g = R + t * .3
        m.add(k, [(x + g * c + b * s, y + g * s - b * c, z), (x + g * c - b * s, y + g * s + b * c, z), (x + l * c, y + l * s, z), (x + g * c, y + g * s, z + b), (x + g * c, y + g * s, z - b)], [(0, 2, 3), (2, 1, 3), (2, 0, 4), (1, 2, 4)])
def needle(m, x, y, z, w, h, a, t):
    """方锥朝西南的那一面颜色浅一档，两面才分得开"""
    b = a - math.pi / 2; n, e = (math.sin(b), -math.cos(b)), (math.cos(b), math.sin(b)); m.add('spire2', [(x + n[0] * (w * q / 2 + .001) + e[0] * w * q * s, y + n[1] * (w * q / 2 + .001) + e[1] * w * q * s, z + h * f) for f, q in ((0, 1), (1, t)) for s in (-.5, .5)], [(0, 1, 3, 2)])
def spire(m):
    x, y = SPIRE; a = math.radians(28); g = gz(x, y); m.box('stone2', x, y, -.3, .112, .112, .3 + g + .012, a); m.box('spire', x, y, g + .012, .088, .088, 1.038 - g, a, .24); needle(m, x, y, g + .012, .088, 1.038 - g, a, .24); halo(m, x, y, .86, .20, .021, 16, 'halo')
    x, y = .99, .47; g = gz(x, y); m.box('spire', x, y, -.3, .034, .034, .65 + g, a, .45); halo(m, x, y, g + .285, .062, .013, 0, 'halo')

def church(m):
    r = random.Random(26); c = Loc(m, *AT, math.radians(TURN)); D = .05
    # ---- 左边一长截：平顶、栏杆、一排圆拱洞
    x0, x1, y0, y1, h = -.64, .07, -.20, .17, .205; f = Face(c, 0, y0, 0); ops = [(-.522, .042, .018, .112), (-.342, .040, .018, .110), (-.155, .040, .018, .110), (-.018, .038, .018, .110)]
    c.box('stone', (x0 + x1) / 2, (y0 + D + y1) / 2, -.3, x1 - x0, y1 - y0 - D, .3 + h); arcade(f, 'stone', x0, x1, -.3, h, ops, D); ru = [(-.01, .20, .06, .04), (-.24, .195, .07, .022), (x0 + .04, .19, .04, .03), (-.42, .10, .025, .04)]
    old(f, x0, x1, .016, .166, ops, ru, seed=1); [hood(f, 'trim', *q, .016, .012) for q in ops]
    courses(f, r, x0, -.584, .02, .165, ops=ops, rust=ru); courses(f, r, -.464, -.400, .02, .165, ops=ops, rust=ru)
    f.block('trim', -.272, -.222, .026, .156, 0, .007); f.block('ochre', -.264, -.230, .036, .146, .006, .009)                                                   # 两扇窗之间那块土黄的壁板
    for s in (-.284, -.212, -.096): c.prism('stone2', poly(8, .014, 0, s, y0 - .012), -.3, .160); f.block('trim', s - .019, s + .019, .150, .164, 0, .028)          # 窗边的壁柱
    f.block('trim', x0 - .010, x1, .165, .179, -.01, .014); f.block('stone', x0 - .006, x1, .179, h, -.01, .004); old(f, x0, x1, .180, h, (), ru, .006, seed=3, soot=1.25)
    w = Face(c, x0, 0, -90); courses(w, r, -y1, -y0, .02, .165, w=.07); w.block('trim', -y1 - .01, -y0 + .010, .165, .179, -.01, .014)
    c.box('stone2', (x0 + x1) / 2, (y0 + y1) / 2, h, x1 - x0 + .054, y1 - y0 + .054, .017); z = h + .017                                                         # 檐口：伸出来的一条，吃得到太阳
    X = x0 + .06; c.add('tile', [(x0 - .02, y0 - .015, z), (x0 + .055, y0 + .055, z + .038), (x0 + .055, y1 - .055, z + .038), (x0 - .02, y1 + .015, z)], [(1, 0, 3, 2)]); c.add('stone3', [(x0 - .02, y0 - .015, z), (x0 + .055, y0 + .055, z + .038), (x0 + .055, y0 + .055, z)], [(0, 2, 1)])          # 最左头一截斜的瓦檐，栏杆退在它后面
    tiles(lambda s, t: (x0 - .02 + .075 * t, s * (1 - .16 * t) + (y0 + y1) / 2, z + .038 * t + .0015), c, -.19, .19, 2.)
    c.box('deck', (X + x1) / 2, (y0 + y1) / 2, z, x1 - X, y1 - y0, .004); damp = lambda s, v: (lambda n: 'moss' if n < .30 else 'deck2' if n < .44 else 'cap2' if n > .66 else 'deck2' if min(v - y0, y1 - v) < .035 and n < .55 else None)(fb(s * 9 + 2, v * 12 + 6)); skin(c, lambda s, v: (s, v, z + .0047), X, x1, y0, y1, damp, .020, .018)          # 平顶上积水、长苔的旧痕
    c.box('stone3', -.26, .0, z, .48, .15, .026); c.box('stone2', -.26, .0, z + .022, .50, .168, .006); c.box('deck', -.26, .0, z + .028, .455, .122, .002); skin(c, lambda s, v: (s, v, z + .0308), -.48, -.04, -.056, .056, damp, .020, .018)          # 平顶中间高一级的台
    for u in (-.42, -.28, -.10): c.box('stone', u, .10, z, .038, .034, .062); c.box('dark', u, .10, z + .062, .022, .018, .003)                                  # 几个小烟囱
    rail(c, (X, y0 - .004), (x1 - .01, y0 - .004), z, 4); rail(c, (X, y1), (x1, y1), z, 4); rail(c, (X, y0 + .02), (X, y1 - .02), z, 2)
    # ---- 钟塔：底下一层大石块，一个大圆拱门
    a, b, F, B, H = .065, .345, y0 - .035, y0 + .225, .240; C = (a + b) / 2; f = Face(c, 0, F, 0); dr = (C, .058, .014, .114); ru = [(b - .015, .19, .045, .07), (b - .03, .10, .035, .05), (a + .02, .215, .05, .022), (C + .07, .232, .06, .016)]
    c.box('stone', C, (F + D + B) / 2, -.3, b - a, B - F - D, .3 + H); arcade(f, 'stone', a, b, -.3, H, [dr], D); courses(f, r, a, b, .018, .226, .034, .007, [dr], .07, .007, ru, 7, .004, .044)
    fan(f, r, *dr[:2], dr[3], .038, .009); f.quad('red', C - .05, C - .010, .022, .044, -D + .006); f.quad('red', -.050, -.020, .022, .042, -D + .02)
    for q, l in ((Face(c, b, 0, 90), (F, B)), (Face(c, a, 0, -90), (-F - .036, -F))): courses(q, r, *l, .02, .222, .034, rust=[(F + .05, .17, .07, .09)])
    c.box('stone2', C, (F + B) / 2, H, b - a + .050, B - F + .050, .018); c.box('stone', C, (F + B) / 2, H + .018, b - a - .015, B - F - .015, .012); z = H + .030
    s0, s1, t0, t1 = C - .102, C + .102, F + .024, F + .220; Z = .472; f = Face(c, 0, t0, 0); wi = (C, .027, z + .036, z + .148); e = .03; c.box('stone', C, (t0 + e + t1) / 2, z, s1 - s0, t1 - t0 - e, Z - z); arcade(f, 'stone', s0, s1, z, Z, [wi], e); ru = [(s1 - .008, Z - .06, .032, .10), (s1 - .02, z + .035, .050, .04), (s0 + .02, z + .025, .035, .030), (s1 - .05, Z, .07, .018)]
    old(f, s0, s1, z, Z, [wi], ru, seed=11); hood(f, 'trim', *wi, .015, .012); f.block('trim', C - .042, C + .042, z + .022, z + .036, 0, .016); f.block('soot', C - .005, C + .005, z + .036, z + .150, -e, -e + .008)
    for q, l in ((Face(c, s1, 0, 90), (t0, t1)), (Face(c, s0, 0, -90), (-t1, -t0))): old(q, *l, z, Z, (), [(t0 + .03, Z - .06, .06, .10)], seed=13)
    c.box('stone2', C, (t0 + t1) / 2, Z, s1 - s0 + .026, t1 - t0 + .026, .013); u, v, g, k = C, (t0 + t1) / 2, (s1 - s0) / 2 + .010, (t1 - t0) / 2 + .010; q = .066; Z += .013; top = Z + .048          # 塔顶：和墙一样的石头，四面斜上去，顶上一小段平脊
    c.add('cap', [(u - g, v - k, Z), (u + g, v - k, Z), (u + g, v + k, Z), (u - g, v + k, Z), (u - q, v, top), (u + q, v, top)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
    for y in (-1, 1): skin(c, lambda s, t: (u + s * (g + (q - g) * t), v + y * k * (1 - t), Z + .0015 + (top - Z) * t), -1, 1, 0, 1, lambda s, t: (lambda n: 'rtile' if n > .60 and s > 0 else 'cap2' if n < .46 else None)(fb(s * 2 + 5, t * 2 + y)), .13, .25, .3)
    # ---- 右后方：正厅（屋脊朝后）、横厅（山墙朝东）、最右一段矮的披屋
    n0, n1, m0, m1, E, U = .325, .545, F + .110, .37, .225, .100; f = Face(c, 0, m0, 0); wn = (.450, .036, .030, .120); ru = [(n1 - .02, .20, .05, .07), (.36, .20, .04, .05)]; c.box('stone', (n0 + n1) / 2, (m0 + D + m1) / 2, -.3, n1 - n0, m1 - m0 - D, .3 + E); arcade(f, 'stone', n0, n1, -.3, E, [wn], D); old(f, n0, n1, .016, E, [wn], ru, seed=17); hood(f, 'trim', *wn, .016, .013); courses(f, r, .505, n1, .02, .20, .034, ops=[wn], rust=ru); f.block('trim', n0, n1 + .012, .202, .218, -.01, .016)
    ro = gable(c, (n0 + n1) / 2, (m0 + m1) / 2, E, m1 - m0, n1 - n0, U, math.pi / 2, 'tile'); slopes(ro, m1 - m0, n1 - n0, E, U, 5., rust=.66); courses(Face(c, n1, 0, 90), r, m0, m1, .02, .205, .034)
    k0, k1, T, E2 = .04, .22, .615, .250; f = Face(c, T, 0, 90); wt = ((k0 + k1) / 2, .030, .035, .150); c.box('stone', (.43 + T - .04) / 2, (k0 + k1) / 2, -.3, T - .04 - .43, k1 - k0, .3 + E2); arcade(f, 'stone', k0, k1, -.3, E2, [wt], .04); old(f, k0, k1, .016, E2, [wt], [(k0 + .02, .2, .05, .08), (k1 - .02, .22, .04, .05)], seed=19); hood(f, 'trim', *wt, .018, .014)
    q = Face(c, 0, k0, 0); q.quad('stone', n1, T, -.3, E2); old(q, n1, T, .016, E2, (), [(T - .01, .19, .04, .07)], seed=23); Face(c, 0, k1, 180).quad('stone', -T, -n1, -.3, E2)
    ro = gable(c, (.435 + T) / 2, (k0 + k1) / 2, E2, T - .435, k1 - k0, .060, 0, 'tile3'); slopes(ro, T - .435, k1 - k0, E2, .060, 9., rust=.62, base='tile3')
    p0, p1, q0, q1, A = n1 - .02, .700, .15, .37, .165; f = Face(c, p1, 0, 90); wa = [(.21, .024, .045, .105), (.31, .024, .045, .105)]; c.box('stone', (p0 + p1 - .04) / 2, (q0 + .04 + q1) / 2, -.3, p1 - .04 - p0, q1 - q0 - .04, .3 + A); arcade(f, 'stone', q0, q1, -.3, A, wa, .04, False); old(f, q0, q1, .016, A, wa, [(q0 + .03, .14, .05, .04)], seed=29); [hood(f, 'trim', *q, .014, .012) for q in wa]
    f = Face(c, 0, q0, 0); wa = [((T + p1) / 2 + .002, .021, .045, .100)]; arcade(f, 'stone', p0, p1, -.3, A, wa, .04, False); old(f, T, p1, .016, A, wa, [(p1 - .012, .14, .03, .05)], seed=31); hood(f, 'trim', *wa[0], .012, .010); c.box('stone2', (p0 + p1) / 2, (q0 + q1) / 2, A, p1 - p0 + .046, q1 - q0 + .046, .014); A += .014; J = .075
    c.add('tile', [(p0, q0 - .02, A), (p1 + .02, q0 - .02, A), (p1 + .02, q1 + .02, A), (p0, q1 + .02, A), (p0, q0 + .08, A + J), (p0 + .07, q0 + .08, A + J), (p0 + .07, q1 - .08, A + J), (p0, q1 - .08, A + J)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7)])
    tiles(lambda s, t: (p1 + .02 - (p1 + .02 - p0 - .07) * t, (q0 + q1) / 2 + s * (1 - .77 * t), A + J * t + .0015), c, -.13, .13, 3., .66); tiles(lambda s, t: (p0 + s * (1 - t) + min(s, .07) * t, q0 - .02 + .10 * t, A + J * t + .0015), c, .09, p1 + .02 - p0, 7., .66)
    # ---- 墙脚一圈石座
    for u0, u1, v0, v1 in ((x0, x1, y0, y1), (a, b, F, B), (n0, n1, m0, m1), (T - .1, T, k0, k1), (p0, p1, q0, q1)): c.box('soot', (u0 + u1) / 2, (v0 + v1) / 2, -.3, u1 - u0 + .036, v1 - v0 + .036, .3 + .016)
    return c

def yard(m, c):
    """墓园、短石路、灌木、树、白花"""
    r = random.Random(41)
    for i, (u, w) in enumerate(((.205, .11), (.209, .10), (.202, .105), (.210, .095))): v = -.275 - i * .046; x, y = c.at(u, v); m.box('path', x, y, -.3, w, .036, .3 + max(gz(x, y), 0) + .010 - i * .002, math.radians(TURN))
    for j, v in enumerate((-.44, -.55, -.66, -.77)):
        for i in range(10):
            u = -.27 + i * .098
            if i == 5 and j < 2 or r.random() < .16 or i > 8 and j > 1: continue
            x, y = c.at(u, v); g = gz(x, y); h = r.uniform(.046, .058); w = r.uniform(.034, .042); q = Loc(m, x, y, math.radians(TURN)); P = [(-w / 2, -.3)] + ([(-w / 2, g + h), (w / 2, g + h)] if r.random() < .5 else [(-w / 2, g + h * .72), (-w * .28, g + h), (w * .28, g + h), (w / 2, g + h * .72)]) + [(w / 2, -.3)]; n = len(P)
            q.add('grave', [(s, -.008, z) for s, z in P] + [(s, .008, z) for s, z in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)])
            for _ in range(r.choice((0, 4, 7, 9))): s, t = c.at(u + r.gauss(0, .022), v - .026 - abs(r.gauss(0, .010))); dot(m, r, s, t)
    for u, v, R, k, n, h in ((-.67, -.23, .060, 'bush', 4, .8), (-.57, -.25, .040, 'bush', 3, .8), (-.43, -.24, .034, 'tree', 3, .8), (-.25, -.235, .034, 'bush', 3, .7), (-.06, -.245, .030, 'tree', 2, .7), (.285, -.275, .058, 'ivy', 4, 1.1), (.335, -.265, .048, 'bush', 3, 1.3), (.40, -.17, .036, 'tree', 3, .8), (.58, -.10, .040, 'bush', 3, .8), (.66, .09, .044, 'bush', 4, .8), (.755, .18, .040, 'tree', 3, .7), (.755, .34, .05, 'bush', 3, .8), (-.70, .05, .05, 'bush', 3, .8), (-.69, .17, .045, 'tree', 3, .8)): bush(m, r, *c.at(u, v), R, k, n, h)
    x, y = SPIRE; bush(m, r, x - .10, y + .02, .030, 'bush', 3, .7); bush(m, r, x + .085, y - .02, .024, 'tree', 2, .7)
    for x, y, R, H in ((-.64, .60, .135, .30), (-.84, .52, .105, .23), (-.40, .68, .080, .18)): tree(m, r, x, y, R, H, ('tree', 'tree', 'tree2', 'sage'))
    for x, y, R, H in ((.62, .66, .085, .17), (.80, .62, .070, .14), (.90, .56, .050, .10)): tree(m, r, x, y, R, H, ('tree', 'bush', 'tree'))
    for x, y, R in ((-.95, .16, .040), (-.88, .10, .028), (-1.02, .34, .034), (.98, -.05, .034), (.92, .02, .026), (.10, .74, .05), (.24, .78, .04)): bush(m, r, x, y, R, 'bush', 3)
    keep = lambda x, y: math.exp(-((x - .20) / .72) ** 4 - ((y + .54) / .38) ** 4); X, Y = SPIRE          # 白花只管墓园里的，往外渐渐没了；野地里的由上色那步点
    for _ in range(BLOOM):
        x, y = r.uniform(-1.15, 1.12), r.uniform(-1.05, .40); u, v = (x - c.x) * c.c + (y - c.y) * c.s, (y - c.y) * c.c - (x - c.x) * c.s
        if v > -.27 and -.72 < u < .80 or abs(u - .207) < .075 and v > -.48 or math.hypot(x - X, y - Y) < .10: continue          # 不长在屋里、路上、尖杆底下
        q = .5 * vn(x * 7 + 30, y * 19 + 12) + .5 * vn(x * 15 + 3, y * 31 + 40)
        if q * keep(x, y) > .475 + .15 * r.random(): dot(m, r, x, y)
def dot(m, r, x, y):
    """一粒白花"""
    g = gz(x, y); s = r.uniform(.0055, .0105); m.prism('flower', poly(5, s, r.uniform(0, 6), x, y), g - .04, g + r.uniform(.004, .013), .7)

def build(m): c = church(m); spire(m); yard(m, c)
