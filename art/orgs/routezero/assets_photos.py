"""六张旅途照片收拾成网页用的图，写到 site/orgs/routezero/img/print-*.webp。用法：art/r.sh art/orgs/routezero/assets_photos.py [哪几张]"""
import pathlib, sys
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'out'; SITE = HERE.parents[2] / 'site/orgs/routezero/img'
ALL = {'大涌泉镇': ('town', 1440), '太阳谷': ('valley', 1440), '红砂镇': ('sand', 1440), '大铁屯': ('city', 1760), '公路': ('road', 1760), '南境': ('south', 1440)}
for n in sys.argv[1:] or ALL:
    code, w = ALL[n]; im = Image.open(OUT / f'{n}.jpg').convert('RGB'); im = im.crop((0, 0, im.width, im.height - round(im.width * .0075))); im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.7, 45, 2)); p = SITE / f'print-{code}.webp'; im.save(p, quality=86, method=6); print(p.name, im.size, p.stat().st_size // 1024, 'KB')
