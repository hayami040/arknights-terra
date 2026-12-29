"""近景的地形：把定稿的 terra_world_c.npz 裁到炎国一带，放大一倍，在同一片山河上补更细的起伏。山、江、海岸、版图的位置一格不动。
用法：art/r.sh art/near/world_near.py [--fine 细节强度，0 就是原样]   输出 out/near/world.npz"""
import json, pathlib, sys, numpy as np, cv2
R = pathlib.Path(__file__).resolve().parents[2]; G = lambda a, s: cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
fine = float(sys.argv[sys.argv.index('--fine') + 1]) if '--fine' in sys.argv else 1.0
W = np.load(R / 'out/terra_world_c.npz'); r0, X, Y = float(W['res']), float(W['X0']), float(W['Y0']); X0, Y0, X1, Y1, res = 600, 2, 1248, 500, .25
w, h = int((X1 - X0) / res), int((Y1 - Y0) / res); xx, yy = np.meshgrid((X0 + (np.arange(w) + .5) * res).astype(np.float32), (Y0 + (np.arange(h) + .5) * res).astype(np.float32)); u, v = (xx - X) / r0 - .5, (yy - Y) / r0 - .5
up = lambda k, o=cv2.INTER_CUBIC: cv2.remap(W[k].astype(np.float32), u, v, o, borderMode=cv2.BORDER_REPLICATE)
def noise(f, seed, o=4, ridged=False, gain=.5):
    out = 0; amp = 1; tot = 0
    for j in range(o): n = 256; g = np.random.default_rng(seed * 97 + j).normal(size=(n, n)).astype(np.float32); q = cv2.remap(np.pad(g, ((0, 4), (0, 4)), 'wrap'), ((xx * f * 2 ** j) % n).astype(np.float32), ((yy * f * 2 ** j) % n).astype(np.float32), cv2.INTER_CUBIC); q = 1 - np.minimum(np.abs(q) * 1.3, 1) if ridged else q; out = out + amp * q; tot += amp; amp *= gain
    return out / tot
H = up('H'); d = up('d'); mt = np.clip(up('mt'), 0, 1); pl = np.clip(up('pl'), 0, 1); riv = np.clip(up('riv'), 0, 1); soft = G(H, 2.2 / res); flat = (1 - ramp(G(mt, .8 / res), .03, .22)) * ramp(d, 2, 7) * (1 - ramp(G(riv, 1.5 / res), .02, .2)); rim = 1 - ramp(G(4 * pl * (1 - pl), .9 / res), .02, .25); H = H + (soft - H) * flat * rim * .92          # 平地上印着翻拍版的压缩纹，抹平
land = ramp(d, .4, 3) * (1 - ramp(riv, .02, .4))
H = H + fine * land * (mt * (noise(.22, 11, 5, True) ** 1.5 * 2.6 - .7) * (1 - .55 * pl) + (1 - mt) * noise(.16, 12, 4) * .16 * (.4 + .6 * pl))
nat = cv2.remap(W['nat'].astype(np.float32), u, v, cv2.INTER_NEAREST).round().astype(np.uint8); yan = json.load(open(R / 'out/terra_ids.json')).index('yan') + 1
np.savez(R / 'out/near/world.npz', H=H.astype(np.float32), C=np.clip(up('C', cv2.INTER_LINEAR), 0, 1), d=d, mt=mt, pl=pl, nat=nat, yan=G((nat == yan) * 1., 1.2), riv=riv, fade=np.clip(up('fade'), 0, 1), X0=X0, Y0=Y0, res=res); q = W['H']; print('地形', H.shape, '和定稿相差（中位、最大）', float(np.median(np.abs(H - up('H')))), float(np.abs(H - up('H')).max()))
