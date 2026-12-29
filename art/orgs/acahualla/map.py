"""手画的部族地图，照官方 Avg_ac12_11 的画法重画一张，没有用它的像素。用法：art/r.sh art/orgs/acahualla/map.py wide|tall
官方的画法：不透明的颜料平铺，块和块的边利落、微微不直；同一块里颜色慢慢变；林子的边是一团团圆叠出来的，深浅两三层；纸折过四折，折痕一侧有一道宽的暗；沙地边上溅了点子。
产物：out/orgs/acahualla/map-<式样>.png、site/orgs/acahualla/img/map-<式样>.webp"""
import pathlib, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import splev, splprep
from scipy.ndimage import gaussian_filter as blur, map_coordinates
P = pathlib.Path(__file__).resolve().parents[3]; O = P / 'out/orgs/acahualla'; IMG = P / 'site/orgs/acahualla/img'
hexa = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
WAY = sys.argv[1]; W, H = {'wide': (1440, 900), 'tall': (820, 1180)}[WAY]; K = 1.75; w, h = round(W * K), round(H * K); rng = np.random.default_rng({'wide': 11, 'tall': 12}[WAY])
yy, xx = np.mgrid[0:h, 0:w].astype('float32'); U, V = xx / K, yy / K


def clouds(size, octaves=4):
    t, amp = np.zeros((h, w)), 1.
    for i in range(octaves):
        s = max(2., size * K / 2 ** i); n = rng.normal(size=(int(h / s) + 4, int(w / s) + 4)).astype('float32'); t += amp * cv2.remap(n, xx / s + 1, yy / s + 1, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); amp *= .5
    return t / t.std()


wx, wy = (clouds(26, 3) * .8 + clouds(7, 2) * .35) * K, (clouds(26, 3) * .8 + clouds(7, 2) * .35) * K                # 手不稳：边微微不直


def mask(draw):
    im = Image.new('L', (w * 2, h * 2)); draw(ImageDraw.Draw(im), lambda p: [(x * K * 2, y * K * 2) for x, y in p], K * 2); m = np.asarray(im.resize((w, h), Image.LANCZOS), 'float32') / 255
    return cv2.remap(m, xx + wx.astype('float32'), yy + wy.astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def curve(points, closed=True, n=500, s=0):
    q = np.array(points + (points[:1] if closed else []), float); (tck, _) = splprep(q.T, s=s, per=closed, k=3); return np.stack(splev(np.linspace(0, 1, n), tck), 1).tolist()


def region(points): return mask(lambda d, f, k: d.polygon(f(curve(points)), fill=255))


def dots(centres): return mask(lambda d, f, k: [d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=255) for x, y, r in centres])


def scallop(path, r, n, jitter=.5, gap=1.05):
    """沿一条线摆一串大小不一的圆：树冠的边"""
    q = np.array(curve(path, False, 900)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; out, t = [], 0
    while t < s[-1]: i = np.searchsorted(s, t); R = r * rng.uniform(1 - jitter, 1 + jitter); x, y = q[min(i, 899)] + rng.normal(size=2) * R * .28; out.append((x, y, R)); t += R * gap
    return out


col = np.zeros((h, w, 3)); n1, n2, n3 = clouds(330, 3), clouds(90, 3), clouds(18, 3)


def lay(m, colour, a=1., vary=1.):
    c = hexa(colour)[None, None] * (1 + vary * (.045 * n1 + .022 * n2 + .008 * n3))[..., None]; k = (m * a)[..., None]; col[:] = col * (1 - k) + c * k


def add(m, colour, a): k = (np.clip(m * a, 0, 1))[..., None]; col[:] = col * (1 - k) + hexa(colour) * k


SAND, LIGHT, DEEP, SHORE, SEA, RIVER = '#cb9a50', '#808947', '#495139', '#d0d8c0', '#889098', '#818992'
S = lambda pts: [(x * W, y * H) for x, y in pts]
if WAY == 'wide':
    sands = [S([(-.05, -.05), (.24, -.05), (.225, .07), (.165, .165), (.10, .27), (.050, .38), (.062, .52), (.075, .62), (.060, .74), (.068, .86), (.085, 1.05), (-.05, 1.05)]), S([(.385, -.06), (.62, -.06), (.60, .012), (.545, .052), (.47, .040), (.41, .012)])]
    light = S([(.19, -.06), (.38, -.06), (.33, .03), (.265, .085), (.20, .20), (.14, .33), (.115, .45), (.13, .64), (.15, .84), (.175, 1.06), (.05, 1.06), (.05, .80), (.045, .58), (.035, .37), (.085, .26), (.15, .15)]); light2 = S([(.36, -.06), (.66, -.06), (.64, .05), (.56, .098), (.46, .082), (.38, .035)])
    rim_light = [S([(.225, .02), (.16, .14), (.095, .26), (.050, .38), (.066, .56), (.062, .74), (.08, 1.02)]), S([(.39, .015), (.47, .055), (.55, .062), (.62, .012)])]
    rim_deep = [S([(.355, -.01), (.30, .06), (.235, .14), (.175, .26), (.135, .38), (.13, .55), (.145, .70), (.165, .86), (.19, 1.02)]), S([(.355, .03), (.46, .095), (.56, .11), (.65, .06), (.69, -.01)])]
    shore = S([(.81, -.06), (.775, .12), (.80, .27), (.765, .42), (.715, .57), (.665, .72), (.60, .90), (.555, 1.06), (1.06, 1.06), (1.06, -.06)]); inset = 34; rivers = [(S([(.312, -.03), (.325, .10), (.345, .24), (.338, .40), (.325, .56), (.352, .74), (.372, .90), (.362, 1.05)]), 9, 22)]; crease = (.50, .50); isle = None
else:
    sands = [S([(-.08, -.05), (.37, -.05), (.35, .035), (.27, .075), (.11, .13), (.035, .24), (.05, .42), (.055, .60), (.04, .80), (-.08, .80)])]
    light = S([(.33, -.05), (.52, -.05), (.47, .025), (.40, .07), (.27, .115), (.13, .20), (.09, .33), (.11, .50), (.115, .66), (.13, .85), (.02, .85), (.04, .60), (.03, .42), (.01, .24), (.09, .125), (.25, .075)]); light2 = S([(.50, -.05), (.72, -.05), (.69, .02), (.60, .036), (.53, .015)])
    rim_light = [S([(.345, .02), (.27, .075), (.10, .135), (.03, .24), (.045, .42), (.05, .60), (.04, .78)])]; rim_deep = [S([(.50, -.01), (.44, .055), (.31, .115), (.16, .20), (.12, .33), (.13, .50), (.135, .66), (.15, .82)])]
    shore = S([(.82, -.05), (.79, .10), (.82, .24), (.78, .38), (.72, .56), (.66, .74), (.60, 1.05), (1.1, 1.05), (1.1, -.05)]); inset = 26; rivers = [(S([(.31, -.03), (.32, .10), (.345, .22), (.335, .38), (.325, .54), (.35, .70), (.37, .88), (.36, 1.05)]), 8, 18)]; crease = (.50, .50); isle = None

lay(np.ones((h, w)), DEEP)
wash = np.clip(clouds(210, 2) * .5, 0, 1); add(wash, '#424b3a', .55); add(np.clip(-clouds(240, 2) * .5 - .1, 0, 1), '#525a3b', .5)
lay(np.maximum(region(light), region(light2)), LIGHT)
for path in rim_light: lay(dots(scallop(path, 24, 0)), LIGHT)
for m in sands: lay(region(m), SAND)
for path in rim_light: lay(dots([(x, y, r) for x, y, r in scallop(path, 21, 0, .6, 1.5)]), LIGHT); lay(dots([(x - 26, y + rng.normal() * 9, r * .5) for x, y, r in scallop(path, 20, 0, .6, 4.5)]), LIGHT, .55)
for path in rim_deep: lay(dots(scallop(path, 32, 0, .45, .8)), DEEP); lay(dots([(x + rng.normal() * 10, y + rng.normal() * 10, r * .8) for x, y, r in scallop(path, 26, 0, .5, 1.6)]), '#424a36', .55); lay(dots([(x - 40, y + rng.normal() * 16, r * .62) for x, y, r in scallop(path, 24, 0, .5, 5)]), DEEP, .85)
inside = [(rng.uniform(.14, .72) * W, rng.uniform(.04, .97) * H, rng.uniform(16, 44)) for _ in range(46)]          # 林子里面隐约的树团
for i in range(3): add(dots(inside[i::3]), ('#414a37', '#525b3f', '#444d38')[i], .30)
# 岸和海：浅滩是一条宽窄不匀的边
sq = np.array(curve(shore, True, 160)); wide = np.interp(np.arange(160), np.arange(0, 161, 8), inset * rng.choice([.45, .7, 1, 1.5, 2.1], 21) * rng.uniform(.8, 1.2, 21)); sea = [(x + (t if x < W else 0), y + (t * .25 if x < W else 0)) for (x, y), t in zip(sq[::4].tolist(), wide[::4])]; lay(region(shore), SHORE); add(region([(x + 8, y) for x, y in shore]) * np.clip(n2, 0, 1), '#dde2cf', .5); lay(region(sea), SEA); add(np.clip(clouds(150, 3) * .5, 0, 1) * region(sea), '#7c868f', .55)
for path, a, b in rivers:
    q = np.array(curve(path, False, 400)); r = np.interp(np.linspace(0, 1, 400), [0, .25, .5, .75, 1], [a * .7, b * .42, b * .5, b * .44, b * .62]) * (1 + .30 * np.sin(np.linspace(0, 17, 400) + 1) * np.sin(np.linspace(0, 5, 400))); pool = [(q[i][0] + s * 9, q[i][1] + d, t) for i, s, d, t in ((190, 1, -14, 15), (198, 1, 0, 17), (207, 1, 14, 14))]; lay(dots([(x, y, t) for (x, y), t in zip(q, r)] + pool), RIVER); add(dots([(q[200][0] + 11, q[200][1] + 2, 6.5)]), DEEP, 1)
def falls(d, f, k):                                    # 官方地图上标瀑布的那个小图
    x, y, g = FALL; R = lambda a, b, c, e: d.rectangle([v * k for v in (x + a * g, y + b * g, x + c * g, y + e * g)], fill=255); R(-30, 0, 22, 9); d.pieslice([v * k for v in (x + 4 * g, y, x + 40 * g, y + 36 * g)], 270, 360, fill=255); R(6, 6, 16, 70); R(20, 6, 40, 70)
FALL = (rivers[0][0][3][0] + 40, .285 * H, 1.05) if WAY == 'wide' else (rivers[0][0][3][0] + 38, .325 * H, 1.); add(mask(falls), RIVER, 1); fx, fy, fg = FALL; add(mask(lambda d, f, k: d.polygon(f([(fx + a * fg, fy + b * fg) for a, b in ((-2, 74), (3, 68), (14, 70), (24, 66), (33, 70), (54, 71), (56, 75))]), fill=255)), SHORE, 1)
# 海面上几笔白浪，沙上溅的点子
def waves(d, f, k):
    for _ in range(9 if WAY == 'wide' else 6):
        x, y, L = rng.uniform(.80, .97) * W, rng.uniform(.10, .60) * H, rng.uniform(34, 80); t = np.linspace(0, 1, 40); d.line(f(zip(x + t * L, y + 1.8 * np.sin(t * L / 4.2))), fill=255, width=round(1.7 * k))
add(mask(waves) * region(sea), '#c9d0d2', .75)
sp = []
for _ in range(7): cx, cy, s = rng.uniform(0, .07) * W, rng.uniform(.15, .98) * H, rng.uniform(8, 26); sp += [(cx + rng.normal() * s, cy + rng.normal() * s, abs(rng.normal(0, 2.4)) + .5) for _ in range(26)]
add(dots(sp), '#e3bd77', .55)
# 纸：两道折痕，一侧宽宽地暗下去，折线上一道细的磨白；整张从上到下慢慢沉一点；极细的颗粒
cx, cy = crease[0] * W, crease[1] * H; dx, dy = U - cx - wx / K * .3, V - cy - wy / K * .3
shade = lambda d, a, r: np.where(d < 0, np.exp(d / r) * a, np.exp(-d / (r * .22)) * a * .30)
dark = np.maximum(shade(dy, .24, 52), shade(dx, .17, 60)); col *= (1 - dark * (1 + .25 * n2 * .4))[..., None]
line = np.maximum(np.exp(-(dy / .55) ** 2), np.exp(-(dx / .55) ** 2) * .8) * np.clip(.55 + n3 * .35, 0, 1); col += (np.array([222, 214, 180.]) - col) * (line * .16)[..., None]
edge = np.minimum(np.minimum(U, W - U), np.minimum(V, H - V)); col *= (1 - .16 * np.exp(-edge / 70) - .02 * V / H)[..., None]; col *= 1.05
grain = blur(rng.normal(size=(h, w)), .7); grain /= grain.std(); dry = cv2.GaussianBlur(rng.normal(size=(h, w)).astype('float32'), (0, 0), 14, sigmaY=1); dry /= dry.std(); col *= (1 + .010 * grain + .003 * dry)[..., None]
im = Image.fromarray(col.clip(0, 255).astype('uint8')); im.save(O / f'map-{WAY}.png'); im.save(IMG / f'map-{WAY}.webp', quality=84, method=6); print(WAY, im.size, (IMG / f'map-{WAY}.webp').stat().st_size // 1000, 'KB')
