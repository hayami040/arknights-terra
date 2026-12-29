"""白模前先看平面摆得对不对：把水、地、峡谷、空地、石柱投到镜头里，粗粗上色。art/r.sh …/plan.py 输出.png"""
import sys, pathlib, numpy as np; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from world import *
from PIL import Image, ImageDraw
S = 1; X, Y = np.meshgrid(np.arange(W), np.arange(H)); im = np.zeros((H, W, 3), np.float32); im[:] = (120, 180, 235); g = Y > HOR + 14; d = F * CAM / np.maximum(Y - HOR, 1); x, y = (X - W / 2) * d / F, d
w, go, c = water(x, y), gorge(x, y), clear(x, y); col = np.where(w[..., None] < 0, (70, 185, 195), (62, 120, 58)).astype(np.float32); col[(w > 0) & (w < 7)] = (226, 214, 170); col[(c < 0) & (w > 0)] = (196, 170, 110); col[go < 0] = (225, 238, 245); im[g] = col[g]
out = Image.fromarray(im.astype(np.uint8)); D = ImageDraw.Draw(out)
for tx, ty, r, h in sorted(TOWER, key=lambda t: -t[1]): a, b = px(tx, ty, 0); u, v = px(tx, ty, h); q = F * r / ty; D.polygon([(a - q, b), (a - q * .8, v), (a + q * .8, v), (a + q, b)], fill=(190, 195, 185))
for k, (cx, cy, a, b) in SEAT.items(): u, v = px(cx, cy); D.text((u - 20, v), k, fill='red')
out.save(sys.argv[1])
