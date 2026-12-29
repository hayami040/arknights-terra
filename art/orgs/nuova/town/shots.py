"""档案里“他在哪”的照片：二十个人各一个机位。先 python3 shots.py 写单子，再 render.sh …/shots/at.png day --spp 64 --jobs …/shots/jobs.json，再 art/r.sh shots.py 输出文件夹 洗成黑白。
有机构的拍他那家，没有归属的拍他站的那段街；同一家的几个人各拍一处，不重样。"""
import json, pathlib, sys
D = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/nuova/town/web/shots'
SHOTS = {  # 名字: (镜头在哪, 对着哪, 张角, 补几档光)
    '斥罪': ((-4, -11, 6.5), (-42, 31, 12.5), 50, 0), '伺夜': ((-68, -5, 7.5), (-101, 30, 15.5), 50, 0), '卢娜': ((-3.2, 17, 2.6), (3.2, 60, 8.5), 52, .2),
    '伊雷妮': ((-80, -56.5, 9), (-94, -30, 1.6), 56, .2), '索默尔': ((-76.5, -9.0, 3.8), (-90, -25, 1.6), 44, .3),
    '老威尼斯': ((22, -5.5, 5.5), (45, 20, 6.5), 52, .5), '安东尼奥': ((29.5, .8, 2.0), (47, 11.5, 2.6), 44, .5), '卡尔': ((17.5, 11.8, 2.0), (60, 17.5, 6.0), 46, .4),
    '忍冬': ((64, -4.5, 2.5), (98, 12, 6.5), 50, .5), '铃兰': ((110, -5.0, 3.2), (80, 16, 6), 50, .6),
    '贝洛内': ((-31, -47, 3.0), (-50, -35.5, 5.2), 62, .4), '阿尔贝托': ((-33, -48.5, 2.2), (-42.5, -37.5, 3.0), 50, .5), '埃里奥': ((-49.5, -50.5, 3.6), (-60, -38.5, 2.2), 46, .5),
    '露彼娜': ((-52, -81, 6.6), (-66, -57, 2.0), 54, .5), '复奏': ((-24, -80, 3.2), (-30.8, -62, 4.8), 50, .6),
    '翁贝托': ((24, -54.5, 3.0), (36, -39, 4.0), 56, .6), '裁度': ((10.5, -6.5, 3.6), (27, -19, 3.4), 50, .3),
    '拉普兰德': ((1.2, -39.5, 1.7), (6.2, -27.5, 1.5), 50, .3), '甘比诺': ((57, -53, 2.6), (81, -41, 3.8), 50, .6), '卡彭': ((103, -53.5, 2.8), (80, -41, 3.6), 48, .6)}
if len(sys.argv) < 2 or sys.argv[1] == 'only': D.mkdir(parents=True, exist_ok=True); (D / 'jobs.json').write_text(json.dumps([{'out': f'{n}.png', 'shot': {'at': a, 'to': b, 'fov': f, 'ev': e, 'size': [640, 480]}} for n, (a, b, f, e) in SHOTS.items() if len(sys.argv) < 3 or n in sys.argv[2:]], ensure_ascii=False)); sys.exit(print('单子写好', D / 'jobs.json'))
import cv2, numpy as np
from PIL import Image
OUT = pathlib.Path(sys.argv[1]) / 'img/where'; OUT.mkdir(parents=True, exist_ok=True); F = np.float32; rng = np.random.default_rng(8); total = 0
for n in SHOTS:
    a = cv2.imread(str(D / f'{n}.png'), cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(F) / 65535; g = a @ np.array([.34, .52, .14], F); h, w = g.shape; lo, hi = np.percentile(g, (1.0, 99.2)); g = np.clip((g - lo) / (hi - lo), 0, 1); mid = float(np.median(g)); g = g ** np.clip(np.log(.40) / np.log(max(mid, .02)), .55, 1.25)        # 每张都洗到差不多亮
    g = g + (g - cv2.GaussianBlur(g, (0, 0), 1.2)) * .5; g = np.clip(g, 0, 1); g = g * g * (3 - 2 * g) * .55 + g * .45; soft = cv2.GaussianBlur(np.clip(g - .72, 0, 1), (0, 0), 7); g = 1 - (1 - g) * (1 - soft * .6)
    y, x = np.mgrid[:h, :w].astype(F); v = np.clip(np.hypot((x / w - .5) / .72, (y / h - .5) / .72) - .45, 0, 1); g *= 1 - .55 * v; grain = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(F), (0, 0), .8); g = np.clip(g + grain * .030 * (1.1 - g), 0, 1); g = .035 + g * .90
    im = Image.fromarray((np.stack([g * 1.0, g * .985, g * .955], -1) * 255).astype(np.uint8)); im.save(OUT / f'{n}.webp', quality=78, method=6); total += (OUT / f'{n}.webp').stat().st_size
print('二十张照片', total // 1024, 'KB')
