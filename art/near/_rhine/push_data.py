"""写 site/data/orgs/rhine_push.json：推近几档的镜头，和总部在哥伦比亚近景图上的外轮廓。用法：tools/site/org_push.sh 会叫它"""
import json, math, pathlib, sys, numpy as np, cv2
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import levels, match_push as M
PLANE = 9.6                                              # 只想用一张平面时取它；更准的办法见 planeAt
PLANE_AT = [(None, 8.0), ('1', 8.0), ('2', 8.0), ('2-3', 8.2), ('3', 8.5), ('3-4', 8.8), ('4', 9.5), ('4-5', 10.2), ('5', 10.6), ('end', 10.8)]
E = json.load(open(HERE / 'end.json'))['camera']; cams = {**{t: M.cam(t) for t in M.TAGS}, 'end': (*E['target'], E['dist'], E['fov'])}; alt = lambda t: cams[t][2] * M.SIN
def altitude(t):
    if t and '-' in str(t): a, b = t.split('-'); return PLANE + math.exp((math.log(alt(a) - PLANE) + math.log(alt(b) - PLANE)) / 2)
    return alt(t)
def fields(t): c = cams[t]; q = M.on(c, PLANE); return dict(target=[round(c[0], 3), round(c[1], 3)], dist=round(c[2], 3), fov=c[3], **{k: round(float(v), 3) for k, v in q.items()})
def path(mask, tol):
    """最大的一块 → 一圈点（三千二百宽的图上像素）"""
    C = max(cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); P = cv2.approxPolyDP(C, tol, True)[:, 0] + .5; return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in P) + 'Z', len(P)
Z = np.load(M.ROOT / 'out/near/columbia/3200/render.npz'); me = np.round(Z['Object Index']).astype(int) == 11; K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); morph = lambda m, op, n: cv2.morphologyEx(m.astype(np.uint8), op, K(n)) > 0
def solid(m):
    """填洞，只留最大的一块"""
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); m = lab == 1 + st[1:, 4].argmax(); C = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]; o = np.zeros(m.shape, np.uint8); cv2.drawContours(o, C, -1, 1, -1); return o > 0
smooth = lambda m, q: cv2.GaussianBlur(m.astype(np.float32), (0, 0), q) > .5          # 树尖、气球挡掉的小缺口抹平
site = solid(smooth(solid(morph(me, cv2.MORPH_CLOSE, 25)), 3.2))
z = Z['Position'][..., 2]; a = np.maximum(Z['Diffuse Color'][..., :3], 0); green = (a[..., 1] > a[..., 2] * 1.12) & (a[..., 1] > a[..., 0] * .92); pine = a.max(-1) < .085; o = Z['origin']; X, Y = Z['Position'][..., 0] + o[0], o[1] - Z['Position'][..., 1]; u, v = (X - 324) / 18, (277 - Y) / 18          # u、v 是模型自己的坐标
tree = (green | pine) & ((v > .44) | ((v > .20) & (u < -.34)) | ((u > .50) & (v > .33)) | (z < 6.9)); body = me & (z > 6.35) & ~tree & ~((v > .30) & (u < -.5)) & (v > -.40); body = morph(morph(body, cv2.MORPH_OPEN, 3), cv2.MORPH_CLOSE, 21); body = solid(smooth(solid(body), 2.6))
(outline, n1), (building, n2) = path(site, .9), path(body, .8)
levels_ = [dict(file=f'orgs/rhine/img/push-{t}', **fields(t)) for t in M.TAGS[1:]]
D = dict(size=[3200, 2000], plane=PLANE, planeAt=[[round(altitude(t), 3), p] for t, p in PLANE_AT], near=fields(None), levels=levels_, end=fields('end'), outline=outline, building=building,
         how='target 是镜头正中对着海平面上的哪一点（地图坐标），dist 是镜头到那一点多远，俯角 43.5 度，朝正北。x、y、h、f 是同一个镜头放到高 plane 的平面上算的：y = target.y + plane·cot(43.5°)，h = dist·sin(43.5°) − plane，f 按图宽 3200。planeAt 是 [镜头离海面多高, 这时用哪张平面]，中间按镜头高度的对数插值；同一刻所有的层都用同一张平面，镜头正好站在某一档时换平面不影响那一档，所以不会跳。outline 是整块园区，building 只有主楼，都是近景图上的像素。')
f = M.ROOT / 'site/data/orgs/rhine_push.json'; f.parent.mkdir(parents=True, exist_ok=True); json.dump(D, open(f, 'w'), ensure_ascii=False, indent=1); print('轮廓', n1, '点，主楼', n2, '点 →', f.relative_to(M.ROOT))
if '--look' in sys.argv:
    I = cv2.imread(str(M.ROOT / 'out/near/columbia/3200/base.png')); P = lambda s: np.round(np.array([[float(c) for c in q.split()] for q in s[1:-1].split('L')])).astype(np.int32); cv2.polylines(I, [P(outline)], True, (0, 220, 255), 2, cv2.LINE_AA); cv2.polylines(I, [P(building)], True, (60, 60, 255), 2, cv2.LINE_AA); cv2.imwrite(sys.argv[sys.argv.index('--look') + 1], I[200:600, 760:1340])
