"""把 city.py 渲出来的分层压成网页用的图，再把镜头、落点、路线、地上的字、小船写进 site/orgs/dossoles/scene.js。网页里 town.js 照 comp.py、still.py 的算式在显卡上叠。
用法（在项目文件夹里）：art/r.sh art/orgs/dossoles/whitecity/pack.py [wide] [tall]        不写就是两种都出
要先有 out/orgs/dossoles/whitecity/{wide,tall}_web_{白,蓝,空}.npz（city.py 出）和 seats.json（seats.py 出）。每种窗口出五张：
  <窗口>-white   城的颜色，楼全白；透明度是“这里是不是城”，外面的地另算
  <窗口>-blue    有人的楼变蓝以后的颜色，只有那几处是真的，别处是一块平色
  <窗口>-bare    没有楼的空地，半幅大
  <窗口>-map     不压的说明图：红 是什么（见 KIND），绿 多高，蓝 第几栋（开场一栋栋长）
  <窗口>-light   城外面的地有多亮，半幅大：上半张有城的影子，下半张没有"""
import sys, json, math, pathlib, cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(HERE)); import comp, seats as SE, still as ST
OUT = ROOT / 'site/orgs/dossoles/img'; SRC = ROOT / 'out/orgs/dossoles/whitecity'; T = SE.T
TOP = .72                                                                   # 说明图里绿色满格是多高
MOST = 1.4                                                                  # 颜色先除以它再存，白楼最亮处超过 1
KIND = dict(外地=0, 地=1, 海=2, 浅海=3, 楼=4)                                # 10 到 21 是有人的十二处
def fill(a, good, reach=9):
    """把 good 以外的地方用旁边的颜色填上，边上就不串进别的颜色"""
    w = good.astype(np.float32); out = a.astype(np.float32).copy(); have = good.copy()
    for r in (2, 4, reach, 40, 160):
        k = (r * 2 + 1, r * 2 + 1); den = cv2.blur(have.astype(np.float32), k); num = cv2.blur(out * have[..., None], k); new = ~have & (den > 1e-4); out[new] = (num / np.maximum(den, 1e-6)[..., None])[new]; have = have | new
    out[~have] = a[good].mean(0); return out
def store(lin): return np.clip(comp.to_srgb(np.clip(lin / MOST, 0, 1)), 0, 1)
def save(name, a, q=90, lossless=False):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8) if a.dtype != np.uint8 else a); f = OUT / f'{name}.webp'; im.save(f, lossless=lossless, exact=True, quality=100 if lossless else q, method=6, **({} if lossless else dict(use_sharp_yuv=True, alpha_quality=100))); print(' ', f.name, im.size, im.mode, f.stat().st_size // 1024, 'KB')
def light(D):
    rgb = D['rgb'].astype(np.float32); out = D['idx'] == 1; l = rgb / .8; l = l / np.median(l[out], 0); return np.clip(l, 0, 1.12) ** np.array([.80, 1.06, 1.25], np.float32), out
def plots(D):
    """每个像素是第几栋；每栋：画面上占哪一块（设计稿像素）、多高、每长高一截画面上挪多少、离眼睛多远"""
    idx, P = D['idx'], D['pos']; W, H = D['size']; f = D['frame']; h, w = idx.shape; k = w / (f[2] - f[0]); tall = P[..., 2] > T + .0045; body = ((idx == 9) | (idx >= 10)) & tall; unit = np.zeros(idx.shape, np.uint8); found = []
    import importlib.util as U; sys.path[:0] = [str(ROOT / 'art/near/common'), str(ROOT / 'art/near/_dossoles')]; import city_duosuoleisi as C
    x, y = P[..., 0], P[..., 1]; place = {n: 10 + i for i, n in enumerate(ST.PLACES)}
    regions = [('点', idx == c) for n, c in place.items() if n not in ('市长楼', '贸易部', '老街')] + [('山', np.hypot((x - C.MT[0]) / C.MT[2], (y - C.MT[1]) / C.MT[3]) < 1.02)]
    regions += [('楼', (abs(x - a) < c / 2 + .008) & (abs(y - b) < d / 2 + .008)) for a, b, c, d in D['plots'] if c < .2 and d < .2] + [('山', np.ones(idx.shape, bool) & (P[..., 2] > T + .05))]          # 最后一样兜底：不在任何地块里又挺高的
    for _, m in regions:
        m = m & body & (unit == 0)
        if m.sum() < 60: continue
        n = len(found) + 1; unit[m] = n; ys, xs = np.where(m); q = P[m]; c = np.array([np.median(q[:, 0]), np.median(q[:, 1]), T]); top = float(q[:, 2].max()) - T; a, b = SE.project(np.stack([c, c + [0, 0, .1]]), D['proj'], W, H); up = (b - a) / .1
        found.append(dict(box=[round(float(v), 1) for v in (xs.min() / k + f[0], ys.min() / k + f[1], (xs.max() + 1) / k + f[0], (ys.max() + 1) / k + f[1])], top=round(top + .004, 4), up=[round(float(v), 1) for v in up], at=[round(float(v), 1) for v in a], far=float(np.linalg.norm(c - D['eye']))))
    order = np.argsort([-u['far'] for u in found]); new = np.zeros(len(found) + 1, np.uint8); new[order + 1] = np.arange(1, len(found) + 1); assert len(found) < 255; print('  长起来的有', len(found), '块'); return new[unit], [{k: v for k, v in found[i].items() if k != 'far'} for i in order]
def boats(D, bare, seat, words):
    """小船：两种样子，每条一圈路。路上每一处都要是看得见的深海，离大船、快艇、小岛、码头、地上的字、别的船都有一段"""
    J = json.load(open(SRC / 'boats.json')); W, H = (int(v) for v in D['size']); f = D['frame']; idx = bare['idx']; h, w = idx.shape; k = w / (f[2] - f[0]); rng = np.random.default_rng(5)
    sails = [(-.30, -.23), (-.26, -.25), (-.46, -.30), (-.43, -.33), (.42, -.27), (.45, -.31), (.47, -.27), (-.06, -.22), (-.17, -.56)]; motors = [(-.05, -.40, .2), (.30, -.22, -.3), (-.205, -.485, -.1), (.40, -.50, .15), (.48, -.55, -.2), (.06, -.13, .1), (-.40, -.52, .3), (-.02, -.30, .15)]          # 近景模型 boats() 里的位置；第三条快艇原来叠在接应船的船头上，往南挪开了
    def deep(p):
        q = np.c_[p, np.full(len(p), T)]; s = SE.project(q, D['proj'], W, H); x = np.clip(((s - f[:2]) * k).astype(int), 0, [w - 1, h - 1]); return idx[x[:, 1], x[:, 0]] == 3
    SX, SY, a = .115, -.352, math.radians(139); c, e = math.cos(a), math.sin(a)
    import city_duosuoleisi as C; SX, SY = C.SHIP
    def clear(p, r):
        u, v = (p[:, 0] - SX) * c + (p[:, 1] - SY) * e, -(p[:, 0] - SX) * e + (p[:, 1] - SY) * c; ok = ~((u > -.33) & (u < .22) & (abs(v) < .075 + r * .3)); ok &= np.hypot(p[:, 0] + .255, p[:, 1] + .405) > .085; ok &= np.hypot((p[:, 0] + .445) / .08, (p[:, 1] + .185) / .065) > 1; ok &= ~((abs(p[:, 0] - .505) < .075) & (p[:, 1] < -.50)); ring = np.arange(8) * math.tau / 8
        for z in ring: ok &= deep(p + r * np.array([math.cos(z), math.sin(z)]))
        for q in words: ok &= ~((p[:, 0] > q[0] - .02) & (p[:, 0] < q[2] + .02) & (p[:, 1] > q[1] - .02) & (p[:, 1] < q[3] + .02))
        return ok.all()
    t = np.linspace(0, 1, 72, endpoint=False) * math.tau; done, paths = [], []
    for i, b in enumerate(sails + motors):
        at = np.array(b[:2]); head = b[2] if len(b) > 2 else None; best = None
        for _ in range(900):
            a0 = head if head is not None else rng.choice([0, math.pi]) + rng.uniform(-.5, .5); turn = rng.choice([-1, 1]); rx, ry = rng.uniform(.018, .13), rng.uniform(.010, .06); lean = rng.uniform(0, math.tau)
            # 椭圆，从 lean 那一点出发；整个转到出发时船头正好朝 a0
            q = np.c_[rx * np.cos(turn * t + lean), ry * np.sin(turn * t + lean)]; d = np.array([-rx * turn * math.sin(lean), ry * turn * math.cos(lean)]); r = a0 - math.atan2(d[1], d[0]); R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]); p = (q - q[0]) @ R.T + at; long = np.linalg.norm(np.diff(p, axis=0, append=p[:1]), axis=1).sum(); sharp = min(rx, ry) ** 2 / max(rx, ry)
            if sharp < .004 or (best and long <= best[0]) or not clear(p, .017): continue
            pace = max(28, long / .0052)                                     # 走一圈几秒：慢
            ok = True
            for q2, s2 in done:                                              # 和走好的那几条，前五分钟里都不碰到
                s = np.linspace(0, 300, 200); one = p[((s / pace) % 1 * 72).astype(int)]; two = q2[((s / s2) % 1 * 72).astype(int)]
                if np.linalg.norm(one - two, axis=1).min() < .034: ok = False; break
            if ok: best = (long, p, pace, [rx, ry, lean, turn, r])
        if best is None: print('  船', i, '原地不动'); p = np.repeat(at[None], 72, 0); done.append((p, 60.)); paths.append(dict(at=[*b[:2]], head=round(float(head if head is not None else 0), 4), sail=i < 9)); continue
        long, p, pace, v = best; done.append((p, pace)); paths.append(dict(at=[*b[:2]], loop=[round(float(x), 4) for x in v], pace=round(float(pace), 1), sail=i < 9))
    print('  小船', sum('loop' in p for p in paths), '条会走，一圈', sorted(round(p.get('pace', 0)) for p in paths), '秒'); return paths
def drape(W, H, k, rects):
    """布往哪挪：退回按钮、收起档案、地上的字底下，露着布的地方不要有印花。返回左边、底边在布上的位置"""
    i = Image.open(comp.IMG + 'cloth.webp').convert('RGB'); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); a = np.asarray(i, np.int16); red = (a[..., 0] - a[..., 2] > -40).astype(np.float32); bare = 1 - comp.paint(W, H)[0]
    def ink(x, y): return sum((red[y + t:y + b, x + l:x + r] * bare[t:b, l:r]).sum() * w for (l, t, r, b), w in rects)
    x, y = min(((x, y) for x in range(0, i.width - W + 1, 8) for y in range(0, i.height - H + 1, 8)), key=lambda p: (round(ink(*p)), abs(p[0] - (i.width - W) / 2) + abs(p[1] - (i.height - H) / 2))); print('  布', H, '字底下还压着的印花', round(ink(x, y)), '像素'); return x, y + H
def hulls():
    """两种船的面，船心在原点、船头朝 +x。一个面一组：顶点、朝向、多白"""
    out = {}
    def add(name, V, F, tone, both=False):
        for g in F:
            v = np.array([V[i] for i in g], float); n = np.cross(v[1] - v[0], v[2] - v[0]); l = np.linalg.norm(n)
            if l < 1e-12: continue
            n /= l; n = n if not both else n * (1 if n[1] < 0 else -1)
            for i in range(1, len(v) - 1): out.setdefault(name, []).extend(round(float(c), 5) for q in (v[0], v[i], v[i + 1]) for c in (*q, *n, tone))
    def prism(P, z0, z1): n = len(P); return [(*p, z0) for p in P] + [(*p, z1) for p in P], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    add('sail', *prism([(-.011, -.003), (.008, -.004), (.015, 0), (.008, .004), (-.011, .003)], -.005, .001), 1.); h = .040
    add('sail', [(.002, 0, .003), (-.011, 0, .004), (.002, 0, h)], [(0, 1, 2)], 1., True); add('sail', [(.004, 0, .003), (.013, 0, .004), (.004, 0, h * .8)], [(0, 1, 2)], .97, True)
    add('motor', *prism([(-.013, -.0045), (.008, -.0045), (.018, 0), (.008, .0045), (-.013, .0045)], -.005, .003), 1.); add('motor', *prism([(-.008, -.003), (.002, -.003), (.002, .003), (-.008, .003)], .003, .008), 1.); return out
def main():
    modes = [m for m in sys.argv[1:] if m in ('wide', 'tall')] or ['wide', 'tall']; js = OUT.parent / 'scene.js'; old = {}; SEAT = json.load(open(HERE / 'seats.json')); LABELS = json.load(open(HERE / 'labels.json'))
    for mode in modes:
        print(mode); A, B, C0 = (np.load(SRC / f'{mode}_web_{t}.npz') for t in ('白', '蓝', '空')); idx = A['idx']; W, H = (int(v) for v in A['size']); f = A['frame']; h, w = idx.shape; half = (w // 2, h // 2)
        comp.FRAME = (f, W, H); a, b, c = comp.base(A), comp.base(B), comp.base(C0); print('  最亮', [round(float(np.percentile(v, 99.9)), 2) for v in (a, b, c)]); small = lambda q: cv2.resize(q, half, interpolation=cv2.INTER_AREA)
        inside = lambda i: (i > 1) | (i == 0)
        def cut(v, i):
            s = inside(i); core = cv2.erode(s.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; return np.concatenate([store(np.where(core[..., None], v, fill(v, core))), cv2.GaussianBlur(s.astype(np.float32), (0, 0), .62)[..., None]], -1)
        save(f'{mode}-white', cut(a, idx), 91); e = cut(c, C0['idx']); save(f'{mode}-bare', small(e), 88)
        here = cv2.dilate((idx >= 10).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0; v = store(b); v[~here] = store(a)[here].mean(0); save(f'{mode}-blue', v, 91)
        L = []
        for D in (A, C0): l, out = light(D); core = cv2.erode(out.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; L.append(small(np.where(core[..., None], l, fill(l, core))) / 1.2)
        save(f'{mode}-light', np.concatenate(L), 92)
        unit, units = plots(A); m = np.zeros((h, w, 3), np.uint8); m[..., 0] = np.select([idx == 1, idx == 3, idx == 4, idx >= 10, (idx == 9) | (idx == 30)], [0, 2, 3, idx.astype(np.int64), 4], 1); m[..., 1] = np.clip(np.rint((A['pos'][..., 2] - T) / TOP * 255), 0, 255); m[..., 2] = unit; save(f'{mode}-map', m, lossless=True)
        _, k, x, y = comp.lay(W, H); size = [round(2400 * k, 2), round(1500 * k, 2)]; flat = lambda q: SE.project(q, A['proj'], W, H); box = lambda p, up=0: [round(p[:, 0].min()) - 4, round(p[:, 1].min()) - 3 - up, round(p[:, 0].max()) + 4, round(p[:, 1].max()) + 3 - up]; seat = SEAT[mode]; quads = [SE.spread(q, A['proj'], W, H) for q in LABELS[mode]]; sheets = [[H, size + [x, y + H]]] if mode == 'wide' else []          # 1440×900 照静帧，不重挑
        for h2, cut in ([(836, 22)] if mode == 'wide' else [(1180, 0)]): u, v = drape(W, h2, k, [((30, h2 - 64, 262, h2 - 24), 3) if mode == 'wide' else ((12, h2 - 58, 262, h2 - 8), 3)] + [(box(flat(q), cut), 1) for q in quads]); sheets.append([h2, size + [u, v]])
        words = [[*q[:, :2].min(0), *q[:, :2].max(0)] for q in quads]; r4 = lambda v: np.round(np.asarray(v, float), 5).tolist()
        part = dict(size=[W, H], frame=[float(v) for v in f], proj=np.round(A['proj'], 7).tolist(), eye=r4(A['eye']), sun=r4(A['sun']), cloth=sheets, units=units, labels=[dict(text=q['text'][0], w=q['w'], h=q['h'], quad=r4(p)) for q, p in zip(LABELS[mode], quads)],
                         tops=[round(float(np.percentile(A['pos'][..., 2][idx == 10 + i], 99.8)) - T + .004, 4) for i in range(len(ST.PLACES))], people={n: dict(foot=r4(seat['feet'][n]), lean=seat['lean'][n], grow=seat['grow'][n], r=SE.R.get(n, 36), w=SE.WIDE(n), place=ST.PLACES.index(ST.HOME_OF[n])) for n in SE.PEOPLE}, roads={n: {m: [r['bend'], r['lift']] for m, r in q.items()} for n, q in seat['roads'].items()}, boats=boats(A, C0, seat, words)); (SRC / f'scene_{mode}.json').write_text(json.dumps(part, ensure_ascii=False))          # 两种窗口可以同时跑，各写各的，最后拼
    old = {m: json.loads((SRC / f'scene_{m}.json').read_text()) for m in ('wide', 'tall') if (SRC / f'scene_{m}.json').exists()}; old['hulls'] = hulls(); js.write_text('// art/orgs/dossoles/whitecity/pack.py 写的，不手改：镜头、每栋楼、落点、路线、地上的字、小船。坐标是城里的（东西 ±1），画面上的数是设计稿像素。\nexport const SCENE = ' + json.dumps(old, ensure_ascii=False, separators=(',', ':')) + '\n'); print(js.name, js.stat().st_size // 1024, 'KB')
if __name__ == '__main__': main()
