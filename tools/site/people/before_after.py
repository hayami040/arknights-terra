"""before_after.mjs 用的：一对对比较，再拼成一张（左旧右新）。首屏和选中两种，差别大于千分之二就标出来"""
import sys

import numpy as np
from PIL import Image

out, files = sys.argv[1], sys.argv[2:]
rows = []
for old, new in zip(files[::2], files[1::2]):
    a, b = (Image.open(f).convert('RGB') for f in (old, new))
    name = new.split('/')[-1].rsplit('_', 2)[0]
    if '档案_' not in name:
        gap = np.abs(np.asarray(a, int) - np.asarray(b, int)).max(axis=2)
        part = (gap > 12).mean() * 100
        ys, xs = np.nonzero(gap > 12)
        where = f'，在 x {xs.min()}–{xs.max()}、y {ys.min()}–{ys.max()}' if len(xs) else ''
        print(f'{"一样  " if part < .2 else "不一样"} {name}：差 {part:.3f}% 的点{where}')
    rows.append((a, b))
w = 900
h = round(rows[0][0].height * w / rows[0][0].width)
sheet = Image.new('RGB', (w * 2 + 12, (h + 12) * len(rows)), (200, 60, 160))
for i, pair in enumerate(rows):
    for j, picture in enumerate(pair):
        sheet.paste(picture.resize((w, h), Image.LANCZOS), (j * (w + 12), i * (h + 12)))
sheet.save(out, quality=88)
print(f'并排图 {out}')
