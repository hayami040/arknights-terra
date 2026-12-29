"""黄昏那张的天、雾、烟、羽兽和合成。用法：art/r.sh art/orgs/glasgow/dusk_look.py rust        先画钢梁的锈（dusk.py 要贴）
                                        art/r.sh art/orgs/glasgow/dusk_look.py look 文件夹   出 dusk-back.png、dusk-front.png（带透明）和合在一起的 dusk.png"""
import math, pathlib, sys
import cv2, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; OUT = ROOT / 'out/orgs/glasgow/dusk'; OUT.mkdir(parents=True, exist_ok=True); sys.path.insert(0, str(ROOT / 'art/orgs/reunion')); from folds import noise, hexc, soft  # noqa: E402
mix = lambda a, b, m: a + (b - a) * np.clip(m, 0, 1)[..., None]; G = lambda a, s: cv2.GaussianBlur(np.float32(a), (0, 0), s)


def rust():
    h, w = 160, 3520; y, x = np.mgrid[0:h, 0:w].astype(np.float32); c = np.tile(hexc('#a9612f'), (h, w, 1)); c = mix(c, hexc('#c47b3c'), soft(.2, 1.4, noise(h, w, 120, 4, 1, 2.6)) * .7); a = noise(h, w, 52, 5, 2, 1.8); c = mix(c, hexc('#6f3a20'), soft(.55, .8, a) * .85); c = mix(c, hexc('#3f2418'), soft(1.05, 1.3, a + .3 * noise(h, w, 9, 3, 3)) * .8); c = mix(c, hexc('#d79a5c'), soft(1.5, 1.8, noise(h, w, 26, 4, 4, 2)) * .5)
    drip = np.maximum(noise(1, w, 10, 3, 6)[0] - .7, 0)[None] * np.clip(y / h * 1.6, 0, 1); c = mix(c, hexc('#5a2c18'), drip * .45); cv2.imwrite(str(OUT / 'rust.png'), (np.clip(c[..., ::-1] * (1 + .04 * noise(h, w, 4, 3, 5))[..., None], 0, 1) * 255).astype(np.uint8)); print('锈', w, h)


def brush(q, r, turn=.3):
    """运笔：八个扇形里挑最平的一块（和 nuova/town/look.py 同一个办法）"""
    g = q.mean(-1); best = val = None; Y, X = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); d = np.hypot(X, Y); t = np.arctan2(Y, X)
    for i in range(8):
        c = i * np.pi / 4 + turn; m = ((d <= r + .3) & (np.abs(np.angle(np.exp(1j * (t - c)))) <= np.pi / 5.2)).astype(np.float32); m[r, r] = 1; m /= m.sum(); e = cv2.filter2D(q, -1, m, borderType=cv2.BORDER_REFLECT); v = cv2.filter2D(g * g, -1, m, borderType=cv2.BORDER_REFLECT) - cv2.filter2D(g, -1, m, borderType=cv2.BORDER_REFLECT) ** 2
        if best is None: best, val = e, v
        else: p = v < val; best = np.where(p[..., None], e, best); val = np.minimum(v, val)
    return best


def sky(h, w):
    """横着扫开的云，左上和右上压着灰紫，靠近天边最亮"""
    k = w / 1600; y, x = np.mgrid[0:h, 0:w].astype(np.float32) / k; v = y / 1000
    c = mix(np.tile(hexc('#a5714f'), (h, w, 1)), hexc('#d98748'), soft(.0, .26, v)); c = mix(c, hexc('#efac5c'), soft(.2, .5, v)); c = mix(c, hexc('#fbd284'), soft(.44, .66, v)); c = mix(c, hexc('#c79a86'), soft(.70, .95, v))
    near = np.exp(-(np.hypot((x - 40) / 900, (y - 560) / 420)) ** 2); c = mix(c, hexc('#ffe3a0'), near * .62)
    wx = noise(h, w, 300 * k, 4, 11, 2.2) * 60 * k; wy = noise(h, w, 240 * k, 4, 12, 2.6) * 22 * k; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); warp = lambda a: cv2.remap(a, xx + wx, yy + wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    bank = warp(noise(h, w, 210 * k, 6, 21, 3.4)); thin = warp(noise(h, w, 70 * k, 5, 22, 6)); wisp = warp(noise(h, w, 34 * k, 5, 23, 9))
    corner = .9 * soft(.36, .02, v) * (np.exp(-((x - 100) / 520) ** 2) + .9 * np.exp(-((x - 1330) / 430) ** 2)) + .25 * soft(.45, .1, v)
    d = bank + corner * 1.5; c = mix(c, hexc('#8c6a66'), soft(.75, 1.35, d) * .70); c = mix(c, hexc('#6f5a68'), soft(1.5, 2.3, d) * .55); edge = soft(.62, .78, d) * soft(1.02, .82, d); c = mix(c, hexc('#f6bf7c'), G(edge, 3 * k) * .42)
    c = mix(c, hexc('#c97443'), soft(.7, 1.0, thin) * soft(.62, .3, v) * .55); c = mix(c, hexc('#ffdc97'), soft(.9, 1.2, wisp) * soft(.12, .42, v) * soft(.74, .5, v) * .62); c = mix(c, hexc('#9a6f7c'), soft(1.0, 1.35, warp(noise(h, w, 46 * k, 5, 24, 8))) * soft(.1, .3, v) * soft(.66, .4, v) * .45)
    return c


def film(a, e): return np.clip(1 - np.exp(-e * np.maximum(a, 0)), 0, 1) ** (1 / 2.2)


def look(folder):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); C, F = np.load(OUT / 'city.npz'), np.load(OUT / 'front.npz'); q, f = C['rgba'], F['rgba']; h, w = q.shape[:2]; k = w / 1600; y, x = np.mgrid[0:h, 0:w].astype(np.float32) / k; v = y / 1000; c = sky(h, w)
    # 烟：从烟囱口往右上飘，越远越散
    smoke = np.zeros((h, w), np.float32); curl = noise(h, w, 46 * k, 5, 31, 1.6)
    for i, (sx, sy, far) in enumerate(C['stacks']):
        X, Y = sx * 1600, (1 - sy) * 1000; t = np.maximum(x - X, 0); line = Y - 6 - 60 * (1 - np.exp(-t / 130)) - t * .10 + curl * (3 + t * .055); wide = 5 + t * .15; smoke = np.maximum(smoke, np.exp(-((y - line) / wide) ** 2) * np.exp(-t / 260) * (x > X - 3) * (.62 + .30 * curl).clip(0, 1) * np.clip(1.5 / far, .3, 1))
    a = q[..., 3:]; rgb = q[..., :3] / np.maximum(a, 1e-4); tone = film(rgb, 1.5); g = tone.mean(-1, keepdims=True); tone = g + (tone - g) * .85; d = np.where(q[..., 3] > .5, C['depth'], 9); fog = 1 - np.exp(-np.maximum(d - 1.6, 0) / 3.0); fog = np.clip(fog + .42 * soft(.60, .86, v), 0, .93); air = mix(np.tile(hexc('#d9935c'), (h, w, 1)), hexc('#a98a94'), soft(.62, .92, v)); lamp = np.clip(rgb.max(-1) - 1.6, 0, 1)
    town = mix(tone * np.array([.92, .74, .66], np.float32), air, fog); town = town + (hexc('#ffd37a') * (lamp * .75)[..., None]); c = c * (1 - a) + town * a; c = mix(c, hexc('#f0b483'), smoke * .60); c = mix(c, hexc('#b98f92'), soft(.66, 1.0, v) * .55)
    for bx, by, s, t in ((772, 118, 1.5, .1), (212, 352, .95, -.15), (182, 420, .5, .2), (1216, 236, 1.05, .25), (1256, 262, .7, -.1), (1142, 312, .95, 0), (1396, 396, .9, -.2), (640, 262, .55, .1)):          # 羽兽的剪影：两片翅膀一扬一压
        pts = [(-20, -3), (-13, -7), (-6, -4), (-1, 1), (5, -5), (13, -13), (21, -15), (13, -7), (6, 1), (2, 5), (-3, 5), (-9, 0)]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32([((bx + (p * math.cos(t) - r * math.sin(t)) * s) * k * 16, (by + (p * math.sin(t) + r * math.cos(t)) * s) * k * 16) for p, r in pts])], 255, cv2.LINE_AA, 4); c = mix(c, hexc('#5a3a3c'), G(m / 255., .7 * k) * .82)
    rough = brush(np.float32(c), max(2, round(2.6 * k))); c = c * .25 + rough * .75; c = c + (c - G(c, 1.2 * k)) * .35
    # 跟前的梁：左边吃满夕阳，往右一路暗下去，底下化在雾里
    fa = f[..., 3:]; fr = f[..., :3] / np.maximum(fa, 1e-4); t = film(fr * (1.32 - .92 * soft(250, 1350, x))[..., None] * np.array([1.06, .92, .74], np.float32), 1.35); t = mix(t, hexc('#3b3540'), soft(300, 1500, x) * .30); g = t.mean(-1, keepdims=True); t = g + (t - g) * .90; t = mix(t, hexc('#b08c8c'), soft(760, 1000, y) * .42); t = brush(np.float32(t), max(2, round(1.5 * k))) * .6 + t * .4
    glow = G(np.clip(c.mean(-1) - .72, 0, 1), 40 * k); t = 1 - (1 - np.clip(t, 0, 1)) * (1 - (glow * .55)[..., None] * hexc('#ffb45c')); rng = np.random.default_rng(2); put = lambda q: np.clip(q * 255 + rng.uniform(-.5, .5, q.shape), 0, 255).astype(np.uint8)
    c = np.clip(c, 0, 1); cv2.imwrite(str(folder / 'dusk-back.png'), put(c[..., ::-1])); cv2.imwrite(str(folder / 'dusk-front.png'), put(np.dstack([t[..., ::-1], fa]))); cv2.imwrite(str(folder / 'dusk.png'), put((c * (1 - fa) + t * fa)[..., ::-1])); print('黄昏', w, h)


rust() if sys.argv[1] == 'rust' else look(sys.argv[2])
