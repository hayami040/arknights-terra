"""标题“卡兹戴尔城”：前四个字原样用近景的笔画（art/near/kazdel/title_gen.py），照同一套笔法补一个“城”。出 site/orgs/furnace/title.svg。用法：art/r.sh art/orgs/furnace/logo/title.py"""
import pathlib
R = pathlib.Path(__file__).resolve().parents[4]; src = (R / 'art/near/kazdel/title_gen.py').read_text()
CHENG = '''
def cheng(o):
    heng(o + 50, o + 350, 500, 50, 44); shu(o + 204, 236, 880, 88, 6, 22); curve([(o + 8, 956), (o + 190, 906), (o + 392, 792)], [66, 62, 40, 5])
    heng(o + 446, o + 946, 408, 50, 56); curve([(o + 470, 400), (o + 474, 820), (o + 320, 1150)], [88, 84, 58, 5])
    heng(o + 510, o + 664, 640, 42, 34); curve([(o + 660, 620), (o + 668, 830), (o + 640, 940)], [66, 72, 60]); curve([(o + 654, 900), (o + 636, 1004), (o + 552, 906)], [50, 58, 40, 4])
    curve([(o + 676, 150), (o + 690, 640), (o + 770, 900), (o + 986, 1236)], [40, 92, 100, 100, 86, 52, 6]); curve([(o + 886, 1044), (o + 946, 984), (o + 956, 830)], [74, 44, 4])
    curve([(o + 906, 540), (o + 850, 800), (o + 690, 1010)], [70, 72, 50, 5]); dot(o + 790, 190, o + 916, 330, 78)
'''
src = src.replace('W, H, K = 3860, 1320, 1', 'W, H, K = 4900, 1320, 1').replace('for f, o in ((ka, 40)', CHENG + 'for f, o in ((ka, 40)').replace('(er, 2936))', '(er, 2936), (cheng, 3890))').replace("pathlib.Path(__file__).with_name('title.svg')", 'OUT'); assert 'cheng, 3890' in src and 'OUT' in src and '4900' in src
out_dir = R / 'site/orgs/furnace'; out_dir.mkdir(parents=True, exist_ok=True); exec(compile(src, 'title', 'exec'), {'OUT': out_dir / 'title.svg', '__name__': 'title', '__file__': __file__})
