"""给一家建推进图的文件夹 art/near/_<代号>/：把那一国的近景文件夹复制过来，去掉人、线、字，换上推进用的三份脚本。原件只读。
用法（在项目文件夹里）：art/r.sh art/near/_push/new.py <代号> <国> <城的代号>          如 rhine columbia rhine
城的代号是 art/near/<国>/nation.json 里 cities 或 hamlets 的键，不是中文名。已经有这个文件夹时停下，不覆盖。"""
import json
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import push_lib as P  # noqa: E402
import nation  # noqa: E402

if len(sys.argv) != 4:
    P.stop(__doc__)
code, near, city = sys.argv[1:]
home = P.NEAR / f'_{code}'
if home.exists():
    P.stop(f'已经有 {home.relative_to(P.ROOT)}，不覆盖')
source = nation.load(near)
raw = P.load(P.NEAR / near / 'nation.json')
P.index_of(raw, city)
home.mkdir()
SKIP = {'ground.py', 'scene.py', 'compose.py', 'title_draw.py', 'make_title.py'}
for file in sorted((P.NEAR / near).iterdir()):
    if file.suffix == '.py' and file.name not in SKIP:
        shutil.copyfile(file, home / file.name)
for name in ('ground.py', 'scene.py', 'compose.py'):
    shutil.copyfile(P.HERE / '模板' / name, home / name)
# 尺度写死成近景的：不写的话会按推近后的画面宽重算，山高、花纹都变了
raw.update(title=None, home={}, ties=[], out=[], fixed=[], people={}, curve={}, keep=[], scale=source['S'],
           note=f'{code} 推近用的副本，由 art/near/_push/new.py 从 art/near/{near}/ 复制。镜头在 view_1.json 起的几份里')
(home / 'nation.json').write_text(json.dumps(raw, ensure_ascii=False, indent=1))
(home / 'push.json').write_text(json.dumps({'near': near, 'city': city, 'end': None, 'smooth': []}, ensure_ascii=False, indent=1))
print(f'建好 {home.relative_to(P.ROOT)}。下一步挑最后停在哪：art/r.sh art/near/_push/roof.py {near} {city}')
