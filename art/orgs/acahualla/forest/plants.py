"""树、棕榈、灌木的模型：一片片叶子拼成一团团树冠。只用 numpy 算点，交给 scene.py 变成网格。"""
import numpy as np
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def ball(r, n): a = unit(r.normal(size=(n, 3))); return a
class M:
    """攒面：点、四边形、每个点的明暗（tone）、料子号"""
    def __init__(s): s.v, s.q, s.t, s.m, s.n = [], [], [], [], 0
    def add(s, v, q, tone, mat): s.v.append(v); s.q.append(q + s.n); s.t.append(np.broadcast_to(tone, len(v)).astype(np.float32)); s.m.append(np.full(len(q), mat)); s.n += len(v)
    def out(s): return np.concatenate(s.v).astype(np.float32), np.concatenate(s.q).astype(np.int32), np.concatenate(s.t), np.concatenate(s.m).astype(np.int32)
def cards(m, r, P, N, L, tone, mat=0, fat=.5):
    """P 处朝 N 的菱形叶片，长 L"""
    n = len(P); N = unit(N); T = unit(np.cross(N, ball(r, n))); B = np.cross(N, T); L = np.broadcast_to(L, n)[:, None]; v = np.stack([P - T * L * .5, P + B * L * fat * .5 - N * L * .06, P + T * L * .55 - N * L * .10, P - B * L * fat * .5 - N * L * .06], 1).reshape(-1, 3)
    m.add(v, np.arange(n * 4).reshape(n, 4), np.repeat(np.broadcast_to(tone, n), 4), mat)
def blob(m, c, R, tone, mat=1, n=(7, 10), sq=.8):
    """里面挡光的暗芯"""
    a, b = np.linspace(0, np.pi, n[0]), np.linspace(0, 2 * np.pi, n[1] + 1); v = np.array([(c[0] + R * np.sin(p) * np.cos(q), c[1] + R * np.sin(p) * np.sin(q), c[2] + R * sq * np.cos(p)) for p in a for q in b]); w = n[1] + 1; m.add(v, np.array([(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(n[0] - 1) for j in range(n[1])]), tone, mat)
def tube(m, P, R, mat=2, k=7, tone=.5):
    P = np.array(P, float); v = []
    for i, p in enumerate(P):
        t = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); u = unit(np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0))); w = np.cross(t, u); v += [p + (u * np.cos(q) + w * np.sin(q)) * R[i] for q in np.linspace(0, 2 * np.pi, k, endpoint=False)]
    m.add(np.array(v), np.array([(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(P) - 1) for j in range(k)]), tone, mat)
def crown(m, r, puffs, leaf, per, rad, high, z0, flat=.8, droop=0.):
    """一棵树的冠：puffs 团叶子摆在一个扁球的上半面，最外圈低一点"""
    ga = np.pi * (3 - 5 ** .5)
    for i in range(puffs):
        f = np.sqrt((i + .5) / puffs); a = i * ga + r.uniform(-.35, .35); d = f * rad * r.uniform(.86, 1.05); z = z0 + high * np.sqrt(max(0, 1 - (f * .96) ** 2)) * r.uniform(.86, 1.08) - droop * f * f; R = rad * r.uniform(.26, .42) * (1.15 - .30 * f); c = np.array([d * np.cos(a), d * np.sin(a), z])
        n = int(per * (R / (rad * .34)) ** 2); D = ball(r, n); D[:, 2] = np.where(D[:, 2] < -.35, -D[:, 2], D[:, 2]); s = r.uniform(.78, 1.10, n) * R; P = c + D * s[:, None] * (1, 1, flat); N = D * .75 + (0, 0, .35) + r.normal(size=(n, 3)) * .34
        h = np.clip((P[:, 2] - z0) / high, 0, 1.2); tone = np.clip(.18 + .45 * h + .28 * (D[:, 2] * .5 + .5) + .10 * (s / R - .9) * 4 + r.normal(0, .07, n), 0, 1); cards(m, r, P, N, leaf * r.uniform(.7, 1.3, n), tone); blob(m, c, R * .80, .12, sq=flat)
def tree(seed, kind, more=1., small=1.):
    """kind：dome 圆冠，flat 平顶高树，tall 高而窄；半径约 6 米，根在原点；more 叶子多几倍，small 叶子小到几成（近处用）"""
    r = np.random.default_rng(seed); m = M()
    if kind == 'dome': crown(m, r, 21, .86 * small, 320 * more, 5.6, 5.6, 4.6, droop=1.6); tube(m, [(0, 0, -2), (.2, .1, 5), (.1, .3, 10)], [.6, .42, .3])
    if kind == 'flat':
        crown(m, r, 19, .80 * small, 300 * more, 7.0, 3.0, 13.0, .66, 1.8); tube(m, [(0, 0, -2), (.4, .1, 8), (.2, .4, 13)], [.75, .5, .4])
        for i in range(6): a = i * 1.05 + r.uniform(-.2, .2); tube(m, [(.2, .3, 10), (2.4 * np.cos(a), 2.4 * np.sin(a), 12.6), (4.6 * np.cos(a), 4.6 * np.sin(a), 13.8)], [.32, .22, .10], k=5)
    if kind == 'tall': crown(m, r, 18, .80 * small, 300 * more, 4.2, 7.6, 4.8, .95, 1.4); tube(m, [(0, 0, -2), (0, 0, 8)], [.5, .35])
    return m.out()
def frond(m, r, base, a, L, up, w, mat=0, n=11, tone=.6):
    """一根羽状叶：中间一条梗，两排小叶往下垂"""
    t = np.linspace(0, 1, n); d = np.array([np.cos(a), np.sin(a), 0]); P = base + d * (L * t)[:, None] * (1 - .12 * t[:, None]) + np.array([0, 0, 1.]) * (L * (up * t - (.55 + up * .75) * t ** 2.1))[:, None]; side = np.array([-np.sin(a), np.cos(a), 0]); V, T = [], []
    for i in range(1, n):
        for s in (-1, 1):
            q = w * np.sin(np.pi * (.12 + .82 * t[i])) * r.uniform(.85, 1.1); g = unit(P[i] - P[i - 1]); p = P[i - 1] * .5 + P[i] * .5; e = p + side * s * q + g * q * .45 - np.array([0, 0, 1.]) * q * .42; b = g * L / n * .46; V += [p - b, p + b, e + b * .25, e - b * .25]; T += [tone] * 2 + [min(1, tone + .2)] * 2
    m.add(np.array(V), np.arange(len(V)).reshape(-1, 4), np.array(T), mat)
def palm(seed, h=9.):
    r = np.random.default_rng(seed); m = M(); lx, ly = r.uniform(-.24, .24, 2) * h; t = np.linspace(0, 1, 7); tube(m, [(lx * q * q, ly * q * q, h * q - 1 * (q == 0)) for q in t], list(.26 - .10 * t)); c = np.array([lx, ly, h])
    for i in range(17): frond(m, r, c, i * 2.4 + r.uniform(-.2, .2), r.uniform(3.2, 4.3), r.uniform(-.1, .85) if i > 4 else r.uniform(.7, 1.1), r.uniform(.75, 1.0), tone=r.uniform(.4, .75))
    return m.out()
def bush(seed):
    r = np.random.default_rng(seed); m = M()
    for i in range(6): c = np.array([*r.uniform(-.8, .8, 2), r.uniform(.3, .8)]); D = ball(r, 90); D[:, 2] = np.abs(D[:, 2]); cards(m, r, c + D * r.uniform(.7, 1.1, 90)[:, None], D + (0, 0, .3), r.uniform(.4, .8, 90), np.clip(.25 + .5 * D[:, 2] + r.normal(0, .08, 90), 0, 1)); blob(m, c, .72, .1, n=(5, 7))
    return m.out()
def fern(seed):
    r = np.random.default_rng(seed); m = M()
    for i in range(12): frond(m, r, np.array([0, 0, .1]), i * 2.4 + r.uniform(-.2, .2), r.uniform(1.1, 1.8), r.uniform(.5, 1.2), r.uniform(.30, .42), n=9, tone=r.uniform(.35, .7))
    return m.out()
def vine(seed):
    """崖上垂下来的藤：一条条叶子往下挂"""
    r = np.random.default_rng(seed); m = M()
    for i in range(9): n = int(r.uniform(16, 46)); x = r.uniform(-1.6, 1.6); z = -np.arange(n) * .20; P = np.stack([x + .12 * np.sin(z * 1.3 + i), -.35 + r.normal(0, .10, n) - .1 * i % .3, z + .5], 1); cards(m, r, P, np.stack([r.normal(0, .5, n), np.full(n, -1.), np.full(n, .5)], 1), r.uniform(.30, .62, n), np.clip(.62 + z / 14 + r.normal(0, .1, n), 0, 1))
    return m.out()

# ── 走到跟前看的几种：档案画面用 ─────────────────────────────
def fern_fine(seed, L=(1.2, 1.9)):
    r = np.random.default_rng(seed); m = M()
    for i in range(15): frond(m, r, np.array([0, 0, .08]), i * 2.4 + r.uniform(-.2, .2), r.uniform(*L), r.uniform(.6, 1.3), r.uniform(.24, .34), n=30, tone=r.uniform(.3, .75))
    return m.out()
def broad(seed, k=7, L=(1.3, 2.2)):
    """芭蕉、海芋一类的大叶子：中脉弯下去，两边微微翻起，一条条侧脉"""
    r = np.random.default_rng(seed); m = M()
    for i in range(k):
        a, l, up, w = i * 2.4 + r.uniform(-.3, .3), r.uniform(*L), r.uniform(.7, 1.5), r.uniform(.17, .26); d, s = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]); nt, ns = 27, 9; t = np.linspace(0, 1, nt)[:, None]; q = np.linspace(-1, 1, ns)[None]
        x = l * (.30 + .75 * t); z = l * (.30 + .75 * t) * up - l * (.55 + .5 * up) * (.3 + .75 * t) ** 2.1 * .9; wd = l * w * np.sin(np.pi * np.clip(t * .97 + .03, 0, 1) ** .8) ** .8; lift = .32 * wd * np.abs(q) ** 1.5 - .05 * wd * np.sin(t * 60) * np.abs(q); P = d * (x + 0 * q)[..., None] + s * (q * wd)[..., None] + np.array([0, 0, 1.]) * (z + lift)[..., None]; tone = np.clip(r.uniform(.35, .65) + .13 * np.sin(t * 58 - np.abs(q) * 5) + .30 * (np.abs(q) < .08) - .10 * np.abs(q), 0, 1); I = np.arange(nt * ns).reshape(nt, ns)
        m.add(P.reshape(-1, 3), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), tone.reshape(-1), 0); h = np.linspace(0, 1, 7); tube(m, [d * l * .34 * e + np.array([0, 0, 1.]) * (l * .30 * up * e ** .8) for e in h], list(.028 - .012 * h), 0, 6, .35)
    return m.out()
def shrub(seed, leaf=.15):
    r = np.random.default_rng(seed); m = M()
    for i in range(9): c = np.array([*r.uniform(-.7, .7, 2), r.uniform(.2, 1.0)]); n = 420; D = ball(r, n); D[:, 2] = np.where(D[:, 2] < -.3, -D[:, 2], D[:, 2]); cards(m, r, c + D * (.55 * r.uniform(.55, 1.12, n))[:, None], D * .6 + (0, 0, .5) + r.normal(size=(n, 3)) * .3, leaf * r.uniform(.7, 1.3, n), np.clip(.30 + .42 * D[:, 2] + r.normal(0, .10, n), 0, 1), fat=.42); blob(m, c, .36, .05, n=(5, 7))
    return m.out()
