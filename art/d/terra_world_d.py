"""远景 D 版的地形：在 C 版上照书改国界、补几处小的水。C 版说明：水陆照《大地巡旅》，山地不再把海岸的明暗差当成粗糙，另外刻出炎国的江和圣骏堡脚下的窄水。
造型的参数沿用定稿那份（terra_world.py --b），只换水、山地的依据和看得见的范围。先跑 terra_sea.py。输出 out/terra_world_d.npz；国界读 out/terra_hex_d.json（先跑 border_fix.py）"""
import json, pathlib, re, numpy as np, cv2
from scipy import ndimage as N
R = pathlib.Path(__file__).resolve().parents[2]; G = lambda a, s: cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
Z = np.load(R / 'out/terra_read.npz'); L = Z['L'].copy(); h0, w0 = L.shape; own = Z['own'] > 0; old = (R / 'art/terra_world.py').read_text()
S = np.load(R / 'out/terra_sea.npz'); small = lambda a: cv2.resize(np.asarray(a, np.float32), (w0, h0), interpolation=cv2.INTER_AREA)
BOX = re.search(r"BOX = '([^']+)'", old)[1]; EDGE = eval(re.search(r'EDGE = (\[.+?\])\n', old)[1])

# 一、去掉印在翻拍版上的字和描边（和定稿同一套做法）
box = np.zeros((h0, w0), np.uint8)
for b in BOX.split(): (x0, x1), (y0, y1) = (map(int, s.split('-')) for s in b.split(',')); box[y0 - 3:y1 + 4, x0 - 3:x1 + 4] = 1
bh = cv2.morphologyEx(L, cv2.MORPH_CLOSE, np.ones((29, 29), np.uint8)) - L; t = cv2.dilate(((bh > 12) & (box > 0)).astype(np.uint8), np.ones((3, 3), np.uint8)); t[317:358, 852:890] = 1
e = cv2.dilate(cv2.morphologyEx(own.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), np.ones((5, 5), np.uint8)); C = cv2.inpaint(np.clip(L, 0, 255).astype(np.uint8), cv2.bitwise_or(t, e), 6, cv2.INPAINT_TELEA).astype(np.float32) - own * 9
km = np.zeros((h0, w0), np.uint8); cv2.fillPoly(km, [np.array(EDGE, np.int32)], 1); km[own] = 1; core = (cv2.erode(km, np.ones((7, 7), np.uint8)) > 0) | own; df = N.distance_transform_edt(km) - N.distance_transform_edt(1 - km)

# 二、水：书没拍到的外圈，先把坐标揉乱再外推，免得拉成直条
g3h, g3w = S['water'].shape; src = small(S['src'] == 3) > .5; wat = S['water'].copy(); inbook = cv2.resize((~src).astype(np.uint8), (g3w, g3h), interpolation=cv2.INTER_NEAREST) > 0; inbook = cv2.erode(inbook.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
rs = lambda seed, n, amp: cv2.resize(np.random.default_rng(seed).normal(size=n).astype(np.float32), (g3w, g3h), interpolation=cv2.INTER_CUBIC) * amp
dist, (iy, ix) = N.distance_transform_edt(~inbook, return_indices=True); far = np.minimum(dist / 160, 1); jx = np.clip(ix + (rs(1, (18, 28), 150) + rs(2, (50, 78), 45) + rs(3, (130, 200), 16)) * far, 0, g3w - 1).astype(np.float32); jy = np.clip(iy + (rs(4, (18, 28), 60) + rs(5, (50, 78), 25)) * far, 0, g3h - 1).astype(np.float32)
q = cv2.remap(wat[iy, ix].astype(np.float32), jx, jy, cv2.INTER_NEAREST); wat = np.where(inbook, wat, ramp(G(q, 9), .3, .7))

# 三、山地：只拿陆地自己的明暗算，水不算进去。大的明暗用书（没有翻拍的暗角），细的用翻拍版
dry = cv2.erode((small(wat) < .1).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); bk = small(inbook); db = N.distance_transform_edt(bk > .5) - N.distance_transform_edt(bk <= .5); tone = small(S['tone']); nc = lambda a, m, s: G(a * m, s) / np.maximum(G(m, s), 1e-3)
m = dry * core * ~own * (~src); cl, bl = nc(C, m, 6), nc(tone, m, 6); ok = (m > 0) & (df > 60); kf = np.polyfit(bl[ok], cl[ok], 1); print('书的明暗换算', kf, '相关', np.corrcoef(bl[ok], cl[ok])[0, 1]); kf[0] = max(kf[0], .8); kf[1] = np.median(cl[ok]) - kf[0] * np.median(bl[ok])
low = np.where(own, nc(C, dry * core, 9), kf[0] * nc(tone, dry, 9) + kf[1]); mc = G(core * 1., 6)[...]; low = np.where(core, low, kf[0] * nc(tone, dry, 9) + kf[1]); low = low * .4 + G(low, 5) * .6
use = G(((df > 20) | own) * 1., 3); hi = (C - nc(C, dry * core, 9)) * use + (tone - nc(tone, dry, 9)) * 1.6 * (1 - use) * (db > 6); Q = low + hi          # 翻拍版的边上有白格子的方印，那里改用书的
FLAT = [(724, 516, 46, 34), (812, 582, 58, 30), (642, 284, 46, 34)]                                                                                         # 压平的地方：卡西米尔的湖东岸（书上是平的白地）；拉特兰城南（书上是平地）；罗德岛本舰停的那块
cover = (small(S['src'] == 2) > .3) & (df < 22); ok_ = dry * ~cover; near_ = np.clip((G(ok_, 5) / np.maximum(G(dry, 5), 1e-3) - .35) / .5, 0, 1)          # 书上被字和矿脉盖住的地方没有纹理，山势跟着四周走
r5 = np.sqrt(np.maximum(nc(Q * Q, ok_, 5) - nc(Q, ok_, 5) ** 2, 0)); d5 = nc(Q, ok_, 22) - nc(Q, ok_, 3); rough = r5 * near_ + nc(r5, ok_, 22) * (1 - near_); dk = d5 * near_ + nc(d5, ok_, 22) * (1 - near_); Q = np.where(dry > 0, Q, nc(Q, dry, 8))

X0, Y0, X1, Y1, res = 30, 0, 1250, 800, .4; w, h = int((X1 - X0) / res), int((Y1 - Y0) / res); xx, yy = np.meshgrid(X0 + (np.arange(w) + .5) * res, Y0 + (np.arange(h) + .5) * res); xx = xx.astype(np.float32); yy = yy.astype(np.float32); up = lambda a, o=cv2.INTER_CUBIC, k=1: cv2.remap(np.asarray(a, np.float32), xx * k, yy * k, o, borderMode=cv2.BORDER_REPLICATE)
def noise(f, seed, o=5, ridged=False, gain=.52, wx=0, wy=0):
    out = 0; amp = 1; tot = 0
    for j in range(o): n = 256; g = np.random.default_rng(seed * 97 + j).normal(size=(n, n)).astype(np.float32); q = cv2.remap(np.pad(g, ((0, 4), (0, 4)), 'wrap'), (((xx + wx) * f * 2 ** j) % n).astype(np.float32), (((yy + wy) * f * 2 ** j) % n).astype(np.float32), cv2.INTER_CUBIC); q = 1 - np.minimum(np.abs(q) * 1.3, 1) if ridged else q; out = out + amp * q; tot += amp; amp *= gain
    return out / tot

# 四、江：点是概略图坐标加半宽。炎国两条照 docs/near-art/yan.md 第 4 节，乌萨斯那条照印刷版
RIVER = {'炎国大江': [(950, 188, .9), (975, 191, 1.1), (993, 202, 1.3), (995, 214, 1.4), (980, 226, 1.5), (962, 233, 1.6), (951, 250, 1.7), (953, 270, 1.8), (967, 279, 1.9), (985, 275, 2.0), (1000, 284, 2.4), (1014, 297, 3.0), (1028, 309, 4.0), (1039, 321, 5.2), (1047, 336, 6.8)],
         '百灶南面的细江': [(1052, 279, .8), (1056, 290, 1), (1057, 302, 1.2), (1061, 318, 1.5), (1062, 334, 2), (1066, 350, 3)],
         '萨尔贡大河上段': [(336, 585, .8), (324, 592, 1.1), (311, 601, 1.3), (298, 613, 1.5), (288, 624, 1.7), (283, 635, 2.1)],
         '萨尔贡大河下段': [(280, 645, 1.9), (275, 655, 1.6), (271, 666, 1.7), (265, 677, 2.1), (259, 688, 2.8)],
         '谢拉格脚下的小水': [(470, 360.5, .7), (464, 362, 1.1), (459.5, 365.5, 2.1), (459.8, 370.5, 1.7), (461.3, 376, .6)],
         '叙拉古的水塘': [(785, 375.2, .9), (787, 374.8, 1.8), (789, 374.5, 2.4), (791, 374.2, 1.8), (793, 374, .9)],
         '雷姆必拓东南的峡湾': [(974, 562, .6), (984, 558, .9), (992, 556, 1), (995, 561, 1.3), (1000, 565.5, 1.6), (1008, 568, 2), (1017, 575, 2.8), (1027, 583, 3.6)],
         '峡湾的岔口': [(982, 541, .5), (979, 547, .7), (980.5, 553, .7), (985, 557.5, .9)],
         '卡西米尔东边的湖': [(615.5, 245, 3.2), (615, 252, 3.6), (609.5, 257.5, 3.2), (603.5, 265, 3.4), (599.5, 273.5, 4.4), (598, 281, 7.2), (594, 289.5, 5.6), (589.5, 297.5, 5.2), (587, 305.5, 6.2), (582, 312, 4)],
         '圣骏堡脚下': [(574, 138, 2), (571, 152, 2.2), (568, 166, 2.6), (566, 178, 3), (569, 190, 2.8), (567, 201, 2), (564, 210, .8)]}
riv = np.full((h, w), 99, np.float32); wide_ = np.zeros((h, w), np.float32)
from scipy.interpolate import splprep, splev
for n, pts in RIVER.items():
    P = np.array(pts, float); tck, _ = splprep(P.T, s=0, k=3); X, Y, V = splev(np.linspace(0, 1, 500), tck); m = np.ones((h, w), np.uint8); pc = np.stack([(np.array(X) - X0) / res, (np.array(Y) - Y0) / res], -1)
    for v in np.unique(np.round(np.array(V), 1)):
        a = np.ones((h, w), np.uint8); [cv2.circle(a, (int(x * 16), int(y * 16)), 8, 0, -1, 8, 4) for (x, y), z in zip(pc, V) if abs(round(z, 1) - v) < .01]; x0, y0 = pc.min(0).astype(int) - 60; x1, y1 = pc.max(0).astype(int) + 60; y0, x0 = max(y0, 0), max(x0, 0); c = cv2.distanceTransform(a[y0:y1, x0:x1], cv2.DIST_L2, 5) * res - v; o = c < riv[y0:y1, x0:x1]; wide_[y0:y1, x0:x1][o] = 9 if '湖' in n else v;          # 湖一律切到水面
        riv[y0:y1, x0:x1][o] = c[o]
riv = riv + noise(.35, 23, 3) * .35                                                                                    # 小于 0 就在江里

seaT = up(wat, cv2.INTER_LINEAR, 3); wet = seaT > .5; d = (N.distance_transform_edt(~wet) - N.distance_transform_edt(wet)).astype(np.float32) * res + noise(.30, 3, 4) * .5; deep = ramp(G(wide_, 3), 2.9, 4.2) * (riv < 30); d = np.where(deep > .5, np.minimum(d, riv), d)          # 只有入海口那段切到海面，上游在地砖上浅浅一道
wx, wy = noise(.05, 1, 3) * 6, noise(.05, 2, 3) * 6
lb_, k_ = N.label(cv2.dilate((d < -.2).astype(np.uint8), np.ones((21, 21), np.uint8))); area = np.bincount(lb_.ravel()) * res * res; lake = ((d < -.2) & (area[lb_] < 6000)).astype(np.float32)          # 内陆的湖（离海不到 4 个单位的海湾不算），合成时提亮，不然和暗处的山分不开
mt = np.clip(ramp(up(rough), 3.4, 9.5) * .8 + ramp(up(dk), 2, 15) * .6, 0, 1) * ramp(d, .5, 6) * ramp(riv, 1, 9); north = 1 - ramp(yy + noise(.03, 58, 3) * 10, 84, 128); edge = ramp(up(db), 4, 40) * (1 - north); mt = mt * edge + (1 - edge) * np.maximum(ramp(noise(.012, 55, 3), .1, .9) * .8, north * (.55 + .45 * ramp(noise(.02, 59, 3), -.6, .8)) * (yy > 6)) * ramp(d, .5, 6)          # 北边天际留一道起伏的山影
for x, y, a, b in FLAT: mt = mt * (1 - .92 * (1 - ramp(np.hypot((xx - x) / a, (yy - y) / b) + noise(.04, 57, 3) * .15, .7, 1.15)))
Lh = up(Q); detail = up(hi) * .10; rid = noise(.060, 6, 6, True, wx=wx, wy=wy)
H = ramp(d, 0, 9) * 1.1 + ramp(d, 6, 60) * .8 + noise(.018, 4, 4) * .5 * ramp(d, 0, 6) + detail * ramp(d, 0, 5) + mt * (2.0 + 9.5 * rid ** 1.6) * 1.55 + mt * (.5 + .5 * noise(.014, 91, 3)) * 7 + noise(.12, 8, 5, True) * .55 * ramp(d, -1, 3)

# 五、六边形地砖，江从砖中间穿过去
hx = json.load(open(R / 'out/terra_hex_d.json')); p = hx['p']; names = list(Z['ids']); plate = np.zeros((h, w), np.uint8); seam = plate.copy(); nat = plate.copy(); ang = np.deg2rad(np.arange(6) * 60 + 30)
def pos(uv): q = uv @ np.array([[p[0], p[2]], [p[1], p[3]]]).T; return q / (1 + p[6] * q[:, :1] / 1000 + p[7] * q[:, 1:] / 1000) + np.array([p[4], p[5]])
for a, b, n in hx['cells']:
    uv = np.array([[a + (b % 2) * .5, b * np.sqrt(3) / 2]]); P = np.round((pos(uv + np.stack([np.cos(ang), np.sin(ang)], -1) / np.sqrt(3) * 1.004) - [X0, Y0]) / res * 16).astype(np.int32); cv2.fillPoly(plate, [P], 255, cv2.LINE_AA, 4); cv2.fillPoly(nat, [P], names.index(n) + 1, 8, 4); cv2.polylines(seam, [P], True, 255, 1, cv2.LINE_AA, 4)
cut = 1 - deep * (1 - ramp(riv, .2, 1.6)); pl = G(plate / 255., 1.1) * cut; sm = G(seam / 255., .7) * ramp(N.distance_transform_edt(plate > 127) * res, .8, 1.6); H = H * (1 - .55 * pl) + pl * (5.6 - sm * .7); H = np.where((d < 0) & (pl < .5), np.minimum(H, -.35 + np.maximum(d, -25) * .10), H); H = H - (1 - deep) * 1.3 * (1 - ramp(riv, -.4, .9)); H = np.where((riv < 0) & (deep > .5), np.minimum(H, -.5), H)

# 六、颜色，和定稿同一套
hx_ = lambda c: (lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4))(np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)); mix = lambda a, b, m: a + (b - a) * m[..., None]; one = np.ones((h, w, 3), np.float32)
tone_ = np.clip((Lh - 96) / 84 + noise(.2, 41, 4) * .07, 0, 1); col = mix(one * hx_('#39424b'), hx_('#8d979f'), tone_); tone_ = tone_ * (.45 + .55 * edge); snow = 1 - ramp(yy + noise(.02, 42, 4) * 26, 120, 262); col = mix(col, hx_('#c3ced8'), snow * (.30 + .45 * tone_)); arid = 1 - ramp(np.hypot((xx - 330) / 1.25, yy - 590), 90, 260); col = mix(col, hx_('#9a8468'), arid * .42); col = mix(col, hx_('#2b3238'), mt * .45); col = mix(col, hx_('#aab4bc'), pl * .20)
# 看得见的范围：官方概略图探明的，加上书里画出来的
dv = np.maximum(df, db - 34); fade = ramp(up(G(np.clip(dv, -190, 90), 24)) + noise(.022, 77, 5) * 34 + noise(.007, 78, 3) * 30, -92, 56)
np.savez(R / 'out/terra_world_d.npz', H=H.astype(np.float32), C=np.clip(col, 0, 1).astype(np.float32), d=d.astype(np.float32), mt=mt.astype(np.float32), pl=pl.astype(np.float32), nat=nat, fade=fade.astype(np.float32), snow=snow.astype(np.float32), arid=arid.astype(np.float32), lake=lake, riv=(np.clip(-riv / .7, 0, 1) * (1 - ramp(G(wide_, 3), 2.6, 5.5))).astype(np.float32), X0=X0, Y0=Y0, res=res)
B = np.load(R / 'out/terra_world_c.npz')
def show(H, d, pl, fade, mt): gx, gy = np.gradient(H, res)[::-1]; sh = np.clip(.5 - gx * .35 - gy * .35, 0, 1); im = np.stack([sh] * 3, -1); wt = (d < 0) & (pl < .5); im[wt] = (.35, .22, .10); im[..., 2] += mt * .25; return cv2.resize((np.clip(im * (.35 + .65 * fade[..., None]), 0, 1) * 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
cv2.imwrite(str(R / 'out/_look/wd.jpg'), np.vstack([show(B['H'], B['d'], B['pl'], B['fade'], B['mt']), show(H, d, pl, fade, mt)])); print('山地', float(B['mt'].mean()), float(mt.mean()), '陆地', float((d > 0).mean()), H.min(), H.max())
