"""把思源黑体粗体裁成龙门牌子上用到的字，改名（许可规定改过的字体不能再叫 Source）。
用法：uv run --no-project --with fonttools --with brotli python -I 做子集.py 原字体.otf"""
import sys, pathlib
from fontTools import subset
from fontTools.ttLib import TTFont
TEXT = '龙门近卫局企鹅物流站点下城区'
HERE = pathlib.Path(__file__).resolve().parent
o = subset.Options(); o.flavor = 'woff2'; o.name_IDs = ['*']; o.layout_features = ['*']; o.notdef_outline = True
f = TTFont(sys.argv[1]); s = subset.Subsetter(o); s.populate(text=TEXT); s.subset(f)
NEW = 'Lungmen Signs'
for r in list(f['name'].names):
    if r.nameID in (1, 3, 4, 6, 16, 17, 18, 21, 22, 25): f['name'].removeNames(nameID=r.nameID)
for i, v in ((1, NEW), (2, 'Bold'), (3, 'LungmenSigns-Bold;subset'), (4, NEW + ' Bold'), (6, 'LungmenSigns-Bold')): f['name'].setName(v, i, 3, 1, 0x409)
c = f['CFF '].cff; c.fontNames[0] = 'LungmenSigns-Bold'; t = c.topDictIndex[0]
for k, v in (('FamilyName', NEW), ('FullName', NEW + ' Bold')): setattr(t, k, v)
f.flavor = 'woff2'; f.save(HERE / 'lungmen-signs-bold.woff2')
g = TTFont(HERE / 'lungmen-signs-bold.woff2'); m = g.getBestCmap(); print('字数', len(m), '缺', [x for x in TEXT if ord(x) not in m], [str(n) for n in g['name'].names if n.nameID in (0, 1, 4, 6, 13)])
