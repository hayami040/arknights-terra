"""出“地形图”：art/r.sh art/orgs/athenus/clay/bake.py <放哪个文件夹> <边长> front 0 1 …  或  back"""
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import fields
from concurrent.futures import ProcessPoolExecutor

def one(job):
    where, n, side, i = job
    t = time.time()
    d = fields.front(i, n) if side == 'front' else fields.back(n)
    np.savez(where / (f'front-{i}.npz' if side == 'front' else 'back.npz'), **{k: v.astype(np.float32 if k in ('z', 'cover') else np.float16) for k, v in d.items()})
    return f'{side} {i} {time.time() - t:.0f} 秒'

if __name__ == '__main__':
    where, n, side = pathlib.Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    where.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        for line in pool.map(one, [(where, n, side, int(i)) for i in (sys.argv[4:] or [0])]): print(line, flush=True)
