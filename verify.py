import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
q=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text());coll=bpy.data.collections['S320 | West headland broken bedding']
assert len(bpy.data.objects)==q['old_objects']+6 and len(coll.objects)==6
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
host=tree(bpy.data.objects[q['ground']]);n=0;exposed=0
for o in coll.objects:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1;bm.free()
 lower=len(o.data.vertices)//2;vv=o.data.vertices
 for v in list(vv)[lower+6::26]:
  a=v.co;z=host.ray_cast(Vector((a.x,a.y,23)),Vector((0,0,-1)),30)[0]
  assert z and 1.14<z.z-a.z<1.16;n+=1
 for v in list(vv)[6:lower:26]:
  a=v.co;z=host.ray_cast(Vector((a.x,a.y,23)),Vector((0,0,-1)),30)[0]
  if a.z-z.z>.3:exposed+=1
assert exposed>100
assert all(-54 < v.co.x < -40 and -110 < v.co.y < -81 for o in coll.objects for v in o.data.vertices)
print('S320 independent reopen: host depth',n,'exposed crown samples',exposed)
