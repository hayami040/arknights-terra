"""审判庭的料子，全是算出来的，没有用官方图的像素。
墙：横着的木模板一层层浇出来的混凝土。有板缝、竖的大接缝、对拉螺栓孔、气泡眼、裂纹、崩掉的皮（露出石子）、返碱、锈水、墙脚的潮痕。高低是真的，hall.py 拿它把墙顶起来。
纸：旧的手工纸。有帘纹、纤维、霉点、水渍、折过的印子、背面透过来的字；另有一层高低。皮：封面。
用法：art/r.sh art/orgs/inquisition/surfaces.py wide|tall|book|page|look …        产物 out/orgs/inquisition/tex/"""
import math, pathlib, sys
import cv2, numpy as np
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from place import plan  # noqa: E402
OUT = HERE.parents[2] / 'out/orgs/inquisition/tex'; OUT.mkdir(parents=True, exist_ok=True)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def fbm(h, w, cell, seed, o=5, gain=.5, aspect=1.):
    """平滑的随机花纹，大约 -1～1；cell 是竖着一个起伏多少像素，aspect 是横向拉长几倍"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for k in range(o):
        cx, cy = max(cell * aspect / 2 ** k, 1.), max(cell / 2 ** k, 1.); g = r.uniform(-1, 1, (int(h / cy) + 4, int(w / cx) + 4)).astype(np.float32)
        out += a * cv2.warpAffine(g, np.array([[cx, 0, -cx * r.uniform(.5, 1.5)], [0, cy, -cy * r.uniform(.5, 1.5)]], np.float32), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); t += a * a; a *= gain
    return out / math.sqrt(t) * 1.75
def pebbles(h, w, cell, seed):
    """石子：每颗鼓起来一点，之间是凹的砂浆。返回（高低 0～1，每颗的深浅）"""
    r = np.random.default_rng(seed); n = int(h * w / cell ** 2); p = np.c_[r.uniform(0, w, n), r.uniform(0, h, n)]; s = 2; yy, xx = np.mgrid[0:h:s, 0:w:s]; d, i = cKDTree(p).query(np.c_[xx.ravel(), yy.ravel()], k=2)
    up = np.clip((d[:, 1] - d[:, 0]) / cell * 1.7, 0, 1) ** .55; big = lambda v: cv2.resize(v.reshape(xx.shape).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR); return big(up), big(r.uniform(0, 1, n)[i[:, 0]])

def wall(name, PPU=240):
    P = plan(name); HW, HH, GY = P['HW'], P['HH'], P['GY']; w, h = round(2 * HW * PPU), round(2 * HH * PPU); rnd = np.random.default_rng(23 if name == 'wide' else 57)
    px, pz = lambda x: (x + HW) * PPU, lambda z: (HH - z) * PPU; xx = (np.arange(w, dtype=np.float32) / PPU - HW)[None]; zz = (HH - np.arange(h, dtype=np.float32) / PPU)[:, None]
    H = np.zeros((h, w), np.float32); L = np.full((h, w), .40, np.float32); rough = np.full((h, w), .80, np.float32); warm = np.zeros((h, w), np.float32); cool = np.zeros((h, w), np.float32)          # 高低（单位），深浅，糙，锈，青
    # 大片的深浅：每次浇筑的颜色不一样，再加云状的旧
    cols = [-HW, *P['seams'], HW]; rows = [-HH, *P['lifts'], HH]
    for a, b in zip(cols, cols[1:]):
        for c, d in zip(rows, rows[1:]): i = (xx[0] >= a) & (xx[0] < b); j = (zz[:, 0] >= c) & (zz[:, 0] < d); L[np.ix_(j, i)] *= rnd.uniform(.80, 1.14); H[np.ix_(j, i)] += rnd.uniform(-.012, .012)
    H = G(H, 1.); L = G(L, 1.2); cloud = fbm(h, w, 330, 1, 6, .56, 1.2); L *= 1 + .20 * cloud; L *= 1 + .07 * fbm(h, w, 14, 3, 4, .7); H += .010 * fbm(h, w, 420, 4, 3)
    # 横着的模板，一块约 0.2 高，深浅、高低各差一点；木纹印在上面；板缝里挤出一条断断续续的浆
    z = -HH; fins = np.zeros_like(H); wave = fbm(h, w, 60, 5, 3, .5, 10) * 1.6; grain = fbm(h, w, 5, 6, 4, .75, 26); boards = np.zeros_like(H)
    while z < HH:
        t = rnd.uniform(.17, .25); top, bot = int(pz(z + t)), int(pz(z)); joints = np.sort(rnd.uniform(0, w, rnd.integers(3, 7))).astype(int)
        for a, b in zip([0, *joints], [*joints, w]): boards[max(0, top):max(0, bot), a:b] = rnd.uniform(-1, 1)
        for x in joints: fins[max(0, top):max(0, bot), max(0, x - 1):x + 1] = .8
        if 0 <= bot < h: cv2.line(fins, (0, bot), (w, bot), 1., 2)
        z += t
    yy, xs = np.mgrid[0:h, 0:w].astype(np.float32); shift = lambda a: cv2.remap(a, xs, yy + wave, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); boards, fins = shift(boards), G(shift(fins), 1.)
    broken = step(-.15, .5, fbm(h, w, 46, 7, 3, .6, 3)); H += .0055 * G(boards, 1.) + .0015 * grain * step(-.3, .9, fbm(h, w, 170, 8, 3)) + .011 * fins * broken - .006 * fins * (1 - broken); L *= 1 + .055 * boards - .13 * fins * (1 - broken) + .045 * grain
    # 竖的大接缝和两次浇筑之间的横缝，边上崩得坑坑洼洼
    chip = fbm(h, w, 26, 9, 5, .62); dv = np.min([np.abs(xx - s) for s in P['seams']], 0) + 0 * zz; dh = np.min([np.abs(zz - s) for s in P['lifts']], 0) + 0 * xx + .02 * fbm(h, w, 200, 10, 3, .5, 3); wide = .017 + .030 * np.clip(chip - .30, 0, 1)
    seam = 1 - step(wide * .55, wide * 1.25, dv); lift = (1 - step(.006, .018 + .03 * np.clip(chip - .42, 0, 1), dh)) * .75; H -= .055 * np.maximum(seam, lift * .5); L *= 1 - .72 * seam - .42 * lift
    # 对拉螺栓孔：每格两列，隔一段一个。有的补了浆，有的露着，往下淌锈
    holes = []
    for a, b in zip(cols, cols[1:]):
        for q in (.24, .76):
            for c in np.arange(-HH + .8, HH, 1.65): x = a + (b - a) * q if b - a > 2 else None; holes += [(x, c + rnd.uniform(-.015, .015), rnd.random())] if x else []
    drip = []          # 从哪往下淌：x、z、多长、多宽、锈还是碱
    for x, c, k in holes:
        u, v, r = px(x), pz(c), .042 * PPU; y0, y1, x0, x1 = int(v - 3 * r), int(v + 3 * r), int(u - 3 * r), int(u + 3 * r)
        if y0 < 0 or x0 < 0 or y1 >= h or x1 >= w: continue
        d = np.hypot(xs[y0:y1, x0:x1] - u, yy[y0:y1, x0:x1] - v) / r + .10 * chip[y0:y1, x0:x1]; cup = 1 - step(.72, 1.05, d); H[y0:y1, x0:x1] -= (.018 if k < .4 else .070) * cup; L[y0:y1, x0:x1] *= 1 + (.22 if k < .4 else -.80) * cup; H[y0:y1, x0:x1] += .006 * np.exp(-((d - 1.12) / .10) ** 2)
        if k > .5: drip.append((x, c - .03, rnd.uniform(.5, 1.9), rnd.uniform(.02, .05), 'rust'))
    # 气泡眼：大大小小几千个，成片
    dense = fbm(h, w, 260, 12, 3); pit = np.zeros_like(H); n = int(w * h / 1500); u, v = rnd.integers(0, w, n), rnd.integers(0, h, n); keep = dense[v, u] + rnd.uniform(-.9, .5, n) > 0
    for x, y, r in zip(u[keep], v[keep], .7 + rnd.pareto(2.6, keep.sum()) * 1.5): cv2.ellipse(pit, (int(x), int(y)), (max(1, int(min(r, 7) * rnd.uniform(.9, 1.5))), max(1, int(min(r, 7)))), 0, 0, 360, 1., -1, cv2.LINE_AA)
    pit = G(pit, .8); H -= .020 * pit; L *= 1 - .50 * pit
    # 崩掉的皮：挨着接缝、墙脚的地方多，里面露出石子
    near = np.exp(-(np.minimum(dv, dh * 1.4) / .30) ** 2) * .50 + np.exp(-((zz - GY) / .5) ** 2) * .22; loose = fbm(h, w, 210, 14, 7, .60) + near - 1.52; hole = step(0, .035, loose); up, tone = pebbles(h, w, 11, 15); shown = step(.45, .75, tone); sand = fbm(h, w, 5, 22, 4, .8); up = up * shown + (1 - shown) * (.35 + .16 * sand)
    lip = np.exp(-((loose + .015) / .02) ** 2); H += hole * (-.052 - .02 * step(0, .5, loose) + .026 * up) + .004 * lip; L = L * (1 - hole) + hole * (.27 + .16 * up * (.3 + 1.1 * tone) + .02 * sand); L *= 1 + .22 * lip; rough = rough + .1 * hole
    # 裂纹
    crack = np.zeros_like(H); salt = np.zeros_like(H)
    for _ in range(13 if name == 'wide' else 11):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h); a = rnd.uniform(0, 6.28); pts = [(x, y)]; thick = rnd.choice([1, 1, 2])
        for _ in range(int(rnd.uniform(60, 190))):
            a += rnd.normal(0, .34); a += .05 * math.sin(math.pi / 2 - a); x += 7 * math.cos(a); y += 7 * math.sin(a); pts.append((x, y))
            if rnd.random() < .022: b = a + rnd.choice([-1, 1]) * rnd.uniform(.5, 1.1); q = [(x, y)]; [(q.append((q[-1][0] + 6 * math.cos(b + rnd.normal(0, .3)), q[-1][1] + 6 * math.sin(b + rnd.normal(0, .3))))) for _ in range(int(rnd.uniform(8, 32)))]; cv2.polylines(crack, [np.int32(np.array(q) * 8)], False, .7, 1, cv2.LINE_AA, 3)
        cv2.polylines(crack, [np.int32(np.array(pts) * 8)], False, 1., int(thick), cv2.LINE_AA, 3)
        if rnd.random() < .6: [drip.append((p[0] / PPU - HW, HH - p[1] / PPU, rnd.uniform(.25, .9), rnd.uniform(.02, .06), 'salt')) for p in pts[::9] if rnd.random() < .5]
    H -= .020 * G(crack, .7); L *= 1 - .66 * np.clip(G(crack, .8) * 1.5, 0, 1); salt += .5 * G(crack, 9) * step(-.2, .7, chip) * 2
    # 往下淌的：接缝、螺栓孔、管箍、楼梯根部。每道都是一束细流，边是清楚的，越往下越散
    for s in P['lifts']: drip += [(rnd.uniform(-HW, HW), s, rnd.uniform(.5, 2.6), rnd.uniform(.03, .20), rnd.choice(['wet', 'wet', 'wet', 'salt', 'dirt'])) for _ in range(int(HW * 11))]
    for k in range(len(P['stairs']['y'])): drip += [(x, P['tread'](k, x) - .1, rnd.uniform(.4, 1.7), rnd.uniform(.03, .10), rnd.choice(['rust', 'wet', 'dirt', 'dirt'])) for x in rnd.uniform(-HW, P['POST'], int(HW * 4))]
    for x, a, b in P['pipes']: drip += [(x + rnd.uniform(-.06, .06), c, rnd.uniform(.5, 1.6), .05, 'rust') for c in (a + .5, (a + min(b, HH)) / 2) for _ in range(3)]
    d0, d1, z0, z1 = P['door']; drip += [(x, z1, rnd.uniform(.4, 1.6), .04, 'rust') for x in (d0 - .03, d1 + .03)]; s0, s1, a0, a1 = P['slit']; drip += [(rnd.uniform(s0 - .05, s1 + .05), a0, rnd.uniform(.7, 2.4), rnd.uniform(.03, .09), k) for k in ('wet', 'wet', 'salt', 'salt', 'wet', 'dirt')]
    flow = {k: np.zeros_like(H) for k in ('wet', 'salt', 'dirt', 'rust')}
    for x, c, long, broad, kind in drip:
        W_ = max(6, int(broad * PPU * 2.4)); n = max(8, int(long * PPU)); u, v = int(px(x)) - W_ // 2, int(pz(c)); 
        if u < 0 or u + W_ >= w or v < 0 or v >= h: continue
        n = min(n, h - v); t = np.linspace(0, 1, n, dtype=np.float32)[:, None]; q = np.linspace(-1, 1, W_, dtype=np.float32)[None]; threads = np.interp(np.linspace(0, 1, W_), np.linspace(0, 1, max(4, W_ // 3)), rnd.uniform(0, 1, max(4, W_ // 3))).astype(np.float32)[None]; ends = np.interp(np.linspace(0, 1, W_), np.linspace(0, 1, max(4, W_ // 4)), rnd.uniform(.25, 1, max(4, W_ // 4))).astype(np.float32)[None]
        a = np.clip(1 - np.abs(q) ** 2.5, 0, 1) * (.35 + .65 * threads) * (1 - step(ends * .55, ends, t)) * step(0, .02, t) * (1 - .45 * t); patch = flow[kind][v:v + n, u:u + W_]; np.maximum(patch, a * rnd.uniform(.45, 1), out=patch)
    wob = fbm(h, w, 90, 16, 3) * 5; bend = lambda a: cv2.remap(a, xs + wob, yy, cv2.INTER_LINEAR); wet, white, dirt, rust = (bend(flow[k]) for k in ('wet', 'salt', 'dirt', 'rust')); white = np.clip(white * step(-.5, .5, fbm(h, w, 8, 17, 4, .7)) + salt, 0, 1)
    L *= 1 - .60 * wet; rough -= .46 * wet; L *= 1 - .50 * dirt; L = L * (1 - .55 * white) + .62 * .55 * white; H += .004 * white; L *= 1 - .42 * rust; warm += rust
    # 墙脚：潮上来的一截，最上面一道白的碱边
    tide = GY + .62 + .17 * fbm(1, w, 190, 18, 5)[0][None] + .05 * fbm(h, w, 40, 19, 4); under = tide - zz; damp = step(0, .10, under) * (.55 + .45 * step(0, .7, under)); edge = np.exp(-((under - .015) / .028) ** 2) * step(-.4, .5, fbm(h, w, 22, 20, 4, .6)); L *= 1 - .48 * damp; rough -= .42 * damp; L = L * (1 - .5 * edge) + .30 * edge; H += .005 * edge; cool += damp * step(-.3, .8, fbm(h, w, 120, 21, 5)) * .9
    old = step(.15, 1.1, fbm(h, w, 60, 24, 5, .6, .22) + .7 * cloud); L *= 1 - .26 * old; dark = step(1.0, 0., np.abs(xx - P['POST'] - .12)) * .16; L *= 1 - dark
    # 门洞、窗洞：墙在这里退进去，hall.py 往里面装门、装窗
    for (x0, x1, a, b), deep in ((P['door'], .16), (P['slit'], .55)):
        jag = .006 * chip; inside = step(-.006, .006, np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(zz - a, b - zz)) + jag); H = H * (1 - inside) - deep * inside; L *= 1 - .25 * inside
    L = np.clip(L, .035, .75); rough = np.clip(rough, .24, .98); warm = np.clip(warm, 0, 1); cool = np.clip(cool, 0, 1)
    C = L[..., None] * np.array([1., .985, .99], np.float32); C = C * (1 - warm[..., None] * np.array([-.25, .22, .52], np.float32)) * (1 - cool[..., None] * np.array([.24, .02, .06], np.float32))
    cv2.imwrite(str(OUT / f'{name}_色.png'), (np.clip(C[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)); cv2.imwrite(str(OUT / f'{name}_糙.png'), (rough * 255 + .5).astype(np.uint8)); np.save(OUT / f'{name}_高.npy', H.astype(np.float32))
    fine = H - G(H, 2.2); cv2.imwrite(str(OUT / f'{name}_细.png'), (np.clip(fine / .03 + .5, 0, 1) * 65535).astype(np.uint16)); print(name, (w, h), '高低', H.min().round(3), H.max().round(3), '深浅', np.percentile(L, [2, 50, 98]).round(3))
    # 斜着打一束光，先看凹凸对不对，不用等渲染
    gx, gz = np.gradient(G(H, .8) * PPU); n = np.dstack([-gx, gz, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True); l = np.array([-.75, .45, .48]); shade = np.clip(n @ (l / np.linalg.norm(l)), 0, 1); cv2.imwrite(str(OUT / f'{name}_看.jpg'), cv2.resize((np.clip(C[..., ::-1] * shade[..., None] * 2.6, 0, 1) ** .45 * 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))

# ---------- 纸 ----------
def scales(w, h, u):
    """左页下半压着的那幅天平，照 模组_厚重的经卷.png 左上那幅的意思，铜版画的线：一根立柱，一道横梁，两只盘。w、h 是整张的像素，u 是 1 个单位多少像素。返回墨有多浓"""
    k = 4; A = np.zeros((h * k // 2, w * k // 2), np.uint8); q = k / 2; cx, cy = w * .5, h * .5; r = np.random.default_rng(8)
    P = lambda x, y: (int((cx + x * u) * q * 16), int((cy + y * u) * q * 16)); T = lambda t: max(1, int(round(t * u * q)))
    def line(pts, t=.008, v=255, closed=False): cv2.polylines(A, [np.int32([P(*p) for p in pts])], closed, v, T(t), cv2.LINE_AA, 4)
    def hatch(x0, x1, f0, f1, n, t=.0045):          # 竖着的排线，x0 到 x1 之间，从 f0(x) 到 f1(x)
        for x in np.linspace(x0, x1, n): line([(x + r.normal(0, .001), f0(x)), (x + r.normal(0, .001), f1(x))], t, int(r.uniform(150, 255)))
    prof = [(.0, -.84), (.030, -.82), (.040, -.78), (.030, -.74), (.018, -.72), (.020, -.66), (.042, -.63), (.042, -.58), (.022, -.55), (.024, -.20), (.040, -.17), (.050, -.10), (.040, -.03), (.024, .0), (.026, .40), (.046, .44), (.050, .50), (.080, .56), (.090, .60), (.20, .66), (.22, .70), (.30, .74), (.32, .80), (.32, .84)]
    for q_ in (-1, 1): line([(q_ * x, y) for x, y in prof], .008)
    line([(-.32, .84), (.32, .84)], .010); [line([(-x, y), (x, y)], .005) for x, y in prof[5::2]]
    for x, y in prof: hatch(x * .25, x * .95, lambda _: y - .012, lambda _: y + .012, 5) if x > .02 else None
    for i in range(40): y = -.54 + .92 * i / 39; line([(.004, y), (.021, y + .004)], .004)
    beam = lambda x: -.60 + .055 * abs(x) ** 1.6 - .05 * math.cos(x * 2.0) + .03; X_ = np.linspace(-.72, .72, 60); line([(x, beam(x) - .022 * (1 - abs(x) * .8)) for x in X_], .007); line([(x, beam(x) + .022 * (1 - abs(x) * .8)) for x in X_], .007); hatch(-.70, .70, lambda x: beam(x), lambda x: beam(x) + .020 * (1 - abs(x) * .8), 90)
    for q_ in (-1, 1):          # 盘：三根链子，浅浅的碗
        x, y = q_ * .72, beam(.72); drop = .66 if q_ < 0 else .70; cv2.circle(A, P(x, y), int(.018 * u * q * 16), 255, T(.006), cv2.LINE_AA, 4)
        for e in (-.21, 0, .21): n = 26; [cv2.ellipse(A, P(x + e * t / n, y + .02 + drop * t / n), (int(.006 * u * q * 16), int(.012 * u * q * 16)), 0, 0, 360, 235, 1, cv2.LINE_AA, 4) for t in range(1, n)]
        b = y + .02 + drop; cv2.ellipse(A, P(x, b), (int(.225 * u * q * 16), int(.030 * u * q * 16)), 0, 0, 360, 255, T(.007), cv2.LINE_AA, 4); bowl = lambda s_: b + .105 * math.sqrt(max(0, 1 - ((s_ - x) / .225) ** 2)); line([(s_, bowl(s_)) for s_ in np.linspace(x - .225, x + .225, 40)], .008); hatch(x - .20, x + .20, lambda s_: b + .030 * math.sqrt(max(0, 1 - ((s_ - x) / .225) ** 2)), bowl, 34); hatch(x + .02, x + .20, lambda s_: b + .05, bowl, 22, .006)
    for i in range(46): y = .86 + .10 * i / 46; w0 = .34 + .5 * (i / 46) ** .5; line([(-w0 + r.uniform(0, .1), y), (w0 - r.uniform(0, .1), y)], .0035, 170)          # 台座底下的地
    A = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; worn = step(-1.1, .1, fbm(h, w, .05 * u, 31, 5, .7) + .4); return np.clip(G(A, .6) * 1.25, 0, 1) * (.55 + .45 * worn)
def ghost(w, h, u, seed):
    """背面透过来的字：两栏，一行行的，左右反着，淡得只看得出“背面写过”"""
    r = np.random.default_rng(seed); A = np.zeros((h, w), np.float32); y = .62 * u
    while y < h - .7 * u:
        for a, b in ((.11, .47), (.53, .89)):
            x = a * w; end = b * w - (r.uniform(0, .5) * (b - a) * w if r.random() < .1 else 0)
            while x < end:
                n = r.integers(2, 8); q = []
                for _ in range(n * 2): q.append((x, y + r.uniform(-.026, .026) * u * (1.7 if r.random() < .12 else 1))); x += r.uniform(.010, .021) * u
                cv2.polylines(A, [np.int32(np.array(q) * 8)], False, float(r.uniform(.5, 1)), max(1, round(.007 * u)), cv2.LINE_AA, 3); x += .035 * u
        y += .118 * u
    return G(A, .012 * u)
def sheet(name, W, HT, spine, seed, u=260, picture=None):
    """一张旧的手工纸。W、HT 多大（单位），spine 书脊在 'l' 还是 'r'。写出颜色、高低"""
    w, h = round(W * u), round(HT * u); r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = xx / u, yy / u; inner = X if spine == 'l' else W - X; outer = W - inner; rim = np.minimum(np.minimum(outer, Y), HT - Y)
    wob = fbm(h, w, 1.2 * u, seed + 1, 3) * .012; laid = np.sin((Y + wob) * 2 * math.pi / .040); chain = np.exp(-((((X + wob * 2) / .92) % 1 - .5) * .92 / .020) ** 2); pulp = fbm(h, w, .16 * u, seed + 2, 6, .72); cloud = fbm(h, w, 1.5 * u, seed + 3, 5, .55); tooth = r.normal(0, 1, (h, w)).astype(np.float32); tooth = G(tooth, .7) * 1.6
    L = 1 + .012 * laid - .030 * chain + .030 * pulp + .022 * tooth + .020 * cloud; Z = .0011 * laid + .0020 * chain + .0026 * pulp + .0016 * tooth
    hair, dark = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)          # 纤维：浅的一层，深的几根
    for A, n, long in ((hair, int(W * HT * 210), .12), (dark, int(W * HT * 24), .10)):
        for _ in range(n): x, y, a, m = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 6.28), r.uniform(.3, 1) * long * u; c = r.normal(0, .9); q = [(x + m * t * math.cos(a + c * t), y + m * t * math.sin(a + c * t)) for t in np.linspace(0, 1, 7)]; cv2.polylines(A, [np.int32(np.array(q) * 8)], False, float(r.uniform(.3, 1)), 1, cv2.LINE_AA, 3)
    L += .040 * G(hair, .5) - .15 * G(dark, .5); Z += .0022 * G(hair, .6)
    # 黄：四边往里黄，书脊那边也黄一点；右下角翻得多，脏一些；霉点；一片水渍，边上一道深的
    brown = .80 * np.exp(-(rim + .10 * cloud) / .20) + .26 * np.exp(-(rim + .3 * cloud) / .85) + .30 * np.exp(-inner / .30) + .10 * step(-.2, 1.2, cloud); hand = np.hypot((outer - .1) / 1.0, (HT - Y - .5) / 1.25); brown += .34 * np.exp(-hand ** 2) * (.7 + .5 * pulp)
    fox = np.zeros((h, w), np.float32); near = fbm(h // 8, w // 8, .9 * u / 8, seed + 5, 3)
    for _ in range(int(W * HT * 9)):
        x, y = r.integers(0, w), r.integers(0, h)
        if near[min(y // 8, near.shape[0] - 1), min(x // 8, near.shape[1] - 1)] + r.uniform(-.5, .5) < .25: continue
        s = .010 + r.pareto(2.6) * .016; s = min(s, .075); n = int(s * 3 * u) + 2; y0, y1, x0, x1 = max(0, y - n), min(h, y + n), max(0, x - n), min(w, x + n); d = np.hypot(xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y) / (s * u) + .5 * pulp[y0:y1, x0:x1]; fox[y0:y1, x0:x1] += r.uniform(.2, .75) * (.65 * np.exp(-d ** 2 * .8) + .35 * np.exp(-(d / .4) ** 2))
    cx, cy = (W * .93 if spine == 'l' else W * .05), HT * .97; ang = np.arctan2(Y - cy, X - cx); R = np.hypot((X - cx) / 2.1, (Y - cy) / 1.75) + .10 * fbm(h, w, .7 * u, seed + 6, 5, .55) + .05 * np.sin(ang * 5 + seed); tide = 1 - R; soak = step(0, .03, tide) * .16 * np.exp(-tide / .9); line = np.exp(-(tide / .016) ** 2) * .42 + np.exp(-((tide - .17) / .022) ** 2) * .16; brown += .5 * soak + line * (.7 + .4 * pulp); Z += .004 * np.exp(-(tide / .03) ** 2)
    ink = ghost(w, h, u, seed + 7)[:, ::-1] * .085
    # 一个角折过
    dog = (outer + Y * 1.0) - .52 if spine == 'l' else (outer + (HT - Y)) - .60; L -= .11 * np.exp(-(dog / .007) ** 2); Z -= .010 * np.exp(-(dog / .012) ** 2)
    brown = np.clip(brown, 0, 1.25)[..., None]; C = np.array([.835, .782, .680], np.float32) * L[..., None]; C = C * (1 - brown * np.array([.17, .27, .43], np.float32)); C = C * (1 - np.clip(fox, 0, 1)[..., None] * np.array([.20, .36, .50], np.float32)); C = C * (1 - ink[..., None] * np.array([1., 1.05, 1.1], np.float32))
    if picture: px, py, ps = picture; a = scales(int(2.3 * ps * u), int(2.3 * ps * u), ps * u); n = a.shape[0]; x0, y0 = int((px - 1.15 * ps) * u), int((py - 1.15 * ps) * u); C[y0:y0 + n, x0:x0 + n] *= 1 - a[..., None] * np.array([.60, .72, .78], np.float32); Z[y0:y0 + n, x0:x0 + n] -= .0016 * a
    cv2.imwrite(str(OUT / f'{name}_色.png'), (np.clip(C[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)); cv2.imwrite(str(OUT / f'{name}_高.png'), (np.clip(Z / .06 + .5, 0, 1) * 65535).astype(np.uint16)); print(name, (w, h), 'KB', (OUT / f'{name}_色.png').stat().st_size // 1024); return C
def book(): sheet('左页', 5.72, 7.72, 'r', 61, picture=(2.72, 6.02, .80)); C = sheet('右页', 5.72, 7.72, 'l', 77); cv2.imwrite(str(OUT / 'leaf.png'), cv2.resize((np.clip(C[..., ::-1], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), (900, 1215), interpolation=cv2.INTER_AREA))
def page(): sheet('单页', 6.95, 8.46, 'l', 77)
def skin():
    """封面的皮：细小的颗粒、磨白的棱、压出来的双线框和角上的花"""
    u = 200; w, h = 12 * u, round(8.1 * u); up, tone = pebbles(h, w, 5, 90); wear = fbm(h, w, 190, 91, 6, .6); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rim = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / u
    press = np.exp(-((rim - .115) / .008) ** 2) + .8 * np.exp(-((rim - .155) / .005) ** 2); scuff = step(.2, 1.1, wear + .9 * np.exp(-rim / .035) + .15 * tone); H = .010 * up - .020 * press + .006 * wear; L = (.018 + .014 * up * (.6 + .6 * tone)) * (1 - .5 * press) + .055 * scuff
    C = L[..., None] * np.array([1.05, .96, .94], np.float32) + scuff[..., None] * np.array([.020, .010, .004], np.float32); cv2.imwrite(str(OUT / 'skin_色.png'), (np.clip(C[..., ::-1], 0, 1) ** .5 * 255).astype(np.uint8)); cv2.imwrite(str(OUT / 'skin_高.png'), (np.clip(H / .06 + .5, 0, 1) * 65535).astype(np.uint16)); print('skin', (w, h))

if __name__ == '__main__':
    for what in sys.argv[1:] or ['wide', 'tall']: wall(what) if what in ('wide', 'tall') else globals()[what]()
