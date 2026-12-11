"""Reopen check for the original stair route and the new wall layer."""
import bpy,bmesh,sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene; q=json.loads(Path(sys.argv[-1]).read_text())
c=bpy.data.collections["S316 | North stair turning wall"]
assert len(s.objects)==q["scene_objects"] and sum(o.name.startswith("S315 |") for o in s.objects)==38
assert sum(o.name.startswith("S233 | Flight") and "nosing" in o.name for o in s.objects)==36
items=[o for o in c.objects if o.type=="MESH"];lights=[o for o in c.objects if o.type=="LIGHT"]
assert len(items)==q["closed_solids"]==48 and len(lights)==2
vs=[];fs=[]
for o in items:
 b=bmesh.new();b.from_mesh(o.data)
 assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>1e-8,o.name
 b.free()
 j=len(vs);vs.extend(o.matrix_world@p.co for p in o.data.vertices)
 fs.extend(tuple(j+i for i in f.vertices) for f in o.data.polygons)
v=BVHTree.FromPolygons(vs,fs)
assert max(p.y for p in vs)<51.637 and min(p.z for p in vs)>44.20
count=0
for j in range(13):
 for i in range(48):
  assert v.ray_cast(Vector((40.51+.080*i,51.657+.102*j,43.0)),Vector((0,0,1)),2.55)[0] is None
  count+=1
assert all(51.63<o.location.y<51.66 for o in lights)
for x in (41.32,43.48):
 for off in (-.22,0,.22):
  assert v.ray_cast(Vector((x+off,51.29,44.80)),Vector((0,1,0)),.163)[0] is not None
print(f"Verified 48 manifold solids, 2 modeled lights, retained nosings, {count} clear local turn rays.")
