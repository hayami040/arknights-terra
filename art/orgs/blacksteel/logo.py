"""黑钢的 BS 徽记、BLACKSTEEL 字标、黄带上的人字和 X：照官方图手描成矢量，写 site/orgs/blacksteel/logos.js 和 badge.svg，再和原图叠着比。
原图 references/orgs/blacksteel/Logo_黑钢国际.png（510 见方）。用法：art/r.sh art/orgs/blacksteel/logo.py"""
import pathlib, numpy as np, cv2
P = pathlib.Path(__file__).resolve().parents[3]; K = .5522847498
def f(v): s = f'{v:.2f}'.rstrip('0').rstrip('.'); return '0' if s == '-0' else s
class Pen:
    """记路径：M L C，坐标是原图像素"""
    def __init__(s): s.c = []
    def m(s, *p): s.c.append([('M', p)]); return s
    def l(s, *P):
        for i in range(0, len(P), 2): s.c[-1].append(('L', P[i:i+2]))
        return s
    def q(s, x, y, how):
        """四分之一椭圆到 (x,y)；how='h' 出发时走水平"""
        a, b = s.c[-1][-1][1][-2:]; s.c[-1].append(('C', (a+(x-a)*K, b, x, y-(y-b)*K, x, y) if how == 'h' else (a, b+(y-b)*K, x-(x-a)*K, y, x, y))); return s
    def arc(s, cx, cy, rx, ry, a0, a1):
        """椭圆弧，角度制，y 向下"""
        n = max(1, int(np.ceil(abs(a1-a0)/60))); d = np.radians(a1-a0)/n; k = 4/3*np.tan(d/4)
        for i in range(n):
            u, v = np.radians(a0)+d*i, np.radians(a0)+d*(i+1); s.c[-1].append(('C', (cx+rx*(np.cos(u)-k*np.sin(u)), cy+ry*(np.sin(u)+k*np.cos(u)), cx+rx*(np.cos(v)+k*np.sin(v)), cy+ry*(np.sin(v)-k*np.cos(v)), cx+rx*np.cos(v), cy+ry*np.sin(v))))
        return s
    def d(s, dx=0, dy=0): return ''.join(''.join(t+' '.join(f(v+(dy if i % 2 else dx)) for i, v in enumerate(p)) for t, p in c)+'Z' for c in s.c)
    def poly(s, k=1):
        o = []
        for c in s.c:
            pts = []
            for t, p in c:
                if t == 'C':
                    a = np.array(pts[-1]); b, e, g = np.array(p).reshape(3, 2)
                    for u in np.linspace(0, 1, 25)[1:]: pts.append(tuple((1-u)**3*a+3*u*(1-u)**2*b+3*u*u*(1-u)*e+u**3*g))
                else: pts.append(tuple(p))
            o.append(np.array(pts)*k)
        return o
def mark():
    p = Pen(); L, R, t, a, b, u, v, z = 40, 468, 96.6, 132.75, 309.6, 147.55, 294.7, 346
    p.m(L, t).l(R, t, R, a, L, a); p.m(L, b).l(R, b, R, z, L, z)
    s1, s2, s3, s4 = 184.8, 202.5, 240, 257.5; m1, m2 = (u+s3)/2, (s2+v)/2; rx, ry = 48.2, (s3-u)/2; bx = 250.2-rx
    an = np.degrees(np.arcsin(((u+v)/2-m1)/ry))
    p.m(L, u).l(bx, u).arc(bx, m1, rx, ry, -90, an).arc(bx, m2, rx, ry, -an, 90).l(L, v)
    r = (s2-s1)/2
    for y0, y1 in ((s1, s2), (s3, s4)): p.m(96.3, y0).l(96.3, y1, 184.2-r, y1).arc(184.2-r, (y0+y1)/2, r, r, 90, -90)          # 两个孔
    lx, rx2 = 257.8+rx, R-rx
    p.m(R, u).l(R, s1, 323.8+r, s1).arc(323.8+r, (s1+s2)/2, r, r, -90, -270).l(rx2, s2).arc(rx2, m2, rx, ry, -90, 90).l(257.8, v, 257.8, s4, 402.3-r, s4).arc(402.3-r, (s3+s4)/2, r, r, 90, -90).l(lx, s3).arc(lx, m1, rx, ry, 90, 270)
    return p
def word():
    p = Pen(); X = lambda x: 40+x/8; Y = lambda y: 360+y/8
    def m(*a): p.m(X(a[0]), Y(a[1]))
    def l(*a): p.l(*[(Y if i % 2 else X)(v) for i, v in enumerate(a)])
    def arc(cx, cy, rx, ry, a, b): p.arc(X(cx), Y(cy), rx/8, ry/8, a, b)
    T, B, a, b, c, d = 77, 306, 137, 164, 221, 249
    m(71, T); l(330, T); arc(330, 150, 73, 73, -90, 36); arc(330, 236, 73, 73, -36, 10); l(403, d, 413, d, 413, T, 500, T, 500, d, 681, d, 653, B, 71, B)          # B 和 L 底下连着
    for y0, y1 in ((a, b), (223, d)): m(160, y0); l(160, y1, 284, y1); arc(284, (y0+y1)/2, 13, (y1-y0)/2, 90, -90)
    m(798, T); l(895, T, 1029, B, 666, B); m(847, 153); l(790, d, 905, d)
    m(1090, T); l(1344, T, 1344, a, 1134, a); arc(1134, 152, 16, 15, -90, -180); l(1118, 234); arc(1134, 234, 16, 15, 180, 90); l(1360, d, 1360, T, 1448, T, 1448, 171, 1590, T, 1677, T, 1543, 168, 1680, B, 1590, B, 1487, 205, 1448, 231, 1448, B, 1090, B); arc(1090, 232, 74, 74, 90, 180); l(1016, 151); arc(1090, 151, 74, 74, 180, 270)
    o = 1680; m(o+130, T); l(o+374, T, o+374, a, o+160, a); arc(o+160, (a+b)/2, 13, (b-a)/2, -90, -270); l(o+300, b); arc(o+300, 235, 74, 71, -90, 90); l(o+17, B, o-40, d, o+258, d); arc(o+258, (c+d)/2, 13, (d-c)/2, 90, -90); l(o+122, c); arc(o+122, 149, 80, 72, 90, 270)
    m(o+387, T); l(o+719, T, o+719, a, o+603, a, o+603, B, o+500, B, o+500, a, o+387, a)
    m(o+728, T); l(o+1060, T, o+1060, a, o+832, a, o+832, b, o+1060, b, o+1060, c, o+832, c, o+832, d, o+1060, d, o+1060, B, o+728, B)
    for y0, y1 in ((T, a), (b, c), (d, B)): m(o+1072, y0); l(o+1402, y0, o+1402, y1, o+1072, y1)
    m(o+1413, T); l(o+1518, T, o+1518, d, o+1745, d, o+1745, B, o+1413, B)
    return p
def band():
    """黄带上的图形：带宽算 100，y 从人字顶往下。照 活动预告_不义之财_04.jpg 左边那条（带宽 155 像素，放大 8 倍量）"""
    q = Pen(); y = lambda v: (v-905)/1.55
    q.m(8, y(905)).l(50, y(985), 92, y(905), 92, y(965), 50, y(1048), 8, y(965))
    q.m(8, y(1030)).l(50, y(1140), 92, y(1030), 92, y(1090), 62, y(1200), 92, y(1310), 92, y(1375), 50, y(1262), 8, y(1375), 8, y(1310), 38, y(1200), 8, y(1090))
    return q
def draw(p, k=8, n=510):
    im = np.zeros((n*k, n*k), np.uint8); cv2.fillPoly(im, [np.round(c*k*16).astype(np.int32) for c in p.poly()], 255, cv2.LINE_AA, 4); return im
if __name__ == '__main__':
    M, W, S = mark(), word(), band(); raw = cv2.imdecode(np.fromfile(P/'references/orgs/blacksteel/Logo_黑钢国际.png', np.uint8), -1).astype(float); T = (raw[..., :3].mean(-1)*raw[..., 3]/255).astype(np.uint8)
    # 像素中心在 +.5：放大时按中心对齐
    k = 8; big = cv2.resize(T, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); mine = draw(M, k) | draw(W, k); g = np.ones((3, 3), np.uint8)
    for n, y0, y1 in (('徽记', 90, 352), ('字标', 362, 405)):
        a, b = (big[y0*k:y1*k] > 127).astype(np.uint8), (mine[y0*k:y1*k] > 127).astype(np.uint8); ea, eb = cv2.morphologyEx(a, 3 if 0 else cv2.MORPH_GRADIENT, g), cv2.morphologyEx(b, cv2.MORPH_GRADIENT, g)
        u, v = (cv2.distanceTransform(1-ea, 2, 5)/k)[eb > 0], (cv2.distanceTransform(1-eb, 2, 5)/k)[ea > 0]; print(n, '矢量到原图 平均 %.2f 最大 %.2f；原图到矢量 平均 %.2f 最大 %.2f（原图像素）' % (u.mean(), u.max(), v.mean(), v.max()))
    # 三列：原图、矢量、叠着看（红=只有原图，蓝=只有矢量）
    o = np.full((big.shape[0], big.shape[1], 3), 255, np.uint8); a, b = big > 127, mine > 127; o[a & b] = 40; o[a & ~b] = (40, 40, 230); o[b & ~a] = (230, 90, 30)
    sh = lambda i, y0, y1, w: cv2.resize(i[y0*k:y1*k, 30*k:478*k], (w, round(w*(y1-y0)/448)), interpolation=cv2.INTER_AREA)
    c3 = lambda i: cv2.cvtColor(255-i, cv2.COLOR_GRAY2BGR); w = 900; rows = [np.vstack([sh(i, 90, 352, w), np.full((20, w, 3), 255, np.uint8), sh(i, 362, 405, w)]) for i in (c3(big), c3(mine), o)]
    st = cv2.imdecode(np.fromfile(P/'references/orgs/blacksteel/活动预告_不义之财_04.jpg', np.uint8), 1)[375:500, 455:500]; st = cv2.resize(st, None, fx=5, fy=5, interpolation=cv2.INTER_CUBIC); b = np.full((st.shape[0], 225, 3), (113, 234, 243), np.uint8)
    cv2.fillPoly(b, [np.round((c*np.array([1.94*.5, .97])+np.array([48-22, 40]))*16).astype(np.int32) for c in S.poly()], (21, 21, 20), cv2.LINE_AA, 4)
    top = np.hstack(rows); foot = np.full((st.shape[0]+20, top.shape[1], 3), 255, np.uint8); foot[20:, :225] = st; foot[20:, 245:470] = b
    # 黄带上的字转成横的，和描的字标上下排着比：是不是同一个字标
    tape = cv2.imdecode(np.fromfile(P/'references/orgs/blacksteel/活动预告_不义之财_04.jpg', np.uint8), 1)[432:500, 463:484]; tape = cv2.resize(cv2.rotate(tape, cv2.ROTATE_90_CLOCKWISE), (1088, 336), interpolation=cv2.INTER_CUBIC); foot[20:356, 520:1608] = tape
    q = np.full((120, 1088, 3), (113, 234, 243), np.uint8); cv2.fillPoly(q, [np.round(((c-np.array([48.88, 369.63]))*2.37+np.array([58, 12]))*16).astype(np.int32) for c in W.poly()], (21, 21, 20), cv2.LINE_AA, 4); foot[372:492, 520:1608] = q
    out = np.vstack([top, foot]); cv2.imencode('.jpg', out, [1, 90])[1].tofile(P/'docs/次级势力/黑钢国际/检查/标志_对照.jpg')
    y = S.c[0][0][1][1]; js = f'''// 黑钢的 BS 徽记、BLACKSTEEL 字标、黄带上的人字和 X。照官方图手描的填充路径，颜色由外面给，fill-rule 用 evenodd。
// 由 art/orgs/blacksteel/logo.py 写出，不手改。徽记、字标的单位是原图像素；黄带的图形按带宽 100 算。

export const MARK = {{ viewBox: [0, 0, 428, 249.4], d: '{M.d(-40, -96.6)}' }}
export const WORD = {{ viewBox: [0, 0, {f(W_:=(1680+1745-71)/8)}, 28.63], d: '{W.d(-48.88, -369.63)}' }}
export const BAND = {{ viewBox: [0, 0, 100, {f((1375-905)/1.55)}], d: '{S.d()}' }}
'''
    D = P/'site/orgs/blacksteel'; (D/'logos.js').write_text(js)
    (D/'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 249.4" fill="#f3ecd8" fill-rule="evenodd"><path d="{M.d(-40, -96.6)}"/></svg>\n')
