"""把 plaza.py 的四遍光合成傍晚、暮色两张底图：天和云在这里算，远处加雾，亮处化开一点光。不再整张刷笔触（v1 那样会把石头刷糊）。
用法：art/r.sh art/orgs/twintowers/plaza_paint.py wide|tall [别的 npz 输出前缀]      产物 out/orgs/twintowers/<wide|tall>_day.png、_dusk.png，look_*.jpg 是 1440×900 那一块"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; which = sys.argv[1]; OUT = ROOT / 'out/orgs/twintowers'; src, name = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else (OUT / f'plaza_{which}.npz', None)
D = np.load(src); CAM = json.loads((ROOT / 'site/orgs/twintowers/camera.json').read_text())[which]; (W, H), (PL, PT, PR, PB), F, SKY, EYE = CAM['base'], CAM['pad'], CAM['f'], CAM['sky'], CAM['h']; names = {v.split(':')[1]: int(v.split(':')[0]) for v in D['names']}; x0, y0, x1, y1 = D['crop']
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32); smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32); mix = lambda a, b, t: a + (b - a) * t
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055).astype(np.float32); tone = lambda x, e: srgb(np.clip(x * e * (1 + x * e / 6) / (1 + x * e), 0, 1))
z = np.minimum(D['depth'], 60.).astype(np.float32); idx = np.round(D['index']).astype(int); al = np.clip(D['alpha'], 0, 1)[..., None]; h, w = z.shape; k = w / (x1 - x0); G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), max(s * k, .3)); X, Y = np.meshgrid((np.arange(w) + .5) / k + x0, (np.arange(h) + .5) / k + y0); X, Y = X.astype(np.float32), Y.astype(np.float32); is_ = lambda *n: np.isin(idx, [names[i] for i in n if i in names])

# ---------- 天：一层平的云底，按透视往天际线收；光从右边天际线底下照上来，云的下沿和朝光的边亮 ----------
def field(seed, sx, sy, n=1024):
    f = np.fft.rfft2(np.random.default_rng(seed).normal(size=(n, n))); fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; a = np.fft.irfft2(f * np.exp(-2 * np.pi ** 2 * ((fx * sx) ** 2 + (fy * sy) ** 2)), (n, n)); return (a / a.std()).astype(np.float32)
LAY = [(3, 34, 15, 20, 0, .60), (4, 17, 8, 26, 300, .36), (5, 9, 4.5, 34, 90, .22), (6, 5, 2.4, 44, 500, .14), (7, 2.8, 1.5, 56, 210, .085), (8, 1.6, 1., 70, 640, .05)]; PADS = [np.pad(field(s, a, b), ((0, 1), (0, 1)), mode='wrap') for s, a, b, *_ in LAY]; WARP = [np.pad(field(s, 40, 26), ((0, 1), (0, 1)), mode='wrap') for s in (21, 22)]
el = np.maximum((SKY - Y) / F, 0) + .035; az = (X - W / 2) / F; u, v = az / el, 1 / el
def cloud(u, v):
    take = lambda P, sc, sh: cv2.remap(P, np.mod(u_ * sc + sh, 1024).astype(np.float32), np.mod(v_ * sc + sh, 1024).astype(np.float32), cv2.INTER_LINEAR); u_, v_ = u, v; a, b = take(WARP[0], 14, 0), take(WARP[1], 14, 80); u_, v_ = u + a * .55, v + b * .30; return sum(g * take(P, sc, sh) * (smooth(el, .045, .16) if g < .1 else 1) for P, (_, _, _, sc, sh, g) in zip(PADS, LAY))
big = cloud(u, v); toward = cloud(u + .42, v + .55); up = np.clip((SKY - Y) / 420, 0, 1.6); fade = smooth(el, .036, .080); dense = smooth(big, -.30, .85) * fade; lit = np.clip((big - toward) * 1.05 + .10, -1, 1) * fade; warm = np.exp(-((X - W / 2 - 120) / 640) ** 2)
band = cloud(u * .16, v * 1.9 + 7); streak = smooth(band, .55, 1.5) * np.exp(-((SKY - Y - 26) / 34.) ** 2)                      # 贴着天际线的几道亮缝
def heavens(low, mid, high, dark, light, rim, amount, glow):
    base = np.where(up[..., None] < .35, mix(hexc(low), hexc(mid), smooth(up, 0, .35)[..., None]), mix(hexc(mid), hexc(high), smooth(up, .35, 1.1)[..., None])); base = mix(base, hexc(glow), (warm * np.exp(-up * 6.5) * .80)[..., None])
    body = mix(hexc(dark[0]), hexc(dark[1]), smooth(up, .05, .8)[..., None]); body = mix(body, hexc(light), (np.clip(lit, 0, 1) * (.42 + .48 * warm) * np.exp(-up * .8))[..., None]); a = mix(base, body, (dense * amount)[..., None]); a = mix(a, a * .86, (np.clip(-lit, 0, 1) * dense)[..., None]); return mix(a, hexc(rim), np.clip(streak * .75 + (np.exp(-((big + .12) / .16) ** 2) * fade * np.clip(lit + .2, 0, 1) * np.exp(-up * 2.2)) * .8, 0, .9)[..., None])
day_sky = heavens('#efc79c', '#c9a09f', '#8c768f', ('#94798a', '#675672'), '#ecb9a0', '#ffe3b8', .90, '#ffe0b0'); dusk_sky = heavens('#b58a97', '#84698a', '#54486b', ('#655578', '#433958'), '#a88098', '#dcaeb0', .80, '#d3a3a0')

# ---------- 合光 ----------
pave = is_('pave')[..., None]; near = smooth(Y, H * .52, H * 1.25)[..., None]; part = lambda tag: [np.maximum(D[f'{tag}g_{g}'], 0) for g in ('sun', 'rim', 'sky', 'lamp')]; sun, rim, sky, lamp = part(''); town = part('t_'); tz = np.minimum(D['t_depth'], 60)[..., None]; ta = np.clip(D['t_alpha'], 0, 1)[..., None]
haze_near = G(smooth(z, 1.80, 1.95) * (.04 + .10 * smooth(Y, 60, 240)), .8)[..., None]; haze_town = (.30 + .56 * (1 - np.exp(-np.maximum(tz - 2.4, 0) * .62))) * (smooth(Y, -60, SKY)[..., None] * .35 + .65) + .55 * smooth(Y, SKY - 6, SKY + 75)[..., None]
def grade(a, sat, gam, purple):
    g = lum(a)[..., None]; a = np.clip(g + (a - g) * sat, 0, 1) ** gam; shade = 1 - smooth(g, .06, .50); return a + (hexc('#4a3350') - .22) * shade * purple
def finish(a, city, heaven, haze, hot, floor, amount, cut):
    """从远到近叠：天，天际线以下的亮雾，城，近处"""
    veil = mix(hexc(haze), hexc(hot), (warm * .8)[..., None]); back = np.where((Y > SKY - 2)[..., None], mix(hexc(floor[0]), hexc(floor[1]), np.clip((Y - SKY) / 130, 0, 1)[..., None]), heaven); city = mix(city, veil, np.clip(haze_town * amount, 0, .985)); city = np.where((Y > SKY - 2)[..., None], mix(city, back, smooth(Y, SKY - 2, SKY + 24)[..., None]), city); back = city * ta + back * (1 - ta)
    a = np.where(pave, mix(a, a * cut, near), a); a = mix(a, veil, haze_near * amount); return a * al + back * (1 - al)
def bloom(a, src_, gain, tint): s = np.clip(src_, 0, 1.6) * np.ones(3, np.float32); return a + (G(s, 2.5) * .30 + G(s, 9) * .34 + G(s, 30) * .30) * gain * hexc(tint)
stonec = lambda a, s: np.clip(mix(G(a, .9), a, 1 + s), 0, 1)                                                       # 石头的细处再提一点
stone_day = lambda s_, r_, k_: grade(tone(s_ * np.array([1.02, .96, .88]) + r_ * .34 + k_ * np.array([.86, .90, 1.02]) * .92, 1.62), .86, 1.12, .16); stone_dusk = lambda r_, k_: grade(tone(k_ * np.array([.74, .66, .90]) + r_ * .045 * np.array([1.0, .7, .95]), 1.95) * .92, .62, 1.10, .16)
day = np.where(pave, grade(tone(np.minimum(sun, 2.2) * .74 + rim * .22 + sky * 1.05, 1.5), .72, 1.10, .14) * .82, stone_day(sun, rim, sky)); dusk = np.where(pave, grade(tone(sky * np.array([.74, .66, .90]) + rim * .035 * np.array([1.0, .7, .95]), 1.75) * .80, .62, 1.06, .16), stone_dusk(rim, sky))
day = finish(day, stone_day(*town[:3]), day_sky, '#d2aa9c', '#f0c69c', ('#ffe3b6', '#dcb391'), 1., .74); dusk = finish(dusk, stone_dusk(*town[1:3]), dusk_sky, '#7d6787', '#a5808f', ('#b58c9b', '#7d6079'), .95, .80); lamp = lamp + town[3] * (1 - al) * .55
fire = np.where(pave, np.minimum(lamp, .35), np.minimum(lamp, 3.)); day = 1 - (1 - np.clip(day, 0, 1)) * (1 - np.clip(tone(fire, .012), 0, 1)); dusk = 1 - (1 - np.clip(dusk, 0, 1)) * (1 - np.clip(tone(fire, .8), 0, 1))
day = stonec(day, .30); dusk = stonec(dusk, .34); day = day * .70 + (day * day * (3 - 2 * day)) * .30
hot = np.clip(lum(day) - .80, 0, 1)[..., None] * np.where(al > .5, .7, 1.4); day = np.clip(bloom(day, hot * np.where(pave, .3, 1), .55, '#ffd9a8'), 0, 1); dusk = np.clip(bloom(dusk, np.where(pave, 0, tone(fire, .8)), .50, '#ffb46a'), 0, 1)
# 往下抬头前看到的那片石板：越往下越接近推进最后停的颜色
low = smooth(Y, H * .80, H + PB * .72)[..., None]; tex = lambda a: np.clip(lum(a) / np.maximum(G(lum(a), 40), .02), .55, 1.6)[..., None]; plum = hexc('#2f2031'); day = mix(day, plum * (.70 + .30 * tex(day)), low * .92 * al); dusk = mix(dusk, plum * .92 * (.72 + .28 * tex(dusk)), low * .92 * al)
grain = cv2.GaussianBlur(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), (0, 0), .6)[..., None] * .009
for a, n in ((day, 'day'), (dusk, 'dusk')):
    q = Image.fromarray((np.clip(a + grain, 0, 1) * 255 + .5).astype(np.uint8)); q.save(f'{name}_{n}.png' if name else OUT / f'{which}_{n}.png')
    if not name: l, t = round(PL * k), round(PT * k); q.crop((l, t, l + round(W * k), t + round(H * k))).save(OUT / f'look_{which}_{n}.jpg', quality=92)
print('好', which, w, h)
