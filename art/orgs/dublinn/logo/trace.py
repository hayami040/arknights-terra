"""官方徽记描成矢量，和原图叠着比。用法：art/r.sh art/orgs/dublinn/logo/trace.py → site/orgs/dublinn/badge.svg、mark.js，检查/标志_对照.jpg"""
import cv2, numpy as np
from PIL import Image, ImageDraw
a = np.asarray(Image.open('references/orgs/dublinn/Logo_塔拉.png').convert('RGBA').getchannel('A')).astype(np.float32); K = 6; H, W = a.shape
b = cv2.resize(cv2.GaussianBlur(a, (0, 0), .8), (W * K, H * K), interpolation=cv2.INTER_CUBIC); m = (b > 127).astype(np.uint8)
C, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); D = []; P = []
for c in C:
    if cv2.contourArea(c) < 20 * K * K: continue
    q = cv2.approxPolyDP(c, .85 * K, True)[:, 0] / K; P.append(q); D.append('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + 'Z')
d = ''.join(D); print(len(P), '圈', sum(map(len, P)), '点', len(d), '字')
S = 4; im = Image.new('L', (W * S, H * S)); dr = ImageDraw.Draw(im); acc = np.zeros((H * S, W * S), bool)
for q in P: t = Image.new('L', im.size); ImageDraw.Draw(t).polygon([(x * S, y * S) for x, y in q], fill=1); acc ^= np.asarray(t) > 0
o = cv2.resize(a, (W * S, H * S), interpolation=cv2.INTER_CUBIC) > 127; e1 = cv2.Canny(acc.astype(np.uint8) * 255, 50, 150) > 0; dt = cv2.distanceTransform((~(cv2.Canny(o.astype(np.uint8) * 255, 50, 150) > 0)).astype(np.uint8), cv2.DIST_L2, 5) / S
print('边缘差（原图像素）：平均', round(float(dt[e1].mean()), 2), '95%', round(float(np.percentile(dt[e1], 95)), 2), '最大', round(float(dt[e1].max()), 2))
open('site/orgs/dublinn/mark.js', 'w').write('// 官方徽记（深池和塔拉共用），照 references/orgs/dublinn/Logo_塔拉.png 描的，art/orgs/dublinn/logo/trace.py 出\nexport const MARK = `' + d + '`\nexport const MARK_VIEW = "60 60 390 390"\n')
open('site/orgs/dublinn/badge.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 510 510"><path d="{d}" fill="#f3ead8" fill-rule="evenodd"/></svg>')
sh = Image.new('RGB', (1560, 540), (30, 32, 36)); A = Image.fromarray(o.astype(np.uint8) * 235).resize((510, 510), 3); B = Image.fromarray(acc.astype(np.uint8) * 235).resize((510, 510), 3); sh.paste(A.convert('RGB'), (5, 15)); sh.paste(B.convert('RGB'), (525, 15)); z = np.zeros((510, 510, 3), np.uint8); z[..., 0] = np.asarray(A); z[..., 1] = np.asarray(B); z[..., 2] = np.asarray(B); sh.paste(Image.fromarray(z), (1045, 15)); sh.save('docs/次级势力/深池和塔拉/检查/标志_对照.jpg', quality=93)
ys, xs = np.where(a > 127); print('有东西的范围', xs.min(), ys.min(), xs.max(), ys.max())
