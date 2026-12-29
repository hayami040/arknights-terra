"""核对截出来的图没有坏：缩小后和底图比，没盖字的地方应该一样。用法：art/r.sh same.py 截图 底图"""
import sys, numpy as np
from PIL import Image
a, b = [np.asarray(Image.open(p).convert('L').resize((180, 112), Image.LANCZOS), float) for p in sys.argv[1:3]]; r = np.corrcoef(a.ravel(), b.ravel())[0, 1]; near = (np.abs(a - b) < 12).mean(); print(f'{sys.argv[1].split("/")[-1]}：相关 {r:.3f}，一样的地方 {near:.0%}', '好的' if near > .75 else '坏图！'); sys.exit(0 if near > .75 else 1)
