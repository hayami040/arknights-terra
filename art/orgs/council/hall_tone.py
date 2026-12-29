"""把 hall.py 分组渲的几盏灯加在一起，加上空气，调成两张：暖（首屏，照议会现场图）、冷（点了人以后，照片子 0:23.5 银灰站在花格窗前那一格）。
不做仿笔触：第一版发闷、木头像毡子，就是那一步弄的。
用法：art/r.sh art/orgs/council/hall_tone.py 横|竖 [暖 冷] [--crop 用 _crop 那份] [--web 转成网页图]      产物 out/orgs/council/hall_<横|竖>_<暖|冷>.png"""
import importlib.util, os, pathlib, sys
import cv2, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; which = sys.argv[1]; todo = [a for a in sys.argv[2:] if a in '暖冷'] or ['暖', '冷']; D = ROOT / f'out/orgs/council/hall_{which}{"_crop" + os.environ.get("HALL_TAG", "") if "--crop" in sys.argv else ""}'
spec = importlib.util.spec_from_file_location('plan', ROOT / 'docs/次级势力/三族议会/线框/src/大殿.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P); C = P.CAMS[which]
Z = np.load(D / 'geo.npz'); names = {v.split(':')[1]: int(v.split(':')[0]) for v in Z['names']}; idx = Z['index']; depth = np.minimum(Z['depth'], 14.); pos = Z['position'].astype(np.float32); k = float(Z['zoom']); x0, y0 = Z['crop'][:2]; h, w = idx.shape
load = lambda n: cv2.resize(np.load(D / f'{n}.npy').astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) if n == 'air' else np.load(D / f'{n}.npy').astype(np.float32)
L = {n: np.maximum(load(n), 0) for n in ('win', 'sky', 'sun', 'side', 'lamp', 'fill', 'gleam', 'air')}
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * k); ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
X, Y = np.meshgrid((np.arange(w) + .5) / k + x0, (np.arange(h) + .5) / k + y0); cx = C['stage'][0] / 2; px = lambda x, d: cx + C['F'] * x / d; py = lambda z, d: C['Y0'] + C['F'] * (C['eye'] - z) / d; RUG = C['rug']; f = C['F'] / 1068
is_ = lambda *n: np.isin(idx, [names[i] for i in n]); empty = idx == 0; panes = is_('g_win', 'g_lamp') | empty          # 编号图是只开后窗那一遍存的，侧窗、天窗那时藏着，在图上是 0
L['lamp'] *= (1 - .72 * G((is_('red') & (pos[..., 2] > 1.9)).astype(np.float32), 1.2))[..., None]                                                   # 灯贴着柱头，不压会红得抢眼
#        后窗             天窗              光束             侧窗             檐灯             补光           空气里的光
MIX = {'暖': dict(win=(1.00, '#fff3e8'), sky=(1.05, '#eaf0f0'), sun=(1.05, '#f8f0ea'), side=(.62, '#d6ecee'), lamp=(.80, '#ffe9cf'), fill=(.34, '#b5cdd6'), gleam=(.80, '#dcebf0'), air=(1.30, '#f3e7d8')),
       '冷': dict(win=(.62, '#b9d4ea'), sky=(.52, '#a9c6de'), sun=(.10, '#c9dff2'), side=(.85, '#b4d2e8'), lamp=(.16, '#ffd9b0'), fill=(.40, '#9dbbd4'), gleam=(.34, '#b4d2ea'), air=(.22, '#bcd6ec'))}
def grade(mode, air=True):
    T = sum(L[n] * (a * (air or n != 'air') * lin(hexc(c)) / max(lum(lin(hexc(c))), 1e-3)) for n, (a, c) in MIX[mode].items()); cold = mode == '冷'
    # 空气：越远越浓。暖的那张贴着后墙一团金雾；冷的那张薄一些、偏蓝
    far = ramp(depth, 5.2, 12.); mid = np.exp(-((X - cx) / (400 * f)) ** 2); high = np.exp(-((Y - py(1.5, 11.6)) / 165) ** 2) * (1 - .45 * is_('throne', 'cloth2', 'carvered')); fog = lin(hexc('#8fb0c8' if cold else '#cbb79f')); T = T + (far * (.035 + (.15 if cold else .27) * mid * high) * (1 - .55 * is_('throne', 'cloth2', 'carve', 'carve2', 'carvered') * (depth < 11.4)))[..., None] * fog * (.42 if cold else .62)
    # 亮窗往外晕开：近处一圈实的，远处一大片淡的
    B = T * (panes * 1.)[..., None]; B = np.minimum(B, 3.); glow = G(B, 5) * .20 + G(B, 20) * .20 + G(B, 70) * .16; T = T + glow * (.75 if cold else 1.)
    # 站人写名字的那片地压一压，字才读得清；窗和毯子不压
    floor = is_('floor') & (np.abs(pos[..., 2]) < .03); calm = G((floor * ramp(pos[..., 1], 6.6, 7.6) * (1 - ramp(pos[..., 1], 10.2, 11.1))).astype(np.float32), 3); T = T * (1 - .45 * calm)[..., None]
    # 四周沉下去
    r = np.hypot((X - cx) / (980 if which == '横' else 640), (Y - py(.35, RUG + 1)) / (720 if which == '横' else 980)); T = T * (1 - .66 * ramp(r, .42, 1.12))[..., None]
    # 显影：亮处慢慢收住，不糊成一片白；暗处压黑，中间调留住颜色
    T = T * (1.30 if cold else 1.42); y = np.maximum(lum(T), 1e-6); s = y * (1 + y / 9.) / (1 + y) ; s = s * (s + .012) / (s + .030); T = T * (s / y)[..., None]; over = np.clip((T.max(-1) - .92) / .6, 0, 1)[..., None]; T = T + (lum(T)[..., None] - T) * over * .7
    T = np.clip(T, 0, 1); T = np.where(T <= .0031308, T * 12.92, 1.055 * T ** (1 / 2.4) - .055)
    g = lum(T)[..., None]; shade = 1 - ramp(g, .0, .42); tint = np.array([.90, 1.01, 1.12] if cold else [.955, 1.005, 1.045], np.float32); T = T * (1 + (tint - 1) * shade)                      # 暗处偏冷
    if cold: T = g + (T - g) * .62
    sharp = T - G(T.astype(np.float32), .9 / k * max(k, 1)); T = T + sharp * .28; T = T + np.random.default_rng(1).normal(size=(h, w, 1)).astype(np.float32) * .0045; return np.clip(T, 0, 1)
if '--web' in sys.argv:                                        # 哪里会动：红是窗格子空着的地方（窗外落雪），绿是光柱有多亮（随云明暗，乘 2 存）
    from PIL import Image
    pane = np.clip(lum(L['win']) / 1.0, 0, 1) * ((depth > 11.6) & (pos[..., 2] > 1.1)) + np.clip(lum(L['side']) / .7, 0, 1) * empty; shaft = np.clip((lum(grade('暖')) - lum(grade('暖', False))) * 2, 0, 1); live = np.stack([np.clip(pane, 0, 1), G(shaft.astype(np.float32), 1.5), pane * 0], -1); Image.fromarray((live * 255 + .5).astype(np.uint8)).resize((w // 2, h // 2), 3).save(ROOT / f"site/orgs/council/img/hall-{ {'横': 'wide', '竖': 'tall'}[which]}-live.webp", quality=90, method=6)
for m in todo:
    T = (grade(m)[..., ::-1] * 255 + .5).astype(np.uint8); o = ROOT / f'out/orgs/council/hall_{which}_{m}{"_crop" + os.environ.get("HALL_TAG", "") if "--crop" in sys.argv else ""}.png'; cv2.imwrite(str(o), T); print(o.name, w, h)
    if '--web' in sys.argv:
        from PIL import Image
        I = Image.fromarray(T[..., ::-1]); n = {'横': 'wide', '竖': 'tall'}[which] + {'暖': '', '冷': '-cold'}[m]; O = ROOT / 'site/orgs/council/img'; I.save(O / f'hall-{n}-2x.webp', quality=88, method=6); I.resize((w // 2, h // 2), 3).save(O / f'hall-{n}-1x.webp', quality=89, method=6)
