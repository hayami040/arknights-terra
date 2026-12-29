"""把 city.py 渲出来的合成一张画：地上黄颜料、海和四角露出青蓝布。以后网页里照同一套算式在显卡上做。
看镜头：art/r.sh art/orgs/dossoles/whitecity/comp.py 看 <npz…> <输出.png>"""
import sys, cv2, numpy as np
from PIL import Image
IMG = 'site/orgs/dossoles/img/'
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
to_lin = lambda a: np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92).astype(np.float32)
to_srgb = lambda a: np.where(a > .0031308, 1.055 * np.clip(a, 1e-6, None) ** (1 / 2.4) - .055, a * 12.92)
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
YELLOW = [to_lin(hexa(c)) for c in ('#fbbd08', '#ffca0a', '#ffdc1c')]          # 深、中、浅三档黄：照片子 0:33.9 的地面量的，比平面图那张偏琥珀

def paint(W, H):
    a = np.asarray(Image.open(IMG + ('paint-wide.webp' if W > H else 'paint-tall.webp')).convert('L'), np.float32) / 255; h = a.shape[0] * 2 // 3; w = a.shape[1] // 2
    fit = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC if q.shape[1] < W else cv2.INTER_AREA)
    return np.clip(fit(a[:h]), 0, 1), np.clip(fit(a[h:, w:]), 0, 1)
LEAVE = {True: (28, 836, 196, 884), False: (10, 1128, 300, 1172)}          # “回到玻利瓦尔”（竖窗还有“收起档案”）在设计稿上占的地方，横、竖
def lay(W, H):
    """布铺多大、往哪挪：挪到退回按钮底下没有印花的地方。返回放大几倍、左上角"""
    i = Image.open(IMG + 'cloth.webp').convert('RGB'); k = max(W / i.width, H / i.height) * 1.14; i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); u = W / (1440 if W > H else 820); a = np.asarray(i, np.int16); red = np.pad(np.cumsum(np.cumsum((a[..., 0] - a[..., 2] > -40).astype(np.int64), 0), 1), ((1, 0), (1, 0)))
    def ink(x, y): l, t, r, b = (round(v * u) for v in LEAVE[W > H]); l, r, t, b = l + x, r + x, t + y, b + y; return red[b, r] - red[t, r] - red[b, l] + red[t, l]
    x, y = min(((x, y) for x in range(0, i.width - W + 1, max(1, round(8 * u))) for y in range(0, i.height - H + 1, max(1, round(8 * u)))), key=lambda p: (ink(*p), abs(p[0] - (i.width - W) / 2) + abs(p[1] - (i.height - H) / 2)))          # 布挪到“回到玻利瓦尔”底下没有印花的地方
    return i, k, x, y
def cloth(W, H):
    i, _, x, y = lay(W, H); return to_lin(np.asarray(i.crop((x, y, x + W, y + H)), np.float32) / 255)
FRAME = None                                                                # 渲的是设计稿外面还多一圈的图时，写上 (哪一块, 设计稿宽, 高)
def spill(W, H):
    """多出来的那一圈，颜料和布照边上翻过去接着画"""
    f, w, h = FRAME; k = W / (f[2] - f[0]); a, b = round(w * k), round(h * k); l, t = round(-f[0] * k), round(-f[1] * k); far = lambda q: cv2.copyMakeBorder(q, t, H - b - t, l, W - a - l, cv2.BORDER_REFLECT_101); return tuple(far(q) for q in paint(a, b)), far(cloth(a, b))
def soft(a):
    """亮部收一收，白楼不糊成一片"""
    k = .82; return np.where(a > k, k + (1 - k) * (1 - np.exp(-(a - k) / (1 - k))), a)
def swell(pos):
    """海是一块布：顺着一个方向的几道长褶，按城里的位置取，躺在水面上"""
    r = np.random.default_rng(11); n = 768; f = lambda sx, sy: (lambda q: (q - q.mean()) / q.std())(cv2.GaussianBlur(np.pad(r.standard_normal((n, n)).astype(np.float32), n // 2, mode='wrap'), (0, 0), sigmaX=sx, sigmaY=sy)[n // 2:-(n // 2), n // 2:-(n // 2)])
    a, b = f(120, 13), f(60, 6); q = np.exp(-(a / .55) ** 2) * .9 - np.exp(-((a - .5) / .5) ** 2) * .8 + b * .10; c, s = np.cos(np.radians(-24)), np.sin(np.radians(-24)); x, y = pos[..., 0], pos[..., 1]; u, v = (x * c - y * s) * 330 + n / 2, (x * s + y * c) * 330 + n / 2
    return cv2.remap(q, (u % (n - 1)).astype(np.float32), (v % (n - 1)).astype(np.float32), cv2.INTER_LINEAR)[..., None]
def base(D):
    rgb = D['rgb'].astype(np.float32); idx = D['idx']; H, W = idx.shape; (cover, tone), C = (paint(W, H), cloth(W, H)) if FRAME is None else spill(W, H); t = tone[..., None]
    y = np.where(t < .5, YELLOW[0] + (YELLOW[1] - YELLOW[0]) * step(.2, .5, t), YELLOW[1] + (YELLOW[2] - YELLOW[1]) * step(.5, .8, t))
    light = rgb / .8; light = light / np.median(light[idx == 1], 0); light = np.clip(light, 0, 1.12) ** np.array([.80, 1.06, 1.25], np.float32); out = rgb.copy(); c = cover[..., None]          # 晒到的空地正好是颜料的黄；影子往橙里走，不发灰
    for i, tint in ((2, 1.), (5, 1.10), (6, 1.0), (7, .80)):
        m = idx == i; col = y * tint
        if i == 6: col = y * .22 + to_lin(hexa('#fff0b8')) * .84
        out[m] = (light * col)[m]
    m = idx == 1; out[m] = (light * (y * c + C * (1 - c)))[m]
    sea = (rgb / .8 / np.median(rgb[idx == 1] / .8, 0)) ** np.array([1.2, .95, .85], np.float32); plain = to_lin(hexa('#27cde3')); red = step(.05, .30, np.abs(C - plain).max(-1) - .10)[..., None]; fold = np.clip(C[..., 2:] / plain[2], .5, 1.1)
    C2 = plain * np.where(red > .02, 1, fold) * (1 - red) + to_lin(hexa('#12b0cb')) * red          # 海里的印花只留一层深青的影子，不和船抢
    C2 = C2 * (1 + swell(D['pos']) * np.array([.16, .070, .055], np.float32))
    m = idx == 3; out[m] = (sea * C2)[m]
    m = idx == 4; out[m] = (sea * (C2 * .55 + to_lin(hexa('#8df0f6')) * .45))[m]
    return whites(out, idx)
def whites(out, idx):
    """楼提亮一点、暖一点"""
    m = (idx == 9) | (idx == 8) | (idx >= 10); out[m] = out[m] * np.array([1.16, 1.12, 1.05], np.float32); return out
def show(lin): return Image.fromarray((np.clip(to_srgb(soft(np.clip(lin, 0, None))), 0, 1) * 255 + .5).astype(np.uint8))
if __name__ == '__main__' and sys.argv[1] == '看':
    P = [show(base(np.load(f))) for f in sys.argv[2:-1]]; w, h = P[0].size; n = 2 if len(P) > 1 else 1; g = Image.new('RGB', (w * n + 8 * (n - 1), (h + 8) * ((len(P) + n - 1) // n)))
    for i, p in enumerate(P): g.paste(p, (i % n * (w + 8), i // n * (h + 8)))
    g.save(sys.argv[-1])
