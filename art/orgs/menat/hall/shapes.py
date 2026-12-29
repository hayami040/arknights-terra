"""大厅里的石像和水晶里的内雕：先算“离表面多远”的场，融在一起，再取表面。坐标：x 左右，y 前后（负的朝镜头），z 高，脚底在 0。
照的图：高像 Avg_bg_53_g5_museum（披长袍、猫耳），坐猫 Avg_bg_53_g6_museum_core，卧着的循兽照原文“一尊漆黑的循兽雕像”，样子自己定。
用法：uv run --no-project --python 3.12 --with numpy --with scipy --with scikit-image python -I art/orgs/menat/hall/shapes.py    产物 out/orgs/menat/hall/shape_<名>.npz（v、f）"""
import pathlib, sys, numpy as np
from skimage.measure import marching_cubes
OUT = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/menat/hall'; OUT.mkdir(parents=True, exist_ok=True)
L = np.linalg.norm; A = lambda *v: np.array(v, float)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
class F:
    def __init__(s, lo, hi, H): s.lo, s.H = A(*lo), H; n = np.ceil((A(*hi) - s.lo) / H).astype(int) + 1; s.g = np.stack(np.meshgrid(*[s.lo[i] + H * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32); s.D = np.full(n, 9., np.float32)
    def put(s, d, k=.05, cut=False): s.D = -smin(-s.D, d, k) if cut else smin(s.D, d, k); return s
    def ball(s, c, r, k=.05, turn=None, cut=False):
        """椭球；turn 绕 x 轴转几度（低头抬头）"""
        q = s.g - A(*c)
        if turn: a = np.radians(turn); q = np.stack([q[..., 0], q[..., 1] * np.cos(a) + q[..., 2] * np.sin(a), -q[..., 1] * np.sin(a) + q[..., 2] * np.cos(a)], -1)
        r = A(*r) if np.ndim(r) else A(r, r, r); u = L(q / r, axis=-1); w = L(q / r ** 2, axis=-1); d = u * (u - 1) / np.maximum(w, 1e-6); return s.put(d, k, cut)
    def limb(s, P, R, k=.04, flat=None):
        """一串点连成的肢体，粗细可变；flat=(sx,sy) 横截面压扁"""
        P = [A(*p) for p in P]; best = np.full(s.D.shape, 9., np.float32)
        for a, b, ra, rb in zip(P, P[1:], R, R[1:]):
            ab = b - a; t = np.clip(((s.g - a) @ ab) / (ab @ ab), 0, 1); q = s.g - a - t[..., None] * ab
            if flat: q = q / A(flat[0], flat[1], 1)
            best = np.minimum(best, L(q, axis=-1) - (ra + (rb - ra) * t))
        return s.put(best * (.8 if flat else 1), k)
    def stack(s, rows, k=.03, square=2.4, crease=0.):
        """一层层的横截面：rows 是（高，左右半径，前后半径，前后偏多少）；square 越大越方；crease 正面当中一道衣缝"""
        z = s.g[..., 2]; R = np.array(rows, float); rx, ry, oy = (np.interp(z, R[:, 0], R[:, i]) for i in (1, 2, 3)); x, y = s.g[..., 0], s.g[..., 1] - oy; u = (np.abs(x / rx) ** square + np.abs(y / ry) ** square) ** (1 / square); d = (u - 1) * np.minimum(rx, ry) * .8
        if crease: d = d + crease * np.exp(-(x / (crease * 1.2)) ** 2) * (y < 0)
        return s.put(np.maximum(d, np.maximum(R[0, 0] - z, z - R[-1, 0])), k)
    def save(s, name):
        D = np.pad(s.D, 1, constant_values=1.); v, f, _, _ = marching_cubes(D, 0); v = v * s.H + s.lo - s.H; np.savez(OUT / f'shape_{name}.npz', v=v.astype(np.float32), f=f[:, ::-1].astype(np.int32)); print(name, len(v), '点', np.round(v.min(0), 2), np.round(v.max(0), 2))
def ears(s, c, w, h, out=.06, r=.045, lean=0.):
    for q in (-1, 1): s.limb([(c[0] + q * w, c[1], c[2]), (c[0] + q * (w + out * .5), c[1] - .01, c[2] + h * .55), (c[0] + q * (w + out), c[1] + lean, c[2] + h)], [r * 1.25, r * .8, r * .12], .025, flat=(1.25, .62))
def robed():
    """披长袍的高像，全高 1：竖着的衣褶、宽领、两手交在胸前"""
    s = F((-.26, -.2, 0), (.26, .2, 1.04), .005); s.stack([(0, .172, .130, 0), (.03, .164, .122, 0), (.30, .146, .104, .0), (.55, .152, .100, .005), (.70, .170, .098, .01), (.765, .150, .085, .01), (.80, .075, .062, .005), (.83, .050, .05, 0)], .02, 2.6, .010)
    x, y, z = s.g[..., 0], s.g[..., 1], s.g[..., 2]; th = np.arctan2(x, -y); fold = np.cos(th * 15 + np.sin(z * 7) * .25) * .5 + np.cos(th * 31 + 1) * .2; s.D = s.D + .0075 * fold * np.clip((.66 - z) / .10, 0, 1) * np.clip((np.abs(x) - .012) / .02, 0, 1)
    s.stack([(.80, .046, .046, 0), (.86, .044, .046, -.004)], .02); s.ball((0, -.012, .895), (.060, .068, .056), .02); s.ball((0, -.070, .878), (.026, .045, .023), .03); ears(s, (0, 0, .925), .036, .085, .014, .022)
    for i, r in enumerate((.105, .125, .145)): s.put(np.sqrt((np.sqrt(x ** 2 + ((y + .01) * 1.25) ** 2) - r) ** 2 + (z - .775 + i * .020) ** 2) - .008, .006)
    s.limb([(-.155, -.02, .70), (-.13, -.085, .60), (-.01, -.118, .62)], [.036, .030, .022], .02); s.limb([(.155, -.02, .70), (.13, -.085, .57), (.01, -.120, .585)], [.036, .030, .022], .02); s.save('robed')
def cat():
    """端坐的猫，全高 1"""
    s = F((-.34, -.42, 0), (.34, .52, 1.04), .008); s.ball((0, .20, .20), (.225, .25, .21), .06); s.ball((0, .06, .40), (.165, .17, .27), .10, 14); s.ball((0, -.04, .55), (.125, .12, .17), .08)
    for q in (-1, 1): s.limb([(q * .078, -.10, .50), (q * .078, -.155, .26), (q * .074, -.17, .04)], [.066, .044, .042], .03); s.ball((q * .076, -.215, .030), (.046, .075, .034), .02); s.ball((q * .165, .10, .17), (.085, .19, .17), .035); s.ball((q * .165, -.07, .034), (.052, .11, .036), .02)
    s.limb([(0, -.02, .62), (0, -.06, .74)], [.095, .078], .05); s.ball((0, -.09, .81), (.108, .105, .092), .03); s.ball((0, -.185, .785), (.050, .055, .040), .035); [s.limb([(q * .062, -.06, .855), (q * .074, -.058, .925), (q * .086, -.050, 1.000)], [.050, .030, .004], .018, flat=(1.0, .55)) for q in (-1, 1)]
    s.limb([(.05, .42, .05), (.24, .36, .035), (.30, .12, .032), (.25, -.06, .030)], [.040, .036, .034, .024], .02); s.D = np.maximum(s.D, -s.g[..., 2]); s.save('cat')
def jackal():
    """卧着、抬着头的循兽，全长约 1.5，头朝镜头左边：侧面才认得出，内雕时再转"""
    s = F((-.86, -.26, 0), (.86, .26, .98), .009); s.ball((.28, 0, .23), (.36, .155, .165), .06); s.ball((-.12, 0, .25), (.30, .150, .165), .10); s.limb([(-.30, 0, .30), (-.42, 0, .46), (-.46, 0, .62)], [.135, .092, .072], .06)
    s.ball((-.50, 0, .69), (.105, .076, .072), .04, None); s.limb([(-.54, 0, .685), (-.70, 0, .650), (-.76, 0, .640)], [.052, .034, .026], .03)
    for q in (-1, 1): s.limb([(-.445, q * .045, .73), (-.425, q * .062, .85), (-.415, q * .066, .955)], [.036, .030, .006], .02, flat=(.7, 1.1)); s.limb([(-.28, q * .095, .20), (-.42, q * .095, .055), (-.80, q * .092, .045)], [.075, .046, .040], .03); s.ball((.36, q * .125, .17), (.20, .080, .165), .035); s.limb([(.36, q * .16, .05), (.08, q * .165, .042)], [.050, .036], .02)
    s.limb([(.60, 0, .22), (.74, 0, .13), (.80, 0, .05)], [.050, .042, .030], .03); s.D = np.maximum(s.D, -s.g[..., 2]); s.save('jackal')
def mask():
    """沙阿的面具：长脸、猫耳、两只细长的眼、鼻梁。正面朝 -y"""
    s = F((-.44, -.26, 0), (.44, .3, 1.1), .008); s.ball((0, .06, .46), (.285, .24, .42), .05); s.ball((0, .02, .22), (.17, .20, .19), .08); s.ball((0, .20, .46), (.25, .24, .40), .02, None, True)
    s.limb([(0, -.175, .60), (0, -.235, .42)], [.026, .044], .05); s.ball((0, -.165, .27), (.085, .03, .018), .02)
    for q in (-1, 1): s.ball((q * .115, -.185, .545), (.070, .060, .022), .012, None, True); s.limb([(q * .03, -.18, .605), (q * .12, -.19, .635), (q * .215, -.12, .610)], [.012, .016, .010], .02)
    ears(s, (0, .02, .80), .165, .26, .03, .085, .02); s.put(np.maximum(np.abs(s.g[..., 2] - .80) - .035, np.abs(L((s.g[..., :2] - A(0, .06)) / A(.27, .235), axis=-1) - 1) * .22 - .02), .01); s.D = np.maximum(s.D, s.g[..., 1] - .10); s.save('mask')
for n in sys.argv[1:] or ('robed', 'cat', 'jackal', 'mask'): globals()[n]()
