"""标题字“阿戈尔”：窄宋体，横细竖粗，笔画在水里断开、削尖；竖笔的脚断成几截，断下来的转成水光青；戈的斜钩拉成一根长针。跑这份出 title.svg"""
import math, sys, numpy as np
GOLD, TEAL, PALE = None, '#58a9b2', '#8fd0c4'
OUT = []
def poly(P, col=None): OUT.append((col, [tuple(p) for p in P]))
def brush(P, W, col=None, n=26):
    """沿平滑曲线走的一笔，P 是经过的点，W 是各点的笔宽（垂直于走向）"""
    P = np.array(P, float); W = np.array(W, float); m = len(P); t = np.linspace(0, m - 1, n * (m - 1) + 1)
    def cr(A): B = np.vstack([2 * A[0] - A[1], A, 2 * A[-1] - A[-2]]) if A.ndim > 1 else np.concatenate([[2 * A[0] - A[1]], A, [2 * A[-1] - A[-2]]]); i = np.minimum(t.astype(int), m - 2); f = (t - i)[:, None] if A.ndim > 1 else t - i; a, b, c, d = B[i], B[i + 1], B[i + 2], B[i + 3]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    Q = cr(P); w = np.interp(t, np.arange(m), W); d = np.gradient(Q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; nn = np.stack([-d[:, 1], d[:, 0]], -1); poly(np.vstack([Q + nn * w[:, None] / 2, (Q - nn * w[:, None] / 2)[::-1]]), col)
def heng(x0, x1, y, rise=10, t=22, cap=58, left='taper', col=None):
    """横：细，右端一个三角收笔；left='taper' 左边削成斜尖"""
    a = [(x0, y + rise)] if left == 'taper' else [(x0, y + rise + t), (x0 + 14, y + rise - 6)]
    poly(a + [(x1 - cap * 1.2, y + 0), (x1 - cap * .55, y - cap * .62), (x1 + 8, y + t * .62), (x1 - 8, y + t + 2), (x0 + (90 if left == 'taper' else 0), y + rise + t)], col)
def shu(x, y0, y1, w=86, cuts=(), foot=0, head=True, taper=.86):
    """竖：粗，顶上斜切；cuts 是断开的地方 (从哪, 到哪, 斜多少)，断口以下转青，越往下越窄"""
    top = [(x - w / 2 - 16, y0 + 8), (x - w / 2 + 6, y0 - 22), (x + w / 2, y0 + 26)] if head else [(x - w / 2, y0), (x + w / 2, y0)]
    segs, s = [], y0; L = y1 - y0; hw = lambda y: w / 2 * (1 - (1 - taper) * (y - y0) / L); prev = None
    for i, (a, b, sl) in enumerate([*cuts, (y1, y1, foot)]):
        up = top + [(x + w / 2, y0 + 30)] if prev is None else [(x - hw(prev[0]), prev[0] + prev[1]), (x + hw(prev[0]), prev[0] - prev[1])]
        P = up + [(x + hw(a), a - sl), (x - hw(a), a + sl)]; P = P + ([(x - w / 2, y0 + 40)] if prev is None and head else []); poly(P, None if i == 0 else (TEAL if i > 1 or len(cuts) == 1 else PALE)); prev = (b, sl)
def shard(x, y, s, a, col=TEAL): c, q = math.cos(a), math.sin(a); poly([(x + c * s, y + q * s), (x - q * s * .28, y + c * s * .28), (x - c * s * .7, y - q * s * .7), (x + q * s * .22, y - c * s * .22)], col)

def a_(o):      # 阿
    shu(o + 78, 70, 940, 92, cuts=((640, 664, 16), (800, 826, -14)), foot=26)
    brush([(o + 118, 92), (o + 200, 84), (o + 292, 78)], [24, 26, 44]); brush([(o + 300, 70), (o + 262, 190), (o + 196, 330)], [60, 46, 12]); brush([(o + 196, 322), (o + 292, 430), (o + 306, 540), (o + 262, 606), (o + 184, 596)], [12, 58, 78, 44, 5])
    heng(o + 372, o + 846, 118, rise=12, t=22, cap=70)
    shu(o + 442, 300, 640, 58, foot=8, taper=1); shu(o + 602, 306, 612, 62, foot=8, taper=1); poly([(o + 470, 318), (o + 574, 310), (o + 574, 334), (o + 470, 340)]); poly([(o + 470, 560), (o + 574, 554), (o + 574, 580), (o + 470, 586)])
    shu(o + 742, 144, 940, 96, cuts=((690, 716, -16),), foot=0, head=False); poly([(o + 702, 936), (o + 780, 930), (o + 768, 992), (o + 700, 1006), (o + 590, 902)], TEAL)
def ge(o):      # 戈
    heng(o + 20, o + 560, 330, rise=64, t=24, cap=70)
    brush([(o + 262, 40), (o + 300, 330), (o + 408, 640), (o + 560, 900), (o + 742, 1176)], [74, 92, 88, 60, 2]); poly([(o + 236, 62), (o + 258, 8), (o + 306, 60)])          # 斜钩拉成一根长针
    poly([(o + 668, 1010), (o + 706, 800), (o + 724, 1060)], TEAL)          # 钩只剩一片
    brush([(o + 640, 470), (o + 520, 640), (o + 330, 800), (o + 96, 930)], [70, 58, 38, 3]); poly([(o + 610, 452), (o + 664, 436), (o + 684, 500)])
    brush([(o + 470, 84), (o + 548, 140), (o + 600, 230)], [6, 62, 70]); shard(o + 60, 984, 46, 2.72); shard(o + 700, 352, 40, .5, PALE)
def er(o):      # 尔
    brush([(o + 262, 40), (o + 212, 180), (o + 118, 322), (o + 26, 414)], [84, 66, 40, 3]); poly([(o + 214, 40), (o + 250, 6), (o + 308, 56)])
    heng(o + 214, o + 700, 200, rise=8, t=24, cap=66); poly([(o + 652, 208), (o + 706, 200), (o + 700, 226), (o + 612, 352), (o + 598, 344)])
    shu(o + 420, 300, 940, 96, cuts=((620, 648, 16), (792, 818, -14)), foot=0, head=True); poly([(o + 382, 936), (o + 462, 928), (o + 448, 994), (o + 380, 1006), (o + 268, 900)], TEAL)
    brush([(o + 236, 470), (o + 190, 620), (o + 70, 800)], [64, 52, 2]); brush([(o + 560, 452), (o + 638, 592), (o + 704, 732)], [3, 60, 78]); poly([(o + 690, 770), (o + 762, 738), (o + 744, 852)], PALE)
    shard(o + 40, 880, 40, 2.3); shard(o + 604, 912, 38, 1.0)
a_(20); ge(960); er(1790); W, H = 2580, 1190
P = lambda q: 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in q) + 'Z'
open(sys.argv[1], 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">' + ''.join(f'<path{"" if c is None else f" data-color={chr(34)}{c}{chr(34)}"} d="{P(q)}"/>' for c, q in OUT) + '</svg>')
