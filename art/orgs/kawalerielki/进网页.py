"""出图 → 网页用的 webp。art/r.sh art/orgs/kawalerielki/进网页.py"""
import pathlib
from PIL import Image
H = pathlib.Path(__file__).parent / '出图'; O = H.parents[3] / 'site/orgs/kawalerielki/img'; O.mkdir(parents=True, exist_ok=True)
for f in sorted(H.glob('*.png')):
    im = Image.open(f); n = f.stem
    if n.split('-')[0] in ('nearl', 'union', 'pinus', 'armorless'): im = im.resize((640, 640), Image.LANCZOS)
    im.save(O / f'{n}.webp', quality=88 if n.startswith('hall') and 'drum' not in n else 90, method=6); print(n, im.size, (O / f'{n}.webp').stat().st_size // 1024, 'KB')
