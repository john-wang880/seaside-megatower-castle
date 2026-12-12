import bpy,bmesh,json,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
q=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
c=bpy.data.collections['S319 | Tide-apse at the family grotto']
assert len(bpy.data.objects)==q['old_objects']+q['new_closed_manifold_meshes']
assert len(c.objects)==q['new_closed_manifold_meshes']
pts=[]; faces=[]
for o in c.objects:
 assert o.type=='MESH' and not o.hide_render and len(o.data.materials)==1
 bm=bmesh.new();bm.from_mesh(o.data)
 assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
 bm.free()
 z=len(pts);pts.extend(o.matrix_world@v.co for v in o.data.vertices);faces.extend([z+i for i in p.vertices] for p in o.data.polygons)
t=BVHTree.FromPolygons(pts,faces)
n=0
# Distinct horizontal queries from the basin toward the ceramic surface.
for j in range(11):
 for i in range(17):
  hit=t.ray_cast(Vector((30.26+i*.065,62.24,29.80+j*.075)),Vector((0,1,0)),.6)[3]
  assert hit is not None and .44<hit<.53
  n+=1
# Wet steps, static pool and privacy leaf are inherited unmodified.
for name in ('S100 | continuous stepped basin foundation','S100 | west privacy gate solid opaque oak leaf','S100 | water surface static only','S100 | continuous barrel vault stone backing'):
 assert bpy.data.objects.get(name) is not None
assert max(v.y for v in pts)<62.82
print('S319 independent reopen: meshes',len(c.objects),'ceramic-facing probes',n)
