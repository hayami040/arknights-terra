"""官方标志描成矢量，叠回原图量误差。art/r.sh art/orgs/landship/trace.py
出 site/orgs/landship/logos.js、badge.svg、art/orgs/landship/decals.json（印在舱地面上的）、docs/次级势力/罗德岛本舰/检查/标志_对照.jpg"""
import json, pathlib
import cv2, numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[3]; REF = R/'references/orgs/landship'; UP = 6
def alpha(f, crop=None, dark=False):
    m = Image.open(f)
    if dark: a = 255-np.asarray(m.convert('L').crop(crop)).astype(np.float32); a = np.clip((a-90)/(200-90), 0, 1)*255
    else: a = np.asarray(m.convert('RGBA'))[..., 3].astype(np.float32)
    return a
def big(a): return cv2.GaussianBlur(cv2.resize(a, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC), (0, 0), UP*.32)
def trace(a, eps=.22, least=1.2):
    """灰度 → 一圈圈的折线（原图像素）。least 是最小留多大一块（平方像素）"""
    b = (big(a) > 127).astype(np.uint8); cs, _ = cv2.findContours(cv2.copyMakeBorder(b, 2, 2, 2, 2, cv2.BORDER_CONSTANT), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for c in cs:
        if cv2.contourArea(c) < least*UP*UP: continue
        out.append((cv2.approxPolyDP(c, eps*UP, True)[:, 0]-2+.5)/UP)
    return out
path = lambda P: ''.join('M'+'L'.join(f'{x:.2f} {y:.2f}'.replace('.00', '') for x, y in p)+'Z' for p in P)
def ras(P, shape):
    m = np.zeros((shape[0]*UP, shape[1]*UP), np.uint8); cv2.fillPoly(m, [np.round(p*UP*16).astype(np.int32) for p in P], 255, shift=4); return cv2.resize(m, shape[::-1], interpolation=cv2.INTER_AREA).astype(np.float32)
def worst(P, a):
    """描的边和原图的边差几个原图像素：中位和 99%"""
    e = lambda m: cv2.morphologyEx((m > 127).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); A, B = big(a), cv2.resize(ras(P, a.shape), None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC); d = cv2.distanceTransform(1-e(A), cv2.DIST_L2, 5)[e(B) > 0]/UP; return np.median(d), np.percentile(d, 99)
view = lambda P, pad=0: [round(float(v), 2) for v in (min(p[:, 0].min() for p in P)-pad, min(p[:, 1].min() for p in P)-pad, max(p[:, 0].max() for p in P)-min(p[:, 0].min() for p in P)+2*pad, max(p[:, 1].max() for p in P)-min(p[:, 1].min() for p in P)+2*pad)]
out, checks = {}, []
def keep(name, P, a, ref): out[name] = dict(viewBox=view(P), d=path(P)); checks.append((name, P, a, ref)); m, w = worst(P, a); print(f'{name}：{len(P)} 圈，{len(out[name]["d"])//1000} KB，边差 中位 {m:.2f} 99% {w:.2f} 个原图像素')

# 总徽记：两条边上的英文格言小得读不出来，不描
a = alpha(R/'references/official/logo/Logo_罗德岛.png'); b = a.copy(); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
for side in (1, -1):
    x = 255.5+side*(xx-255.5); inside = (yy > 222) & (yy < 414) & (x > 318+(yy-222)*.545) & (x < 462) & (a < 250) & ((yy < 396) | (x > 437)); edge = x < 473-(441-yy)*.592-6; b[inside & edge] = 255
keep('emblem', trace(b), b, a)
inv = (a < 128).astype(np.uint8); _, L, st, _ = cv2.connectedComponentsWithStats(inv); k = L == L[230, 255]; k = cv2.dilate(k.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; t = np.where(k, 255-a, 0).astype(np.float32); keep('tower', trace(t), t, a)
# E.O.：去掉下面两行英文和小三角；大的留网点，小的把网点并成一片灰
e = alpha(REF/'Logo_罗德岛-精英干员.png'); f = e.copy(); f[432:] = 0
_, L, st, _ = cv2.connectedComponentsWithStats((f > 127).astype(np.uint8)); dots = np.isin(L, [i for i in range(1, len(st)) if st[i][4] < 90]); band = np.zeros_like(dots); band[296:322, 172:340] = True          # ELITE OPERATOR 那一条
f2 = f.copy(); f2[band] = np.maximum(f2[band], 0); word = (yy[:510, :510] > 294) & (yy[:510, :510] < 320) & (xx[:510, :510] > 175) & (xx[:510, :510] < 337); inner = word & (xx[:510, :510] > 200) & (xx[:510, :510] < 312); f2[inner] = 255; f2[295:320, 174:201] = f[295:320, 147:174]; f2[295:320, 311:338] = f[295:320, 338:365]          # 两头照旁边的网点补上
keep('eo', trace(f2, .22, .8), f2, e)
s = f2.copy(); s[dots] = 0; keep('eoSolid', trace(s, .3, 12), s, e)
d = np.where(dots & ~word, 255, 0).astype(np.uint8); d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); d[270:300, 368:398] = 255          # 小的时候 O 后面那个点会和 O 连成 Q，不留
d[296:300] = d[300]; d[s > 127] = 0; d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(np.float32); P = trace(d, .5, 60); out['eoTint'] = dict(viewBox=view(P), d=path(P))
w = alpha(REF/'Logo_S.W.E.E.P.png'); keep('sweep', trace(w), w, w)
m = alpha(REF/'长夜临光_医疗部日记_抬头.png', (28, 14, 142, 136), True); keep('medical', trace(m), m, m)
js = '// 官方标志描成的矢量，由 art/orgs/landship/trace.py 写，不手改。对照图在 docs/次级势力/罗德岛本舰/检查/标志_对照.jpg\nexport const LOGOS = ' + json.dumps(out, ensure_ascii=False, indent=1) + '\n'
(R/'site/orgs/landship').mkdir(exist_ok=True); (R/'site/orgs/landship/logos.js').write_text(js)
x, y, vw, vh = out['emblem']['viewBox']; (R/'site/orgs/landship/badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x-vw*.12:.1f} {y-vh*.12:.1f} {vw*1.24:.1f} {vh*1.24:.1f}"><path fill="#f3f6f7" fill-rule="evenodd" d="{out["emblem"]["d"]}"/></svg>')
json.dump({k: [p.round(2).tolist() for p in P] for k, P, *_ in checks if k in ('eoSolid', 'sweep', 'medical', 'tower')}, open(R/'art/orgs/landship/decals.json', 'w'))
# 对照：原图 | 描的 | 叠着（原图红、描的青，重合是白）
W = 420; S = np.full((len(checks)*W, 3*W, 3), 40, np.uint8)
for i, (n, P, a, ref) in enumerate(checks):
    r = ras(P, a.shape); k = (W-20)/max(a.shape); sz = (round(a.shape[1]*k), round(a.shape[0]*k)); g = lambda q: cv2.resize(q, sz, interpolation=cv2.INTER_AREA)
    for j, im in enumerate((np.dstack([g(ref)]*3), np.dstack([g(r)]*3), np.dstack([g(a), g(r), g(r)]))): S[i*W+10:i*W+10+sz[1], j*W+10:j*W+10+sz[0]] = np.clip(im, 0, 255)
Image.fromarray(S).save(R/'docs/次级势力/罗德岛本舰/检查/标志_对照.jpg', quality=90)
