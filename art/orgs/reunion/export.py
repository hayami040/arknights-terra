"""拍好的旗杆转成网页用的图。旗本身不再用拍的：布的贴图是 weave.py，光影由网页实时算。
用法：art/r.sh art/orgs/reunion/export.py [wide|tall]"""
import pathlib, sys
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/reunion'; I = R / 'site/orgs/reunion/img'
for k in [k for k in ('wide', 'tall') if k in sys.argv] or ['wide', 'tall']:
    f = I / f'{k}-pole.webp'; Image.open(O / f'{k}_pole.png').convert('RGBA').save(f, quality=92, method=6, alpha_quality=95); print(f.name, f.stat().st_size // 1024, 'KB')
