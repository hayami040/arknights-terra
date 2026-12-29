"""木桌的三张图：颜色、高低、粗糙。真的按实木算：树心在板下面某处，年轮是绕着树心的一圈圈，板面把它切开，
切在边上出山形纹，切在正中出直纹。一厘米 80 像素，四块板，每块切法不同。光在 stationery.py 里打。
用法：art/r.sh art/orgs/routezero/wood.py 出图文件夹"""
import pathlib, sys
import cv2, numpy as np
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
W, H = 3360, 2100                                        # 比出图四边各多一点
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, m: a + (b - a) * m[..., None]


def noise(cx, cy, seed, octaves=4, gain=.5, w=W, h=H):
    """平滑随机花纹，cx、cy 是一格多少像素；大约 -1～1"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.
    for k in range(octaves):
        gx, gy = max(cx / 2 ** k, 1), max(cy / 2 ** k, 1); nx, ny = int(w / gx) + 4, int(h / gy) + 4
        g = r.uniform(-1, 1, (ny, nx)).astype(np.float32); m = np.array([[gx, 0, -gx * r.uniform(.5, 1.5)], [0, gy, -gy * r.uniform(.5, 1.5)]], np.float32)
        out += amp * cv2.warpAffine(g, m, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); amp *= gain
    return out / 1.25


SEAMS = [352, 1052, 1752]                                # 板缝在哪几行；四块板
#        树心离板中线多远、埋多深、往哪头斜、起伏、年轮多宽、深浅、种子
PLANKS = [(-1500, 620, .020, 20, 19, .02, 5), (70, 300, .052, 46, 27, .05, 11), (1250, 980, -.022, 26, 21, -.05, 23), (-160, 210, -.046, 40, 25, .00, 37)]
KNOTS = [(170, 965, 26, 1.0), (2905, 1450, 13, .7)]      # 节疤：在哪、多大、多重


def board(i, y0, y1):
    yc, zc, slope, sway, wide, tone, seed = PLANKS[i]; h = y1 - y0; y, x = np.mgrid[0:h, 0:W].astype(np.float32)
    one = noise(1500, 1e9, seed, 3, .45, W, 1)[0] * sway                      # 整根木头的弯
    bend = one[None] + noise(700, 260, seed + 1, 3, .5, W, h) * 9
    Y = y - h / 2 - yc - bend; Z = zc + slope * (x - W * .45) + noise(1300, 1e9, seed + 2, 2, .5, W, 1)[0][None] * 30
    r = np.hypot(Y, Z) + noise(520, 60, seed + 3, 4, .55, W, h) * 5.5 + noise(150, 2.6, seed + 5, 3, .6, W, h) * 2.6 + noise(14, 3, seed + 14, 2, .6, W, h) * .8
    for kx, ky, R, much in KNOTS:                                                                         # 年轮绕着节疤走
        if y0 <= ky < y1: d = np.hypot((x - kx) / 2.6, y + y0 - ky); r += much * R * 2.6 * np.exp(-(d / (R * 1.9)) ** 1.3)
    line = np.random.default_rng(seed + 4); bumps = np.cumsum(line.uniform(.62, 1.5, 4000)).astype(np.float32); t = np.interp(r / wide, bumps - bumps[0], np.arange(4000)).astype(np.float32); ring = np.floor(t); f = t - ring
    each = line.uniform(-1, 1, 4096).astype(np.float32)[ring.astype(int) & 4095]
    early = (1 - step(.02, .62, f)) * (step(0, .07, f) * .45 + .55); band = step(0, .03, f) * (1 - step(.10, .30, f)); late = step(.55, .97, f)          # 春材松、有大孔；秋材密、发亮
    fibre = noise(260, 2.2, seed + 6, 3, .6, W, h); streak = noise(1500, 26, seed + 7, 4, .55, W, h); cloud = noise(900, 240, seed + 8, 3, .5, W, h)
    hair = noise(70, 1.25, seed + 16, 2, .7, W, h) * (.55 + .45 * np.clip(noise(420, 40, seed + 17, 2, .5, W, h) + .5, 0, 1.4)) + .35 * noise(5, 1.1, seed + 18, 1, .5, W, h)          # 细到一两个像素的纤维
    v = .60 + tone + .07 * late - .175 * early * (.78 + .35 * each) + .025 * each + .075 * fibre + .085 * hair + .10 * streak + .09 * cloud
    # 管孔：顺着纹理的短细沟，多半在春材里
    pores = np.zeros((h * 3, W * 3), np.uint8); rg = np.random.default_rng(seed + 9); n = int(h * W / 26); px, py = rg.uniform(0, W, n), rg.uniform(0, h, n); e = band[py.astype(int), px.astype(int)]; clump = noise(180, 14, seed + 19, 3, .6, W, h)[py.astype(int), px.astype(int)]; keep = rg.random(n) < .012 + .80 * e ** 1.6 * np.clip(.55 + .9 * clump, .08, 1)          # 只在春材那一窄条里，一簇一簇的
    slope1 = np.gradient(one)
    for a, b, s in zip(px[keep], py[keep], e[keep]):
        L = rg.gamma(2.2, 5.2) * (.6 + .6 * s); k = slope1[min(int(a), W - 1)] + rg.normal(0, .006); p = lambda q: (int(round((a + q) * 48)), int(round((b + k * q) * 48))); cv2.line(pores, p(-L), p(L), int(255 * rg.uniform(.35, 1.) * (.45 + .55 * float(s))), int(rg.choice((1, 2), p=(.55, .45) if s > .4 else (.9, .1))), cv2.LINE_AA, 4)
        crack = np.zeros((h, W), np.uint8)
    # 木射线：切得正的地方横着的亮斑，切得平的地方只剩细点
    face = np.abs(Y) / np.maximum(r, 1); fleck = step(.42, .78, noise(34, 9, seed + 12, 3, .55, W, h) + .5 * noise(260, 70, seed + 13, 2, .5, W, h)) * step(.80, .97, face)
    knot = np.zeros((h, W), np.float32)
    for kx, ky, R, much in KNOTS:
        if y0 <= ky < y1:
            d = np.hypot((x - kx) / 1.35, y + y0 - ky) + noise(30, 24, seed + 15, 3, .5, W, h) * R * .16; core = 1 - step(R * .55, R * 1.05, d); halo = np.exp(-(d / (R * 2.2)) ** 2); rings = .5 + .5 * np.sin(d / R * 13); v -= much * (core * (.34 + .16 * rings) + halo * .16); knot = np.maximum(knot, core * much)
            for q in range(5): a = rg.uniform(0, 6.28); cv2.line(crack, (int(kx), int(ky - y0)), (int(kx + math_cos(a) * R * .8), int(ky - y0 + math_sin(a) * R * .8)), 180, 1, cv2.LINE_AA)
    pores = cv2.resize(cv2.GaussianBlur(pores.astype(np.float32) / 255, (0, 0), sigmaX=4, sigmaY=.5), (W, h), interpolation=cv2.INTER_AREA) * 1.5; pores = np.maximum(pores, crack.astype(np.float32) / 255 * .8)
    return v, pores, fleck, early, fibre + .8 * hair, knot


math_cos, math_sin = np.cos, np.sin
rows = [0, *SEAMS, H]; parts = [board(i, a, b) for i, (a, b) in enumerate(zip(rows, rows[1:]))]; v, pores, fleck, early, fibre, knot = (np.concatenate(p) for p in zip(*parts)); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
v = np.clip(v + .05 * fleck, 0, 1.1); C = np.zeros((H, W, 3), np.float32)
for a, b, p, q in ((-.01, .34, '#6b482b', '#a47a50'), (.34, .62, '#a47a50', '#c5a177'), (.62, 1.11, '#c5a177', '#dfc5a0')): m = (v >= a) & (v < b); C = np.where(m[..., None], mix(np.broadcast_to(hexc(p), C.shape), hexc(q), np.clip((v - a) / (b - a), 0, 1)), C)
warm = noise(1100, 300, 71, 3); C = C * (1 + .035 * warm[..., None] * np.array([1., .2, -1.2], np.float32)); C = mix(C, hexc('#6a482c'), np.clip(pores * .34, 0, .4)); C = mix(C, hexc('#f0d9b4'), fleck * .20)
# 用旧的痕迹：细划痕、板缝边上的灰
rg = np.random.default_rng(90); scratch = np.zeros((H, W), np.uint8)
for _ in range(230):
    a, b, th = rg.uniform(0, W), rg.uniform(0, H), rg.normal(-.5, .55); L = rg.gamma(2, 46); c = rg.normal(0, .0012); pts = np.array([(a + np.cos(th + c * q) * q, b + np.sin(th + c * q) * q) for q in np.linspace(0, L, 9)]); cv2.polylines(scratch, [np.round(pts * 16).astype(np.int32)], False, int(255 * rg.uniform(.15, .8) ** 1.6), 1, cv2.LINE_AA, 4)
scratch = scratch.astype(np.float32) / 255
near = np.min([np.abs(y - s) for s in SEAMS], 0); grime = np.exp(-(near / 9) ** 1.2) * np.clip(.7 + .5 * noise(240, 20, 77, 3), 0, 1.3)
C = C * (1 - .20 * grime)[..., None]; C = mix(C, hexc('#ead2ac'), scratch * .16)
worn = np.clip(noise(900, 520, 81, 3) * .8 + .1, 0, 1)
height = -.6 * np.clip(pores, 0, 1) - .12 * early + .05 * fibre - .22 * scratch + .03 * noise(5, 3, 83, 2) + .10 * noise(420, 130, 84, 3) - .2 * knot; height = np.clip(.72 + .28 * height, 0, 1)
rough = .47 + .12 * early + .20 * np.clip(pores, 0, 1) + .05 * fibre - .10 * worn - .07 * fleck + .12 * scratch + .05 * noise(130, 90, 85, 4) + .12 * grime
save = lambda name, a: cv2.imwrite(str(OUT / name), a); save('desk_colour.png', (np.clip(C[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8)); save('desk_height.png', (height * 65535).astype(np.uint16)); save('desk_rough.png', (np.clip(rough, .05, 1) * 255 + .5).astype(np.uint8)); print('木桌', C.mean((0, 1)) * 255, height.min(), height.max(), rough.mean())
