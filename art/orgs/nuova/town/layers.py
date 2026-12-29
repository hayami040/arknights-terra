"""把 web.sh 渲出来的一套图变成网页用的层：art/r.sh art/orgs/nuova/town/layers.py 输出文件夹 [wide|tall]
输出文件夹是 site/orgs/nuova（或试验用的副本）。写 img/ 里的图和 town.js（牌子、机构名、每块灯在图的哪里）。
笔触和调色照 look.py，一个数都没改，只是按“定稿那一框”算，多渲的一圈边不影响里面。
灯和牌子存成透明图，普通地盖上去：每个像素取“最不透明度最低、盖上去正好等于亮灯那张”的颜色，所以几家的灯叠在一起也近似于把光加起来。"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[4]; W = ROOT / 'out/orgs/nuova/town/web'; OUT = pathlib.Path(sys.argv[1]).resolve(); IMG = OUT / 'img'; IMG.mkdir(parents=True, exist_ok=True); ONLY = sys.argv[2:] or ['wide', 'tall']
KEYS = 'court city venice wine estate band tailor truck'.split(); F = np.float32
lum = lambda q: q @ np.array([.2126, .7152, .0722], F); hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], F) / 255
def read(f): a = cv2.imread(str(W / f), cv2.IMREAD_UNCHANGED); assert a is not None, f; return a[..., [2, 1, 0, 3] if a.shape[2] == 4 else [2, 1, 0]].astype(F) / 65535
def kuwahara(q, r, turn):
    g = lum(q); best = val = None; Y, X = np.mgrid[-r:r + 1, -r:r + 1].astype(F); d = np.hypot(X, Y); t = np.arctan2(Y, X)
    for i in range(8):
        c = i * np.pi / 4 + turn; m = ((d <= r + .3) & (np.abs(np.angle(np.exp(1j * (t - c)))) <= np.pi / 5.2)).astype(F); m[r, r] = 1; m /= m.sum(); R = dict(borderType=cv2.BORDER_REFLECT); e = cv2.filter2D(q, -1, m, **R); v = cv2.filter2D(g * g, -1, m, **R) - cv2.filter2D(g, -1, m, **R) ** 2
        if best is None: best, val = e, v
        else: p = v < val; best = np.where(p[..., None], e, best); val = np.minimum(v, val)
    return best
def look(a, night, full, at=(0, 0), k=2.0, over=1.1111111):
    """a 是整张里从 at 开始的一块；full 是整张多大（高、宽）"""
    G = lambda q, s: cv2.GaussianBlur(q, (0, 0), s * k); h, w = a.shape[:2]; H, L = full; g = lum(a); edge = np.clip(np.hypot(cv2.Sobel(G(g, .5), -1, 1, 0), cv2.Sobel(G(g, .5), -1, 0, 1)) * 2.6 - .10, 0, 1); edge = np.clip(G(edge, .7) * 1.5, 0, 1)
    b = kuwahara(a, max(2, round(1.5 * k)), .3); f = (.80 * (1 - edge) + .16)[..., None]; b = a * (1 - f) + b * f; b += (b - G(b, 1.0)) * .30
    grain = cv2.resize(np.random.default_rng(3).normal(0, 1, (H // 3, L // 3)).astype(F), (L, H), interpolation=cv2.INTER_CUBIC)[at[1]:at[1] + h, at[0]:at[0] + w]; b *= (1 + .010 * grain)[..., None]; g = lum(np.clip(b, 0, 1))[..., None]
    if not night:
        lo = np.clip(1 - g / .34, 0, 1); hi = np.clip((g - .45) / .4, 0, 1); b = b * (1 - .10 * lo) + hx('#1b2a3c') * (.085 * lo); b = b * (1 + hi * (hx('#fff1da') - .93) * .55); m = lum(b)[..., None]; b = m + (b - m) * 1.10
        y, x = np.mgrid[at[1]:at[1] + h, at[0]:at[0] + w].astype(F); x, y = (x / L - .5) * over + .5, (y / H - .5) * over + .5; v = np.clip(np.hypot((x - .46) / .72, (y - .42) / .74) - .52, 0, 1)[..., None]; b *= 1 - .24 * v
    else:
        glow = np.clip(b - .55, 0, 1); b = 1 - (1 - np.clip(b, 0, 1)) * (1 - np.clip(G(glow, 5) * .45 + G(glow, 22) * .34, 0, 1)); g = lum(b)[..., None]; lo = np.clip(1 - g / .22, 0, 1); b = b + hx('#0d1a33') * (.16 * lo); m = lum(b)[..., None]; b = m + (b - m) * 1.06
    return np.clip(b, 0, 1)
def cover(under, want, keep=1.0, calm=0):
    """盖上去正好变成 want 的那张透明图：颜色、不透明度。keep 是哪里要盖；calm 把不透明度抹平这么多像素（只往大了抹，颜色跟着改，盖上去还是对的；抹平了图小好几倍）"""
    d = (want - under) * (keep[..., None] if isinstance(keep, np.ndarray) else keep); d = np.maximum(d, 0) if calm else d; need = np.where(d > 0, d / np.maximum(1 - under, 1e-3), -d / np.maximum(under, 1e-3)).max(-1); al = np.clip(need, 0, 1)
    if calm: al = np.clip(np.maximum(cv2.GaussianBlur(cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * calm + 1,) * 2)), (0, 0), calm * .6), 0), 0, 1); al = np.round(al * 85) / 85
    c = under + d / np.maximum(al, 1e-3)[..., None]
    soft = cv2.GaussianBlur(c * al[..., None], (0, 0), 6) / np.maximum(cv2.GaussianBlur(al, (0, 0), 6), 1e-3)[..., None]; t = np.clip(al / .06, 0, 1)[..., None]; return np.clip(c * t + soft * (1 - t), 0, 1), al                 # 几乎透明的地方颜色抹平，图才小
def save(name, a, al=None, q=82):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); im = Image.fromarray(a if al is None else np.dstack([a, (np.clip(al, 0, 1) * 255 + .5).astype(np.uint8)])); im.save(IMG / f'{name}.webp', quality=q, method=6, alpha_quality=92); print(f'{name:<18} {im.size[0]}×{im.size[1]}  {(IMG / f"{name}.webp").stat().st_size // 1024} KB', flush=True)
s3 = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
PLACES = json.loads((W / 'places.json').read_text()) if (W / 'places.json').exists() else {}
BOX = json.loads((W / 'boxes.json').read_text())
for mode in ONLY:
    p, over = mode[0], 1.1111111 if mode == 'wide' else 1.08; day, night = [look(read(f'{p}_{t}.png'), t == 'night', read(f'{p}_{t}.png').shape[:2], over=over) for t in ('day', 'night')]; H, L = day.shape[:2]
    save(f'night-{mode}', night, q=88); at = json.loads((W / f'{p}_day_at.json').read_text()); lights = {}
    raw = read(f'{p}_night.png')
    for k in KEYS:
        x0, y0, x1, y1 = BOX[p + k]; piece = read(f'{p}_lit_{k}.png'); h, w = piece.shape[:2]; px, py = min(((float(np.median(np.abs(raw[v:v + h, u:u + w] - piece))), u, v) for u in range(round(x0 * L) - 2, round(x0 * L) + 3) for v in range(round(y0 * H) - 2, round(y0 * H) + 3) if u >= 0 and v >= 0 and u + w <= L and v + h <= H))[1:];                # 裁图的头一个像素落在哪，四舍五入靠不住，对一下
        lit = raw.copy(); lit[py:py + h, px:px + w] = piece; m = 120; a0, b0, a1, b1 = max(0, px - m), max(0, py - m), min(L, px + w + m), min(H, py + h + m)
        want = look(lit[b0:b1, a0:a1], True, (H, L), (a0, b0), over=over); under = night[b0:b1, a0:a1]; d = np.abs(want - under).max(-1); keep = s3(.006, .022, cv2.GaussianBlur(d, (0, 0), 7)); rim = np.zeros(d.shape, F); rim[24:-24, 24:-24] = 1; keep *= s3(0, 1, cv2.GaussianBlur(rim, (0, 0), 14) * 1.6 - .3) if False else 1
        n, lab, st, _ = cv2.connectedComponentsWithStats((keep > .02).astype(np.uint8)); big = np.isin(lab, [i for i in range(1, n) if d[lab == i].sum() > .03 * d.sum()]); keep = keep * cv2.GaussianBlur(big.astype(F), (0, 0), 4); c, al = cover(under, want, keep, 7)
        ys, xs = np.where(al > .012); q0, r0, q1, r1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; save(f'lit-{mode}-{k}', c[r0:r1, q0:q1], al[r0:r1, q0:q1], 80); lights[k] = [round(float(v), 5) for v in ((a0 + q0) / L, (b0 + r0) / H, (q1 - q0) / L, (r1 - r0) / H)]
        np.save(W / f'{p}_{k}_layer.npy', np.dstack([c, al])[r0:r1, q0:q1].astype(np.float16)); (W / f'{p}_{k}_layer.txt').write_text(f'{a0 + q0} {b0 + r0}')
    # 牌子：一格一块，白天、夜里各一张大图。格子大小一样，底边落在牌子脚下
    mask = read(f'{p}_mask.png')[..., 3]; people = [n for n, v in at.items() if v[2]]; R = np.mean([at[n][2] for n in people]) * L; cw, ch = round(R * 2.9), round(R * 3.3); cols = 5; rows = -(-len(people) // cols); own = np.stack([np.hypot(np.arange(L)[None] - at[n][0] * L, (np.arange(H)[:, None] - at[n][1] * H - R * .3) / 1.15) for n in people]).argmin(0).astype(np.uint8); seats = {}
    for t, base in (('day', day), ('night', night)):
        want = look(read(f'{p}_{t}_signs.png'), t == 'night', (H, L), over=over)
        if t == 'day':                                                          # 太阳把牌子的影子投得很远，格子外面的那截直接画进底图
            inside = np.zeros((H, L), F)
            for i, n in enumerate(people): x, y = round(at[n][0] * L - cw / 2), round(at[n][1] * H - R * 1.45); u, v = np.arange(L)[None] - x, np.arange(H)[:, None] - y; inside = np.maximum(inside, np.clip(np.minimum(np.minimum(u, cw - 1 - u), np.minimum(v, ch - 1 - v)) / 14, 0, 1) * (own == i))
            day = base = day + (want - day) * ((1 - inside) * s3(.02, .06, cv2.GaussianBlur(np.abs(want - day).max(-1), (0, 0), 2)))[..., None]
            if mode == 'wide':                                                          # 白天这张同时是推进的最后一档，三种宽度
                for w in (1600, 2400, 3200): save(f'push-3-{w}', day if w == L else cv2.resize(day, (w, w * 5 // 8), interpolation=cv2.INTER_AREA), q=88)
            else: save('day-tall', day, q=88)
        d = np.abs(want - base).max(-1); keep = s3(.015, .05, cv2.GaussianBlur(d, (0, 0), 3)); c, al = cover(base, want, keep); solid = np.clip(mask * 1.02, 0, 1); al2 = np.maximum(al, solid); c = np.where((al2 > al)[..., None], (want - base * (1 - al2[..., None])) / np.maximum(al2, 1e-3)[..., None], c); sheet, sa = np.zeros((rows * ch, cols * cw, 3), F), np.zeros((rows * ch, cols * cw), F)
        for i, n in enumerate(people):
            x, y = round(at[n][0] * L - cw / 2), round(at[n][1] * H - R * 1.45); X, Y = i % cols * cw, i // cols * ch; ax, ay = max(0, -x), max(0, -y); part = np.s_[y + ay:min(H, y + ch), x + ax:min(L, x + cw)]; q, a = c[part], al2[part] * (own[part] == i); hh, ww = a.shape; fx = np.minimum(np.arange(ww)[None] + ax, cw - 1 - np.arange(ww)[None] - ax) / 14; fy = np.minimum(np.arange(hh)[:, None] + ay, ch - 1 - np.arange(hh)[:, None] - ay) / 14; edge = np.clip(np.minimum(fx, fy), 0, 1)
            sheet[Y + ay:Y + ay + hh, X + ax:X + ax + ww] = np.clip(q, 0, 1); sa[Y + ay:Y + ay + hh, X + ax:X + ax + ww] = a * edge; seats[n] = [round(at[n][0], 5), round(at[n][1], 5), round(at[n][2], 5)]
        save(f'signs-{mode}-{t}', sheet, sa, 84)
    names = {n: [round(v[0], 5), round(v[1], 5)] for n, v in at.items() if not v[2]}
    PLACES[mode] = {'size': [L, H], 'over': over, 'seats': seats, 'names': names, 'lights': lights, 'signs': {'order': people, 'columns': cols, 'cell': [cw, ch], 'top': round(R * 1.45)}}
    cv2.imwrite(str(W / f'{p}_look_day.png'), (day[..., ::-1] * 255 + .5).astype(np.uint8)); cv2.imwrite(str(W / f'{p}_look_night.png'), (night[..., ::-1] * 255 + .5).astype(np.uint8))
(W / 'places.json').write_text(json.dumps(PLACES, ensure_ascii=False))
(OUT / 'town.js').write_text('// 渲染写出来的位置，art/orgs/nuova/town/layers.py 写的，别手改。都按整张图的几成算：\n// seats 牌子正中和六边形半径（半径按图宽算）；names 机构名落在哪块平地上；lights 每家的灯是图上哪一块 [左, 上, 宽, 高]；signs 牌子大图怎么切；over 四周比定稿那一框多渲了多少\nexport const TOWN = ' + json.dumps(PLACES, ensure_ascii=False, indent=1) + '\n')
