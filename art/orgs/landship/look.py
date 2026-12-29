"""拍的小样直接看：art/r.sh art/orgs/landship/look.py 输出.png w_层1 [w_层1亮 …]  [--crop x,y,w,h] [--k 倍数]   底色是界面的底"""
import sys, pathlib, numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from grade import grade, IN
a = sys.argv[1:]; opt = lambda n, d: a[a.index('--'+n)+1] if '--'+n in a else d; names = [q for q in a[1:] if q[:2] in ('w_', 't_')]; out = []
for n in names:
    g = grade(IN/f'{n}.npy'); m = np.float32([15, 26, 38])/255*(1-g[..., 3:])+g[..., :3]*g[..., 3:]; i = Image.fromarray((m*255+.5).astype(np.uint8))
    if '--crop' in a: x, y, w, h = [int(float(v)*i.width) for v in opt('crop', '').split(',')]; i = i.crop((x, y, x+w, y+h))
    k = float(opt('k', 1)); out.append(i.resize((round(i.width*k), round(i.height*k)), Image.LANCZOS))
S = Image.new('RGB', (max(i.width for i in out), sum(i.height for i in out))); y = 0
for i in out: S.paste(i, (0, y)); y += i.height
S.save(a[0], quality=93)
