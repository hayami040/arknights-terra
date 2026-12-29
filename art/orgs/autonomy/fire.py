"""炉火：十条火舌从木柴顶上冒出来，各自摆动，叠在一起。试过二维热气流，会聚成一根柱子，不像壁炉里的火。
算出来的是温度，颜色在 colour() 里按温度给：芯子黄白，往外橙，尖上发红。
用法：art/r.sh art/orgs/autonomy/fire.py        产物 out/orgs/autonomy/tex/火.npz（首尾接得上的一圈）、火_看.jpg"""
import pathlib
import cv2, numpy as np
TEX = pathlib.Path(__file__).resolve().parents[3] / 'out/orgs/autonomy/tex'
PPU, WU, HU = 200, 1.56, 1.02                                                    # 一个单位多少像素；火占多宽、多高（单位）
W, H = round(WU * PPU), round(HU * PPU); N, FPS = 64, 16; STILL = (9, 40)                       # 静止时用哪两格：前面一层、后面一层
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def colour(T):
    """温度 → (线性的颜色, 盖住后面多少)"""
    T = np.clip(T, 0, 1.6)[..., None]; lin = lambda c: hx(c) ** 2.2; c = lin('#c22d06') * 1.0; c = c + (lin('#ff6a12') * 2.1 - c) * step(.10, .34, T); c = c + (lin('#ff9c28') * 3.6 - c) * step(.32, .74, T); c = c + (lin('#ffd070') * 5.2 - c) * step(.74, 1.30, T); return (c * step(.03, .30, T)).astype(np.float32), (step(.04, .42, T)[..., 0] * .80).astype(np.float32)


def looped(w, h, cw, ch, seed, o=3):
    """上下左右都接得上的随机花纹，cw、ch 是一个起伏多宽、多高（像素）"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.
    for k in range(o): nx, ny = max(1, round(w / cw * 2 ** k)), max(1, round(h / ch * 2 ** k)); g = r.normal(0, 1, (ny, nx)); F = np.fft.rfft2(g); G = np.zeros((h, w // 2 + 1), complex); m, q = min(ny // 2, h // 2), min(F.shape[1], G.shape[1]); G[:m + 1, :q] = F[:m + 1, :q]; G[-m:, :q] = F[-m:, :q] if m else 0; out += a * (np.fft.irfft2(G, s=(h, w)) * (h * w / (nx * ny))).astype(np.float32); a *= .5
    return out / out.std()


def simulate(seed=4):
    """一条条火舌：根宽尖细，自己左右摆，越往上摆得越大；身上的花纹往上跑，尖上被撕开。花纹在一圈里正好跑整数遍，所以首尾接得上"""
    r = np.random.default_rng(seed); P = 512; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x = (xx + .5) / PPU - WU / 2; z = HU - (yy + .5) / PPU
    n1, n2, n3, n4 = looped(P, P, 170, 130, 1, 2), looped(P, P, 64, 74, 2, 3), looped(P, P, 34, 60, 3, 3), looped(P, P, 90, 120, 4, 2); at = lambda n, a, b: cv2.remap(n, (np.asarray(a, np.float32) % P), (np.asarray(b, np.float32) % P), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    # 每条火舌：根在哪、根高（柴的高低）、多高、多宽、多旺、摆得多厉害
    tongues = [(-.53, .13, .26, .070, .62, .7), (-.42, .15, .44, .090, .85, 1.), (-.30, .17, .60, .105, .95, 1.1), (-.17, .19, .46, .10, 1., .8), (-.05, .20, .76, .125, 1.12, 1.2), (.08, .20, .58, .11, 1.05, .9), (.20, .18, .68, .115, 1., 1.15), (.33, .16, .47, .10, .9, 1.), (.45, .14, .34, .080, .72, .9), (.55, .12, .20, .060, .5, .6)]; ph = r.uniform(0, P, (len(tongues), 2)); out = []
    for f in range(N):
        t = f / N; up = lambda k, s: z * PPU * s - t * P * k                                      # 花纹往上跑 k 遍
        wob = at(n2, xx * 1.0, -up(4, 1.)) * .020 + at(n3, xx, -up(6, 1.1)) * .009; T = np.zeros((H, W), np.float32); tear = at(n3, xx * .9, -up(5, .85)) * .55 + at(n2, xx, -up(5, .9)) * .45
        for (cx, z0, high, wide, hot, sway), (pa, pb) in zip(tongues, ph):
            pulse = 1 + .17 * np.sin(2 * np.pi * (t * 3 + pa / P)) + .12 * np.sin(2 * np.pi * (t * 7 + pb / P)) + .08 * np.sin(2 * np.pi * (t * 11 + pa / 77)); hh = high * pulse; q = (z - z0) / hh; g = np.clip(q, 0, 1.4); lean = at(n1, pa + xx * .12, pb - up(2, .75)) * .052 * sway * g ** 1.15 + at(n4, pb + xx * .15, pa - up(3, .9)) * .026 * g; mid = cx * (1 - .20 * g) + lean + wob * step(.02, .5, g)
            w = wide * (.62 + 1.1 * np.sqrt(np.clip(g, 0, 1)) * np.exp(-g * 1.6)) * np.clip(1 - g, 0, 1) ** .72 * step(-.16, .05, q) + 1e-4; d = np.abs(x - mid) / w; body = np.clip(1 - d ** 1.7, 0, 1); heat = hot * (1.18 - .80 * g) * (.62 + .38 * step(-.02, .24, q)) - .20 * step(.45, 1.05, g) * np.clip(tear + .3, 0, 2.2); T = np.maximum(T, 0) + np.clip(body ** .8 * heat, 0, 2) * (1 - .55 * np.clip(T, 0, 1))
        T = T * (1 + .10 * at(n2, xx * .8, -up(4, .7))) * (.45 + .55 * step(.12, .36, z + .035 * at(n1, xx * .9, -up(2, .6)))); out.append(cv2.GaussianBlur(np.clip(T, 0, 1.6).astype(np.float32), (0, 0), .8))
    return np.array(out)


if __name__ == '__main__':
    TEX.mkdir(parents=True, exist_ok=True); L = simulate(); np.savez_compressed(TEX / '火.npz', T=L.astype(np.float16), ppu=PPU, fps=FPS); c, a = zip(*(colour(L[i]) for i in STILL)); np.savez(TEX / '火_定格.npz', colour=np.array(c), alpha=np.array(a), size=(WU, HU)); print('火', L.shape, '最热', L.max().round(2), '高过一半的占', np.mean(L > .1).round(3))
    srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055); film = lambda x: np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1); rows = []
    for a in range(0, 24, 6): rows.append(np.hstack([srgb(film(colour(L[a + b])[0] * .55)) for b in range(6)]))
    cv2.imwrite(str(TEX / '火_看.jpg'), np.vstack(rows)[..., ::-1] * 255)
