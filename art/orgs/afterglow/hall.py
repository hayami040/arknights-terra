"""夕照厅的舞台：Blender 里搭景、打光。一组灯渲一遍，各存各的，交给 hall_paint.py 合：调明暗不用重渲。料子和造型函数在 kit.py。
对照：references/orgs/afterglow/尘影余音_大厅差分_1.png、_2.png、Avg_28_i09.png、Avg_bg_28_g10_stage.png，PV 0:36–0:47。只对照，不取像素。
用法：art/orgs/afterglow/hall.sh wide|tall [缩放] [采样] [只渲一块 x0,y0,x1,y1（设计坐标）] [只渲哪几组，逗号隔开]      产物 out/orgs/afterglow/hall_<wide|tall>/<组>.npy
坐标：米。x 向右，y 往里，z 向上。镜头不低头，用平移把画面压下来，竖的东西都是竖的。人的脚从 seats.json 的画面坐标反推到台面上。
东西的位置、大小和 versions/hall_v1.py 一样（用户 2026-12-29：“现有的音乐厅我已经比较满意，只需要在材质和打光上细化”），改的是料子、棱角、灯。"""
import json, math, pathlib, random, sys, time
import bpy, numpy as np
from mathutils import Vector, Matrix
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); A = sys.argv[sys.argv.index('--') + 1:]
which, zoom, samples = A[0], float(A[1]) if len(A) > 1 else .5, int(A[2]) if len(A) > 2 else 48; CROP = [float(v) for v in A[3].split(',')] if len(A) > 3 and A[3] not in ('', '-') else None; ONLY = A[4].split(',') if len(A) > 4 else None
SEAT = json.loads((ROOT / 'art/orgs/afterglow/seats.json').read_text())[which]; T0 = time.time(); WIDE = which == 'wide'
CAM = {'wide': dict(size=(1440, 900), pad=(240, 90), F=1540, Y0=-180, E=8.636), 'tall': dict(size=(820, 1180), pad=(70, 60), F=1500, Y0=-500, E=14.11)}[which]
(W, H), (PX, PY), F, Y0, E = CAM['size'], CAM['pad'], CAM['F'], CAM['Y0'], CAM['E']; CX = W / 2; (FB, FF), STEPS = SEAT['floor'], SEAT['steps']
deep = lambda y, z=0: F * (E - z) / (y - Y0)                       # 画面上这一行、这么高的东西离镜头多远
def at(x, y, z=0): d = deep(y, z); return (x - CX) * d / F, d
BACK, FRONT = deep(FB - 5), deep(FF)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; R = random.Random(11)
from kit import *; import kit
col = kit.col

# ---------- 料子 ----------
floor(); lacquer(); leather(); violin(); spruce()
stained('red', '#3c0b0c', '#7a1a16', '#a82c20', lo=.24, shine=.55); stained('deep', '#1c0708', '#3d0f10', '#5c1a16', lo=.26, shine=.5); stained('dark', '#080405', '#150a0b', '#241112', lo=.28, shine=.45)
stained('orange', '#5a2415', '#93431f', '#c0703a', lo=.24, shine=.5); stained('pale', '#7a5f47', '#b59474', '#e0c8a4', lo=.26, shine=.4, flat=.30); stained('shell', '#1a0708', '#3a0e10', '#5a1614', lo=.20, shine=.7, wide=2.4)
stained('step', '#32150f', '#5a2a20', '#7a4030', lo=.26, shine=.4, lying=True); stained('armwood', '#120607', '#2a0f0d', '#4a1d16', lo=.22, shine=.7)
stained('arm', '#0c0506', '#1c0a0a', '#2c120f', lo=.70, shine=.0); M['arm'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .06
metal('brass', '#6a4420', '#d8a45a', .26); metal('fan', '#7a4c22', '#d59a4e', .30, brush=.75, old=.35); metal('pipe', '#6e4a30', '#c8946a', .20, brush=.55, old=.35); metal('steel', '#5e5650', '#c4bab0', .24, patina='#1c1614'); metal('bronze', '#7a5220', '#e0ac54', .34, old=.12, edge=.012); metal('copper', '#7a3a1c', '#d8814a', .28)
metal('gun', '#3a3232', '#7a6c66', .26, patina='#0a0808', old=.3, edge=.006); plain('desk', '#241d1c', .38, .35, .30, .20, .010, .4, .0006); plain('ivory', '#e8ddc8', .28, 0, .5, .08, .004); plain('ebony', '#0b0707', .34, 0, .3, .12, .004); plain('paper', '#e9dcc2', .8, 0, 0, .1, .002, .12); plain('felt', '#2a0a0b', .95, 0, 0, .1, .006); plain('maple', '#8a5c34', .3, 0, .7, .08, .01); plain('black', '#030203', .9)
velvet('velvet', '#2a0508', '#6a1218', '#ff7a5a'); cloth('cloth', '#5a1512', '#9a2a1e'); slotted('sail', '#4a1213', '#7e211b'); slotted('sail2', '#6a2c1a', '#a4562e')

# ---------- 台面、台口 ----------
box('floor', -18, 18, FRONT, BACK, -.12, 0, .006); box('armwood', -18, 18, FRONT - .06, FRONT, -.20, .010, .012); box('brass', -18, 18, FRONT - .072, FRONT - .058, -.055, -.030); box('dark', -18, 18, FRONT - .10, FRONT - .05, -3, -.20)
y = BACK; z = 0; px = STEPS[1] - STEPS[0]; treads = {}              # 台阶：每级踏面的中线正好落在画面上该在的那一行
for i, s in enumerate(STEPS[::-1]):
    far_row = s - px / 2; h = .075; z += h; d0 = y; d1 = max(deep(far_row, z), d0 + .06); treads[s] = (z, (d0 + d1) / 2); box('step', -18, 18, d0, BACK + 9, z - h, z, .006); box('brass', -18, 18, d0 - .006, d0 + .020, z - .016, z + .003); y = d1
TOP, WALL = z, y + 2.6
floor_z = lambda foot: treads[foot][0] if foot in treads else 0

# ---------- 后墙 ----------
half = (CX + PX) * (WALL + 1) / F + 1.5; x = -half                  # 一根根竖管，高低错落；正中一片浅木，光打在上面；两边是红、暗红、近黑
while x < half:
    w = R.choice((.13, .17, .22, .30, .42)); u = abs(x) / half; mid = abs(x + .2) < 1.5
    m = R.choice(('pale', 'pale', 'pale', 'orange')) if mid else R.choices(('dark', 'deep', 'red', 'orange'), (5.2, 3.4, 1.5, .3))[0]; dy = R.choice((0, .12, .26, .45)) + (.35 if mid else 0); box(m, x, x + w * .86, WALL + dy, WALL + dy + .3, TOP, 15, .012)
    if m == 'dark' and w > .2 and int(x * 7) % 3 == 0: box('brass', x + w * .86 + .012, x + w * .86 + .026, WALL + dy + .02, WALL + dy + .05, TOP, 15)          # 缝里偶尔嵌一根细铜条
    x += w
box('dark', -half, half, WALL + 1.1, WALL + 1.3, 0, 15)
def pipes(x0, n, w, base, amp, m, d):
    """管风琴的管子：圆管，底下收成尖脚，管口一道黑缝，上下两片唇"""
    for i in range(n):
        x_ = x0 + i * w; h = base + amp * math.sin(i / (n - 1) * math.pi) ** .8 + R.uniform(-.05, .05); r = w * .42; foot = .30 + .22 * (h - base) / max(amp, .1)
        rod(m, (x_, d, TOP + .5 + foot), (x_, d, TOP + h), r, 28); rod(m, (x_, d, TOP + .5), (x_, d, TOP + .5 + foot), r * .30, 28, r); box('black', x_ - r * .52, x_ + r * .52, d - r * 1.02, d - r * .7, TOP + .5 + foot + .01, TOP + .5 + foot + .055); box(m, x_ - r * .56, x_ + r * .56, d - r * 1.06, d - r * .8, TOP + .5 + foot + .055, TOP + .5 + foot + .17, .006); turned(m, (x_, d, TOP + h), [(r * 1.03, -.02), (r * 1.05, 0), (r * 1.03, .012), (r * .9, .012), (r * .9, -.3)], 28)
    box('armwood', x0 - w, x0 + n * w, d - .16, d + .16, TOP + .36, TOP + .5, .02)
UX = lambda x_, d: (x_ - CX) * d / F
k = 1 if WIDE else .72
D = WALL - .35; pipes(UX(CX + 200 * k, D), 13, .19, 2.0, 1.5, 'pipe', D); pipes(UX(CX + 520 * k, D), 9, .16, 1.6, 1.0, 'pipe', D)
fx, fd, fr = UX(CX - 356 * k, WALL - .5), WALL - .5, 1.75            # 折扇似的反光板：每一折朝向不同，铜面一片亮一片暗
q = lambda a, r, dd: (fx + r * math.cos(a), fd + dd, TOP + .42 + r * math.sin(a))
for i in range(18):
    a0, am, a1 = math.pi * i / 18, math.pi * (i + .5) / 18, math.pi * (i + .96) / 18; add('fan', [q(a0, .45, .05), q(am, .45, -.03), q(a1, .45, .05), q(a1, fr, .30), q(am, fr, .12), q(a0, fr, .30)], [(0, 1, 4, 5), (1, 2, 3, 4)], uv=[(i * .2, 0), (i * .2 + .1, 0), (i * .2 + .2, 0), (i * .2 + .2, 1), (i * .2 + .1, 1), (i * .2, 1)]); tube('brass', [q(a0, fr, .29), q(am, fr, .11), q(a1, fr, .29)], .014)
tube('brass', [q(math.pi * i / 40, .45, .02) for i in range(41)], .022); prism('armwood', [(fx - 1.9, fd + .25), (fx + 1.9, fd + .25), (fx + 1.9, fd + .5), (fx - 1.9, fd + .5)], TOP, TOP + .45)
def shell(cx, w, h, d, px_, pz, out, m='shell', z0=TOP):             # 斜折的暗红反声板：一块立着的板，中间一点往前顶，四面各朝一边
    X0, X1 = UX(cx - w / 2, d), UX(cx + w / 2, d); P = [(X0, d, z0), (X1, d, z0), (X1, d + .1, z0 + h), (X0, d + .1, z0 + h * .94)]; c = (X0 + (X1 - X0) * px_, d - out, z0 + h * pz); add(m, P + [c], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], .010); add('dark', [P[0], P[1], P[2], P[3], *[(a, b + .35, c_) for a, b, c_ in P]], [(3, 2, 6, 7), (1, 5, 6, 2), (0, 3, 7, 4)])
D = WALL - 1.1
for cx, w, h, p_, q_, o in ((-620, 150, 3.0, .7, .72, .55), (-468, 128, 2.6, .35, .80, .5), (-770, 150, 2.4, .5, .6, .5), (520, 120, 2.5, .3, .78, .5), (652, 150, 3.1, .62, .7, .55), (800, 170, 2.5, .5, .62, .5)): shell(CX + cx * k, w * k, h * (1 if WIDE else .85), D + R.uniform(-.2, .2), p_, q_, o)
for (a, b, c_, e), dd, m in ((((-820, 6.6), (-560, 5.2), (-520, 9.5), (-820, 9.8)), .2, 'sail'), (((-600, 5.0), (-505, 5.9), (-500, 9.6), (-640, 9.6)), .7, 'sail2'), (((-505, 7.4), (-300, 6.5), (-330, 10), (-520, 10)), .0, 'sail'), (((330, 7.1), (520, 6.2), (560, 10), (300, 10)), .1, 'sail'), (((500, 6.0), (600, 4.9), (650, 9.6), (505, 9.6)), .7, 'sail2'), (((580, 5.4), (840, 6.9), (840, 10), (540, 9.6)), .3, 'sail')):
    d = WALL - .5 - dd; P = [(UX(CX + q_[0] * k, d - i_ * .12), d - i_ * .12, q_[1]) for i_, q_ in enumerate((a, b, c_, e))]; B = [(p[0], p[1] + .09, p[2]) for p in P]; add(m, P + B, [(0, 1, 2), (0, 2, 3), (1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4)])          # 高处斜挂的大板
def chair(x_, y_, z_):                                               # 台阶上一排折椅
    r = .016; w = .30; o = [box('cloth', -w, w, -.022, .022, .62, .98, .018), box('cloth', -w, w, -.30, .16, .49, .54, .02)]
    for s in (-1, 1): o += [rod('gun', (s * w, .02, 1.0), (s * w, -.34, 0), r, 10), rod('gun', (s * w, -.32, .52), (s * w, .22, 0), r, 10), turned('brass', (s * w, -.155, .50), [(.024, -.01), (.024, .01)], 12)]
    o += [rod('gun', (-w, .165, .16), (w, .165, .16), .011, 8), rod('gun', (-w, -.27, .16), (w, -.27, .16), .011, 8)]; place(o, (x_, y_, z_), R.uniform(-.12, .12))
cd = y + .75; n_ = 15 if WIDE else 9; skip = [SEAT['at'][q_][0] for q_ in ('格特鲁德', '别格勒')]
for i in range(n_):
    sx = CX + (i / (n_ - 1) - .5) * (1500 if WIDE else 860)
    if min(abs(sx - q_) for q_ in skip) < 46 * k: continue
    chair(UX(sx, cd), cd, TOP)

# ---------- 钢琴：键盘在左，盖子朝观众掀开 ----------
def piano(x0, d0, L, Wd):
    zb, zt = 1.34, 2.12; at_ = lambda u, v, z_: (x0 + u * L, d0 + v * Wd, z_)
    C_ = [(0, 0), (.30, 0)]; C_ += [(.30 + .34 * t, .50 * (t * t * (3 - 2 * t))) for t in np.linspace(.05, 1, 26)]; C_ += [(.64 + .24 * t, .50 + .06 * t) for t in np.linspace(.1, 1, 9)]; C_ += [(.88 + .12 * math.sin(a), .78 - .22 * math.cos(a)) for a in np.linspace(.06, math.pi / 2, 14)]; C_ += [(1.0 - .10 * (1 - math.cos(a)), .78 + .22 * math.sin(a)) for a in np.linspace(.09, math.pi / 2, 14)]; C_ += [(.45, 1.0), (0, 1.0)]
    n = len(C_); P = np.array([(x0 + u * L, d0 + v * Wd) for u, v in C_]); e = np.roll(P, -1, 0) - np.roll(P, 1, 0); nrm = np.stack([-e[:, 1], e[:, 0]], -1); nrm /= np.linalg.norm(nrm, axis=1)[:, None]; inset = lambda t: P + nrm * t
    prof = [(0, zb), (0, zb + .035), (.008, zb + .045), (.008, zt - .075), (0, zt - .065), (0, zt - .020), (.006, zt - .006), (.020, zt), (.112, zt), (.126, zt - .006), (.132, zt - .020)]          # 琴身外壁：上下各一道线脚，口沿磨圆
    V_, fc = [], []
    for t, z_ in prof: V_ += [(*p, z_) for p in inset(t)]
    for j in range(len(prof) - 1): fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    soft(add('lac', V_, fc + [tuple(range(n - 1, -1, -1))]), 32); I = inset(.132); soft(add('maple', [(*p, zt - .020) for p in I] + [(*p, zt - .40) for p in I], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]), 32)
    add('spruce', [(*p, zt - .36) for p in I], [tuple(range(n))])
    # 铸铁架：一圈边、几根肋、弦轴板，漆成金的；底下露出云杉音板
    keep = [i for i in range(n) if C_[i][0] > .22]; ring = [i for i in keep]; a_, b_ = inset(.140), inset(.34); m_ = len(ring); Z = zt - .20
    add('bronze', [(*a_[i], Z) for i in ring] + [(*b_[i], Z + .015) for i in ring] + [(*b_[i], Z - .07) for i in ring], [(i, i + 1, m_ + i + 1, m_ + i) for i in range(m_ - 1)] + [(m_ + i, m_ + i + 1, 2 * m_ + i + 1, 2 * m_ + i) for i in range(m_ - 1)], .006)
    prism('bronze', [at_(.215, .045, 0)[:2], at_(.325, .045, 0)[:2], at_(.325, .955, 0)[:2], at_(.215, .955, 0)[:2]], Z - .06, Z + .012, .012)
    near = lambda u: (0 if u < .30 else .50 * (lambda t: t * t * (3 - 2 * t))(min(1, (u - .30) / .34)) if u < .64 else .50 + .06 * (u - .64) / .24 if u < .88 else .56 + .20 * ((u - .88) / .12) ** 2)
    for u0, u1, v0, w_ in ((.32, .93, .80, .055), (.32, .84, .62, .050), (.32, .62, .40, .046), (.32, .46, .20, .042)):
        a, b = Vector(at_(u0, v0, Z)), Vector(at_(u1, max(v0 * .90 + .06, near(u1) + .10), Z)); s_ = (b - a).normalized().cross(Vector((0, 0, 1))) * w_; add('bronze', [a - s_, b - s_, b + s_, a + s_, *[p + Vector((0, 0, .055)) for p in (a - s_ * .55, b - s_ * .55, b + s_ * .55, a + s_ * .55)]], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], .006)
    for i in range(64):                                             # 弦，低音那几根缠铜；每根一个弦轴、一个制音头
        t = (i + .5) / 64; v = .06 + .88 * t; u1 = .955 - .60 * (1 - t) ** 1.25; far_ = max(v, near(u1) + .075) if t < .8 else v; low = t > .72; a, b = at_(.330, v, Z + .055), at_(u1, min(far_, .95), Z + .035); rod('copper' if low else 'steel', a, b, .0062 if low else .0042, 5); pinx = .235 + .055 * ((i % 4) / 3); rod('steel', at_(pinx, v, Z + .01), at_(pinx, v, Z + .075), .0085, 7); rod('steel', at_(pinx, v, Z + .05), a, .0034, 4)
        if t > .16: uu = .405 + .05 * t; box('ebony', x0 + uu * L - .055, x0 + uu * L + .055, d0 + v * Wd - .011, d0 + v * Wd + .011, Z + .07, Z + .145, .004); box('felt', x0 + uu * L - .055, x0 + uu * L + .055, d0 + v * Wd - .010, d0 + v * Wd + .010, Z + .050, Z + .072)
    tube('maple', [at_(.36 + .50 * t, .10 + .62 * t ** 1.1 + .06 * math.sin(t * 3.1), Z - .05) for t in np.linspace(0, 1, 24)], .024); box('felt', x0 + .322 * L, x0 + .332 * L, d0 + .05 * Wd, d0 + .95 * Wd, Z + .02, Z + .045)
    # 键盘、键盖、两头的木块
    box('lac', x0 - .055 * L, x0 + .20 * L, d0, d0 + Wd, zb + .02, zt - .335, .02)
    for v0, v1 in ((0, .055), (.945, 1)): soft(prism('lac', [at_(-.052, v0, 0)[:2], at_(.21, v0, 0)[:2], at_(.21, v1, 0)[:2], at_(-.052, v1, 0)[:2]], zt - .34, zt - .10, .025), 30); box('lac', x0 + .03 * L, x0 + .21 * L, d0 + v0 * Wd, d0 + v1 * Wd, zt - .12, zt + .005, .03)
    kw = .885 * Wd / 52
    for i in range(52):
        yy = d0 + Wd * .0575 + i * kw; box('ivory', x0 - .040 * L, x0 + .036 * L, yy + .0015, yy + kw - .0015, zt - .30, zt - .245, .005)
        if (i % 7) not in (2, 6): box('ebony', x0 - .008 * L, x0 + .036 * L, yy + kw * .70, yy + kw * 1.28, zt - .245, zt - .205, .008)
    box('felt', x0 + .034 * L, x0 + .038 * L, d0 + .055 * Wd, d0 + .945 * Wd, zt - .26, zt - .235); soft(add('lac', [at_(u, v, z_) for v in (.055, .945) for u, z_ in ((.038, zt - .30), (.042, zt - .16), (.052, zt - .06), (.072, zt - .012), (.092, zt + .002), (.215, zt + .002), (.215, zt - .02))], [(i, i + 1, 8 + i, 7 + i) for i in range(6)]), 60)
    # 谱板：斜靠着，上面摊着一份谱
    desk = lambda v, t, o_=0: at_(.105 + .062 * t + o_, v, zt + .012 + .60 * t); D_ = [desk(.24, 0), desk(.79, 0), desk(.79, .90), desk(.70, 1), desk(.33, 1), desk(.24, .90)]; add('lac', D_ + [(p[0] + .030, p[1], p[2]) for p in D_], [(5, 4, 3, 2, 1, 0), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], .006); box('lac', x0 + .088 * L, x0 + .110 * L, d0 + .24 * Wd, d0 + .79 * Wd, zt, zt + .035, .008)
    for v0, v1, b_ in ((.375, .512, .010), (.518, .655, .010)): N_ = 8; add('paper', [desk(v0 + (v1 - v0) * i / N_, t, -.0035 - .0025 * math.sin(math.pi * i / N_)) for t in (.06, .84) for i in range(N_ + 1)], [(i, i + 1, N_ + 2 + i, N_ + 1 + i) for i in range(N_)], smooth=True)
    # 盖：绕远边掀起。朝观众的是里面那一面，映得出琴里的金架子
    ang = math.radians(50); LP = [(.215, 0)] + [(u, v) for u, v in C_ if u > .22] + [(.215, 1.0)]; hy = d0 + Wd; m_ = len(LP); Q = np.array(LP); c0 = np.array([.55, .6])
    def lid(u, v, t): r = (1 - v) * Wd * 1.16 + .03; return (x0 + u * L, hy - r * math.cos(ang) + t * math.sin(ang), zt + .03 + r * math.sin(ang) + t * math.cos(ang))
    rings = [(0, .012), (.004, .002), (.013, 0), None, (.013, .05), (.004, .048), (0, .038)]; shrink = lambda g: [(u + (.55 - u) * g * 1.0, v + (.62 - v) * g * 1.6) for u, v in LP]; V_, fc = [], []
    for g, t in [r_ for r_ in rings if r_]: V_ += [lid(u, v, t) for u, v in shrink(g)]
    order = [2, 1, 0, 5, 4, 3]
    for a, b in zip(order, order[1:]): fc += [(a * m_ + i, a * m_ + (i + 1) % m_, b * m_ + (i + 1) % m_, b * m_ + i) for i in range(m_)]
    o = add('lac', V_, fc + [tuple(range(2 * m_, 3 * m_))[::-1], tuple(range(3 * m_, 4 * m_))]); soft(o, 40); rod('brass', (x0 + .22 * L, hy + .01, zt + .02), (x0 + .88 * L, hy + .01, zt + .02), .016, 8)
    rod('lac', at_(.33, .06, zt - .03), lid(.40, .10, -.004), .030, 14, .020); turned('brass', at_(.33, .06, zt - .035), [(.05, 0), (.05, .02), (.036, .035), (.034, .06)], 16)
    for u, v in ((.05, .12), (.05, .88), (.86, .80)):                # 腿：上粗下细，几道线脚，铜轮
        c = at_(u, v, 0); turned('lac', c, [(.075, .13), (.095, .15), (.095, .19), (.070, .22), (.085, .50), (.118, 1.02), (.128, 1.08), (.128, 1.12), (.108, 1.14), (.135, 1.20), (.135, zb)], 8); turned('brass', c, [(.045, .055), (.058, .07), (.058, .115), (.048, .135)], 20); rod('brass', (c[0] - .022, c[1], .052), (c[0] + .022, c[1], .052), .052, 20)
    for v in (.47, .57): rod('lac', at_(.225, v, .20), at_(.225, v, zb), .034, 14)
    box('lac', x0 + .185 * L, x0 + .265 * L, d0 + .44 * Wd, d0 + .60 * Wd, .13, .24, .02); [box('brass', x0 + .150 * L, x0 + .195 * L, d0 + v * Wd - .022, d0 + v * Wd + .022, .145, .165, .008) for v in (.47, .52, .57)]; rod('brass', at_(.265, .50, .22), at_(.33, .50, zb), .012, 8); rod('brass', at_(.265, .54, .22), at_(.33, .54, zb), .012, 8)
pd = deep(SEAT['at']['黑键'][3]) + .35; pl = UX(490 if WIDE else 236, pd); PL = (UX(1062 if WIDE else 640, pd) - pl); PW = min(BACK - pd - .15, 3.0); piano(pl, pd, PL, PW)
def bench(x_, y_, w=.95, dd=.62, rot=0, h=.95):                      # 琴凳：皮面一格格钉了扣子，鼓起来
    nx, ny = max(3, round(w / .19)), max(2, round(dd / .19)); G_ = 9; U, T_ = nx * G_, ny * G_; P = []
    for j in range(T_ + 1):
        for i in range(U + 1):
            a, b = i / U, j / T_; e = min(a * w, (1 - a) * w, b * dd, (1 - b) * dd); roll = 1 - (1 - min(1, e / .07)) ** 2; p, q_ = a * nx, b * ny; d1 = math.hypot(p - round(p), q_ - round(q_)); ds = min(abs(((p + q_) % 1) - .5), abs(((p - q_) % 1) - .5)); inner = min(1, e / .11); P.append((-w / 2 + a * w, -dd / 2 + b * dd, h - .055 + .070 * roll - inner * (.034 * math.exp(-(d1 / .16) ** 2) + .010 * math.exp(-((.5 - ds) / .07) ** 2))))
    o = [soft(add('leather', P, [(j * (U + 1) + i, j * (U + 1) + i + 1, (j + 1) * (U + 1) + i + 1, (j + 1) * (U + 1) + i) for j in range(T_) for i in range(U)]), 80), box('leather', -w / 2 + .004, w / 2 - .004, -dd / 2 + .004, dd / 2 - .004, h - .155, h - .045, .03), box('lac', -w / 2 + .03, w / 2 - .03, -dd / 2 + .03, dd / 2 - .03, h - .27, h - .15, .012), tube('leather', [(-w / 2, -dd / 2, h - .15), (w / 2, -dd / 2, h - .15), (w / 2, dd / 2, h - .15), (-w / 2, dd / 2, h - .15)], .011, 8, True)]
    for j in range(1, ny):
        for i in range(1, nx): o.append(turned('leather', (-w / 2 + i / nx * w, -dd / 2 + j / ny * dd, h - .026), [(.013, 0), (.013, .004), (.006, .010)], 10))
    for a in (-1, 1):
        for b in (-1, 1): o.append(turned('lac', (a * (w / 2 - .09), b * (dd / 2 - .09), 0), [(.026, 0), (.030, .02), (.034, .30), (.050, h - .34), (.056, h - .30), (.056, h - .26)], 4)); o.append(turned('brass', (a * (w / 2 - .09), b * (dd / 2 - .09), 0), [(.032, .0), (.034, .05)], 4))
    place(o, (x_, y_, 0), rot)
bench(pl - .95, pd + PW * .5, .75, 1.35, .05)
bx, by = at(1112, 655) if WIDE else at(704, 806); bench(bx + .22, by + .55, 1.05, .7, -.08)

# ---------- 大提琴：靠在凳上，琴颈倒向白垩 ----------
def cello(loc, lean, back):
    s = 1.18; prof = [(0, -.62), (.20, -.60), (.33, -.50), (.36, -.34), (.31, -.18), (.22, -.06), (.205, .04), (.235, .16), (.275, .28), (.265, .42), (.19, .53), (.08, .58), (0, .585)]
    Q_ = np.array([(-prof[1][0], prof[1][1])] + prof + [(-prof[-2][0], prof[-2][1])]); t = np.linspace(0, len(prof) - 1 - 1e-6, 120); i_ = t.astype(int); f_ = (t - i_)[:, None]; a_, b_, c_, d_ = (Q_[i_ + j_] for j_ in range(4)); cur = .5 * (2 * b_ + (c_ - a_) * f_ + (2 * a_ - 5 * b_ + 4 * c_ - d_) * f_ ** 2 + (3 * b_ - a_ - 3 * c_ + d_) * f_ ** 3); px_, pz = np.maximum(cur[:, 0], 0), cur[:, 1]; O = np.array([(a, b) for a, b in zip(px_, pz)] + [(-a, b) for a, b in zip(px_[::-1], pz[::-1])][1:-1]); n = len(O); C0 = np.array([0, -.03])
    def plate(y0, way):
        """面板：边上一圈小棱、一道浅沟，中间鼓起来"""
        V_, uv, fc = [], [], []; K = [(1., 0), (.985, .010), (.955, .006), (.92, .008), (.86, .020), (.76, .036), (.62, .051), (.46, .062), (.28, .069), (.10, .072)]
        for g, hh in K: V_ += [((C0[0] + (p[0] - C0[0]) * g) * s, y0 + way * hh * s, (C0[1] + (p[1] - C0[1]) * g) * s) for p in O]; uv += [(1 - g, way)] * n
        for j in range(len(K) - 1): fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::1 if way < 0 else -1] for i in range(n)]
        fc.append(tuple(range((len(K) - 1) * n, len(K) * n))[::1 if way < 0 else -1]); return soft(add('cello', V_, fc, uv=uv), 50)
    side = O * .985; o = [plate(.012 * s, -1), plate(.162 * s, 1), soft(add('cello', [(*(p[0] * s, yy * s), p[1] * s) for yy in (.012, .162) for p in side], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], uv=[(.3, 0)] * (2 * n)), 40)]
    fb = [(-.030, -.02), (.030, -.02), (.021, 1.18), (-.021, 1.18)]; o.append(soft(add('ebony', [(a * s, (-.088 if abs(a) < .001 else -.078) * s, b * s) for a, b in fb] + [(a * s, -.045 * s, b * s) for a, b in fb], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], .008), 30)); o += [rod('cello', (0, -.010 * s, .50 * s), (0, -.012 * s, 1.24 * s), .036 * s, 16, .028 * s)]
    o += [soft(prism('ebony', [(-.030 * s, 0), (.030 * s, 0), (.052 * s, .30 * s), (-.052 * s, .30 * s)], 0, .022 * s, .008), 30)]; o[-1].matrix_world = Matrix.Translation((0, -.068 * s, -.52 * s)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(0, 4, 'Z'); o[-1].scale = (1, 1, 1)
    o += [add('maple', [(a * s, yy * s, b * s) for yy in (-.150, -.135) for a, b in ((-.075, -.205), (-.040, -.190), (.040, -.190), (.075, -.205), (.060, -.180), (-.060, -.180))], [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)])]; o[-1].matrix_world = Matrix.Identity(4)
    o += [box('maple', -.062 * s, .062 * s, -.145 * s, -.060 * s, -.206 * s, -.192 * s, .003)]
    for i in range(4): w_ = (.0046, .0038, .0032, .0026)[i]; o += [rod('steel', ((i - 1.5) * .024 * s, -.146 * s, -.198 * s), ((i - 1.5) * .011 * s, -.090 * s, 1.18 * s), w_, 5), rod('steel', ((i - 1.5) * .024 * s, -.146 * s, -.198 * s), ((i - 1.5) * .018 * s, -.092 * s, -.24 * s), w_, 5)]
    for sx in (-1, 1):                                               # f 孔：两头是圆，中间一笔弯
        T_ = np.linspace(0, 1, 22); pts = [(sx * (.112 + .030 * (t_ - .5) + .020 * math.sin((t_ - .5) * math.pi * 2.0)), -.245 + .245 * t_) for t_ in T_]; wd = [.004 + .0085 * math.sin(math.pi * t_) for t_ in T_]; lift = -.054; o.append(add('black', [(a - w_, lift, b) for (a, b), w_ in zip([(p[0] * s, p[1] * s) for p in pts], wd)] + [(a + w_, lift, b) for (a, b), w_ in zip([(p[0] * s, p[1] * s) for p in pts], wd)], [(i, i + 1, 23 + i, 22 + i) for i in range(21)])); o += [rod('black', (pts[j][0] * s + sx * g_, lift - .002, pts[j][1] * s), (pts[j][0] * s + sx * g_, lift + .004, pts[j][1] * s), .013, 14) for j, g_ in ((0, .012), (21, -.012))]
    sc = [(0, .010 + .045 * (1 - math.cos(a_)), 1.24 + .075 * math.sin(a_)) for a_ in np.linspace(0, math.pi * .9, 9)]; o.append(tube('cello', [(0, -.012 * s, 1.20 * s)] + [(0, (p[1] - .02) * s, p[2] * s) for p in sc], .030 * s, 10)); o.append(rod('cello', (-.040 * s, .060 * s, 1.300 * s), (.040 * s, .060 * s, 1.300 * s), .042 * s, 24)); o.append(rod('cello', (-.052 * s, .060 * s, 1.300 * s), (.052 * s, .060 * s, 1.300 * s), .020 * s, 16))
    for sx in (-1, 1): o += [rod('ebony', (sx * .02, -.01, zz * s), (sx * .105 * s, -.01, zz * s), .008, 8, .010) for zz in (1.17, 1.235)] + [soft(turned('ebony', (sx * .125 * s, -.01, zz * s - .012), [(.006, 0), (.022, .006), (.022, .018), (.006, .024)], 12), 40) for zz in (1.17, 1.235)]
    o += [rod('steel', (0, .085 * s, -.60 * s), (0, .02, -.86 * s), .0085, 10), turned('ebony', (0, .085 * s, -.655 * s), [(.012, 0), (.028, .02), (.030, .05)], 14)]; place(o, loc, 0, Matrix.Rotation(back, 4, 'X') @ Matrix.Rotation(lean, 4, 'Y'))
cello((bx - .18, by + .02, .98), -.15, -.13)

# ---------- 谱架：九只，头像在网页里放上去，这里只有谱台、托、杆、三脚 ----------
DESK = {}
for who, (x_, y_, r_, foot) in SEAT['at'].items():
    fz = floor_z(round(foot)); X, D_ = at(x_, foot, fz); m2 = D_ / F; r = r_ * m2; zc = E - (y_ - Y0) * m2; ledge = zc - r * 1.0; lean = .16; w = r * 1.13; zt_ = zc + r * .30
    P = [(X - w * .94, D_ - .02, ledge), (X + w * .94, D_ - .02, ledge), (X + w, D_ + lean, zt_), (X - w, D_ + lean, zt_)]; add('desk', P + [(a, b + .016, c) for a, b, c in P], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1)], .004); tube('gun', [(p[0], p[1] + .008, p[2]) for p in P], .0125, 8, True)          # 一圈卷边，逆光时是一条亮线
    for f_ in (.35, .70): a = [P[0][i] * (1 - f_) + P[3][i] * f_ for i in range(3)]; b = [P[1][i] * (1 - f_) + P[2][i] * f_ for i in range(3)]; tube('gun', [(a[0] + .02, a[1] + .03, a[2]), (b[0] - .02, b[1] + .03, b[2])], .008, 6)
    box('gun', X - w * .98, X + w * .98, D_ - .10, D_ + .02, ledge - .012, ledge, .003); box('gun', X - w * .98, X + w * .98, D_ - .104, D_ - .092, ledge - .012, ledge + .024, .003)
    neck = ledge - (ledge - fz) * .45; rod('steel', (X, D_ + .02, ledge), (X, D_ + .02, neck), .0125, 14); rod('gun', (X, D_ + .02, neck), (X, D_ + .02, fz + .08), .021, 14); turned('gun', (X, D_ + .02, neck - .02), [(.022, -.03), (.033, -.025), (.033, .018), (.020, .03)], 16); rod('gun', (X + .03, D_ + .02, neck - .02), (X + .078, D_ + .02, neck - .02), .007, 8); turned('gun', (X + .082, D_ + .02, neck - .035), [(.004, 0), (.018, .006), (.018, .026), (.004, .032)], 12); turned('gun', (X, D_ + .02, ledge - .03), [(.014, -.02), (.026, -.01), (.026, .028)], 14); hub = fz + r * .58; turned('gun', (X, D_ + .02, hub), [(.023, -.03), (.036, -.024), (.036, .024), (.023, .03)], 16)
    for a in (-2.6, -.54, 1.57): f_ = (X + math.cos(a) * r * .62, D_ + .02 + math.sin(a) * r * .5, fz + .018); rod('gun', (X, D_ + .02, hub), f_, .0115, 10); m_ = [(X, D_ + .02, hub)[i] * .45 + f_[i] * .55 for i in range(3)]; rod('gun', (X, D_ + .02, fz + r * .20), m_, .007, 8); rod('ebony', (f_[0] - math.cos(a) * .03, f_[1] - math.sin(a) * .03, f_[2] + .014), (f_[0] + math.cos(a) * .02, f_[1] + math.sin(a) * .02, fz + .010), .017, 10)
    DESK[who] = (X, D_, fz, r)

# ---------- 观众席：一排排椅背，背对镜头 ----------
row = 0; d = FRONT - .95; zt = .30 if WIDE else .62
while row < 7 and F * (E - zt) / d + Y0 < H + PY + 160:
    w = 1.12; off = (row % 2) * .5 * w; i0 = int(12 / w)
    for i in range(-i0, i0 + 1):
        xx = i * w + off; a, b = xx - w * .455, xx + w * .455; box('velvet', a, b, d - .10, d + .06, zt - 1.0, zt - .012, .050); tube('velvet', [(a + .05, d - .088, zt - .030), (b - .05, d - .088, zt - .030)], .011, 8); box('velvet', a + .045, b - .045, d - .122, d - .09, zt - 1.0, zt - .135, .016); tube('velvet', [(a + .045, d - .118, zt - .9), (a + .045, d - .118, zt - .15), (a + .06, d - .118, zt - .135), (b - .06, d - .118, zt - .135), (b - .045, d - .118, zt - .15), (b - .045, d - .118, zt - .9)], .007, 8)          # 绒面椅背，上沿一道滚边，背后一块包边的软垫
        box('arm', b + .004, b + w * .09 - .004, d - .46, d + .10, zt - .215, zt - .165, .022); box('arm', b + .018, b + w * .09 - .018, d - .40, d + .06, zt - 1.1, zt - .20, .01); turned('brass', ((b + b + w * .09) / 2, d - .462, zt - .20), [(.012, 0), (.012, .004)], 10)
    row += 1; d -= .98 if WIDE else 1.05; zt += .30

# ---------- 光：一组一个名字，一组渲一遍 ----------
LAMPS = {}
DESKS = bpy.data.collections.new('谱架'); [DESKS.objects.link(o) for o in col.objects if o.data.materials[0].name in ('desk', 'gun')]
SEATS = bpy.data.collections.new('座椅'); [SEATS.objects.link(o) for o in col.objects if o.data.materials[0].name in ('velvet', 'arm')]
METAL = bpy.data.collections.new('铜件'); [METAL.objects.link(o) for o in col.objects if o.data.materials[0].name in ('fan', 'pipe', 'brass', 'gun', 'steel', 'cello')]
PIANO = bpy.data.collections.new('钢琴'); [PIANO.objects.link(o) for o in col.objects if o.data.materials and o.data.materials[0].name in ('lac', 'maple', 'bronze', 'steel', 'copper', 'brass')]
def lamp(group, kind, power, colour, pos, aim, glossy=True, streak=0., only=None, **kw):
    q = bpy.data.lights.new('l', kind); q.energy = power; q.color = lin(colour)
    for a, b in kw.items(): setattr(q, a, b)
    if streak:                                                       # 灯口有遮片：光里一道一道的
        q.use_nodes = True; t = q.node_tree; em = next(n for n in t.nodes if n.type == 'EMISSION'); g = t.nodes.new('ShaderNodeTexCoord'); v = t.nodes.new('ShaderNodeMapping'); v.inputs['Scale'].default_value = (17, 17, 0); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1; nz.inputs['Detail'].default_value = 3; mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .38; mr.inputs[2].default_value = .66; mr.inputs[3].default_value = 1 - streak; mr.inputs[4].default_value = 1 + streak
        t.links.new(g.outputs['Normal'], v.inputs[0]); t.links.new(v.outputs[0], nz.inputs['Vector']); t.links.new(nz.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], em.inputs['Strength'])
    o = bpy.data.objects.new('l', q); col.objects.link(o); o.location = pos; o.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = glossy
    if only: o.light_linking.receiver_collection = only
    LAMPS.setdefault(group, []).append(o); return o
MID = (FRONT + BACK) / 2; rad = math.radians
# top：正上方那道光柱，落在钢琴前头；正中的浅木墙跟着亮
lamp('top', 'SPOT', 5200, '#ffe0bc', (0, BACK + .2, 14), (.1, MID - .5, 0), spot_size=rad(40), spot_blend=1., shadow_soft_size=.16, streak=.35); lamp('top', 'SPOT', 5200, '#ffe8cc', (.3, BACK - .4, 14), (0, MID - .2, 0), spot_size=rad(24), spot_blend=.8, shadow_soft_size=.12, streak=.35)
lamp('top', 'AREA', 620, '#ffdcb0', (0, WALL - 1.0, 11), (0, WALL + .4, 6.5), size=1.4)
# back：台后吊杆上的两排逆光，给每样东西的上沿描一道边，地板迎着镜头反光
for s in (-1, 1):
    lamp('back', 'SPOT', 3600, '#ffc890', (s * 5.6, WALL - 1.0, 11.5), (s * 1.6, MID - 1.2, 0), spot_size=rad(58), spot_blend=.9, shadow_soft_size=.10); lamp('back', 'SPOT', 1500, '#ff9a68', (s * 9.0, WALL - 1.4, 10.5), (s * 5.2, MID - .6, 0), spot_size=rad(60), spot_blend=1., shadow_soft_size=.12)
lamp('back', 'AREA', 120, '#fff0dc', (1.2, BACK + 1.6, 6.2), (1.0, pd + PW, 2.6), shape='RECTANGLE', size=5, size_y=.22, only=PIANO)          # 琴盖的亮边
# red：两边的墙洗成红的，从上往下擦着墙走，竖条的棱才立得起来
for s in (-1, 1):
    lamp('red', 'AREA', 820, '#ff3a26', (s * 8.8, WALL - .9, 10.5), (s * 6.2, WALL + .3, 2.6), shape='RECTANGLE', size=5.5, size_y=.5); lamp('red', 'AREA', 120, '#ff5a3c', (s * 3.0, WALL - 3.4, 6.4), (s * 7.6, WALL - .8, 2.4), size=.6); lamp('red', 'AREA', 60, '#ff5a40', (s * 9.8, MID - 1, 4.2), (s * 2.5, MID, .4), size=1.2)
    lamp('red', 'AREA', 34, '#ff4a2c', (s * 5.4, WALL - .55, TOP + .05), (s * 5.6, WALL + .3, 5.), shape='RECTANGLE', size=7.0, size_y=.12)          # 墙脚朝上的一排地灯
# gold：只照铜的东西：扇形反光板、管风琴、折椅
lamp('gold', 'AREA', 260, '#ffd9a0', (UX(CX - 200, WALL - 4), WALL - 4.5, 7.5), (fx, fd, TOP + 1.1), shape='RECTANGLE', size=1.6, size_y=.35, only=METAL); lamp('gold', 'AREA', 260, '#ffd9a0', (UX(CX + 150 * k, WALL - 4), WALL - 4.0, 7.5), (UX(CX + 270 * k, WALL), WALL - .3, TOP + 2.2), shape='RECTANGLE', size=1.2, size_y=.35, only=METAL); lamp('gold', 'AREA', 90, '#ffe0b8', (bx - 3.0, by - 3.2, 7.0), (bx - .1, by, 1.2), shape='RECTANGLE', size=.5, size_y=1.6, only=METAL)
# desk：谱架迎面一点斜光，黑漆面上有一道从亮到暗的过渡
lamp('desk', 'AREA', 420, '#ffd8bc', (-7.5, FRONT - 3.5, 9.5), (0, MID, 1.6), shape='RECTANGLE', size=2.5, size_y=2.5, only=DESKS)
# seat：观众席，台上的光漫过来，椅背上沿一道红边
lamp('seat', 'AREA', 300, '#ff8a60', (0, FRONT + 2.6, 7.0), (0, FRONT - 2.6, .4), shape='RECTANGLE', size=13, size_y=.5); lamp('house', 'AREA', 420, '#ff7a58', (0, FRONT - 8.5, 7.0), (0, FRONT - 2.2, .2), shape='RECTANGLE', size=15, size_y=1.2, only=SEATS)
# fill：台前一点补光；钢琴里面单给一盏，金架子亮了，琴盖才映得出东西
lamp('fill', 'AREA', 90, '#dcb0a0', (0, FRONT - 3, 11), (0, MID, .8), shape='RECTANGLE', size=11, size_y=2); lamp('piano', 'SPOT', 1500, '#ffdca8', (pl + PL * .62, FRONT - 1.2, 8.2), (pl + PL * .50, pd + PW * .62, 1.95), spot_size=rad(22), spot_blend=.8, shadow_soft_size=.10)
# dim：灯灭以后剩下的
lamp('dim', 'AREA', 48, '#a8a0b4', (0, MID + 1, 13), (0, MID, 0), size=4); lamp('dim', 'AREA', 100, '#c8b8b4', (.8, BACK + 1.6, 6.4), (1.0, pd + PW, 2.4), shape='RECTANGLE', size=5, size_y=.3, only=PIANO); lamp('dim', 'SPOT', 420, '#b9b4c8', (-2.5, WALL - 1.2, 12), (0, MID - 1, 0), spot_size=rad(64), spot_blend=1., shadow_soft_size=.3)
for s in (-1, 1): lamp('dim', 'AREA', 110, '#ff3430', (s * 8.5, WALL - 1.2, 10), (s * 6.0, WALL + .2, 3.0), shape='RECTANGLE', size=6, size_y=.6)
lamp('dim', 'AREA', 40, '#c05040', (0, FRONT + 2.4, 7), (0, FRONT - 2.4, .4), shape='RECTANGLE', size=13, size_y=.5)
for i, (who, (X, D_, fz, r)) in enumerate(DESK.items()): lamp(f's{i}', 'SPOT', 9000, '#ffe6c4', (X, D_ + (-.9 if who == '黑键' else 1.6), 13), (X, D_ - .02, fz), spot_size=2 * math.atan(r * 2.05 / 13), spot_blend=.28, shadow_soft_size=.07)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)

# ---------- 镜头、出图 ----------
fw, fh = W + 2 * PX, H + 2 * PY; big = max(fw, fh); c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); col.objects.link(cam); S.camera = cam; cam.location = (0, 0, E); cam.rotation_euler = (math.pi / 2, 0, 0)
c.sensor_fit = 'HORIZONTAL' if fw >= fh else 'VERTICAL'; c.sensor_width = c.sensor_height = 36; c.lens = F / big * 36; c.shift_y = -(H / 2 - Y0) / big; c.clip_start = .1
q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = round(fw * zoom), round(fh * zoom); q.resolution_percentage = 100; q.use_persistent_data = True; y = S.cycles; y.samples = samples; y.use_adaptive_sampling = True; y.adaptive_threshold = .015; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = 'ACCURATE'; y.max_bounces = 7; y.diffuse_bounces = 3; y.glossy_bounces = 4; y.volume_bounces = 0; y.sample_clamp_indirect = 6; y.caustics_reflective = False; y.caustics_refractive = False; y.use_light_tree = True
if CROP: q.use_border = q.use_crop_to_border = True; q.border_min_x, q.border_max_x = (CROP[0] + PX) / fw, (CROP[2] + PX) / fw; q.border_max_y, q.border_min_y = 1 - (CROP[1] + PY) / fh, 1 - (CROP[3] + PY) / fh
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', d_.type == 'METAL') for d_ in p.devices]; y.device = 'GPU'
except Exception as e: print('用处理器渲', e)
VL = S.view_layers[0]; out = ROOT / f'out/orgs/afterglow/hall_{which}{"_crop" if CROP else ""}'; out.mkdir(parents=True, exist_ok=True); im = q.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'
import OpenImageIO as oiio
def read(f_):
    f = oiio.ImageInput.open(str(f_)); D = {}; k_ = 0
    while f.seek_subimage(k_, 0):
        s = f.spec(); a = f.read_image(k_, 0, 0, s.nchannels, 'float')
        for i, nme in enumerate(s.channelnames): D[nme if '.' in nme else f'{s.getattribute("name")}.{nme}'] = a[..., i]
        k_ += 1
    f.close(); return D
def pick(D, key, ch): return np.stack([next(v for n_, v in D.items() if key in n_ and n_.endswith('.' + c_)) for c_ in ch], -1).astype(np.float32)
def shoot(name, lamps, first=False):
    for g, os_ in LAMPS.items():
        for o in os_: o.hide_render = g not in lamps
    t1 = time.time(); VL.use_pass_z = VL.use_pass_normal = VL.use_pass_object_index = first; q.filepath = str(out / f'_{name}.exr'); bpy.ops.render.render(write_still=True); D = read(q.filepath); np.save(out / f'{name}.npy', pick(D, 'Combined', 'RGB').astype(np.float16))
    if first: one = lambda key: next(v for n_, v in D.items() if key in n_).astype(np.float32); np.savez(out / 'geo.npz', depth=one('Depth'), normal=pick(D, 'Normal', 'XYZ').astype(np.float16), index=one('Index').astype(np.uint8), names=np.array([f'{v}:{k__}' for k__, v in IDX.items()]), who=np.array(list(DESK)), zoom=zoom, crop=np.array(CROP or [-PX, -PY, W + PX, H + PY]))
    pathlib.Path(q.filepath).unlink(); print('渲好', name, round(time.time() - t1), '秒', flush=True)
print('搭好', round(time.time() - T0), '秒，', len(S.objects), '件', flush=True); todo = [g for g in LAMPS if not ONLY or g in ONLY]
for i, g in enumerate(todo): shoot(g, (g,), i == 0)
# air：空气里的光。东西全换成黑的，台上罩一团薄雾，只开正上方那道光
if not ONLY or 'air' in ONLY:
    for o in S.objects:
        if o.type in ('MESH', 'CURVE'): o.data.materials.clear(); o.data.materials.append(M['black'])
    f_ = bpy.data.materials.new('fog'); f_.use_nodes = True; t = f_.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeVolumeScatter'); a.inputs['Density'].default_value = .035; a.inputs['Anisotropy'].default_value = .25; b = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0], b.inputs['Volume']); M['fog'] = f_; IDX['fog'] = 200; box('fog', -10, 10, FRONT - .5, WALL + .3, .001, 14.5)
    M['black'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; q.resolution_percentage = 50; y.samples = max(96, samples); y.adaptive_threshold = .01; y.denoising_input_passes = 'RGB'; LAMPS['air'] = LAMPS['top'][:2]; [setattr(o, 'hide_render', False) for o in LAMPS['air']]; top = LAMPS.pop('top'); top[2].hide_render = True; shoot('air', ('air',))
print('出图', out, '共', round(time.time() - T0), '秒')
