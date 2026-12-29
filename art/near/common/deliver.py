"""交成品：3200 宽的四个文件抄到 out/near/<国>/（final.png、base.png、boxes.json、meta.json），成品再抄一份到 粗样/近景_<国名>_成品.png（旧的挪进 粗样/versions/，不覆盖）。
检查没全过就不交。用法：go.sh <国> deliver [--tag 代号]"""
import pathlib, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import nation, cv2
sys.argv += [] if '--w' in sys.argv else ['--w', '3200']; L, opt, ARGS = nation.args(__doc__); R = nation.ROOT; W = L['wdir']
if L['w'] < 3000: nation.die('只交 3200 宽的')
for n in ('final.png', 'base.png', 'boxes.json', 'meta.json'):
    if not (W / n).exists(): nation.die(f'缺 {n}，先跑 paint --w 3200')
c = nation.COMMON / 'check.py'; own = L['home_dir'] / 'check.py'; r = subprocess.run([sys.executable, '-I', str(own if own.exists() else c), *sys.argv[1:]], capture_output=True, text=True); print(r.stdout)
if r.returncode: nation.die('检查没全过，不交')
a, b = cv2.imread(str(W / 'final.png')).shape[:2], cv2.imread(str(W / 'base.png')).shape[:2]
if a != (2000, 3200) or a != b: nation.die(f'大小不对：{a} {b}')
top = R / 'out/near' / L['dir']; [shutil.copy2(W / n, top / n) for n in ('final.png', 'base.png', 'boxes.json', 'meta.json')]; print('交到', top.relative_to(R))
if L['id'] != 'yan' and not L['dir'].startswith('_'):
    f = R / '粗样' / f'近景_{L["name"]}_成品.png'
    if f.exists() and f.read_bytes() != (W / 'final.png').read_bytes():
        v = R / '粗样/versions'; v.mkdir(exist_ok=True); i = 1
        while (v / f'近景_{L["name"]}_成品_v{i}.png').exists(): i += 1
        f.rename(v / f'近景_{L["name"]}_成品_v{i}.png')
    shutil.copy2(W / 'final.png', f); print('成品', f.relative_to(R))
