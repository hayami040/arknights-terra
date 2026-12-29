"""字母：一套共用的形状参数（大写字母高 100，y 向下），每个字母返回一串操作，光栅化和矢量布尔运算共用。
操作：('add', 轮廓组) 画上（奇偶）；('sub', 轮廓组) 挖掉。轮廓 = [('M',p),('L',p),('C',a,b,p)…]，都是闭合的"""
import math
K = .5522847498
G0 = dict(w=20.2, ta=18.6, ma=17.4, ba=18.6,
 Et=71, Em=60, Eb=71.6, Ey=39.8, Eym=57.2, Ft=70.3, Fm=59.9, Fy=42.7, Fym=59.9, TW=83, LW=70, Lb=17.9, HW=83.9,
 NW=87.1, Na=19, Nb=65.2, Nc=33.9, Nd=68.1,
 MW=98, Ma=19.2, Mvy=49.6, Mc=33.7, Mfx=4.8, Mfy=75.3,
 Dx=45.5, DW=97.8, Dix=45.5, DiW=77, Dt=18.5, Dk=.56, Dik=.56,
 UW=86, Uy=52, Ub=102.2, Uib=83, Uiy=52, Uk=.56, Uik=.56,
 Px=40, PW=74.8, Pt=18.6, Pib=48, Pb=67.1, PiW=53.7, Pix=37, Pk=.56, Pik=.56,
 Rx=42, RW=75, Rt=17.8, Rib=48.4, Rb=66, RiW=54.1, Rix=38, Rk=.56, Rik=.56, La=37.4, Lbx=55.8, Lc=55.8, Lcy=62.3, Ld=77.5,
 Bx=43, BW=71.4, Bt=16.8, Bib=40, BiW=51.3, Bix=37, Bb=48.5, B2x=45, B2W=77.4, B2t=55.3, B2ib=83.4, B2iW=56, B2ix=37, B2y=45, Bk=.56, Bik=.56,
 Ox=51.9, Oy=51.9, Oix=30.9, Oiy=32.0, Cuox=45.4, Cuoy=-25.3, Cuix=25.2, Cuiy=-20.1, Clox=46.5, Cloy=22.4, Clix=27.6, Cliy=17.4,
 Gbt=-4.8, Gbb=11.3, Gbl=2.7, Gr=47.5, Gs=30.6, Gk1=.74, Gk2=.70, Gq1=.46, Gq2=.46)
# S：两条边。每个点 (x,y,角度(度，走向), 进手柄, 出手柄)
SA = [[78,25.2,-112,0,14],[39.8,-2.2,180,18,20],[2.7,25.8,90,15,13],[25.8,51.7,20,11,14],[57.7,71.2,90,9,7],[40.4,83.6,180,10,11],[19.8,66.7,-107,9,0]]
SB = [[-.4,73,73,0,14],[41.6,101.8,0,20,21],[79.1,69.7,-90,18,13],[56,43.8,-160,11,14],[23,24.7,-90,8,6],[38.2,15,0,9,10],[58.9,30.3,72,9,0]]
for n, S in (('a', SA), ('b', SB)):
    for i, q in enumerate(S):
        for c, v in zip('xytio', q): G0[f'S{n}{i}{c}'] = v

def rect(a, b, c, d): return [('M', (a, b)), ('L', (c, b)), ('L', (c, d)), ('L', (a, d))]
def poly(*P): return [('M', P[0])] + [('L', p) for p in P[1:]]
def ell(x, y, a, b):
    k = K; return [('M', (x + a, y)), ('C', (x + a, y + b * k), (x + a * k, y + b), (x, y + b)), ('C', (x - a * k, y + b), (x - a, y + b * k), (x - a, y)), ('C', (x - a, y - b * k), (x - a * k, y - b), (x, y - b)), ('C', (x + a * k, y - b), (x + a, y - b * k), (x + a, y))]
def bowl(x0, xs, xr, y0, y1, k):
    """左边直、右边鼓的一块：x0 左边，xs 直线走到哪，xr 最右"""
    m = (y0 + y1) / 2; a, b = xr - xs, m - y0
    return [('M', (x0, y0)), ('L', (xs, y0)), ('C', (xs + a * k, y0), (xr, m - b * k), (xr, m)), ('C', (xr, m + b * k), (xs + a * k, y1), (xs, y1)), ('L', (x0, y1))]

def L_E(g): w = g['w']; return [('add', [rect(0, 0, w, 100)]), ('add', [rect(0, 0, g['Et'], g['ta'])]), ('add', [rect(0, g['Ey'], g['Em'], g['Eym'])]), ('add', [rect(0, 100 - g['ba'], g['Eb'], 100)])]
def L_F(g): return [('add', [rect(0, 0, g['w'], 100)]), ('add', [rect(0, 0, g['Ft'], g['ta'])]), ('add', [rect(0, g['Fy'], g['Fm'], g['Fym'])])]
def L_T(g): c = g['TW'] / 2; return [('add', [rect(0, 0, g['TW'], g['ta'])]), ('add', [rect(c - g['w'] / 2, 0, c + g['w'] / 2, 100)])]
def L_L(g): return [('add', [rect(0, 0, g['w'], 100)]), ('add', [rect(0, 100 - g['Lb'], g['LW'], 100)])]
def L_I(g): return [('add', [rect(0, 0, g['w'], 100)])]
def L_H(g): return [('add', [rect(0, 0, g['w'], 100)]), ('add', [rect(g['HW'] - g['w'], 0, g['HW'], 100)])]
def L_N(g): W, w = g['NW'], g['w']; return [('add', [rect(0, 0, w, 100)]), ('add', [rect(W - w, 0, W, 100)]), ('add', [poly((0, 0), (g['Na'], 0), (W - w, g['Nb']), (W, g['Nb']), (W, 100), (g['Nd'], 100), (w, g['Nc']), (0, g['Nc']))])]
def L_M(g):
    W, w = g['MW'], g['w']; c = W / 2; return [('add', [rect(0, 0, w, 100)]), ('add', [rect(W - w, 0, W, 100)]), ('add', [poly((0, 0), (g['Ma'], 0), (c, g['Mvy']), (W - g['Ma'], 0), (W, 0), (W, g['Mc']), (W - w, g['Mc']), (c + g['Mfx'], g['Mfy']), (c - g['Mfx'], g['Mfy']), (w, g['Mc']), (0, g['Mc']))])]
def L_D(g): return [('add', [bowl(0, g['Dx'], g['DW'], 0, 100, g['Dk']), bowl(g['w'], g['Dix'], g['DiW'], g['Dt'], 100 - g['Dt'], g['Dik'])])]
def L_U(g):
    W, w, y, b, k = g['UW'], g['w'], g['Uy'], g['Ub'], g['Uk']; c = W / 2; iy, ib, j = g['Uiy'], g['Uib'], g['Uik']; i = W - w
    return [('add', [[('M', (0, 0)), ('L', (w, 0)), ('L', (w, iy)), ('C', (w, iy + (ib - iy) * j), (c - (c - w) * j, ib), (c, ib)), ('C', (c + (c - w) * j, ib), (i, iy + (ib - iy) * j), (i, iy)), ('L', (i, 0)), ('L', (W, 0)), ('L', (W, y)), ('C', (W, y + (b - y) * k), (c + c * k, b), (c, b)), ('C', (c - c * k, b), (0, y + (b - y) * k), (0, y))]])]
def L_P(g): return [('add', [rect(0, 0, g['w'], 100)]), ('add', [bowl(0, g['Px'], g['PW'], 0, g['Pb'], g['Pk']), bowl(g['w'], g['Pix'], g['PiW'], g['Pt'], g['Pib'], g['Pik'])])]
def L_R(g): return [('add', [rect(0, 0, g['w'], 100)]), ('add', [bowl(0, g['Rx'], g['RW'], 0, g['Rb'], g['Rk']), bowl(g['w'], g['Rix'], g['RiW'], g['Rt'], g['Rib'], g['Rik'])]), ('add', [poly((g['La'], g['Rb'] - .02), (g['La'] - 4, g['Rb'] - 8), (g['Lc'] - 5, g['Rib'] + 6), (g['Lc'], g['Lcy']), (g['Ld'], 100), (g['Lbx'], 100))])]
def L_B(g): return [('add', [rect(0, 0, g['w'], 100)]), ('add', [bowl(0, g['Bx'], g['BW'], 0, g['Bb'], g['Bk']), bowl(g['w'], g['Bix'], g['BiW'], g['Bt'], g['Bib'], g['Bik'])]), ('add', [bowl(0, g['B2x'], g['B2W'], g['B2y'], 100, g['Bk']), bowl(g['w'], g['B2ix'], g['B2iW'], g['B2t'], g['B2ib'], g['Bik'])]), ('sub', [bowl(g['w'], g['Bix'], g['BiW'], g['Bt'], g['Bib'], g['Bik'])])]
def ring(g): return [ell(g['Ox'], 50, g['Ox'], g['Oy']), ell(g['Ox'], 50, g['Oix'], g['Oiy'])]
def L_O(g): return [('add', ring(g))]
def ext(p, q, m): dx, dy = q[0] - p[0], q[1] - p[1]; return (p[0] + dx * m, p[1] + dy * m)
def L_C(g):
    c = g['Ox']; P = lambda x, y: (c + x, 50 + y); ui, uo, li, lo = P(g['Cuix'], g['Cuiy']), P(g['Cuox'], g['Cuoy']), P(g['Clix'], g['Cliy']), P(g['Clox'], g['Cloy'])
    return [('add', ring(g)), ('sub', [poly(ext(uo, ui, 1.6), ext(ui, uo, 2.5), ext(li, lo, 2.5), ext(lo, li, 1.6))])]
def L_G(g):
    c = g['Ox']; P = lambda x, y: (c + x, 50 + y); ui, uo = P(g['Cuix'], g['Cuiy']), P(g['Cuox'], g['Cuoy']); r = c + g['Gr']
    x, a, b = c, g['Oix'], g['Oiy']; inn = ell(x, 50, a, b); inn[1] = ('C', (x + a, 50 + b * g['Gk1']), (x + a * g['Gk2'], 50 + b), (x, 50 + b))
    A, B = g['Ox'], g['Oy']; out = ell(x, 50, A, B); out[1] = ('C', (x + A, 50 + B * g['Gq1']), (x + A * g['Gq2'], 50 + B), (x, 50 + B))
    return [('add', [out, inn]), ('sub', [poly(ext(uo, ui, 1.6), ext(ui, uo, 2.5), (c + 90, 50 + g['Gbt']), (c + 8, 50 + g['Gbt']))]), ('sub', [rect(r, 20, r + 30, 110)]), ('add', [rect(c + g['Gbl'], 50 + g['Gbt'], r, 50 + g['Gbb'])]), ('add', [rect(c + g['Gs'], 50 + g['Gbt'], r, 100)])]
def L_S(g):
    def edge(n):
        N = [[g[f'S{n}{i}{c}'] for c in 'xytio'] for i in range(7)]; o = []
        for a, b in zip(N[:-1], N[1:]):
            ta, tb = math.radians(a[2]), math.radians(b[2]); o.append(('C', (a[0] + a[4] * math.cos(ta), a[1] + a[4] * math.sin(ta)), (b[0] - b[3] * math.cos(tb), b[1] - b[3] * math.sin(tb)), (b[0], b[1])))
        return (N[0][0], N[0][1]), o
    p, a = edge('a'); q, b = edge('b'); return [('add', [[('M', p)] + a + [('L', q)] + b])]
LET = dict(E=L_E, F=L_F, T=L_T, L=L_L, I=L_I, H=L_H, N=L_N, M=L_M, D=L_D, U=L_U, P=L_P, R=L_R, B=L_B, O=L_O, C=L_C, G=L_G, S=L_S)
S_FREE = [f'S{n}{i}{c}' for n in 'ab' for i in range(7) for c in 'xytio' if not (c == 'i' and i == 0) and not (c == 'o' and i == 6) and not (c == 't' and i in (1, 2, 4, 5))]
USE = dict(E='w ta ma ba Et Em Eb Ey Eym', F='w ta Ft Fm Fy Fym', T='w ta TW', L='w LW Lb', I='w', H='w HW', N='w NW Na Nb Nc Nd', M='w MW Ma Mvy Mc Mfx Mfy', D='w Dx DW Dix DiW Dt Dk Dik', U='w UW Uy Ub Uib Uiy Uk Uik', P='w Px PW Pt Pib Pb PiW Pix Pk Pik',
 R='w Rx RW Rt Rib Rb RiW Rix Rk Rik La Lbx Lc Lcy Ld', B='w Bx BW Bt Bib BiW Bix Bb B2x B2W B2t B2ib B2iW B2ix B2y Bk Bik', O='Ox Oy Oix Oiy', C='Ox Oy Oix Oiy Cuox Cuoy Cuix Cuiy Clox Cloy Clix Cliy', G='Ox Oy Oix Oiy Cuox Cuoy Cuix Cuiy Gbt Gbb Gbl Gr Gs Gk1 Gk2 Gq1 Gq2', S=' '.join(S_FREE))

# ── 小徽记：中心在 (0,0)，圆心距一半 = a；返回同样的操作 ──
M0 = dict(a=1., R=.675, t=.305, plus=.27, pt=.165, minus=.245, mt=.165, stub=.36, cut=139., bx=.02)
def arcpath(cx, cy, r, a0, a1):
    n = max(1, math.ceil(abs(a1 - a0) / (math.pi / 3))); d = (a1 - a0) / n; k = 4 / 3 * math.tan(d / 4); o = []
    for i in range(n):
        s, e = a0 + d * i, a0 + d * (i + 1); o.append(('C', (cx + r * (math.cos(s) - k * math.sin(s)), cy + r * (math.sin(s) + k * math.cos(s))), (cx + r * (math.cos(e) + k * math.sin(e)), cy + r * (math.sin(e) - k * math.cos(e))), (cx + r * math.cos(e), cy + r * math.sin(e))))
    return o
def bar1(p, q, t):
    """只有 q 那头是圆头"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy * t / 2, ux * t / 2; h = math.atan2(uy, ux)
    return [('M', (p[0] + nx, p[1] + ny)), ('L', (q[0] + nx, q[1] + ny))] + arcpath(q[0], q[1], t / 2, h + math.pi / 2, h - math.pi / 2) + [('L', (p[0] - nx, p[1] - ny))]
def band1(cx, cy, r, t, a0, a1):
    """圆弧带，a0 那头是圆头；a1 > a0"""
    o, i = r + t / 2, r - t / 2; x, y = cx + r * math.cos(a0), cy + r * math.sin(a0)
    return [('M', (cx + i * math.cos(a0), cy + i * math.sin(a0)))] + arcpath(x, y, t / 2, a0 + math.pi, a0 + 2 * math.pi) + arcpath(cx, cy, o, a0, a1) + [('L', (cx + i * math.cos(a1), cy + i * math.sin(a1)))] + arcpath(cx, cy, i, a1, a0)
def bar(p, q, t, rnd, trim=0):
    """一条有厚度的线段，圆头或平头"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1e-9; ux, uy = dx / L, dy / L; nx, ny = -uy * t / 2, ux * t / 2; h = math.atan2(uy, ux)
    if not rnd: return poly((p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny))
    return [('M', (p[0] + nx, p[1] + ny))] + [('L', (q[0] + nx, q[1] + ny))] + arcpath(q[0], q[1], t / 2, h + math.pi / 2, h - math.pi / 2) + [('L', (p[0] - nx, p[1] - ny))] + arcpath(p[0], p[1], t / 2, h - math.pi / 2, h - 3 * math.pi / 2)
def band(cx, cy, r, t, a0, a1):
    """圆弧带，平头；a0→a1 逆着算都行"""
    o, i = r + t / 2, r - t / 2; P = (cx + o * math.cos(a0), cy + o * math.sin(a0)); Q = (cx + i * math.cos(a1), cy + i * math.sin(a1)); return [('M', P)] + arcpath(cx, cy, o, a0, a1) + [('L', Q)] + arcpath(cx, cy, i, a1, a0)
def emblem(m, rnd):
    a, R, t = m['a'], m['R'], m['t']; th = math.asin(min(.999, R / a)); L = math.sqrt(a * a - R * R); c, s = math.cos(th), math.sin(th); lx, ux = -a, a
    # 左圆切点在 ±(90°-θ) 方向；右圆同理
    phi = math.pi / 2 - th; A = []; f = R * 0
    A.append(band(lx, 0, R, t, phi - .001, 2 * math.pi - phi + .001)); cut = math.radians(m['cut']); A.append((band1 if rnd else band)(ux, 0, R, t, -cut, math.pi - phi + .001))          # 右圆从断口顺时针绕到左下切点
    pu, pd = (lx + R * math.cos(phi), -R * math.sin(phi)), (lx + R * math.cos(phi), R * math.sin(phi)); q = (ux - R * math.cos(phi), R * math.sin(phi)); A.append(bar(pu, q, t, False)); st = m['stub']; A.append(bar1(pd, (st * c, -st * s), t) if rnd else bar(pd, (st * c, -st * s), t, False))
    p, pt = m['plus'], m['pt']; A.append(bar((lx + m['bx'] - p, 0), (lx + m['bx'] + p, 0), pt, rnd)); A.append(bar((lx + m['bx'], -p), (lx + m['bx'], p), pt, rnd)); A.append(bar((ux - m['bx'] - m['minus'], 0), (ux - m['bx'] + m['minus'], 0), m['mt'], rnd)); return [('add', [x]) for x in A]

def tf(ops, s, tx, ty, rot=0):
    c, n = math.cos(rot) * s, math.sin(rot) * s; F = lambda p: (p[0] * c - p[1] * n + tx, p[0] * n + p[1] * c + ty); return [(o, [[(q[0], *[F(p) for p in q[1:]]) for q in k] for k in C]) for o, C in ops]

# ── 光栅化 ──
import numpy as np, cv2
_T = np.linspace(0, 1, 13)[1:]; _B = np.stack([(1 - _T) ** 3, 3 * _T * (1 - _T) ** 2, 3 * _T ** 2 * (1 - _T), _T ** 3], 1)
def flat(c):
    o = []
    for q in c:
        if q[0] in 'ML': o.append(np.array([q[1]], float)); last = q[1]
        else: o.append(_B @ np.array([last, *q[1:]], float)); last = q[3]
    return np.concatenate(o)
def raster(groups, W, H, ss=4):
    """groups：几组操作，组内有先后，组之间取并集。返回 0～1 覆盖率"""
    out = np.zeros((H * ss, W * ss), np.uint8)
    for ops in groups:
        a = np.zeros_like(out)
        for o, C in ops:
            P = [np.round((flat(c) * ss - .5) * 256).astype(np.int32) for c in C]; b = np.zeros_like(out) if len(P) > 1 else a; cv2.fillPoly(b, P, (255 if o == 'add' else 0) if b is a else 255, cv2.LINE_8, 8)
            if b is not a: a = np.where(b > 0, 255 if o == 'add' else 0, a).astype(np.uint8)
        out |= a
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
