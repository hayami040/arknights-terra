"""卡兹戴尔城界面的材质：没有头像的人用的铁板、标题的糊图（炉口的底图由 art/orgs/furnace/pit_paint.py 出，火在 fire.js 里实时画）。都是自己渲、自己算的，不用官方图的像素。
用法：art/r.sh tools/site/orgs/furnace_textures.py [plate|title]，不写就全做。产物在 site/orgs/furnace/img/"""
import json, pathlib, subprocess, sys
import cv2, numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'site/orgs/furnace/img'; O.mkdir(parents=True, exist_ok=True); want = sys.argv[1:] or ['plate', 'title']
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
def save(name, a, q=86): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(O / f'{name}.webp', quality=q, method=6); f = O / f'{name}.webp'; print(name, a.shape[1::-1], f.stat().st_size // 1024, 'KB')
def noise(h, w, f, seed, o=5, wrap=True):
    """能无缝拼的云纹，约 0～1"""
    r = np.random.default_rng(seed); v = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for i in range(o):
        n = max(2, round(f * 2 ** i)); g = r.random((n, n)).astype(np.float32); g = np.pad(g, 2, mode='wrap'); s = h / n; q = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); k = round(2 * s); v += a * q[k:k + h, k:k + w]; t += a; a *= .52
    return v / t

if 'plate' in want:
    # 没有头像的人用的铁板。火边的：徽记镂空，板有厚度，后面透着火；外圈的：徽记是铸出来的浮雕，吃上面来的冷光；不在了的：同一块，蒙了灰
    W, H = 600, 692; E = json.load(open(R / 'art/orgs/furnace/logo/emblem.json')); K = 2; m = np.zeros((H * K, W * K), np.uint8); polys = [np.array([[float(v) for v in p.split()] for p in q.split('L')]) for q in E['d'].replace('Z', '').split('M')[1:]]
    s = H * K / 2 / 640; cx, cy = 648, 552          # 角尖离上角留一点；六边形外接半径对应原图 640 个单位
    [cv2.fillPoly(m, [np.round((np.c_[(p[:, 0] - cx) * s + W * K / 2, (p[:, 1] - cy) * s + H * K / 2]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4) for p in polys]
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); sink = 1 - ramp(yy / H, .61, .76)          # 原图下半都被字挡着：往下沉进暗里，不补画
    dig = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5); out = cv2.distanceTransform((m <= .5).astype(np.uint8), cv2.DIST_L2, 5)
    big, mid, fine = noise(768, 768, 6, 3)[:H, :W], noise(768, 768, 34, 4)[:H, :W], noise(768, 768, 150, 9, 3)[:H, :W]; hexed = np.minimum(np.minimum((W / 2 - np.abs(xx - W / 2)), (H / 2 - np.abs(yy - H / 2) - np.abs(xx - W / 2) * .577) * .866), 40)          # 离六边形的边多远
    def light(h, d, sharp=26.):
        gy, gx = np.gradient(h); n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=-1, keepdims=True); d = np.array(d, np.float32) / np.linalg.norm(d); half = d + np.array([0, 0, 1.]); half = half / np.linalg.norm(half); return np.clip(n @ d, 0, 1), np.clip(n @ half, 0, 1) ** sharp
    skin = (mid - .5) * 9 + (fine - .5) * 3.2 + (big - .5) * 14; bevel = np.minimum(hexed, 16) * .9
    for name in ('warm', 'cold', 'dead'):
        rust = ramp(big + (mid - .5) * .5, .50, .66)
        if name == 'warm':
            face = mix(np.broadcast_to(hx('#2a211b'), (H, W, 3)), hx('#4a2715'), rust); lip = np.minimum(out, 7) * .8; h = skin * .55 + bevel + lip; d0, s0 = light(h, (-.25, -.75, .75)); d1, s1 = light(h, (.0, .9, .55))
            spill = (G(m * sink, 16) * 1.3 + G(m * sink, 60) * .9); a = face * (.18 + .62 * d0)[..., None] + (s0 * .10)[..., None] * hx('#c9b49c') + (d1 * spill * .62 + s1 * spill * .9)[..., None] * hx('#ff9a3c')
            flame = np.clip(.14 + .52 * ramp(yy / H, .10, .60) + (big - .5) * 1.3 + (mid - .5) * .55 + ramp(dig, 0, 26) * .16, 0, 1); C = [(0, '#8a2c08'), (.28, '#e2701a'), (.55, '#ffab3e'), (.8, '#ffdc8c'), (1, '#fff3cc')]; fire = np.stack([np.interp(flame, [c[0] for c in C], [hx(c[1])[i] for c in C]) for i in range(3)], -1)
            up = cv2.warpAffine(m, np.float32([[1, 0, 2], [0, 1, 11]]), (W, H)); wall = np.clip(m - up, 0, 1); fire = mix(fire, hx('#5a2208') * (.8 + .6 * fine)[..., None], wall * .92); fire = fire * (.55 + .45 * ramp(dig, 0, 7))[..., None]          # 板的厚度：上沿看得见切口的断面
            a = mix(a, fire, m * sink); a = a + (np.clip(1 - np.abs(out - 1.6) / 2.2, 0, 1) * (1 - m) * sink * (.35 + .65 * ramp(np.gradient(G(m, 2))[0], -.06, .06)))[..., None] * hx('#ffb765') * .42
            a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(G(m * sink, 12) * .15 + G(m * sink, 44) * .11, 0, 1)[..., None] * hx('#ff8c30'))
        else:
            dead = name == 'dead'; face = mix(np.broadcast_to(hx('#1d2528' if not dead else '#1b1c1c'), (H, W, 3)), hx('#2c2a28' if not dead else '#242322'), rust); raised = ramp(dig, 0, 9) * 15 * sink; h = skin * (.55 if not dead else .85) + bevel + raised; d0, s0 = light(h, (-.55, -.75, .55)); d1, s1 = light(h, (.35, .85, .5))
            cast = np.clip(cv2.warpAffine(G(m * sink, 5), np.float32([[1, 0, 7], [0, 1, 12]]), (W, H)) * (1 - m), 0, 1); face = mix(face, hx('#87989e' if not dead else '#626666') * (.75 + .5 * mid)[..., None], m * sink * .88)
            a = face * (.16 + 1.02 * d0 * (1 - .7 * cast))[..., None] + (s0 * (.42 if not dead else .10) * (.4 + .6 * m))[..., None] * hx('#cfe4ec') + (d1 * .10 + s1 * .10)[..., None] * hx('#d9762e') * (1. if not dead else .3); a = a * (1.12 if not dead else .92)
        a = a * (1 - .55 * ramp(yy / H, .55, 1.))[..., None]; a = cv2.resize(np.clip(a, 0, 1).astype(np.float32), (360, 415), interpolation=cv2.INTER_AREA); save(f'plate-{name}', a, 90)

if 'title' in want:
    # 标题的糊图：svg 先用浏览器截出来（_tmp/svg.sh），再糊
    t = R / 'docs/次级势力/卡兹戴尔城/_tmp'; f = t / 'title_t.png'; subprocess.run([str(t / 'svg.sh'), str(R / 'site/orgs/furnace/title.svg'), str(f), '980,264', 'transparent'], check=True); a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) / 255; p = a.copy(); p[..., :3] *= p[..., 3:]; p = G(np.pad(p, ((0, 0), (0, 0), (0, 0))), 13); p[..., :3] /= np.maximum(p[..., 3:], 1e-3)
    Image.fromarray((np.clip(p, 0, 1) * 255).astype(np.uint8), 'RGBA').save(O / 'title-soft.webp', quality=70, method=6); print('title-soft')
