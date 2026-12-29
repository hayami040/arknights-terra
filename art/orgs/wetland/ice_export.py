"""冰面、酒壶转网页图。冰面渲出来偏蓝，照「银凇止境」玩法 16:54 的冰（#a8b6c3 到 #8b9cae）把平均色拉过去，明暗起伏收一点，字和按钮才压得住。
用法：art/r.sh art/orgs/wetland/ice_export.py"""
import numpy as np, subprocess
from PIL import Image
I = np.array(Image.open('out/near/_wetland/ice/ice.png').convert('RGB')).astype(np.float32); l = I.mean(-1, keepdims=True); m = I.mean((0, 1)); h = np.linspace(0, 1, I.shape[0])[:, None, None]; aim = np.array([0xa6, 0xb4, 0xc1]) * (1 - h) + np.array([0x8e, 0x9f, 0xb0]) * h
O = aim + (l - m.mean()) * .92 + ((I - l) - (m - m.mean())) * .6; Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save('art/orgs/wetland/_tmp/ice_web.png'); Image.open('out/near/_wetland/ice/flask.png').save('art/orgs/wetland/_tmp/flask_web.png')
for n, q in (('ice', 84), ('flask', 88)): subprocess.run(['cwebp', '-quiet', '-q', str(q), '-m', '6', f'art/orgs/wetland/_tmp/{n}_web.png', '-o', f'site/orgs/wetland/img/{n}.webp'], check=True)
