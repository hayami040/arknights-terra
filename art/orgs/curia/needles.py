"""石像身上长出来的针和字母。照《众生行记》0:19.6：每根细针从石头表面垂直长出来，针尖外面一个字母，全片只用 S、A、N、K、T 五个，拼起来是 SANKTA（萨科塔）。
用法：art/r.sh art/orgs/curia/needles.py <form.npz 在哪个文件夹>    写 site/orgs/curia/needles.js

方向取浮雕那一点真实的法线，再各歪一点（片子里也是散开的，不是一排梳齿）；按 shoot.py 的机位投到画面上：正对镜头的短，侧面和轮廓上的长，所以看得出身体是圆的。
坐标是 0:19.6 那一格（1920×824）的像素。每根是 [根 x, 根 y, 尖 x, 尖 y, 字母, 字号, 几成亮]。"""
import sys, json, pathlib
import numpy as np
from scipy.ndimage import gaussian_filter as blur

D = pathlib.Path(sys.argv[1]); ROOT = pathlib.Path(__file__).resolve().parents[3]
F = np.load(D / 'form.npz'); z, r, X0, Y0 = F['z'], float(F['r']), float(F['x0']), float(F['y0'])
ok = z > -500; soft = np.where(ok, z, 0); w = blur(ok.astype(np.float32), 2.2 * r) + 1e-6; soft = blur(soft, 2.2 * r) / w          # 细褶不管，只看大形的朝向
gy, gx = np.gradient(soft, 1 / r)
n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=-1, keepdims=True)                                       # 画面坐标：x 右、y 下、z 朝镜头
rng = np.random.default_rng(19)
EYE = np.array([960., 819., 4500.])                                          # 镜头：.55 米高、9 米外，换成画面像素


def shown(p):
    """三维的点投到画面上"""
    k = EYE[2] / (EYE[2] - p[2])
    return EYE[:2] + (p[:2] - EYE[:2]) * k


# 不长针的地方：脸和领口，亮的胸口，铳和手，底下两个人的头像和名字，光环上的编号（都是画面坐标；座位见 layout.js）
KEEP = [(926, 176, 994, 268), (872, 266, 1050, 384), (730, 384, 1222, 446), (822, 572, 922, 764), (990, 572, 1108, 764), (964, 110, 992, 138)]
# 字母不落在亮的羽板上（白上加白看不见），也不压着引线
WING = [[(666, 296), (688, 282), (792, 283), (712, 301)], [(603, 366), (636, 333), (834, 294), (662, 368)], [(711, 386), (737, 352), (790, 334), (745, 379)], [(717, 480), (737, 412), (836, 333), (750, 467)], [(765, 614), (759, 530), (803, 440), (805, 574)]]
WING = [np.array(w, float) for w in WING] + [np.array([(1920 - x, y) for x, y in w[::-1]], float) for w in WING]
seat = lambda x, y: (960 + (x - 720) / 1.02, 142 + (y - 190) / 1.02)         # layout.js 里的座位换成画面坐标
LEAD = [((850, 409), seat(632, 712)), ((1070, 407), seat(808, 712)), ((960, 134), seat(720, 82))] + [(w.mean(0), q) for w, q in ((WING[4], seat(402, 710)), (WING[9], seat(1038, 710)), (WING[3], seat(258, 560)), (WING[8], seat(1182, 560)))]


def on_wing(q, pad):
    for w in WING:
        e = np.roll(w, -1, 0) - w; k = e[:, 0] * (q[1] - w[:, 1]) - e[:, 1] * (q[0] - w[:, 0]); k = k / np.hypot(*e.T)
        if (k > -pad).all() or (k < pad).all(): return True
    return False


def near_lead(q, pad):
    for a, b in LEAD:
        a, b = np.array(a, float), np.array(b, float); t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        if np.hypot(*(q - a - t * (b - a))) < pad: return True
    return False


free = lambda x, y, p=0: all(not (a - p < x < c + p and b - p < y < d + p) for a, b, c, d in KEEP)
LETTERS = list('SANKTA')
taken, out, bag = [], [], []


def grow(x, y, long, size, light, apart):
    j, i = int((y - Y0) * r), int((x - X0) * r)
    if not (0 <= j < z.shape[0] and 0 <= i < z.shape[1]) or not ok[j, i] or not free(x, y): return False
    p = np.array([x, y, z[j, i]]); e = n[j, i] + rng.normal(0, .34, 3) * [.7, 1, .7]; e = e / np.linalg.norm(e); a, b = shown(p), shown(p + e * long)
    side = np.hypot(*(b - a))
    if side < 7: return False                                                # 正对镜头的看着只是一个点，不要
    tip = b + (b - a) / side * (size * .62 + 2)                              # 字母在针尖外面一点
    if any(not free(*(a + (tip - a) * t), 4) for t in np.linspace(0, 1, 12)): return False
    if on_wing(tip, size * .6) or near_lead(tip, size * .75) or not free(*tip, 6) or any(np.hypot(*(tip - q)) < apart for q, _ in taken) or any(np.hypot(*(a - q)) < apart * .6 for _, q in taken): return False
    global bag
    if not bag: bag = list(rng.permutation(LETTERS))
    taken.append((tip, a)); out.append([*(round(float(v), 1) for v in (*a, *b, *tip)), str(bag.pop()), size, light])
    return True


def scatter(box, count, long, sizes, light, apart, edge=None):
    got = 0
    for _ in range(count * 60):
        if got >= count: break
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        j, i = int((y - Y0) * r), int((x - X0) * r)
        if edge is not None and (not (0 <= j < z.shape[0] and 0 <= i < z.shape[1]) or n[j, i, 2] > edge): continue
        got += grow(x, y, rng.uniform(*long), float(rng.choice(sizes)), round(float(rng.uniform(*light)), 2), apart)
    return got


print('头发', scatter((914, 160, 1006, 262), 22, (26, 62), (12, 13, 15), (.55, .95), 15, .80),
      '肩', scatter((806, 270, 1118, 384), 15, (22, 48), (12, 13), (.5, .85), 20, .66),
      '袍子两边', scatter((796, 440, 1150, 742), 44, (24, 66), (12, 13, 15), (.45, .95), 19, .72),
      '袍子上', scatter((806, 440, 1140, 735), 44, (26, 60), (12, 13), (.30, .62), 21))
# 铳底下那句问句占的一块（curia.js 的 ASK）：长完再拿掉压着它的，别的针位置都不变
ASK = (858, 442, 1062, 472)
hits = lambda q: any(ASK[0] - 7 < x < ASK[2] + 7 and ASK[1] - 5 < y < ASK[3] + 5 for t in np.linspace(0, 1, 24) for x, y in [(q[0] + (q[4] - q[0]) * t, q[1] + (q[5] - q[1]) * t)])
out = [q for q in out if not hits(q)]
# 换手以后（2026-12-29）铳上两根引线的起点往外挪了 8 个像素。上面的 LEAD 不跟着改：一改随机数全变，定稿的针会重排一遍。这里只拿掉字母压到新引线的
GUN = [(np.array(a, float), np.array(b, float)) for a, b in (((842, 409), seat(632, 712)), ((1078, 407), seat(808, 712)))]
off = lambda q, a, b: np.hypot(*(q - a - np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1) * (b - a)))
out = [q for q in out if all(off(np.array(q[4:6]), a, b) > q[7] * .6 for a, b in GUN)]
(ROOT / 'site/orgs/curia/needles.js').write_text('// 石像身上长出来的针和字母，art/orgs/curia/needles.py 出的，不手改。每根 [根 x, 根 y, 尖 x, 尖 y, 字 x, 字 y, 字母, 字号, 几成亮]，坐标是《众生行记》0:19.6 那一格（1920×824）\nexport const NEEDLES = ' + json.dumps(sorted(out, key=lambda q: -q[1]), separators=(',', ':')) + '\n')
print(len(out), '根', {c: sum(q[6] == c for q in out) for c in 'SANKT'})
