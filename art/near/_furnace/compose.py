"""上色到成品：共用的底（邻国的灰、版图亮边、城的本色和窗光）+ 本国 paint.py 的颜色 → 一笔一笔厚涂 → 暗角、颗粒 → 关系线、头像、字。
用法：go.sh <国> paint [--w 1600|3200] [--nopaint 不上笔触，只看颜色，快很多] [--tag 代号] [--draft]
一次出齐：final.png 成品、base.png 不带人和字的底图、boxes.json 每样东西的像素框和线的点、meta.json 镜头和投影。
paint.py 里可以写：colour(c) 必写，返回本国地面的颜色；water(c, C)、city(c, B)、air(c, C)、after(c, C) 选写。c 里有什么见说明书第 6 节"""
import json, pathlib, sys, time, numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'common')); import nation
if __name__ == '__main__': L, opt, ARGS = nation.args(__doc__)
import brush
from thick import ramp, srgb, lum, G, flow, segments
from overlay import hexc, mix, fbm, view, plane, hexes, borders, lines, seg_dist, grad, overlay
screen = lambda C, L: 1 - (1 - C) * (1 - np.clip(L, 0, .97))


PUSH = json.load(open(pathlib.Path(__file__).resolve().parent / 'push.json')); NEAR = json.load(open(nation.ROOT / 'out/near' / PUSH['near'] / 'meta.json'))
def near_uv(D):
    """画面每一点在这一国近景那张图里的位置（0～1）：颜色随位置变的几步照它算，叠在一起才接得上"""
    Q = D['Position']; o, n = D['origin'], NEAR['origin']; v = np.stack([Q[..., 0] + o[0] - n[0], n[1] - (o[1] - Q[..., 1]), Q[..., 2], np.ones(Q.shape[:2], np.float32)], -1) @ np.array(NEAR['proj'], np.float32).T; return np.clip(v[..., 0] / v[..., 3] * .5 + .5, -.2, 1.2), np.clip(.5 - v[..., 1] / v[..., 3] * .5, -.2, 1.2)


def GZ(c, a, s):
    """光晕：半径按近景的像素说，推近了跟着变大。半径大时先缩小再糊"""
    s = s * c.k * c.zoom; f = max(1, int(s // 12)); 
    if f == 1: return G(a, s)
    q = cv2.resize(a.astype(np.float32), (max(8, c.w // f), max(8, c.h // f)), interpolation=cv2.INTER_AREA); return cv2.resize(G(q, s / f), (c.w, c.h), interpolation=cv2.INTER_LINEAR)


class Canvas:
    """给 paint.py 用的一包东西。二维数组都是画面大小（高×宽）；mx、my 是每个像素的地图坐标"""
    ramp = staticmethod(ramp); G = staticmethod(G); mix = staticmethod(mix); grad = staticmethod(grad); hexc = staticmethod(hexc); screen = staticmethod(screen); lum = staticmethod(lum); np = np
    def __init__(c, L, D, W):
        c.L, c.D, c.W = L, D, W; c.S, c.V = S, V = L['S'], L['V']; c.px, c.at, c.mx, c.my = view(D, W, 0. if L['has_sea'] else -1e9); c.h, c.w = h, w = c.mx.shape; c.k = w / 1600; c.yy, c.xx = np.mgrid[0:h, 0:w].astype(np.float32); c.u, c.v = c.xx / w, c.yy / h; c.idx = np.round(D['Object Index']).astype(int); c.sea = c.idx == 2; c.town = c.idx >= 10; c.land = c.idx == 1
        c.raw = np.maximum(D['Combined'][..., :3], 0); c.d, c.riv, c.own, c.mt, c.gully = (c.at(q) for q in ('d', 'riv', 'own', 'mt', 'gully')); c.fade = np.where(c.sea | c.town, 1, c.at('fade')); n = D['Normal']; c.up = np.clip(n[..., 2], 0, 1); c.z = np.maximum(D['Position'][..., 2], 0) if L['has_sea'] else D['Position'][..., 2]
        c.T = srgb(c.raw * L.get('exposure', 2.35) / (1 + c.raw * 1.05)).astype(np.float32); c.l = np.clip(lum(c.T), 0, 1); c.az, c.el = az, el = np.deg2rad(L['SUN']['az']), np.deg2rad(L['SUN']['el']); c.lit = np.clip(n[..., 0] * np.sin(az) * np.cos(el) + n[..., 1] * np.cos(az) * np.cos(el) + n[..., 2] * np.sin(el), 0, 1); c.X, c.Y = c.mx / S, c.my / S; c.u, c.v = near_uv(D); alt = lambda q: q['dist'] * np.sin(np.deg2rad(L['pitch'])) - PUSH['end']['at'][2]; c.zoom = alt(NEAR['camera']) / alt(L['camera'])          # 比近景近了几倍（从屋顶那么高的地方量起）
    def full(c, col): """铺满一种颜色"""; return np.broadcast_to(hexc(col), (c.h, c.w, 3))
    def noise(c, f, seed, o=5, ax=1.0, ay=1.0): """贴在地上的花纹，约 -2～2；f 按炎国尺度写"""; return fbm(c.X, c.Y, f, seed, o, ax, ay)
    def haze(c, f, seed, o=5, ax=1.0, ay=1.0): """贴在画面上的花纹（水纹、雾、雨幕用）；f 按 1600 宽的像素写"""; return fbm(c.u * 1600, c.v * 1000, f, seed, o, ax, ay)          # 按近景那张图里的位置取，推近时花纹才接得上
    def path(c, pts): """离一条折线多远（地图单位）"""; return seg_dist(c.mx, c.my, pts)
    def spot(c, x, y, rx, ry=None, p=2): """以 (x,y) 为中心的一团，中心 1、边上 0；rx、ry 是地图单位"""; return np.exp(-(np.hypot((c.mx - x) / rx, (c.my - y) / (ry or rx))) ** p)
    def shape(c, polys, lift=.3):
        """地上的一块或几块多边形（地图坐标）→ 抗锯齿的遮罩"""
        m = np.zeros((c.h, c.w), np.uint8); [cv2.fillPoly(m, [np.round(c.px(p, lift * c.S) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4) for p in polys]; return m.astype(np.float32) / 255
    def is_city(c, code): """这座城（或小地方）占的像素"""; return c.idx == c.index[code]
    @property
    def index(c): return {**{n: 10 + i for i, n in enumerate(c.L['cities'])}, **{n: 20 + i for i, n in enumerate(c.L['hamlets'])}}


def plain_colour(c):
    """还没写 paint.py 时的占位颜色：本国色压暗的一条明暗梯子"""
    q = hexc(c.L['color']); H = lambda a: '#' + ''.join(f'{int(np.clip(v, 0, 1) * 255):02x}' for v in a); l2 = np.clip(c.l * (.74 + .34 * ramp(c.noise(.016, 5, 4, 1, 1.3), -.9, 1.0)), 0, 1); return dict(land=grad(l2, [(0, '#0f1719'), (.25, H(q * .16 + .05)), (.5, H(q * .45 + .07)), (.75, H(q * .78 + .16)), (1, H(q * .4 + .6))]), light=l2)


def plain_water(c, C):
    """默认的水：外海深青，近岸亮一点；江是灰青的一道。颜色在 nation.json 的 water 里改：deep、shallow、glint（反光）、shine（反光多少，0～1）、river"""
    q = {**dict(deep='#0d1a21', shallow='#27434c', glint='#eec07e', shine=.05, river='#5d7078'), **c.L.get('water', {})}; s1, s2 = c.haze(.030, 9, 5, .16, 3.0), c.haze(.075, 19, 4, .22, 3.2); d = np.clip(c.d, -60 * c.S, 0) / c.S; S = mix(c.full(q['deep']), hexc(q['shallow']), np.clip(np.exp(d / 10) * .6 + s2 * .08, 0, 1)); S = S + np.clip(ramp(s1, .1, 1.5) * q['shine'] + ramp(s2, .5, 1.8) * q['shine'] * .4, 0, 1)[..., None] * hexc(q['glint']) * .62; sm = G(c.sea * 1., .7 * c.k); C = mix(C, S, sm)
    wat = np.clip(c.riv, 0, 1) * (1 - sm) * (1 - G(c.town * 1., .5 * c.k)); r = mix(c.full(q['river']), np.clip(hexc(q['river']) * 1.7, 0, 1), np.clip(.2 + .3 * s1 + .2 * s2, 0, 1)); C = mix(C, r, wat * .96); bank = np.clip(G(wat, 1.6 * c.k) - wat, 0, 1) * c.land; return C * (1 - bank * .9)[..., None], wat


def rim(c, C, wat):
    """版图的边：朝太阳的亮成细线，背光的沉进墨里。nation.json 的 rim 写 false 就不画"""
    L, k = c.L, c.k; R = L.get('rim', {}); M = np.zeros((c.h, c.w), np.float32); dk = M.copy(); ho, corners, _ = hexes(L['hex_file']); ho = {q: x for q, x in ho.items() if x == L['id']}
    if R is False or not ho: return C, M
    R = {**dict(glow='#c98f4c', line='#f4d09a'), **R}; cen = np.array([np.array(corners(*q)).mean(0) for q in ho]); sun = np.array([np.sin(c.az), -np.cos(c.az)])
    for a, b in borders(ho, corners)[L['id']]:
        e = b - a; nr = np.array([e[1], -e[0]]) / np.hypot(*e); m_ = (a + b) / 2; nr = nr if nr @ (m_ - cen[np.hypot(*(cen - m_).T).argmin()]) > 0 else -nr; f = float(nr @ sun); s = np.linspace(0, 1, 9)[:, None]; p = c.px(a + (b - a) * s, .25 * c.S)
        if not ((p > -2000) & (p < 2 * c.w + 2000)).all(): continue
        g = lines(c.h, c.w, list(zip(p[:-1], p[1:])), 1.5 * k)
        if f > .05: M = np.maximum(M, g * (.25 + .75 * f))
        else: dk = np.maximum(dk, g)
    free = (1 - G(c.town * 1., .6 * k)) * (1 - G(c.sea * 1., .8 * k)) * (1 - np.clip(G(wat, 4 * k) * 3, 0, 1)); M *= free; dk *= free; C = C * (1 - np.clip(G(dk, 3 * k) * 1.4, 0, .5))[..., None]; C = screen(C, (G(M, 3 * k) * .75)[..., None] * hexc(R['glow'])); return mix(C, hexc(R['line']), M * .80), M


def colour(c, P):
    """画之前的目标色。返回颜色、水的范围、雾、版图亮边。先后顺序固定：邻国 → 本国 → 城脚的光 → 水 → 版图边 → 城 → 天光和雾 → 收尾"""
    L, k, S = c.L, c.k, c.S; ty = NEAR['camera']['target'][1]; far = 1 - ramp(c.my, ty + (110 - 266) * S, ty + (235 - 266) * S)
    E = mix(np.repeat(c.l[..., None], 3, -1), c.T, np.full((c.h, c.w), L.get('grey_tint', .45), np.float32)) * hexc('#b0bbc6') * .80; E = mix(E, E * hexc('#8e99a6') * 1.1, np.clip(c.gully * .5, 0, .6)); E = mix(E, hexc(L.get('grey_haze', '#4d5d6b')), np.clip(far ** 1.4 * .62, 0, .7))          # 邻国：远景那种灰
    r = P.colour(c) if hasattr(P, 'colour') else plain_colour(c); r = r if isinstance(r, dict) else dict(land=r); c.own_paint = ow = r.get('own', c.own); l2 = r.get('light', c.l); C = mix(E, r['land'], ow); c.grey = E
    for q, p in L['cities'].items():
        rr = p['r']; dd = np.hypot(c.mx - p['at'][0], c.my - p['at'][1]) / rr; hero = q == L.get('hero')
        if hero: C = C + (hexc(L.get('hero_foot', '#1b211f')) - C) * (np.exp(-(dd / 1.26) ** 6) * .82 * (1 - c.town))[..., None]          # 主城脚下沉成墨色，城才跳得出来
        if L.get('glow', {}).get(q): C = screen(C, hexc(L['glow'][q]) * (np.exp(-(dd / 1.12) ** 2) * (.30 if hero else .42) * (.35 + l2))[..., None])
    c.light = l2; C, wat = P.water(c, C) if hasattr(P, 'water') else plain_water(c, C); c.wat = wat; C, M = rim(c, C, wat)
    # 城：本色、受光、窗里的灯
    gain = np.full((c.h, c.w), 2.2, np.float32)
    for q, i in c.index.items(): gain[c.idx == i] = L.get('gain', {}).get(q, 2.2)
    B = c.raw * gain[..., None]; B = srgb(B / (1 + B * .55)).astype(np.float32); B = B * np.array(L.get('city_tint', [1.05, .985, .90]), np.float32); sh = 1 - ramp(lum(B), .05, .5); B = B + sh[..., None] * np.array([-.006, .004, .016], np.float32)
    if hasattr(P, 'city'): B = P.city(c, B)
    B = np.clip(B, 0, 1); lb = lum(B)[..., None]; B = np.clip(lb + (B - lb) * 1.10, 0, 1); B = B + (ramp(B, .02, .96) - B) * .35; C = mix(C, B, G(c.town * 1., .40 * k)); em = np.clip(c.D['Emission'][..., :3], 0, 1.6) * c.town[..., None]; C = screen(C, np.dstack([GZ(c, em[..., i], 2.2) * .50 + GZ(c, em[..., i], 9) * .55 for i in range(3)]))
    C, fg = P.air(c, C) if hasattr(P, 'air') else (C, np.zeros((c.h, c.w), np.float32))
    C = mix(c.full('#0a0f13'), C, np.clip(c.fade, 0, 1) ** 1.5); C = np.clip(C, 0, 1); lc = lum(C)[..., None]; C = lc + (C - lc) * (1 + .11 * np.maximum(ow, G(c.town * 1., 2 * k)))[..., None]; C = np.clip(C, 0, 1) * 1.0; C = C + (ramp(C, .0, .86) - C) * .30; C = 1 - (1 - np.clip(C, 0, 1)) ** (1.10 + .14 * ow[..., None])          # 收尾：本国提亮、提鲜，邻国只轻轻带一下
    return np.clip(C, 0, 1).astype(np.float32), wat, M, fg


def thick(c, T, wat, M, fg):
    """一笔一笔厚涂。笔的大小、下笔的门槛和炎国定稿一样"""
    k = c.k; ang = flow(c.D); ang = np.where((c.idx == 2) | (wat > .5) | (fg > .42), ang * .12, ang).astype(np.float32); seg = segments(c.D) * 2 + (G(wat, .5 * k) > .5); g = lum(T); e = G(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)), 5 * k); det = np.clip(e / np.percentile(e, 80), .55, 1.6) * (1 - .35 * fg); ct = G(c.town * 1., 4 * k); det = np.maximum(det, ct * 1.5)
    C, hg = brush.paint(T, ang, seg, det.astype(np.float32), sizes=[s * k for s in (30, 17, 9.5, 5.6, 3.5, 2.3, 1.6)], need=(0, .022, .017, .014, .013, .012, .012), jitter=.8); C = brush.relief(C, hg, .045, k); keep = np.clip(.26 + G(c.town * 1., .5 * k) * .50 + G(M, .8 * k) * 1.4 + wat * .30, 0, .90); return mix(C, T, keep)


def fresh(q):
    """颜色有多浓（OKLab 的彩度，0 是纯灰），算法和 docs/near-art/pick_color.py 一样"""
    M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .793617785, -.0040720468], [1.9779984951, -2.428592205, .4505937099], [.0259040371, .7827717662, -.808675766]]); c = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); L = np.cbrt(c @ M1.T) @ M2.T; return np.hypot(L[..., 1], L[..., 2])


def save(f, C): Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(f)


def meta(c):
    """给交互框架：镜头、投影、太阳。怎么算写在 how 里"""
    L, D = c.L, c.D; return dict(id=L['id'], name=L['name'], w=c.w, h=c.h, camera=dict(target=L['camera']['target'], dist=L['camera']['dist'], fov=L['camera']['fov'], pitch=L['pitch'], yaw=L['yaw']), proj=np.asarray(D['proj'], float).tolist(), origin=np.asarray(D['origin'], float).tolist(), sun=dict(L['SUN'], measured=np.asarray(D['suns'], float).round(3).tolist()), scale=L['S'], relief=L['V'], ground_z=round(5.6 * L['V'], 3), crop=L['crop'], foot=[round(q, 2) for q in L['foot']], color=L['color'],
        how='地图坐标 (x, y) 加离地高度 z → 画面：v = proj · [x - origin[0], origin[1] - y, z, 1]（proj 按行存）；px = (v[0]/v[3]*0.5+0.5)*w，py = (0.5-v[1]/v[3]*0.5)*h。头像的 z 在 boxes.json 里（头像中心离海面的高度）；地上的点不知道 z 时用 ground_z（版图地砖的高度），误差在三十像素以内。w、h 是 final.png、base.png 的大小，缩放后按比例乘。')


def main():
    t0 = time.time(); f = L['wdir'] / 'render.npz'
    if not f.exists(): nation.die(f'还没有渲染，先跑 go.sh {L["dir"]} render --w {L["w"]}')
    Z = np.load(f); D = {k: Z[k] for k in Z.files}; W = np.load(L['ground']); W = {k: W[k] for k in W.files}; c0 = L['camera']
    if not np.allclose(D['camera'], [*c0['target'], c0['dist'], c0['fov']]): nation.die('镜头改过，这张渲染还是旧镜头的：先重跑 ground 和 render')
    if str(D.get('sig', '')) != nation.sig(L): print('注意：城的位置大小或者光改过，这张渲染是旧的，要重跑 render')
    if L['ground'].stat().st_mtime > f.stat().st_mtime: print('注意：ground.npz 比这张渲染新，要重跑 render')
    P = None
    if (L['home_dir'] / 'paint.py').exists(): import paint as P
    c = Canvas(L, D, W); T, wat, M, fg = colour(c, P); print('颜色', round(time.time() - t0, 1)); C = T
    if '--nopaint' not in ARGS: C = thick(c, T, wat, M, fg); print('厚涂', round(time.time() - t0, 1))
    if hasattr(P, 'after'): C = P.after(c, C.astype(np.float32))
    yy, xx = np.mgrid[0:c.h, 0:c.w]; vg = np.clip(1 - .40 * (((c.u - .5) / .66) ** 2 + ((c.v - .48) / .66) ** 2) ** 1.7, .25, 1); C = np.ascontiguousarray((C.astype(np.float32) * vg[..., None]).astype(np.float32)); C = C + (G(np.random.default_rng(1).normal(size=(c.h, c.w)).astype(np.float32), .6 * c.k) * .014)[..., None]
    save(L['wdir'] / 'base.png', C); s_ = max(1, c.w // 400); q = np.clip(cv2.resize(C, (c.w // s_, c.h // s_), interpolation=cv2.INTER_AREA), 0, 1); own = cv2.resize(((c.own_paint > .5) | c.town).astype(np.uint8), q.shape[1::-1], interpolation=cv2.INTER_NEAREST) > 0; ch = fresh(q); REC = {}
    json.dump(REC, open(L['wdir'] / 'boxes.json', 'w'), ensure_ascii=False, default=float); json.dump(meta(c), open(L['wdir'] / 'meta.json', 'w'), ensure_ascii=False, indent=1, default=float); l = lum(q)
    if own.any(): a = l[own]; print(f'本国占画面 {own.mean():.0%}，本国暗/中/亮 {(a < .25).mean():.0%} {((a >= .25) & (a < .6)).mean():.0%} {(a >= .6).mean():.0%} | 鲜度：全图 {ch.mean():.3f} 本国 {ch[own].mean():.3f}' + (f' 邻国 {ch[~own].mean():.3f}' if (~own).any() else ''))
    print('好了', round(time.time() - t0, 1), L['wdir'].relative_to(nation.ROOT) / 'base.png')


if __name__ == '__main__': main()
