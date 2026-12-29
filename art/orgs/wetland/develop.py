"""把 night.py 分开拍的七张冲洗成画：贴着水的雾、光晕、四角沉下去，还是七张线性的；相加再做色调就是成图。
2026-12-29 起不再上笔触：原来的笔触是在半尺寸的小图上算好再放大的，把树皮抹成竖条、边上起锯齿，看着像油画。
用法：art/r.sh art/orgs/wetland/develop.py 文件夹 [--tall] [--out 图.png] [--lit far,ty,…]"""
import sys, pathlib, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
A = sys.argv; D = pathlib.Path(A[1]); opt = lambda k, d: A[A.index(k) + 1] if k in A else d
TALL = '--tall' in sys.argv; SIZE, LEFT, HY = ((940, 1180), -60, 330.) if TALL else ((1600, 900), -80, 262.); F, EYE = 1931., 4.07
V = dict(glow=(400, 175, 330, 210), centre=(410, 600, 700)) if TALL else dict(glow=(640, 150, 560, 210), centre=(690, 460, 960))
G = ['base', 'far', 'ty', 'mg', 'la', 'si', 'ek']; LAMP = ['far', 'ty', 'mg', 'la']; COLD = ['si', 'ek']
lin = lambda c: np.array([((int(c[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)], np.float32)
seen = lambda c: -np.log(1 - np.clip((lin(c) - .003) / .98, 0, .99))          # 屏幕上想看到的颜色 → 冲洗之前该有多亮
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blur(x, s):
    """大半径的先缩小再糊，快很多，看不出差别"""
    q = int(max(1, s // 6)); 
    if q == 1: return cv2.GaussianBlur(x, (0, 0), s)
    h, w = x.shape[:2]; y = cv2.resize(x, (max(1, w // q), max(1, h // q)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(y, (0, 0), s / q), (w, h), interpolation=cv2.INTER_CUBIC)
def tone(L):
    """线性 → 屏幕。暗部留一点，亮部慢慢收"""
    x = np.maximum(L, 0); y = 1 - np.exp(-x * 1.0); y = y * .98 + .003; return np.clip(np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-6) ** (1 / 2.4) - .055), 0, 1)
def cloud(seed, n=512):
    """一张接得上头尾的雾团，0～1"""
    r = np.random.default_rng(seed); t = np.zeros((n, n), np.float32); a = 1.
    for c in (4, 8, 16, 32, 64): g = r.uniform(-1, 1, (c, c)).astype(np.float32); g = np.pad(g, 2, 'wrap'); m = n // c; t += a * cv2.resize(g, None, fx=m, fy=m, interpolation=cv2.INTER_CUBIC)[2 * m:-2 * m, 2 * m:-2 * m]; a *= .56
    return (t - t.min()) / (t.max() - t.min())
def mist(d, X, Y):
    """贴着水的雾：从近到远插 26 层薄片，每一层只在水面往上一两米里有，一团一团的；被船和树挡住的地方自然断开。返回遮住多少"""
    s = 2; h, w = d.shape; x, y, z = X[::s, ::s], Y[::s, ::s], d[::s, ::s]; clear = np.ones_like(z); r = np.random.default_rng(4); C = cloud(6)
    for e in np.geomspace(15., 135., 26):
        up = EYE - (y - HY) * e / F; side = (x - 720) * e / F; tall = .55 + .016 * e; q = cv2.remap(C, ((side / 34. + r.uniform(0, 1)) % 1 * 511).astype(np.float32), ((np.maximum(up, 0) / 9. + r.uniform(0, 1)) % 1 * 511).astype(np.float32), cv2.INTER_LINEAR)
        thick = np.exp(-np.maximum(up, 0) / tall) * ramp(up, -.02, .30) * ramp(q, .44, .78) * (.050 + .120 * ramp(e, 20, 80)) * ramp(z - e, 0, 1.2 + .05 * e); clear *= 1 - thick
    return cv2.resize(blur(1 - clear, 1.5 * w / s / SIZE[0]), (w, h), interpolation=cv2.INTER_LINEAR)
def layers():
    Z = np.load(D / 'base.npz'); d = np.minimum(Z['Depth'], 900.); idx = np.round(Z['Object Index']).astype(np.uint8); rune = np.clip(Z['rune'], 0, 1) if 'rune' in Z else np.zeros_like(d); h, w = d.shape; k = w / SIZE[0]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = xx / k + LEFT, yy / k          # 设计卡里的像素
    fog = mist(d, X, Y)[..., None]; g = (np.exp(-((X - V['glow'][0]) / (V['glow'][2] * 1.25)) ** 2) * (.45 + .55 * np.exp(-((Y - HY) / 330) ** 2)))[..., None]; air = seen('#33454a') * (1 - g) + seen('#6c7f8c') * g; edge = (1 - .46 * np.clip(((X - V['centre'][0]) / V['centre'][2]) ** 2 + np.maximum((Y - V['centre'][1]) / 600, 0) ** 2 * .9 + np.maximum((V['centre'][1] - 230 - Y) / 520, 0) ** 2 * .6, 0, 1))[..., None]
    def one(g):
        c = np.maximum(np.load(D / f'{g}.npz')['Combined'][..., :3], 0); c = np.minimum(c, 6.) if g != 'base' else c; c = c if c.shape[:2] == (h, w) else np.maximum(cv2.resize(c, (w, h), interpolation=cv2.INTER_CUBIC), 0)
        c = c * (1 - .42 * rune[..., None])          # 刀口再压深一点：缩到网页大小时细的那几笔才认得出
        if g == 'base': c = c * (1 - fog) + air * fog; c = c + blur(c, 30 * k) * .06
        else: c = c * (1 - fog * .8) * (.62 if g in LAMP else .8); src = np.minimum(c, 4.); c = c + blur(src, 5 * k) * .16 + blur(src, 20 * k) * .20 + blur(src, 80 * k) * (.34 if g in LAMP else .10) * (.6 + 1.6 * fog)          # 灯把身边的雾照亮
        return (c * edge).astype(np.float32)
    with ThreadPoolExecutor(7) as T: L = dict(zip(G, T.map(lambda g: one(g) if (D / f'{g}.npz').exists() else np.zeros((h, w, 3), np.float32), G)))
    return L, idx, d, (X, Y, k), rune
def compose(L, lit=None): return sum(L[g] * (1 if g == 'base' or lit is None or g in lit else 0) for g in G)
if __name__ == '__main__':
    L, idx, d, (X, Y, k), rune = layers(); lit = opt('--lit', None); I = tone(compose(L, lit.split(',') if lit is not None else None)); cv2.imwrite(opt('--out', str(D / 'look.png')), (I[..., ::-1] * 255 + .5).astype(np.uint8))
