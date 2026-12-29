"""旗的动作：一块布左边三处绑在杆上，先叠着，风一来扯开，然后一直在风里。自己写的布料模拟（XPBD），不用 Blender，十几秒一遍。
用法：art/orgs/reunion/blow.sh wide|tall [--look]      出 out/orgs/reunion/blow/<样式>.npz（每秒 60 格，每格每个点的位置）；--look 再拼一张定格表
坐标：1 = 设计稿 900 像素；x 向右，y 向下，z 朝着看的人"""
import json, math, pathlib, sys, time
import numpy as np
from numba import njit
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/reunion'; kind = sys.argv[1]
opt = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
SIZE = {'wide': (1476, 860), 'tall': (772, 1140)}[kind]; W, H = (v / 900 for v in SIZE)
NX, NY = {'wide': (172, 100), 'tall': (92, 136)}[kind]                    # 格数。一格约 9 毫米
FPS, SUB = 60, 20
OPEN, IDLE, JOIN = 1.8, opt('--idle', 5.0), 1.2                           # 模拟的秒数：扯开；停稳后循环的一段；首尾接起来用掉多少
ties = [int(round(t * NY)) for t in (.016, .5, .984)]
u, v = np.meshgrid(np.linspace(0, 1, NX + 1), np.linspace(0, 1, NY + 1))
# 叠着的样子：一条来回弯的曲线，长度和摊平时一样
bends = {'wide': 7, 'tall': 4}[kind]; theta = 2.22 * np.cos(2 * np.pi * bends * u + .5 * np.sin(3.1 * v)); ds = W / NX
X = np.concatenate([np.zeros((NY + 1, 1)), np.cumsum(np.cos((theta[:, 1:] + theta[:, :-1]) / 2) * ds, 1)], 1); Z = np.concatenate([np.zeros((NY + 1, 1)), np.cumsum(np.sin((theta[:, 1:] + theta[:, :-1]) / 2) * ds, 1)], 1)
P0 = np.stack([X, v * H, Z], -1)


@njit(fastmath=True, cache=True)
def gust(x, y, z, t, U, A, K, sheet):
    """风：往右的 U，加上一串被吹着走的漩涡。返回三个方向的风速"""
    wy = wz = 0.
    for i in range(sheet.shape[0]):
        kx, ky, w, phase, a = sheet[i]; s = math.sin(kx * x + ky * y - w * t + phase); wz += a * s; wy += a * .35 * math.cos(kx * x * .8 - ky * y - w * .9 * t + phase * 1.7)
    return U, wy * A, wz * A


@njit(fastmath=True, cache=True)
def pull(P, W_, a, b, c, d, rest, soft, h):
    """两个点之间的绳：太长太短都拉回去。soft 0 是拉不长的"""
    dx, dy, dz = P[a, b, 0] - P[c, d, 0], P[a, b, 1] - P[c, d, 1], P[a, b, 2] - P[c, d, 2]; L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; w = W_[a, b] + W_[c, d]
    if w == 0.: return
    s = (L - rest) / L / (w + soft / (h * h)); q, r = s * W_[a, b], s * W_[c, d]
    P[a, b, 0] -= dx * q; P[a, b, 1] -= dy * q; P[a, b, 2] -= dz * q; P[c, d, 0] += dx * r; P[c, d, 1] += dy * r; P[c, d, 2] += dz * r


@njit(fastmath=True, cache=True)
def run(P, M, lx, ly, frames, sub, fps, U, A, G, drag, skin, bend, sheet, out, ramp, calm):
    n, m = M.shape; h = 1. / fps / sub; V = np.zeros_like(P); Q = P.copy(); diag = math.sqrt(lx * lx + ly * ly); t = 0.
    for f in range(frames):
        for k in range(sub):
            t += h; blow = min(1., t / ramp); live = A * (calm + (1. - calm) * math.exp(-max(0., t - .9) * 1.6))
            for i in range(n):
                for j in range(m):
                    if M[i, j] == 0.: continue
                    a, b, c, d = max(i - 1, 0), min(i + 1, n - 1), max(j - 1, 0), min(j + 1, m - 1)
                    ax, ay, az = P[i, d, 0] - P[i, c, 0], P[i, d, 1] - P[i, c, 1], P[i, d, 2] - P[i, c, 2]; bx, by, bz = P[b, j, 0] - P[a, j, 0], P[b, j, 1] - P[a, j, 1], P[b, j, 2] - P[a, j, 2]
                    nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx; L = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12; nx /= L; ny /= L; nz /= L
                    wx, wy, wz = gust(P[i, j, 0], P[i, j, 1], P[i, j, 2], t, U, live, 0., sheet); rx, ry, rz = wx * blow - V[i, j, 0], wy * blow - V[i, j, 1], wz * blow - V[i, j, 2]
                    face = rx * nx + ry * ny + rz * nz; push = 1. - math.exp(-drag * h); rub = 1. - math.exp(-skin * h)
                    V[i, j, 0] += face * nx * push + (rx - face * nx) * rub; V[i, j, 1] += face * ny * push + (ry - face * ny) * rub + G * h; V[i, j, 2] += face * nz * push + (rz - face * nz) * rub
            for i in range(n):
                for j in range(m):
                    for x in range(3):
                        Q[i, j, x] = P[i, j, x]
                        if M[i, j]: P[i, j, x] += V[i, j, x] * h
            for i in range(n):
                for j in range(m - 1): pull(P, M, i, j, i, j + 1, lx, 0., h)
            for i in range(n - 1):
                for j in range(m): pull(P, M, i, j, i + 1, j, ly, 0., h)
            for i in range(n - 1):
                for j in range(m - 1): pull(P, M, i, j, i + 1, j + 1, diag, 2e-6, h); pull(P, M, i + 1, j, i, j + 1, diag, 2e-6, h)
            for i in range(n):
                for j in range(m - 2): pull(P, M, i, j, i, j + 2, 2 * lx, bend, h)
            for i in range(n - 2):
                for j in range(m): pull(P, M, i, j, i + 2, j, 2 * ly, bend, h)
            for i in range(n):
                for j in range(m):
                    if M[i, j]:
                        for x in range(3): V[i, j, x] = (P[i, j, x] - Q[i, j, x]) / h
        out[f] = P[::2, ::2]


M = np.ones((NY + 1, NX + 1)); M[ties, 0] = 0
rng = np.random.default_rng(opt('--seed', 9)); sheet = []
for i in range(9):          # 漩涡：长的有力，短的弱；都以风速的六成往右跑
    long = rng.uniform(.42, 1.5) if i < 6 else rng.uniform(.22, .4); lean = rng.uniform(-.55, .55); k = 2 * np.pi / long; sheet.append((k, k * lean, k * opt('--wind', 3.0) * rng.uniform(.5, .7), rng.uniform(0, 6.28), (long / 1.5) ** .6 * rng.uniform(.6, 1.1)))
F = int((OPEN + IDLE + JOIN) * FPS); out = np.empty((F, NY // 2 + 1, NX // 2 + 1, 3)); t0 = time.time()
run(P0.copy(), M, W / NX, H / NY, F, SUB, FPS, opt('--wind', 3.0), opt('--gust', .30), opt('--g', 2.4), opt('--drag', 16.), opt('--skin', .9), opt('--bend', 3e-6), np.array(sheet), out, .12, opt('--calm', .12))
print(f'模拟 {F} 格，{time.time() - t0:.0f} 秒；最远 x {out[-1, :, -1, 0].mean():.3f} / {W:.3f}，前后起伏 {out[-60:, ..., 2].std():.3f}')
np.savez(O / f'blow/{opt(chr(45)*2+"name", kind)}.npz', P=out.astype(np.float32), size=SIZE, fps=FPS, parts=(OPEN, IDLE, JOIN))
