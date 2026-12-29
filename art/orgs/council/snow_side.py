"""和官方片子 0:42.5 并排，再摆一张带字的页面看清不清楚：art/r.sh art/orgs/council/snow_side.py      产物 docs/次级势力/三族议会/检查/雪_*.jpg"""
import pathlib, sys, json; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import snow_ground as S
from PIL import Image, ImageDraw, ImageFont
ROOT = S.ROOT; W = ROOT / 'site/orgs/council/img'; O = ROOT / 'docs/次级势力/三族议会/检查'; J = json.loads((S.OUT / 'rects.json').read_text())
ref = Image.open(ROOT / 'references/orgs/council/pv/风雪过境_大图_六边形_大殿_雪徽_白化大殿.jpg').convert('RGB').crop((0, 746, 1200, 1279)); s = 560; C = {k: Image.open(W / f'crest-wide-{k}-2x.webp').convert('RGB').crop((0, 0, 1180, 1180)).resize((s, s), 1) for k in S.KEYS}
b = Image.new('RGB', (s * 3 + 40, s * 2 + 20), '#333'); r = ref.resize((round(1200 * s / 533), s), 1); b.paste(r.crop(((r.width - s) // 2, 0, (r.width + s) // 2, s)), (0, 0))
for i, k in enumerate(['karlan', 'pailrloche', 'silverash', 'browntail', 'temple'], 1): b.paste(C[k], ((i % 3) * (s + 20), i // 3 * (s + 20)))
b.save(O / '雪_和官方并排.jpg', quality=93); f = lambda n: ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', n)
def page(mode, key, w, h, rows):
    p = Image.open(W / f'snow-{mode}-2x.webp').convert('RGB'); x, y, cw, ch = J[mode]['crest']; p.paste(Image.open(W / f'crest-{mode}-{key}-2x.webp').convert('RGB'), (round(x * 2), round(y * 2))); p = p.crop((0, 0, w * 2, h * 2)); d = ImageDraw.Draw(p); ink = '#1d2633'
    a, b, l, t = (208, 514, 600, (900 - rows * 37) // 2) if mode == 'wide' else (300, 90, 40, 330); d.text((a * 2, b * 2), '菈塔托丝', ink, f(52)); d.text((a * 2, b * 2 + 100), '布朗陶家主，后来假死替他抓维多利亚间谍', ink, f(32))
    for i in range(rows): d.text((l * 2 + 80, (t + i * 37) * 2), '休露丝　　姐姐瞒着她去假死，妹妹接过家主的位子', ink, f(32)); d.text(((l + 700) * 2, (t + i * 37) * 2), '维多利亚', '#4d5a6b', f(28))
    d.text((84, (h - 60) * 2), '回到谢拉格', ink, f(28)); d.text((84, (h - 108) * 2), '回到大殿', ink, f(28)); return p.resize((w, h), 1)
A = [page('wide', 'browntail', 1440, 900, 1), page('wide', 'silverash', 1440, 900, 21), page('tall', 'karlan', 820, 1180, 12)]; b = Image.new('RGB', (1440 + 20 + 1230, 1820), '#333'); b.paste(A[0], (0, 0)); b.paste(A[1], (0, 920)); b.paste(A[2].resize((1230, 1770), 1), (1460, 0)); b.save(O / '雪_配字.jpg', quality=92); print('好')
