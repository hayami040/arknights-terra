"""树皮、船板的料子：都是算出来的，没有用官方图的像素。颜色存图，高低存成米，night.py 拿去把树干真的顶出沟来。
两列密文也在这里刻：V 形的刀口，起笔宽、收笔尖，切断树皮的沟，露出里面发灰的木头。
用法：art/r.sh art/orgs/wetland/bark.py [近树] [远树] [船板]      什么都不写就是全部
产物：out/orgs/wetland/tex/"""
import math, pathlib, sys
import cv2, numpy as np
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import runes
OUT = HERE.parents[2] / 'out/orgs/wetland/tex'; OUT.mkdir(parents=True, exist_ok=True)
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
mix = lambda a, b, m: a + (b - a) * np.asarray(m, np.float32)[..., None]
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def fbm(h, w, cell, seed, o=5, gain=.5, thin=1.):
    """平滑的随机花纹，大约 -1～1；cell 是一个起伏竖着多少像素，thin 小于 1 就横向压窄，成竖条"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for k in range(o):
        cx, cy = max(cell * thin / 2 ** k, 1.), max(cell / 2 ** k, 1.); g = r.uniform(-1, 1, (int(h / cy) + 4, int(w / cx) + 4)).astype(np.float32)
        M = np.array([[cx, 0, -cx * r.uniform(.5, 1.5)], [0, cy, -cy * r.uniform(.5, 1.5)]], np.float32); out += a * cv2.warpAffine(g, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); t += a * a; a *= gain
    return out / math.sqrt(t) * 1.75
def plates(u, z, seed):
    """一块块树皮：到最近两块中心的距离差（边上是 0），和这一块自己的随机数"""
    r = np.random.default_rng(seed); a0, a1, b0, b1 = int(u.min()) - 2, int(u.max()) + 3, int(z.min()) - 2, int(z.max()) + 3; A, B = np.meshgrid(np.arange(a0, a1), np.arange(b0, b1)); p = np.c_[(A + .5 * (B % 2) + r.uniform(-.38, .38, A.shape)).ravel(), (B + r.uniform(-.42, .42, A.shape)).ravel()]
    d, i = cKDTree(p).query(np.c_[u.ravel(), z.ravel()], k=2, workers=-1); return (d[:, 1] - d[:, 0]).reshape(u.shape).astype(np.float32), r.uniform(0, 1, len(p))[i[:, 0]].reshape(u.shape).astype(np.float32)
def bark(wide, tall, ppu, seed, size=(.085, .50), deep=.030, twist=.05, keep=None, pale=1.):
    """size 是一块树皮多宽多高，deep 是沟多深（米）。第 0 行是最高处。keep 是 0～1 的图：这里的老皮被削掉了，露出底下平一些的一层，字刻在上面。pale 是地衣多不多"""
    w, h = round(wide * ppu), round(tall * ppu); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, z = (xx + .5) / ppu - wide / 2, tall - (yy + .5) / ppu; pw, ph = size; f = lambda cell, s, o=5, gain=.5, thin=1.: fbm(h, w, cell * ppu, seed + s, o, gain, thin)
    slow, fine, grit = f(ph * 2.2, 1, 4, .5, .35), f(ph * .16, 2, 4, .6, .5), f(ph * .03, 3, 2, .7); fibre = f(ph * .9, 4, 5, .68, .045); u = x + twist * z + pw * (.55 * slow + .16 * fine); zz = z + ph * .10 * f(ph * .5, 5, 3)
    e, r1 = plates(u / pw, zz / ph, seed + 11); e2, r2 = plates(u / pw / .40 + 7, zz / ph / .27, seed + 12)
    deepness = .62 + .38 * step(-.9, .9, f(ph * 1.6, 6, 3, .5, .5)); 
    bare = 0. if keep is None else step(.40, .56, keep + .46 * (r1 - .5) + .30 * (r2 - .5) * (keep < .93) + .13 * fine + .06 * fibre + .10 * slow)          # 削的时候是一块一块掉的，边不齐
    ditch = (1 - step(.03, .46, e + .07 * fine + .05 * fibre)) * deepness; small = (1 - step(.02, .30, e2 + .08 * fine)) * step(.12, .55, e) * (.45 + .55 * step(-.6, .8, f(ph * .8, 7, 3)))
    n = f(ph * .34, 8, 4, .55, .42) * 2.1 + r1 * 3; t = np.floor(n) + step(0, .16, n - np.floor(n)); flake = t - G(t, ph * .10 * ppu)          # 一层层翘起来的皮：边上是硬的一道坎
    H = deep * (1 - ditch) * (.80 + .20 * r1) - deep * .26 * small + deep * .11 * np.clip(flake, -1.4, 1.4) * (1 - ditch) + deep * .10 * fibre + deep * .035 * grit + deep * .05 * fine
    if keep is not None: under = deep * (.50 + .050 * fibre + .030 * fine + .10 * slow - .10 * ditch); lip = np.clip(1 - np.abs(bare - .5) * 2.4, 0, 1); H = H * (1 - bare) + under * bare + deep * .10 * lip
    top = step(.35, .95, 1 - ditch); lit = np.clip(H / deep, 0, 1.3)
    C = mix(hx('#17130f'), hx('#4a4036'), step(.10, .72, lit)); C = mix(C, hx('#6d6455'), step(.72, 1.10, lit + .10 * fibre) * .85); C = C * (1 + (.16 * fibre + .10 * fine + .10 * grit + .30 * (r1 - .5) * top + .12 * (r2 - .5))[..., None]); C = mix(C, hx('#5d4534'), step(.1, .9, small) * .45 + step(.4, 1.3, -flake) * .35)          # 翘皮底下露出发红的新皮
    grey = step(.15, 1.25, f(ph * .9, 21, 5, .6) + .35 * fine) * top * step(.5, .95, lit); C = mix(C, hx('#77796d') * (1 + .12 * grit[..., None]), grey * .50 * pale)          # 向外的面上一层灰白的地衣
    spots = step(1.05, 1.5, f(ph * .13, 22, 3, .6) + .55 * f(ph * 1.2, 23, 3)) * top; C = mix(C, hx('#949c88') * (1 + .10 * grit[..., None]), spots * .5 * pale); C = C if keep is None else mix(C, mix(hx('#5f4f3d'), hx('#83735b'), step(-1.1, 1.2, fibre + .5 * slow)) * (1 + (.10 * fine + .06 * grit)[..., None]), bare * .92); H = H + deep * .05 * spots
    return H.astype(np.float32), np.clip(C, 0, 1).astype(np.float32), x, z, dict(fine=fine, grit=grit, fibre=fibre, f=f, ditch=ditch)
def moss(H, C, x, z, q, up, side, ppu, deep):
    """青苔从根往上爬，朝背光那边爬得高；顺着沟长，有绒"""
    f = q['f']; m = step(-.15, .55, up - z + side + .55 * f(deep * 14, 31, 5, .6) * up + .20 * q['fine'] * up); m = m * step(.05, .8, .55 + .5 * f(deep * 5, 32, 4, .65) + .3 * q['ditch']); fuzz = f(deep * .8, 33, 3, .8); g = mix(hx('#273018'), hx('#4f5a2c'), step(-.8, 1.2, fuzz + .5 * q['fine'])); return H + deep * m * (.20 + .13 * fuzz), mix(C, g, m * .88), m
def save(name, H, C, extra=None):
    np.save(OUT / f'{name}_高.npy', H.astype(np.float32)); cv2.imwrite(str(OUT / f'{name}_色.png'), (np.clip(C[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)); lo, hi = float(H.min()), float(H.max()); cv2.imwrite(str(OUT / f'{name}_高.png'), ((H - lo) / (hi - lo) * 65535).astype(np.uint16)); 
    if extra is not None: cv2.imwrite(str(OUT / f'{name}_湿.png'), (np.clip(extra, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8))
    print(name, H.shape[::-1], '高低差', round(hi - lo, 4), flush=True)

# ---------- 近处刻着密文的那棵 ----------
NEAR = dict(wide=2.36, tall=7.1, ppu=360, r=.67)          # 展开的皮多宽多高（米），一米多少像素，树干半径；night.py 照它搭
def cut(shape, x, z, columns, size, px):
    """刀口：每一笔先按半厘米取点，每点有自己的半宽。返回离刀心多近（1 在刀心，0 在边上）和离边多远"""
    P, R, N = [], [], []; rnd = np.random.default_rng(5)
    for text, cx in columns:
        for n, q in runes.column(text, cx / px, 118, size / px):
            q = np.asarray(q, np.float64) * px; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = s[-1]
            if L < 1e-6: continue
            m = max(6, int(L / .0022)); t = np.linspace(0, 1, m); pts = np.c_[np.interp(t * L, s, q[:, 0]), np.interp(t * L, s, q[:, 1])]; ends = rnd.uniform(.55, .85), rnd.uniform(.18, .45); wide = .0225 * rnd.uniform(.90, 1.12) * (1 - (1 - ends[0]) * np.exp(-t * L / .010) - (1 - ends[1]) * np.exp(-(1 - t) * L / .022)); d = np.gradient(pts, axis=0); nrm = np.c_[-d[:, 1], d[:, 0]] / np.maximum(np.hypot(*d.T), 1e-9)[:, None]; pts += nrm * (.0012 * np.sin(t * rnd.uniform(5, 11) + rnd.uniform(0, 6)))[:, None]
            P.append(pts); R.append(wide); N.append(np.full(m, n))
    P, R = np.concatenate(P), np.concatenate(R); y = NEAR['down'](z); d, i = cKDTree(P).query(np.c_[x.ravel(), y.ravel()], workers=-1, distance_upper_bound=.09); ok = np.isfinite(d); w = np.where(ok, R[np.minimum(i, len(R) - 1)], .01); d = np.where(ok, d, 9.); return (1 - d / w).reshape(shape).astype(np.float32), (d - w).reshape(shape).astype(np.float32)
def near(tall_view):
    """密文在画面上的位置和原来一样：横窗两列中心在 72、120，竖窗 32、76（设计单位）；这里倒推回树皮上"""
    v = dict(cx=40, base=662, runes=(32, 76, 22), hy=330) if tall_view else dict(cx=99, base=640, runes=(72, 120, 21), hy=262); F, EYE = 1931., 4.07; d = F * EYE / (v['base'] - v['hy']); px = d / F; r = NEAR['r'] * (1. if not tall_view else 142 / 136 * (EYE / (662 - 330)) / (EYE / (640 - 262))); wide = NEAR['wide'] * r / NEAR['r']; dd = d - r; q = dd / F
    NEAR['down'] = lambda z: (v['hy'] + (EYE - z) / q) * q          # 树皮上的高度 → 画面往下多少（折成米）
    col = [(t, math.asin((x - v['cx']) * q / r) * r) for t, x in zip(runes.LINES, v['runes'][:2])]; tall = EYE + v['hy'] * q * 1.06 + .6; tall = max(tall, 7.1); ppu = NEAR['ppu']
    w, h = round(wide * ppu), round(tall * ppu); xx = (np.arange(w) + .5) / ppu - wide / 2; zz = tall - (np.arange(h) + .5) / ppu; X, Z = np.meshgrid(xx, zz); keep = np.zeros((h, w), np.float32); dn = NEAR['down'](Z) / q
    for _, c in col: keep = np.maximum(keep, np.exp(-((X - c) / .178) ** 4) * step(84, 112, dn) * (1 - step(552, 584, dn)))
    H, C, x, z, k = bark(wide, tall, ppu, 40, (.092, .56), .034, .035, keep.astype(np.float32)); H, C, m = moss(H, C, x, z, k, .62, .55 * step(-.1, -1., x) + .10, ppu, .034)
    g, off = cut(H.shape, x, z, col, v['runes'][2] * q, q); ragged = .10 * k['fine'] + .10 * k['fibre']; inside = step(-.02, .10, g + ragged * .7); flat = G(H, .020 * ppu); floor = flat - .0270 * np.clip(g + ragged * .35, 0, 1) ** .85 + .0011 * k['fibre'] + .0006 * k['grit']; H = H * (1 - inside) + np.minimum(H + .001, floor) * inside; burr = np.exp(-((off - .0035) / .0035) ** 2) * step(-1.4, .9, k['fine'] + k['fibre']); H = H + .0026 * burr
    depth = np.clip(g, 0, 1); wood = mix(hx('#b3a78f'), hx('#4a3d30'), step(.12, .62, depth + .10 * k['fibre'])); wood = mix(wood, hx('#16110d'), step(.45, .85, depth + .10 * k['fine']) * .9); wood = wood * (1 + (.12 * k['fibre'] + .08 * k['grit'])[..., None]); wood = mix(wood, hx('#59633f'), step(.9, 1.6, k['f'](.16, 51, 4) + .4 * depth) * .5); C = mix(C, wood, inside); C = mix(C, hx('#8d8370'), burr * (1 - inside) * .42)          # 刀口两壁露出发灰的木头，最深处积了泥，有几处长了青苔
    wet = 1 - step(.10, .42, z + .06 * k['fine'] + .05 * k['fibre']); line = np.exp(-((z - .30 - .03 * k['fine']) / .035) ** 2); C = C * (1 - .55 * wet)[..., None]; C = mix(C, hx('#7d7663'), line * .30)          # 水浸过的一截发黑，上沿一道干掉的泥线
    save('近树竖' if tall_view else '近树横', H, C, np.stack([wet, inside * (1 - .3 * depth), m], -1))
def far():
    """远处那一片大树：一张 24×48 米的皮，每棵树从不同地方取"""
    for i, seed in enumerate((70, 80)):
        H, C, x, z, k = bark(24, 52, 40, seed, (1.05, 9.5), .34, .03, None, .38); H, C, m = moss(H, C, x, z, k, 5.5, 1.2, 40, .30); wet = np.zeros_like(H); save(f'远树{i}', H, C, np.stack([wet, wet, m], -1))
def board():
    """旧船板：顺着长走的木纹、节疤、裂口、磨白的棱；一格 4×1 米"""
    ppu = 420; w, h = 4 * ppu, ppu; r = np.random.default_rng(9); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx / ppu, yy / ppu; f = lambda cell, s, o=5, gain=.5, thin=1.: fbm(h, w, cell * ppu, 90 + s, o, gain, thin); warp = .040 * f(.30, 1, 4, .5, 5.) + .008 * f(.05, 2, 3, .6, 8.); v = y + warp; bump = np.zeros((h, w), np.float32)
    for _ in range(9): cx, cy, s = r.uniform(0, 4), r.uniform(.05, .95), r.uniform(.012, .026); d = np.hypot((x - cx) / 2.4, y - cy) / s; v = v + s * 1.6 * np.exp(-(d / 2.2) ** 2) * np.sign(y - cy + 1e-6); bump = np.maximum(bump, np.exp(-(d / .8) ** 4))
    ring = np.sin(v * 2 * math.pi * 34 + 2.2 * f(.4, 3, 3, .5, 6.)); fibre = f(.018, 4, 4, .7, 22.); crack = step(1.35, 1.75, f(.030, 5, 3, .6, 26.) + .35 * f(.5, 6, 3)); H = .0011 * ring + .0010 * fibre - .0045 * crack - .0016 * bump + .0016 * f(.10, 7, 3, .5, 3.); C = mix(hx('#5d5346'), hx('#8a7d69'), step(-1.2, 1.2, .8 * ring + .9 * fibre)); C = mix(C, hx('#3a2f25'), np.clip(bump * .8 + crack, 0, 1)); C = mix(C, hx('#474237'), step(-.2, 1.3, f(.35, 8, 4, .55, 2.)) * .6); C = C * (1 + .10 * f(.9, 9, 3, .5, 2.))[..., None]; save('船板', H, C)
if __name__ == '__main__':
    want = sys.argv[1:] or ['近树', '远树', '船板']
    if '近树' in want: near(False); near(True)
    if '远树' in want: far()
    if '船板' in want: board()
