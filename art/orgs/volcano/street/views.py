"""两种窗口各一个镜头。设计稿像素：size 是设计稿多大，f 是焦距（像素），height 是镜头离街面几米，horizon、cx 是地平线和正前方落在设计稿哪里；
over 是四周多渲一圈以后的框（左上角、宽、高），窗口再扁再方，网页都在这个框里取。street.py、sky.mjs、seats.py、layers.py 和网页共用（写成 views.json）。"""
import json, math, pathlib
VIEWS = {'wide': dict(size=(1440, 900), f=720 / math.tan(math.radians(30)), height=10., horizon=360, cx=720, over=(-160, -130, 1760, 1160)),
         'tall': dict(size=(820, 1180), f=800., height=20., horizon=372, cx=410, over=(-70, -60, 960, 1300))}
if __name__ == '__main__': json.dump(VIEWS, open(pathlib.Path(__file__).parent / 'views.json', 'w'), indent=1)
