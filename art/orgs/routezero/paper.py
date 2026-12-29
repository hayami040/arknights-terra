"""几种纸和墨：信纸纤维（能无缝平铺）、横格线、蓝墨水、牛皮纸信封、和纸胶带。颜色和高低都是算的，光在 stationery.py 里打。
用法：art/r.sh art/orgs/routezero/paper.py 出图文件夹"""
import pathlib, sys
import cv2, numpy as np
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, m: a + (b - a) * (m[..., None] if np.ndim(m) == 2 else m)


def save(name, a, depth=8):
    a = np.clip(a, 0, 1); a = a[..., [2, 1, 0, *range(3, a.shape[-1])]] if a.ndim == 3 else a
    cv2.imwrite(str(OUT / name), (a * 255 + .5).astype(np.uint8) if depth == 8 else (a * 65535 + .5).astype(np.uint16)); print(name, a.shape)


def cloud(h, w, sx, sy, seed):
    """无缝的起伏：sx、sy 是大小（像素），标准差 1"""
    n = np.random.default_rng(seed).normal(size=(h, w)); f = np.exp(-2 * np.pi ** 2 * ((np.fft.fftfreq(w)[None] * sx) ** 2 + (np.fft.fftfreq(h)[:, None] * sy) ** 2)); a = np.fft.ifft2(np.fft.fft2(n) * f).real; return ((a - a.mean()) / a.std()).astype(np.float32)


def fibres(h, w, n, length, seed, thick=(1, 2), lean=None, over=2):
    """一根根弯弯的细纤维，出边的从对面接上，所以能平铺。返回 0～1"""
    r = np.random.default_rng(seed); c = np.zeros((h * over, w * over), np.uint8)
    for _ in range(n):
        x, y, a = r.uniform(0, w), r.uniform(0, h), r.uniform(0, np.pi) if lean is None else r.normal(*lean); L = length * r.gamma(3, .33); k = r.normal(0, .6) / max(L, 1); t = np.linspace(-L / 2, L / 2, 8); P = np.stack([x + np.cos(a + k * t) * t, y + np.sin(a + k * t) * t], 1); tone, wide = int(r.uniform(70, 255)), int(r.integers(thick[0], thick[1] + 1))
        for dx in (0, -w, w):
            for dy in (0, -h, h):
                Q = P + (dx, dy)
                if Q[:, 0].max() < 0 or Q[:, 0].min() > w or Q[:, 1].max() < 0 or Q[:, 1].min() > h: continue
                cv2.polylines(c, [np.round(Q * over * 16).astype(np.int32)], False, tone, wide, cv2.LINE_AA, 4)
    return cv2.resize(c.astype(np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)


def letter(n=1024):
    """信纸：奶白，棉浆里的短纤维，一块块薄厚不匀，细细的毛面。对比很轻"""
    light, dark = fibres(n, n, 5200, 34, 1), fibres(n, n, 3000, 26, 2); body = cloud(n, n, 26, 22, 3) * .55 + cloud(n, n, 90, 80, 4) * .5; tooth = cloud(n, n, .75, .75, 5)
    v = .011 * light - .017 * dark + .0065 * body + .0085 * tooth; C = np.broadcast_to(hexc('#fcf9f2'), (n, n, 3)) * (1 + v - .004)[..., None]; C = mix(C, hexc('#f3e6cf'), np.clip(.10 * dark + .05 * step(.6, 2.2, body), 0, .2))
    fleck = fibres(n, n, 26, 14, 6, (2, 2)); C = mix(C, hexc('#b79a72'), fleck * .20); save('letter.png', C)          # 零星几根深色的


def rules(w=2048, row=72, rows=6):
    """横格：印上去的细线，墨有浓有淡，偶尔断一点"""
    h = row * rows; y = np.mgrid[0:h, 0:w][0].astype(np.float32); A = np.zeros((h, w), np.float32)
    for i in range(rows):
        s = 40 + i * 7; shift = cloud(1, w, 160, 1, s)[0] * .22; ink = np.clip(.80 + .10 * cloud(1, w, 60, 1, s + 1)[0] + .10 * cloud(1, w, 2.2, 1, s + 2)[0], .2, 1.05) * (1 - .8 * step(1.9, 2.7, cloud(1, w, 5, 1, s + 3)[0])); A = np.maximum(A, np.exp(-((y - (row * (i + 1) - 2.2 + shift[None])) / .92) ** 2) * ink[None])
    save('rules.png', np.dstack([np.broadcast_to(hexc('#7f9fc2'), (h, w, 3)), A * .86]))


def ink(n=768):
    """签字笔的蓝：吃进纸里有深有浅，纸的毛面露出一点点白"""
    v = .5 * cloud(n, n, 7, 5, 60) + .4 * cloud(n, n, 34, 26, 61); tooth = step(1.5, 3., cloud(n, n, .8, .8, 62)); C = mix(np.broadcast_to(hexc('#1d5ca6'), (n, n, 3)), hexc('#174b8c'), np.clip(.42 + v * .42, 0, 1)); C = mix(C, hexc('#2f70bb'), np.clip(-.28 + -v * .55, 0, .8)); save('ink.png', mix(C, hexc('#8fb0d6'), tooth * .34))


def kraft(name, seed, stripes=True, w=2400, h=1440, base=('#bd9868', '#dcc096')):
    """牛皮纸：横着的抄纸纹、长短纤维、小黑点；边上稀疏的深蓝、橙红短条是印上去的，墨下面还看得见纤维。一厘米 100 像素"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); light, dark = fibres(h, w, 15000, 60, seed), fibres(h, w, 12000, 52, seed + 1); laid = cloud(h, w, 60, 1.6, seed + 2); body = cloud(h, w, 60, 44, seed + 3) * .6 + cloud(h, w, 260, 200, seed + 4) * .6; tooth = cloud(h, w, .9, .9, seed + 5)
    v = .55 + .16 * light - .22 * dark + .045 * laid + .075 * body + .045 * tooth; C = mix(np.broadcast_to(hexc(base[0]), (h, w, 3)), hexc(base[1]), np.clip(v, 0, 1)); C = mix(C, hexc('#7c5a35'), fibres(h, w, 520, 13, seed + 6, (2, 3)) * .26)
    if stripes:
        band, pitch = 52, 208; ex, ey = np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y); near = np.minimum(ex, ey); along = np.where(ey < ex, x + y * .55, y - x * .55) + cloud(h, w, 60, 60, seed + 7) * 1.2; k = np.floor(along / pitch); f = (along / pitch) % 1; fray = cloud(h, w, 1.6, 1.6, seed + 8)
        on = step(-1.2, 1.2, (.20 - np.abs(f - .20)) * pitch + fray * .5) * step(-1.2, 1.2, band - near + fray * .5); colour = np.where((k % 2 == 0)[..., None], hexc('#2f4059'), hexc('#b95230')); cover = on * np.clip(.86 + .10 * light - .16 * dark - .10 * step(.8, 2.4, tooth) + .03 * body, 0, 1); C = mix(C, colour * (1 + .07 * laid[..., None]), cover)
    save(f'{name}.png', C); save(f'{name}_height.png', .5 + .10 * light - .10 * dark + .035 * laid + .05 * tooth + .05 * body, 16)


def tape(w=1024, h=104):
    """和纸胶带：半透明，长纤维，几道斜的皱；上下边因为叠了两层胶略深"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); light, dark = fibres(h, w, 460, 70, 80, (1, 2), (0, .5)), fibres(h, w, 300, 60, 81, (1, 2), (0, .6)); body = cloud(h, w, 40, 16, 82); tooth = cloud(h, w, .9, .9, 83); C = mix(np.broadcast_to(hexc('#ebce66'), (h, w, 3)), hexc('#f7e59b'), np.clip(.45 + .5 * light - .45 * dark + .10 * body + .06 * tooth, 0, 1)); crease = np.zeros((h, w), np.float32); r = np.random.default_rng(84)
    for _ in range(13): a, lean = r.uniform(0, w), r.uniform(-.5, .5); d = x - a - (y - h / 2) * lean - 2.5 * np.sin(y / 17 + a); crease += r.uniform(.25, 1) * (np.exp(-(d / 1.5) ** 2) - .9 * np.exp(-((d - 3) / 2.2) ** 2)) * np.clip(np.sin((y / h + r.uniform(0, 1)) * 3.1), 0, 1)
    edge = np.minimum(y, h - 1 - y); C = C * (1 + .085 * crease - .10 * np.exp(-(edge / 2.2) ** 2) + .05 * np.exp(-((y - 5) / 3) ** 2))[..., None]; A = np.clip(.84 + .10 * light + .02 * body - .05 * dark + .06 * np.exp(-(edge / 3) ** 2), 0, .97); save('tape.png', np.dstack([C, A]))


letter(); rules(); ink(); tape(); kraft('kraft', 21); kraft('kraft2', 121); kraft('inside', 221, False, base=('#c5a274', '#e2c9a2'))
