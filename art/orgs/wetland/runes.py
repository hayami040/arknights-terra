"""芙尔妲密文的字形，每个字高 100。照《大地巡旅》5_196 的字母表描，用的两行字和活动预告_01 主视觉上的一样。
直接跑出对照图：art/r.sh art/orgs/wetland/runes.py 图.png"""
import math, re, sys, numpy as np, cv2
ADV = dict(S=40, K=69, Ó=92, G=90, R=44, I=60, N=64, V=71, A=33, T=73, L=48, E=69, D=67, U=72, M=68)
PATH = dict(S='M34 0L8 34M0 53L16 41M20 53L40 40M34 62L8 100', K='M69 0L0 50L65 100M25 50H64', Ó='O46 46 46M20 98L82 -2', G='M9 0H80G45 53 45M45 84V100', R='M0 100V2L44 31L4 55L40 74M22 82L40 92', I='M22 0V100M0 76H60', N='M32 0V100M0 20L64 64', V='M0 0V60L35 88L71 60V0M25 100H45', A='M0 0V12M0 32V100M0 32L33 57M0 67L31 83', T='M37 0V17M37 32V100M0 67L37 32L73 67', L='M0 100V2L48 33', E='M0 0H65L21 50L69 100H0M40 50H57', D='M0 0V100M67 0V100M33 8V30M0 38L67 80M0 80L67 38', U='M0 0V68L36 100L72 68V0M36 55V77', M='M0 100V8L68 50M68 100V8L0 50')
LINES = ('SKÓGRINN SVARTR', 'VILL EINN DRAUMR')
def lines(c):
    out = []; p = None
    for k, a in re.findall(r'([MLHVOG])([^MLHVOG]*)', PATH[c]):
        v = [float(x) for x in a.split()]
        if k == 'M': p = v; out.append([p]); continue
        if k in 'OG': t = np.linspace(0, 2 * math.pi, 49) if k == 'O' else np.linspace(math.radians(145), math.radians(395), 40); out.append([[v[0] + v[2] * math.cos(q), v[1] + v[2] * math.sin(q)] for q in t]); continue
        p = v if k == 'L' else [v[0], p[1]] if k == 'H' else [p[0], v[0]]; out[-1].append(p)
    return [np.array(q, np.float32) for q in out]
def column(text, x, y, size, step=1.42, gap=.55):
    """竖着排一列：[(字的次序, 折线)]，x 是中线"""
    out = []; n = 0
    for c in text:
        if c == ' ': y += size * gap; continue
        out += [(n, q * size / 100 + (x - ADV[c] * size / 200, y)) for q in lines(c)]; y += size * step; n += 1
    return out
def draw(m, strokes, k, width):
    for _, q in strokes: cv2.polylines(m, [np.round(q * k * 16).astype(np.int32)], False, 255, max(1, round(width * k)), cv2.LINE_AA, 4)
    return m
if __name__ == '__main__':
    from PIL import Image
    a = np.array(Image.open('references/near/sami/活动预告_眠于树影之中_01.jpg').convert('L')).astype(np.float32); B = np.array(Image.open('references/near/dadi-xunlv/pages/5_196.jpg').convert('L')); H = 4; rows = []
    for text, box, S in ((LINES[0], (1036, 250, 1375, 288), None), (LINES[1], (986, 287, 1336, 325), None)):
        c = a[box[1]:box[3], box[0]:box[2]]; c = cv2.resize(np.clip(c * 1.5, 0, 255), None, fx=H, fy=H, interpolation=cv2.INTER_CUBIC); rows.append(c)
        G = cv2.GaussianBlur(c, (0, 0), 2.2); top = None          # 自己的字排成同样两行：先定整行的高低大小，再逐个字左右找位置
        def put(q, y):
            m = np.zeros(c.shape, np.uint8); cur = 6; tot = []; space = True
            for t in text:
                if t == ' ': space = True; continue
                b = (-1e9,)
                for dx in range(0, 26 if not space else 40 if cur == 6 else 125):
                    g = np.zeros(c.shape, np.uint8); [cv2.polylines(g, [np.round((p * q / 100 + (cur + dx, y)) * 16).astype(np.int32)], False, 255, 7, cv2.LINE_AA, 4) for p in lines(t)]; z = float(G[g > 127].mean()) if (g > 127).any() else 0
                    if z > b[0]: b = (z, dx, g)
                m = np.maximum(m, b[2]); cur += b[1] + ADV[t] * q / 100; tot.append(b[0]); space = False
            return float(np.mean(tot)), m, q, y
        top = max((put(q, y) for q in range(104, 124, 4) for y in range(6, 34, 4)), key=lambda v: v[0]); top = max((put(q, y) for q in range(top[2] - 3, top[2] + 4, 2) for y in range(top[3] - 3, top[3] + 4, 2)), key=lambda v: v[0]); m = top[1]
        on = cv2.erode(m, np.ones((3, 3))) > 127; ink = cv2.GaussianBlur(c, (0, 0), 1.5) > 110; D = cv2.distanceTransform((~ink).astype(np.uint8), cv2.DIST_L2, 5) / H; D2 = cv2.distanceTransform((m < 127).astype(np.uint8), cv2.DIST_L2, 5) / H; print(text, '字高', top[2] / H, '个原图像素；自己的笔画离原图笔画 90%', round(float(np.percentile(D[on], 90)), 2), '，原图笔画离自己的 90%', round(float(np.percentile(D2[ink], 90)), 2), '个原图像素')
        rows.append(m.astype(np.float32)); rows.append(np.stack([c, m, m], -1))
    w = max(r.shape[1] for r in rows); O = np.vstack([np.pad(r if r.ndim == 3 else np.stack([r] * 3, -1), ((0, 8), (0, w - r.shape[1]), (0, 0))) for r in rows]); Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(sys.argv[1])
