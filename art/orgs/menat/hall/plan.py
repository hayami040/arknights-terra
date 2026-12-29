"""大厅里每样东西在画面哪里。两套镜头：wide 宽窗（设计稿 1440×900），tall 竖窄窗（820×1180）。数都是设计稿上的像素。
镜头不低头，用平移把画面压下来，所以朝着镜头的面没有透视变形，名字、头像都是正的。
people：六角中心 x、y，半径 r，站在哪块地方；floor 是 石墩脚下在第几行；dais 是 左、右、台面那一行、台沿多高；pad 是渲图往左、上、右、下多画多少，给别的窗口比例用。
title_at 组名不放正中时放在哪一列。
file 是走到水晶跟前那一屏：cam 镜头往右挪几米，d 东西离镜头几米，crystal 水晶，name 石墩上的名字，posts 铜架立柱，bar 横杆，paper 纸的左右，most 纸底最低到哪，back 石墩比铜架靠后几米。
改了以后：art/r.sh art/orgs/menat/hall/seats.py，再 node art/orgs/menat/hall/lines_check.mjs"""
from types import SimpleNamespace
F, EYE = 1500., 4.5                                    # 焦距（像素）、眼高（米）
wide = SimpleNamespace(
    W=1440, H=900, Y0=270., pad=(360, 130, 360, 130), mid=720,
    people={
        '佩佩': (322, 412, 60, 'historian'), '塞尼德': (184, 464, 41, 'historian'), '佩佩的父亲': (458, 468, 41, 'historian'),
        '阿雅吉': (972, 468, 41, 'museum'), '缇缇': (1092, 412, 60, 'museum'), '莎草': (1218, 436, 50, 'museum'), '阿雅妮': (1334, 468, 41, 'museum'),
        '娜仁图亚': (222, 650, 62, 'loose'), '缇缇的父亲': (386, 704, 42, 'loose'), '贝赫努': (518, 710, 42, 'loose'),
        '衡沙': (936, 684, 54, 'exchange'), '米奥': (1074, 692, 48, 'exchange'), '沃奥': (1204, 700, 42, 'exchange'),
    },
    past={'路加萨尔古斯': (704, 116, 54), '祖拜尔的姐姐': (908, 88, 37), '祖拜尔': (738, 336, 42)}, era=(704, 38),
    floor={'historian': 548, 'museum': 548, 'loose': 782, 'exchange': 782}, dais={'historian': (108, 536, 30), 'museum': (908, 1384, 30), 'exchange': (862, 1266, 32)},
    titles={'historian': '史官家族', 'museum': '法尔贾万达巴德博物馆', 'exchange': '宝石交易所'}, title_at={'historian': 338}, tip=(724, 474, 26.), size=(17, 15, 18), wide_of=.70,
    file=SimpleNamespace(cam=6.4, d=4.5, crystal=(290, 432, 110), name=(282, 668), posts=(512, 1404), bar=84, paper=(546, 1370), most=838, back=0.),
)
tall = SimpleNamespace(
    W=820, H=1180, Y0=372., pad=(330, 310, 330, 310), mid=410,
    people={
        '佩佩': (172, 574, 52, 'historian'), '塞尼德': (66, 618, 35, 'historian'), '佩佩的父亲': (284, 622, 35, 'historian'),
        '阿雅吉': (496, 622, 34, 'museum'), '缇缇': (590, 574, 52, 'museum'), '莎草': (692, 600, 42, 'museum'), '阿雅妮': (774, 622, 34, 'museum'),
        '衡沙': (472, 820, 47, 'exchange'), '米奥': (596, 818, 42, 'exchange'), '沃奥': (710, 824, 37, 'exchange'),
        '娜仁图亚': (120, 940, 54, 'loose'), '缇缇的父亲': (262, 972, 38, 'loose'), '贝赫努': (380, 980, 38, 'loose'),
    },
    past={'路加萨尔古斯': (398, 196, 50), '祖拜尔的姐姐': (566, 168, 35), '祖拜尔': (424, 420, 40)}, era=(398, 122),
    floor={'historian': 692, 'museum': 692, 'exchange': 898, 'loose': 1054}, dais={'historian': (14, 344, 28), 'museum': (450, 812, 28), 'exchange': (408, 766, 30)},
    titles={'historian': '史官家族', 'museum': '法尔贾万达巴德博物馆', 'exchange': '宝石交易所'}, title_at={}, tip=(410, 560, 26.), size=(16, 14, 17), wide_of=.70,
    file=SimpleNamespace(cam=0., d=4.5, crystal=(410, 236, 94), name=(404, 384), posts=(38, 782), bar=436, paper=(66, 754), most=1040, back=.95),
)
VIEWS = {'wide': wide, 'tall': tall}
PEOPLE_ORDER = [*wide.people, *wide.past]
def rows(v, block):
    """台沿那一条在画面第几行到第几行（石台的正面比台面往前伸 1 米）"""
    x0, x1, h = v.dais[block]; y = v.floor[block]; k = EYE / (y + h - v.Y0); d = F * k - 1; at = lambda z: v.Y0 + F * (EYE - z) / d; s = F * k / d; return [v.mid + (x0 - v.mid) * s, at(h * k), v.mid + (x1 - v.mid) * s, at(0)]
