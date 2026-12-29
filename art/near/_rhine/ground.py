"""推近用的地形：不重造，直接把哥伦比亚近景的 ground.npz 裁一块、插值变密。高度和近景逐点一致，城落地高度也就一致；只在平地上补一点极细的起伏，近看不像塑料。
用法：go.sh _rhine ground --tag 甲"""
import pathlib, sys, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'common')); import nation
L, opt, A = nation.args(__doc__); W = np.load(nation.ROOT / 'out/near/columbia/ground.npz'); W = {k: W[k] for k in W.files}; r0, X, Y = (float(W[k]) for k in ('res', 'X0', 'Y0')); res = L['res']; x0, y0, x1, y1 = L['crop']; w, h = int((x1 - x0) / res), int((y1 - y0) / res)
xx, yy = np.meshgrid((x0 + (np.arange(w) + .5) * res).astype(np.float32), (y0 + (np.arange(h) + .5) * res).astype(np.float32)); u, v = (xx - X) / r0 - .5, (yy - Y) / r0 - .5; S = float(W['S']); assert abs(S - L['S']) < 1e-6 and abs(float(W['V']) - L['V']) < 1e-6
O = {k: cv2.remap(a.astype(np.float32), u, v, cv2.INTER_NEAREST if k == 'nat' else cv2.INTER_CUBIC if k == 'H' else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k, a in W.items() if a.ndim >= 2}; O['nat'] = O['nat'].round().astype(np.uint8)
from thick_comp import fbm
fine = (fbm(xx / S, yy / S, 1.6, 180, 4) * .030 + fbm(xx / S, yy / S, 4.5, 181, 3) * .012) * S * (O['d'] > .5) * (1 - np.clip(O['pond'] + O['stream'], 0, 1)); O['H'] = O['H'] + fine
L['out_dir'].mkdir(parents=True, exist_ok=True); np.savez(L['ground'], **O, X0=x0, Y0=y0, res=res, S=S, V=float(W['V']))
def at(H, a, b, r, p, q): return cv2.remap(H.astype(np.float32), np.float32([(p - a) / r - .5]), np.float32([(q - b) / r - .5]), cv2.INTER_LINEAR)[0, 0]
P = np.random.default_rng(3).uniform((x0 + 2, y0 + 2), (x1 - 2, y1 - 2), (4000, 2)); e = [abs(at(O['H'], x0, y0, res, *p) - at(W['H'], X, Y, r0, *p)) for p in P]; print('地形', O['H'].shape, '每格', res, '和近景的高度差：中位', round(float(np.median(e)), 4), '99%', round(float(np.percentile(e, 99)), 4), '最大', round(float(max(e)), 3))
def base(H, a, b, r, q): x, y = q['at']; R = q['r']; g = lambda s, t: float(H[min(max(int((t - b) / r), 0), H.shape[0] - 1), min(max(int((s - a) / r), 0), H.shape[1] - 1)]); return np.percentile([g(x + R * f * np.cos(t), y + R * f * np.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70))
q = L['cities']['rhine']; print('总部落地高度：近景', round(float(base(W['H'], X, Y, r0, q)), 4), '这里', round(float(base(O['H'], x0, y0, res, q)), 4))
