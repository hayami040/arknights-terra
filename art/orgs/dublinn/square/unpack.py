"""把 burn.py 存的火拆成 march.py 读得懂的数组。Blender -b --factory-startup --python unpack.py -- <火的文件夹> <存哪> <起,止,步>"""
import bpy, sys, os, json, numpy as np, openvdb
from mathutils import Vector as V
SRC, OUT, R = sys.argv[sys.argv.index('--') + 1:][:3]; a, b, s = map(int, R.split(',')); os.makedirs(OUT, exist_ok=True)
with bpy.data.libraries.load(SRC + '/dom.blend') as (x, y): y.objects = ['dom']
o = y.objects[0]; bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); low = o.matrix_world @ V(o.bound_box[0])
for i in range(a, b + 1, s):
    g = openvdb.read(f'{SRC}/noise/fluid_noise_{i:04d}.vdb', 'flame_noise'); lo, hi = g.evalActiveVoxelBoundingBox(); d = np.zeros([hi[k] - lo[k] + 3 for k in range(3)], np.float32); g.copyToArray(d, ijk=[q - 1 for q in lo]); v = g.transform.indexToWorld((1, 1, 1))[0]; np.save(f'{OUT}/{i:04d}.npy', d.astype(np.float16)); json.dump(dict(low=[low[k] + (lo[k] - 1 + .5) * v for k in range(3)], voxel=v, top=float(d.max())), open(f'{OUT}/{i:04d}.json', 'w'))
