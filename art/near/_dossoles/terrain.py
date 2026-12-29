"""玻利瓦尔的地貌：平原上一块块带垄的田、田埂的树、最南一条雨林和往北伸的树海、北边高原的碎石、多索雷斯往北的航道压痕、城脚抹平。
照 docs/near-art/bolivar.md 第 4 节。山、国境、海岸不动，新加的起伏都在 1 个单位以内。"""
import math, numpy as np
A = np.array([.940, -.342]); B = np.array([.342, .940])          # 垄沿 A 走，正好横着接北偏东 20 度的低光；B 是跨垄的方向
RAIL = [(207, 291), (216, 298), (226, 306), (235, 311.8), (249, 313.2), (263, 314.6), (276, 313), (288, 315), (300, 319)]
DENT = [(238, 246), (240, 236), (243, 224), (247, 208)]


def crowns(g, f, seed, lo=.45, hi=1.0, squash=.85):
    """树冠：每格一棵，大小不一，扁顶。返回 0～1 的鼓包，和每棵树的随机数"""
    def fn(acc, dx, dy, r, s):
        R = lo + (hi - lo) * r; t = np.sqrt(np.maximum(1 - (dx * dx + dy * dy) / (R * R * squash), 0)) * (.55 + .45 * r)
        if acc is None: return [t, r * 1.]
        k = t > acc[0]; return [np.where(k, t, acc[0]), np.where(k, r, acc[1])]
    return g.cells(fn, f, seed)


def fields(g, ok):
    """一块块大小不一的田。ok 是能种的地方（0～1）。返回每个点的田号、离田边多远、沿垄和跨垄的坐标"""
    r = np.random.default_rng(11); p = g.xx * A[0] + g.yy * A[1] + g.noise(.030, 21, 3) * 2.2; q = g.xx * B[0] + g.yy * B[1] + g.noise(.026, 22, 3) * 2.0
    qe = np.cumsum(np.concatenate([[q.min() - 1], r.uniform(4.2, 8.6, 200)])); b = np.clip(np.searchsorted(qe, q) - 1, 0, 199).astype(np.int32); n = 64; W = r.uniform(5.5, 15., (200, n)); pe = p.min() - r.uniform(1, 12, (200, 1)) + np.cumsum(W, 1); i = np.zeros(p.shape, np.int32)
    for j in range(n - 1): i += p > pe[b, j]
    i = np.minimum(i, n - 1); lo = np.where(i > 0, pe[b, np.maximum(i - 1, 0)], -1e9); e = np.minimum(np.minimum(q - qe[b], qe[b + 1] - q), np.minimum(p - lo, pe[b, i] - p)); k = b * n + i; T = r.random((200 * n, 8)).astype(np.float32); cnt = np.bincount(k.ravel(), minlength=200 * n) + 1e-6; m = lambda a: (np.bincount(k.ravel(), np.asarray(a, np.float64).ravel(), 200 * n) / cnt).astype(np.float32)
    return k, e, p, q, T, m


def level(g, q, r0, r1, down=0.):
    """把一座小地方脚下抹平：r0 以内全平，到 r1 过渡完"""
    x, y = q['at']; d = np.hypot(g.xx - x, g.yy - y) / q['r']; lvl = float(np.percentile(g.H[d < .9], 50)); g.H = g.H + (lvl - down - g.H) * (1 - g.ramp(d, r0, r1)) * g.land


def shape(g):
    level(g, g.L['cities']['shiyanchang'], 1.08, 1.42, .12)          # 先抹平再长树，树才接得上他那圈林子
    xx, yy, ramp, noise, S = g.xx, g.yy, g.ramp, g.noise, g.S; L = g.L; own = g.own; CT = {**L['cities'], **L['hamlets']}
    # 城占掉的地方不种
    town = np.zeros_like(g.H)
    for n, q in CT.items(): d = np.hypot(xx - q['at'][0], yy - q['at'][1]) / q['r']; town = np.maximum(town, 1 - ramp(d, *((.80, .95) if n in ('zhongzhiyuan', 'cunzi', 'laounida', 'daxinde') else (.98, 1.12))))
    # 雨林：y 350 以下一条，加上往北伸的树海
    n1 = noise(.035, 31, 4) * 5 + noise(.11, 32, 3) * 2; south = ramp(yy + n1, 340, 356) * ramp(xx + n1, 178, 200) * (1 - ramp(xx + n1, 274, 294)); hx, hy = CT['shiyanchang']['at']; tong = 1 - ramp(np.hypot((xx - (hx - 9)) / 15.5, (yy - 336) / 19.5) + n1 * .030, .66, 1.12); tong = np.maximum(tong, 1 - ramp(np.hypot(xx - hx, yy - hy) / 13.5 + n1 * .03, .80, 1.12)); keep = np.maximum(ramp(np.hypot(xx - 204, yy - 334), 12, 15), 0) * ramp(np.hypot(xx - 297, yy - 347), 11, 14)
    jung = np.clip(np.maximum(south, tong), 0, 1) * g.land * keep * (1 - (town if True else 0) * (np.hypot(xx - hx, yy - hy) > 14)); core = np.hypot(xx - hx, yy - hy) / CT['shiyanchang']['r']; jung = jung * ramp(core, .90, 1.04)
    jsoft = jung
    heart = np.exp(-(np.hypot((xx - 250) / 17, (yy - 336) / 17)) ** 3)          # 树海中心，照不进光
    c1, r1 = crowns(g, .46, 41, .55, 1.05); c2, r2 = crowns(g, 1.05, 42, .5, 1.0); crown = np.maximum(c1, c2 * .55 + .1 * (c2 > 0)) + noise(.9, 43, 3) * .16; jr = np.where(c1 > c2 * .55, r1, r2); jung = ramp(jsoft - (.10 + .72 * jr), -.02, .06) * ((c1 > .04) | (jsoft > .92)); edge = g.blur(jung, .16)
    g.H = g.H + edge * (np.clip(crown, 0, 1.2) * 1.9 + .35) * S
    # 田：看每块田的中心在不在能种的地方
    hill = g.hill; near = np.zeros_like(g.H)
    for n, q in CT.items(): near = np.maximum(near, np.exp(-(np.hypot(xx - q['at'][0], yy - q['at'][1]) / (q['r'] + 15)) ** 2) * (1.15 if n in ('zhongzhiyuan', 'cunzi') else .95))
    slp = g.slope(2.0); ok = own * g.land * (1 - ramp(slp, .30, .62)) * (1 - ramp(hill, .75, 1.0) * ramp(slp, .16, .34)) * (1 - ramp(jsoft, .02, .25)) * (1 - town) * ramp(yy, 246, 254); k, e, p, q, T, m = fields(g, ok); fok = m(ok); mx_, my_ = m(xx), m(yy); mn = m(near + noise(.028, 23, 3) * .30); dry = ramp(xx + noise(.03, 24, 3) * 4, 280, 298) * (1 - ramp(yy, 334, 342))
    use = (fok > .30) & (mn - .62 * m(dry) + .34 * (T[:, 0] - .5) > .10); on = use[k] * ok; on = np.clip(on * 1.6, 0, 1) * ramp(e, .10, .38)
    s_ = ramp(my_, 276, 322)[None][0]; u = T[:, 1]; kind = np.where(u < .50, 0, np.where(u < .50 + .20 * (1 - s_) + .02, 1, np.where(u < .70 + .09 * s_, 2, np.where(u < .88, 3, 4))))          # 0 晒成桃金的熟田 1 贴地的瓜菜 2 咖啡 3 甘蔗 4 刚翻的红土
    kd = kind[k]; hi = np.array([.27, .13, .34, .48, .09], np.float32)[kd]; gap = np.array([.80, .74, .90, .68, .64], np.float32)[kd] * (.92 + .2 * T[k, 2]); tl = (T[k, 3] - .5) * .34; w = (q + p * tl) / gap + noise(.22, 25, 2) * .10; ph = .5 + .5 * np.cos(2 * np.pi * w); row = ramp(ph, .22, .80); plant = noise(1.7, 26, 2) * .5; bush = .5 + .5 * np.cos(2 * np.pi * (p / (gap * .95) + np.floor(w + .5) * .5)); lump = np.where(kd == 2, .25 + .75 * ramp(bush, .15, .7), np.where(kd == 1, .55 + .45 * ramp(bush + plant, .2, .9), .82 + .35 * plant)); rowh = row * np.clip(lump, 0, 1.3)
    g.H = g.H + on * rowh * hi
    # 田埂的树、铁路两边的香蕉林、坡上的针叶林
    hedge = use[k] * ok * (1 - ramp(e, .30, .62)) * (T[k, 4] > .60) * ramp(noise(.16, 27, 3), -.05, .30); rl = g.path(RAIL); ban = ok * np.exp(-((rl - 1.9) / .85) ** 2) * ramp(noise(.07, 28, 3), -.12, .16) * (1 - town); pin = np.clip(own + .35, 0, 1) * ramp(hill, .12, .4) * g.land * np.exp(-(np.hypot((xx - 257) / 20, (yy - 299) / 15)) ** 4) * ramp(noise(.09, 29, 4), .02, .22) * (1 - town) * (1 - jung)
    grove = own * g.land * (1 - on) * (1 - town) * (1 - jung) * ramp(noise(.055, 30, 5) + ramp(yy, 270, 330) * .16 - dry * .5, .24, .42) * ramp(yy, 252, 262) * (1 - ramp(hill, .5, .8)); wood = np.clip(np.maximum(np.maximum(hedge, ban), np.maximum(pin, grove)), 0, 1); c3, r3 = crowns(g, 1.35, 44, .5, 1.0); g.H = g.H + g.blur(ramp(wood, .2, .6), .12) * c3 * (.85 + .7 * pin) * S
    wood = ramp(wood, .2, .6) * (c3 > .12); wcr = np.clip(c3, 0, 1)
    # 北边高原和东边干地：碎石、矮仙人掌
    high = np.clip((1 - ramp(yy + noise(.05, 33, 3) * 4, 250, 262)) + dry * .8, 0, 1) * own * g.land * (1 - town); c4, r4 = crowns(g, 1.1, 45, .18, .62, 1.1); st = high * (r4 > .55) * c4 * ramp(noise(.08, 34, 3), -.15, .2); g.H = g.H + st * .75 * S
    # 航道：宽而浅的一道压痕
    dent = np.exp(-(g.path(DENT) / 3.4) ** 4) * g.land; g.H = g.H - dent * .55 * S
    # 垄间几处小水洼
    pud = on * (1 - row) * (kd != 4) * ramp(noise(.13, 35, 3) + ramp(yy, 290, 325) * .22, .50, .60) * ramp(yy, 286, 300)
    g.rl, g.town_ = rl, town
    return dict(fld=on, row=row * on, rowh=np.clip(rowh, 0, 1) * on, k0=on * (kd == 0), k1=on * (kd == 1), k2=on * (kd == 2), k3=on * (kd == 3), k4=on * (kd == 4), tone=T[k, 5] * use[k], jung=jung, jsoft=jsoft, crown=np.clip(crown, 0, 1) * edge, jr=jr, heart=heart * jung, wood=wood, wcr=wcr, pine=ramp(pin, .2, .6) * (c3 > .12), stone=np.clip(st * 2, 0, 1), high=high, dry=dry * own, dent=dent, pud=pud, rail=np.exp(-(rl / .30) ** 2) * own * (1 - town))


def after(g):
    """城脚抹平：每座城落脚的地方归到一个高度，只动城盖住的那块"""
    L = g.L; S = g.S; ramp = g.ramp
    for n, q in {**L['cities'], **L['hamlets']}.items():
        if n == 'shiyanchang': continue
        x, y = q['at']; r = q['r']; a = math.radians(q.get('rot', 0)); dx, dy = (g.xx - x) / r, -(g.yy - y) / r; u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        if n == 'duosuoleisi': m = (1 - ramp(np.abs(u), 1.00, 1.10)) * (1 - ramp(np.maximum(v, -v - .06), .74, .86)); box = m > .5
        else:
            d = np.hypot(dx * np.where(dx > 0, .90, 1), dy * np.where(dy < 0, .80, 1)) if n == 'zhongzhiyuan' else np.hypot(dx, dy)          # 种植园东南角的田被前面的坡挡住，那边多抹平一点
            m = 1 - ramp(d, *dict(tekema=(.90, 1.12), zhongzhiyuan=(.92, 1.2)).get(n, (.80, 1.15))); box = d < .9
        lvl = float(np.percentile(g.H[box], 62 if n == 'duosuoleisi' else 50)); amt = 1. if n in ('duosuoleisi', 'tekema', 'zhongzhiyuan') else .80; g.H = g.H + (lvl - g.H) * m * amt * g.land
