"""给拍好的船调色，转成网页用的 webp（两倍大小）。art/r.sh art/orgs/landship/grade.py [w] [t] [--only 层1,层1关]   先跑 ship.sh"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[3]; IN = R/'out/orgs/landship'; TO = R/'site/orgs/landship/img'; TO.mkdir(parents=True, exist_ok=True)
# 原件叫什么 → 网页图叫什么。同一层的几张（开灯、关灯、亮舱）裁成一样大，叠着换
NAME = {'地': 'ground', '底': 'tracks', '底热': 'tracks-hot', '合': 'whole', '上': 'hull', '上关': 'hull-off', '上亮1': 'hull-lit-lead', '上亮2': 'hull-lit-sweep',
        '层1': 'deck-1', '层1关': 'deck-1-off', '层1亮': 'deck-1-lit-elite', '层2': 'deck-2', '层2关': 'deck-2-off', '层2亮': 'deck-2-lit-medical', '层3': 'deck-3', '层3关': 'deck-3-off', '层3亮': 'deck-3-lit-engineering'}
# 第三层会动的两小块，只从“火”那张里裁出来，四周羽化：锅炉房、工坊的焊点。船身坐标 X0、X1、Y0、Y1，再往上留多高
LIVE = {'deck-3-fire': (.765, .93, -.40, .37, .085), 'deck-3-weld': (-.20, .13, -.30, -.07, .05)}
CAM = {'w': (24.8, 17, 507, 1440, 600), 't': (22, 33, 350, 820, 560)}
def curve(x):                                                     # 亮处收住，暗处不死黑
    x = np.maximum(x, 0); x = x*1.18; x = x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); return np.clip(x, 0, 1)**(1/2.2)
def grade(f):
    deep = .12 if '层' in pathlib.Path(f).stem else .34                                       # 里面几层有自己的灯，影子不用沉那么蓝，不然墙的料子看不出来
    im = np.load(f).astype(np.float32); a = im[..., 3:4]; c = im[..., :3]/np.maximum(a, 1e-4); c = curve(c)
    l = (c @ np.float32([.3, .59, .11]))[..., None]; t = np.clip(1-l*1.5, 0, 1); warm = np.clip((c[..., :1]-c[..., 2:3])*3.2, 0, 1)
    c = c*(1-t*deep*(1-warm))+np.float32([15, 34, 50])/255*t*deep*(1-warm)                       # 影子里沉进界面的深蓝；橙光、黄漆不动
    return np.dstack([np.clip(c, 0, 1), np.clip(a, 0, 1)])
def webp(rgba, name, v):
    """两倍屏一张、一倍屏一张（一倍屏用小的，解开快四倍）"""
    m = Image.fromarray((rgba*255+.5).astype(np.uint8)); m.save(TO/f'{name}-{v}-2.webp', quality=88, method=6, alpha_quality=95); m.resize((m.width//2, m.height//2), Image.LANCZOS).save(TO/f'{name}-{v}-1.webp', quality=90, method=6, alpha_quality=95)
def main():
    """[w] [t] [--only 层1,层1关]"""
    a = sys.argv[1:]; views = [q for q in a if q in CAM] or list(CAM); want = a[a.index('--only')+1].split(',') if '--only' in a else None; note = R/'site/orgs/landship/crops.js'
    crops = json.loads(note.read_text().split('=', 1)[1]) if note.exists() else {}
    for v in views:
        done = {n: grade(IN/f'{v}_{n}.npy') for n in NAME if (IN/f'{v}_{n}.npy').exists() and (not want or n in want)}; here = crops.setdefault(v, {})
        for base in sorted({n[:2] if n[0] == '层' else n[0] for n in done}):
            mine = {n: g for n, g in done.items() if n.startswith(base)}; h, w = next(iter(mine.values())).shape[:2]; k = w//CAM[v][3]; near = max(g[..., 3] for g in mine.values()) if False else np.max([g[..., 3] for g in mine.values()], 0) > .006
            ys, xs = np.where(near.any(1))[0], np.where(near.any(0))[0]; x0, y0, x1, y1 = xs[0]//4*4, ys[0]//4*4, min(w, -(-(xs[-1]+1)//4)*4), min(h, -(-(ys[-1]+1)//4)*4)
            for n, g in mine.items(): webp(g[y0:y1, x0:x1], NAME[n], v); here[NAME[n]] = [int(q)/k for q in (x0, y0, x1-x0, y1-y0)]
        if (not want or '层3火' in want) and (IN/f'{v}_层3火.npy').exists():
            g = grade(IN/f'{v}_层3火.npy'); h, w = g.shape[:2]; A, E, S, W, H = CAM[v]; k = w/W; ca, sa, ce, se = (f(np.radians(q)) for q in (A, E) for f in (np.cos, np.sin))
            for name, (X0, X1, Y0, Y1, Z) in LIVE.items():
                P = np.float32([[(W/2+S*(x*ca-y*sa))*k, (H/2-S*((x*sa+y*ca)*se+z*ce))*k] for x in (X0, X1) for y in (Y0, Y1) for z in (0, Z)]); m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, cv2.convexHull(P).astype(np.int32), 255); m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8), iterations=round(5*k)), (0, 0), 3*k)/255.
                q = g.copy(); q[..., 3] *= m; x0, y0 = [max(0, int(n)//4*4) for n in P.min(0)]; x1, y1 = [int(n)//4*4+4 for n in P.max(0)]; q = q[y0:min(h, y1), x0:min(w, x1)]; webp(q, name, v); here[name] = [n/k for n in (x0, y0, q.shape[1], q.shape[0])]
    late = json.loads(note.read_text().split('=', 1)[1]) if note.exists() else {}          # 宽窗竖窗会分两个进程同时转，写之前再读一遍，别盖掉对方的
    crops = {v: {**late.get(v, {}), **crops[v]} if v in views else late.get(v, crops.get(v)) for v in {**late, **crops}}
    note.write_text('// 每张图从整幅里裁下来的位置：左、上、宽、高（画稿像素）。由 art/orgs/landship/grade.py 出，不手改\nexport const CROPS ='+json.dumps(crops, ensure_ascii=False)+'\n')
    f = sorted(TO.glob('*-2.webp')); print(f'网页图 {len(f)} 张两倍的，共 {sum(q.stat().st_size for q in f)/1e6:.2f} MB')
if __name__ == '__main__': main()
