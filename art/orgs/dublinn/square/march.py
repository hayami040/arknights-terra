"""画火：从镜头往火里一步步走，把沿途的光加起来，走到骨头就停。在显卡上算，一帧几秒（用 Blender 渲，机器忙时要半分钟）。
用法：uv run --no-project --python 3.12 --with mlx --with numpy --with openexr python march.py <unpack.py 存的文件夹> <pos.exr> <骨架文件夹> <存哪> <起,止,步> [head]
不写 head 时，头附近的火让开，换成头自己那一份。存的是线性的光，flames.py 接着用。颜色和亮度在这里改：BURN 多亮，SHARP 越大火舌越细越分明。"""
import sys, json, math, os, time, numpy as np, mlx.core as mx, OpenEXR
VOX, POS, BONES, OUT, R = sys.argv[1:6]; HEAD = 'head' in sys.argv[6:]; a, b, s = map(int, R.split(',')); os.makedirs(OUT, exist_ok=True); BURN, SHARP, LAYERS, SUB = 6.2, 3.0, 56, 5
STOPS = np.array([(0, .07, .02, .60), (.35, .16, .06, 1.), (.70, .36, .19, 1.), (.90, .62, .46, 1.), (1, .95, .82, 1.)], np.float32)          # 外缘深紫、里面亮紫、芯子发白
P = math.radians(55); fwd = np.array([0, math.cos(P), -math.sin(P)], np.float32); up = np.array([0, math.sin(P), math.cos(P)], np.float32); eye = np.array([0, 0, 24], np.float32); W, H, SC, X0, Y0 = 1400, 1060, 1.25, 160, -208
c = OpenEXR.File(POS, separate_channels=True).channels(); k = {n.split('.')[-1]: n for n in c}; q = np.stack([c[k[i]].pixels for i in 'RGB'], -1).astype(np.float32) - 100; deep = (q - eye) @ fwd; deep = deep.reshape(H, 2, W, 2).transpose(0, 2, 1, 3).reshape(H * W, 4)          # 一个像素里四个点各自的深度，骨头边上才不锯齿
# 火按离镜头远近切成一片片，每片用一半的分辨率算（火本来就软，一格体素有两个多像素宽），再放大；骨头挡不挡按整幅的分辨率、逐片判断，边还是利的。没有火的地方不算
x, y = np.meshgrid(X0 + (np.arange(W // 2) + .5) * 2 / SC, Y0 + (np.arange(H // 2) + .5) * 2 / SC); D = fwd + np.stack([(x - 720) / 1250, 0 * x, 0 * x], -1).astype(np.float32) - up * ((y - 450) / 1250)[..., None].astype(np.float32); D = D.reshape(-1, 3); LONG = mx.array(np.linalg.norm(D, axis=1)); D_ = mx.array(D); HC = mx.array(np.load(BONES + '/skull.npz')['v'].mean(0).astype(np.float32)); DEEP = mx.array(deep); EYE_ = mx.array(eye)
def ramp(f):
    o = mx.zeros((*f.shape, 3))
    for i in range(len(STOPS) - 1): lo, hi = STOPS[i], STOPS[i + 1]; t = mx.clip((f - float(lo[0])) / float(hi[0] - lo[0]), 0, 1)[..., None]; o = o + t * mx.array(hi[1:] - lo[1:])
    return o + mx.array(STOPS[0][1:])
def double(q):          # 放大一倍，双线性
    q = mx.concatenate([q[:1], q, q[-1:]], 0); q = mx.concatenate([q[:, :1], q, q[:, -1:]], 1); A, B = q[:-1] * .75 + q[1:] * .25, q[:-1] * .25 + q[1:] * .75; r = mx.stack([A[:-1] * 0 + B[:-1], A[1:]], 1).reshape(-1, *q.shape[1:]); A, B = r[:, :-1] * .75 + r[:, 1:] * .25, r[:, :-1] * .25 + r[:, 1:] * .75; return mx.stack([B[:, :-1], A[:, 1:]], 2).reshape(r.shape[0], -1, 3)
for i in range(a, b + 1, s):
    t0 = time.time(); v = np.load(f'{VOX}/{i:04d}.npy').astype(np.float32); m = json.load(open(f'{VOX}/{i:04d}.json')); low, vox = np.array(m['low'], np.float32), m['voxel']; n = np.array(v.shape); high = low + (n - 1) * vox; pad = [(0, -q % 8) for q in n]; big = np.pad(v, pad); big = big.reshape(big.shape[0] // 8, 8, big.shape[1] // 8, 8, big.shape[2] // 8, 8).max((1, 3, 5)); big = np.pad(big, 1); full = np.max([np.roll(big, (e, f, g), (0, 1, 2)) for e in (-1, 0, 1) for f in (-1, 0, 1) for g in (-1, 0, 1)], 0) > .05          # 哪些大格里有火
    corner = np.array([[(low, high)[e][0], (low, high)[f][1], (low, high)[g][2]] for e in (0, 1) for f in (0, 1) for g in (0, 1)]); td = (corner - eye) @ fwd; T0, T1 = float(td.min()), float(td.max()); ds = (T1 - T0) / LAYERS; G = mx.array(v.ravel()); ny, nz = int(n[1] * n[2]), int(n[2]); jit = np.random.default_rng(5).random(len(D)).astype(np.float32) * .8; total = mx.zeros((H * W, 3)); edge = mx.array((n - 1.001).astype(np.float32)); LOW = mx.array(low)
    for k in range(LAYERS):
        some = np.zeros(len(D), bool)
        for z in (.1, .5, .9): c_ = ((eye + D * (T0 + (k + z) * ds) - low) / vox / 8).astype(np.int32) + 1; ok = ((c_ >= 1) & (c_ < np.array(full.shape) - 1)).all(1); c_ = np.where(ok[:, None], c_, 0); some |= full[c_[:, 0], c_[:, 1], c_[:, 2]]
        w = np.where(some)[0]
        if not len(w): continue
        w_ = mx.array(w); d = D_[w_]; t = T0 + (k + (mx.arange(SUB)[None] + mx.array(jit[w])[:, None]) / SUB) * ds; p = EYE_ + d[:, None] * t[..., None]; g = (p - LOW) / vox; inside = ((g >= 0) & (g <= edge)).all(-1); g = mx.clip(g, 0, edge); fl = mx.floor(g); r = g - fl; e = fl.astype(mx.int32); base = e[..., 0] * ny + e[..., 1] * nz + e[..., 2]; f = 0
        for A in (0, 1):
            for B in (0, 1):
                for E in (0, 1): f = f + G[base + A * ny + B * nz + E] * (r[..., 0] if A else 1 - r[..., 0]) * (r[..., 1] if B else 1 - r[..., 1]) * (r[..., 2] if E else 1 - r[..., 2])
        f = f * inside
        if not HEAD: f = f * mx.clip((mx.linalg.norm(p - HC, axis=-1) - 1.5) / .8, 0, 1)
        f = mx.clip(f, 0, 1); light = (ramp(f) * (BURN * mx.power(f, SHARP))[..., None]).sum(1) * (ds / SUB) * LONG[w_][:, None]; sheet = mx.zeros((len(D), 3)); sheet[w_] = light; seen = mx.clip((DEEP - (T0 + k * ds)) / ds, 0, 1).mean(-1)[:, None]; total = total + double(sheet.reshape(H // 2, W // 2, 3)).reshape(-1, 3) * seen; mx.eval(total)
    np.save(f'{OUT}/flame_{i:04d}.npy', np.array(total).astype(np.float16).reshape(H, W, 3)); print(i, round(time.time() - t0, 2), '秒', flush=True)
