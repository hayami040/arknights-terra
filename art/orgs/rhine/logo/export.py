import sys, re; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from fit import *
import pathops
from pathops import PathOp, op
OUT = pathlib.Path(__file__).resolve().parents[4] / 'site/orgs/rhine/logos.js'
def sk(C, eo=True):
    p = pathops.Path(fillType=pathops.FillType.EVEN_ODD)
    for c in C:
        for q in c: {'M': p.moveTo, 'L': p.lineTo, 'C': p.cubicTo}[q[0]](*[x for a in q[1:] for x in a])
        p.close()
    return p
def area(P): P = np.array(P); x, y = P.T; return abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2
def merge(groups):
    T = None
    for ops in groups:
        a = None
        for o, C in ops: b = sk(C); a = b if a is None else op(a, b, PathOp.UNION if o == 'add' else PathOp.DIFFERENCE, fix_winding=True)
        T = a if T is None else op(T, a, PathOp.UNION, fix_winding=True)
    T.simplify(fix_winding=True); cs = []; cur = None
    for v, pts in T.segments:
        if v == 'moveTo': cur = [('M', pts[0])]; cs.append(cur)
        elif v == 'lineTo': cur.append(('L', pts[0]))
        elif v == 'curveTo': cur.append(('C', *pts))
        elif v == 'qCurveTo':
            last = cur[-1][-1]; off = list(pts[:-1]); end = pts[-1]
            for i, c in enumerate(off):
                e = end if i == len(off) - 1 else ((c[0] + off[i + 1][0]) / 2, (c[1] + off[i + 1][1]) / 2); cur.append(('C', (last[0] + 2 / 3 * (c[0] - last[0]), last[1] + 2 / 3 * (c[1] - last[1])), (e[0] + 2 / 3 * (c[0] - e[0]), e[1] + 2 / 3 * (c[1] - e[1])), e)); last = e
    return [c for c in cs if area(flat(c)) > .4]
def bounds(cs): P = np.concatenate([flat(c) for c in cs]); return P.min(0), P.max(0)
def fmt(v): s = f'{v:.2f}'.rstrip('0').rstrip('.'); return '0' if s in ('-0', '') else s
def tod(cs, dx, dy, k=1):
    o = []
    for c in cs:
        last = None; F = lambda p: (round((p[0] + dx) * k, 2), round((p[1] + dy) * k, 2)); s = ''
        for q in c:
            P = [F(p) for p in q[1:]]
            if q[0] == 'L' and P[0] == last: continue
            if q[0] == 'L' and P[0][1] == last[1]: s += 'H' + fmt(P[0][0])
            elif q[0] == 'L' and P[0][0] == last[0]: s += 'V' + fmt(P[0][1])
            else: s += q[0] + ' '.join(f'{fmt(a)} {fmt(b)}' for a, b in P)
            last = P[-1]
        o.append(s + 'Z')
    return ''.join(o)
def parse(d):
    cs = []; cur = None; x = y = 0
    for t, a in re.findall(r'([MLHVCZ])([^MLHVCZ]*)', d):
        n = [float(v) for v in re.findall(r'-?[\d.]+', a)]
        if t == 'M': x, y = n; cur = [('M', (x, y))]; cs.append(cur)
        elif t == 'L': x, y = n; cur.append(('L', (x, y)))
        elif t == 'H': x = n[0]; cur.append(('L', (x, y)))
        elif t == 'V': y = n[0]; cur.append(('L', (x, y)))
        elif t == 'C': cur.append(('C', (n[0], n[1]), (n[2], n[3]), (n[4], n[5]))); x, y = n[4:]
    return cs
def logos():
    F = json.load(open(D / 'fit2.json')); g, res, off = F['G'], {}, {}
    for n in LG:
        p = F['P'][n]; grp = build(n, g, p)
        if n == 'stru': grp.append([('add', [rect(p['x1'] + g['TW'] - 2, 0, p['x2'] + 2, g['ta'])])])          # T 和 R 之间不留发丝缝，书里是连着的
        cs = merge(grp); lo, hi = bounds(cs); res[n] = (cs, lo, hi)
    return res
if __name__ == '__main__':
    import book; o = {}; meta = {}
    e = json.load(open(D / 'emblem.json')); m = {**{k: e[k] for k in ('R', 't', 'plus', 'pt', 'minus', 'mt', 'stub', 'cut', 'bx')}, 'a': 1.}; cs = merge([[q] for q in tf(emblem(m, True), 100, 0, 0)]); lo, hi = bounds(cs); k = 100 / (hi[1] - lo[1]); o['emblem'] = ([0, 0, (hi[0] - lo[0]) * k, 100], tod(cs, -lo[0], -lo[1], k)); meta['emblem'] = [float(-lo[0]) / 100, float(-lo[1]) / 100, float(k) * 100]
    for n, (cs, lo, hi) in logos().items(): o[{'de': 'def'}.get(n, n)] = ([0, lo[1], hi[0] - lo[0], hi[1] - lo[1]], tod(cs, -lo[0], 0)); meta[{'de': 'def'}.get(n, n)] = [float(-lo[0]), 0., 1.]
    import word; v = json.load(open(D / 'word.json')); cs = merge(word.ops(np.array(v))); lo, hi = bounds(cs); k = 100 / (hi[1] - lo[1]); W = ([0, 0, (hi[0] - lo[0]) * k, 100], tod(cs, -lo[0], -lo[1], k)); meta['WORDMARK'] = [float(-lo[0]), float(-lo[1]), float(k)]
    box = lambda b: '[' + ', '.join(fmt(x) for x in (b[0], math.floor(b[1] * 100) / 100, math.ceil(b[2] * 100) / 100, math.ceil(b[3] * 100) / 100)) + ']'
    order = ['emblem', 'cmpt', 'stru', 'eco', 'nrg', 'orig', 'scien', 'def', 'bsn', 'eng', 'hri']
    t = '''// 莱茵生命的徽记、十个科室标志、书名字标，照官方图描成的填充路径。只有形状，颜色由外面给（fill: currentColor）。
//
// 来源：徽记和字标照《大地巡旅》6_003 页；科室标志照 PV《莱茵生命：访问》的截图，再和书 6_007 页核对。
// 每个是 { viewBox: [x, y, 宽, 高], d }。轮廓互不重叠、方向已理好，fill-rule 用默认的 nonzero 或 evenodd 都一样。
// 科室标志共用一把尺：大写字母顶在 y=0，基线在 y=100，左边从 x=0 开始；圆字母上下各出头两个单位，所以 viewBox 的 y 可能略小于 0。
// CMPT CTRL 是两行，第一行的基线在 y=100，第二行在 y=192。徽记和字标高 100，从 (0,0) 开始。
// 标志里嵌着的小徽记用 PV 里的平头画法，单独的大徽记用书里的圆头画法，两者本来就不同。

export const LOGOS = {
'''
    for n in order: b, d = o[n]; t += f"  {n}: {{\n    viewBox: {box(b)},\n    d: '{d}',\n  }},\n"
    t += f"}}\n\n/** “莱茵生命”，书里的超粗黑体 */\nexport const WORDMARK = {{\n  viewBox: {box(W[0])},\n  d: '{W[1]}',\n}}\n"
    OUT.parent.mkdir(parents=True, exist_ok=True); OUT.write_text(t); json.dump(meta, open(D / 'meta.json', 'w')); print(OUT, len(t), {n: (len(o[n][1]), o[n][1].count('M')) for n in order}, len(W[1]), W[1].count('M'))
