"""新沃尔西尼法院，照 Avg_bg_56_g5（白天）和 g6（夜里）：正面在南。官方图里认得出它的几样：
束状的柱子，底下像喇叭裤一样撇开；转角墩子正中一道竖缝（夜里发光），侧面几根竖棱，立在带小方孔的底座上；檐下一排吊下来的石块；
檐上一排高低起伏的竖石板，正中最高，有一块发粉；后面退一层带方格的顶楼；底座侧面一排小竖口；宽台阶两边是斜的挡墙。
屋顶官方没有画过，中间那条玻璃天窗是自己加的（大厅采光，夜里透光）。"""
import math, random
from kit import G
W, D, H = 60.0, 34.0, 19.0                      # 宽、深、柱子高
BASE, EAVE, CROWN = 3.4, 0, 0
s3 = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t)))
ZS = (0, .25, .55, .95, 1.5, 2.2, 3.1, 4.3, 6.0, 9.0, 13.0, H - 1.9, H - 1.3, H - .8, H - .35, H)

def fluted(w, d, n, m, g=.22, lip=.5):
    """束柱的截面：前后各 n 道棱、两侧各 m 道，棱之间凹进去 g"""
    P = []
    def side(L, k): u = L / k; return [(i * u + a * u, g if q else 0) for i in range(k) for a, q in ((lip / 2 - .08, 0), (lip / 2 + .04, 1), (1 - lip / 2 - .04, 1), (1 - lip / 2 + .08, 0))]
    for t, e in side(w, n): P.append((-w / 2 + t, -d / 2 + e))
    for t, e in side(d, m): P.append((w / 2 - e, -d / 2 + t))
    for t, e in side(w, n): P.append((w / 2 - t, d / 2 - e))
    for t, e in side(d, m): P.append((-w / 2 + e, d / 2 - t))
    return P

def pier(g, k, x, y, z0, w, d, n=3, m=3, flare=.42, cap=.20, h=H, fx=1, fy=1, lean=0):
    """一根束柱：底下撇开，顶上略收再张成柱头。fx、fy 是往两个方向各撇多少"""
    P = fluted(w, d, n, m); R = []
    for z in [q * h / H for q in ZS]:
        f = flare * math.exp(-z / 1.75); c = cap * s3((z - h + 1.9) / 1.6); kx, ky = 1 + f * fx + c, 1 + f * fy + c; R.append([(x + px * kx + lean * f * w, y + py * ky, z0 + z) for px, py in P])
    g.loft(k, R)

def pylon(g, x, y, z0, sx, sy):
    """转角墩子。sx、sy 指墩子朝外的方向（东 1 西 -1，北 1 南 -1）"""
    w, d = 7.4, 6.2; g.box('stone@.10', x - w / 2 - .9, y - d / 2 - .9, 0, x + w / 2 + .9, y + d / 2 + .9, z0 + .1); g.box('stonel@.08', x - w / 2 - 1.05, y - d / 2 - 1.05, z0 + .1, x + w / 2 + 1.05, y + d / 2 + 1.05, z0 + .55)
    for i in range(3):                                                          # 底座上的小方孔
        for j in range(2): u = x - 2.5 + i * 2.5 + (j % 2) * .6; f = y + sy * (d / 2 + .92); g.box('void', u, min(f, f + sy * .02), 1.0 + j * 1.1, u + .36, max(f, f + sy * .02), 1.36 + j * 1.1)
    z = z0 + .55; h = H - .55; g.box('stone@.10', x - w / 2 + .5, y - d / 2 + .5, z, x + w / 2 - .5, y + d / 2 - .5, z + h)
    f = y + sy * (d / 2 - .45)
    for q, ww in ((-1, 2.1), (1, 2.1)): pier(g, 'slab@.05', x + q * 1.55 - sx * .5, f, z, ww, 1.5, 2, 2, .20, .05, h, .5, 1.2)       # 正面两片，当中留一道缝
    g.box('slot', x - sx * .5 - .34, f - .30, z + .8, x - sx * .5 + .34, f + .30, z + h - 2.6); g.box('void', x - sx * .5 - .5, min(f, f - sy * .4), z, x - sx * .5 + .5, max(f, f - sy * .4), z + h)
    for i in range(5): pier(g, ('slab@.05', 'slabl@.05')[i % 2], x + sx * (w / 2 - .35), y - d / 2 + .75 + i * (d - 1.5) / 4, z, 1.5, 1.02, 2, 1, .62, .06, h + (.0, .5, .2, .7, .1)[i], 1.25, .25, .30 * sx)  # 朝外那一侧的几根竖棱
    pier(g, 'slabl@.05', x + sx * (w / 2 - 1.05), f, z, 1.1, 1.4, 2, 1, .5, .06, h + .3, 1.0, 1.0, .2 * sx)

def crown(g, r, p, q, y, z, face, peak, k0=1.0, deep=2.3):
    """檐上的石板：从 p 到 q 一片挨一片，宽窄、前后、高低都不一样，正中最高。face 把（沿墙走多远，往外多少，高）换成坐标"""
    t = p; mid, half = (p + q) / 2, (q - p) / 2; i = 0
    while t < q - .4:
        w = min((r.uniform(2.6, 4.4), r.uniform(.75, 1.1), r.uniform(.8, 1.3), r.uniform(1.8, 3.0), r.uniform(.7, 1.0))[i % 5], q - t); c = t + w / 2; e = 1 - abs((c - mid) / half); lift = 2.3 + peak * s3(e * 1.25) * (.86 + .14 * r.random()) + (0, .75, -.30, .15, .95)[i % 5]; out = (.15, .75, .45, .0, .85)[i % 5] + .35 * s3(e * 1.4); tilt = (.30 if c < mid else -.30) * w * r.choice((.4, 1, 1.3)); key = 'pink@.06' if abs(c - mid + 3.4) < 1.7 else ('slab@.07', 'slabl@.06', 'slab@.06', 'slabl@.07', 'slabd@.06')[i % 5]; n = 1 if w > 2.4 else max(1, round(w / .8)); gap = .07
        P = [(t + gap, out)]
        for j in range(1, n): u = t + w * j / n; P += [(u - .09, out), (u - .05, out - .20), (u + .05, out - .20), (u + .09, out)]      # 板面上的细槽
        P += [(t + w - gap, out), (t + w - gap, -deep), (t + gap, -deep)]; top = lambda u: z + lift + tilt * ((u - t) / w - .5) * 2 * .5
        R = [[face(u, o, z) for u, o in P], [face(u, o * (.94 if o > 0 else 1) - (.12 if o > -1 else 0), top(u) - .25) for u, o in P], [face(u, (o - .30) if o > -1 else o + .2, top(u)) for u, o in P]]
        if face(0, 1, 0)[1] - face(0, 0, 0)[1] < 0 or face(0, 1, 0)[0] - face(0, 0, 0)[0] > 0: pass
        g.loft(key, R); t += w; i += 1

def build(cx, cy):
    """正面台阶的脚落在 cy-D/2-8。返回攒好的面，和要亮的几处位置"""
    g = G(); r = random.Random(11); x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; Z = BASE; px = x1 - 8.4
    # 底座：东西两侧一排小竖口
    g.box('stoned@.10', x0 + 1.2, y0 + .6, 0, x1 - 1.2, y1 - .5, Z - .45); g.box('stonel@.10', x0 + .8, y0 + .2, Z - .45, x1 - .8, y1 - .1, Z)
    for i in range(12):
        for sx in (-1, 1): u = y0 + 9.2 + i * 1.5; f = sx * (x1 - 1.2); g.box('void', min(f, f + sx * .03), u, 1.0, max(f, f + sx * .03), u + .34, 2.1)
    # 台阶：十二级，两边斜挡墙和一对石墩
    n = 12; run = .62; a, b = x0 + 9.4, x1 - 9.4
    for i in range(n): f = y0 - run * (n - i); top = Z * (i + 1) / n - .02; g.box('riser', a, f + .05, 0, b, y0 + 1.2, top - .07); g.box('step@.03', a, f, top - .07, b, y0 + 1.2, top)
    for u in (-px * .36, px * .36):
        P = [(u, y0 - run * (n - i) + .2, Z * (i + 1) / n + .95) for i in (0, n - 1)]; g.tube('iron', [(u, P[0][1] - .5, .95)] + P + [(u, P[1][1] + .8, Z + .95)], .07, 6); [g.tube('iron', [(u, y0 - run * (n - i) + .2, Z * i / n), (u, y0 - run * (n - i) + .2, Z * (i + 1) / n + .95)], .05, 5) for i in range(0, n, 3)]
    for sx in (-1, 1):
        u0, u1 = sx * (b + .1), sx * (b + 1.9); P = [(min(u0, u1), 0), (max(u0, u1), 0)]; L, R_ = min(u0, u1), max(u0, u1); yf = y0 - run * n - .5
        g.add('stonel@.10', [(L, yf, 0), (R_, yf, 0), (R_, y0 + .6, 0), (L, y0 + .6, 0), (L, yf, .9), (R_, yf, .9), (R_, y0 + .6, Z + .9), (L, y0 + .6, Z + .9)], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
        c = (L + R_) / 2; g.cbox('stone@.08', c, yf - .3, 0, 3.0, 3.0, 1.0); g.cbox('stonel@.08', c, yf - .3, 1.0, 2.3, 2.3, .9); g.cbox('stone@.06', c, yf - .3, 1.9, 2.7, 2.7, .32)
        c = sx * (b + 4.6); g.add('stone@.10', [(c - 2.6, y0 - 4.8, 0), (c + 2.6, y0 - 4.8, 0), (c + 2.6, y0 - .4, 0), (c - 2.6, y0 - .4, 0), (c - 2.6, y0 - 4.8, .7), (c + 2.6, y0 - 4.8, .7), (c + 2.6, y0 - .4, 3.6), (c - 2.6, y0 - .4, 3.6)], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])       # 墩子前的斜坡石
    # 墩子
    for sx in (-1, 1):
        for sy in (-1, 1): pylon(g, sx * (x1 - 4.6), sy * (y1 - 3.9), Z, sx, sy)
    # 门廊：深处的墙、三扇高铜门、门上的横窗、壁柱、天花
    px, back = x1 - 8.4, y0 + 8.2; g.box('inner', -px, back, Z, px, back + 1, Z + H); g.box('inner', -px, y0 + 1, Z + H - .5, px, back, Z + H); g.box('floor', -px, y0 + .6, Z - .05, px, back, Z + .04)
    for i in range(-2, 3):
        u = i * 7.0; tall = 10.5 if abs(i) < 2 else 7.5
        g.box('stoned@.06', u - 2.1, back - .35, Z, u + 2.1, back, Z + tall + .7); g.box('door', u - 1.55, back - .40, Z, u + 1.55, back - .30, Z + tall)
        for q in (-1.55, -.06, 1.45): g.box('bronze@.02', u + q, back - .50, Z, u + q + .11, back - .36, Z + tall)
        for q in range(1, 7): g.box('bronze@.02', u - 1.55, back - .47, Z + tall * q / 7, u + 1.55, back - .37, Z + tall * q / 7 + .10)
        g.box('high', u - 1.55, back - .42, Z + tall + 1.5, u + 1.55, back - .3, Z + H - 2.6) if tall < 9 else g.box('high', u - 1.55, back - .42, Z + tall + 1.3, u + 1.55, back - .3, Z + H - 2.2)
    for i in range(-3, 4): pier(g, 'inner', i * 7.0 - 3.5 * 0 + 3.5, back - .2, Z, 1.3, .8, 2, 1, .15, .15) if abs(i * 7 + 3.5) < px - 1 else None
    # 正面六根大束柱，东西两侧各五根
    m = 6; span = 2 * px
    for i in range(m): pier(g, 'slab@.05', -px + span * (i + .5) / m, y0 + 2.0, Z, 2.45, 2.45, 3, 3, .46, .20)
    for sx in (-1, 1):
        g.box('inner', min(sx * (x1 - 6.8), sx * (x1 - 7.6)), y0 + 6, Z, max(sx * (x1 - 6.8), sx * (x1 - 7.6)), y1 - 6, Z + H)
        for i in range(5): u = y0 + 8.4 + (D - 16.8) * (i + .5) / 5 ; pier(g, 'slab@.05', sx * (x1 - 2.6), u, Z, 1.7, 1.7, 2, 2, .42, .2)
    g.box('stone@.1', x0 + 7, y1 - 1.6, Z, x1 - 7, y1 - .8, Z + H)
    # 檐：横梁、吊石、厚檐
    z = Z + H; g.box('stone@.08', x0 + 1.0, y0 + .5, z, x1 - 1.0, y1 - .6, z + 1.5); g.box('stonel@.06', x0 + .6, y0 + .1, z + 1.5, x1 - .6, y1 - .2, z + 1.9)
    for i in range(34): u = x0 + 1.4 + (W - 2.8) * (i + .5) / 34; g.box('stone@.05', u - .36, y0 - 1.7, z + .55, u + .36, y0 + .5, z + 2.5); g.box('stoned@.04', u - .22, y0 - 1.4, z + .05, u + .22, y0 + .5, z + .60)
    for i in range(18):
        v = y0 + 1.4 + (D - 2.8) * (i + .5) / 18
        for sx in (-1, 1): a_, b_ = sx * (x1 - .6), sx * (x1 + 1.5); g.box('stone@.05', min(a_, b_), v - .36, z + .55, max(a_, b_), v + .36, z + 2.5)
    g.box('stonel@.10', x0 - 1.9, y0 - 2.2, z + 2.4, x1 + 1.9, y1 + 1.2, z + 3.3); g.box('stone@.08', x0 - 1.5, y0 - 1.8, z + 3.3, x1 + 1.5, y1 + .9, z + 3.7); z += 3.7; EV = z
    # 檐上的竖石板：南面最高，东西两面矮一截
    crown(g, r, x0 - .9, x1 + .9, y0, z, lambda u, o, h: (u, y0 - .5 - o, h), 5.4)
    crown(g, r, y0 + 2.4, y1 - .6, 0, z, lambda u, o, h: (x1 + .3 + o, u, h), 3.4); crown(g, r, -(y1 - .6), -(y0 + 2.4), 0, z, lambda u, o, h: (x0 - .3 - o, -u, h), 3.4)
    g.box('stoned@.08', x0 - .6, y1 - .6, z, x1 + .6, y1 + .5, z + 2.0)
    # 屋面：分块的防水层、排水沟、检修道
    g.box('roof', x0 + 1.4, y0 + 1.6, z - .2, x1 - 1.4, y1 - .6, z + .14)
    for sx in (-1, 1): g.box('gutter', sx * 26.4 - .3, y0 + 2.4, z + .14, sx * 26.4 + .3, y1 - 1.4, z + .17)
    g.box('gutter', x0 + 3.2, y0 + 2.6, z + .14, x1 - 3.2, y0 + 3.2, z + .17)
    for i in range(9): u = x0 + 6.5 + i * 5.9; g.cbox('metal@.04', u, y0 + 4.3, z + .14, 1.0, .7, .5 + .2 * (i % 2)) if i in (1, 5, 7) else None
    # 顶楼：四面带方格，厚檐，一排小齿
    ax, a0, a1, ah = 21.5, -6.6, 13.4, 6.2; g.box('stone@.10', -ax, a0, z, ax, a1, z + ah)
    for i in range(9):
        u = -ax + 2 * ax * (i + .5) / 9; g.box('stoned', u - 1.55, a0 - .02, z + 1.4, u + 1.55, a0 + .3, z + 4.6)
        for q in (-1.75, 1.55): g.box('stonel@.04', u + q, a0 - .30, z + 1.2, u + q + .2, a0, z + 4.8)
        g.box('stonel@.04', u - 1.75, a0 - .30, z + 4.6, u + 1.75, a0, z + 4.8); g.box('stonel@.04', u - 1.75, a0 - .30, z + 1.2, u + 1.75, a0, z + 1.4); g.box('stonel@.03', u - 1.0, a0 - .16, z + 2.6, u + 1.0, a0, z + 3.1)
    for sx in (-1, 1):
        for i in range(4):
            v = a0 + (a1 - a0) * (i + .5) / 4; f = sx * ax
            for q0, q1, h0, h1 in ((-1.75, -1.55, 1.2, 4.8), (1.55, 1.75, 1.2, 4.8), (-1.75, 1.75, 4.6, 4.8), (-1.75, 1.75, 1.2, 1.4)): g.box('stonel@.04', min(f, f + sx * .3), v + q0, z + h0, max(f, f + sx * .3), v + q1, z + h1)
    for i in range(62): u = -ax - .2 + (2 * ax + .4) * (i + .5) / 62; g.box('stonel', u - .19, a0 - .55, z + ah - .75, u + .19, a0, z + ah - .3)
    for i in range(29):
        v = a0 + (a1 - a0) * (i + .5) / 29
        for sx in (-1, 1): g.box('stonel', min(sx * ax, sx * (ax + .55)), v - .19, z + ah - .75, max(sx * ax, sx * (ax + .55)), v + .19, z + ah - .3)
    g.box('stonel@.10', -ax - .95, a0 - .95, z + ah - .3, ax + .95, a1 + .8, z + ah + .45); z += ah + .45
    t = .55; T = z; g.box('stone@.06', -ax - .7, a0 - .7, T, ax + .7, a0 - .7 + t, T + .75); g.box('stone@.06', -ax - .7, a1 + .5 - t, T, ax + .7, a1 + .5, T + .75)
    for sx in (-1, 1): u = sx * (ax + .7); g.box('stone@.06', min(u, u - sx * t), a0 - .7, T, max(u, u - sx * t), a1 + .5, T + .75)
    g.box('roof', -ax, a0, T - .1, ax, a1, T + .10)
    # 天窗：两坡玻璃，一格格的窗棂
    sx0, sy0, sy1, rh = 15.5, 3.2, 11.6, 2.7; ym = (sy0 + sy1) / 2; b0 = T + .9; g.box('stoned@.06', -sx0 - .4, sy0 - .4, T, sx0 + .4, sy1 + .4, b0)
    g.quad('skylight', (-sx0, sy0, b0), (sx0, sy0, b0), (sx0, ym, b0 + rh), (-sx0, ym, b0 + rh)); g.quad('skylight', (sx0, sy1, b0), (-sx0, sy1, b0), (-sx0, ym, b0 + rh), (sx0, ym, b0 + rh))
    for s_ in (-1, 1): g.add('skylight', [(s_ * sx0, sy0, b0), (s_ * sx0, sy1, b0), (s_ * sx0, ym, b0 + rh)], [(0, 1, 2) if s_ > 0 else (1, 0, 2)])
    for i in range(21): u = -sx0 + 2 * sx0 * i / 20; [g.tube('lead', [(u, yy, b0 + .03), (u, ym, b0 + rh + .03)], .10 if i % 5 == 0 else .06, 4) for yy in (sy0, sy1)]
    for q in (.33, .66): [g.tube('lead', [(-sx0, yy + (ym - yy) * q, b0 + rh * q + .03), (sx0, yy + (ym - yy) * q, b0 + rh * q + .03)], .05, 4) for yy in (sy0, sy1)]
    g.tube('lead', [(-sx0 - .2, ym, b0 + rh + .06), (sx0 + .2, ym, b0 + rh + .06)], .17, 6)
    for u, v, w, d, h in ((-18.6, 1.2, 2.2, 2.6, 1.5), (18.8, 8.6, 2.0, 3.0, 1.7), (18.9, 3.4, 1.4, 1.4, 1.1), (-18.7, 9.4, 1.6, 1.6, 2.2)): g.cbox('metal@.06', u, v, T + .1, w, d, h); g.cbox('void', u, v, T + .1 + h, w * .62, d * .62, .02)
    return g, dict(front=y0 - run * n, roof=T, eave=EV, attic=(a0, a1), px=px, span=span, m=m, base=Z, y0=y0, y1=y1, x1=x1)
