"""第一版的上色，现在只有里面的 noise、ramp 还在用（photo_finish.py、wood.py 等）；第一版整套在 versions/v2-质感之前/。
把 views.py 渲的数据画成一张旅途照片：天和云、远山、钢板拼缝、水锈、尘土、车辙、水面，再一笔一笔描绘，最后褪色、颗粒。
用的是近景同一支笔（art/brush.py）、同一套分块和走向（art/thick.py）。每个景照官方那张图调，见 LOOK。
用法：art/r.sh art/orgs/routezero/photo_paint.py 大铁屯 [--plain 不描绘，看颜色] [--in 数据.npz] [--out 图.jpg]"""
import pathlib, sys, time
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import brush
from thick import G, flow, lum, ramp, segments, srgb
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
mix = lambda a, b, m: a + (b - a) * (m[..., None] if np.ndim(m) == 2 else m)
BASE = dict(top='#4f8fb8', low='#bcd8e2', cloud=.45, hill='#7f91a6', hill2='#9fb0bf', gain=1.9, warm=(1.08, .97, .82), shade=(.74, .88, 1.10), plates=.0, rust=.0, dust='#cdb096', haze=1., veil=.10, soil=('#7f5f49', '#d6b896'), road=None, side=0., rock=0., asphalt=None, glow=None, grade=(1.02, 1., .96), fade=.05)
LOOK = {'大铁屯': dict(top='#6fa6c6', low='#cfe1e6', cloud=.14, gain=1.7, plates=1., rust=1., side=.42, road=(.455, .36), haze=1.9, veil=.20, dust='#d3bca4'),
        '大涌泉镇': dict(top='#5f86c4', low='#e3dbe6', cloud=.34, hill='#b7a0ae', hill2='#c9bccb', gain=1.75, warm=(1.08, .99, .86), shade=(.80, .84, 1.16), haze=.55, veil=.14, dust='#ecd6bf', soil=('#a5785e', '#ecd2b2'), rock=1., grade=(1.02, .99, .99)),
        '太阳谷': dict(top='#7fabc4', low='#e2ddcd', cloud=.5, hill='#b58a70', hill2='#c7a58c', gain=1.55, warm=(1.10, .97, .80), shade=(.66, .82, 1.16), plates=.35, rust=.45, haze=.35, veil=.16, dust='#d9b896', soil=('#8b553a', '#d9ab80')),
        '红砂镇': dict(top='#86aab6', low='#ecdcc4', cloud=.42, hill='#b08a72', hill2='#c9ab94', gain=1.7, warm=(1.10, .96, .78), shade=(.70, .84, 1.12), plates=.25, rust=.75, haze=1.25, veil=.16, dust='#dcb48e', soil=('#96583a', '#dba878')),
        '公路': dict(top='#7fa9cb', low='#dfe8ea', cloud=1., hill='#8493a3', hill2='#a7b5c0', gain=1.7, warm=(1.06, .98, .84), rust=.5, haze=.5, veil=.10, dust='#cdb79d', soil=('#8a6c50', '#cdb086'), asphalt=(.33, .30)),
        '南境': dict(top='#6d92b4', low='#e6e2da', cloud=1.05, hill='#7a8794', hill2='#a3afb9', gain=1.5, warm=(1.06, .99, .90), shade=(.78, .90, 1.10), haze=.25, veil=.22, dust='#dfe1df', glow=(.70, '#ffe2ba'))}


def noise(x, y, seed, octaves=5, gain=.55):
    """平滑的随机花纹，约 -1～1"""
    out, amp = np.zeros(np.broadcast(x, y).shape, np.float32), 1.; table = np.random.default_rng(seed).random((256, 256)).astype(np.float32) * 2 - 1
    for k in range(octaves):
        u, v = x * 2 ** k + 17.3 * k, y * 2 ** k + 9.1 * k; i, j = np.floor(u), np.floor(v); fu, fv = u - i, v - j; fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv); i, j = i.astype(int) & 255, j.astype(int) & 255; a, b = (i + 1) & 255, (j + 1) & 255
        out += amp * ((table[j, i] * (1 - fu) + table[j, a] * fu) * (1 - fv) + (table[b, i] * (1 - fu) + table[b, a] * fu) * fv); amp *= gain
    return out / 1.6


def hashed(i, j, seed):
    """每一格一个随机数，0～1"""
    return np.random.default_rng(seed).random((512, 512)).astype(np.float32)[np.floor(i).astype(int) & 511, np.floor(j).astype(int) & 511]


def main():
    name = sys.argv[1]; option = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d; q = {**BASE, **LOOK[name]}; t0 = time.time()
    data = np.load(option('--in', HERE / f'out/{name}.npz')); D = {k: data[k] for k in data.files}; raw = np.maximum(D['Combined'][..., :3], 0); alpha = np.clip(D['Combined'][..., 3], 0, 1); h, w = alpha.shape; k = w / 1600; solid = alpha > .5
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h; index = np.round(D['Object Index']).astype(int); city, land, prop, sea = index == 10, index == 1, index == 11, index == 2
    for key in ('Depth', 'Position', 'Normal'): D[key] = np.nan_to_num(np.where(solid if D[key].ndim == 2 else solid[..., None], D[key], 9e3 if key == 'Depth' else 0), posinf=9e3)
    P, N, far = D['Position'], D['Normal'], D['Depth']; X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; wall = solid & (np.abs(N[..., 2]) < .5); floor = solid & (N[..., 2] > .7)
    horizon = int(np.where(((land | sea) & (far < 8e3)).any(1))[0].min()) if (land | sea).any() else h // 2
    # 天：上深下浅，云是横着拖开的薄片；远山两层
    down = yy / max(horizon, 1); sky = mix(np.broadcast_to(hexc(q['top']), (h, w, 3)), hexc(q['low']), ramp(down, .02, 1.05)); sky = sky * (1 + .035 * noise(u * 3, v * 5, 2, 5))[..., None]
    wisp = noise(u * 3.2 + noise(u * 2, v * 3, 3) * .5, v * 10, 5, 6); big = noise(u * 1.7 + 3, v * 3.2, 8, 5); cloud = np.clip(ramp(wisp * .7 + big, .02, .95), 0, 1) * q['cloud']; sky = mix(sky, mix(np.broadcast_to(hexc('#f1efe9'), sky.shape), hexc('#aebccb'), ramp(-noise(u * 5, v * 12, 9, 5) - .1, -.2, .8) * .6), cloud)
    peak = lambda seed, base, tall, f: horizon - (base + tall * np.clip(noise(u * f + seed, 0 * u, seed, 6, .5) + .45, 0, 2)) * k
    for seed, base, tall, f, colour, haze in ((23, 16, 46, 3.3, q['hill2'], .35), (21, 4, 34, 5.2, q['hill'], .12)): body = hexc(colour) * (1 + .22 * noise(u * 34 + v * 40, v * 70, seed, 5))[..., None]; sky = mix(sky, mix(body, hexc(q['low']), haze), np.clip(yy - peak(seed, base, tall, f), 0, 1))
    # 受光偏暖，背光透天色
    B = raw * q['gain']; B = srgb(B / (1 + B * .55)).astype(np.float32); B = np.clip(B, 0, 1); light = ramp(lum(B), .10, .55); B = B * mix(np.broadcast_to(np.array(q['shade'], np.float32), B.shape), np.array(q['warm'], np.float32), light); grey = lum(B)[..., None]
    scale = 14.; turn = np.arctan2(N[..., 1], N[..., 0]); along = (-X * np.sin(turn) + Y * np.cos(turn)); level = Z; steel = city & wall
    if q['plates']:
        # 钢板：横着一条一条，每条里再切成长短不一的块；块和块深浅、锈的程度都不一样，缝是黑的
        course = scale * .028; row = level / course + 1.1 * noise(level * .8, level * 0, 10, 2); base = np.floor(row); joined = lambda n: hashed(n, n * 0 + 5, 9) > .58          # 有的两条并成一条，免得像砌砖
        j = np.where(joined(base), base - 1, base); up = np.where(joined(base + 1), 9, base + 1 - row) * course; bottom = (row - j) * course; step = scale * (.06 + .24 * hashed(j, j * 0 + 7, 11) ** 1.6); col = along / step + hashed(j, j * 0 + 3, 12) * 9; i = np.floor(col); tone, kind, gone = (hashed(i, j, n) for n in (13, 14, 15))
        edge = np.minimum(np.minimum(bottom, up), np.minimum(col - i, 1 - (col - i)) * step); pixel = np.maximum(far / 1200 / k * .5, .004); seam = 1 - ramp(edge, pixel * .4, pixel * 1.6)
        B = B * (1 + (tone - .5) * .17 * steel * q['plates'])[..., None]; B = mix(B, B * .34, seam * steel * .55 * (gone > .40)); lip = 1 - ramp(up, pixel * 1.5, pixel * 4); B = mix(B, B * 1.28 + .02, lip * steel * (gone > .55) * .4)
        grime = noise(along * .55, level * .55, 35, 6); drip = ramp(noise(along * 1.5, level * .13, 31, 5) + .35 * noise(along * 6, level * .3, 32, 4), .05, .70) * ramp(noise(along * .2, level * .35, 34, 4), -.35, .45); blotch = ramp(noise(along * .30, level * .42, 33, 6) + (kind - .5) * .9, .10, .62)
        young, old = hexc('#b05a36'), hexc('#552c26'); rust = mix(np.broadcast_to(old, B.shape), young, np.clip(.45 + grime * .75 + (tone - .5) * .5, 0, 1)) * (.30 + 1.15 * grey)
        warm = np.clip((D['Diffuse Color'][..., 0] - D['Diffuse Color'][..., 2]) * 5, .25, 1); amount = np.clip(drip * .74 + blotch * .90, 0, .95) * q['rust'] * (.42 + .58 * warm); B = mix(B, rust, amount * steel); B = B * (1 + .30 * grime * steel)[..., None]; soot = ramp(noise(along * .9, level * .10, 37, 4), .15, .8) * ramp(level, 1, 9); B = mix(B, B * np.array([.42, .48, .58]), soot * steel * .70)
        turned = ramp(X, .5, 11) * q['side']; B = B * (1 - (turned + .10) * steel)[..., None]; B = mix(B, B * np.array([.80, .93, 1.14]), turned * steel)
        B = mix(B, hexc('#dcc8ac') * (.30 + .85 * grey), (city & floor) * .55)
    B = mix(B, lum(B)[..., None] * np.array([1.03, .99, .94]), (city | prop) * .22)
    if q['rock']: strata = noise(along * .10, level * 1.5, 38, 5); streak = noise(along * .9, level * .16, 39, 5); cliff = steel * ramp(Y, 1.5, 3.5) * (D['Diffuse Color'][..., 0] > D['Diffuse Color'][..., 2] * 1.25); B = B * (1 + .34 * strata * cliff + .30 * streak * cliff)[..., None]; B = mix(B, B * np.array([.80, .74, 1.12]), cliff * ramp(streak, -.2, .6) * .7); B = mix(B, hexc('#e0ab6c') * (.35 + .9 * grey), cliff * ramp(strata + streak * .5, .35, .9) * .6); B = B * (1 + .10 * noise(along * .8, level * .8, 40, 5) * city)[..., None]
    if prop.any(): g = noise(X * 1.7 + Z, Z * 2.3 + Y, 71, 6); B = B * (1 + (.20 * g + .16 * noise(X * 6 + Z * 2, Z * 7 + Y * 3, 72, 4)) * prop)[..., None]; B = mix(B, hexc('#8a4a2c') * (.3 + 1.1 * grey), prop * wall * ramp(g, .1, .7) * .5 * q['rust'])
    # 地
    if land.any():
        g1, g2, g3 = noise(X * .28, Y * .12, 41, 6), noise(X * 1.6, Y * .5, 43, 5), noise(X * 7, Y * 2.2, 44, 4); dark, pale = (hexc(c) for c in q['soil']); soil = mix(np.broadcast_to(dark, B.shape), pale, np.clip(.56 + g1 * .42 + g2 * .30 + g3 * .22, 0, 1))
        if q['road']:
            middle, half = q['road']; drop = np.maximum(yy - horizon + 3 * k, 0) / (h - horizon); side = (u - middle - (drop * .02)) / np.maximum(drop * half * 1.35 + .012, 1e-3); inside = 1 - ramp(np.abs(side) + .10 * g2, .82, 1.12)
            track = noise(side * 7.5, Y * .035, 47, 3); fine = noise(side * 26, Y * .09, 48, 4); washboard = noise(side * 3, Y * 1.1, 49, 4); grit = noise(X * 9, Y * 3.2, 50, 3); worn = ramp(noise(side * 1.6, Y * .16, 53, 5), -.55, .55); bright = ramp((track * .9 + fine * .5) * (.35 + .8 * worn) + washboard * .42 + grit * .34 + g2 * .3, -.42, .95)
            way = mix(np.broadcast_to(hexc('#a08268'), B.shape), hexc('#eeddc8'), bright); soil = mix(soil, way, inside * .92); bank = np.exp(-((np.abs(side) - 1.06) / .09) ** 2); soil = mix(soil, dark * .8, bank * .5 * (g2 > -.3))
        if q['asphalt']:
            middle, half = q['asphalt']; drop = np.maximum(yy - horizon + 2 * k, 0) / (h - horizon); side = (u - .485 + (.485 - middle) * drop) / np.maximum(drop * half * 1.1 + .004, 1e-3); inside = 1 - ramp(np.abs(side) + .05 * g2 + .05 * g3, .96, 1.04); tar = mix(np.broadcast_to(hexc('#6f655d'), B.shape), hexc('#a5978a'), np.clip(.5 + .5 * noise(side * 5, Y * .05, 54, 4) + .22 * g3 + .2 * g2, 0, 1)); crack = (1 - ramp(np.abs(noise(side * 4 + 2, Y * .5, 55, 5)), .0, .028)) * ramp(g1, -.1, .5); tar = tar * (1 - .22 * crack)[..., None]
            for centre, wide in ((-.86, .026), (.86, .026), (.03, .022)): paint = (1 - ramp(np.abs(side - centre), wide, wide * 1.7)) * ramp(noise(side * 9, Y * .9, 56, 4), -.55, .1) * (1 if centre != .03 else (np.mod(Y, 5.) < 3)); tar = mix(tar, hexc('#ece4d6'), paint * .85)
            soil = mix(soil, tar, inside); soil = mix(soil, hexc('#d9bf98'), np.exp(-((np.abs(side) - 1.05) / .07) ** 2) * .6)
        shadow = np.clip(lum(B) / max(np.percentile(lum(B)[land], 75), 1e-3), 0, 1.08); B = np.where(land[..., None], soil * mix(np.full(B.shape, np.array([.40, .44, .54], np.float32)), np.ones(3, np.float32), ramp(shadow, .35, .95)), B)
    if sea.any():
        # 水：天倒过来，横着拉碎；岸上东西的倒影留渲染里的，也一起拉碎
        d = np.maximum(yy - horizon, 0); wave = (noise(u * 6, d / (h - horizon + 1) * 26, 81, 4) * 5 + noise(u * 22, d / (h - horizon + 1) * 70, 82, 3) * 2.4) * k * np.clip(d / (90 * k), .1, 1.6); at = lambda im: cv2.remap(im.astype(np.float32), xx + wave * 1.6, np.clip(2 * horizon - yy + wave * 1.2, 0, h - 1).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); mirror = at(sky)
        still = raw * q['gain']; still = srgb(still / (1 + still * .55)).astype(np.float32); still = cv2.remap(still, xx + wave * 1.5, np.clip(yy + wave * .4, 0, h - 1).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); empty = np.median(still[sea & (yy > h * .97)], 0) if (sea & (yy > h * .97)).any() else np.median(still[sea], 0); thing = np.clip((np.abs(still - empty).max(-1) - .06) * 5, 0, 1) * sea; deepen = np.clip(d / (h - horizon + 1), 0, 1)
        W = mix(mirror * .93, still * np.array([1., 1., 1.02]) * .92, thing); W = W * (1 - .34 * deepen ** 1.3)[..., None]; W = mix(W, hexc('#39729c') if q['rock'] else hexc('#56738c'), deepen ** 1.5 * (.34 if q['rock'] else .26)); glint = ramp(noise(u * 9, d / (h - horizon + 1) * 60, 83, 4), .42, .9); W = mix(W, hexc('#f4f1ea'), glint * (.34 - .2 * deepen)); W = mix(W, hexc('#f7efe2'), np.exp(-(d / (9 * k))) * .5); B = np.where(sea[..., None], W, B)
    # 尘土：贴地最厚，越远越厚；城和景之间隔一层空气
    dust = hexc(q['dust']); near = np.percentile(far[solid & (far < 8e3)], 4); deep = 1 - np.exp(-np.clip(far - near, 0, None) / 60); puff = np.clip(.72 + .62 * noise(u * 3.4, v * 9, 51, 6), 0, 1.3); low = np.exp(-(np.clip(level + .3, 0, None) / 2.1) ** 1.6) * ramp(far, near + 6, near + 36) * puff * q['haze']
    B = mix(B, hexc(q['low']) * .92, np.clip(deep * .30 + q['veil'], 0, .7) * (city | prop) * deep); B = mix(B, dust * 1.04, np.clip(low * .98, 0, .96) * (city | prop)); B = mix(B, dust * 1.03, land * np.clip(deep * 1.05 * puff, 0, .95))
    if q['glow']: at_x, colour = q['glow']; sun = np.exp(-(((u - at_x) / .16) ** 2 + ((yy - horizon * .93) / (h * .16)) ** 2)); sky = 1 - (1 - sky) * (1 - hexc(colour) * (sun * .8)[..., None]); B = np.where(sea[..., None], 1 - (1 - np.clip(B, 0, 1)) * (1 - hexc(colour) * (np.exp(-((u - at_x) / .05) ** 2) * np.exp(-np.maximum(yy - horizon, 0) / (h * .16)) * np.clip(.6 + .8 * noise(u * 9, v * 80, 84, 3), 0, 1.2) * .75)[..., None]), B)
    T = mix(sky, np.clip(B, 0, 1), alpha); cloudbank = np.exp(-((yy - horizon + 8 * k) / (26 * k)) ** 2) * np.clip(puff - .35, 0, 1) * q['haze'] * .75; T = mix(T, dust * 1.06, np.clip(cloudbank, 0, .85) * (far > near + 24)); T = np.clip(T + (ramp(T, .03, .95) - T) * .35, 0, 1).astype(np.float32)
    if '--plain' not in sys.argv:
        angle = np.where(city | prop, flow(D), .05 * np.sin(xx / 90 / k)).astype(np.float32); angle = np.where(steel & (noise(along * .3, level * .3, 61, 3) > .25), np.pi / 2, angle).astype(np.float32); seg = segments({**D, 'Object Index': np.where(index == 11, 11, index)}); gray = lum(T); slope = G(np.hypot(cv2.Sobel(gray, cv2.CV_32F, 1, 0), cv2.Sobel(gray, cv2.CV_32F, 0, 1)), 4 * k)
        detail = np.clip(slope / np.percentile(slope, 80), .45, 1.6).astype(np.float32); detail = np.maximum(detail, G((city | prop) * 1., 3 * k) * 1.2); C, thick = brush.paint(T, angle, seg, detail, sizes=[s * k for s in (30, 16, 9, 5.4, 3.4, 2.2)], jitter=.9); C = brush.relief(C, thick, .035, k)
        edge = np.clip(G(np.hypot(cv2.Sobel(gray, cv2.CV_32F, 1, 0), cv2.Sobel(gray, cv2.CV_32F, 0, 1)), 1.0 * k) * 1.5, 0, 1); T = mix(C, T, np.clip(.22 + edge * .62, 0, .80) * np.where(solid, 1, 2.6))          # 轮廓、板缝留硬边，面上是笔触
    # 相纸：黑抬起来一点，四角暗，一层颗粒
    f = q['fade']; T = f + T * (1 - f * 1.1); T = T * np.array(q['grade']); T = T * (1 - .16 * (((u - .5) / .62) ** 2 + ((v - .5) / .62) ** 2) ** 1.5)[..., None]; T = T + (G(np.random.default_rng(3).normal(size=(h, w)).astype(np.float32), .7 * k) * .022)[..., None]
    out = option('--out', HERE / f'out/{name}.jpg'); Image.fromarray((np.clip(T, 0, 1) * 255 + .5).astype(np.uint8)).save(out, quality=94); print('好了', out, round(time.time() - t0, 1), '秒')


if __name__ == '__main__': main()
