"""近景的地形：从远景的地形裁出这一国，放大，抹平翻拍的压缩纹，补冲沟，再交给本国的 terrain.py 加地貌。山、江、海岸、版图的位置不动。
用法：go.sh <国> ground [--draft 只要共用部分，不跑本国的 terrain.py] [--tag 取景代号]     输出 out/near/<国>/ground.npz 和一张 ground.jpg
terrain.py 里可以写三个函数，都收到同一个工具箱 g（字段和工具见说明书第 5 节）：before(g) 在抹平之前；shape(g) 在冲沟之后，返回 {层名: 数组}；after(g) 在最后"""
import json, pathlib, sys, time, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import nation
blur = lambda a, s: cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Ground:
    """工具箱。xx、yy 是地图坐标；凡是工具里的长度、频率都按“炎国那个尺度”写，乘 S 的事工具自己做"""
    def __init__(g, L, W):
        g.L = L; g.S, g.V = S, V = L['S'], L['V']; r0, X, Y = float(W['res']), float(W['X0']), float(W['Y0']); g.res = res = L['res']; g.X0, g.Y0, X1, Y1 = L['crop']; g.w, g.h = w, h = int((X1 - g.X0) / res), int((Y1 - g.Y0) / res); g.layers = {}; g.ramp = ramp; g.np = np
        g.xx, g.yy = np.meshgrid((g.X0 + (np.arange(w) + .5) * res).astype(np.float32), (g.Y0 + (np.arange(h) + .5) * res).astype(np.float32)); g._u, g._v = (g.xx - X) / r0 - .5, (g.yy - Y) / r0 - .5; g._W = W; g.X, g.Y = g.xx / S, g.yy / S          # X、Y 是折算到炎国尺度的坐标，花纹按它走
        g.inside = ramp(np.minimum(np.minimum(g._u, W['H'].shape[1] - 1 - g._u), np.minimum(g._v, W['H'].shape[0] - 1 - g._v)), 0, 20)
    def up(g, k, o=cv2.INTER_CUBIC): return cv2.remap(g._W[k].astype(np.float32), g._u, g._v, o, borderMode=cv2.BORDER_REPLICATE)
    def blur(g, a, s): """高斯模糊，s 是地图单位"""; return blur(a, s / g.res)
    def noise(g, f, seed, o=4, ridged=False, gain=.5, a=0, sx=1, sy=1):
        """起伏的花纹，大约 -1 到 1；ridged 时是 0 到 1 的山脊。f 是频率（炎国尺度，.16 一块约 6 个单位）；a 转角，sx、sy 拉长"""
        c, s = np.cos(a), np.sin(a); px, py = (g.X * c + g.Y * s) * sx, (-g.X * s + g.Y * c) * sy; out = 0; amp = 1; tot = 0
        for j in range(o): n = 256; q = np.random.default_rng(seed * 97 + j).normal(size=(n, n)).astype(np.float32); q = cv2.remap(np.pad(q, ((0, 4), (0, 4)), 'wrap'), ((px * f * 2 ** j) % n).astype(np.float32), ((py * f * 2 ** j) % n).astype(np.float32), cv2.INTER_CUBIC); q = 1 - np.minimum(np.abs(q) * 1.3, 1) if ridged else q; out = out + amp * q; tot += amp; amp *= gain
        return out / tot
    def cells(g, fn, f, seed):
        """每个点看周围九个格子里的随机点，fn(acc, dx, dy, 随机数, 行切片) 逐格累加；分条并行"""
        h = g.h; J = np.random.default_rng(seed).random((3, 512, 512)).astype(np.float32); out = [None] * 12; ys = np.array_split(np.arange(h), 12)
        def part(i):
            s = slice(ys[i][0], ys[i][-1] + 1); qx, qy = g.X[s] * f, g.Y[s] * f; ix, iy = np.floor(qx), np.floor(qy); acc = None
            for a in (-1, 0, 1):
                for b in (-1, 0, 1): cx, cy = (ix + a).astype(int) % 512, (iy + b).astype(int) % 512; acc = fn(acc, qx - ix - a - J[0, cy, cx], qy - iy - b - J[1, cy, cx], J[2, cy, cx], s)
            out[i] = acc
        with ThreadPoolExecutor(12) as e: list(e.map(part, range(12)))
        return [np.concatenate(z) for z in zip(*out)]
    def slope(g, s=1.3): """坡度（高差÷水平距离），先按 s（炎国尺度）抹一下"""; return np.hypot(*np.gradient(blur(g.H, s * g.S / g.res), g.res))
    def spot(g, x, y, rx, ry=None, p=2): """以 (x,y) 为中心的一团，中心 1、边上 0；rx、ry 是地图单位"""; return np.exp(-(np.hypot((g.xx - x) / rx, (g.yy - y) / (ry or rx))) ** p)
    def path(g, pts):
        """离一条折线多远（地图单位）。pts 是 [(x, y), …]"""
        P = np.array(pts, float)[:, :2]; o = np.full(g.xx.shape, 1e9, np.float32)
        for a, b in zip(P[:-1], P[1:]): v = b - a; t = np.clip(((g.xx - a[0]) * v[0] + (g.yy - a[1]) * v[1]) / (v @ v), 0, 1); o = np.minimum(o, np.hypot(g.xx - a[0] - t * v[0], g.yy - a[1] - t * v[1]))
        return o

    # —— 炎国用过的四样地貌，换个遮罩就能用 ——
    def dunes(g, mask, seed=71, a=(.92, .38), long=6.4, high=1.35):
        """沙丘（也能当雪垄）：迎风缓、背风陡，带细纹。mask 是 0～1 的范围"""
        wp = g.noise(.045, seed, 4) * 5.5; ph = ((g.X * a[0] + g.Y * a[1]) + wp) / long; fr = ph - np.floor(ph); dune = np.where(fr < .72, ramp(fr, 0, .72), 1 - ramp(fr, .72, 1)); g.H = g.H + mask * g.land * (dune * high * (.45 + .55 * ramp(g.noise(.03, seed + 1, 3), -.6, .8)) + np.sin((g.X * .9 + g.Y * .44 + wp * .6) * 4.6) * .055) * g.S
    def rocks(g, mask, seed=73, a=.4):
        """顺风的几道风蚀岩。返回岩石的范围"""
        r = ramp(g.noise(.10, seed, 4, True, a=a, sx=.42, sy=1.5), .80, .90) * ramp(g.noise(.02, seed + 1, 3), .15, .6) * mask * g.land; r = blur(r, .3 * g.S / g.res); g.H = g.H + r * (1.3 + .8 * g.noise(.5, seed + 2, 3, True)) * 1.5 * g.S; return np.clip(r, 0, 1)
    def terraces(g, mask, step=.27, seed=77):
        """顺着等高线的梯田。返回（梯田的范围, 田里的水面, 坡度）"""
        sm = blur(g.H, 1.3 * g.S / g.res); st = step * g.S; q = sm / st + g.noise(.10, seed, 3) * .5; fr = q - np.floor(q); sp = (np.floor(q) + ramp(fr, .70, .98)) * st - g.noise(.10, seed, 3) * .5 * st; slp = np.hypot(*np.gradient(sm, g.res)); tm = mask * ramp(g.noise(.045, seed + 1, 4), -.15, .25) * ramp(slp, .03, .09) * (1 - ramp(slp, .5, .9)); g.H = g.H + (sp - g.H) * tm * .9; return tm, tm * (1 - ramp(fr, .60, .72)) * ramp(fr, .02, .10), slp
    def trees(g, mask, cut=(), seed=79, high=.95):
        """一团一团的树林：地面鼓起树冠。mask 是能长树的地方，长成什么形状由花纹定；cut 是一串不许长的遮罩（1 能长、0 不能）。返回树林的范围"""
        wood = mask * ramp(g.noise(.075, seed, 5), .05, .42)
        for c in cut: wood = wood * c
        def fn(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.42 * (.55 + .7 * r) - (dx * dx + dy * dy), 0)); return [t] if acc is None else [np.maximum(acc[0], t)]
        crown = g.cells(fn, 1.45, seed - 19)[0]; g.H = g.H + blur(ramp(wood, .15, .55), .3 * g.S / g.res) * crown * high * g.S; return ramp(wood, .15, .5)

    # —— 卡里要新增的水和山。加了水的地方记进 added 层，对位检查会避开它 ——
    def _added(g, m): g.layers['added'] = np.maximum(g.layers.get('added', 0 * g.H), blur(m, .5 * g.S / g.res) > .02)
    def lake(g, pts, wobble=.6):
        """新挖一片水面。pts 是岸线的几个点（地图坐标），会自动揉弯；沉到水面以下"""
        m = np.zeros((g.h, g.w), np.uint8); cv2.fillPoly(m, [np.round((np.array(pts, float) - [g.X0, g.Y0]) / g.res * 16).astype(np.int32)], 1, 8, 4); dd = (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) * g.res + g.noise(.16, 95, 4) * wobble * g.S; g.H = np.where(dd < 0, np.minimum(g.H, -.35 * g.V + np.maximum(dd, -25) * .1), g.H * ramp(dd, -.2 * g.S, 2.2 * g.S) + .12 * g.V * (1 - ramp(dd, -.2 * g.S, 2.2 * g.S))); g.d = np.minimum(g.d, dd); g.land = g.land * ramp(dd, .5 * g.S, 3.5 * g.S); g._added(dd < 0); return dd
    def river(g, pts):
        """新加一条窄江，浅浅一道，进 riv 层。pts 是 [(x, y, 半宽), …]，半宽是地图单位；画面上至少 6 个像素宽才看得见，小框国家可以很窄"""
        P = np.array(pts, float); c = np.full(g.xx.shape, 1e9, np.float32)
        for a, b in zip(P[:-1], P[1:]): v = (b - a)[:2]; t = np.clip(((g.xx - a[0]) * v[0] + (g.yy - a[1]) * v[1]) / (v @ v), 0, 1); c = np.minimum(c, np.hypot(g.xx - a[0] - t * v[0], g.yy - a[1] - t * v[1]) - (a[2] + (b[2] - a[2]) * t))
        c = c + g.noise(.35, 23, 3) * .35 * g.S; r = np.clip(-c / (.7 * g.S), 0, 1); g.H = g.H - 1.3 * g.V * (1 - ramp(c, -.4 * g.S, .9 * g.S)); g.riv = np.maximum(g.riv, r); g.land = g.land * ramp(c, 0, 1.5 * g.S); g._added(r > .05); return r
    def peak(g, x, y, r, high, seed=93, sharp=1.6):
        """在已有的山上加高一座：r 半径（地图单位）；high 按远景里的高度写（炎国的山 15 到 23，定稿规定最多比现有地形高 4），框小时自动跟着缩。带山脊，不是圆锥"""
        q = np.hypot(g.xx - x, g.yy - y) / r + g.noise(.05, seed, 4) * .22; b = np.clip(1 - q, 0, 1); m = b ** 1.2 * (.45 + .75 * g.noise(.09, seed + 1, 5, True) ** sharp); g.H = g.H + m * high * g.V; g.mt = np.maximum(g.mt, ramp(b, .02, .35)); return m


def hexmask(g, ids=None):
    """版图：直接用六边形的角画，比从 0.4 单位一格的图里放大要干净。ids 不写就是所有国家的地砖"""
    from hexgrid import hexes
    own, corners, _ = hexes(g.L['hex_file']); m = np.zeros((g.h, g.w), np.uint8)
    for (a, b), n in own.items():
        if ids is None or n in ids: cv2.fillPoly(m, [np.round((corners(a, b, 1.004) - [g.X0, g.Y0]) / g.res * 16).astype(np.int32)], 1, 8, 4)
    return m


def territory(g):
    """阿戈尔、罗德岛没有格子：nation.json 的 territory 里写 {"poly": [[x,y],…]} 或 {"circle": [x,y,半径]}，可以写成列表"""
    T = g.L['territory']; T = T if isinstance(T, list) else [T]; m = np.zeros((g.h, g.w), np.uint8)
    for t in T:
        if 'poly' in t: cv2.fillPoly(m, [np.round((np.array(t['poly'], float) - [g.X0, g.Y0]) / g.res * 16).astype(np.int32)], 1, 8, 4)
        else: x, y, r = t['circle']; m[np.hypot(g.xx - x, g.yy - y) < r] = 1
    return m


def main():
    t0 = time.time(); L, opt, A = nation.args(__doc__); W = np.load(L['world_file']); W = {k: W[k] for k in W.files}; g = Ground(L, W); S, V, res, G = g.S, g.V, g.res, blur; ids = json.load(open(nation.ROOT / 'out/terra_ids.json')); L['out_dir'].mkdir(parents=True, exist_ok=True); T = None; fine = S < .97
    if not L['draft'] and (L['home_dir'] / 'terrain.py').exists(): import terrain as T
    H0 = g.up('H') * V; d = g.up('d'); mt = np.clip(g.up('mt'), 0, 1); pl = np.clip(g.up('pl'), 0, 1); riv = np.clip(g.up('riv'), 0, 1); nat = cv2.remap(W['nat'].astype(np.float32), g._u, g._v, cv2.INTER_NEAREST).round().astype(np.uint8); terr = 'territory' in L
    if terr: own = territory(g) * 1.
    elif L['id'] not in ids: nation.die(f'{L["id"]} 在远景里没有版图格子，nation.json 要写 territory（见说明书第 3 节）')
    elif fine: own = hexmask(g, {L['id']}) * 1.; me = ids.index(L['id']) + 1; nat = np.where(own > 0, me, np.where(nat == me, 0, nat)).astype(np.uint8)
    else: own = (nat == ids.index(L['id']) + 1) * 1.
    own = G(own, .3 * S / res); H = G(H0, .42 / res)
    if fine:          # 框小：远景每格 0.4 单位，放大后地砖边、江边会糊成宽宽一条，按放大的倍数收紧；位置（50% 那条线）不动
        tile = hexmask(g) * 1.; wide = G(tile, .44 / res); cut = np.where(wide > .1, np.clip(pl / np.maximum(wide, .1), 0, 1), 1.); ps = G(tile, .44 * S / res) * ramp(cut, .3, .9)          # 地砖边按六边形的角重画；cut 是江口把砖切掉的地方，照旧
        near_ = ramp(G(4 * pl * (1 - pl), .6 / res), .03, .30); low = (H - pl * 5.6 * V) / (1 - .55 * pl); low = low + (G(low, 1.6 / res) - low) * near_; H = low * (1 - .55 * ps) + ps * 5.6 * V; pl = pl + (ps - pl) * near_; riv = np.clip((riv - .5) / S + .5, 0, 1); d = d + g.noise(.30, 97, 4) * .5 * S * (1 - S)
        wet = (d < 0) & (pl < .5); H = np.where(wet, np.minimum(H, -.35 * V * ramp(-d, 0, .8 * S) - .01), np.where((d >= 0) & (riv < .05), np.maximum(H, .10 * V + .25 * V * ramp(d, 0, 2 * S)), H))
    g.H, g.d, g.mt, g.pl, g.riv, g.nat, g.own = H, d, mt, pl, riv, nat, own; g.C = np.clip(g.up('C', cv2.INTER_LINEAR), 0, 1); g.fade = np.clip(g.up('fade'), 0, 1) * g.inside; g.land = np.ones_like(H); g.hill = G(mt, .8 / res)
    if hasattr(T, 'before'): T.before(g)
    H, d, mt, pl, riv = g.H, g.d, g.mt, g.pl, g.riv; soft = G(H, 2.2 / res); flat = (1 - ramp(G(mt, .8 / res), .03, .22)) * ramp(d, 2, 7) * (1 - ramp(G(riv, 1.5 / res), .02, .2)); rim = 1 - ramp(G(4 * pl * (1 - pl), .9 / res), .02, .25); H = H + (soft - H) * flat * rim * .92; g.land = land = ramp(d, .5 * S, 3.5 * S) * (1 - ramp(G(riv, .5 / res), .02, .3)); g.hill = hill = G(mt, .8 / res)
    if fine:          # 框小：远景的山脊隔得太开，放大后是一团团光滑的包。补一层同样形状、更密的山脊，补多少按放大的倍数算
        rid = g.noise(.060, 96, 6, True, gain=.52, a=.5) ** 1.6; H = H + mt * land * (rid - float(rid.mean())) * 9.5 * 1.55 * S * (1 - S) * L.get('crag', .85); g.C = np.clip(g.C * (1 + g.noise(.12, 98, 5) * .16 * (1 - S))[..., None], 0, 1)
    # 冲沟：顺着坡往下的沟，一档比一档细，岔口接在上一档的沟上
    B = G(H, .9 * S / res); gy, gx = np.gradient(B, res); amp0 = ramp(hill, .05, .45); add = np.zeros_like(H)
    for j, (f, a) in enumerate(((.16, 1.25), (.32, .62), (.66, .30), (1.30, .13))):
        sl = np.hypot(gx, gy) + 1e-4; tx, ty = -gy / sl, gx / sl; k = 2 * np.pi * 1.0
        def fn(acc, dx, dy, r, s): q = np.exp(-(dx * dx + dy * dy) * 2.2); p = (dx * tx[s] + dy * ty[s]) * k + r * .9; c, n = np.cos(p) * q, np.sin(p) * q; return [c, n, q] if acc is None else [acc[0] + c, acc[1] + n, acc[2] + q]
        c, n, q = g.cells(fn, f, 40 + j); c, n = c / q, n / q; m = a * ramp(sl, .12, .85) * amp0 * (1 - .42 * pl); add += m * (c - .35); dc = -n * k * f * m; gx = gx + dc * tx; gy = gy + dc * ty
    g.H = H + add * land * S; g.gully = np.clip(-add, 0, 2); print('冲沟', round(time.time() - t0, 1), float(np.abs(add).max()))
    if hasattr(T, 'shape'): g.layers.update({k: np.asarray(v, np.float32) for k, v in (T.shape(g) or {}).items()})
    g.H = g.H + g.land * (g.noise(.55, 80, 4) * .07 + (1 - hill) * (1 - g.layers.get('sand', 0.)) * (1 - g.layers.get('smooth', 0.)) * g.noise(.16, 81, 4) * .20) * S
    if fine and L['has_sea']: g.H = np.where((g.d >= 0) & (g.riv < .05), np.maximum(g.H, .10 * V + .25 * V * ramp(g.d, 0, 2 * S)), g.H)          # 岸边的地别陷到水面以下，不然会多出一圈假的水沟
    if hasattr(T, 'after'): g.layers.update({k: np.asarray(v, np.float32) for k, v in (T.after(g) or {}).items()})
    bad = [k for k, v in {**g.layers, 'H': g.H}.items() if np.shape(v) != (g.h, g.w) or not np.isfinite(v).all()]
    if bad: nation.die(f'terrain.py 返回的层大小不对，或者里面有坏数：{bad}（应当都是 {g.h}×{g.w}）')
    np.savez(L['ground'], **{**dict(H=g.H.astype(np.float32), C=g.C, d=g.d, mt=g.mt, pl=g.pl, nat=g.nat, own=g.own, riv=g.riv, fade=g.fade, gully=g.gully.astype(np.float32)), **g.layers}, X0=g.X0, Y0=g.Y0, res=res, S=S, V=V)
    q = np.gradient(g.H, res); sh = np.clip(.62 + q[0] * .34 - q[1] * .12, 0, 1); im = np.dstack([sh * .85, sh * .95, sh]); im = np.where(((g.d < 0) & (g.H < 0))[..., None], (.35, .22, .1), im); im = np.where((g.riv > .5)[..., None], (.3, .7, .95), im); im[..., 2] += (G(g.own, .4 * S / res) > .2) * (g.own < .9) * .5; x0, y0, x1, y1 = L['foot']; i = lambda v, o, n: int(np.clip((v - o) / res, 0, n)); im = im[i(y0, g.Y0, g.h):i(y1, g.Y0, g.h), i(x0, g.X0, g.w):i(x1, g.X0, g.w)]; im = cv2.resize(im, (1800, round(im.shape[0] * 1800 / im.shape[1])), interpolation=cv2.INTER_AREA); cv2.imwrite(str(L['ground'].with_suffix('.jpg')), (np.clip(im, 0, 1) * 255).astype(np.uint8))
    print('地形', g.H.shape, '尺度 S', round(S, 3), '高度倍数 V', round(V, 3), '范围', L['crop'], '每格', round(res, 4), '用时', round(time.time() - t0, 1)); D = np.abs(g.H - H0); print('和远景相差（中位、99%）', float(np.median(D)), float(np.percentile(D, 99)), '本国的层', sorted(g.layers) or '无', '→', L['ground'].relative_to(nation.ROOT))


if __name__ == '__main__': main()
