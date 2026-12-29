"""把一组组灯合成一张：各乘多亮、铳以下怎么沉进黑里、最后过一条明暗曲线。pack.py 和试看共用。"""
import numpy as np
import cv2

GAIN = {'key': .80, 'fill': .40, 'hem': 1.0, 'rim': .40, 'face': 1.0}
# 铳以下主光和补光收到多少（画面 y → 倍数）；衣边的光单独一条
FALL = [(396, 1), (408, .72), (430, .36), (470, .11), (520, .06), (600, .035), (700, .02), (824, .012)]
# 正面的补光在铳底下收得更快：手和腰在铳的影子里，暗是因为没有光
LOW = [(396, 1), (404, .28), (414, .10), (440, .07), (500, .06), (600, .03), (824, .01)]
HEM = [(404, 0), (440, .5), (480, 1), (580, 1), (620, .55), (655, .10), (824, .03)]
RIM = [(396, 1), (410, .6), (440, .5), (500, .6), (600, .22), (690, .07), (824, .05)]
# 按部位再调（form.py 里的层号 → 每组灯乘多少）。脸有自己的一盏斜上方的软光：眼窝沉在眉骨的影子里，鼻梁和额头接光；补光从下往上照，多了眼窝就平了
PARTS = {10: {'key': .05, 'fill': .30, 'rim': .10, 'face': .52}, 6: {'key': .10, 'fill': .9, 'rim': .2, 'face': .20}}
# 手单独一层、单独一组比例，不跟着画面高度变（FALL 正好从手中间切过去）：几乎不吃头顶光，靠补光和侧光塑形，掌心自然沉下去
HANDS = {'key': .02, 'fill': .17, 'hem': .95, 'rim': .34}
# 头发：发顶接着头顶那束光，两侧往下收到多少（画面 y → 主光倍数）
HAIR = [(176, 1), (196, .62), (250, .50), (290, .62)]
# 旧痕：凹进去的地方积了灰。(看多宽的凹, 多深算满, 最多压暗几成)
DUST = ((1.3, .7, .22), (4.5, 3.2, .26))
TINT = np.array([1.0, .985, .95])


def read(path):
    """16 位 PNG → 线性光、透明度"""
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
    a = im[..., 3:]
    c = im[..., 2::-1]
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), a


def curve(x):
    """暗处压实、亮处慢慢收，不顶到纯白"""
    x = np.maximum(x, 0)
    y = x * (2.6 * x + .10) / (x * (2.2 * x + 1.05) + .16)
    y = np.clip(y, 0, 1)
    return np.where(y <= .0031308, y * 12.92, 1.055 * y ** (1 / 2.4) - .055)


def dust(folder):
    """浮雕上每一格积了多少灰，0 到 1"""
    F = np.load(f'{folder}/form.npz'); z, r = F['z'], float(F['r'])
    ok = (z > -500).astype(np.float32); z = np.where(ok > 0, z, 0); out = np.zeros_like(z)
    for s, full, most in DUST:
        near = cv2.GaussianBlur(z, (0, 0), s * r) / np.maximum(cv2.GaussianBlur(ok, (0, 0), s * r), 1e-3)
        out = 1 - (1 - out) * (1 - most * np.clip((near - z) / full, 0, 1))
    return out * ok


def body(folder, prefix):
    F = np.load(f'{folder}/form_part.npz'); grime = dust(folder)
    k = None
    for g, w in GAIN.items():
        c, a = read(f'{folder}/{prefix}{g}.png')
        h, n = c.shape[:2]
        x, y = (np.arange(n) + .5) / n * 1920, (np.arange(h) + .5) / n * 1920
        f = np.interp(y, *np.array({'fill': LOW, 'hem': HEM, 'rim': RIM}.get(g, FALL), float).T)[:, None] * np.ones((1, n))
        if g == 'face': f = f * 0
        if g != 'hem':
            z = n / 1920 / float(F['r'])
            place = np.float32([[z, 0, float(F['x0']) * n / 1920], [0, z, float(F['y0']) * n / 1920]])
            f = f * (1 - cv2.warpAffine(grime, place, (n, h), flags=cv2.INTER_LINEAR))
            if g == 'key':
                m = cv2.GaussianBlur(cv2.warpAffine((F['part'] == 11).astype(np.float32), place, (n, h), flags=cv2.INTER_LINEAR), (0, 0), .5 * n / 1920)
                f = f * (1 + m * (np.interp(y, *np.array(HAIR, float).T)[:, None] - 1))
            for no, v in PARTS.items():
                m = cv2.warpAffine((F['part'] == no).astype(np.float32), place, (n, h), flags=cv2.INTER_LINEAR)
                m = cv2.GaussianBlur(m, (0, 0), .5 * n / 1920)
                f = f + m * v[g] * (1 - cv2.warpAffine(grime, place, (n, h), flags=cv2.INTER_LINEAR)) if g == 'face' else f * (1 + m * (v[g] - 1))
        c = c.mean(-1, keepdims=True) * w * f[..., None]
        k = c if k is None else k + c
    done = lambda x: np.clip(curve(x) * TINT, 0, 1).astype(np.float32)
    L = {g: read(f'{folder}/{prefix}{g}_h.png') for g in HANDS}; m = L['fill'][1]
    return done(k) * (1 - m) + done(sum(L[g][0].mean(-1, keepdims=True) * w for g, w in HANDS.items())) * m, np.maximum(a, m)[..., 0]


def panel(path, gain=1.0):
    c, a = read(path)
    return np.clip(curve(c.mean(-1, keepdims=True) * gain) * TINT, 0, 1).astype(np.float32), a[..., 0]


if __name__ == '__main__':                                                   # 试看：art/r.sh art/orgs/curia/grade.py <文件夹> <存成.jpg> [官方那一格.png]
    import sys
    from PIL import Image
    d, out = sys.argv[1:3]
    B, a = body(d, 'd_'); P, p = panel(f'{d}/d_back.png', .62)
    im = np.full(B.shape, [7 / 255, 8 / 255, 10 / 255], np.float32)
    im = im * (1 - p[..., None]) + P * p[..., None]; im = im * (1 - a[..., None]) + B * a[..., None]
    s = im.shape[1] / 1920
    im = (im * 255 + .5).astype(np.uint8)
    crop = lambda q, k, b: q[int(b[1] * k):int(b[3] * k), int(b[0] * k):int(b[2] * k)]
    for name, b, z in (('', (590, 100, 1330, 824), 1000), ('_头', (870, 120, 1050, 330), 1100), ('_胸', (790, 260, 1130, 450), 1500), ('_手', (850, 385, 1080, 460), 1500), ('_腰', (780, 390, 1150, 660), 1200)):
        c = Image.fromarray(crop(im, s, b)); w = z; c = c.resize((w, round(w * c.height / c.width)), Image.LANCZOS)
        if len(sys.argv) > 3:
            o = np.asarray(Image.open(sys.argv[3]).convert('RGB')); o = o[(o.shape[0] - 824) // 2:][:824]
            q = Image.fromarray(crop(o, 1, b)).resize(c.size, Image.LANCZOS)
            n = Image.new('RGB', (c.width * 2 + 8, c.height), '#444'); n.paste(q, (0, 0)); n.paste(c, (c.width + 8, 0)); c = n
        c.save(out.replace('.jpg', name + '.jpg'), quality=92)
