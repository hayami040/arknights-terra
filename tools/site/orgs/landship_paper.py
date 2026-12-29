"""档案夹的料子，全是算出来的，没有用官方图的像素。照《离解复合》PV 的夹子（references/orgs/landship/pv/离解复合PV_大图_合着和摊开的文件夹.jpg）。
分两层存，网页里叠起来：细的纤维是能平铺的小图（两倍屏也清楚），大的明暗（折痕、压痕、手摸旧的、一侧来的光）是整张的灰图，用 hard-light 叠上去，五成灰等于不变。
art/r.sh tools/site/orgs/landship_paper.py [只出哪几样…]      写 site/orgs/landship/img/file-*.webp
  kraft 牛皮纸纤维  cover、inside、board 封面外面、内侧、底板的明暗  edge 磨白起毛的边  paper 白纸纤维  sheet 白纸的起伏  ink 吃墨不匀  lift 照片翘起的影子
回形针和笔是渲出来的，见 art/orgs/landship/file_metal.py。光都从左上来。"""
import math, pathlib, sys
import cv2, numpy as np
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parents[3]/'site/orgs/landship/img'
step = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)).astype(np.float32)
G = lambda a, s: cv2.GaussianBlur(np.float32(a), (0, 0), s)
unit = lambda a: (a-a.mean())/a.std()
hexc = lambda s: np.float32([int(s[i:i+2], 16) for i in (1, 3, 5)])/255
def save(name, a, q, **k): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(OUT/f'file-{name}.webp', quality=q, method=6, **k); print(name, a.shape, (OUT/f'file-{name}.webp').stat().st_size//1024, 'KB')
def wrap(a, sx, sy=None):
    """能平铺的模糊"""
    h, w = a.shape; p = int(max(sx, sy or sx)*4)+2; b = np.pad(a, ((p % h if p < h else h-1,)*2, (p % w if p < w else w-1,)*2), 'wrap'); y, x = (b.shape[0]-h)//2, (b.shape[1]-w)//2; return cv2.GaussianBlur(b, (0, 0), sigmaX=sx, sigmaY=sy or sx)[y:y+h, x:x+w]
def cloud(h, w, size, seed, o=4, gain=.55, sx=1.):
    r = np.random.default_rng(seed); t = np.zeros((h, w), np.float32); a = 1.
    for _ in range(o): t += a*cv2.resize(r.normal(size=(max(4, int(h/size)+3), max(4, int(w/size/sx)+3))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); size = max(size/2, 1.01); a *= gain
    return t/t.std()
def hairs(N, count, long, seed, lean=.5, curl=.35):
    """一根根纤维，绕着边接得上"""
    q = np.random.default_rng(seed); m = np.zeros((N, N), np.float32)
    for _ in range(count):
        x, y = q.uniform(0, N, 2); a = q.normal(0, lean); l = q.uniform(.3, 1)**1.5*long; b = q.normal(0, curl); v = float(q.uniform(.25, 1)); p = np.array([[x+l*t*np.cos(a+b*t), y+l*t*np.sin(a+b*t)] for t in np.linspace(0, 1, 8)])
        for dx in (-N, 0, N):
            for dy in (-N, 0, N):
                s = p+[dx, dy]
                if s.max(0).min() > -4 and s.min(0).max() < N+4: cv2.polylines(m, [np.round(s*16).astype(np.int32)], False, v, 1, cv2.LINE_AA, 4)
    return m

# ---------- 平铺的细纹 ----------
def kraft(N=840):
    r = np.random.default_rng(12); g = lambda: r.normal(size=(N, N)).astype(np.float32)
    pale, dark, deep = hairs(N, 6200, 34, 4, .95, .7), hairs(N, 4200, 30, 3, .95, .7), hairs(N, 150, 22, 5, 1.8, 1.)          # 浅的、深的、几根没打散的木屑
    H = .9*wrap(pale, .6)-.7*wrap(dark, .6)+.10*unit(wrap(g(), 5, .9))+.30*unit(wrap(g(), 1.1)); gx = np.roll(H, -1, 1)-np.roll(H, 1, 1); gy = np.roll(H, -1, 0)-np.roll(H, 1, 0); lit = -(gx*.55+gy*.75)          # 纤维是鼓起来的，左上来的光
    L = 1+.024*unit(lit)+.030*pale-.046*dark-.20*wrap(deep, .5)+.010*unit(wrap(g(), 26))+.013*unit(wrap(g(), 4.5, 3))+.008*unit(wrap(g(), .7))
    save('kraft', hexc('#c1b092')*(1+(L[..., None]-1)*np.float32([1, 1.05, 1.18])), 80)
def paper(N=640):
    r = np.random.default_rng(8); g = lambda: r.normal(size=(N, N)).astype(np.float32); f = hairs(N, 900, 26, 9, 3.1, 1.2)
    L = 1+.0020*unit(wrap(g(), 11))+.0026*unit(wrap(g(), 3))+.0056*unit(wrap(g(), .9))-.012*wrap(f, .6)
    save('paper', hexc('#f4f2ec')*(1+(L[..., None]-1)*np.float32([1, 1, 1.15])), 84)

# ---------- 整张的明暗 ----------
def creases(h, w, items, seed):
    """软折：两边各是一个斜面，在线上转向，离开一段就平了。items：(x, y, 朝哪边, 多长, 斜面多宽, 多陡)，像素"""
    T, line = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); wx, wy = cloud(h, w, 300, seed, 2)*4, cloud(h, w, 300, seed+1, 2)*4; yy, xx = np.mgrid[:h, :w].astype(np.float32); fade = cloud(h, w, 110, seed+2, 2)
    for x, y, a, L, R, A in items:
        u, v = xx+wx-x, yy+wy-y; along = u*math.cos(a)+v*math.sin(a); d = np.sqrt((-u*math.sin(a)+v*math.cos(a))**2+1.2); win = step(1, .25, np.abs(along)/(L/2))*(1-.5*step(.4, -1.4, fade)); T += A*R*np.exp(-d/R)*win; line += np.exp(-(d/1.7)**2)*win*min(1, abs(A)*5)
    return T, np.clip(line, 0, 1)
def lit(T, k): gx, gy = cv2.Sobel(T, cv2.CV_32F, 1, 0, ksize=3)/8, cv2.Sobel(T, cv2.CV_32F, 0, 1, ksize=3)/8; return np.clip(-(gx*.62+gy*.78)*k, -1, 1)
def card(name, W, H, spine, items, hands, seed, k=2., q=90, fall=(.10, .06)):
    """一面卡纸。spine 书脊在 l 还是 r；hands 手摸黑的地方 (x, y, 半径, 多深)，按比例；fall 光从左上往右下掉多少"""
    w, h = round(W*k), round(H*k); yy, xx = np.mgrid[:h, :w].astype(np.float32); X, Y = xx/k, yy/k; near = X if spine == 'l' else W-X; far = W-near
    T, line = creases(h, w, [(x*w, y*h, a, l*h, r*k, s) for x, y, a, l, r, s in items], seed); T = T/k+cloud(h, w, 420*k/2, seed+5, 2)*1.1
    V = lit(T, 2.4*k/2)*.55-line*.045
    # 压痕：书脊边上平行的三道，折的时候沿着它走；书脊本身磨白、开裂
    wob = cloud(h, w, 260, seed+6, 2)*.35
    for c, s in ((8, 1.), (16, .75), (24, .5)): d = near+wob-c; V += s*(.085*np.exp(-((d-1.0)/.9)**2)-.12*np.exp(-((d+.4)/.9)**2))*(1 if spine == 'l' else 1)
    V -= .34*np.exp(-near/9)+.09*np.exp(-near/40); crack = step(-.2, 1.5, cloud(h, w, 46, seed+7, 3, .7, .12)+.3); V += .20*np.exp(-(near/2.2)**2)*crack
    # 摸旧的：油手印是深的，边上长年蹭的地方发亮
    use = np.zeros((h, w), np.float32); mott = cloud(h, w, 60*k/2, seed+8, 4)
    for x, y, r, s in hands: use += s*np.exp(-(((X-x*W)**2+(Y-y*H)**2)/(r*r)))*(1+.22*mott)
    V -= use; V += .010*cloud(h, w, 260*k/2, seed+9, 3)+.008*mott; edge = np.minimum(np.minimum(far, Y), H-Y); V -= .055*np.exp(-edge/16)*(1+.4*mott)
    r = np.random.default_rng(seed+10); scr = np.zeros((h, w), np.float32)          # 划痕：很细，浅色
    for _ in range(int(W*H/6500)): x, y, a, l = r.uniform(0, w), r.uniform(0, h), r.uniform(0, math.pi), r.uniform(8, 60)*k; b = r.normal(0, .15); cv2.polylines(scr, [np.int32([[(x+l*t*math.cos(a+b*t))*8, (y+l*t*math.sin(a+b*t))*8] for t in np.linspace(0, 1, 6)])], False, float(r.uniform(.2, .9)), 1, cv2.LINE_AA, 3)
    V += .055*scr; V += .07-fall[0]*(X/W)*1.0-fall[1]*(Y/H)*1.6
    V = V[..., None]*np.float32([1, .985, .95])-use[..., None]*np.float32([-.01, .01, .05]); save(name, .5+V*.5, q)
def cover(): card('cover', 700, 836, 'l', [(.93, .05, .80, .17, 16, .34), (.955, .955, -.72, .2, 18, -.36), (.60, .33, -.30, .62, 26, .11), (.80, .71, -1.12, .30, 18, .10)], [(.97, .52, 95, .10), (.90, .86, 70, .05), (.10, .70, 80, .035), (.62, .12, 120, .025)], 40, 1.5)
def inside(): card('inside', 252, 836, 'r', [(.10, .955, .95, .12, 14, .36), (.42, .80, -.42, .30, 20, .12)], [(.02, .50, 70, .09), (.30, .985, 60, .06), (.75, .66, 60, .02)], 71, 2., fall=(.02, .13))
def board(): card('board', 760, 836, 'l', [(.96, .05, .7, .16, 14, .3), (.94, .95, -.8, .2, 16, -.3)], [(.98, .45, 80, .08)], 95, 1., 90)
def sheet(k=1.):
    """白纸的明暗：靠书脊那边拱起来再沉下去，纸面有很缓的起伏，右下角微微翘"""
    W, H = 720, 820; w, h = round(W*k), round(H*k); yy, xx = np.mgrid[:h, :w].astype(np.float32); X, Y = xx/k, yy/k
    T, _ = creases(h, w, [(.965*w, .97*h, -.80, .16*h, 22, .09)], 130); V = lit(T+cloud(h, w, 420, 134, 2)*.55, 3.2)*.42+.0022*cloud(h, w, 300, 133, 2)
    V += -.30*np.exp(-X/5)-.115*np.exp(-X/26)+.018*np.exp(-((X-66)/34)**2); d = (W-X)*.7+(H-Y)*.7; V += .012*np.exp(-((d-30)/18)**2)-.030*np.exp(-d/13)          # 靠书脊的暗沟；翘起来的角
    V -= .012*(X/W)+.022*(Y/H); V -= .016*np.exp(-np.minimum(np.minimum(W-X, Y), H-Y)/3); save('sheet', .5+V[..., None]*.5*np.float32([1, 1.0, 1.02])+np.random.default_rng(1).uniform(-.5, .5, (h, w, 1))/255, 96)

# ---------- 磨白起毛的边 ----------
def edge(N=640, k=2, pad=4):
    """九宫格拉伸用的一圈边（border-image）。N 是整张像素，k 倍屏；最外 pad 个网页像素画在盒子外面，是翘出去的毛"""
    P = pad*k; yy, xx = np.mgrid[:N, :N].astype(np.float32); R = 7*k; cx, cy = np.clip(xx, P+R, N-P-R), np.clip(yy, P+R, N-P-R); d = (R-np.hypot(xx-cx, yy-cy)); inner = np.minimum(np.minimum(xx, N-1-xx), np.minimum(yy, N-1-yy))-P; d = np.where((cx == xx) | (cy == yy), inner, d)/k          # 到边多远，网页像素，里正外负
    corner = np.exp(-((np.minimum(xx, N-xx)-P)**2+(np.minimum(yy, N-yy)-P)**2)/(2*(17*k)**2)); n, m, f = cloud(N, N, 34, 7, 5, .62), cloud(N, N, 150, 9, 3), cloud(N, N, 4, 11, 2, .8)
    reach = np.clip(1.25+.85*m+.75*n, .25, 5)+corner*(5+2.2*n); white = step(1.0, .30, d/np.maximum(reach, .2))*(.62+.16*f)*(d > -.4); peel = step(.55, 1.1, n+.8*corner)*step(5.5, .8, d)*(.22+.10*f)*(d > -.2); white = np.clip(np.maximum(white, peel), 0, .92)
    r = np.random.default_rng(21); H = np.zeros((N, N), np.float32)                 # 翘出去的毛
    for _ in range(300):
        s, t = r.integers(4), r.uniform(P, N-P); x, y = [(t, P), (N-P, t), (t, N-P), (P, t)][s]; a = [-math.pi/2, 0, math.pi/2, math.pi][s]+r.normal(0, .85); l = r.uniform(.5, 1.7)*k*(1+.9*corner[int(np.clip(y, 0, N-1)), int(np.clip(x, 0, N-1))]); b = r.normal(0, 1); x -= math.cos(a)*k*.8; y -= math.sin(a)*k*.8
        cv2.polylines(H, [np.int32([[(x+l*q*math.cos(a+b*q))*8, (y+l*q*math.sin(a+b*q))*8] for q in np.linspace(0, 1, 5)])], False, float(r.uniform(.15, .6)), 1, cv2.LINE_AA, 3)
    white = np.clip(np.maximum(white, H*.8), 0, 1); dirt = .20*np.exp(-np.maximum(d-reach, 0)/5)*(d > 0)*(1-white)*(1+.4*n)
    a = white+dirt*(1-white); c = (hexc('#e6dcc6')*white[..., None]+hexc('#5a4a30')*(dirt*(1-white))[..., None])/np.maximum(a, 1e-4)[..., None]; save('edge', np.dstack([c, a]), 84, alpha_quality=80)

# ---------- 油墨、影子 ----------
def ink(N=560):
    """印上去的油墨：大块里有吃不实的麻点，边上淡一圈。白是有墨，当遮罩用"""
    r = np.random.default_rng(31); g = lambda s: unit(G(r.normal(size=(N, N)), s)); fine, mid, big = g(.9), g(3), g(40)
    a = .90+.05*big-.20*step(.9, 2.2, fine+.55*mid)-.34*step(1.5, 2.4, fine*.7+mid*.9+.25*big)-.06*step(-.2, 1.4, cloud(N, N, 6, 33, 3, .7, 9)); save('ink', np.dstack([np.zeros((N, N, 3), np.float32), a]), 60, alpha_quality=70)
def lift(W=204, H=258, pad=28, k=2):
    """照片底下的影子：上边被回形针压着，贴得紧；下面两个角翘起来一点，影子散开、往右下偏"""
    w, h = (W+2*pad)*k, (H+2*pad)*k; yy, xx = np.mgrid[:h, :w].astype(np.float32); X, Y = xx/k-pad, yy/k-pad; t = np.clip(Y/H, 0, 1); A = np.zeros((h, w), np.float32)
    for lay in np.linspace(0, 1, 9):          # 分几层高度叠起来：越高的角，影子越远越散
        z = lay; box = np.zeros((h, w), np.float32); u, v = 1.0+z*5.5, 1.3+z*7.5; bow = 1.4*z          # 往右下偏
        q = np.float32([[0+u*.4, 0+v*.15], [W+u*.55, 0+v*.15], [W+u*1.35+bow, H+v*1.2], [W/2+u, H+v*.35], [0+u*.2-bow, H+v*1.05]]); cv2.fillPoly(box, [np.round((q+pad)*k*16).astype(np.int32)], 1., cv2.LINE_AA, 4); A += G(box, (.8+z*5.2)*k)/9
    A = A*(.70+.12*t)+.35*G(((X > .3) & (X < W+.9) & (Y > .3) & (Y < H+1.0)).astype(np.float32), .9*k)*(1-.25*t); save('lift', np.dstack([np.tile(hexc('#2c2110'), (h, w, 1)), np.clip(A, 0, .82)]), 60, alpha_quality=82)

if __name__ == '__main__':
    for f in (kraft, paper, cover, inside, board, sheet, edge, ink, lift):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
