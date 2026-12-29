"""塔拉王城遗址：草坡顶上一根孤零零的断顶方塔，脚下是一座堡剩下的厚断墙。照官方图 Avg_bg_34_g7_galekingruins.png 搭，坡下散墙的样子参考 Avg_bg_59_g5_remains_outside.png。
官方图是阴天里单独一块光从左前方照过来；地图上的太阳在背后，所以朝西的墙面用浅一档的石色，朝南的用中间色，墙头最浅，靠这个把体块分开。"""
from citykit import *
MAT = {'top': ('#c9c0ac', .8, 0), 'west': ('#bdb49e', .85, 0), 'west2': ('#aca58f', .85, 0), 'south': ('#a19d88', .85, 0), 'south2': ('#8f8c78', .9, 0), 'east': ('#767461', .9, 0), 'inner': ('#5d5d4a', .95, 0), 'hole': ('#23261f', .95, 0),
       'grass': ('#676a38', .95, 0), 'grass2': ('#5f6636', .95, 0), 'grass3': ('#726f3d', .95, 0), 'dry': ('#827d50', .95, 0), 'dark': ('#4f5832', .95, 0), 'ivy': ('#4a5630', .95, 0), 'earth': ('#7c7660', .95, 0)}
_h = random.Random(5); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 1) * .3 + vn(x * 4.3, y * 4.3, s + 2) * .15
def sm(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def dseg(x, y, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy + 1e-9))); return math.hypot(x - a[0] - dx * t, y - a[1] - dy * t)

TW, TA = (-.115, .205), math.radians(7)                                                          # 方塔的位置、转角
# 断墙：起点、终点、厚、起点高、终点高、豁口深浅、窗（墙头高度从坡面算起）
WALLS = [((-.40, .36), (-.02, .36), .060, .30, .26, .10, 0), ((-.43, .02), (-.41, .36), .066, .40, .30, .12, 2), ((-.43, .01), (-.24, -.03), .066, .42, .34, .06, 1), ((-.24, -.03), (-.03, -.01), .060, .27, .34, .08, 3), ((-.01, -.01), (.02, .33), .058, .33, .22, .10, 1),
         ((-.24, -.05), (-.22, -.25), .056, .26, .17, .06, 1), ((-.22, -.25), (.16, -.21), .056, .20, .15, .06, 5), ((.17, -.21), (.19, .02), .054, .15, .22, .07, 1), ((.02, .06), (.20, .05), .050, .20, .16, .06, 1),
         ((.05, .33), (.33, .27), .050, .15, .10, .07, 0), ((.22, -.12), (.42, -.04), .050, .12, .18, .06, 1), ((.47, .20), (.40, .32), .048, .17, .07, .05, 0),
         ((-.55, -.15), (-.43, -.02), .052, .10, .24, .06, 0), ((-.56, -.17), (-.34, -.31), .050, .12, .09, .05, 0), ((-.30, -.33), (-.02, -.36), .046, .09, .05, .04, 0)]
RT = (.415, .115, .082)                                                                          # 东边断的小圆塔
FALL = [((.49, -.11), (.655, -.065), .075, .10, .085, .02, 2), ((.20, -.50), (.42, -.44), .050, .07, .05, .03, 0), ((-.74, -.30), (-.62, -.40), .055, .12, .05, .05, 0), ((-.14, -.62), (-.02, -.60), .045, .06, .035, .02, 0), ((-.70, .28), (-.62, .42), .05, .10, .05, .04, 0)]

FILL = [([(-.41, .03), (-.03, .01), (.0, .33), (-.39, .34)], .20), ([(-.21, -.05), (.17, -.03), (.15, -.20), (-.20, -.23)], .045), ([(.03, .07), (.20, .06), (.32, .26), (.05, .31)], .06)]          # 屋里积的土：西边那间几乎填满，长成一块草台
TALUS = [(-.30, -.10, .10, .085), (.08, -.27, .10, .055), (-.49, .14, .09, .075), (.25, .04, .10, .07), (.40, .22, .10, .06), (-.20, -.30, .09, .05), (-.16, .42, .12, .07), (.02, -.02, .06, .05)]          # 墙塌下来堆成的坡：x, y, 半径, 高
def ground(x, y):
    """草坡：中间高 .18 左右，边上缓缓收到地面以下"""
    a = math.atan2(y, x); r = math.hypot(x, y * 1.06 - .02); R = .82 + .28 * (fb(math.cos(a) * 1.7 + 3, math.sin(a) * 1.7 + 3, 7) - .5) * 2 - .13 * max(0, math.cos(a)) ** 3; t = r / R; z = .185 * (1 - sm((t - .06) / .96)) - .055 * sm((t - .78) / .34) - max(0, t - 1.10) * .8 - .035 * sm((x - .42) / .3) - max(0, x - .76) * 1.4
    z += .030 * sm(1.25 - math.hypot((x + .10) / .36, (y - .08) / .32)) + .024 * (fb(x * 4, y * 4, 1) - .5) * min(1, r * 3) + .008 * (fb(x * 11, y * 11, 4) - .5); return z
def surf(x, y):
    """草坡加上塌下来的土石和屋里的积土"""
    z = ground(x, y) + sum(h * math.exp(-((x - u) ** 2 + (y - v) ** 2) / (q * q)) * (.7 + .6 * fb(x * 9, y * 9, 51)) for u, v, q, h in TALUS)
    for P, h in FILL:
        if inside((x, y), P): z = max(z, ground(x, y) + h * (.8 + .45 * fb(x * 7, y * 7, 52)))
    return z

def face(m, k, *v): m.add(k, list(v), [tuple(range(len(v)))])
def tone(nx, ny, q):
    """石色按墙面朝向分：西浅、南中、东和北暗"""
    a = math.degrees(math.atan2(nx, ny)) % 360; return ('west' if q > .4 else 'west2') if 225 <= a < 330 else ('south' if q > .42 else 'south2') if 125 <= a < 225 else 'east'

def slope4(m, k, P, H, z0, side=None):
    """四边形柱子，四个顶角各有高度"""
    n = len(P); [face(m, side or k, (*P[i], z0[i]), (*P[(i + 1) % n], z0[(i + 1) % n]), (*P[(i + 1) % n], H[(i + 1) % n]), (*P[i], H[i])) for i in range(n)]; face(m, k, *[(*q, h) for q, h in zip(P, H)])

def broken(m, r, p, q, t, h0, h1, cut, win, sink=.10, seed=0, cap=.5):
    """一段断墙：墙头大体连着，斜着高低，隔一段塌一个口；石头一层层换色；草成片盖在墙头，不是一格一格"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(2, round(L / .027)); dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = dy, -dx; pt = lambda s, o: (p[0] + dx * s + nx * o, p[1] + dy * s + ny * o); S = []; off = cut * r.random() * .5; last = None
    for i in range(n):
        br = r.random() < .16
        if br: off = cut * r.uniform(0, 1.15)
        hl = (h0 + (h1 - h0) * i / n - off) if br or last is None else last; off = min(cut * 1.15, max(0, off + cut * r.uniform(-.34, .36))); last = max(.028, h0 + (h1 - h0) * (i + 1) / n - off); S.append((max(.028, hl), last))
    g = [ground(*pt(L * i / n, 0)) for i in range(n + 1)]; Z = [(g[i] + S[i][0], g[i + 1] + S[i][1]) for i in range(n)]; on = r.random() < cap; gk = 'grass'
    for i in range(n):
        a, b = L * i / n, L * (i + 1) / n; c = pt((a + b) / 2, 0); za, zb = Z[i]; w = t / 2 * (1 + .10 * (fb(c[0] * 21, c[1] * 21, 8) - .5)); A, B, C, D = pt(a, w), pt(b, w), pt(b, -w), pt(a, -w); z = min(g[i], g[i + 1]) - sink; k = 0; tz = max(za, zb)
        while z < tz - .001:                                                                      # 每层石头 .05 左右，隔层错开
            z1 = min(g[i], g[i + 1]) + .03 if k == 0 else z + .050; z1 = tz if tz - z1 < .018 else z1; la, lb = max(z, min(z1, za)), max(z, min(z1, zb)); u = fb((i // 2 + (k % 2) * .5) * 1.9 + seed, k * 1.7 + seed, 3)
            face(m, tone(nx, ny, u), (*A, z), (*B, z), (*B, lb), (*A, la)); face(m, tone(-nx, -ny, u), (*C, z), (*D, z), (*D, la), (*C, lb)); z = z1; k += 1
        lo = Z[i - 1][1] if i else g[i] - sink
        if lo < za - .001: face(m, tone(-dx, -dy, .6), (*D, lo), (*A, lo), (*A, za), (*D, za))
        lo = Z[i + 1][0] if i < n - 1 else g[i + 1] - sink
        if lo < zb - .001: face(m, tone(dx, dy, .6), (*B, lo), (*C, lo), (*C, zb), (*B, zb))
        face(m, 'top', (*A, za), (*B, zb), (*C, zb), (*D, za))
        if r.random() < .28: on = r.random() < cap; gk = r.choice(('grass', 'grass3', 'grass2', 'dry'))
        if r.random() < (.30 if on else .10) and min(za, zb) - g[i] > .09:
            for o in (1, -1):
                w_ = (t / 2 * 1.06 + .002) * o; h_ = min(za, zb) - g[i]; d0, d1 = h_ * r.uniform(.25, .75), h_ * r.uniform(.25, .75); a_, b_ = pt(a, w_), pt(b, w_); V = ((*a_, za - d0), (*b_, zb - d1), (*b_, zb + .004), (*a_, za + .004)); face(m, r.choice(('ivy', 'ivy', 'grass2')), *(V if o > 0 else (V[1], V[0], V[3], V[2])))
        if on: e, f = t * r.uniform(.18, .46), t * r.uniform(.42, .58); P = [pt(a, e), pt(b, e), pt(b, -f), pt(a, -f)]; slope4(m, gk, P, [za + .011, zb + .011, zb + .009, za + .009], [za - .012, zb - .012, zb - .02, za - .02], 'ivy')
    for j in range(win):                                                                          # 小方窗洞
        s = L * (j + 1) / (win + 1); i = min(n - 1, int(s / L * n)); hh = min(S[i]) * .52
        if hh < .045: continue
        for o in (t / 2 * 1.06 + .001, -t / 2 * 1.06 - .001): a, b = pt(s - .011, o), pt(s + .011, o); z = g[i] + hh; face(m, 'hole', *(((*a, z), (*b, z), (*b, z + .032), (*a, z + .032)) if o > 0 else ((*b, z), (*a, z), (*a, z + .032), (*b, z + .032))))

def pier(m, r, x, y, w, d, h, a, seed=0):
    """墙角的大石墩：上小下大，顶是斜的，长草"""
    ca, sa = math.cos(a), math.sin(a); g = ground(x, y); C = lambda k: [(x + (ca * i * w - sa * j * d) / 2 * k, y + (sa * i * w + ca * j * d) / 2 * k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; H = [g + h * r.uniform(.84, 1.04) for _ in range(4)]; z = g - .1; k = 0; kk = lambda z: 1.06 - .12 * (z - g) / h; tz = max(H)
    while z < tz - .001:
        z1 = g + .03 if k == 0 else z + .054; z1 = tz if tz - z1 < .02 else z1; P, Q = C(kk(z)), C(kk(z1))
        for i in range(4): j = (i + 1) % 4; n = ((P[i][0] + P[j][0]) / 2 - x, (P[i][1] + P[j][1]) / 2 - y); face(m, tone(*n, fb(i * 3.3 + seed, k * 1.7, 61)), (*P[i], z), (*P[j], z), (*Q[j], max(z, min(z1, H[j]))), (*Q[i], max(z, min(z1, H[i]))))
        z = z1; k += 1
    P = C(kk(tz)); face(m, 'top', *[(*q, h_) for q, h_ in zip(P, H)]); o = r.randint(0, 3); u, v = P[o], P[(o + 1) % 4]; p_, q_ = P[(o + 3) % 4], P[(o + 2) % 4]; f = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); hh = [H[o], H[(o + 1) % 4], H[(o + 2) % 4], H[(o + 3) % 4]]; t0, t1 = r.uniform(.45, .75), r.uniform(.35, .85); Q = [f(u, p_, .02), f(v, q_, .04), f(v, q_, t1), f(u, p_, t0)]; I = [hh[0], hh[1], hh[1] + (hh[2] - hh[1]) * t1, hh[0] + (hh[3] - hh[0]) * t0]; slope4(m, r.choice(('grass', 'grass3', 'dry')), Q, [h_ + .010 for h_ in I], [h_ - .02 for h_ in I], 'ivy')

def tower(m, r):
    """断顶方塔：空心，四面墙顶高低不齐，上半截每面两层空窗洞，墙上爬着草"""
    W, t, n = .076, .026, 5; ca, sa = math.cos(TA), math.sin(TA); g = ground(*TW); G = lambda x, y, k=1.0: (TW[0] + (ca * x - sa * y) * k, TW[1] + (sa * x + ca * y) * k); kz = lambda z: 1.05 - .11 * (z - g) / (1.05 - g)
    top = {0: (1.000, .985, .990, .940, .925, .935), 1: (.935, .900, .895, .930, .965, .985), 2: (.985, 1.000, 1.030, 1.036, 1.045, 1.050), 3: (1.050, 1.046, 1.020, 1.012, .985, 1.000)}                 # 南、东、北、西，各自从左到右，六个点连成断口
    for s in range(4):
        b = s * math.pi / 2; cb, sb = math.cos(b), math.sin(b); R = lambda u, o, z: (*G(cb * u - sb * o, sb * u + cb * o, kz(z)), z); nx, ny = ca * sb + sa * cb, sa * sb - ca * cb
        for i in range(n):
            a0, a1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; za, zb = top[s][i], top[s][i + 1]; tz = max(za, zb); z = g - .12; k = 0
            while z < tz - .001:
                z1 = z + .056; z1 = tz if tz - z1 < .02 else z1; u = fb((i // 2 + (k % 2) * .5) * 2.3 + s * 7, k * 1.1, 21); face(m, tone(nx, ny, u + (.12 if s == 3 else 0)), R(a0, -W, z), R(a1, -W, z), R(a1, -W, max(z, min(z1, zb))), R(a0, -W, max(z, min(z1, za)))); z = z1; k += 1
            face(m, 'inner', R(a1, -W + t, .80), R(a0, -W + t, .80), R(a0, -W + t, za), R(a1, -W + t, zb)); face(m, 'top', R(a0, -W, za), R(a1, -W, zb), R(a1, -W + t, zb), R(a0, -W + t, za))
        for z, u, w, h in ((.80, -.004, .036, .066), (.58, .006, .030, .056)) if s in (0, 3) else ((.74, 0, .034, .06),):         # 窗洞，下沿一块受光的窗台
            face(m, 'hole', R(u - w / 2, -W - .0015, z), R(u + w / 2, -W - .0015, z), R(u + w / 2, -W - .0015, z + h), R(u - w / 2, -W - .0015, z + h)); face(m, 'top', R(u - w / 2 - .004, -W - .007, z - .004), R(u + w / 2 + .004, -W - .007, z - .004), R(u + w / 2 + .004, -W, z + .002), R(u - w / 2 - .004, -W, z + .002)); face(m, 'south', R(u - w / 2 - .004, -W - .007, z - .014), R(u + w / 2 + .004, -W - .007, z - .014), R(u + w / 2 + .004, -W - .007, z - .004), R(u - w / 2 - .004, -W - .007, z - .004))
        for u, z, w, h in ((.052, .86, .038, .12), (.060, .74, .026, .10), (.044, .95, .040, .05), (-.058, .46, .030, .10), (-.040, .40, .050, .07)) if s == 0 else ((-.050, .90, .040, .09), (-.062, .52, .028, .12), (.030, .42, .060, .08)) if s == 3 else ():      # 爬上去的草
            for e in range(6):                                                                    # 一片由几小块叠成，边缘参差
                U, V_, a, b = u + w * r.uniform(-.34, .34), z + h * (.45 - e * .18), w * r.uniform(.22, .42), h * r.uniform(.14, .26); o = -W - .002 - e * .0004; cl = lambda q: max(-W, min(W, q)); face(m, 'ivy' if e % 3 else 'grass2', R(cl(U - a), o, V_ - b * r.uniform(.3, 1)), R(cl(U + a * r.uniform(-.4, .4)), o, V_ - b * 1.3), R(cl(U + a), o, V_ - b * r.uniform(.2, .8)), R(cl(U + a * r.uniform(.6, 1)), o, V_ + b * r.uniform(.4, 1)), R(cl(U - a * r.uniform(.5, 1)), o, V_ + b))
    c = [G(x, y, kz(.80)) for x, y in ((-W + t, -W + t), (W - t, -W + t), (W - t, W - t), (-W + t, W - t))]; face(m, 'hole', *[(*q, .80) for q in c])
    for s, i0, i1 in ((0, 3, 5), (1, 0, 3), (2, 3, 5), (3, 0, 1)):                                # 断口上长的草，顺着断口斜
        b = s * math.pi / 2; cb, sb = math.cos(b), math.sin(b)
        for i in range(i0, i1): u0, u1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; Q = [G(cb * u - sb * o, sb * u + cb * o, kz(1)) for u, o in ((u0, -W - .002), (u1, -W - .002), (u1, -W + t * .8), (u0, -W + t * .8))]; a, c_ = top[s][i], top[s][i + 1]; slope4(m, 'grass', Q, [a + .012, c_ + .012, c_ + .010, a + .010], [a - .018, c_ - .018, c_ - .01, a - .01], 'ivy')

def stub(m, r):
    """东边断的小圆塔"""
    x, y, R = RT; n = 12; g = ground(x, y); H = [.285, .31, .30, .26, .235, .165, .13, .125, .175, .19, .24, .275]
    for i in range(n):
        a, b = (i + .3) * 2 * math.pi / n, (i + 1.3) * 2 * math.pi / n; ha, hb = g + H[i], g + H[(i + 1) % n]; h = max(ha, hb); P = lambda q, k, z: (x + R * k * math.cos(q), y + R * k * math.sin(q), z); nx, ny = math.cos((a + b) / 2), math.sin((a + b) / 2); z = g - .1; k = 0
        while z < h - .001: z1 = min(h, z + .055); z1 = h if h - z1 < .02 else z1; face(m, tone(nx, ny, fb(i * 1.7, k * 1.3, 31)), P(a, 1, z), P(b, 1, z), P(b, 1, max(z, min(z1, hb))), P(a, 1, max(z, min(z1, ha)))); z = z1; k += 1
        face(m, 'top', P(a, 1, ha), P(b, 1, hb), P(b, .62, hb), P(a, .62, ha)); face(m, 'inner', P(b, .62, g), P(a, .62, g), P(a, .62, ha), P(b, .62, hb))
        if i in (0, 1, 2, 6, 7, 8): slope4(m, 'grass', [P(a, 1.01, 0)[:2], P(b, 1.01, 0)[:2], P(b, .72, 0)[:2], P(a, .72, 0)[:2]], [ha + .010, hb + .010, hb + .010, ha + .010], [ha - .02, hb - .02, hb - .01, ha - .01], 'ivy')
    for a in (3.6, 4.6): P = lambda o, z: (x + (R + .002) * math.cos(a) - math.sin(a) * o, y + (R + .002) * math.sin(a) + math.cos(a) * o, z); face(m, 'hole', P(-.010, g + .07), P(.010, g + .07), P(.010, g + .102), P(-.010, g + .102))

def stone(m, r, x, y, s, k=None):
    """滚落的石块：六边形棱台，歪一点"""
    a = r.uniform(0, 6.28); g = surf(x, y); P = [(x + s * r.uniform(.8, 1.15) * math.cos(a + i * 1.047), y + s * .75 * r.uniform(.8, 1.15) * math.sin(a + i * 1.047)) for i in range(6)]; h = s * r.uniform(.4, .8); c = (x + s * .1, y); T = [(c[0] + (u - c[0]) * .66, c[1] + (v - c[1]) * .66, g + h * r.uniform(.8, 1.1)) for u, v in P]
    for i in range(6): j = (i + 1) % 6; face(m, tone((P[i][0] + P[j][0]) / 2 - x, (P[i][1] + P[j][1]) / 2 - y, r.random()), (*P[i], g - .03), (*P[j], g - .03), T[j], T[i])
    m.add('top' if r.random() < .7 else 'dry', T, [tuple(range(6))])

def build(m):
    r = random.Random(12); N = 150; E = 1.02; X = [-E + 2 * E * i / N for i in range(N + 1)]; Z = [[surf(x, y) if x * x + y * y < 1.1 else -.3 for x in X] for y in X]; seg = [(w[0], w[1]) for w in WALLS + FALL]; path = [((.30, -.80), (.24, -.52)), ((.24, -.52), (.30, -.34)), ((.30, -.34), (.24, -.12))]
    for j in range(N):                                                                            # 草坡：颜色顺着坡成片变，不跳
        for i in range(N):
            x, y = (X[i] + X[i + 1]) / 2, (X[j] + X[j + 1]) / 2
            if Z[j][i] < -.16 and Z[j + 1][i + 1] < -.16: continue
            d = min(dseg(x, y, *s) for s in seg) if math.hypot(x, y) < .85 else 1; q = fb(x * 2.6 + 9, y * 4.2, 41) + .16 * (fb(x * 15, y * 22, 44) - .5); v = fb(x * 9, y * 9, 45); ta = max(math.exp(-((x - u) ** 2 + (y - w) ** 2) / (s * s)) for u, w, s, _ in TALUS); p = min(dseg(x, y, *s) for s in path)
            k = 'earth' if ta * v > .44 or (p < .016 and v > .42) else 'dark' if (d < .055 and v < .50) or q < .24 else 'grass2' if q < .36 else 'grass' if q < .49 else 'grass3' if q < .60 else 'dry'
            m.add(k, [(X[i], X[j], Z[j][i]), (X[i + 1], X[j], Z[j][i + 1]), (X[i + 1], X[j + 1], Z[j + 1][i + 1]), (X[i], X[j + 1], Z[j + 1][i])], [(0, 1, 2, 3)])
    for i, w in enumerate(WALLS): broken(m, r, *w, seed=i * 3)
    for i, w in enumerate(FALL): broken(m, r, *w, seed=i * 5 + 60, cap=.35)
    for i, (x, y, w, d, h, a) in enumerate(((-.425, .01, .11, .10, .41, .1), (-.415, .355, .10, .10, .33, 0), (-.225, -.255, .085, .085, .22, .1), (.175, -.215, .085, .08, .18, -.1), (.335, .275, .08, .08, .15, .3), (-.245, -.02, .08, .09, .37, .05))): pier(m, r, x, y, w, d, h, a, i * 5)
    tower(m, r); stub(m, r)
    for u, v, q, _ in TALUS:                                                                      # 塌口上滚下来的石头，越往外越小
        for i in range(9): t = r.random() ** .7; a = r.uniform(0, 6.283); x, y = u + q * 1.25 * t * math.cos(a), v + q * 1.25 * t * math.sin(a); stone(m, r, x, y, r.uniform(.017, .038) * (1.15 - .5 * t))
    for x, y, s in ((-.52, -.27, .034), (.33, -.26, .036), (.58, .08, .034), (-.22, -.47, .038), (.12, -.44, .024), (-.62, .02, .028), (.60, -.26, .030), (-.44, -.50, .028), (.50, .30, .028), (-.03, -.56, .022), (.44, -.38, .024)): stone(m, r, x, y, s)
