"""把小车进场渲好的东西收拾成网页用的，写到 site/orgs/routezero/img/：
  drive.bin    整段序列打成一包：四个字节的表长、json 表、一帧接一帧的 webp。表里有每帧摆在页面哪、车身轮廓（画白边用）、四个轮子在哪、滑得多厉害
  jeep.webp    停好的高清图，和最后一帧对齐    smoke.webp  烟团：横着四个阶段，竖着六种形状
  marks.webp   两道胎印                      asphalt.webp  沥青
用法：art/r.sh art/orgs/routezero/drive_web.py [car|smoke|marks|road …]，不写就全做。尺寸都用页面单位（1440×900 那一套）。"""
import io, json, math, pathlib, struct, sys
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; SRC = HERE / 'out/drive'; SITE = HERE.parents[2] / 'site/orgs/routezero/img'; sys.path.insert(0, str(HERE))
import drive_path as D
BOX = (-236, -116, 244, 154)                              # 和 drive.py 同一份
todo = sys.argv[1:] or ['car', 'smoke', 'marks', 'road']; n1 = lambda v: round(float(v), 1); n2 = lambda v: round(float(v), 2)
report = lambda p: print(p.name, p.stat().st_size // 1024, 'KB')
read = lambda p: cv2.imread(str(p), cv2.IMREAD_UNCHANGED)[..., [2, 1, 0, 3]].astype(np.float32) / 65535


def clean(a, floor=.10):
    """影子那一层在没有影子的地方也留着一点灰，减掉"""
    c, k = a[..., :3], a[..., 3]; g = c @ np.float32([.3, .59, .11]); c = np.clip(g[..., None] + (c - g[..., None]) * 1.18, 0, 1); return c, np.where((c.max(-1) < .12) & (k < .97), np.clip((k - floor) / (1 - floor), 0, 1), k)


def outline(c, k, scale):
    """车身的外轮廓（不算影子）：白边照它描。窗洞填实，天线这样的细东西不算"""
    body = ((k > .82) & (c.max(-1) > .020)).astype(np.uint8); m = max(3, round(6 * scale) | 1); e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)); body = cv2.morphologyEx(cv2.morphologyEx(body, cv2.MORPH_CLOSE, e(m)), cv2.MORPH_OPEN, e(max(3, round(3 * scale) | 1))); found, _ = cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); big = max(found, key=cv2.contourArea); return cv2.approxPolyDP(big, .5 * scale, True)[:, 0]


def pack(im, quality): b = io.BytesIO(); im.save(b, 'WEBP', quality=quality, method=6, alpha_quality=min(90, quality)); return b.getvalue()


def frame(path, k, u, v, quality):
    """一张图 → 裁好的 webp 和它在页面上的框"""
    a = read(path); c, al = clean(a); ys, xs = np.where(al > .02); t, b, l, r = max(0, ys.min() - 2), ys.max() + 3, max(0, xs.min() - 2), xs.max() + 3; line = outline(c, al, k); x0 = D.page(u, v)[0] - D.page(0, v)[0] + D.PX + BOX[0]; y0 = D.PY + BOX[1]
    out = np.dstack([c, al])[t:b, l:r]; h, w = out.shape[:2]; im = Image.fromarray((out * 255 + .5).clip(0, 255).astype(np.uint8), 'RGBA'); return pack(im, quality), [n2(x0 + l / k), n2(y0 + t / k), n2(w / k), n2(h / k)], [n1(q) for p in line for q in (x0 + p[0] / k, y0 + p[1] / k)]


q = D.drive(); NAMES = list(D.WHEELS)
if 'car' in todo:
    table, blobs, at = [], [], 0
    for i in range(len(q['t'])):
        p = next(SRC.glob(f'car/{i:03d}_*.png')); blob, box, line = frame(p, float(p.stem.split('_')[1]), *q['pos'][i], 68); table.append(dict(at=at, size=len(blob), box=box, line=line, x=n2(D.page(*q['pos'][i])[0]), y=n2(D.page(*q['pos'][i])[1]), pos=[n2(v) for v in q['pos'][i]], wheels=[[n2(v) for v in (*q['touch'][n][i], q['slip'][n][i])] for n in NAMES], v=n2(q['speed'][i]))); blobs.append(blob); at += len(blob)
    still, box, line = frame(SRC / 'still.png', 4.39, 0, 0, 88); (SITE / 'jeep.webp').write_bytes(still); report(SITE / 'jeep.webp'); im = Image.open(SITE / 'jeep.webp'); print('停好的图', im.size, '页面上的框', box)
    head = json.dumps(dict(fps=D.FPS, view=dict(F=round(D.F, 3), PX=round(D.PX, 3), PY=round(D.PY, 3), PITCH=round(D.PITCH, 6), RHO=round(D.RHO, 5), OFF=round(D.RAY - D.AXIS, 6), H=D.EYE[2]), names=NAMES, still=dict(box=box, line=line, size=im.size), frames=table), ensure_ascii=False, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4)
    (SITE / 'drive.bin').write_bytes(struct.pack('<I', len(head)) + head + b''.join(blobs)); report(SITE / 'drive.bin'); print('表', len(head) // 1024, 'KB，最大一帧', max(len(b) for b in blobs) // 1024, 'KB，共', len(blobs), '帧')
if 'smoke' in todo:
    # 渲出来偏黄，下面收成带一点土色的灰白
    size = 256; sheet = np.zeros((6 * size, 4 * size, 4), np.float32)
    for seed in range(6):
        for stage in range(4):
            a = read(SRC / f'smoke/{seed}_{stage}.png'); a = cv2.resize(np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]), (size, size), interpolation=cv2.INTER_AREA); al = a[..., 3:]; c = a[..., :3] / np.maximum(al, 1e-4); g = c.mean(-1, keepdims=True); c = .81 + (g + (c - g) * .45 - .70) * 1.2; edge = np.hypot(*np.meshgrid(np.linspace(-1, 1, size), np.linspace(-1, 1, size))); al = al * np.clip((1 - edge) * 9, 0, 1)[..., None]; sheet[seed * size:(seed + 1) * size, stage * size:(stage + 1) * size] = np.dstack([np.where(al > .004, c, .8), al])
    Image.fromarray((sheet * 255 + .5).clip(0, 255).astype(np.uint8), 'RGBA').save(SITE / 'smoke.webp', quality=84, method=6, alpha_quality=88); report(SITE / 'smoke.webp')
if 'marks' in todo:
    # 胎印：把每一刻轮子擦过的那一小条点到页面上。胎面花纹分成一道一道，骨料高的地方才沾得上胶
    K, X0, Y0, X1, Y1 = 3., 440, 780, 1240, 900; w, h = round((X1 - X0) * K), round((Y1 - Y0) * K); ink = np.zeros((h, w), np.float32); fine = D.drive(fps=6000); rng = np.random.default_rng(5); across = np.linspace(-1, 1, 64); smooth = lambda s: cv2.GaussianBlur(rng.normal(size=(1, 64)).astype(np.float32), (0, 0), s)[0]
    for name in NAMES:
        P, S = fine['touch'][name], fine['slip'][name]; rear = '后' in name; tread = np.clip(.72 + .55 * smooth(1.3) / .45 + .3 * smooth(3), .12, 1.1) * np.clip((1 - np.abs(across)) * 7, 0, 1); go = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; along = np.interp(go, np.arange(0, go[-1] + 1, .05), cv2.GaussianBlur(rng.normal(size=(1, len(np.arange(0, go[-1] + 1, .05)))).astype(np.float32), (0, 0), 3)[0] * 2.2)
        dirs = np.gradient(P, axis=0); dirs /= np.maximum(np.hypot(*dirs.T), 1e-9)[:, None]; wide = .125 if rear else .10; force = np.clip((S - 2.2) / 7, 0, 1) ** .8 * np.clip((fine['t'] - .50) / .12, 0, 1) * (1. if rear else .42) * np.clip(1 + .35 * along, .3, 1.3)
        for i in np.where(force > .01)[0]:
            side = np.array([-dirs[i, 1], dirs[i, 0]]); x, y, _ = D.page(P[i, 0] + side[0] * across * wide, P[i, 1] + side[1] * across * wide); ix, iy = np.round((x - X0) * K).astype(int), np.round((y - Y0) * K).astype(int); ok = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h); np.maximum.at(ink, (iy[ok], ix[ok]), (force[i] * tread)[ok])
    ink = cv2.GaussianBlur(cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), (0, 0), .8); grit = cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), sigmaX=1.5, sigmaY=.8); grit /= grit.std(); ink = np.clip(ink * (.78 + .30 * grit), 0, 1) * .50
    Image.fromarray(np.dstack([np.broadcast_to(np.array([34, 30, 29], np.uint8), (h, w, 3)), (ink * 255).astype(np.uint8)]), 'RGBA').save(SITE / 'marks.webp', quality=80, method=6, alpha_quality=80); report(SITE / 'marks.webp'); print('胎印的框', [X0, Y0, X1 - X0, Y1 - Y0])
if 'road' in todo:
    a = cv2.imread(str(SRC / 'road.png'), cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(np.float32) / 65535; h, w = a.shape[:2]; print('沥青平均色', (np.median(a.reshape(-1, 3), 0) * 255).round()); Image.fromarray((a * 255 + .5).clip(0, 255).astype(np.uint8)).save(SITE / 'asphalt.webp', quality=84, method=6); report(SITE / 'asphalt.webp')
