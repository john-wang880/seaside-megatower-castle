"""Independently reopen the built gate and check the untouched walking envelope."""
import bpy,bmesh,sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
q=json.loads(Path(sys.argv[-1]).read_text())
items=list(bpy.data.collections["S315 | Watch ready-room portal"].objects)
assert len(items)==q["added_closed_solids"]==38 and len(s.objects)==q["scene_objects"]
assert sum(o.name.startswith("S314 |") for o in s.objects)==24
v=[];f=[]
for o in items:
 b=bmesh.new();b.from_mesh(o.data)
 assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-7,o.name
 b.free()
 i=len(v);v.extend(o.matrix_world@p.co for p in o.data.vertices)
 f.extend(tuple(i+k for k in p.vertices) for p in o.data.polygons)
bv=BVHTree.FromPolygons(v,f)
assert min(p.y for p in v)>32.19 and max(p.y for p in v)<32.54
assert all(bv.ray_cast(Vector((8.30+i*.049,30.95,29.032+j*.06)),Vector((0,1,0)),2.7)[0] is None for i in range(20) for j in range(37))
for x in (7.89,9.51):
 for z in (29.135,29.5,30.02,30.68,31.35):
  p,*_=bv.ray_cast(Vector((x,32.60,z)),Vector((0,-1,0)),.3)
  assert p is not None and p.y>32.413
print("Verified 38 manifold solids, 740 unobstructed opening probes, 10 backed pier probes.")
