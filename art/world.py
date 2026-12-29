"""造地形：海岸、龙脊、五处地貌。输出 out/world.npz。用法：R world.py [--res 0.25]"""
import json, sys, pathlib, numpy as np
from scipy import ndimage as N
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; L = json.load(open(HERE / 'layout.json'))
res = float(sys.argv[sys.argv.index('--res') + 1]) if '--res' in sys.argv else .25
X0, X1, Y0, Y1 = 720, 1290, -50, 470
w, h = int((X1 - X0) / res), int((Y1 - Y0) / res)
xx, yy = np.meshgrid(X0 + (np.arange(w) + .5) * res, Y0 + (np.arange(h) + .5) * res); xx = xx.astype(np.float32); yy = yy.astype(np.float32)

def noise(freq, seed, oct=5, ridged=False, wx=0, wy=0, gain=.5):
    """分形噪声；ridged 出山脊"""
    out = 0; amp = 1; tot = 0
    for o in range(oct):
        rng = np.random.default_rng(seed * 97 + o); f = freq * 2 ** o; gw, gh = int((X1 - X0) * f) + 6, int((Y1 - Y0) * f) + 6
        g = rng.normal(size=(gh, gw)).astype(np.float32)
        u = np.clip((xx + wx - X0) * f + 1.5, 0, gw - 1.001); v = np.clip((yy + wy - Y0) * f + 1.5, 0, gh - 1.001)
        n = N.map_coordinates(g, [v, u], order=3, mode='nearest', prefilter=False) * 1.6
        n = 1 - np.minimum(np.abs(n) * 1.5, 1) if ridged else n
        out = out + amp * n; tot += amp; amp *= gain
    return out / tot

def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def poly(pts, s=3.0, o=(780, 110)):
    """照官方图放大三倍的裁片描的点"""
    k = 1 / res; im = Image.new('L', (w, h)); ImageDraw.Draw(im).polygon([((o[0] + p[0] / s - X0) * k, (o[1] + p[1] / s - Y0) * k) for p in pts], fill=255); return np.asarray(im, np.float32) / 255
def spline(pts, n=60):
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)

wx = noise(.03, 1, 4) * 7; wy = noise(.03, 2, 4) * 7
gulf = poly([(555,745),(548,800),(540,850),(610,880),(612,905),(540,930),(450,955),(385,975),(420,1500),(1600,1500),(1060,1080),(1000,890),(985,810),(970,760),(940,715),(915,690),(880,735),(845,720),(825,665),(805,690),(797,780),(770,835),(735,843),(728,800),(700,750),(640,745)])
east = poly([(1700,150),(1255,200),(1240,330),(1300,335),(1250,400),(1240,440),(1290,470),(1250,520),(1205,590),(1180,680),(1100,745),(1050,830),(1040,1500),(1700,1500)]); lake = poly([(135,595),(180,590),(195,625),(178,655),(205,700),(180,725),(145,715),(120,660)])
sea = np.maximum.reduce([gulf, east, lake]); d = (N.distance_transform_edt(sea < .5) - N.distance_transform_edt(sea >= .5)) * res       # 正数是离海多远的陆地
cw = noise(.045, 21, 5) * 13; ch = noise(.045, 22, 5) * 13; d = N.map_coordinates(d.astype(np.float32), [np.clip((yy + ch - Y0) / res, 0, h - 1), np.clip((xx + cw - X0) / res, 0, w - 1)], order=1); d = N.gaussian_filter(d, 1.2 / res) + noise(.11, 3, 6, gain=.58) * 3.4
land = ramp(d, -1.2, 1.8)
base = 1.4 * ramp(d, 0, 26) + noise(.02, 4, 5) * 1.0 * land

# 龙脊：沿一条盘曲的线隆起，横着有一节一节的脊
sp = spline(L['spine']); im = np.ones((h, w), bool); k = 1 / res; ix = np.clip(((sp[:, 0] - X0) * k).astype(int), 0, w - 1); iy = np.clip(((sp[:, 1] - Y0) * k).astype(int), 0, h - 1); im[iy, ix] = False; tag = np.zeros((h, w), np.int32); tag[iy, ix] = np.arange(len(sp))
ds, idx = N.distance_transform_edt(im, return_indices=True); ds = (ds * res).astype(np.float32); t = tag[idx[0], idx[1]].astype(np.float32) / len(sp)
ds2 = np.abs(ds + noise(.05, 5, 4) * 3.4); wide = 8 + 9 * np.sin(np.pi * np.clip(t * .82 + .18, 0, 1)) ** .6
side = noise(.09, 7, 4) * 2.2; seg = t * len(L['spine']) * 4.6; saw = (seg % 1)                                 # 一节一节，朝尾巴倒
fin = np.clip(1 - np.abs(saw - .38) / .46, 0, 1) ** 1.25 * np.exp(-(ds / (wide * .34)) ** 2) * 6.8
rib = (np.clip(1 - np.abs(((seg * 2 + ds * .055 + side * .12) % 1) - .4) / .5, 0, 1)) ** 1.6 * np.exp(-((ds - wide * .55) / (wide * .5)) ** 2) * 3.4
rid = noise(.05, 6, 6, True, wx, wy)
swell = .62 + .55 * np.clip(np.sin(np.pi * (t * .8 + .2)), 0, 1) ** .8 + .16 * np.sin(t * 23)                                     # 粗细高低一路在变
spine = (np.exp(-(ds2 / wide) ** 2 * 1.25) * (8.0 + 7.0 * rid) + fin + rib) * swell * np.where(ds > 0, ramp(t, 0, .10) * 0 + 1, 1) * (.45 + .55 * ramp(1 - t, 0, .05)) * ramp(d + noise(.16, 23, 4) * 3, -.5, 11)

# 各处地貌的范围
B = {}
for n, p in L['places'].items():
    q = np.hypot((xx - p['at'][0]) + wx * .6, (yy - p['at'][1]) * 1.12 + wy * .6); B[n] = (1 - ramp(q, p['r'] * .75, p['r'] * 1.9)).astype(np.float32); B[n + '_core'] = (1 - ramp(np.hypot(xx - p['at'][0], yy - p['at'][1]), p['r'] * .80, p['r'] * 1.12)).astype(np.float32)
desert = np.maximum(B['yumen'], (1 - ramp(xx + (yy - 250) * .35 + wx * 1.4, 880, 932)) * ramp(yy + wy, 205, 236)); snow = np.maximum(1 - ramp(yy + wy * 1.5 + (xx - 900) * .10, 168, 206), 0)
# 沙丘
dun = noise(.05, 8, 3); du = np.abs(np.sin((xx * .55 + yy * .85) * .55 + dun * 2.8 + wx * .22)); dunes = (1 - du) ** 1.6 * 1.25 * desert
mesa = ramp(noise(.045, 9, 4, False, wx, wy), .30, .52) * 5.5 * desert * (1 - B['yumen_core'])
# 尚蜀：一根根的石峰
rng = np.random.default_rng(12); karst = np.zeros((h, w), np.float32); c = L['places']['shangshu']['at']; R = L['places']['shangshu']['r']
hub = [(rng.uniform(-1.5, 1.5), rng.uniform(-1.05, 1.0)) for _ in range(13)]
for i in range(120):
    g = hub[i % 13]; big = i < 13; px, py = c[0] + (g[0] + (0 if big else rng.normal() * .17)) * R, c[1] + (g[1] + (0 if big else rng.normal() * .15)) * R * .8
    rr = rng.uniform(4.2, 7.0) if big else rng.uniform(1.2, 3.6); hh = rng.uniform(15, 25) if big else rng.uniform(4, 15); cut = rng.uniform(-.35, .35, 2); el = rng.uniform(.75, 1.35); m = rr * 1.8 + 3
    s = np.s_[max(0, int((py - m - Y0) * k)):int((py + m - Y0) * k), max(0, int((px - m - X0) * k)):int((px + m - X0) * k)]
    ux, uy = xx[s] - px + wx[s] * .5, (yy[s] - py) * el + wy[s] * .5; q = np.hypot(ux, uy) / rr * (1 + .16 * np.sin(np.arctan2(uy, ux) * rng.integers(3, 6) + rng.uniform(0, 6)))
    karst[s] = np.maximum(karst[s], hh * (1 - ramp(q, .42, 1.3)) ** .8 * (1 + (cut[0] * ux + cut[1] * uy) / rr * .45))
karst *= ramp(d, 0, 4)
H = base + spine * (1 - .75 * np.maximum.reduce([B[n + '_core'] for n in L['places']])) + dunes + mesa + karst + noise(.05, 10, 6, True, wx, wy) * 2.2 * land * (1 - desert) * (1 - B['dahuang']) + noise(.035, 11, 6, True, wx, wy) * 7 * snow * ramp(yy, 60, 120)
for n in L['places']:                                                                                          # 城底下压平
    m = B[n + '_core']; lv = {'shangshu': 4.5, 'dahuang': 2.0, 'yumen': 2.6, 'longmen': 2.6, 'baizao': 2.8, 'suishou': 1.6}[n]; H = H * (1 - m) + lv * m
# 简单的流水侵蚀：陡的地方往低处搬
def slide(H, it=60, tal=.62):
    for _ in range(it):
        for ax in (0, 1):
            g = np.diff(H, axis=ax); e = np.clip(np.abs(g) - tal * res * 2.2, 0, None) * np.sign(g) * .22; pa = [(0, 0), (0, 0)]; pa[ax] = (0, 1); pb = [(0, 0), (0, 0)]; pb[ax] = (1, 0); H = H + np.pad(e, pa) - np.pad(e, pb)
    return H
keep = np.clip(karst / 6, 0, 1); H = H * keep + slide(H, 40) * (1 - keep); H = np.where(d < 0, np.minimum(H, -.4 + np.maximum(d, -20) * .22), H)
def hx(c): c = c.lstrip('#'); v = np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32); return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def mix(a, b, m): return a + (b - a) * m[..., None]
gy_, gx_ = np.gradient(H, res); slope = np.hypot(gx_, gy_); n1 = noise(.09, 31, 5); n2 = noise(.3, 32, 4); n3 = noise(.018, 33, 4); one = np.ones((h, w, 3), np.float32)
C = mix(one * hx('#8f8a63'), hx('#6d7450'), ramp(n3 + n1 * .5, -.25, .35)); C = mix(C, hx('#b3a274'), ramp(n1 - n3 * .5, .15, .5) * .7)                       # 平原
C = mix(C, hx('#5c5247'), ramp(slope, .55, 1.1))
des = mix(one * hx('#c08a5a'), hx('#a3683f'), ramp(n3 + n2 * .3, -.2, .4)); des = mix(des, hx('#d8ac78'), ramp(n1, .1, .5) * .8); des = mix(des, hx('#6b3a2a'), ramp(slope, .6, 1.3)); C = mix(C, des, desert)
sha = B['shangshu']; C = mix(C, mix(one * hx('#55655f'), hx('#7f8b85'), ramp(n1 + n2 * .4, -.2, .4)), sha); C = mix(C, mix(one * hx('#454c52'), hx('#6a5c49'), ramp(n2 + n1, -.2, .5)), np.maximum(ramp(karst, 1.5, 5) , 0)); C = mix(C, hx('#e6ebee'), np.maximum(ramp(karst, 3, 8) * (1 - ramp(slope + n2 * .8, .9, 1.9)), sha * ramp(n2 + n1 * .8, .05, .22) * .85))   # 雪：平的地方积得住
g = B['dahuang']; C = mix(C, mix(one * hx('#5f7352'), hx('#8c9a62'), ramp(n1, -.2, .3)), g * .85)
red = np.exp(-(ds / (wide * 1.05)) ** 2 * 1.2) * ramp(1 - t, 0, .06) * (1 - .55 * desert); rk = mix(one * hx('#2a2325'), hx('#5a3a33'), ramp(n1 + n2 * .5, -.3, .4)); mp = mix(mix(one * hx('#701c1e'), hx('#a82c2a'), ramp(n1 - n2 * .4, -.3, .3)), hx('#c9603a'), ramp(n2 + n1 * .6, .22, .6) * .55); C = mix(C, mix(rk, mp, ramp(n1 * .7 + n2 * .9 - slope * .26 + .20 - .22 * ramp(xx, 930, 860), -.02, .22)), np.clip(red * 1.35, 0, 1))
C = mix(C, mix(one * hx('#dfe5ea'), hx('#a9b6c4'), ramp(slope + n1 * .6, .35, 1.0)), snow); C = mix(C, hx('#dfe5ea'), red * snow * ramp(n2 + n1, -.15, .2) * .9); C = mix(C, hx('#c9b892'), ramp(d, 2.2, .3) * ramp(d, -.4, .1) * .8)
out = HERE.parent / 'out/world.npz'; tmp = out.with_name('world_tmp.npz'); np.savez(tmp, H=H.astype(np.float32), C=np.clip(C, 0, 1).astype(np.float32), d=d.astype(np.float32), t=t, ds=ds, red=red.astype(np.float32), desert=desert.astype(np.float32), snow=snow.astype(np.float32), karst=karst, X0=X0, Y0=Y0, res=res, **{k: v for k, v in B.items()})
tmp.replace(out); print('地形', H.shape, float(H.min()), float(H.max()))
gx, gy = np.gradient(H, res); sh = np.clip(.55 + (gy * -.5 + gx * -.5) * .5, 0, 1); col = np.stack([sh * 255] * 3, -1); col[d < 0] = col[d < 0] * .3 + np.array([40, 70, 90]); Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((w // 2, h // 2)).save(HERE.parent / 'out/_look/height.jpg', quality=88)
