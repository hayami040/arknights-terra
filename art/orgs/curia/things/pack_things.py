"""把画好的十五张手稿收进网页：site/orgs/curia/things/ 和 things.js（每张多大、东西本身占哪一块）。用法：python3 -I art/orgs/curia/things/pack_things.py"""
import json, pathlib, shutil
R = pathlib.Path(__file__).resolve().parents[4]; F, T = R / 'out/orgs/curia/things', R / 'site/orgs/curia/things'; T.mkdir(exist_ok=True); all_ = {}
for f in sorted(F.glob('*.json')):
    for tail in ('', '-shape'): shutil.copyfile(F / f'{f.stem}{tail}.webp', T / f'{f.stem}{tail}.webp')
    all_[f.stem] = json.loads(f.read_text())
(R / 'site/orgs/curia/things.js').write_text('// 每张手稿多大（像素），东西本身占哪一块 [左, 上, 右, 下]（0 到 1）。art/orgs/curia/things/pack_things.py 出的，不手改\nexport const THINGS = ' + json.dumps(all_) + '\n'); print(len(all_), '张', sum(p.stat().st_size for p in T.iterdir()) // 1024, 'K')
