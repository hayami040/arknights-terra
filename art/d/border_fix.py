"""照《大地巡旅》1 章 6 页改国界。读 out/terra_hex.json（不动它），写 out/terra_hex_d.json。
每处都把格子叠到印刷版和翻拍版上看过。--check：沿每条格子边找印刷的国境线，和国界逐边比，列出对不上的。用法：art/r.sh art/d/border_fix.py [--check]"""
import json, pathlib, sys, collections, numpy as np, cv2
R = pathlib.Path(__file__).resolve().parents[2]; J = json.load(open(R / 'out/terra_hex.json')); own = {(a, b): n for a, b, n in J['cells']}; p = J['p']
FIX = [('kazimierz', None, [(0,-10),(1,-10),(-1,-9),(0,-9),(1,-9),(2,-9),(-1,-8),(0,-8),(1,-8),(2,-8),(-2,-7),(-1,-7),(0,-7),(1,-7),(2,-7),(3,-7),(-1,-6),(0,-6),(1,-6)], '湖和湖东岸，书上没有底色，国境线贴着湖西岸'),
       ('kazimierz', 'ursus', [(-1,-10),(-2,-9)], '褐色底、褐色边'), (None, 'kazimierz', [(-7,-11)], '西边漏的一格'), ('siracusa', 'leithanien', [(9,-4)], '淡紫底、紫边'),
       ('higashi', None, [(24,-16),(25,-15),(25,-14)], '没有底色'), (None, 'higashi', [(26,-17),(26,-15)], '漏的两格'), (None, 'kjerag', [(-8,-4)], '印刷版被字压住，翻拍版有边线'), (None, 'yan', [(18,-5)], '百灶西边的飞地'), (None, 'rim-billiton', [(14,4)], '漏的一格'), (None, 'bolivar', [(-23,-6)], '漏的一格，近景调研的清单里没有')]
HOLE = [(632, 190), (482, 132), (719, 575), (745, 621), (328, 595)]                          # 国土中间或边上的空洞，书上有边线围着、没有底色
ang = np.deg2rad(np.arange(6) * 60 + 30)
def pos(uv): q = uv @ np.array([[p[0], p[2]], [p[1], p[3]]]).T; return q / (1 + p[6] * q[:, :1] / 1000 + p[7] * q[:, 1:] / 1000) + np.array([p[4], p[5]])
def uv(a, b): return np.array([a + (b % 2) * .5, b * 3 ** .5 / 2])
def centre(a, b): return pos(uv(a, b)[None])[0]
new = dict(own)
for was, to, L, why in FIX:
    for c in L: assert own.get(c) == was, (c, own.get(c), was); new.pop(c, None); new.update({c: to} if to else {})
for x, y in HOLE: c = min(own, key=lambda c: np.hypot(*(centre(*c) - [x, y]))); assert np.hypot(*(centre(*c) - [x, y])) < 4, (x, y, centre(*c)); print('空洞', c, own[c]); new.pop(c)
json.dump(dict(p=p, cells=[[a, b, n] for (a, b), n in new.items()]), open(R / 'out/terra_hex_d.json', 'w')); A, B = collections.Counter(own.values()), collections.Counter(new.values()); print('格数变化', {n: (A[n], B[n]) for n in A if A[n] != B[n]}, '合计', len(own), '→', len(new))
if '--check' in sys.argv:
    K = cv2.imread(str(R / 'references/near/dadi-xunlv/泰拉概略图_对齐到terra-base_3倍.jpg')); lab = cv2.GaussianBlur(cv2.cvtColor(K, cv2.COLOR_BGR2LAB).astype(np.float32), (0, 0), 1.6); wide = cv2.GaussianBlur(cv2.cvtColor(K, cv2.COLOR_BGR2LAB).astype(np.float32), (0, 0), 4)
    take = lambda im, P: cv2.remap(im, (P[:, 0] * 3).astype(np.float32)[None], (P[:, 1] * 3).astype(np.float32)[None], cv2.INTER_LINEAR)[0]
    def score(c, d):
        """这条边上有没有印着线：边上的颜色比两边格子里更深、更艳多少"""
        i = uv(*c); j = uv(*d); m = (i + j) / 2; t = np.array([-(j - i)[1], (j - i)[0]]) / 3 ** .5; s = np.linspace(-.36, .36, 13)[:, None]; best = -9
        for off in np.linspace(-.10, .10, 7): P = pos(m + t * s + (j - i) * off); e = take(lab, P); a = take(wide, pos(m + t * s + (j - i) * .3)); b = take(wide, pos(m + t * s - (j - i) * .3)); g = (a + b) / 2; best = max(best, float(np.median(np.minimum(a[:, 0], b[:, 0]) - e[:, 0]) * .5 + np.median(np.hypot(e[:, 1] - 128, e[:, 2] - 132) - np.hypot(g[:, 1] - 128, g[:, 2] - 132))))
        bad = (wide_v[int(np.clip(pos(m[None])[0][1] * 3, 0, wide_v.shape[0] - 1)), int(np.clip(pos(m[None])[0][0] * 3, 0, wide_v.shape[1] - 1))]); return best, bad
    wide_v = cv2.dilate(((wide[..., 1] > 143) & (wide[..., 2] > 142) | (wide[..., 0] < 75)).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    nb = lambda a, b: [(a + 1, b), (a + (b % 2), b + 1), (a + (b % 2) - 1, b + 1)]
    for tag, O in (('改之前', own), ('改之后', new)):
        E, I = [], []
        for c in {q for k in O for q in [k, *nb(*k), (k[0] - 1, k[1]), (k[0] + (k[1] % 2), k[1] - 1), (k[0] + (k[1] % 2) - 1, k[1] - 1)]}:
            for d in nb(*c):
                x, y = (centre(*c) + centre(*d)) / 2
                if (c in O or d in O) and 100 < x < 1140 and 100 < y < 740: s, bad = score(c, d); (E if O.get(c) != O.get(d) else I).append((s, bad, c, d, O.get(c), O.get(d), round(x), round(y)))
        e = np.array([v[0] for v in E if not v[1]]); i = np.array([v[0] for v in I if not v[1]]); th = (np.median(e) + np.median(i)) / 2; print(tag, '国境边', len(e), '中位', round(float(np.median(e)), 1), '| 国内边', len(i), '中位', round(float(np.median(i)), 1), '| 分界', round(float(th), 1), '| 国境边上没找到线', int((e < th).sum()), '国内边上却有线', int((i > th).sum()))
    print('还对不上的：'); [print('  国境无线' if v in E else '  国内有线', v[4], v[5], (v[6], v[7]), round(v[0], 1), v[2], v[3]) for v in sorted(E + I, key=lambda v: v[0]) if not v[1] and ((v in E and v[0] < th - 2) or (v in I and v[0] > th + 2))]
