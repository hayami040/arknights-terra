import sys, json, math, numpy as np, cv2, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from geo import *
from scipy.optimize import least_squares
R = pathlib.Path(__file__).resolve().parents[4] / 'references/near/columbia/rhine-pv'; D = pathlib.Path(__file__).parent
A, B, C_ = '标志_CMPT_STRU_NRG_ORIG.jpg', '标志_ECO_SCIEN_DEF_HRI.jpg', '标志_BSN_ENG_徽记.jpg'
# 名: (图, 裁剪框, 亮字?, 每单位几像素初值, 原点初值, [(字母, x 初值, y 初值)], 挖空矩形, 挖哪几个字母, 徽记中心 x,y, 半距)
Z = 3.2
LG = dict(
 cmpt=(A, (55, 78, 485, 316), 1, 1.141, [('C', -17, 0), ('M', 81, 0), ('P', 189, 0), ('T', 256, 0), ('C', -17, 91.8), ('T', 73, 91.8), ('R', 155, 91.8), ('L', 236, 91.8)], None, [], (52, 140.6), 17.7),
 stru=(A, (725, 125, 1190, 290), 1, 1.39, [('S', 0, 0), ('T', 69, 0), ('R', 152.5, 0), ('U', 228.5, 0)], (150, 38.9, 187.7, 73.5), [2], (154, 56.6), 15.8),
 eco=(B, (75, 120, 505, 300), 1, 1.531, [('E', 0, 0), ('C', 67, 0), ('O', 160.6, 0)], None, [], (125, 49.8), 16.3),
 nrg=(A, (80, 505, 540, 689), 1, 1.597, [('N', 0, 0), ('R', 97.7, 0), ('G', 167.8, 0)], (95, 38.4, 185, 73), [1], (127.6, 55.7), 16.3),
 orig=(A, (690, 525, 1170, 700), 1, 1.484, [('O', 0, 0), ('R', 105.5, 0), ('I', 186, 0), ('G', 208, 0)], (139.4, 39.2, 210, 73.5), [1, 2], (175, 55.3), 16.2),
 scien=(B, (647, 120, 1185, 284), 1, 1.42, [('S', 0, 0), ('C', 76, 0), ('I', 175, 0), ('E', 204, 0), ('N', 282, 0)], None, [], (139, 48.3), 16.3),
 de=(B, (75, 485, 565, 703), 0, 1.853, [('D', 0, 0), ('E', 97.8, 0), ('F', 178.4, 0)], (90, 32.2, 160, 67.5), [1], (132, 50.5), 16.5),
 hri=(B, (705, 475, 1105, 683), 0, 1.866, [('H', 0, 0), ('R', 93.8, 0), ('I', 175, 0)], (-5, 31, 35, 66.5), [0], (30.5, 49.5), 16.4),
 bsn=(C_, (40, 120, 545, 349), 0, 1.98, [('B', 0, 0), ('S', 74.5, 0), ('N', 152.3, 0)], (172, 33.2, 245, 69.7), [2], (210.5, 52.6), 16.5),
 eng=(C_, (694, 190, 1210, 397), 1, 1.99, [('E', 0, 0), ('N', 78, 0), ('G', 162, 0)], (98.5, 32, 170, 67.5), [1], (134, 51), 16.4))
ORG = dict(cmpt=(75, 89), stru=(736, 139), eco=(90, 135), nrg=(97, 520), orig=(702, 540), scien=(654, 135), de=(93, 504), hri=(722, 493), bsn=(54, 139), eng=(704, 238))
IM = {}
def ink(n, q=None):
    f, box, lit = LG[n][:3]
    if f not in IM: IM[f] = cv2.imdecode(np.fromfile(str(R / f), np.uint8), 1).astype(np.float32)
    x0, y0, x1, y1 = box; c = IM[f][y0:y1, x0:x1]; g = c[..., 2] if n == 'bsn' else c.mean(-1)
    if lit: bg, fg = np.median(g[g < 120]), 253.; v = (g - bg) / (fg - bg); v = np.where(v < .38, v * .12, v)
    else: v = (238 - g) / 236; v = np.where(v < .16, 0, v)
    return np.clip(v, 0, 1)
def build(n, g, p):
    """返回 (字母组, 徽记组)，单位坐标"""
    letters, cut, who = LG[n][4:7]; grp = []
    if cut: cut = [p[f'cut{i}'] for i in range(4)]
    for i, (c, _, _) in enumerate(letters):
        ops = LET[c](g)
        if i in who: ops = ops + [('sub', [rect(*cut)])]
        if c == 'E' and n == 'de': ops = [o for j, o in enumerate(ops) if j != 2]
        # 挖空是按整块标志的坐标写的，字母自己有偏移：先偏移再挖
        base = tf([o for o in ops if o[1] != [rect(*cut)]] if cut else ops, 1, p[f'x{i}'], p[f'y{i}']); grp.append(base + ([('sub', [rect(*cut)])] if i in who else []))
    m = {k: p['m_' + k] for k in M0}; m['a'] = 1.; grp.append(tf(emblem(m, False), p['es'], p['ex'], p['ey'])); return grp
def start(n):
    f, box, lit, s, letters, cut, who, e, ea = LG[n]; p = dict(s=s, tx=ORG[n][0] - box[0], ty=ORG[n][1] - box[1], rot=math.radians(-3.4) if n == 'eng' else 0., blur=1.0, ex=e[0], ey=e[1], es=ea, gam=1.)
    for i, (_, x, y) in enumerate(letters): p[f'x{i}'] = x; p[f'y{i}'] = y
    for i, v in enumerate(cut or []): p[f'cut{i}'] = v
    for k, v in M0.items(): p['m_' + k] = v
    return p
def render(n, g, p, blur=True):
    x0, y0, x1, y1 = LG[n][1]; r = raster([tf(q, p['s'], p['tx'], p['ty'], p['rot']) for q in build(n, g, p)], x1 - x0, y1 - y0); return cv2.GaussianBlur(r, (0, 0), max(.3, p['blur'])) if blur else r
def solve(n, g, p, gk, pk, it=12, w=None, reg=.02):
    """gk、pk：放开哪些参数。带一点往初值拉的力，没有约束的参数不乱跑"""
    T = ink(n); W = np.ones_like(T) if w is None else w; v0 = np.array([g[k] for k in gk] + [p[k] for k in pk], float); sc = np.array([.05 if k[-1] == 'k' or k in ('Gk1', 'Gk2', 'Gq1', 'Gq2') else .4 for k in gk] + [dict(s=.002, rot=.002, blur=.1, gam=.1, m_cut=3., m_stub=.05).get(k, .02 if k.startswith('m_') else .4) for k in pk])
    def un(v): u = v0 + v * sc; return {**g, **dict(zip(gk, u))}, {**p, **dict(zip(pk, u[len(gk):]))}
    def f(v): a, b = un(v); return np.concatenate([((render(n, a, b) - T ** b.get('gam', 1.)) * W).ravel(), v * reg])
    r = least_squares(f, np.zeros(len(v0)), diff_step=None, jac=lambda v: np.stack([(f(v + e) - f(v - e)) / .8 for e in np.eye(len(v0)) * .4], 1), loss='soft_l1', f_scale=.15, max_nfev=it, method='trf'); return un(r.x)
def edge_err(n, g, p):
    """两边都取 0.5 等高线，量矢量边缘到原图边缘的距离（截图像素）"""
    T = ink(n) ** p.get('gam', 1.); r = render(n, g, p); k = 6
    def cont(a): a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); return (a > .5).astype(np.uint8)
    a, b = cont(T), cont(r); ea = cv2.morphologyEx(a, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); eb = cv2.morphologyEx(b, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); da, db = cv2.distanceTransform(1 - ea, 2, 5) / k, cv2.distanceTransform(1 - eb, 2, 5) / k; u, v = da[eb > 0], db[ea > 0]; return u, v, a, b, da, db
