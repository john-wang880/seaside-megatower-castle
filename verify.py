import bpy,bmesh,json,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
q=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
l=bpy.data.collections['S321 | Shellstone vault over the household threshold']
assert len(l.objects)==q['new_closed_manifold_meshes'] and len(bpy.data.objects)==q['old_objects']+len(l.objects)
V=[];F=[]
for o in l.objects:
 bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 bm.free();n=len(V);V.extend(o.matrix_world@v.co for v in o.data.vertices);F.extend([[n+i for i in p.vertices] for p in o.data.polygons])
t=BVHTree.FromPolygons(V,F)
assert min(a.z for a in V)>31.34
assert max(a.z for a in V)<32.106
for k in range(31):
 y=42.23+.099*k
 for j in range(9):
  x=5.96+.14*j
  hit=t.ray_cast(Vector((x,y,31.23)),Vector((0,0,1)),1)[0]
  assert hit is not None and hit.z>31.39,(x,y,hit)
for name in ('S89 | north wing continuous floor','S89 | west corridor interior lining','S89 | private wing corridor wall pier','S89 | ceiling lantern 0 warm face'):
 assert bpy.data.objects.get(name) is not None
print('S321 cold geometry: 279 continuous soffit queries and retained floor, walls, lantern')
