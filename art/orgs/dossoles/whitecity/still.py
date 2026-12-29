"""出静帧的底：白城和蓝楼按“谁有关系”混在一起，画落点的环、贴着城走的路线（被楼挡住的地方挡住），再把牌的位置写给 still.mjs。
用法：art/r.sh art/orgs/dossoles/whitecity/still.py <机位> <白.npz> <蓝.npz> <输出文件夹> [点谁]"""
import sys, json, cv2, pathlib, numpy as np
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE)); import comp, seats as SE
from comp import to_lin, hexa
T = SE.T; SS = 2
HOME_OF = {'迪亚兹': '社区西', '特克诺': '社区中', '雷内尔': '艺术馆', '马特奥': '艺术馆', '坎黛拉': '市长楼', '龙舌兰': '贸易部', '潘乔': '游轮', '羽毛笔': '游轮', '塔吉克': '接应船', '何塞': '老街', 'U-Official': '转播台', '跃跃': '阳伞南', '红毛': '阳伞北'}
PLACES = ['社区西', '社区中', '社区东', '艺术馆', '市长楼', '贸易部', '老街', '游轮', '接应船', '转播台', '阳伞南', '阳伞北']
WIDTH = {1: .032, 2: .0170, 3: .0170}
def fill(shape, polys, ids):
    """一段段四边形按先后盖上去，留下每个像素是第几段"""
    h, w = shape; buf = np.zeros((h, w), np.int32)
    for p, i in zip(polys, ids): cv2.fillConvexPoly(buf, np.rint(p * 16).astype(np.int32), int(i), cv2.LINE_8, 4)
    return buf
def main():
    shot, fw, fb, out = sys.argv[1:5]; who = sys.argv[5] if len(sys.argv) > 5 else ''; A, B = np.load(fw), np.load(fb); W, H = (int(v) for v in A['size']); idx = A['idx']; h, w = idx.shape; k = w / W
    seat = json.load(open(HERE / 'seats.json'))[shot]; feet, roads = seat['feet'], seat['roads'].get(who, {}); lit = set(roads) | {who} if who else set(HOME_OF)
    a, b = comp.base(A), comp.base(B); on = np.zeros(256, np.float32)
    for n in lit: on[10 + PLACES.index(HOME_OF[n])] = 1
    if not who: on[12] = 1                                                      # 社区三栋楼是一处，首屏一起蓝
    m = on[idx]; m = cv2.GaussianBlur(m, (0, 0), .6)[..., None]; img = a * (1 - m) + b * m
    if who:                                                                     # 选了人：整座城压一点，让路线和亮着的楼跳出来
        rest = 1 - .17 * (1 - m[..., 0]); img *= rest[..., None] * np.array([1, .985, .95], np.float32)
    far = np.linalg.norm(A['pos'] - A['eye'], axis=-1); big = lambda q: cv2.resize(q, (w * SS, h * SS), interpolation=cv2.INTER_NEAREST); farb = big(far); zb = big(A['pos'][..., 2]); shape = (h * SS, w * SS)
    P2 = lambda p: SE.project(np.asarray(p, float), A['proj'], w * SS, h * SS); L = A['sun']
    top, cov = np.zeros_like(img), np.zeros((h, w, 1), np.float32)          # 路线和环单独一层：地上的字夹在底和它之间
    def lay(col, alpha):
        nonlocal top, cov; al = cv2.resize(alpha.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)[..., None]; top = top * (1 - al) + col * al; cov = cov * (1 - al) + al
    def band(c, half, z=0.):
        """一条平躺的带子：每段四边形、每段离眼睛多远"""
        d = np.gradient(c, axis=0)[:, :2]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; s = np.c_[-d[:, 1], d[:, 0], np.zeros(len(c))]; q = c + [0, 0, z]; return q, s
    order = sorted(roads.items(), key=lambda t: -t[1]['strength'])
    curves = {n: SE.curve(feet[who], feet[n], r['bend'], r['lift'], 260) for n, r in order}
    # 影子：落到地面和海面上
    shade = np.zeros(shape, np.float32)
    for n, r in order:
        c = curves[n]; c = c - L * ((c[:, 2:] - T) / L[2]); c[:, 2] = T; q, s = band(c, 0); hw = WIDTH[r['strength']] / 2; e0, e1 = P2(q - s * hw), P2(q + s * hw); buf = fill(shape, [np.array([e0[i], e0[i + 1], e1[i + 1], e1[i]]) for i in range(len(c) - 1)], range(1, len(c))); shade[(buf > 0) & (zb < T + .006)] = 1
    if who:
        sh = cv2.GaussianBlur(cv2.resize(shade, (w, h), interpolation=cv2.INTER_AREA), (0, 0), 1.6 * k)[..., None]; land = (idx == 3) | (idx == 4); img *= 1 - sh * np.where(land[..., None], np.array([.45, .34, .26], np.float32), np.array([.06, .44, .72], np.float32))
    for n, r in order:
        c = curves[n]; hw = WIDTH[r['strength']] / 2; dist = np.linalg.norm(c - A['eye'], axis=1)
        for z, parts in ((-.0065, [(1., '#8d1024')]), (0., [(1., '#ffffff'), (.74, '#d9152f'), (.22, '#ff5a6c')])):          # 下面一层是带子的厚度
            q, s = band(c, hw, z)
            for f, col in parts:
                e0, e1 = P2(q - s * hw * f), P2(q + s * hw * f); buf = fill(shape, [np.array([e0[i], e0[i + 1], e1[i + 1], e1[i]]) for i in range(len(c) - 1)], range(1, len(c))); see = (buf > 0); see &= dist[np.clip(buf, 1, len(c)) - 1] < farb + .030; lay(to_lin(hexa(col)), see)
    for n, f in feet.items():                                                   # 落点：立体的白环，中间一颗
        t = np.linspace(0, 2 * np.pi, 72, endpoint=False); ring = lambda R, z: P2(np.c_[f[0] + R * np.cos(t), f[1] + R * np.sin(t), np.full(72, f[2] + z)]); s = 1.12 if n == who else 1.
        def disc(R, z, col, al=1., hole=0):
            buf = np.zeros(shape, np.uint8); cv2.fillPoly(buf, [np.rint(ring(R * s, z) * 16).astype(np.int32)] + ([np.rint(ring(hole * s, z) * 16).astype(np.int32)] if hole else []), 1, cv2.LINE_8, 4); lay(to_lin(hexa(col)), buf * al)
        live = not who or n in lit; ink = '#0b0b0b' if not who else '#d9152f' if live else '#a39c90'; dot = .0088 if not who else .0125 if live else .0088
        disc(.0275, -.002, '#4a2f00', .34); disc(.026, .001, '#cfc8b8', 1, .0185); disc(.026, .006, '#ffffff', 1, .0185); disc(dot, .006, ink)
    pathlib.Path(out).mkdir(parents=True, exist_ok=True); name = who or '首屏'; comp.show(img).save(f'{out}/底_{name}.png'); from PIL import Image; rgb = np.clip(comp.to_srgb(top / np.maximum(cov, 1e-4)), 0, 1); Image.fromarray((np.concatenate([rgb, cov], -1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{out}/路_{name}.png')
    flat = lambda P: SE.project(np.array(P, float), A['proj'], W, H).round(2).tolist()
    LABELS = json.load(open(HERE / 'labels.json'))[shot]
    json.dump(dict(who=who, size=[W, H], strength={n: r['strength'] for n, r in roads.items()}, pins={n: dict(at=flat(f), lean=seat['lean'][n], grow=seat['grow'][n], r=SE.R.get(n, 36), w=SE.WIDE(n)) for n, f in feet.items()},
                   labels=[dict(text=q['text'], w=q['w'], h=q['h'], quad=flat(SE.spread(q, A['proj'], W, H))) for q in LABELS]), open(f'{out}/摆位_{name}.json', 'w'), ensure_ascii=False)
if __name__ == '__main__': main()
