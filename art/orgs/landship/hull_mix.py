"""把船身几路灯合成要用的八张：上、上关、上亮1、上亮2、底、底热、地、合。art/r.sh art/orgs/landship/hull_mix.py [w] [t]    先跑 ship.sh --only 上,底,地,合
倍数都在 MIX 里，改了不用重拍。沙地另外加贴地的扬尘和四周的淡出。"""
import pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parents[3]; IN = R/'out/orgs/landship'
CAM = {'w': (24.8, 17, 507, 1440, 600), 't': (22, 33, 350, 820, 560)}
MIX = {'上': dict(月=1.55, 一=1., 二=1., 常=1.), '上关': dict(月=1.2, 一=.03, 二=.0, 常=.14), '上亮1': dict(月=.85, 一=1.8, 二=.12, 常=.5), '上亮2': dict(月=.85, 一=.10, 二=2.5, 常=.5),
       '底': dict(月=1.5, 橙=1.), '底热': dict(月=1.5, 橙=2.), '合': dict(月=1.55, 一=1., 二=1., 常=1., 橙=1.), '地': dict(月=1.7, 橙=.8)}
def fbm(h, w, cell, seed, octaves=5, stretch=1.):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.
    for i in range(octaves): c = cell/2**i; q = r.random((int(h/c*stretch)+3, int(w/c)+3)).astype(np.float32); o += a*cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC); a *= .5
    return (o-o.min())/(o.max()-o.min())
def field(v, h, w):
    """每个像素落在沙地平面上的船身坐标"""
    A, E, S, W, H = CAM[v]; k = w/W; a, e = np.radians(A), np.radians(E); yy, xx = np.mgrid[:h, :w].astype(np.float32); p = (xx/k-W/2)/S; q = (H/2-yy/k)/S; q = (q-(-.0475-.06)*np.cos(e))/np.sin(e)
    return p*np.cos(a)+q*np.sin(a), -p*np.sin(a)+q*np.cos(a)
step = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def sand(v, im, orange):
    """扬尘：履带脚边一层被橙光照着的薄雾；四周淡出"""
    h, w = im.shape[:2]; X, Y = field(v, h, w); k = w/CAM[v][3]; c = im[..., :3].copy()
    lit = cv2.GaussianBlur(orange[..., :3], (0, 0), 26*k); lit2 = cv2.GaussianBlur(orange[..., :3], (0, 0), 9*k, sigmaY=5*k); n = fbm(h, w, 150*k, 3, 6, 2.6); n2 = fbm(h, w, 60*k, 8, 5, 2.2); c = c*(1-.22*n[..., None])+lit*(1.0*np.clip(n*1.9-.55, 0, 1))[..., None]+lit2*(.45*np.clip(n2*1.9-.7, 0, 1))[..., None]
    d = np.hypot(np.maximum(np.abs(X-.03)-.66, 0)/.40, np.maximum(np.maximum(Y-.36, -.52-Y), 0)/.36); m = 1-step(.12, 1., d+.42*(fbm(h, w, 120*k, 5, 5)-.5)); px = np.mgrid[:h, :w][1]/k; py = np.mgrid[:h, :w][0]/k; W, H = CAM[v][3:]
    if v == 'w': m *= step(170, 330, px)*(1-step(1290, 1400, px))*(1-step(430, 560, py))
    else: m *= step(4, 90, px)*(1-step(W-70, W-4, px))*(1-step(H-150, H-12, py))
    return np.dstack([c*m[..., None], im[..., 3]*m])
def main():
    a = sys.argv[1:]; views = [q for q in a if q in CAM] or list(CAM)
    for v in views:
        for n, g in MIX.items():
            base = n[0]; fs = {q: IN/f'{v}_{base}_{q}.npy' for q in g}
            if not all(f.exists() for f in fs.values()): continue
            L = {q: np.load(f).astype(np.float32) for q, f in fs.items()}; one = next(iter(L.values())); im = np.dstack([sum(L[q][..., :3]*k for q, k in g.items()), np.max([q[..., 3] for q in L.values()], 0)])
            if n == '地': im = sand(v, im, L['橙'])
            np.save(IN/f'{v}_{n}.npy', im.astype(np.float16)); print('合好', v, n)
if __name__ == '__main__': main()
