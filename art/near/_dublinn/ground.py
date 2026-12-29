"""推近用的地形：不重造，把这一国近景的 ground.npz 裁一块、插值变密。高度和近景逐点一致，城落地高度也就一致；只在平地上补一点极细的起伏，近看不像塑料。
用法：art/near/common/go.sh _<代号> ground --tag 1"""
import json, pathlib, sys, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'common')); import nation
L, opt, A = nation.args(__doc__)
PUSH = json.load(open(L['home_dir'] / 'push.json'))
W = np.load(nation.ROOT / 'out/near' / PUSH['near'] / 'ground.npz'); W = {k: W[k] for k in W.files}
r0, X, Y = (float(W[k]) for k in ('res', 'X0', 'Y0')); res = L['res']; x0, y0, x1, y1 = L['crop']; w, h = int((x1 - x0) / res), int((y1 - y0) / res); S = float(W['S'])
if abs(S - L['S']) > 1e-6 or abs(float(W['V']) - L['V']) > 1e-6: nation.die('尺度和近景的对不上：nation.json 里的 scale、relief 要和近景一样')
xx, yy = np.meshgrid((x0 + (np.arange(w) + .5) * res).astype(np.float32), (y0 + (np.arange(h) + .5) * res).astype(np.float32)); u, v = (xx - X) / r0 - .5, (yy - Y) / r0 - .5
def dense(k, a):
    """整数的层（哪一国）取最近的，高度用更平滑的插值，其余用普通的"""
    how = cv2.INTER_NEAREST if k == 'nat' else cv2.INTER_CUBIC if k == 'H' else cv2.INTER_LINEAR; return cv2.remap(a.astype(np.float32), u, v, how, borderMode=cv2.BORDER_REPLICATE)
O = {k: dense(k, a) for k, a in W.items() if a.ndim >= 2}; O['nat'] = O['nat'].round().astype(np.uint8)
from thick_comp import fbm
# 水面、冰面、盐滩这些平的地方不加起伏：各国给水起的层名不一样，有哪几层就避开哪几层
wet = sum((O[k] for k in ('riv', 'pond', 'stream', 'lake', 'pool', 'canal', 'water', 'smooth', 'ice', 'mirror') if k in O and O[k].ndim == 2), np.zeros_like(xx))
O['H'] = O['H'] + (fbm(xx / S, yy / S, 1.6, 180, 4) * .030 + fbm(xx / S, yy / S, 4.5, 181, 3) * .012) * S * (O['d'] > .5) * (1 - np.clip(wet, 0, 1))
L['out_dir'].mkdir(parents=True, exist_ok=True); np.savez(L['ground'], **O, X0=x0, Y0=y0, res=res, S=S, V=float(W['V']))
def at(H, a, b, r, p, q): return cv2.remap(H.astype(np.float32), np.float32([(p - a) / r - .5]), np.float32([(q - b) / r - .5]), cv2.INTER_LINEAR)[0, 0]
P = np.random.default_rng(3).uniform((x0 + 2 * res, y0 + 2 * res), (x1 - 2 * res, y1 - 2 * res), (4000, 2)); e = [abs(at(O['H'], x0, y0, res, *p) - at(W['H'], X, Y, r0, *p)) for p in P]
print('地形', O['H'].shape, '每格', res, '和近景的高度差：中位', round(float(np.median(e)), 4), '99%', round(float(np.percentile(e, 99)), 4), '最大', round(float(max(e)), 3))
def base(H, a, b, r, q):
    x, y = q['at']; R = q['r']; g = lambda s, t: float(H[min(max(int((t - b) / r), 0), H.shape[0] - 1), min(max(int((s - a) / r), 0), H.shape[1] - 1)]); return np.percentile([g(x + R * f * np.cos(t), y + R * f * np.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70))
# 每座城落在多高，都用近景量出来的：越近的档裁的地形越小，大城脚下那一圈会落到裁剪范围外面，在这里量就不准，城会往下掉。scene.py 读这份
ALL = {**L['cities'], **L['hamlets']}; BASE = {n: float(q['base'] if 'base' in q else base(W['H'], X, Y, r0, q)) for n, q in ALL.items()}
(L['out_dir'] / 'base.json').write_text(json.dumps(BASE))
q = ALL[PUSH['city']]; print('建筑落地高度：近景', round(float(base(W['H'], X, Y, r0, q)), 4), '渲染时用', round(BASE[PUSH['city']], 4), '（只看这一档裁下来的地形会量成', round(float(base(O['H'], x0, y0, res, q)), 4), '）')
