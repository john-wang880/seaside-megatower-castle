import bpy,sys,json,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
q=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
c=bpy.data.collections['S318 | Tidehall paired serving alcoves']
assert len(c.objects)==q['new_manifold_solids'] and len(bpy.data.objects)==q['current_object_count']
assert len(bpy.data.objects)-len(c.objects)==q['original_object_count']
assert len([o for o in bpy.data.objects if o.name.startswith('S99 | niche chased tide emblem')])==3
assert bpy.data.objects.get('S99 | long oak banquet table slab') and any(o.name.startswith('S317 |') for o in bpy.data.objects)
trees=[]
for o in c.objects:
 bm=bmesh.new();bm.from_mesh(o.data)
 assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges);bm.free()
 vv=[o.matrix_world@a.co for a in o.data.vertices]
 assert max(v.y for v in vv)<51.70
 trees.append((o.name,BVHTree.FromPolygons(vv,[list(p.vertices) for p in o.data.polygons])))
def hit(pt,d,dist):
 a=[]
 for n,b in trees:
  q=b.ray_cast(pt,d,dist)
  if q[0] is not None:a.append((q[3],n,q[0]))
 return min(a,default=(dist,'',None))
n=0
for x in (29.65,36.30):
 for i in range(27):
  for j in range(5):
   zz,nn,p=hit((x-.473+i*.0366,51.317+j*.0726,41.06),(0,0,-1),.40)
   assert 'Continuous chamfered serving surface' in nn and abs(p.z-40.907)<.001
   n+=1
for i in range(31):
 for j in range(3):
  x=28.55+i*.31;y=51.745+j*.22
  assert hit((x,y,42.15),(0,0,-1),2.1)[2] is None
print(f'S318 validated: {n} independent countertop probes; 93 aisle probes; all new geometry manifold.')
