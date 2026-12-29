"""盖楼的共用零件：真的凹进去的窗、拱、檐口、女儿墙、屋顶上的东西。
墙面用一个 P(u, o, z) 描述：沿墙走 u、往外 o、高 z，返回世界里的点；S/E/W 三种朝向见 south、east、west。
料子名约定：w1 是夜里会亮的玻璃，w0 是一直黑的，lampy 是小灯泡。"""
import math, random
from kit import G

south = lambda y: (lambda u, o, z: (u, y - o, z))
east = lambda x: (lambda u, o, z: (x + o, u, z))
west = lambda x: (lambda u, o, z: (x - o, u, z))
north = lambda y: (lambda u, o, z: (u, y + o, z))

def bx(g, k, P, u0, u1, o0, o1, z0, z1):
    a, b = P(u0, o0, z0), P(u1, o1, z1); g.box(k, *[min(p, q) for p, q in zip(a, b)], *[max(p, q) for p, q in zip(a, b)])

def openings(g, k, P, u0, u1, z0, z1, n, ww, wh, zb, deep=.42, arch=False, glass='w1', r=None, lit=1.0, trim=None, bars=(1, 2), shutters=None, sill=True, off='w0', edge=0):
    """一层窗：墙从 z0 到 z1，n 个洞，洞宽 ww、高 wh、底在 zb。墙是窗间柱加上下两条拼出来的，玻璃缩在后面 deep"""
    s = (u1 - u0 - 2 * edge) / n; C = [u0 + edge + s * (i + .5) for i in range(n)]; E = [u0] + [e for c in C for e in (c - ww / 2, c + ww / 2)] + [u1]
    for i in range(0, len(E), 2): bx(g, k, P, E[i], E[i + 1], -deep - .1, 0, z0, z1)
    top = zb + wh; rr = ww / 2; spring = top - rr if arch else top
    for c in C:
        a, b = c - ww / 2, c + ww / 2
        if zb > z0 + .01: bx(g, k, P, a, b, -deep - .1, 0, z0, zb)
        if z1 > top + .01: bx(g, k, P, a, b, -deep - .1, 0, top, z1)
        if arch:
            m = 10; A = [(c - rr * math.cos(math.pi * i / m), spring + rr * math.sin(math.pi * i / m)) for i in range(m + 1)]
            for (x0, h0), (x1, h1) in zip(A, A[1:]): g.add(k, [P(x0, 0, h0), P(x1, 0, h1), P(x1, 0, top), P(x0, 0, top), P(x0, -deep, h0), P(x1, -deep, h1)], [(0, 1, 2, 3), (1, 0, 4, 5)])
            if trim:
                for (x0, h0), (x1, h1) in zip(A, A[1:]): f = 1.0 + .20 / rr; o = lambda x, h: (c + (x - c) * f, spring + (h - spring) * f); X0, X1 = o(x0, h0), o(x1, h1); g.add(trim, [P(x0, .10, h0), P(x1, .10, h1), P(X1[0], .10, X1[1]), P(X0[0], .10, X0[1]), P(X0[0], 0, X0[1]), P(X1[0], 0, X1[1])], [(0, 1, 2, 3), (3, 2, 5, 4)])
        on = glass if (r is None or r.random() < lit) else off; q = [P(a, -deep + .02, zb), P(b, -deep + .02, zb), P(b, -deep + .02, top), P(a, -deep + .02, top)]; g.add(on, q, [(0, 1, 2, 3)])
        if bars:                                                                # 窗棂
            nx, nz = bars
            for i in range(1, nx + 1): u = a + ww * i / (nx + 1); bx(g, 'frame', P, u - .035, u + .035, -deep + .02, -deep + .09, zb, top)
            for i in range(1, nz + 1): z = zb + wh * i / (nz + 1); bx(g, 'frame', P, a, b, -deep + .02, -deep + .08, z - .03, z + .03)
        if trim and not arch: bx(g, trim, P, a - .16, b + .16, 0, .11, top, top + .22); [bx(g, trim, P, e - .14 if e == a else e, e if e == a else e + .14, 0, .07, zb, top) for e in (a, b)]
        if sill: bx(g, trim or k, P, a - .14, b + .14, -.05, .20, zb - .16, zb)
        if shutters:
            for e, d in ((a, -1), (b, 1)): bx(g, shutters, P, min(e, e + d * ww * .46), max(e, e + d * ww * .46), .02, .09, zb, top - (rr * .5 if arch else 0)); [bx(g, 'frame', P, min(e + d * .05, e + d * ww * .41), max(e + d * .05, e + d * ww * .41), .09, .11, zb + .2 + i * .34, zb + .26 + i * .34) for i in range(int((wh - .4 - (rr * .5 if arch else 0)) / .34))]

def core(g, k, x0, y0, x1, y1, z0, z1, d=.5): g.box(k, x0 + d, y0 + d, z0, x1 - d, y1 - d, z1)

def cornice(g, k, x0, y0, x1, y1, z, out=.5, h=.5, teeth=0, tk=None, gap=.62):
    """一圈檐口；teeth 是底下小齿的深度"""
    g.box(k + '@.05', x0 - out, y0 - out, z, x1 + out, y1 + out, z + h); g.box(k + '@.04', x0 - out * .55, y0 - out * .55, z - h * .6, x1 + out * .55, y1 + out * .55, z)
    if teeth:
        for i in range(int((x1 - x0) / gap)): u = x0 + (i + .5) * (x1 - x0) / int((x1 - x0) / gap); g.box(tk or k, u - gap * .24, y0 - out * .92, z - teeth, u + gap * .24, y0, z)
        for i in range(int((y1 - y0) / gap)):
            v = y0 + (i + .5) * (y1 - y0) / int((y1 - y0) / gap); g.box(tk or k, x1, v - gap * .24, z - teeth, x1 + out * .92, v + gap * .24, z); g.box(tk or k, x0 - out * .92, v - gap * .24, z - teeth, x0, v + gap * .24, z)

def parapet(g, k, x0, y0, x1, y1, z, h=.9, t=.42, cap=None):
    for a, b, c, d in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1, y1 - t)): g.box(k + '@.03', a, b, z, c, d, z + h); g.box((cap or k) + '@.03', a - .08, b - .08, z + h, c + .08, d + .08, z + h + .13)

def rooftop(g, r, x0, y0, x1, y1, z, stuff, k='roof', keep=None):
    """平屋面和上面的东西。stuff 是要放几样，keep 是要空出来的一块（x0,y0,x1,y1）"""
    g.quad(k, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)); put = []
    for name in stuff:
        w, d = dict(tank=(3.2, 3.2), ac=(2.6, 1.7), ac2=(1.5, 1.2), vent=(.9, .9), hatch=(2.6, 3.0), sky=(3.4, 2.0), pipe=(.5, .5), duct=(5.0, .8), chim=(1.1, .8), dish=(1.2, 1.2))[name]
        for _ in range(40):
            if x1 - x0 < w + 1.2 or y1 - y0 < d + 1.2: break
            x, y = r.uniform(x0 + w / 2 + .5, x1 - w / 2 - .5), r.uniform(y0 + d / 2 + .5, y1 - d / 2 - .5); q = (x - w / 2 - .3, y - d / 2 - .3, x + w / 2 + .3, y + d / 2 + .3)
            if any(q[0] < e[2] and q[2] > e[0] and q[1] < e[3] and q[3] > e[1] for e in put + ([keep] if keep else [])): continue
            put.append(q); thing(g, name, x, y, z, r); break

def thing(g, name, x, y, z, r):
    if name == 'tank':                                                          # 木水塔：四条腿，桶身几道铁箍，尖顶
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g.tube('steel', [(x + a * 1.05, y + b * 1.05, z), (x + a * .95, y + b * .95, z + 2.0)], .09, 5)
        for a in (-1, 1): g.tube('steel', [(x - 1.0, y + a * 1.0, z + .3), (x + 1.0, y + a * 1.0, z + 1.8)], .045, 4)
        g.cbox('wood', x, y, z + 1.95, 2.9, 2.9, .16); g.lathe('plank', x, y, [(1.42, z + 2.1), (1.36, z + 4.7)], 20); [g.lathe('iron', x, y, [(1.45, z + h), (1.45, z + h + .07)], 20) for h in (2.4, 3.1, 3.8, 4.4)]; g.lathe('lead', x, y, [(1.6, z + 4.68), (.9, z + 5.4), (.05, z + 6.0)], 20)
    elif name in ('ac', 'ac2'):
        w, d, h = (2.4, 1.5, 1.2) if name == 'ac' else (1.3, 1.0, .85); g.cbox('metal@.05', x, y, z + .15, w, d, h); [g.cbox('iron', x + a * w * .38, y, z, .14, d, .15) for a in (-1, 1)]
        for a in ((-.25, .25) if name == 'ac' else (0,)): g.lathe('iron', x + a * w, y, [(d * .30, z + h + .15), (d * .32, z + h + .22), (d * .26, z + h + .20)], 14); g.lathe('void', x + a * w, y, [(d * .26, z + h + .17), (.02, z + h + .18)], 14)
        [g.box('frame', x - w * .42, y - d / 2 - .02, z + .35 + i * .16, x + w * .42, y - d / 2, z + .41 + i * .16) for i in range(int((h - .3) / .16))]
    elif name == 'vent': g.lathe('metal', x, y, [(.24, z), (.24, z + .8), (.46, z + .85), (.42, z + 1.1), (.05, z + 1.25)], 12)
    elif name == 'pipe': g.tube('metal', [(x, y, z), (x, y, z + 1.5), (x + .02, y - .35, z + 1.75)], .11, 7)
    elif name == 'chim': g.cbox('brick@.03', x, y, z, 1.0, .75, 1.9); g.cbox('stoned@.03', x, y, z + 1.9, 1.2, .95, .16); [g.lathe('tilec', x + a * .26, y, [(.16, z + 2.06), (.13, z + 2.6)], 10) for a in (-1, 1)]
    elif name == 'hatch': g.cbox('metal@.04', x, y, z, 2.4, 2.8, 2.3); g.cbox('lead@.03', x, y - .05, z + 2.3, 2.7, 3.1, .14); g.cbox('door', x - .3, y - 1.41, z, .9, .03, 1.9)
    elif name == 'duct': g.tube('metal', [(x - 2.4, y, z + .5), (x + 1.8, y, z + .5), (x + 2.3, y, z + .15)], .34, 10); [g.cbox('iron', x + a, y, z, .1, .8, .5) for a in (-1.8, 0, 1.4)]
    elif name == 'dish': g.lathe('metal', x, y, [(.06, z), (.06, z + .9), (.55, z + 1.2), (.5, z + 1.25), (.05, z + .98)], 12)
    elif name == 'sky':
        g.box('stoned@.03', x - 1.6, y - .9, z, x + 1.6, y + .9, z + .35); g.add('w1', [(x - 1.5, y - .8, z + .36), (x + 1.5, y - .8, z + .36), (x + 1.5, y, z + 1.0), (x - 1.5, y, z + 1.0), (x + 1.5, y + .8, z + .36), (x - 1.5, y + .8, z + .36)], [(0, 1, 2, 3), (3, 2, 4, 5), (1, 4, 2), (5, 0, 3)]); [g.tube('lead', [(x - 1.5 + i * .6, y - .8, z + .39), (x - 1.5 + i * .6, y, z + 1.03), (x - 1.5 + i * .6, y + .8, z + .39)], .04, 4) for i in range(6)]

def awning(g, k, x0, x1, y, z, out=2.0, drop=.9, valance=.32, k2=None, n=None):
    """布雨棚，一条条布幅，前沿有垂边"""
    n = n or max(3, round((x1 - x0) / .7)); u = (x1 - x0) / n
    for i in range(n): a, b = x0 + i * u, x0 + (i + 1) * u; c = k2 if k2 and i % 2 else k; g.add(c, [(a, y, z), (b, y, z), (b, y - out, z - drop), (a, y - out, z - drop), (b, y - out, z - drop - valance), (a, y - out, z - drop - valance), ((a + b) / 2, y - out, z - drop - valance - .12)], [(3, 2, 1, 0), (5, 6, 4, 2, 3)])
    for a in (x0, x1): g.add(k, [(a, y, z), (a, y - out, z - drop), (a, y, z - drop)], [(0, 1, 2)]); g.tube('iron', [(a, y, z - drop - .1), (a, y - out, z - drop)], .03, 5)

def bulbs(g, P, n, sag=0.0, wire=True):
    """一串小灯泡，P 是两端"""
    a, b = P; Q = [tuple(a[i] + (b[i] - a[i]) * t for i in range(2)) + (a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t),) for t in [i / n for i in range(n + 1)]]
    if wire: g.tube('iron', Q, .022, 4)
    for x, y, z in Q: g.lathe('lampy', x, y, [(.02, z - .02), (.09, z - .09), (.10, z - .17), (.05, z - .26)], 8)

def barrel(g, x, y, z, a=None, s=1.0, k='oak'):
    """橡木桶：a 是横放时朝向，None 是立着"""
    R, L = .47 * s, 1.25 * s; prof = [(R * .80, 0), (R * .93, L * .18), (R, L * .5), (R * .93, L * .82), (R * .80, L)]; h = G(); h.lathe(k, 0, 0, prof, 16); [h.lathe('iron', 0, 0, [(R * f * 1.015, L * q), (R * f * 1.02, L * q + .06 * s)], 16) for f, q in ((.83, .04), (.94, .20), (.95, .76), (.83, .91))]
    for key, (V, F) in h.d.items():
        if a is None: g.add(key, [(x + p, y + q, z + t) for p, q, t in V], F)
        else: c, n = math.cos(a), math.sin(a); g.add(key, [(x + (t - L / 2) * c - q * n, y + (t - L / 2) * n + q * c, z + R + p) for p, q, t in V], F)

def tiles(g, x0, x1, ya, za, yb, zb, k='tile', step=.46):
    """一面瓦坡：从檐 (ya, za) 到脊 (yb, zb)，一垄垄筒瓦"""
    g.quad(k, (x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)); n = round((x1 - x0) / step); L = math.hypot(yb - ya, zb - za); m = max(2, round(L / .9))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; P = []
        for j in range(m): P += [(x, ya + (yb - ya) * j / m, za + (zb - za) * j / m + .10), (x, ya + (yb - ya) * (j + .96) / m, za + (zb - za) * (j + .96) / m + .04)]
        g.tube(k, P, [.17, .13] * m, 7)
