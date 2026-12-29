"""近景地形和远景那份对不对得上：水陆、版图、江、高低。只比画面里看得见、远景地图又有的那一块；terrain.py 新加的水（added 层）不算"""
import numpy as np


def agree(L):
    import nation
    A, B = np.load(L['ground']), np.load(L['world_file']); x0, y0, x1, y1 = L['foot']; bx, by, br = (float(B[q]) for q in ('X0', 'Y0', 'res')); bh, bw = B['H'].shape; ax, ay, ar = (float(A[q]) for q in ('X0', 'Y0', 'res')); ah, aw = A['H'].shape; st = .4 * min(L['S'], 1)
    xx, yy = np.meshgrid(np.arange(max(x0, bx + 1, ax + 1), min(x1, bx + bw * br - 1, ax + aw * ar - 1), st), np.arange(max(y0, by + 1, ay + 1), min(y1, by + bh * br - 1, ay + ah * ar - 1), st)); g = lambda W, n, x, y, r: W[n][((yy - y) / r).astype(int), ((xx - x) / r).astype(int)]; a = lambda n: g(A, n, ax, ay, ar); b = lambda n: g(B, n, bx, by, br)
    ok = ~(a('added') > .02) if 'added' in A.files else np.ones(xx.shape, bool); p = lambda m: float(m[ok].mean()); names = __import__('json').load(open(nation.ROOT / 'out/terra_ids.json')); me = names.index(L['id']) + 1 if L['id'] in names else 0
    def same(m, q):          # 框小时近景的格子比远景细得多，边上差不到一格（0.4 单位）是远景的锯齿，不算差
        bad = m != q
        if L['S'] < .97: import cv2; e = np.ones((3, 3), np.uint8); r_ = round(.4 / st); f = lambda z: cv2.dilate(z.astype(np.uint8), e, iterations=r_) > 0; bad &= ~np.where(m, f(q), f(~q))
        return p(~bad)
    r = {'水陆一致': same(a('d') < 0, b('d') < 0), '版图一致': same(a('nat') == me, b('nat') == me) if me else 1., '江一致': same(a('riv') > .5, b('riv') > .5), '高低相关': float(np.corrcoef(a('H')[ok].ravel(), b('H')[ok].ravel())[0, 1])}; return r, 1 - ok.mean()


def report(L):
    r, add = agree(L); print('和远景地形比：', ' '.join(f'{k} {v:.2%}' if k != '高低相关' else f'{k} {v:.3f}' for k, v in r.items()), f'| 本国新加的水占 {add:.1%}（不参加比较）' if add > 0 else ''); return r
