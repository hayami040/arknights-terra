"""读一国的数据，算出和取景宽度有关的一切。所有步骤（Blender 里也是）都从这里拿路径和数字，别处不再写死。
尺度：S = 这一国画面中线看到多宽 ÷ 炎国看到多宽（247.46 个地图单位）。炎国的 S 正好是 1，所以炎国的数字一个不变；小框国家的长度、高度都乘 S。"""
import json, math, pathlib, re, sys
COMMON = pathlib.Path(__file__).resolve().parent; NEAR = COMMON.parent; ART = NEAR.parent; ROOT = ART.parent
REF = 2 * 288 * math.tan(math.radians(46.5) / 2)
VERSION = {'d': ('art/d/terra_d.json', 'out/terra_world_d.npz', 'out/terra_hex_d.json'), 'c': ('art/c/terra_c.json', 'out/terra_world_c.npz', 'out/terra_hex.json')}
SUN_OK = {'el', 'energy', 'color', 'angle', 'note'}


def die(s): print('停下：' + s, file=sys.stderr); sys.exit(2)


def paths(d):
    """脚本先找本国文件夹，再找 common，再找 art/。所以把 common 里某个脚本复制到本国文件夹，就只有本国用改过的那份"""
    for p in (ART, COMMON, NEAR / d):
        p = str(p)
        if p in sys.path: sys.path.remove(p)
        sys.path.insert(0, p)


def footprint(c, pitch):
    """画面四角落在地面上的位置（地图坐标）：x 最小、y 最小、x 最大、y 最大"""
    p = math.radians(pitch); t = math.tan(math.radians(c['fov']) / 2); P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            v = (sx * t, math.cos(p) + sy * t * .625 * math.sin(p), -math.sin(p) + sy * t * .625 * math.cos(p))
            if v[2] > -.05: die('镜头太广，画面上沿看到了天边：把 fov 调小（80 以下最稳）')
            s = c['dist'] * math.sin(p) / -v[2]; P.append((c['target'][0] + s * v[0], c['target'][1] + c['dist'] * math.cos(p) - s * v[1]))
    xs, ys = zip(*P); return min(xs), min(ys), max(xs), max(ys)


def load(d, tag=None, draft=False):
    """d 是 art/near/ 下的文件夹名；tag 是取景代号（读 view_<tag>.json 盖在 nation.json 上）"""
    if d in ('common', 'versions', '__pycache__') or '/' in d or not (NEAR / d / 'nation.json').exists(): die(f'没有 art/near/{d}/nation.json。先跑 art/near/common/go.sh {d} new')
    home = NEAR / d; f = home / 'nation.json'; L = json.load(open(f)); f0 = f
    if tag:
        f = home / f'view_{tag}.json'
        if not f.exists(): die(f'没有 {f.relative_to(ROOT)}')
        V = json.load(open(f)); L['people'] = {**L.get('people', {}), **V.get('people', {})}; L['cities'] = {k: {**q, **V.get('cities', {}).get(k, {})} for k, q in L['cities'].items()}; L.update({k: v for k, v in V.items() if k not in ('people', 'cities')})
    if not d.startswith('_') and L['id'] != d: die(f'nation.json 里 id 写的是 {L["id"]}，文件夹是 {d}')
    ver = L.get('world', 'd')
    if ver == 'c' and L['id'] != 'yan': die('C 版地形只给炎国回归测试用，其他国家一律用 D 版：把 nation.json 里的 "world" 删掉')
    far, world, hexf = (ROOT / p for p in VERSION[ver]); FAR = json.load(open(far))
    bad = set(L.get('sun', {})) - SUN_OK
    if bad: die(f'nation.json 的 sun 里不能写 {sorted(bad)}：太阳方向固定跟远景（北偏东 20 度），只能改高度 el、强度 energy、颜色 color')
    L.setdefault('cities', {}); L.setdefault('hamlets', {}); L.setdefault('people', {}); L.setdefault('ties', []); L.setdefault('out', []); L.setdefault('home', {}); L.setdefault('marks', {}); L.setdefault('title', None); L.setdefault('name', L['id'])
    if len(L['cities']) > 10: die('城最多 10 座，再多的写进 hamlets')
    if len(L['hamlets']) > 20: die('小地方最多 20 个')
    both = set(L['cities']) & set(L['hamlets'])
    if both: die(f'城和小地方重名：{both}')
    for t in L['ties']:
        if len(t) != 3: die(f'ties 每条写 [甲, 乙, 强度]：{t}')
    for t in L['out']:
        if len(t) != 4 or len(t[3]) != 2: die(f'out 每条写 [本国的人, 外面的人, 真实强度, [外面那人在远景里的 x, y]]：{t}')
    c = L['camera']; pitch, yaw = FAR['camera']['pitch'], FAR['camera']['yaw']
    if set(c) - {'target', 'dist', 'fov', 'note'}: die('camera 只能写 target、dist、fov；俯角和朝向固定跟远景')
    span = 2 * c['dist'] * math.tan(math.radians(c['fov']) / 2); S = float(L.get('scale', span / REF)); V = float(min(S, 1.0) * L.get('relief', 1)); sun = {**FAR['sun'], **{k: v for k, v in L.get('sun', {}).items() if k != 'note'}}
    fp = footprint(c, pitch); n = min(max(20 / math.tan(math.radians(sun['el'])), 55), 120) * S; e = (20 + .34 * (n / S - 55)) * S
    crop = L.get('crop') or [math.floor(fp[0] - 20 * S), math.floor(fp[1] - n), math.ceil(fp[2] + e), math.ceil(fp[3] + 16 * S)]          # 北边多留一截，山影才照得进来
    out = ROOT / 'out/near' / d if not tag else ROOT / 'out/near' / d / ('view_' + tag)
    L.update(dir=d, tag=tag, home_dir=home, file=f, base_file=f0, far=FAR, far_file=far, world_file=world, hex_file=hexf, S=S, V=V, span=span, SUN=sun, SKY=L.get('sky', FAR['sky']), SKY_E=L.get('sky_energy', FAR['sky_energy']), pitch=pitch, yaw=yaw, crop=crop, res=float(L.get('res', .15 * S)), foot=fp, out_dir=out, ver=ver, has_sea=L.get('sea', True) is not False, draft=draft)
    L['ground'] = out / ('ground_draft.npz' if draft else 'ground.npz'); return L


def args(doc):
    """命令行：<国家文件夹> [--tag 取景代号] [--w 宽] …。返回 (数据, 取参数的函数, 剩下的参数)"""
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if not A or A[0].startswith('-'): die(doc)
    opt = lambda n, d=None: (type(d) if d is not None else str)(A[A.index('--' + n) + 1]) if '--' + n in A else d
    L = load(A[0], opt('tag'), '--draft' in A); L['w'] = int(opt('w', '1600')); L['wdir'] = L['out_dir'] / (('draft_' if L['draft'] else '') + str(L['w'])); paths(A[0]); return L, opt, A


def sig(L):
    """渲染用到的城和光的记号：改了这些，旧渲染就不能用了"""
    c = {n: {k: v for k, v in q.items() if k in ('at', 'r', 'rot', 'hz', 'sit', 'hook', 'block')} for n, q in {**L['cities'], **L['hamlets']}.items()}; return json.dumps([c, {k: v for k, v in L['SUN'].items()}, L['SKY'], L['SKY_E'], L['has_sea']], sort_keys=True, ensure_ascii=False)


def key(s): return re.split('[（(]', s)[0]
