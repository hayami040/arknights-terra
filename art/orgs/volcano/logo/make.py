"""三枚官方标志和邮戳描成矢量，写 site/orgs/volcano/logos.js 和 docs/…/检查/标志_对照.jpg。
用法：art/r.sh art/orgs/volcano/logo/make.py
直边和圆照原图读坐标手写；花体字、椰树这些照原图的明暗等值线描（放大后取半值线，再磨顺），不贴原图像素。"""
import base64, io, json, pathlib, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
P = pathlib.Path(__file__).resolve().parents[4]; REF = P / 'references'; DOC = P / 'docs/次级势力/市长家和风情街'
Z = 12
def load(path, box): return np.asarray(Image.open(REF / path).convert('RGB').crop(box), np.float32)
def axis(im, a, b):
    """每个像素在颜色 a → b 之间走到哪"""
    a, b = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) for c in (a, b)); d = b - a
    return ((im - a) @ d) / (d @ d)
def trace(field, unit, where=None, small=3., sigma=1.0, keep=None, at=.5):
    """等值线 → 顺滑的路径。unit 是一个原图像素等于几个画板单位；where 是只收哪一块（画板单位）；small 是最小面积（原图像素）"""
    up = cv2.resize(field.astype(np.float32), None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC)
    if where is not None:
        m = np.zeros(up.shape, np.uint8); cv2.fillPoly(m, [np.round(np.array(where) / unit * Z).astype(np.int32)], 1); up = np.where(m > 0, up, 0)
    cs, _ = cv2.findContours((up > at).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = ''
    for c in cs:
        if cv2.contourArea(c) < small * Z * Z: continue
        p = c[:, 0].astype(float); n = len(p); s = sigma * Z * .55; k = np.arange(-int(3 * s), int(3 * s) + 1); g = np.exp(-k * k / 2 / s / s); g /= g.sum()
        q = np.stack([np.convolve(np.concatenate([p[-len(k):, i], p[:, i], p[:len(k), i]]), g, 'same')[len(k):-len(k)] for i in (0, 1)], 1)
        q = cv2.approxPolyDP(q.astype(np.float32)[:, None], .10 * Z, True)[:, 0]
        q = (q + .5) / Z * unit
        if keep and not keep(q): continue
        # 拐角不急的地方走曲线，急的留尖
        d = ''; m = len(q)
        for i in range(m):
            a, b, e = q[i - 1], q[i], q[(i + 1) % m]; u, v = b - a, e - b; turn = abs(np.degrees(np.arctan2(u[0] * v[1] - u[1] * v[0], u @ v)))
            s0, s1 = (a + b) / 2, (b + e) / 2
            if i == 0: d += f'M{s0[0]:.1f} {s0[1]:.1f}'
            d += f'L{b[0]:.1f} {b[1]:.1f}L{s1[0]:.1f} {s1[1]:.1f}' if turn > 62 else f'Q{b[0]:.1f} {b[1]:.1f} {s1[0]:.1f} {s1[1]:.1f}'
        out += d + 'Z'
    return out
def rounded(points):
    """带圆角的多边形：[(x, y, 圆角)]"""
    d = ''; n = len(points)
    for i in range(n):
        (ax, ay, _), (bx, by, r), (cx, cy, _) = points[i - 1], points[i], points[(i + 1) % n]
        u, v = np.array([ax - bx, ay - by], float), np.array([cx - bx, cy - by], float); lu, lv = np.hypot(*u), np.hypot(*v); u, v = u / lu, v / lv; t = min(r, lu / 2, lv / 2)
        p, q = np.array([bx, by]) + u * t, np.array([bx, by]) + v * t
        d += f'{"M" if i == 0 else "L"}{p[0]:.1f} {p[1]:.1f}Q{bx} {by} {q[0]:.1f} {q[1]:.1f}'
    return d + 'Z'
E_ = lambda d, fill, extra='': f'<path d="{d}" fill="{fill}" {extra}/>'

# ── 市徽：全是直边 ──
g = np.asarray(Image.open(REF / 'official/logo/Logo_汐斯塔.png').convert('RGBA'), np.float32)[..., 3] / 255
cs, _ = cv2.findContours((cv2.resize(g, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
def straight(c):
    """每条边只有三个方向（平、±60 度）：分段以后用这段的点定这条边在哪，再两两求交点"""
    pts = c[:, 0].astype(float); q = cv2.approxPolyDP(c, 7, True)[:, 0]; idx = [int(np.argmin(((pts - v) ** 2).sum(1))) for v in q]; L = []
    for i in range(len(idx)):
        a, b = idx[i], idx[(i + 1) % len(idx)]; seg = pts[a:b + 1] if b > a else np.concatenate([pts[a:], pts[:b + 1]]); m = len(seg) // 6
        if len(seg) < 14: continue
        v = seg[-1] - seg[0]; t = min((0, 60, 120), key=lambda t: abs((np.degrees(np.arctan2(v[1], v[0])) - t + 90) % 180 - 90)); n = np.array([-np.sin(np.radians(t)), np.cos(np.radians(t))]); d = float(np.median(seg[m:len(seg) - m] @ n))
        if L and L[-1][0] == t: L[-1] = (t, n, (L[-1][2] + d) / 2)
        else: L.append((t, n, d))
    if L[0][0] == L[-1][0]: L.pop()
    return np.array([np.linalg.solve(np.array([L[i - 1][1], L[i][1]]), [L[i - 1][2], L[i][2]]) for i in range(len(L))]) / 4 + .125
city_raw = [straight(c) for c in cs if cv2.contourArea(c) > 900]; allp = np.concatenate(city_raw); c0, c1 = allp.min(0), allp.max(0)
city = ''.join('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q - c0) + 'Z' for q in city_raw); city_box = [round(float(v), 1) for v in (c1 - c0)]

# ── 纯白火山店招：画板 1000×1060，1 个原图像素 = 10 ──
RED, CREAM, TAN, TEAL, YEL, ROSE = '#af4149', '#f8e4cd', '#e0cab0', '#5ea9a6', '#f0b330', '#d98f88'
day, night = (load(f'orgs/volcano/火山旅梦_大厅差分_{k}.png', (34, 598, 134, 704)) for k in ('白日', '夜晚')); sign = (day + night) / 2
light = axis(sign, '#af4149', '#f6dfc6')
script = trace(light, 10, [(362, 668), (420, 640), (560, 668), (610, 628), (680, 640), (700, 690), (830, 730), (835, 805), (900, 850), (905, 925), (740, 950), (350, 950), (268, 860), (280, 805), (420, 790), (372, 740)], small=2.5, sigma=.8)
bar = trace(light, 10, [(208, 180), (324, 180), (326, 560), (208, 560)], small=2.5, sigma=.5)
# 外框：青绿边和里面那道红线都照颜色的等值线描，和花体字一个办法。
# 试过当成圆角菱形去拟合（同心收、四圈各拟合），都会被旁边的边带跑，四边也确实不一样宽
D = lambda q: rounded([(float(x), float(y), float(r_)) for x, y, r_ in q])
green = np.clip((sign[..., 1] - sign[..., 0]) / 72, 0, 1.2)
# 青绿边：四条边上取出青绿的像素，各拟合一条中线，两两求交，画成一样粗的一圈
up = cv2.resize(green, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC); gy, gx = np.where(up > .5); gx, gy = (gx + .5) / Z * 10, (gy + .5) / Z * 10
def middle(*boxes):
    m = np.any([(gx > a) & (gx < c) & (gy > b) & (gy < d) for a, b, c, d in boxes], 0); q = np.stack([gx[m], gy[m]], 1)
    for _ in range(5):
        c = q.mean(0); n = np.linalg.svd(q - c, full_matrices=False)[2][1]; e = np.abs((q - c) @ n); q = q[e < max(12, 2.2 * e.std())]
    return n, float(n @ c)
L4 = [middle((60, 290, 185, 440), (262, 90, 320, 150)), middle((490, 70, 600, 152), (860, 345, 950, 425)), middle((830, 555, 950, 670)), middle((70, 580, 320, 930))]
V4 = [np.linalg.solve(np.array([L4[a][0], L4[b][0]]), [L4[a][1], L4[b][1]]) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]; print('店招外框四个角', [v.round(0).tolist() for v in V4])
HULL = D([(*v, k) for v, k in zip(V4, (118, 178, 134, 104))])
crimson = 1 - axis(sign, '#af4149', '#f3dcc4'); crimson = np.where(green > .3, 0, crimson)
frame = trace(crimson, 10, [(318, 166), (318, 130), (370, 80), (470, 80), (540, 150), (540, 166)], small=2, sigma=1., at=.5) + trace(crimson, 10, [(745, 325), (790, 325), (960, 420), (965, 560), (850, 650), (780, 700), (700, 700), (680, 660), (860, 560), (890, 480), (860, 420)], small=2, sigma=1., at=.5)
rays = ''.join(f'<path d="M0 -22L17 -72Q0 -86 -17 -72Z" transform="rotate({a})"/>' for a in range(0, 360, 45))
sign_body = '<circle cx="765" cy="205" r="121" fill="%s"/>' % TEAL + E_(HULL, CREAM, f'stroke="{TEAL}" stroke-width="20"') \
 + ''.join(E_(d, TAN) for d in ('M398 282L492 374 456 426 354 346Z', 'M470 428L546 468 530 576 494 602 400 546Z', 'M336 488L386 540 336 580Z', 'M660 384L762 446 716 544 614 490Z', 'M806 398L894 448 884 516 766 450Z', 'M690 570L746 602 690 668 606 646Z', 'M368 210L336 190V350L352 340Z', 'M330 150Q360 118 400 118 440 118 486 160Z')) \
 + E_(frame, RED) \
 + E_('M336 168H206Q190 168 190 186V290L204 306V336L92 474Q76 500 92 524L290 786 336 800Z', RED) \
 + '<g transform="translate(765 205)"><circle r="107" fill="%s"/><g fill="#fbeee0">%s</g></g>' % (YEL, rays) \
 + E_('M336 166H804L609 410 601 700H532L528 410 336 190Z', CREAM) + E_('M352 186H790L603 404 592 420V428L596 404 772 194H374L540 404 546 428V420L532 404Z', RED) \
 + E_('M372 186H636L630 216H396Z', ROSE) + E_('M404 236H738L612 398H530Z', RED) + E_('M686 282L696 290 628 366 618 362Z', CREAM) + E_('M546 420H558V690H546ZM583 420H594V690H583Z', '#dfa9a2') \
 + E_(bar, CREAM)
word = lambda w: f'<g stroke="{RED}" stroke-width="{w}" stroke-linejoin="round">' + ''.join(f'<path d="{script}" fill="{RED}" transform="translate({x} {y})"/>' for x, y in ((0, 0), (8, 8), (16, 16), (24, 24))) + '</g>' + E_(script, CREAM)
SIGN = dict(box=[0, 0, 1000, 1000], body=sign_body + word(34))
SIGN_S = dict(box=[0, 0, 1000, 1000], body='<circle cx="765" cy="205" r="140" fill="%s"/>' % TEAL + E_(HULL, CREAM, f'stroke="{TEAL}" stroke-width="44"') + E_('M330 168V830L92 524Q76 500 92 474Z', RED) + '<circle cx="765" cy="205" r="104" fill="%s"/>' % YEL + E_('M300 170H850L618 470V730H730V800H440V730H552V470Z', CREAM) + E_('M340 200H806L600 456V750H690V790H470V750H560V456Z', RED))

# ── 风情街圆章：画板 1248，1 个原图像素 = 8 ──
RING, PINK, SAND, LINE, PANEL = '#cf364c', '#e6909f', '#ded4c1', '#1c1512', '#dacdc6'
st = load('near/siesta/活动预告_火山旅梦2024_02.jpg', (424, 16, 580, 172)); lum = st @ np.array([.3, .59, .11], np.float32) / 255
dark = np.clip(1 - lum / .42, 0, 1.2)
palm = trace(dark, 8, [(50, 290), (290, 290), (470, 330), (475, 520), (370, 545), (300, 480), (245, 470), (215, 670), (90, 640), (50, 520)], small=1.5, sigma=.28, at=.42)
ground = trace(dark, 8, [(20, 880), (165, 880), (165, 935), (300, 940), (450, 960), (820, 960), (980, 960), (1110, 990), (1110, 1130), (560, 1120), (560, 1040), (300, 990), (20, 930)], small=1.2, sigma=.45, at=.5) + trace(dark, 8, [(1040, 880), (1150, 880), (1150, 920), (1040, 925)], small=1, sigma=.4, at=.45)
pink = axis(st, RING, '#ea9dab'); r2 = np.hypot(*(np.mgrid[:156, :156] - 596 / 8 + .5)); pink = np.where((r2 > 52.5) & (r2 < 66), pink, 0)
openw = trace(pink, 8, [(280, 90), (680, 90), (640, 200), (600, 200), (300, 265)], small=3, sigma=.5) + trace(pink, 8, [(830, 190), (905, 190), (905, 235), (830, 250)], small=2, sigma=.5) + trace(pink, 8, [(90, 560), (185, 560), (200, 760), (90, 760)], small=3, sigma=.5) + trace(pink, 8, [(300, 985), (600, 1010), (600, 1110), (300, 1090)], small=3, sigma=.5) + trace(pink, 8, [(120, 340), (210, 340), (200, 410), (120, 420)], small=2, sigma=.5)
redness = np.clip((st[..., 0] - st[..., 1]) / 150, 0, 1.2)
name = trace(redness, 8, [(612, 330), (1014, 330), (1014, 432), (640, 462), (612, 440)], small=1.5, sigma=.5, at=.5)
GLYPH = dict(S='M8 1.500Q6.500 0 4 0 .5 0 .5 2.800T4 5 7.800 7.400 4 10 0 8.300', T='M0 0H8M4 0V10', R='M.5 10V0H5Q7.500 0 7.500 2.700T5 5.400H.5M4.500 5.400L8 10', E='M7.500 0H.5V10H7.500M.5 5H6', M='M.5 10V0L4 6 7.500 0V10')
GLYPH.update({'2': 'M.5 2.500Q.8 0 4 0T7.500 2.700Q7.500 4.500 .5 10H8', '0': 'M4 0Q8 0 8 5T4 10 0 5 4 0Z', '+': 'M4 3V8M1.500 5.500H6.500', ' ': ''})
def letters(text, x, y, w, h, tilt, weight): k = len(text); a = w / (k * 10.6); return f'<g transform="matrix({a:.3f} {tilt * a:.4f} 0 {h / 10:.3f} {x} {y})" fill="none" stroke="#c4151c" stroke-width="{weight}">' + ''.join(f'<path d="{GLYPH[c]}" transform="translate({i * 10.6:.1f} 0)"/>' for i, c in enumerate(text)) + '</g>'
def ink(d, fill=PANEL, w=8): return E_(d, fill, f'stroke="{LINE}" stroke-width="{w}" stroke-linejoin="round"')
roof = ink('M212 690L548 654 750 654 1022 716V748L670 706 212 720Z', PANEL, 5) + ink('M548 654V690M750 654V690', 'none', 5)
STREET = dict(box=[28, 28, 1136, 1136], body=f'<circle cx="596" cy="596" r="541" fill="{RING}"/><circle cx="596" cy="596" r="407" fill="{SAND}"/>' + E_(openw, PINK) + '<circle cx="334" cy="418" r="90" fill="#c93a31"/>'
 + ink('M652 640H750V680H652ZM652 540H750V566H652Z', SAND, 6) + ink('M990 660H1050V760H990Z', PANEL, 7)
 + ink('M652 268V244H678V222H728V244H756V262', PANEL, 7) + E_('M700 60L714 128 790 124 728 158 756 220 702 180 648 220 676 156 612 122 688 130Z', LINE) + E_('M701 96L708 138 750 136 716 158 732 196 702 170 670 196 688 154 650 134 692 138Z', '#e9ddd6')
 + ink('M440 342L554 254 562 296 960 222Q1084 210 1100 318L1046 772 1004 760 1044 300 1022 280 578 354 562 388Z', PANEL, 8)
 + ink(rounded([(578, 354, 6), (1052, 268, 40), (1030, 548, 40), (612, 530, 40)]), PANEL, 8) + E_('M1030 276Q1056 280 1054 306L1034 520Q1030 550 1000 550 1022 540 1024 510L1036 310Q1038 288 1030 276Z', LINE)
 + ink('M632 562L1038 572V664L632 622Z', PANEL, 8) + E_('M1022 572H1042V668L1022 662Z', LINE) + E_(name, '#c4151c') + letters('STREET', 704, 494, 190, 34, -.02, 2.4) + letters('+200 METERS', 666, 586, 312, 32, .045, 2.6) + E_('M676 456L681 466 691 466 683 473 686 483 676 477 666 483 669 473 661 466 671 466ZM926 446L931 456 941 456 933 463 936 473 926 467 916 473 919 463 911 456 921 456Z', '#c4151c')
 + ink('M244 476Q312 560 328 678H352Q338 552 266 470Z', '#efe4db', 7) + E_(palm, LINE)
 + roof + ink('M156 742L668 696 1088 768V784L668 738 156 772Z', PANEL, 8) + E_('M190 772L668 736 1088 784 1024 788 668 772 190 782Z', LINE) + ink('M670 698V738', 'none', 7)
 + ink('M188 780L560 776H750L1024 786V894L668 958 188 906Z', PANEL, 7) + E_('M560 780H750V812H560Z', '#a79a94')
 + E_('M272 826H300V888H280ZM312 822H346V888H312ZM352 822H384V890H352ZM404 824H448V838H404ZM404 852H448V910H404Z', LINE) + ink('M536 818H766L748 836H728V940H572V836H550Z', '#b9aca6', 6) + E_('M586 848H714V936H586Z', LINE) + E_('M604 860L586 884M622 860L588 900M714 860L690 890M714 884L696 908M650 848V936M586 892H714', 'none', f'stroke="{PANEL}" stroke-width="7"')
 + E_(rounded([(806, 812, 40), (966, 812, 40), (966, 894, 40), (806, 894, 40)]), LINE, 'stroke="#8d817b" stroke-width="9"') + E_('M870 818V890M922 818V890', 'none', f'stroke="{PANEL}" stroke-width="7"')
 + E_(ground, LINE) + ink('M166 902L670 980 1044 894V914L670 1000 166 926Z', PANEL, 7)
 + ink('M236 808Q276 846 290 930 300 1010 286 1052H258Q226 1000 218 900 216 846 236 808Z', '#ece2da', 7) + E_('M218 886L248 868 288 896V914L248 886 218 904Z', LINE))
STREET_S = dict(box=[28, 28, 1136, 1136], body=f'<circle cx="596" cy="596" r="560" fill="{RING}"/><circle cx="596" cy="596" r="430" fill="{SAND}"/><circle cx="350" cy="420" r="110" fill="#c93a31"/>' + E_('M410 360L570 230V290L980 215Q1100 215 1100 330L1050 770H960V560L600 530 570 420Z', '#efe4db', f'stroke="{LINE}" stroke-width="26" stroke-linejoin="round"') + E_('M660 380L1000 320V370L660 430ZM670 470H940V505H670Z', '#c4151c') + E_(palm, LINE, f'stroke="{LINE}" stroke-width="16"') + E_('M290 470L370 700H330L250 480Z', LINE) + E_('M140 740L668 680 1100 770V820H140Z', LINE) + E_('M190 820H1030V900L670 970 190 910Z', '#efe4db', f'stroke="{LINE}" stroke-width="22"') + E_('M260 835H440V900H260ZM580 835H730V930H580ZM810 835H960V890H810Z', LINE))

# ── 邮戳：嘉年华 2:48.6，画板单位随意，照比例 ──
wave = ''.join(f'M{x} {y}q11 -9 22 0t22 0 22 0 22 0' for x, y in ((86, 22), (92, 37), (93, 52), (88, 67)))
POST = dict(box=[0, 0, 184, 90], body='<g fill="none" stroke="currentColor"><circle cx="45" cy="45" r="42" stroke-width="2.6"/><circle cx="45" cy="45" r="35" stroke-width="1.5" stroke-dasharray="32 5"/><path d="%s" stroke-width="2.4" stroke-linecap="round"/></g>' % wave
 + '<g fill="none" stroke="currentColor" stroke-width="3" transform="translate(45 45) rotate(-24) scale(.86)"><path d="M-24 7V-7H-18Q-13 -7 -13 -2.500T-18 2H-24M-27 7H-20.500M-27 -7H-23M14 -7H27M20.500 -7V7M17 7H24M14.500 -8.500V-3M26.500 -8.500V-3"/><circle cx="-4" cy="0" r="6.300"/><path d="M12 -5Q10 -7.500 6.500 -7 3 -6.500 3.500 -3.500 4 -.8 8 0 12 1 11.500 4 11 7 7 7 3.500 7 2.500 4"/></g><g fill="currentColor"><path d="M45 13.500l1.200 2.700 2.800.3-2.100 1.900.6 2.800-2.500-1.400-2.500 1.400.6-2.800-2.100-1.900 2.800-.3zM13.500 53l1.200 2.700 2.800.3-2.100 1.900.6 2.800-2.500-1.400-2.500 1.400.6-2.800-2.100-1.900 2.800-.3zM77 30l1.200 2.700 2.800.3-2.100 1.900.6 2.800-2.500-1.400-2.500 1.400.6-2.800-2.100-1.900 2.800-.3z"/></g>')
CITY = dict(box=[0, 0, *city_box], body=f'<path d="{city}" fill="currentColor" fill-rule="evenodd"/>')
def svg(m, size=None, colour='#fff'): b = m['box']; return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]} {b[1]} {b[2]} {b[3]}" color="{colour}"' + (f' width="{size[0]}" height="{size[1]}"' if size else '') + f'>{m["body"]}</svg>'

(P / 'site/orgs/volcano').mkdir(parents=True, exist_ok=True)
(P / 'site/orgs/volcano/logos.js').write_text('// 官方标志描成的矢量，art/orgs/volcano/logo/make.py 写的，不手改。\n// city 市徽，bar 纯白火山店招，street 风情街圆章，post 邮戳；barSmall、streetSmall 是 30 像素以下用的，去掉小字\n// 每枚是 { box: viewBox 的四个数, body: 里面的图形 }\nexport const LOGOS = ' + json.dumps(dict(city=CITY, bar=SIGN, barSmall=SIGN_S, street=STREET, streetSmall=STREET_S, post=POST), ensure_ascii=False, indent=1) + '\n')

# ── 对照：左原图，中矢量画成同样大小，右两边的轮廓叠在一起 ──
def draw(m, box, w, h, bg, colour='#fff'):
    body = f'<body style="margin:0;background:{bg}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{box[0]} {box[1]} {box[2]} {box[3]}" width="{w}" height="{h}" color="{colour}" style="display:block">{m["body"]}</svg>'
    t = DOC / '_tmp'; t.mkdir(exist_ok=True); (t / 'm.html').write_text(body)
    subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', f'--user-data-dir=/tmp/volcano-logo-chrome', '--disable-component-update', '--disable-background-networking', '--hide-scrollbars', f'--window-size={max(w, 500)},{h}', f'--screenshot={t / "m.png"}', f'file://{t / "m.html"}'], capture_output=True)
    return np.asarray(Image.open(t / 'm.png').convert('RGB').crop((0, 0, w, h)), np.float32)
def edges(im, k):
    b = cv2.GaussianBlur(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8), (0, 0), k * .6)
    e = [cv2.Canny(b[..., c], 22, 55) for c in range(3)]          # 三个颜色各找一遍：青绿和紫底一样亮，只看明暗会漏掉外框
    return np.any(e, 0)
rowsout = []; f = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 22)
logo = np.asarray(Image.open(REF / 'official/logo/Logo_汐斯塔.png').convert('RGBA').crop((int(c0[0]) - 6, int(c0[1]) - 6, int(c1[0]) + 8, int(c1[1]) + 8)), np.float32); logo = logo[..., :3] * logo[..., 3:] / 255 + np.array([42, 107, 103]) * (1 - logo[..., 3:] / 255)
big = Image.open(REF / 'orgs/volcano/pv/嘉年华_大图_人物卡_纸盒墙_邮戳.jpg').convert('RGB'); po = np.asarray(big.crop((2074, 1088, 2236, 1208)), np.float32)
for name_, im, m, box, bg, k, col in [('市徽', logo, CITY, (int(c0[0]) - 6 - c0[0], int(c0[1]) - 6 - c0[1], logo.shape[1], logo.shape[0]), '#2a6b67', 2, '#fff'), ('纯白火山店招（两张大厅图取平均）', sign, SIGN, (0, 0, 1000, 1060), '#6b5a70', 7, '#fff'), ('风情街圆章', st, STREET, (0, 0, 1248, 1248), '#f3dfc7', 5, '#fff')]:
    h, w = im.shape[:2]; v = draw(m, box, w * k, h * k, bg, col); vs = cv2.resize(v, (w, h), interpolation=cv2.INTER_AREA)
    ea, eb = edges(im, k), edges(vs, k); inside = np.any(np.abs(vs - np.array([int(bg[i:i + 2], 16) for i in (1, 3, 5)])) > 14, -1).astype(np.uint8); inside = cv2.resize(cv2.dilate(inside, np.ones((3, 3))), (w * k, h * k)) > 0
    dist = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 5) / k; d = dist[eb & inside]; [print('   ', n, round(float(np.percentile(dist[eb & inside & w_], 95)), 2)) for n, w_ in ()]; print(name_, '矢量边离原图边，像素：中位 %.2f，九成 %.2f，九成五 %.2f' % tuple(np.percentile(d, (50, 90, 95))))
    over = np.full((h * k, w * k, 3), 255, np.uint8); over[cv2.dilate(ea.astype(np.uint8), np.ones((2, 2))) > 0] = (60, 140, 230); over[cv2.dilate(eb.astype(np.uint8), np.ones((2, 2))) > 0] = (220, 40, 40)
    r = [Image.fromarray(cv2.resize(im, (w * k, h * k), interpolation=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8)), Image.fromarray(v.astype(np.uint8)), Image.fromarray(over)]; rowsout.append((f'{name_}：原图放大 {k} 倍　矢量　轮廓叠在一起（蓝原图，红矢量）　离原图边九成五在 {np.percentile(d, 95):.1f} 个原图像素以内', [x.resize((620, round(620 * x.height / x.width)), 3) for x in r]))
r = [Image.fromarray(cv2.resize(po, None, fx=3.8, fy=3.8, interpolation=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8)).resize((620, 459)), Image.fromarray(draw(POST, (-20, -25, 224, 140), 620, 388, '#fff6e6', '#6b5048').astype(np.uint8))]; rowsout.append(('邮戳：片子截图　矢量（照样子画，片子里太小，没有逐边量）', r))
S = Image.new('RGB', (1920, sum(44 + max(x.height for x in r) + 16 for _, r in rowsout)), 'white'); d = ImageDraw.Draw(S); y = 0
for t, r in rowsout:
    d.text((10, y + 10), t, font=f, fill=(20, 20, 20)); y += 44
    for i, x in enumerate(r): S.paste(x, (10 + i * 640, y))
    y += max(x.height for x in r) + 16
S.save(DOC / '检查/标志_对照.jpg', quality=92)
