"""把一帧帧的火做成首尾相接的一段：flame.mp4（黑底，网页里叠上去）、flame.webp（一格静止的，视频没到或关了动态时用）、burning.js（每一帧四个区有多旺，骨架上的光跟着它走）。
主火烧稳以后越来越薄，这里按每一帧的总亮度把它抬回来，只留一点自然的起伏；头上的火单独调，不能把头糊住。
用法：art/orgs/dublinn/py.sh art/orgs/dublinn/square/flames.py <march.py 存的主火 flame_0036.npy… 在哪> <从第几帧> <一圈几帧> <接头叠几帧> [--to 输出文件夹]    头上的火在同名加 _head 的文件夹里"""
import sys, os, json, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tone import *; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
SRC, F0, N, K = sys.argv[1], *[int(q) for q in sys.argv[2:5]]; SITE = sys.argv[sys.argv.index('--to') + 1] if '--to' in sys.argv else 'site/orgs/dublinn'; FPS = 24; X0, Y0 = 160, -208; 
def g(i): return np.load(f'{SRC}/flame_{i:04d}.npy').astype(np.float32) * GAIN[i] + np.load(f'{SRC}_head/flame_{i:04d}.npy').astype(np.float32) * HEAD
RANGE = range(F0, F0 + N + K); LEVEL, KEEP, HEAD = 1., .35, .75          # 主火平均多亮、留几成起伏、头上的火多亮
with ThreadPoolExecutor(10) as T: raw = np.array(list(T.map(lambda i: np.minimum(np.load(f'{SRC}/flame_{i:04d}.npy').astype(np.float32), 4).mean(), RANGE)))
GAIN = dict(zip(RANGE, LEVEL * .052 / raw * (raw / raw.mean()) ** KEEP)); print('主火每帧原来的亮度', raw[::12].round(4), '抬了', np.array(list(GAIN.values()))[::12].round(2)); H, W = g(F0).shape[:2]; S = W / 1120
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = xx / S + X0, yy / S + Y0; d = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / S; edge = np.clip(d / 70, 0, 1); edge = (edge * edge * (3 - 2 * edge))[..., None]
M = read(os.path.dirname(SRC.rstrip('/')) + '/mask.exr')[..., :1]; mk = M.shape[1] / 1760; M = cv2.resize(M[round((Y0 + 250) * mk):round((Y0 + 848 + 250) * mk), round((X0 + 160) * mk):round((X0 + 1120 + 160) * mk)], (W, H), interpolation=cv2.INTER_AREA)[..., None]
# 火星：从火里带起来，越飞越暗。每颗的一生都是整圈，首尾自然接上
R = np.random.default_rng(12); E = [dict(x=R.choice([R.normal(690, 60), R.normal(980, 55), R.normal(835, 90)]), y=R.uniform(150, 420), life=R.integers(30, 70), at=R.integers(0, N), up=R.uniform(3.4, 7.0), drift=R.normal(.5, .9), sway=R.uniform(3, 12), w=R.uniform(.06, .16), ph=R.uniform(0, 6), r=R.uniform(.35, .8), b=R.uniform(.35, 1.)) for _ in range(56)]
def embers(i):
    o = np.zeros((H, W, 3), np.float32)
    for e in E:
        t = (i - e['at']) % N
        if t >= e['life']: continue
        k = t / e['life']; P = lambda t: (e['x'] + e['drift'] * t + e['sway'] * np.sin(e['w'] * t + e['ph']), e['y'] - e['up'] * t * (1 - .22 * t / e['life'])); a, b = P(t), P(t - .3); c = e['b'] * min(1, k * 6) * (1 - k) ** 1.4 * (.75 + .25 * np.sin(t * 1.9 + e['ph'])); q = [(int(((u - X0) * S) * 16), int(((v - Y0) * S) * 16)) for u, v in (a, b)]; cv2.line(o, *q, [float(c * v) for v in (1.8, 1.1, 4.6)], max(1, round(e['r'] * S)), cv2.LINE_AA, 4)
    return cv2.GaussianBlur(o, (0, 0), .55 * S)
def one(i):
    f = g(F0 + i)
    if i < K: w = (i + .5) / K; w = w * w * (3 - 2 * w); f = f * w + g(F0 + N + i) * (1 - w)          # 接头：上一圈的尾巴淡出，这一圈淡入
    z = f.mean(-1); m = [((cx < 790) & (cy > 150)), ((cx > 800) & (cy > 170)), (cy < 230), (cy > 380)]; heat = [float(z[q].mean()) for q in m]
    return (np.clip(screen(glow(f, S, M) + embers(i)) * edge, 0, 1) * 255 + .5).astype(np.uint8), heat
with ThreadPoolExecutor(10) as T: Q = list(T.map(one, range(N)))
os.makedirs(SITE + '/img', exist_ok=True); p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-g', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', '-an', SITE + '/img/flame.mp4'], stdin=subprocess.PIPE); [p.stdin.write(a.tobytes()) for a, _ in Q]; p.stdin.close(); p.wait()
h = np.array([q for _, q in Q]); h = h / h.mean(0); h = np.stack([np.convolve(np.r_[h[-2:, i], h[:, i], h[:2, i]], [.1, .22, .36, .22, .1], 'valid') for i in range(4)], 1); h = np.clip(1 + .85 * (h - 1), .62, 1.38); best = int(np.argmin(np.abs(h - 1.05).sum(1))); Image.fromarray(Q[best][0]).save(SITE + '/img/flame.webp', quality=86, method=6)
open(SITE + '/burning.js', 'w').write('// 火一圈几帧、每一帧四个区（台面左、台面右、肩后、头边）有多旺，1 是平时。由 art/orgs/dublinn/square/flames.py 写出来，不手改\nexport const BURNING = ' + json.dumps(dict(fps=FPS, frames=N, still=best, heat=[[round(float(v), 3) for v in r] for r in h])) + '\n'); seam = [float(np.abs(Q[i][0].astype(int) - Q[(i + 1) % N][0]).mean()) for i in range(N)]; print('火', N, '帧', W, H, '；接头两帧相差', round(seam[-1], 2), '，平时相邻两帧', round(float(np.mean(seam[:-1])), 2), '；各区起伏', h.min(0).round(2), h.max(0).round(2), '；', os.path.getsize(SITE + '/img/flame.mp4') // 1024, 'KB')
