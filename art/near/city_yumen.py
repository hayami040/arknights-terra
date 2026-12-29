"""玉门：照官方俯瞰图 Avg_35_i01 搭。长方形巨墙一圈，正面从西到东依次是：“玉門”挑出的墙箱、水坝扶壁、“金”字竖条板、“乾”字突出的门墩、退后的角墩；墙里中间偏后是高楼群，偏东是重檐城楼。"""
from citykit import *
MAT = {
    'sand': ('#c49b71', .75, 0), 'light': ('#d5ad84', .7, 0), 'mid': ('#a8825c', .8, 0), 'back': ('#7e6145', .85, 0), 'deep': ('#5d4833', .9, 0),
    'teal': ('#7d8a86', .6, 0), 'dteal': ('#465a5c', .7, 0), 'olive': ('#7c7752', .75, 0), 'pale': ('#cdcbc0', .5, 0), 'blue': ('#94a5a9', .5, 0),
    'steel': ('#5a5a50', .6, 0), 'brass': ('#a98a62', .6, 0), 'rust': ('#8c4a33', .7, 0), 'sign': ('#38454f', .7, 0), 'ink': ('#b9b6a8', .7, .05),
    'glow': ('#ffc278', .7, 1.7), 'fire': ('#ff8f3c', .7, 3.6)}
W, S, N = 1.0, -.68, .68          # 墙的外皮
TS, TN, TW, TE = .18, .14, .16, .15   # 四面墙头的宽
TOP, DECK, LOW = .40, .255, -.46   # 墙头高、墙里地面高、墙脚埋多深（南边的地比北边低，正面墙脚在 -.28 左右）

# ---- 造型函数 ----
def ex(m, k, p, x0, x1):
    """(y,z) 截面沿东西方向拉长"""
    n = len(p); m.add(k, [(x0, y, z) for y, z in p] + [(x1, y, z) for y, z in p], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def ey(m, k, p, y0, y1):
    """(x,z) 截面沿南北方向拉长"""
    n = len(p); m.add(k, [(x, y0, z) for x, z in p] + [(x, y1, z) for x, z in p], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def bx(m, k, x0, x1, y0, y1, z0, z1): m.box(k, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0)
def fins(m, k, p, q, z0, z1, pitch=.036, w=.018, dep=.028, r=None, jit=0, big=0):
    """一排竖条板，从 p 到 q，朝前进方向的右手边凸出来"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; n = max(1, round(L / pitch)); a = math.atan2(dy, dx)
    for i in range(n):
        t = (i + .5) * L / n; b = big and i % big == 0; D = dep * (1.5 if b else 1); h = z1 + (r.uniform(-jit, jit) if r else 0) + (.012 if b else 0)
        m.box(k, p[0] + ux * t + uy * D / 2, p[1] + uy * t - ux * D / 2, z0, w * (1.3 if b else 1), D, h - z0, a)
def gable(m, rk, wk, x, y, z, w, d, hw, h, ns=False, o=.008, ribs=0):
    """两坡长屋：w 东西、d 南北，ns=True 屋脊南北向"""
    m.box(wk, x, y, z, w, d, hw)
    if ns: a, b, c0, c1, f = x, w / 2 + o, y - d / 2 - o, y + d / 2 + o, ey
    else: a, b, c0, c1, f = y, d / 2 + o, x - w / 2 - o, x + w / 2 + o, ex
    pr = [(a - b, z + hw - .003), (a + b, z + hw - .003), (a + b, z + hw + .007), (a, z + hw + h + .007), (a - b, z + hw + .007)]; f(m, rk, pr, c0, c1)
    if ribs:
        n = max(2, round((c1 - c0) / ribs))
        for i in range(n): t = c0 + (i + .5) * (c1 - c0) / n; f(m, rk, [(u, v + (.007 if j > 1 else 0)) for j, (u, v) in enumerate(pr)], t - .007, t + .007)
def flat(m, rk, wk, x, y, z, w, d, h, r=None):
    """平顶房，顶上一圈女儿墙加一两件设备"""
    m.box(wk, x, y, z, w, d, h); m.box(rk, x, y, z + h, w + .008, d + .008, .009)
    if r and w > .06 and d > .05: m.box(r.choice(('mid', 'light', 'teal')), x + r.uniform(-.2, .2) * w, y + r.uniform(-.2, .2) * d, z + h, w * .32, d * .32, .022)
def panels(m, x0, x1, y0, z0, y1, z1, n, ks, t=.012, gap=.006):
    """一条长棚顶，分成一块块不同颜色的板"""
    for i in range(n): a = x0 + (x1 - x0) * i / n; ex(m, ks[i % len(ks)], [(y0, z0), (y1, z1), (y1, z1 + t), (y0, z0 + t)], a, a + (x1 - x0) / n - gap)
def plate(m, k, x0, z0, x1, z1, w, y, t=.010):
    """墙面上的一笔"""
    dx, dz = x1 - x0, z1 - z0; L = math.hypot(dx, dz) or 1; nx, nz = -dz / L * w / 2, dx / L * w / 2; p = [(x0 - nx, z0 - nz), (x1 - nx, z1 - nz), (x1 + nx, z1 + nz), (x0 + nx, z0 + nz)]; ey(m, k, p, y - t, y)
GLYPH = {'玉': [(.1, .92, .9, .92), (.16, .52, .84, .52), (.0, .07, 1, .07), (.5, .92, .5, .07), (.70, .34, .82, .22)],
    '門': [(.07, 0, .07, 1), (.93, 0, .93, 1), (.38, .5, .38, 1), (.62, .5, .62, 1), (.07, .96, .38, .96), (.07, .73, .38, .73), (.07, .5, .38, .5), (.62, .96, .93, .96), (.62, .73, .93, .73), (.62, .5, .93, .5)],
    '金': [(.5, 1, .0, .62), (.5, 1, 1, .62), (.26, .60, .74, .60), (.14, .36, .86, .36), (.0, .05, 1, .05), (.5, .6, .5, .05), (.24, .26, .30, .14), (.76, .26, .70, .14)],
    '乾': [(.24, 0, .24, 1), (.02, .88, .46, .88), (.08, .68, .40, .68), (.08, .44, .40, .44), (.08, .68, .08, .44), (.40, .68, .40, .44), (.0, .2, .48, .2), (.66, 1, .54, .7), (.62, .84, 1, .84), (.60, .58, .94, .58), (.94, .58, .56, .10), (.56, .08, 1, .08), (1, .08, 1, .24)]}
def sign(m, c, x, z, y, s=.09):
    bx(m, 'sign', x - s * .68, x + s * .68, y - .008, y, z - s * .18, z + s * 1.18)
    for a, b, c_, d in GLYPH[c]: plate(m, 'ink', x - s / 2 + a * s, z + b * s, x - s / 2 + c_ * s, z + d * s, s * .125, y - .008)
def eave(m, k, x, y, z, w, d, bw, bd, h, lift=.018, t=.016, edge='back', ribs=0, rk='mid'):
    """一层腰檐：外圈挑出、四角翘，里圈收到上一层墙根"""
    n = 6; ring = []
    def side(ax, ay, bx_, by_):
        for i in range(n): u = i / n; e = abs(2 * u - 1) ** 3; ring.append((ax + (bx_ - ax) * u, ay + (by_ - ay) * u, e))
    side(-1, -1, 1, -1); side(1, -1, 1, 1); side(1, 1, -1, 1); side(-1, 1, -1, -1); c = len(ring)
    o = [(x + a * w / 2 * (1 + .02 * e), y + b * d / 2 * (1 + .02 * e), z + lift * e) for a, b, e in ring]; mi = [(x + a * (w * .42 + bw * .58) / 2, y + b * (d * .42 + bd * .58) / 2, z + h * .40 + t) for a, b, e in ring]; inn = [(x + a * bw / 2, y + b * bd / 2, z + h + t) for a, b, e in ring]; up = [(p, q, s + t) for p, q, s in o]; lo = [(x + a * bw / 2, y + b * bd / 2, z + .004) for a, b, e in ring]; J = [(i, (i + 1) % c) for i in range(c)]
    m.add(k, up + mi + inn, [(i, j, c + j, c + i) for i, j in J] + [(c + i, c + j, 2 * c + j, 2 * c + i) for i, j in J] + [tuple(2 * c + i for i in range(c))]); m.add(edge, o + up, [(i, j, c + j, c + i) for i, j in J]); m.add('deep', o + lo, [(j, i, c + i, c + j) for i, j in J])
    f = lambda u: (h * .40 * u / .58 if u < .58 else h * (.40 + .60 * (u - .58) / .42)) + t   # 檐面在离檐口 u 处的高度
    for L, D, bL, bD, T in ((w, d, bw, bd, lambda a, b: (x + a, y - b)), (w, d, bw, bd, lambda a, b: (x + a, y + b)), (d, w, bd, bw, lambda a, b: (x + b, y + a)), (d, w, bd, bw, lambda a, b: (x - b, y + a))):
        nn = max(2, round(L * .90 / ribs)) if ribs else 0
        for i in range(nn):
            a = L * .90 * ((i + .5) / nn - .5); u1 = 1 if abs(a) < bL / 2 else max(.1, (L / 2 - abs(a)) / max(1e-6, (L - bL) / 2) * .92); e = lift * abs(2 * a / L) ** 3; p0, p1 = T(a, D / 2 + .002), T(a, D / 2 - (D - bD) / 2 * u1); m.beam(rk, (*p0, z + f(0) + e - .004), (*p1, z + f(u1) - .003), .012, .0065)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):   # 戗脊分两段，贴着翘起来的檐面走
        P = [(x + a * w * .51, y + b * d * .51, z + lift + t - .004), (x + a * (w * .42 + bw * .58) / 2, y + b * (d * .42 + bd * .58) / 2, z + h * .40 + t - .003), (x + a * bw / 2, y + b * bd / 2, z + h + t - .003)]; [m.beam('light', p, q, .013, .009) for p, q in zip(P, P[1:])]
def hall(m, k, x, y, z, w, d, h, ridge=.5, lift=.018, ns=False):
    """最顶上的歇山顶：先一圈檐，再起屋脊"""
    bw, bd = w * .60, d * .52; eave(m, k, x, y, z, w, d, bw, bd, h * .42, lift); z2 = z + h * .42 + .012
    if ns: ey(m, k, [(x - bw / 2, z2), (x + bw / 2, z2), (x, z + h)], y - bd / 2, y + bd / 2); bx(m, 'light', x - .009, x + .009, y - bd / 2 - .01, y + bd / 2 + .01, z + h - .008, z + h + .010)
    else: ex(m, k, [(y - bd / 2, z2), (y + bd / 2, z2), (y, z + h)], x - bw / 2, x + bw / 2); bx(m, 'light', x - bw / 2 - .012, x + bw / 2 + .012, y - .009, y + .009, z + h - .008, z + h + .010); [m.box('light', x + s * (bw / 2 + .006), y, z + h, .018, .018, .026) for s in (-1, 1)]

# ---- 墙 ----
def walls(m, r):
    bx(m, 'deep', -W, W, S + .02, N, LOW, DECK - .02)
    # 四面墙身
    bx(m, 'back', -W, W, S, S + TS, LOW, TOP); bx(m, 'back', -W, W, N - TN, N, LOW, TOP); bx(m, 'back', -W, -W + TW, S, N, LOW, TOP); bx(m, 'back', W - TE, W, S, N, LOW, TOP)
    # 墙头路面：浅色，压着外沿和内沿的矮墙
    for a in ((-W - .012, W + .012, S - .012, S + TS + .006), (-W - .012, W + .012, N - TN - .006, N + .012), (-W - .012, -W + TW + .006, S, N), (W - TE - .006, W + .012, S, N)): bx(m, 'sand', *a, TOP - .012, TOP + .004)
    for a in ((-W, W, N - .02, N + .012), (-W + .15, W - .15, N - TN - .006, N - TN + .012), (-W - .012, -W + .01, S, N), (W - .01, W + .012, S, N), (-W + TW - .012, -W + TW + .006, S + TS, N - TN), (W - TE - .006, W - TE + .012, S + TS, N - TN), (-W + .15, W - .15, S + TS - .012, S + TS + .006)): bx(m, 'light', *a, TOP, TOP + .026)
    # 墙里侧的竖条（朝南的北墙内皮看得最清楚）
    fins(m, 'mid', (-W + TW, N - TN), (W - TE, N - TN), DECK, TOP - .02, .046, .022, .016); fins(m, 'mid', (W - TE, N - TN), (W - TE, S + TS), DECK, TOP - .02, .046, .022, .014); fins(m, 'sand', (-W + TW, S + TS), (-W + TW, N - TN), DECK, TOP - .02, .046, .022, .014)
    # 东墙：竖条加三座突出的墩
    fins(m, 'sand', (W, S), (W, N), LOW, TOP + .01, .040, .020, .030, r, .008)
    for y0, y1, o, h in ((-.40, -.20, .09, .43), (.02, .20, .07, .42), (.42, .69, .10, .44)): bx(m, 'mid', W - .10, W + o, y0, y1, LOW, h); bx(m, 'light', W - .11, W + o + .01, y0 - .01, y1 + .01, h, h + .014); fins(m, 'light', (W + o, y0), (W + o, y1), LOW, h - .02, .036, .018, .022); gable(m, 'sand', 'back', W + .035, (y0 + y1) / 2, h + .012, .060, y1 - y0 - .05, .022, .014, True, ribs=.044); fins(m, 'sand', (W, y0), (W + o, y0), LOW, h - .02, .034, .017, .016)
    # 西墙：竖条、墙箱、西北角外的大墩
    fins(m, 'sand', (-W, N), (-W, S), LOW, TOP - .02, .040, .020, .026, r, .008); bx(m, 'mid', -1.13, -W + .02, .30, .66, LOW, .44); gable(m, 'mid', 'back', W + .012, S + .125, TOP + .04, .10, .05, .02, .012, ribs=.034); bx(m, 'light', -1.14, -W + .03, .29, .67, .44, .455); gable(m, 'mid', 'back', -1.065, .47, .455, .075, .27, .022, .014, True, ribs=.044); fins(m, 'sand', (-1.13, .30), (-1.0, .30), LOW, .42, .034, .017, .016)
    # 西边外挂的低平台，亮边
    bx(m, 'back', -1.17, -W, -.70, .28, LOW, .10); bx(m, 'mid', -1.18, -W, -.71, .29, .10, .112)
    for a in ((-1.185, -1.155, -.72, .30), (-1.185, -W, -.72, -.695)): bx(m, 'light', *a, .10, .145)
    # 北墙头的细柱和小屋
    for i in range(9): m.box('mid', -.80 + i * .20 + r.uniform(-.03, .03), N - .035, TOP, .020, .020, .07 + .02 * (i % 3 == 0))

def front(m, r):
    # A “玉門”：上半截竖条、下半截格栅的墙箱挑出来，下面一道深青色的缝，再下面是退进去的墙脚
    x0, x1, y = -W - .03, -.53, S - .085
    bx(m, 'mid', x0, x1, y, S + .02, .19, TOP + .012); bx(m, 'light', x0 - .008, x1, y - .010, S + .03, TOP + .006, TOP + .022); bx(m, 'brass', x0, x1, y - .014, y, .285, .297); bx(m, 'brass', x0, x1, y - .016, y + .01, .185, .203)
    fins(m, 'light', (x0, y), (x1, y), .300, TOP + .004, .032, .016, .014); fins(m, 'back', (x0, y), (x1, y), .203, .285, .058, .012, .010); [bx(m, 'sand', x0, x1, y - .008, y, z, z + .010) for z in (.222, .243, .264)]
    sign(m, '玉', -.950, .312, y - .014, .068); sign(m, '門', -.848, .312, y - .014, .068)
    bx(m, 'dteal', x0 + .02, x1, S - .045, S, .105, .19); fins(m, 'teal', (x0 + .02, S - .045), (x1, S - .045), .108, .186, .052, .012, .012); bx(m, 'brass', x0 - .01, x1, S - .12, S, .078, .105); fins(m, 'mid', (x0 + .03, S - .02), (x1, S - .02), LOW, .078, .060, .026, .022); bx(m, 'mid', x0 + .02, x1, S - .10, S, -.045, -.022)
    # B 水坝：左右两座墩，中间五道斜扶壁，扶壁之间往里凹，各有一个方洞
    x0, x1 = -.53, .09
    for a, b in ((x0, x0 + .085), (x1 - .055, x1)): bx(m, 'back', a, b, S - .13, S + .02, LOW, TOP - .01); fins(m, 'mid', (a, S - .13), (b, S - .13), LOW, TOP - .015, .028, .014, .014); bx(m, 'light', a - .006, b + .006, S - .15, S + .02, TOP - .012, TOP + .006)
    a0, a1 = x0 + .085, x1 - .055; ex(m, 'sand', [(S + .03, TOP - .03), (S - .030, TOP - .03), (S - .050, .24), (S - .105, .08), (S - .21, -.10), (S - .35, -.3), (S - .35, LOW), (S + .03, LOW)], a0, a1); n = 4; q = (a1 - a0) / n
    for i in range(n + 1): x = a0 + i * q; x = min(max(x, a0 + .020), a1 - .020); ex(m, 'mid', [(S + .03, TOP - .03), (S - .10, TOP - .03), (S - .125, .26), (S - .185, .08), (S - .30, -.10), (S - .45, -.3), (S - .45, LOW), (S + .03, LOW)], x - .019, x + .019); ex(m, 'light', [(S - .10, TOP - .03), (S - .125, .26), (S - .185, .08), (S - .30, -.10), (S - .45, -.3), (S - .457, -.3), (S - .307, -.10), (S - .192, .08), (S - .132, .26), (S - .107, TOP - .03)][::-1], x + .005, x + .019)
    for i in range(n): x = a0 + i * q + .050; ex(m, 'deep', [(S - .096, .10), (S - .109, .080), (S - .160, .000), (S - .150, .0)], x - .020, x + .020); ex(m, 'light', [(S - .08, .10), (S - .122, .10), (S - .122, .114), (S - .08, .114)], x - .026, x + .026)
    # 坝顶的长廊：栏杆、柱、分块的浅蓝棚顶
    bx(m, 'sand', x0 + .02, x1 - .01, S - .115, S + .02, TOP - .030, TOP - .010); bx(m, 'back', x0 + .03, x1 - .02, S - .05, S + .02, TOP - .01, TOP + .035); [m.box('light', x0 + .035 + i * .053, S - .105, TOP - .01, .016, .016, .048) for i in range(11)]; bx(m, 'brass', x0 + .02, x1 - .01, S - .112, S - .098, TOP + .008, TOP + .018)
    x = x0 + .01
    while x < x1 - .02:
        a = min(r.choice((.028, .036, .044, .060)), x1 - x); dz = r.choice((0, 0, .006))
        if not .27 < x - x0 < .31: ex(m, r.choice(('pale', 'pale', 'pale', 'blue', 'teal', 'light')), [(S - .125, TOP + .036 + dz), (S + .035, TOP + .064 + dz), (S + .035, TOP + .076 + dz), (S - .125, TOP + .048 + dz)], x, x + a - .006)
        x += a
    bx(m, 'mid', x0 + .27, x0 + .325, S - .09, S - .01, TOP, TOP + .075); bx(m, 'light', x0 + .262, x0 + .333, S - .10, S, TOP + .075, TOP + .086); bx(m, 'brass', x0 + .01, x1, S - .131, S - .122, TOP + .030, TOP + .042); [m.box('glow', x0 + .09 + i * .106, S - .116, TOP - .020, .022, .008, .012) for i in range(5)]
    # C “金”：外挂一层竖条板，后面是暗的
    x0, x1, y = .09, .40, S - .075; bx(m, 'deep', x0, x1, S - .04, S, LOW, TOP - .02); fins(m, 'light', (x0, S - .045), (x1, S - .045), -.02, TOP - .02, .036, .017, .036, r, .004); [bx(m, 'brass', x0, x1, S - .062, S - .045, z, z + .012) for z in (.02, .20)]; bx(m, 'mid', x0, x1, S - .10, S, -.055, -.02); fins(m, 'back', (x0, S - .03), (x1, S - .03), LOW, -.06, .05, .024, .03); sign(m, '金', .160, .285, S - .080, .068)
    # D “乾”门墩：整块往外突，顶上自己有一层棚道；中间一扇通高的素板门，门上一溜亮格
    x0, x1, y = .40, .79, S - .19; bx(m, 'back', x0, x1, y, S + .02, LOW, .345); bx(m, 'sand', x0 - .01, x1 + .01, y - .03, S + .02, .345, .362); g0, g1 = .575, .695
    fins(m, 'light', (x0, y), (g0, y), LOW, .338, .034, .017, .026, r, .004, 5); fins(m, 'light', (g1, y), (x1, y), LOW, .338, .034, .017, .026, r, .004, 0); fins(m, 'light', (x1, y), (x1, S), LOW, .338, .036, .018, .02); fins(m, 'mid', (x0, S), (x0, y), LOW, .338, .036, .018, .016)
    bx(m, 'mid', g0, g1, y - .012, y, LOW, .325); [bx(m, 'back', a, a + .010, y - .016, y - .01, LOW, .325) for a in (g0 + .036, g1 - .046)]; [bx(m, 'glow' if i in (0, 3) else 'deep', .619, .651, y - .018, y - .01, .27 - i * .045, .284 - i * .045) for i in range(5)]; sign(m, '乾', .480, .245, y - .028, .068)
    bx(m, 'brass', x0 - .012, x1 + .012, y - .036, y - .02, .362, .384); [m.box('mid', x0 + .012 + i * .052, y + .02, .362, .016, .016, .040) for i in range(8)]; ex(m, 'mid', [(y - .02, .402), (y + .10, .418), (y + .10, .430), (y - .02, .414)], x0 - .008, x1 + .008); [ex(m, 'light', [(y - .02, .414), (y + .10, .430), (y + .10, .437), (y - .02, .421)], x0 + i * .043, x0 + i * .043 + .016) for i in range(10)]
    # C、D 墙头：一条带肋的长坡顶
    ex(m, 'mid', [(S - .045, TOP + .012), (S + .055, TOP + .050), (S + .055, TOP + .062), (S - .045, TOP + .024)], .10, .87); [ex(m, 'light', [(S - .048, TOP + .022), (S + .055, TOP + .061), (S + .055, TOP + .072), (S - .048, TOP + .033)], .105 + i * .0405, .121 + i * .0405) for i in range(19)]; bx(m, 'deep', .10, .87, S, S + .05, TOP, TOP + .012)
    # E 退后的一段和东南角墩
    fins(m, 'sand', (.79, S), (.90, S), LOW, TOP - .01, .036, .018, .026); bx(m, 'mid', .955, 1.07, S - .08, S + .17, LOW, .425); bx(m, 'light', .945, 1.08, S - .09, S + .18, .425, .440); fins(m, 'light', (.955, S - .08), (1.07, S - .08), LOW, .41, .036, .018, .022); fins(m, 'light', (1.07, S - .08), (1.07, S + .17), LOW, .41, .036, .018, .02); fins(m, 'mid', (.955, S), (.955, S - .08), LOW, .41, .036, .018, .014)
    bx(m, 'brass', .945, 1.095, S - .112, S - .08, .20, .218); bx(m, 'sand', .79, .955, S - .085, S, .115, .135); [m.box('mid', x, S - .07, LOW, 0.020, .020, .115 - LOW) for x in (.815, .865, .915)]; flat(m, 'light', 'mid', .87, S - .045, .135, .09, .05, .045)
    # 墙脚：伸出来的梁和平台
    for x, l, w, z in ((-.93, .15, .05, .02), (-.80, .22, .035, -.02), (-.66, .13, .06, .03), (.13, .16, .045, -.03), (.27, .11, .05, -.02), (.34, .20, .032, -.06), (.84, .17, .05, .02)): bx(m, 'sand', x - w / 2, x + w / 2, S - l, S, z, z + .030); m.beam('mid', (x, S - l + .02, z - .15), (x, S, z - .02), w * .5, .022)
    for x0, x1, l, z, k in ((-.98, -.56, .10, -.19, 'back'), (-.90, -.64, .20, -.235, 'mid'), (-.55, .11, .50, -.262, 'back'), (.12, .40, .13, -.20, 'back'), (.38, .81, .27, -.225, 'back'), (.80, 1.09, .16, -.20, 'back')): bx(m, k, x0, x1, S - l, S, LOW, z); bx(m, 'sand', x0 - .006, x1 + .006, S - l - .010, S - l + .012, z - .012, z + .010)
    bx(m, 'mid', -.88, -.70, S - .20, S - .02, -.11, -.085); bx(m, 'mid', .44, .74, S - .30, S - .18, -.10, -.07); [m.box('back', x, S - .28, LOW, .022, .022, -.10 - LOW) for x in (.46, .54, .63, .72)]

def walltop(m, r):
    """墙头：棚顶、管道、小屋、四角烽火台"""
    y = S + .10; gable(m, 'mid', 'back', -.76, y, TOP, .28, .06, .024, .016, ribs=.042); gable(m, 'sand', 'back', -.80, S - .035, TOP + .02, .24, .045, .016, .012, ribs=.042); flat(m, 'pale', 'mid', -.625, S - .035, TOP + .02, .06, .045, .03); m.beam('teal', (-.90, S + .030, TOP + .006), (-.55, S + .030, TOP + .006), .018, .018)
    for x, w in ((-.57, .05), (.03, .05), (-.24, .035)): flat(m, 'light', 'mid', x, y + .01, TOP, w, .05, .045)
    for i in range(3): gable(m, 'light', 'mid', -.42 + i * .15, S + .135, TOP, .10, .032, .014, .010)
    m.beam('sand', (.12, S + .125, TOP + .002), (.86, S + .125, TOP + .002), .018, .018); [m.box('mid', .20 + i * .15, S + .13, TOP, .035, .034, .034) for i in range(5)]
    x = -W + .085
    for y0, l, k in ((-.40, .22, 'pale'), (-.14, .16, 'blue'), (.10, .20, 'pale'), (.34, .16, 'teal')): gable(m, k, 'back', x, y0, TOP, .055, l, .020, .012, True, ribs=.044)
    for y0 in (-.26, -.01, .23): flat(m, 'light', 'mid', x, y0, TOP, .06, .045, .05)
    x = W - .075
    for y0, l, k in ((-.30, .20, 'sand'), (-.05, .18, 'blue'), (.20, .18, 'sand'), (.42, .14, 'pale')): gable(m, k, 'back', x, y0, TOP, .05, l, .020, .012, True, ribs=.044)
    for y0 in (-.17, .07, .32): flat(m, 'light', 'mid', x, y0, TOP, .05, .040, .045)
    for x0, l, k in ((-.62, .26, 'sand'), (-.28, .22, 'mid'), (.42, .24, 'sand'), (.70, .16, 'mid')): gable(m, k, 'back', x0, N - .075, TOP, l, .05, .018, .012, ribs=.044)
    for x, y in ((-W + .06, S + .06), (W + .012, S + .02), (-W + .07, N - .07), (W - .06, N - .06)):   # 烽火台
        z = TOP + (.035 if x > .9 and y < 0 else .015); m.box('mid', x, y, z, .10, .10, .06, 0, .86); m.box('light', x, y, z + .06, .105, .105, .012); m.box('deep', x, y, z + .072, .055, .055, .012); m.box('fire', x, y, z + .078, .026, .026, .030, 0, .5)

# ---- 墙里 ----
def pagoda(m, x, y, z):
    """重檐城楼：宽底座，五层檐，西边一溜跟着退的小檐"""
    m.box('mid', x - .02, y, z - .02, .52, .40, .05); m.box('light', x - .02, y, z + .03, .53, .41, .010); z += .04
    m.box('dteal', x, y, z, .38, .27, .06); [m.box('teal', x - .19 + i * .0475, y - .145, z, .018, .018, .06) for i in range(9)]; [m.box('glow', x - .166 + i * .0475, y - .138, z + .012, .022, .008, .030) for i in range(8) if i not in (2, 5)]
    T = [(.55, .42, .335, .225, .020, 0), (.435, .32, .262, .165, .019, .010), (.355, .252, .195, .118, .018, .022), (.285, .200, .130, .084, .016, .032)]; zz = z + .06; X = x
    for i, (w, d, bw, bd, h, o) in enumerate(T):
        x = X + o; eave(m, 'light', x, y, zz, w, d, bw, bd, h, ribs=.05 if i == 0 else 0); z1 = zz + h; m.box('deep', x, y, z1, bw, bd, .064); n = round(bw / .042)
        for j in range(n): u = x - bw / 2 + (j + .5) * bw / n; m.box('light', u - bw / n / 2, y - bd / 2 - .005, z1 + .010, .012, .012, .05); i == 0 and j % 3 != 1 and m.box('glow', u, y - bd / 2 - .004, z1 + .020, .020, .008, .024)
        m.box('mid', x, y, z1 + .012, bw + .024, bd + .024, .009); zz = z1 + .060
    hall(m, 'light', x, y, zz, .222, .165, .075)
    x = X
    for dx, zc, w, d in ((-.275, z + .078, .19, .22), (-.215, z + .165, .16, .185), (-.155, z + .248, .135, .155)): m.box('back', x + dx, y - .045, zc - .07, w * .6, d * .62, .08); hall(m, 'light', x + dx, y - .045, zc, w, d, .052, lift=.014)
    m.box('back', x + .06, y - .20, z - .03, .11, .06, .07); hall(m, 'sand', x + .06, y - .205, z + .040, .17, .11, .046, lift=.012)

def towers(m, r, z):
    """中间偏后的一簇高楼：楼板一层层的和竖条的混着，最高那栋顶上有大帽檐"""
    L = [(-.02, .36, .13, .11, .78, 'f'), (-.14, .33, .075, .075, .64, 'p'), (-.245, .37, .085, .08, .60, 'f'), (-.33, .33, .07, .07, .47, 'v'), (.085, .37, .07, .07, .70, 'v'), (.165, .34, .075, .07, .62, 'f'), (.05, .25, .06, .055, .44, 'v'), (-.09, .235, .06, .06, .42, 'p'), (.27, .40, .05, .05, .54, 'p')]
    for x, y, w, d, h, t in L:
        H = h - z
        if t == 'f':
            m.box('back', x, y, z, w * .90, d * .90, H); n = int(H / .036); [m.box('light', x, y, z + (i + 1) * H / n - .018, w, d, .018) for i in range(n)]
        elif t == 'v':
            m.box('mid', x, y, z, w * .86, d * .86, H); [m.box('light', x - w / 2 + (i + .5) * w / 3, y, z, w / 6, d, H + .006) for i in range(3)]; m.box('light', x, y, h, w * .9, d * .9, .012)
        else: m.box('pale', x, y, z, w, d, H); [m.box('teal', x + s * w * .22, y - d / 2, z + .03, w * .18, .010, H - .05) for s in (-1, 1)]
        for _ in range(r.choice((1, 2, 3, 4))): m.box('glow', x + r.choice((-.28, 0, .28)) * w, y - d / 2 * .93, z + r.uniform(.3, .92) * H, .015, .014, .012)
        m.box('mid', x, y, h, w * .4, d * .4, .024)
    x, y, w, d, h, _ = L[0]; [m.box('light', x, y, h + dz, w * f, d * f, .013) for dz, f in ((-.03, 1.22), (.0, 1.30), (.028, 1.05))]

def town(m, r, z0, keep):
    """街区：横竖切成整齐的块，每块里是并排的长屋顶、小房子或平顶大房"""
    RK = ['sand'] * 5 + ['light'] * 4 + ['mid'] * 4 + ['teal'] * 3 + ['olive', 'pale', 'blue']
    def block(x0, x1, y0, y1):
        w, d, x, y = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
        if w < .035 or d < .03 or any(x1 > a and x0 < b and y1 > c and y0 < e for a, b, c, e in keep): return
        z = z0(x, y); t = r.random(); k = r.choice(RK); hw = r.choice((.03, .04, .04, .055))
        if t < .42:
            n = max(1, round(d / .062)); q = d / n
            for i in range(n): gable(m, k if r.random() < .75 else r.choice(RK), 'back', x, y0 + (i + .5) * q, z, w - .008, q - .018, hw, q * .20, ribs=.04 if w > .12 else 0)
        elif t < .64:
            n = max(1, round(w / .062)); q = w / n
            for i in range(n): gable(m, k if r.random() < .75 else r.choice(RK), 'back', x0 + (i + .5) * q, y, z, q - .018, d - .008, hw, q * .26, True)
        elif t < .86:
            nx, ny = max(1, round(w / .06)), max(1, round(d / .055))
            for i in range(nx):
                for j in range(ny):
                    a, b = x0 + (i + .5) * w / nx, y0 + (j + .5) * d / ny; h = hw + r.choice((0, 0, .015, .03))
                    if r.random() < .55: gable(m, r.choice(RK), 'back', a, b, z, w / nx - .016, d / ny - .016, h, .013, r.random() < .3)
                    else: flat(m, r.choice(('light', 'sand', 'pale')), 'mid', a, b, z, w / nx - .014, d / ny - .014, h)
        else: flat(m, k, 'back', x, y, z, w - .012, d - .012, hw + .03, r)
        if r.random() < .38: m.box('glow', x + r.uniform(-.3, .3) * w, y0 + .006, z + .010, .018, .010, .016)
    def cut(x0, x1, y0, y1, dep=0):
        w, d = x1 - x0, y1 - y0
        if w > .24 and w >= d * 1.1: c = round((x0 + w * r.uniform(.4, .6)) / .02) * .02; g = .016 if dep < 3 else .009; cut(x0, c - g, y0, y1, dep + 1); cut(c + g, x1, y0, y1, dep + 1)
        elif d > .15: c = round((y0 + d * r.uniform(.4, .6)) / .02) * .02; g = .016 if dep < 3 else .009; cut(x0, x1, y0, c - g, dep + 1); cut(x0, x1, c + g, y1, dep + 1)
        else: block(x0, x1, y0, y1)
    return cut

def inner(m, r):
    x0, x1, y0, y1 = -W + TW, W - TE, S + TS, N - TN; bx(m, 'back', x0, x1, y0, .12, .0, DECK); bx(m, 'back', x0, x1, .12, y1, 0, DECK + .03); z0 = lambda x, y: DECK + (.03 if y > .12 else 0)
    # 西边开阔的厂区：青灰的长棚，白的平台
    for i, k in enumerate(('teal', 'olive', 'teal')): yy = -.14 + i * .115; ex(m, k, [(yy, .29), (yy + .085, .335), (yy + .085, .346), (yy, .301)], -.46, -.12); bx(m, 'back', -.46, -.12, yy + .012, yy + .08, DECK, .30); bx(m, 'light', -.465, -.115, yy + .080, yy + .094, .30, .352); [ex(m, 'pale' if k == 'teal' else 'sand', [(yy, .301), (yy + .080, .343), (yy + .080, .347), (yy, .305)], -.45 + j * .068, -.434 + j * .068) for j in range(5)]
    bx(m, 'mid', -.535, -.49, y0, y1, DECK, .335); bx(m, 'light', -.54, -.485, y0, y1, .335, .348)   # 南北向的高架长街
    bx(m, 'mid', -.49, .10, -.285, -.255, DECK, .33); bx(m, 'light', -.49, .10, -.29, -.25, .33, .342); fins(m, 'sand', (-.49, -.285), (.10, -.285), DECK, .328, .044, .020, .014)   # 横着的内墙
    m.box('dteal', -.32, -.30, DECK, .13, .09, .17, 0, 1.12); m.box('pale', -.32, -.30, .425, .15, .11, .012); m.box('dteal', -.32, -.30, .438, .11, .07, .008); fins(m, 'teal', (-.385, -.345), (-.255, -.345), DECK, .42, .032, .014, .016)
    keep = [(-.49, -.13, -.16, .21), (-.54, -.485, -1, 1), (-.50, .11, -.30, -.24), (-.39, -.25, -.37, -.24), (.13, .70, -.27, .21), (-.48, .33, .18, .45)]
    c = town(m, r, z0, keep); c(x0 + .01, -.545, y0 + .02, y1 - .02); c(-.48, .12, y0 + .02, -.295); c(-.105, .13, -.24, .18); c(-.48, x1 - .01, .215, y1 - .02); c(.13, x1 - .01, y0 + .02, -.27); c(.705, x1 - .008, -.25, .20)
    pagoda(m, .43, -.02, DECK); towers(m, r, DECK + .03)
    T = [(x, y, w, d) for x, y, w, d in ((-.02, .36, .13, .11), (-.14, .33, .075, .075), (-.245, .37, .085, .08), (-.33, .33, .07, .07), (.085, .37, .07, .07), (.165, .34, .075, .07), (.05, .25, .06, .055), (-.09, .235, .06, .06), (.27, .40, .05, .05))]
    for i in range(15):
        for j in range(5):
            x, y, w, d = -.455 + i * .054, .215 + j * .052, .044, .040
            if any(abs(x - a) < (w + c) / 2 and abs(y - b) < (d + e) / 2 for a, b, c, e in T): continue
            h = r.choice((.035, .05, .05, .07, .10)); flat(m, r.choice(('light', 'sand', 'teal', 'pale')), 'back', x, y, DECK + .03, w, d, h) if r.random() < .6 else gable(m, r.choice(('light', 'sand', 'mid', 'teal')), 'back', x, y, DECK + .03, w, d - .006, h, .012)
            r.random() < .16 and m.box('glow', x, y - d / 2 - .003, DECK + .042, .016, .008, .014)

# ---- 城外 ----
def outside(m, r):
    # 西南的大方柱：下粗上细，往西歪一点，西棱上一格格的挑板，顶上小屋檐
    X, Y, dx, h = -1.115, -.86, -.055, .85; P = lambda t: (X + dx * t, Y + .02 * t, .165 - .045 * t)
    m.box('back', X + .02, Y, LOW, .26, .22, -.02 - LOW); m.box('mid', X + .02, Y, -.02, .27, .23, .016); n = 17
    for i in range(n):
        a, b = i / n, (i + 1) / n; (xa, ya, wa), (xb, yb, wb) = P(a), P(b); q = lambda x, y, w: [(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)]; m.add('mid', [(*p, a * h - .01) for p in q(xa, ya, wa)] + [(*p, b * h) for p in q(xb, yb, wb)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); i > 2 and m.box('light', xa - wa / 2 - .006, ya, a * h + .008, .036, wa + .014, .013)
    for s in (-.34, -.12, .12, .34): (xa, ya, wa), (xb, yb, wb) = P(0), P(1); m.beam('light', (xa + s * wa, ya - wa / 2 - .006, 0), (xb + s * wb, yb - wb / 2 - .006, h), .016, .016); [m.box('light', P(t)[0] + P(t)[2] / 2 + .006, P(t)[1] + s * P(t)[2], t * h, .014, .018, h / 8) for t in [i / 8 for i in range(8)]]
    x, y, w = P(1); m.box('back', x, y, h, w * 1.05, w * 1.05, .040); m.box('light', x, y, h - .035, w * 1.30, w * 1.30, .012); eave(m, 'sand', x, y, h + .038, w * 1.55, w * 1.55, w * .5, w * .5, .030, .012); m.box('glow', x, y - w * .53, h + .008, .040, .008, .018)
    # 钢架塔：四根立柱、横杆、斜拉杆，上半截挂着青色的箱体
    X, Y, h, b0, b1 = 1.185, -.06, 1.0, .062, .044; C = lambda s, z: (X + s[0] * (b0 + (b1 - b0) * z / h), Y + s[1] * (b0 + (b1 - b0) * z / h), z); q = ((-1, -1), (1, -1), (1, 1), (-1, 1)); n = 8; m.box('mid', X, Y, LOW, .18, .18, -LOW)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        def bar(p, s, t=.017, k='brass'):
            d = [s[j] - p[j] for j in range(3)]; L = math.sqrt(sum(v * v for v in d)); u = [v / L for v in d]; e = (-u[1], u[0], 0) if abs(u[2]) < .95 else (1, 0, 0); l = math.hypot(*e[:2]) or 1; e = [v / l for v in e]; f = [u[1] * e[2] - u[2] * e[1], u[2] * e[0] - u[0] * e[2], u[0] * e[1] - u[1] * e[0]]; g = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
            m.add(k, [tuple(o[j] + (e[j] * A + f[j] * B) * t / 2 for j in range(3)) for o in (p, s) for A, B in g], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)])
        bar(C(q[i], 0), C(q[i], h), .021, 'steel')
        for j in range(n): z, z2 = j * h / n, (j + 1) * h / n; bar(C(a, z2), C(b, z2)); i in (0, 1) and (bar(C(a, z), C(b, z2)) if (i + j) % 2 else bar(C(b, z), C(a, z2)))
    m.box('dteal', X, Y, .60, .062, .062, .24); m.box('teal', X + .02, Y - .02, .84, .05, .05, .20); m.box('steel', X, Y, h, .022, .022, .19); m.box('fire', X, Y, h + .18, .020, .020, .018)
    # 东北的粗方柱
    for X, Y, w, h, k, kk in ((1.29, .50, .11, .70, 'sand', 'light'), (.90, .84, .10, .60, 'dteal', 'teal')): m.box(k, X, Y, LOW, w, w, h - LOW, 0, .88); [m.beam(kk, (X + s * w, Y - w / 2 - .004, 0), (X + s * w * .9, Y - w * .45 - .004, h), .017, .012) for s in (-.38, -.13, .13, .38)]; m.box(kk, X, Y, h, w * .98, w * .98, .016); [m.box(kk, X + w * .5, Y + s * w, -.1, .012, .018, h * .97 + .1, 0, 1) for s in (-.3, 0, .3)]
    # 塔吊：西边平台上一台，斜臂
    X, Y, z = -1.09, .02, .112; m.box('rust', X, Y, z, .030, .030, .36); m.box('light', X, Y, z + .36, .055, .045, .035); m.beam('rust', (X, Y, z + .39), (X - .20, Y + .02, z + .60), .022, .020); m.beam('rust', (X, Y, z + .385), (X + .10, Y, z + .40), .024, .020); m.box('steel', X + .10, Y, z + .355, .045, .04, .045); m.beam('rust', (X + .09, Y, z + .42), (X + .01, Y, z + .50), .017, .017); m.beam('rust', (X + .01, Y, z + .39), (X + .012, Y, z + .50), .017, .017); m.box('steel', X - .19, Y + .02, z + .36, .017, .017, .24); m.box('rust', X - .19, Y + .02, z + .33, .034, .034, .03)

def build(m):
    r = random.Random(35); walls(m, r); front(m, r); walltop(m, r); inner(m, r); outside(m, r)
