"""东边那座还没搭完的平台：设定集写这里替各国造移动城市和平台。用采矿平台的模型，拆掉右半边上层，外面套脚手架。平台的模型在别人手里，读不了时先用粗体块"""
from citykit import *
try: import city_pingtai as P; P.build(M()); base, MAT0 = P.build, dict(P.MAT)
except Exception as e: import blocks; print('注意：city_pingtai 读不了，没搭完的平台先用粗体块', type(e).__name__); w, d, g = blocks.PAL['pingtai']; base, MAT0 = blocks.pingtai, {'wall': (w, .7, 0), 'deep': (d, .8, 0), 'glow': (g, .7, 0)}
MAT = {**MAT0, 'pole': ('#8a6a4a', .7, 0), 'plank': ('#a58c6c', .8, 0), 'raw': ('#a5502c', .75, 0)}


def build(m):
    t = M(); base(t)
    for k, (v, f) in t.d.items():
        keep = []
        for q in f:
            x = sum(v[i][0] for i in q) / len(q); z = max(v[i][2] for i in q); top = .46 if x > .12 else .66 if x > -.25 else .95
            if z <= top: keep.append(q)
        if keep: m.add(k, list(v), keep)
    X = [-.86 + i * .29 for i in range(7)]; Z = [.0, .30, .56, .80]
    for y in (-.52, .50):
        for i, x in enumerate(X):
            h = .80 if i > 2 else .58; m.box('pole', x, y, -.2, .030, .030, .2 + h)
        for z in Z[1:]: m.beam('pole', (X[0] if z < .6 else X[3], y, z), (X[-1], y, z), .024, .024)
        for i in range(3, 6): m.beam('pole', (X[i], y, .02), (X[i + 1], y, .30), .018, .018); m.beam('pole', (X[i + 1], y, .30), (X[i], y, .56), .018, .018)
        m.box('plank', .30, y, .565, 1.1, .10, .02); m.box('plank', .45, y, .30, .8, .10, .02)
    for x in X[3:]: m.beam('raw', (x, -.40, .48), (x, .40, .48), .035, .05); m.box('raw', x, -.36, .46, .04, .04, .36); m.box('raw', x, .36, .46, .04, .04, .36); m.beam('raw', (x, -.36, .80), (x, .36, .80), .03, .03)          # 露在外面的龙骨
