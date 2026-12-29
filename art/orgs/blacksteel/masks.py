"""渲染要用的遮罩：墙上磨损的 BS。用法：art/r.sh art/orgs/blacksteel/masks.py"""
import sys, pathlib, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from logo import mark
D = pathlib.Path(__file__).parent/'out'; k = 5
im = np.zeros((2550, 2550), np.uint8); cv2.fillPoly(im, [np.round(c*k*16).astype(np.int32) for c in mark().poly()], 255, cv2.LINE_AA, 4); im = im[96*k-3:346*k+8, 40*k-5:468*k+5].astype(np.float32)/255
r = np.random.default_rng(7); h, w = im.shape
def n(s): return cv2.resize(r.random((max(2, h//s), max(2, w//s))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
wear = .5*n(90)+.3*n(28)+.2*n(7); wear = np.clip((wear-.16)*8, 0, 1); scr = np.ones_like(im)
for _ in range(46):
    x, y, a, l = r.uniform(0, w), r.uniform(0, h), r.normal(1.2, .5), r.uniform(60, 420); cv2.line(scr, (int(x), int(y)), (int(x+l*np.cos(a)), int(y+l*np.sin(a))), float(r.uniform(.1, .6)), int(r.integers(1, 4)), cv2.LINE_AA)
o = im*(.6+.4*wear)*scr; cv2.imwrite(str(D/'bs.png'), (o*255).astype(np.uint8)); print(o.shape)
