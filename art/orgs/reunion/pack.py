"""把布料模拟收拾成网页用的一个小文件：摆正（网页里名条、标志要对得上）、首尾接成循环、压成“平均的样子 + 几十种变形”。
用法：（经 blow.sh）pack.py wide|tall [--modes 44]      出 site/orgs/reunion/img/blow-<样式>.bin
文件：4 字节说明长度，说明（JSON），后面全是 16 位整数：平均、每种变形、每个时刻各种变形占多少。坐标单位是设计稿像素"""
import json, pathlib, sys
import numpy as np
from scipy import ndimage as N
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/reunion/blow'; kind = sys.argv[1]
opt = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
d = np.load(O / f'{kind}.npz'); P = d['P'].astype(np.float64) * 900; W, H = d['size']; fps = int(d['fps']); OPEN, IDLE, JOIN = d['parts']; rows, cols = P.shape[1:3]
s, t = np.meshgrid(np.linspace(0, 1, cols), np.linspace(0, 1, rows)); flat = np.stack([s * W, t * H], -1); smooth = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
time = np.arange(len(P)) / fps; rest = P[int((OPEN + .3) * fps):, ..., :2].mean(0)
# 停稳后平均下来就在平铺的位置上，只留一点天然的垂和凹；晃动左右上下留五成。刚扯开的时候还是模拟原来的位置
sag = np.array([.24, opt('--sag', .12)]); live = opt('--live', .5); w = smooth(.15, 1.1, time)[:, None, None, None]; home = flat + (rest - flat) * sag
P[..., :2] = P[..., :2] * (1 - w) + (home + (P[..., :2] - rest) * (live + (1 - live) * (1 - w))) * w
P[..., 2] -= P[..., 2][int(OPEN * fps):].mean(0) * 0; P = N.gaussian_filter(P, (0, .55, .55, 0))          # 格子之间的小锯齿
# 时刻：扯开那段每秒 30 格，之后每秒 20 格；最后一段和循环的开头叠着换
a, b, c = int(OPEN * fps), int(IDLE * fps), int(JOIN * fps); fast, slow = fps // 30, fps // 20
opening = P[:a:fast]; idle = P[a:a + b].copy(); q = smooth(0, 1, np.arange(c) / c)[:, None, None, None]; first = idle[:c].copy(); idle[:c] = P[a + b:a + b + c] * (1 - q) + first * q; loop = idle[::slow]; lead = first[::slow]          # lead：第一遍接着扯开走的那一段，没有叠
mean = loop.mean(0); keys = np.concatenate([opening, lead, loop]) - mean; flatkeys = keys.reshape(len(keys), -1); weight = np.r_[np.full(len(opening), .5), np.ones(len(lead) + len(loop))][:, None]
U, S, V = np.linalg.svd(flatkeys * weight, full_matrices=False); m = opt('--modes', 56); basis = V[:m]; coef = flatkeys @ basis.T; back = coef @ basis; err = np.sqrt(((back - flatkeys) ** 2).reshape(len(keys), -1, 3).sum(-1)); n = len(opening)
print(f'{kind}：{cols}×{rows} 点，{len(opening)}+{len(lead)}+{len(loop)} 个时刻，{m} 种变形；差多少像素：扯开 平均 {err[:n].mean():.1f} 最多 {err[:n].max():.1f}；停稳后 平均 {err[n:].mean():.2f} 最多 {err[n:].max():.1f}')
move = np.sqrt((keys[n:, ..., :2] ** 2).sum(-1)); print('停稳后左右上下晃多少像素：中间', move[:, rows // 2, cols // 2].std().round(1), move[:, rows // 2, cols // 2].max().round(1), '旗梢', move[:, :, -1].max().round(1), '前后', np.abs(keys[n:, ..., 2]).max().round(0), '；平均的样子偏离平铺', np.abs(mean[..., :2] - flat).max((0, 1)).round(1))
i16 = lambda x: (lambda k: (np.round(x / k).astype('<i2'), float(k)))(max(np.abs(x).max() / 32000, 1e-9)); M, km = i16(mean); parts = [M.ravel()]; kb = []
for r in basis: q_, k_ = i16(r); parts.append(q_); kb.append(k_)
C, kc = [], []
for j in range(m): q_, k_ = i16(coef[:, j]); C.append(q_); kc.append(k_)
parts.append(np.stack(C, 1).ravel()); head = json.dumps(dict(cols=cols, rows=rows, size=[int(W), int(H)], modes=m, opening=len(opening), lead=len(lead), loop=len(loop), fast=30, slow=20, mean=km, basis=kb, coef=kc)).encode(); head += b' ' * (-(len(head) + 4) % 4)
f = R / f'site/orgs/reunion/img/blow-{kind}.bin'; f.write_bytes(len(head).to_bytes(4, 'little') + head + b''.join(p.astype('<i2').tobytes() for p in parts)); print(f.name, f.stat().st_size // 1024, 'KB')
np.save(O / f'{kind}_rest.npy', mean)
