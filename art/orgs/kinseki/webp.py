"""渲好的墙和档案电视转成网页图，由 site.sh 叫：art/r.sh art/orgs/kinseki/webp.py
顺手把梁下那排灯管校暖、往外晕开一点光：灯管只有几个像素高，转图和叠上电视的光以后会偏绿。"""
import json

import cv2
import numpy as np
from PIL import Image

D = json.load(open('art/orgs/kinseki/scene.json'))
WARM = np.array([1, .93, .78], np.float32)          # 灯管校暖多少：网页里别的光还会叠上来，这里要比想要的样子更暖一点
GLOW = np.array([1, .68, .34], np.float32)
NAMES = {'wide_off': 'wide-off', 'wide_on': 'wide-on', 'tall_off': 'tall-off', 'tall_on': 'tall-on', 'file_off': 'case-wide', 'fileTall_off': 'case-tall'}
load = lambda n: Image.open(f'out/orgs/kinseki/{n}.png')
number = lambda im: np.asarray(im.convert('RGB'), np.float32) / 255


def lamps(which):
    """灯管在哪：每间横梁下沿那几行里亮的像素。灭、亮两张用同一块，掺起来才不闪"""
    m = D[which]
    ref = number(load(f'{which}_off'))
    k = ref.shape[1] / (m['W'] + 2 * m['pad'][0])
    mask = np.zeros(ref.shape[:2], np.float32)
    for bay in m['bays']:
        y0, y1 = (round((bay['top'] + m['pad'][1] + d) * k) for d in (-1, 9 * m['k'] + 1))
        mask[y0:y1] = np.clip((ref[y0:y1].mean(-1) - .55) / .25, 0, 1)
    return mask, k * m['k']


for name, to in NAMES.items():
    im = load(name)
    if not name.startswith('file'):
        mask, s = lamps(name.split('_')[0])
        C = number(im) * (1 - mask[..., None] * (1 - WARM))
        glow = cv2.GaussianBlur(mask, (0, 0), 5 * s) * .16 + cv2.GaussianBlur(mask, (0, 0), 18 * s) * .13
        C = 1 - (1 - C) * (1 - (glow * (1 - mask))[..., None] * GLOW)
        im = Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8))
    im.save(f'site/orgs/kinseki/img/{to}.webp', quality=88, method=6, use_sharp_yuv=True)
    print(name, im.size)
