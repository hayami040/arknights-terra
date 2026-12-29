"""从已渲染的 render.npz 提取各档推进图的高度图（640×400 灰度 PNG），供网页 WebGL 做逐像素高度重投影，
消除高楼/高塔与背景地面之间的视差抖动和重影。不改原图、不动莱茵。

用法（在项目文件夹里）：
  art/r.sh tools/site/build_depth.py [<代号> …]     不写代号就给除莱茵外所有已登记的组织生成
"""
import json
import pathlib
import subprocess
import sys

import cv2
import numpy as np

PROJECT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / 'art/near/_push'))
import push_lib as P  # noqa: E731, E402

SIZE = (640, 400)
DATA = PROJECT / 'site/data'


def export_depth(npz_path, out_png):
    """从 render.npz 的 Position[..., 2] 导出 640×400 8-bit 高度图，返回 [zMin, zMax]；若全图几乎平坦返回 None"""
    r = np.load(npz_path)
    z = r['Position'][..., 2].astype(np.float32)
    valid = np.isfinite(z) & (np.abs(z) < 500.0)
    if not valid.any():
        return None
    z_lo = float(z[valid].min())
    z_hi = float(z[valid].max())
    if z_hi - z_lo < 0.25:
        return None
    z_clean = np.where(valid, z, z_lo)
    small = cv2.resize(z_clean, SIZE, interpolation=cv2.INTER_NEAREST)
    q8 = np.clip(np.round((small - z_lo) / (z_hi - z_lo) * 255.0), 0, 255).astype(np.uint8)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_png), q8, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    return [round(z_lo, 3), round(z_hi, 3)]


def run_org(code):
    push_file = DATA / f'orgs/{code}_push.json'
    entry_file = DATA / f'orgs/{code}_entry.json'
    if not push_file.exists() or not entry_file.exists():
        print(f'跳过 {code}（缺 push/entry 数据）')
        return 0
    push = P.Push(code)
    pdata = json.loads(push_file.read_text())
    edata = json.loads(entry_file.read_text())
    img_dir = PROJECT / f'site/orgs/{code}/img'

    total_bytes = 0
    # Level 0: country near-view
    near_npz = push.pictures(None, 3200) / 'render.npz'
    if near_npz.exists():
        out0 = img_dir / 'depth-0.png'
        rng = export_depth(near_npz, out0)
        if rng:
            info = {'file': f'orgs/{code}/img/depth-0.png', 'range': rng}
            pdata['nearDepth'] = info
            edata['push']['nearDepth'] = info
            total_bytes += out0.stat().st_size

    # Levels 1..K
    for i, lv in enumerate(pdata['levels']):
        tag = str(i + 1)
        npz = push.pictures(tag, 3200) / 'render.npz'
        if not npz.exists():
            npz = push.pictures(tag, 1600) / 'render.npz'
        if not npz.exists():
            continue
        out_k = img_dir / f'depth-{tag}.png'
        rng = export_depth(npz, out_k)
        if rng:
            info = {'file': f'orgs/{code}/img/depth-{tag}.png', 'range': rng}
            lv['depth'] = info
            edata['push']['levels'][i]['depth'] = info
            total_bytes += out_k.stat().st_size
        else:
            lv.pop('depth', None)
            edata['push']['levels'][i].pop('depth', None)

    push_file.write_text(json.dumps(pdata, ensure_ascii=False, indent=1))
    entry_file.write_text(json.dumps(edata, ensure_ascii=False, separators=(',', ':')))
    print(f'{code:<14} {len(pdata["levels"]):2d} 档，共 {total_bytes // 1024:4d} KB', flush=True)
    return total_bytes


def main():
    orgs = json.loads((DATA / 'orgs.json').read_text())
    codes = sys.argv[1:] or [c for c in sorted(orgs) if c != 'rhine']
    grand = sum(run_org(c) for c in codes)
    print(f'合计 {len(codes)} 家，高度图总计 {grand / 1024 / 1024:.2f} MB')
    subprocess.run([str(PROJECT / 'art/r.sh'), str(PROJECT / 'tools/site/build_org.py'), '--gather'], check=True)


if __name__ == '__main__':
    main()
