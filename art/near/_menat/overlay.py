"""画在厚涂上面的东西：标题字、关系线、城名、六边形头像、人名。画法、粗细、字号和炎国定稿一样，不开放修改；能改的只有内容、颜色、位置，都在 nation.json。
本文件也放投影、配色的小工具，上色和排位共用。"""
import math, pathlib, re, numpy as np, cv2
import lettering, nation
from thick import ramp, srgb, lum, G
from thick_comp import hexc, mix, fbm
from terra_comp import borders, lines, paste, shade, token as _token
from hexgrid import hexes
AV = nation.ROOT / 'references/people/avatar'


def view(D, W, floor=0.):
    """地图坐标 → 画面坐标；画面每个点 → 地图坐标。照 terra_comp.view，多一个 floor：海底国家的地面在 0 以下，不能按 0 算"""
    H = W['H']; res, X0, Y0 = float(W['res']), float(W['X0']), float(W['Y0']); P = D['proj']; o = D['origin']; h, w = D['Depth'].shape
    def z(x, y): return cv2.remap(H, np.float32((np.asarray(x) - X0) / res - .5).reshape(-1, 1), np.float32((np.asarray(y) - Y0) / res - .5).reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()
    def px(xy, lift=0.):
        xy = np.asarray(xy, float).reshape(-1, 2); zz = np.maximum(z(xy[:, 0], xy[:, 1]), floor) + lift; v = np.stack([xy[:, 0] - o[0], o[1] - xy[:, 1], zz, np.ones(len(xy))], -1) @ P.T
        return np.stack([(v[:, 0] / v[:, 3] * .5 + .5) * w, (.5 - v[:, 1] / v[:, 3] * .5) * h], -1)
    Q = D['Position']; mx = Q[..., 0] + o[0]; my = o[1] - Q[..., 1]; u = ((mx - X0) / res - .5).astype(np.float32); vv = ((my - Y0) / res - .5).astype(np.float32); inside = (u > 0) & (vv > 0) & (u < H.shape[1] - 1) & (vv < H.shape[0] - 1)
    def at(k, m=cv2.INTER_LINEAR): return cv2.remap(W[k].astype(np.float32), u, vv, m, borderMode=cv2.BORDER_CONSTANT, borderValue=0) * inside
    return px, at, mx, my


def plane(D):
    """把某个固定高度的平面投到画面上：absolute z"""
    P, o = D['proj'], D['origin']; h, w = D['Depth'].shape
    def f(xy, z):
        xy = np.asarray(xy, float).reshape(-1, 2); v = np.stack([xy[:, 0] - o[0], o[1] - xy[:, 1], np.broadcast_to(z, (len(xy),)).astype(float), np.ones(len(xy))], -1) @ P.T; return np.stack([(v[:, 0] / v[:, 3] * .5 + .5) * w, (.5 - v[:, 1] / v[:, 3] * .5) * h], -1)
    return f


def bow(a, b, s, side, arch):
    """关系线在地面上的走法和离地高度：side 往旁边弯多少，arch 拱多高，都按两人距离算"""
    s = np.asarray(s, float)[:, None]; v = b - a; dist = np.hypot(*v); return a + v * s + np.array([v[1], -v[0]]) * side * 4 * s * (1 - s), (4 * s * (1 - s) * dist * arch)[:, 0]


def away(a, b, r):
    """牵到国外的线：朝那个人在远景里的方向走，出画为止"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; return a + v / np.hypot(*v) * min(r, np.hypot(*v))


def seg_dist(x, y, P):
    P = np.array(P, float); o = np.full(x.shape, 1e9, np.float32)
    for a, b in zip(P[:-1], P[1:]): v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); o = np.minimum(o, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return o


def grad(l, stops):
    """按明暗上色：stops 是 [(明暗 0～1, '#颜色'), …]，从暗到亮"""
    xs = [s[0] for s in stops]; cs = np.array([hexc(s[1]) for s in stops]); return np.dstack([np.interp(l, xs, cs[:, i]) for i in range(3)]).astype(np.float32)


def heights(W, L):
    """地面高度（给头像、线用）：炎国那样海面以下按 0 算；没有海面的国家用真实高度"""
    H = W['H']; res, X0, Y0 = (float(W[q]) for q in ('res', 'X0', 'Y0')); fl = 0. if L['has_sea'] else -1e9; return lambda q: max(fl, float(H[min(max(int((q[1] - Y0) / res), 0), H.shape[0] - 1), min(max(int((q[0] - X0) / res), 0), H.shape[1] - 1)]))


def avatar(n, L):
    """头像文件名里的名字：干员是 头像_<名字>.png；霜星、爱国者是 头像_敌人_<名字>.png；nation.json 的 img 可以指定"""
    for q in (L.get('img', {}).get(n), n, '敌人_' + n):
        if q and (AV / f'头像_{q}.png').exists(): return q
    nation.die(f'没有 {n} 的头像：references/people/avatar/ 里找不到 头像_{n}.png')


def title(svg, px):
    """标题 SVG → (遮罩, 颜色图或 None)。画布可以不是方的：viewBox="0 0 宽 高"，高对应 px。只认 path 和 polygon；单独要换色的笔画写 data-color="#颜色" """
    s = pathlib.Path(svg).read_text(); vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', s).group(1).replace(',', ' ').split()]; k = px / vb[3]; ss = 3; W = round(vb[2] * k); im = np.zeros((px * ss, W * ss), np.uint8); col = None
    if vb[0] or vb[1]: nation.die('标题 SVG 的 viewBox 要从 0 0 开始')
    if re.search(r'transform=|<(rect|circle|ellipse|line|polyline|text|use|image)\b', s): nation.die('标题 SVG 只能有 path 和 polygon，不能有 transform、rect、circle、text：先把它们换算成路径')
    for tag in re.findall(r'<(?:path|polygon)\b[^>]*?>', s):
        m = np.zeros_like(im)
        if tag.startswith('<path'):
            d = re.search(r'\sd="([^"]+)"', tag).group(1)
            if re.search(r'[AaTt]', d): nation.die('标题 SVG 的路径里有 A 或 T 命令，认不了：弧线改用 C 画')
            pts = [np.round(np.array(p) * k * ss * 16).astype(np.int32) for p in lettering.path(d) if len(p) > 2]
        else: pts = [np.round(np.array([float(x) for x in re.findall(r'-?[\d.]+', re.search(r'points="([^"]+)"', tag).group(1))]).reshape(-1, 2) * k * ss * 16).astype(np.int32)]
        cv2.fillPoly(m, pts, 255, lineType=cv2.LINE_AA, shift=4); im = np.maximum(im, m); c = re.search(r'data-color="(#[0-9a-fA-F]{6})"', tag)
        if c:
            col = np.full((px, W, 4), 0, np.float32) if col is None else col; a = cv2.resize(m, (W, px), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; col = np.dstack([np.where(a > .01, hexc(c[1]), col[..., :3]), np.maximum(col[..., 3:], a)])
    return cv2.resize(im, (W, px), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, col


def text(s, size, wght, track):
    """一行字。全是汉字时就是 lettering.text；带字母数字的（Mon3tr、359号基地）按每个字自己的宽度排，不然字母会散开"""
    if not re.search(r'[ -~]', s): return lettering.text(s, size, wght, track)
    from PIL import Image, ImageDraw
    f = lettering.font(size, wght); pad = size // 3; adv = [round((f.getlength(c) if c.isascii() else size) + size * (track * .5 if c.isascii() else track)) for c in s]; im = Image.new('L', (sum(adv) + 2 * pad, size + 2 * pad), 0); d = ImageDraw.Draw(im); x = pad
    for c, a in zip(s, adv): d.text((x + a / 2, pad + size / 2), c, font=f, fill=255, anchor='mm'); x += a
    return np.asarray(im, np.float32) / 255, pad


def token(n, L, s, k): return _token(avatar(n, L), s, L['color'], k)


def ties(L):
    """所有要画的线：[甲, 乙, 强度, 画外的方向或 None]"""
    return [[a, b, s, None] for a, b, s in L['ties']] + [[a, b, s, xy] for a, b, s, xy in L['out']]


def overlay(C, L, D, W, idx, k):
    """标题字、关系线、城名、头像。返回画面和每样东西占的位置（像素）"""
    S, V = L['S'], L['V']; pz = plane(D); gz = heights(W, L); h, w = idx.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); REC = dict(k=k, w=w, h=h, id=L['id'], name=L['name'], box=[], line=[]); size = lambda x, y: float(np.hypot(*(pz([[x + 6 * S, y]], 5 * V)[0] - pz([[x - 6 * S, y]], 5 * V)[0])) / 12)
    box = lambda kind, n, *b, **z: REC['box'].append(dict(kind=kind, name=n, box=[int(q) for q in b], **z))
    # 标题字
    T = L['title']
    if T and (L['home_dir'] / T['svg']).exists():
        a, col = title(L['home_dir'] / T['svg'], round(T['size'] * h)); X, Y_ = round(T['at'][0] * w), round(T['at'][1] * h); shade(C, a, X, Y_, 9 * k, .45); c = np.broadcast_to(hexc(T['color']), a.shape + (3,))
        if col is not None: c = mix(c, col[..., :3], col[..., 3])
        paste(C, np.dstack([c, a]), X, Y_); ys, xs = np.nonzero(a > .3); box('标题', L['name'], X + int(xs.min()), Y_ + int(ys.min()), X + int(xs.max()), Y_ + int(ys.max()))
    else: print('还没有标题字：', L['home_dir'].name + '/' + (T['svg'] if T else 'title.svg'))
    # 人和线
    P = {n: q for n, q in L['people'].items() if q}; TS = [t for t in ties(L) if t[0] in P and (t[3] is not None or t[1] in P)]; len(TS) < len(ties(L)) and print('还有人没排位置，先跑 seat；这次少画', len(ties(L)) - len(TS), '条线'); UP = L.get('up', 7) * S; base = float(np.median([size(*q) for q in P.values()])) if P else 1; S_ = {n: L.get('head', 62) * (size(*q) / base) ** L.get('persp', .6) * k for n, q in P.items()}; A = {n: pz([q], gz(q) + UP)[0] for n, q in P.items()}
    for n, q in P.items(): x, y = A[n]; r = S_[n]; e = np.exp(-(((xx - x) / (r * .86)) ** 2 + ((yy - y - r * .12) / (r * .98)) ** 2) ** 1.6); C = C + (hexc('#171c1b') - C) * (e * .72)[..., None]
    for na, nb, st, xy in TS:
        a = np.array(P[na], float); b = np.array(P[nb], float) if xy is None else away(a, xy, L.get('out_len', 62) * S); s = np.linspace(0, 1, 160); g, hb = bow(a, b, s, *L.get('curve', {}).get(f'{na}–{nb}', [0, .20])); zz = gz(a) * (1 - s) + (gz(b) if xy is None else 3 * V if L['has_sea'] else gz(a)) * s; p = pz(g, zz + UP + hb); al = np.ones(160) if xy is None else 1 - ramp(s.astype(np.float32), .35, .95); one = st == 1; wd = (1.5 if one else .85) * k; m = np.zeros((h, w), np.float32); sh = np.zeros((h, w), np.float32) if xy is not None else lines(h, w, list(zip(p[:-1] + [0, 1.5 * k], p[1:] + [0, 1.5 * k])), wd * 2.6)
        if xy is not None:          # 萨尔贡改的唯一一处：朝外的线淡掉时，底下的软影也跟着淡，不然线没了还剩一团黑
            for i in range(0, 159, 6): j = min(159, i + 6); sh = np.maximum(sh, lines(h, w, list(zip(p[i:j] + [0, 1.5 * k], p[i + 1:j + 1] + [0, 1.5 * k])), wd * 2.6) * float(al[i]))
        C = C * (1 - G(sh, 3 * k)[..., None] * (.75 if one else .5))
        for i in range(0, 159, 6): j = min(159, i + 6); m = np.maximum(m, lines(h, w, list(zip(p[i:j], p[i + 1:j + 1])), wd) * float(al[i]))
        if L.get('line_shadow'):          # 亮地上米白线会消失：紧贴着线的下边描一道同样细的暗影
            u = np.zeros((h, w), np.float32); off = [0, wd * .5 + 1.0 * k]
            for i in range(0, 159, 6): j = min(159, i + 6); u = np.maximum(u, lines(h, w, list(zip(p[i:j] + off, p[i + 1:j + 1] + off)), wd + .4 * k) * float(al[i]))
            C = mix(C, hexc(L['line_shadow'] if isinstance(L['line_shadow'], str) else '#1a1c1c'), np.clip(u * .85, 0, 1))
        C = 1 - (1 - C) * (1 - (G(m, 3 * k) * (1.0 if one else .4))[..., None] * hexc('#e0a868') * .7); C = mix(C, hexc('#ead9c3') if one else hexc('#cbbca9'), np.clip(m * (1.05 if one else .85), 0, 1)); REC['line'].append(dict(a=na, b=nb, strength=st, out=xy is not None, points=np.round(p[(al > .05)][::2], 1).tolist()))
    C = np.ascontiguousarray(C.astype(np.float32)); seen = {}
    for i, (n, q) in enumerate(L['cities'].items()):
        ys, xs = np.nonzero(idx == 10 + i)
        if len(xs) < 60 * k * k: print('画面里看不见这座城：', q['name']); continue
        seen[n] = (ys, xs)
        if q.get('label') is False: continue
        o = L.get('labels', {}).get(n, [0, 0]); x = np.median(xs) + o[0] * np.ptp(np.percentile(xs, [2, 98])); y = np.percentile(ys, 98) + 10 * k + o[1] * 60 * k; t, pad = text(q['name'], round(17 * k), 900, .12); X, Y_ = round(x - t.shape[1] / 2), round(y - t.shape[0] / 2); shade(C, t, X, Y_, 5 * k, .8); shade(C, t, X, Y_, 1.4 * k, .6); paste(C, np.dstack([np.broadcast_to(hexc('#f3e3c6'), t.shape + (3,)), t * .97]), X, Y_); box('城名', q['name'], X + pad, Y_ + pad, X + t.shape[1] - pad, Y_ + t.shape[0] - pad, id=n)
    for n, q in sorted(P.items(), key=lambda z: z[1][1]):
        x, y = A[n]; g = pz([q], gz(q) + .2 * S)[0]; s = S_[n]; tk = token(n, L, s, s / 50); th, tw = tk.shape[:2]; cv2.line(C, tuple(np.round(g).astype(int)), (round(x), round(y)), tuple(float(z) for z in hexc(L['color']) * .6 + .3), max(1, round(.9 * k)), cv2.LINE_AA); X, Y_ = round(x - tw / 2), round(y - th / 2); shade(C, tk[..., 3], X, Y_ + round(3 * k), 5 * k, .75); paste(C, tk, X, Y_); box('头像', n, X, Y_, X + tw, Y_ + th, at=[float(z) for z in q], z=round(gz(q) + UP, 3)); t, pad = text(n, round(12.5 * k * (s / k / 62) ** .5), 900, .05); X2, Y2 = round(x - t.shape[1] / 2), round(y + th / 2 + 2.5 * k) - pad; shade(C, t, X2, Y2, 3 * k, .85); shade(C, t, X2, Y2, k, .6); paste(C, np.dstack([np.broadcast_to(hexc('#ece7dc'), t.shape + (3,)), t]), X2, Y2); box('人名', n, X2 + pad, Y2 + pad, X2 + t.shape[1] - pad, Y2 + t.shape[0] - pad)
    for n, (ys, xs) in seen.items(): box('城', L['cities'][n]['name'], np.percentile(xs, 1), np.percentile(ys, 1), np.percentile(xs, 99), np.percentile(ys, 99), id=n)
    return C, REC
