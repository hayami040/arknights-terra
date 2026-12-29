"""成品用的细地形：在 world_near.py 同一片山河上补细节。大形（山、江、海岸、版图）不动，只加：顺坡的冲沟、沙丘和风蚀岩、南边的梯田、树林的起伏。
用法：art/r.sh art/near/world_fine.py [--res .15]   输出 out/near/world_f.npz，多几层给上色用：gully 沟、pad 梯田的水面、wood 树林、sand 沙地、rock 风蚀岩"""
import json, pathlib, sys, time, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parents[2]; G = lambda a, s: cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s); t0 = time.time()
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
W = np.load(R / 'out/terra_world_c.npz'); r0, X, Y = float(W['res']), float(W['X0']), float(W['Y0']); res = float(sys.argv[sys.argv.index('--res') + 1]) if '--res' in sys.argv else .15; X0, Y0, X1, Y1 = 822, 56, 1210, 420
w, h = int((X1 - X0) / res), int((Y1 - Y0) / res); xx, yy = np.meshgrid((X0 + (np.arange(w) + .5) * res).astype(np.float32), (Y0 + (np.arange(h) + .5) * res).astype(np.float32)); u, v = (xx - X) / r0 - .5, (yy - Y) / r0 - .5
up = lambda k, o=cv2.INTER_CUBIC: cv2.remap(W[k].astype(np.float32), u, v, o, borderMode=cv2.BORDER_REPLICATE)
def noise(f, seed, o=4, ridged=False, gain=.5, a=0, sx=1, sy=1):
    c, s = np.cos(a), np.sin(a); px, py = (xx * c + yy * s) * sx, (-xx * s + yy * c) * sy; out = 0; amp = 1; tot = 0
    for j in range(o): n = 256; g = np.random.default_rng(seed * 97 + j).normal(size=(n, n)).astype(np.float32); q = cv2.remap(np.pad(g, ((0, 4), (0, 4)), 'wrap'), ((px * f * 2 ** j) % n).astype(np.float32), ((py * f * 2 ** j) % n).astype(np.float32), cv2.INTER_CUBIC); q = 1 - np.minimum(np.abs(q) * 1.3, 1) if ridged else q; out = out + amp * q; tot += amp; amp *= gain
    return out / tot
def cells(fn, f, seed):
    """每个点看周围九个格子里的随机点，fn(dx, dy, 随机数) 逐格累加；分条并行"""
    rng = np.random.default_rng(seed); J = rng.random((3, 512, 512)).astype(np.float32); out = [None] * 12; ys = np.array_split(np.arange(h), 12)
    def part(i):
        s = slice(ys[i][0], ys[i][-1] + 1); qx, qy = xx[s] * f, yy[s] * f; ix, iy = np.floor(qx), np.floor(qy); acc = None
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): cx, cy = (ix + a).astype(int) % 512, (iy + b).astype(int) % 512; acc = fn(acc, qx - ix - a - J[0, cy, cx], qy - iy - b - J[1, cy, cx], J[2, cy, cx], s)
        out[i] = acc
    with ThreadPoolExecutor(12) as e: list(e.map(part, range(12)))
    return [np.concatenate(z) for z in zip(*out)]

H0 = up('H'); d = up('d'); mt = np.clip(up('mt'), 0, 1); pl = np.clip(up('pl'), 0, 1); riv = np.clip(up('riv'), 0, 1); nat = cv2.remap(W['nat'].astype(np.float32), u, v, cv2.INTER_NEAREST).round().astype(np.uint8); own = G((nat == json.load(open(R / 'out/terra_ids.json')).index('yan') + 1) * 1., .3 / res)
H = G(H0, .42 / res); sq = G(H0, 1.4 / res); H = H + (sq - H) * np.exp(-(np.hypot((xx - 1020) / 7, (yy - 306) / 8)) ** 4) * (pl > .3) * ramp(d, 1.5, 4)          # 江口地砖上有一道细裂口，是拼接留下的，抹掉
soft = G(H, 2.2 / res); flat = (1 - ramp(G(mt, .8 / res), .03, .22)) * ramp(d, 2, 7) * (1 - ramp(G(riv, 1.5 / res), .02, .2)); rim = 1 - ramp(G(4 * pl * (1 - pl), .9 / res), .02, .25); H = H + (soft - H) * flat * rim * .92; land = ramp(d, .5, 3.5) * (1 - ramp(G(riv, .5 / res), .02, .3))
# 冲沟：顺着坡往下的沟，一档比一档细，岔口接在上一档的沟上
B = G(H, .9 / res); gy, gx = np.gradient(B, res); hill = G(mt, .8 / res); amp0 = ramp(hill, .05, .45); add = np.zeros_like(H)
for j, (f, a) in enumerate(((.16, 1.25), (.32, .62), (.66, .30), (1.30, .13))):
    sl = np.hypot(gx, gy) + 1e-4; tx, ty = -gy / sl, gx / sl; k = 2 * np.pi * 1.0
    def fn(acc, dx, dy, r, s): q = np.exp(-(dx * dx + dy * dy) * 2.2); p = (dx * tx[s] + dy * ty[s]) * k + r * .9; c, n = np.cos(p) * q, np.sin(p) * q; return [c, n, q] if acc is None else [acc[0] + c, acc[1] + n, acc[2] + q]
    c, n, q = cells(fn, f, 40 + j); c, n = c / q, n / q; m = a * ramp(sl, .12, .85) * amp0 * (1 - .42 * pl); add += m * (c - .35); dc = -n * k * f * m; gx = gx + dc * tx; gy = gy + dc * ty
H = H + add * land; gully = np.clip(-add, 0, 2); print('冲沟', round(time.time() - t0, 1), float(np.abs(add).max()))
# 西边沙地：迎风缓、背风陡的沙丘，细沙纹，几道风蚀岩
sand = (1 - ramp(xx + (yy - 250) * .2 + noise(.05, 70, 3) * 4, 936, 966)) * ramp(yy, 206, 240) * (1 - ramp(yy, 300, 326)) * (1 - ramp(hill, .05, .3)) * ramp(d, 2, 6); wp = noise(.045, 71, 4) * 5.5; ph = ((xx * .92 + yy * .38) + wp) / 6.4; fr = ph - np.floor(ph); dune = np.where(fr < .72, ramp(fr, 0, .72), 1 - ramp(fr, .72, 1)); H = H + sand * land * (dune * 1.35 * (.45 + .55 * ramp(noise(.03, 72, 3), -.6, .8)) + np.sin((xx * .9 + yy * .44 + wp * .6) * 4.6) * .055)
rock = ramp(noise(.10, 73, 4, True, a=.4, sx=.42, sy=1.5), .80, .90) * ramp(noise(.02, 74, 3), .15, .6) * sand * land; rock = G(rock, .3 / res); H = H + rock * (1.3 + .8 * noise(.5, 75, 3, True)) * 1.5
# 南边：顺着等高线的梯田；树林一团一团
south = ramp(yy + noise(.04, 76, 3) * 6, 298, 316) * own * land; sm = G(H, 1.3 / res); st = .27; q = sm / st + noise(.10, 77, 3) * .5; fr = q - np.floor(q); step = (np.floor(q) + ramp(fr, .70, .98)) * st - noise(.10, 77, 3) * .5 * st; slp = np.hypot(*np.gradient(sm, res)); tm = south * ramp(noise(.045, 78, 4), -.15, .25) * ramp(slp, .03, .09) * (1 - ramp(slp, .5, .9)); H = H + (step - H) * tm * .9; pad = tm * (1 - ramp(fr, .60, .72)) * ramp(fr, .02, .10)
green = np.clip(south + own * ramp(yy, 250, 290) * .35 + own * ramp(xx, 1070, 1092) * .5 + ramp(hill, .1, .3) * own * .4, 0, 1) * (1 - ramp(slp, .7, 1.2)); wood = green * ramp(noise(.075, 79, 5), .05, .42) * (1 - tm * .85) * land * (1 - sand)
def fn(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.42 * (.55 + .7 * r) - (dx * dx + dy * dy), 0)); return [t] if acc is None else [np.maximum(acc[0], t)]
crown = cells(fn, 1.45, 60)[0]; H = H + G(ramp(wood, .15, .55), .3 / res) * crown * .95; wood = ramp(wood, .15, .5)
H = H + land * (noise(.55, 80, 4) * .07 + (1 - hill) * (1 - sand) * noise(.16, 81, 4) * .20)
np.savez(R / 'out/near/world_f.npz', H=H.astype(np.float32), C=np.clip(up('C', cv2.INTER_LINEAR), 0, 1), d=d, mt=mt, pl=pl, nat=nat, yan=own, riv=riv, fade=np.clip(up('fade'), 0, 1), gully=gully.astype(np.float32), pad=pad.astype(np.float32), wood=wood.astype(np.float32), sand=sand.astype(np.float32), rock=np.clip(rock, 0, 1).astype(np.float32), terr=tm.astype(np.float32), X0=X0, Y0=Y0, res=res)
g = np.gradient(H, res); sh = np.clip(.62 + g[0] * .34 - g[1] * .12, 0, 1); im = np.dstack([sh * .85, sh * .95, sh]); im[..., 0] += pad * .5; im[..., 1] += wood * .15; im[d < 0] = (.35, .22, .1); im[riv > .5] = (.3, .7, .95); cv2.imwrite(str(R / 'out/near/wf.jpg'), (np.clip(im, 0, 1) * 255).astype(np.uint8)[int((180 - Y0) / res):int((400 - Y0) / res), int((860 - X0) / res):int((1190 - X0) / res)]); print('地形', H.shape, round(time.time() - t0, 1), '和定稿相差（中位、99%）', float(np.median(np.abs(H - H0))), float(np.percentile(np.abs(H - H0), 99)))
