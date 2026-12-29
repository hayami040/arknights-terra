import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from fit import *
BK = str(__import__('pathlib').Path(__file__).resolve().parents[4] / 'references/near/dadi-xunlv/pages') + '/'
def tone(g): lo, hi = np.percentile(g, 3), np.percentile(g, 75); return np.clip((hi - g) / (hi - lo), 0, 1)
def lsq(draw, T, v0, sc, reg=.004, it=30):
    v0, sc = np.array(v0, float), np.array(sc, float); f = lambda v: np.concatenate([(draw(v0 + v * sc) - T).ravel(), v * reg])
    r = least_squares(f, np.zeros(len(v0)), jac=lambda v: np.stack([(f(v + e) - f(v - e)) / .8 for e in np.eye(len(v0)) * .4], 1), loss='soft_l1', f_scale=.15, max_nfev=it); return v0 + r.x * sc
def dist(T, r, k=6):
    c = lambda a: (cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) > .5).astype(np.uint8); E = lambda b: cv2.morphologyEx(b, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); ea, eb = E(c(T)), E(c(r)); return cv2.distanceTransform(1 - ea, 2, 5)[eb > 0] / k, cv2.distanceTransform(1 - eb, 2, 5)[ea > 0] / k
im3 = cv2.imdecode(np.fromfile(BK + '6_003.jpg', np.uint8), 1).astype(np.float32).mean(-1)
# ── 徽记 ──
EB = (1235, 325, 1630, 512); TE = tone(im3[EB[1]:EB[3], EB[0]:EB[2]])
EK = ['a', 'cx', 'cy', 'R', 't', 'plus', 'pt', 'minus', 'mt', 'stub', 'cut', 'bx', 'blur', 'px']
def em_ops(v):
    q = dict(zip(EK, v)); m = {k: q[k] for k in ('R', 't', 'plus', 'pt', 'minus', 'mt', 'stub', 'bx')}; m['a'] = 1; m['cut'] = q['cut']; return emblem(m, True), q
def em_draw(v): o, q = em_ops(v); return cv2.GaussianBlur(raster([tf(o, q['a'], q['cx'], q['cy'])], TE.shape[1], TE.shape[0]), (0, 0), max(.3, q['blur']))
v0 = [411 / 4, 842 / 4 + 1220 - EB[0], 438 / 4 + 310 - EB[1], .674, .324, .2, .16, .175, .155, .24, 130, 0., .8, 0]; sc = [.4, .4, .4, .01, .01, .01, .01, .01, .01, .02, 1.5, .01, .1, .01]
if __name__ == '__main__':
    v = lsq(em_draw, TE, v0, sc); u, w = dist(TE, em_draw(v)); print('徽记', dict(zip(EK, np.round(v, 3))), 'err', round(u.max(), 2), round(np.percentile(u, 99), 2), round(u.mean(), 2), round(w.max(), 2)); json.dump(dict(zip(EK, v)), open(D / 'emblem.json', 'w'))
    o, q = em_ops(v); z = 4; r = raster([tf(o, q['a'] * z, q['cx'] * z, q['cy'] * z)], TE.shape[1] * z, TE.shape[0] * z); s = cv2.cvtColor((255 - cv2.resize(TE, None, fx=z, fy=z, interpolation=2).clip(0, 1) * 200).astype(np.uint8), 8); s[cv2.morphologyEx((r > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0] = (40, 40, 255); cv2.imwrite(str(D / 's_emb.png'), s)
