"""标志对照：原图、描的边叠上去、单独的矢量，一行一枚。art/r.sh art/orgs/furnace/logo/sheet.py → docs/次级势力/卡兹戴尔城/检查/标志_对照.jpg"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[4]; T = R / 'docs/次级势力/卡兹戴尔城/_tmp'; a = Image.open(R / 'art/orgs/furnace/logo/compare.png').convert('RGB'); a = a.resize((2400, round(a.height * 2400 / a.width)), 3)
f = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 26); S = Image.new('RGB', (2400, a.height + 60 + 460 + 60), (30, 26, 25)); d = ImageDraw.Draw(S)
d.text((20, 14), '角炉徽记：官方预告图（熔炉“还魂”记 01，放大 6 倍）｜描的边叠上去｜矢量。下半截被字挡着，不补画', font=f, fill=(230, 220, 210)); S.paste(a, (0, 60)); y = a.height + 60
d.text((20, y + 14), '标题：前四个字是近景原有的笔画，“城”照同一套笔法补；右边是官方标题字', font=f, fill=(230, 220, 210)); t = Image.open(T / 'title.png').convert('RGB').resize((1470, 400), 3); S.paste(t, (0, y + 60))
o = Image.open(R / 'references/near/kazdel/活动预告_熔炉“还魂”记_01.jpg').convert('RGB').crop((1160, 130, 1420, 270)); S.paste(o.resize((743, 400), 3), (1560, y + 60)); S.save(R / 'docs/次级势力/卡兹戴尔城/检查/标志_对照.jpg', quality=90)
