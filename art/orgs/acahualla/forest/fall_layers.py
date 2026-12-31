"""把去掉旧瀑布的底图贴回整张俯瞰，出网页用的几张：<窗>-sun、-sky（换掉瀑布那一块，别处一个像素不动）、<窗>-f。
  <窗>-f   红 水幕照得到多少太阳（(v/1.2)^(1/2.2)），绿 多少天光（(v/.6)^(1/2.2)），蓝 看得见水幕的地方（前面有树有石头是 0）
用法：fall_layers.sh 图片文件夹 [wide] [tall]。先跑 fall_lip.py 和 render.sh（命令记在 进度.md）"""
import sys, pathlib, numpy as np
from PIL import Image; from scipy.ndimage import gaussian_filter
from multiprocessing import get_context
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); ARGS = sys.argv[1:]; import layers as l
l.IMG = pathlib.Path(ARGS[0]).resolve(); O2 = l.P0 / 'out/orgs/acahualla/fall'; CROP = {'wide': (.32, .585, .745, 1.), 'tall': (.27, .585, .76, 1.)}
def place(shape, small, crop):
    h, n = shape; ch, cn = small; x = int(crop[0] * n + .5) if abs(crop[0] * n - round(crop[0] * n)) < 1e-6 else int(crop[0] * n); return h - ch, x
def go(view):
    w, c = l.world(view); P = c.load(str(l.O / f'W_{view}.exr')); C = P['Combined']; al = C['A']; H, W = al.shape; full = {k: c.rgb(P[k]) for k in ('Combined', 'Combined_sun', 'Combined_sky')}
    Q = c.load(str(O2 / f'{view}_plate.exr')); qa = Q['Combined']['A']; ch, cn = qa.shape; y0, x0 = place((H, W), (ch, cn), CROP[view]); best = None                      # 对一对有没有差一两个像素：拿没动过的树比
    for dx in (-1, 0, 1, 2):
        for dy in (-1, 0): a = full['Combined'][y0 + dy: y0 + dy + 200, x0 + dx: x0 + dx + 200]; b = c.rgb(Q['Combined'])[:200, :200]; e = float(np.abs(a - b)[:, :120].mean()); best = min(best or (9, 0, 0), (e, dx, dy))
    print(view, '贴的位置', (x0, y0), '差', best, flush=True); x0 += best[1]; y0 += best[2]; m = np.zeros((ch, cn), np.float32); m[26:, 26:-26] = 1; m = gaussian_filter(m, 8)[..., None]; s = np.s_[y0: y0 + ch, x0: x0 + cn]; ch_, cn_ = full['Combined'][s].shape[:2]
    for k in full: full[k][s] = full[k][s] * (1 - m[:ch_, :cn_]) + c.rgb(Q[k])[:ch_, :cn_] * m[:ch_, :cn_]
    al = al.copy(); al[s] = al[s] * (1 - m[:ch_, :cn_, 0]) + qa[:ch_, :cn_] * m[:ch_, :cn_, 0]; al = al[..., None]; a_ = np.maximum(al, 1e-3); sun, sky = full['Combined_sun'], full['Combined_sky']; own = np.maximum(full['Combined'] - sun - sky, 0); half = (W // 2, H // 2); say = []
    for name, v in (('sun', sun / a_), ('sky', (sky + own * .8) / a_)): e = l.enc(l.bleed(v, (al > .02) * al)); e = np.dstack([e, al]) if name == 'sky' else e; say += [l.save(f'{view}-{name}-2x', e, 84), l.save(f'{view}-{name}-1x', e, 84, half)]
    F, G = c.load(str(O2 / f'{view}_front.exr')), c.load(str(O2 / f'{view}_sheet.exr')); see = np.clip(F['Combined']['R'], 0, 1); hh, hw = H // 2, W // 2; big = np.zeros((H, W), np.float32); fy, fx = see.shape; big[H - fy:, x0: x0 + fx] = see[:, :W - x0]; big = big.reshape(hh, 2, hw, 2).mean((1, 3))
    su, sk = (np.zeros((hh, hw), np.float32) for _ in range(2)); gy, gx = G['Combined']['R'].shape; gx0 = int(CROP[view][0] * hw); lum = lambda p: c.rgb(p) @ np.array([.3, .6, .1], np.float32); su[hh - gy:, gx0: gx0 + gx] = lum(G['Combined_sun'])[:, :hw - gx0]; sk[hh - gy:, gx0: gx0 + gx] = lum(G['Combined_sky'])[:, :hw - gx0]
    k = (big > .97).astype(np.float32); base = [gaussian_filter(v * k, b) / np.maximum(gaussian_filter(k, b), 1e-4) for v, b in ((su, 5.), (sk, 2.6))]; wide = [gaussian_filter(v * k, 16) / np.maximum(gaussian_filter(k, 16), 1e-4) for v in (su, sk)]; ok = gaussian_filter(k, 2.2) > .06; su, sk = (np.where(ok, a, b) for a, b in zip(base, wide))
    say.append(l.save(f'{view}-f', np.dstack([np.clip(su / 1.2, 0, 1) ** (1 / 2.2), np.clip(sk / .6, 0, 1) ** (1 / 2.2), big]), lossless=True)); print('\n'.join(say), flush=True)
if __name__ == '__main__':
    J = [get_context('fork').Process(target=go, args=(v,)) for v in (ARGS[1:] or ['wide', 'tall'])]; [p.start() for p in J]; [p.join() for p in J]; sys.exit(any(p.exitcode for p in J))
