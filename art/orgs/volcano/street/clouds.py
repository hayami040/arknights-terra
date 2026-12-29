"""天上的云团和火山烟：先用一堆球拼出大形，算成一格格的“离云面多远”，交给 sky.mjs 在显卡上走光线。单位千米，镜头在原点朝 +Y。
用法：art/r.sh art/orgs/volcano/street/clouds.py      [名字 …]    写 out/orgs/volcano/street/cloud_<名字>.bin 和 .json"""
import json, math, pathlib, numpy as np
OUT = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/volcano/street'
def save(name, B, box, dims, k=.10, flat=None):
    """B 是 (x,y,z,r)；k 是球和球融在一起的软硬；flat 是云底多高（下面压平）"""
    (x0, y0, z0), (x1, y1, z1) = box; nx, ny, nz = dims; X, Y, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), np.linspace(z0, z1, nz), indexing='ij'); S = np.zeros(X.shape, np.float32); B = np.array(B, np.float32)
    gx, gy, gz = X[:, 0, 0], Y[0, :, 0], Z[0, 0, :]
    for x, y, z, r in B:
        m = r + k * 5; i, j, l = (slice(*np.searchsorted(g, (c - m, c + m))) for g, c in ((gx, x), (gy, y), (gz, z))); d = np.sqrt((X[i, j, l] - x) ** 2 + (Y[i, j, l] - y) ** 2 + (Z[i, j, l] - z) ** 2) - r; S[i, j, l] += np.exp(-np.clip(d, -2, 3) / (k * .35)).astype(np.float32)
    D = -k * .35 * np.log(np.maximum(S, 1e-20))
    if flat is not None: D = np.maximum(D, (flat + .05 * np.sin(X * 3.1) - Z) * .8)
    np.clip(D / .5, -1, 1).astype(np.float32).transpose(2, 1, 0).tofile(OUT / f'cloud_{name}.bin'); json.dump(dict(box=box, dims=dims, scale=.5), open(OUT / f'cloud_{name}.json', 'w')); print(name, len(B), '团', dims)
def plume(seed, H, grow, drift, r0, head=0, puffs=150):
    """火山口（.66, 3.7, .38）冒出来的烟柱：越往上越粗、越往右飘；head 是顶上那朵有多大"""
    r = np.random.default_rng(seed); B = []
    for i in range(puffs):
        t = (i + r.random()) / puffs; R = r0 + grow * t ** 1.15; a = r.uniform(0, 2 * math.pi); q = R * r.uniform(.25, .95); B.append((.66 + drift * t ** 1.5 + q * math.cos(a), 3.7 + q * math.sin(a) * .8, .36 + H * t + r.uniform(-.03, .03), R * r.uniform(.30, .52)))
    for i in range(int(90 * head)):
        a, b = r.uniform(0, 2 * math.pi), r.uniform(-.35, 1.0); d = r.uniform(.45, 1.) ** .6 * .62 * head; B.append((.66 + drift + d * math.cos(a) * 1.5, 3.7 + d * math.sin(a) * .8, .36 + H + d * b * .75, r.uniform(.12, .24) * head))
    return B
def cumulus(seed, C):
    r = np.random.default_rng(seed); B = []
    for x, y, z, w, h, n in C:
        for i in range(n): u = r.normal(0, .42); t = r.random() ** 1.3; e = max(0, 1 - abs(u) ** 1.6); B.append((x + u * w, y + r.normal(0, .25) * w * .5, z + h * e * t, h * r.uniform(.20, .36) * (.45 + .75 * e)))
    return B
JOBS = {'plume_day': lambda: save('plume_day', plume(4, 1.10, .25, .50, .035), [(-.2, 3.2, .3), (2.0, 4.3, 1.75)], (220, 110, 150), .055),
    'plume_dusk': lambda: save('plume_dusk', plume(9, 1.05, .34, .26, .085, 1.0, 190), [(-.7, 2.7, .25), (2.4, 4.8, 2.15)], (260, 160, 180), .075),
    'cumulus': lambda: save('cumulus', cumulus(3, [(-3.6, 9.5, .60, 1.5, .62, 46), (-1.9, 11, .55, .95, .40, 30), (1.0, 12, .55, 1.6, .42, 44), (3.9, 10, .60, 1.5, .70, 50), (5.9, 10.5, .62, 1.2, .55, 34), (-5.6, 10.5, .55, 1.1, .45, 30), (-.6, 9.6, 1.95, .55, .20, 18), (2.6, 9.2, 2.35, .75, .22, 22), (-2.6, 9.0, 2.62, .8, .22, 24)]), [(-7.6, 7.8, .3), (7.6, 13.4, 3.1)], (420, 130, 110), .11, None)}
if __name__ == '__main__':
    import sys; from multiprocessing import get_context as gc
    P = [gc('fork').Process(target=JOBS[k]) for k in sys.argv[1:] or JOBS]; [p.start() for p in P]; [p.join() for p in P]            # 几团同时算；后面写名字就只算那几团
