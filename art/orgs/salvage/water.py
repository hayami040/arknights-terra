"""海面要用的几张底料，画水的是 site/orgs/salvage/sea.js（显卡实时画）。先渲好 crane.py 的 shade、shade-arms、water、water-arms。
用法：art/r.sh art/orgs/salvage/water.py <wide|long|tall> [--from _tmp]      写进 site/orgs/salvage/img/
  sea-body-<版面>.webp   海水本身的颜色：中间深，靠桥朝里那一圈透出青来（水下有基座），云在水上压出影子
  sea-marks-<版面>.webp  上下四格灰图：桥的影子、朝里的臂的影子、离桥墩多远、离吊缆多远
  waves.png              一块四边接得上的浪：红绿是斜度，蓝是浪高（只在 wide 时重出）
"""
import json, pathlib, sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
HERE = pathlib.Path(__file__).resolve().parent
IMG = HERE.parents[2] / 'site/orgs/salvage/img'
mode = sys.argv[1]
SRC = HERE / (sys.argv[sys.argv.index('--from') + 1] if '--from' in sys.argv else 'out')
P = json.load(open(HERE / 'out/places.json'))[mode]
S = json.load(open(HERE / 'stage.json'))['tall' if mode == 'tall' else 'wide']
SW, SH = P['size']
RING, BODY = 1.24, 1.6                    # 影子那张、海色那张各比版面大多少，和 sea.js 一致
SHORE = 90                                # 离墩子多远记到多少（版面像素），再远都当一样
hexed = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])

def noise(x, y, size, octaves, seed, fall=.5):
    """x、y 版面像素；size 最大的一团多大"""
    r, total, amp, norm = np.random.default_rng(seed), 0, 1, 0
    for o in range(octaves):
        g = r.normal(size=(256, 256))
        k = 2 ** o / size
        total = total + amp * map_coordinates(g, [(y * k + 128) % 255, (x * k + 128) % 255], order=3, mode='wrap')
        norm += amp ** 2; amp *= fall
    return total / norm ** .5
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
mixed = lambda p, q, t: p + (q - p) * t[..., None]

# ---------- 影子和水线 ----------
def gray(name): return np.asarray(Image.open(SRC / f'{mode}_{name}.png').convert('RGBA')).astype(np.float32)[..., 1] / 255
def light(name):
    v = gray(name); v = np.where(v < .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); return np.clip(v / np.percentile(v, 92), 0, 1)          # 换成真的光量再存
bridge, arms = light('shade'), light('shade-arms')
h, w = bridge.shape
px = SW * RING / w                        # 一格是几个版面像素
def shore(name):
    m = np.asarray(Image.open(SRC / f'{mode}_{name}.png').convert('RGBA').resize((w, h), 0)).astype(np.float32); m = m[..., 1] * (m[..., 3] / 255) > 90
    return m, np.clip(distance_transform_edt(~m) * px / SHORE, 0, 1)
fixed, d_fixed = shore('water')
ropes, d_ropes = shore('water-arms')
# 墩子站的地方全黑，糊开时会把旁边染黑：先用周围的亮度补上
def heal(v, hole):
    k = gaussian_filter((~hole).astype(np.float32), 9); return np.where(hole, gaussian_filter(np.where(hole, 0, v), 9) / np.maximum(k, 1e-3), v)
bridge = gaussian_filter(heal(bridge, fixed), 1.6 / px)
arms = gaussian_filter(arms, 1.3 / px)
marks = np.vstack([bridge, arms, d_fixed, d_ropes])
Image.fromarray((np.clip(marks, 0, 1) * 255 + .5).astype(np.uint8)).convert('RGB').save(IMG / f'sea-marks-{mode}.webp', quality=92, method=6)

# ---------- 海水的颜色 ----------
W = 1500; H = round(W * SH / SW); step = SW * BODY / W
x, y = np.meshgrid((np.arange(W) + .5) * step - SW * BODY / 2, (np.arange(H) + .5) * step - SH * BODY / 2)     # 离窗口正中多远
cx, cy = P['centre'][0] - SW / 2, P['centre'][1] - SH / 2
rx, ry = P['radius'][0] + P['gap'], P['radius'][1] + P['gap']
t = np.hypot((x - cx) / rx, (y - cy) / ry)                       # 1 是桥的中线
far = (t - 1) * np.hypot(x - cx, y - cy) / np.maximum(t, 1e-3)   # 离桥中线多远（里负外正）
n1, n2, n3 = noise(x, y, 420, 5, 11), noise(x, y, 170, 5, 23), noise(x * .55 + y * .3, y - x * .2, 90, 5, 37)
deep, blue, teal, glow = map(hexed, ('#061b27', '#0a4560', '#0b6f7e', '#1d9ba3'))
angle = np.arctan2(y - cy, x - cx)
c = np.broadcast_to(deep, (*x.shape, 3)).copy()
# 环里：从桥往中心越来越深。水下有一圈基座，靠桥的地方浅
inward = np.clip(-far, 0, None)
line = np.array([q for s in P['spans'].values() for q in s]) - np.array([SW, SH]) / 2
from scipy.spatial import cKDTree
near = cKDTree(line).query(np.stack([x, y], -1).reshape(-1, 2))[0].reshape(x.shape)      # 离桥多远：底下敞口的地方没有桥，也就没有基座
shelf = np.exp(-(np.clip(near + n1 * 34 + n2 * 14 - 8, 0, None) / 122) ** 1.5) * smooth(60, 10, far)
c = mixed(c, blue, smooth(330, 60, np.minimum(near, inward + 60) + n1 * 46) * .80)
c = mixed(c, teal, np.clip(shelf * (.92 + .30 * n2), 0, 1) * .92)
# 亮的一片在上沿和右下，和片子 1:32 一样不是一圈匀的
lit = np.clip(.5 + .5 * np.cos(angle + 1.75), 0, 1) ** 2 * .9 + np.clip(.5 + .5 * np.cos(angle - .62), 0, 1) ** 6 * .8
c = mixed(c, glow, np.clip(shelf ** 1.7 * lit * (.62 + .34 * n2 + .22 * n3), 0, .8))
# 环外：外海，蓝一些，深浅成片
out = smooth(-10, 46, far)
sea = mixed(np.broadcast_to(hexed('#0a4763'), c.shape), hexed('#117d97'), np.clip(.40 + .34 * n1 + .16 * n2, 0, 1)); sea = mixed(sea, hexed('#07304a'), np.clip(-.2 - .5 * n1, 0, .7))
c = mixed(c, sea, out)
# 洋流：长长的淡条
flow = noise(x * .25 + y * .11, y * 1.0 - x * .35, 46, 4, 51); c = c * (1 + .075 * np.clip(flow, -1.6, 1.6)[..., None] * (.35 + .65 * smooth(.35, .95, t))[..., None])
# 云的影子：云在上面，光从右上来，影子落在它左下
C = np.load(HERE / f"out/{'tall' if mode == 'tall' else 'wide'}_cloud_a.npy"); ch, cw = C.shape; unit = 100 * (.89 if mode == 'long' else 1)
def cover(dx, dy): return map_coordinates(np.clip(C * 2.2, 0, 1), [((y - cy - dy) / unit / S['cover'][1] + .5) * ch, ((x - cx - dx) / unit / S['cover'][0] + .5) * cw], order=1, mode='nearest')
dark = gaussian_filter(cover(-54, 58), 20 / step)
c = c * (1 - .50 * dark[..., None] * np.array([1, .92, .86]))
c = c + np.random.default_rng(1).normal(size=c.shape) * .003
Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)).save(IMG / f'sea-body-{mode}.webp', quality=94, method=6)

# ---------- 浪 ----------
if mode == 'wide':
    N = 512; r = np.random.default_rng(5)
    kx, ky = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N); k = np.hypot(kx, ky); k[0, 0] = 1
    wind = np.array([np.cos(2.5), np.sin(2.5)]); along = np.abs(kx * wind[0] + ky * wind[1]) / k
    power = np.exp(-(5.5 / k) ** 2) * k ** -3.35 * (.10 + .90 * along ** 3) * np.exp(-(k / 150) ** 2); power[0, 0] = 0
    F = np.sqrt(power) * np.fft.fft2(r.normal(size=(N, N)))
    real = lambda f: np.fft.ifft2(f).real
    z = real(F); z /= z.std()
    F /= np.fft.ifft2(F).real.std()
    dx, dy = real(1j * kx / k * F), real(1j * ky / k * F)                 # 往浪尖上挤：浪尖窄、浪谷宽才像水
    j, i = np.mgrid[0:N, 0:N].astype(float)
    push = 1.5
    pull = lambda a: map_coordinates(a, [(j - push * dy) % N, (i - push * dx) % N], order=3, mode='wrap')
    z = pull(z)
    gx, gy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / 2, (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / 2
    f = np.hypot(gx, gy).std() + np.hypot(gx, gy).mean(); gx, gy = gx / f, gy / f
    print('斜度', gx.std().round(3), gy.std().round(3), '最大', np.abs([gx, gy]).max().round(2))
    enc = lambda v, m: np.clip(v / m * .5 + .5, 0, 1)
    Image.fromarray((np.dstack([enc(gx, 3), enc(gy, 3), enc(z, 4)]) * 255 + .5).astype(np.uint8)).save(IMG / 'waves.png')
print(mode, {f.name: round(f.stat().st_size / 1024) for f in IMG.glob(f'sea-*-{mode}.webp')})
