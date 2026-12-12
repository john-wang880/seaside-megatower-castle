import bpy,sys,json,bmesh,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene; d=bpy.context.evaluated_depsgraph_get()
q=json.loads(Path(sys.argv[-1]).read_text())
old=bpy.data.objects['Western citadel_West_Sea stack basalt']
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
base=bvh(old)
ns=[o for o in s.objects if o.name.startswith('S332 | ')]
bs=[o for o in ns if 'wave cut bed' in o.name]
gs=[o for o in ns if 'Shore gravel' in o.name]
assert len(ns)==q['new_closed_meshes'] and len(s.objects)-len(ns)==q['prior_objects'] and len(bs)==15 and len(gs)==q['ground_gravel']
nsafe=0;extent=[]
for o in ns:
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
 assert all(102<v.co.x<114.28 and 187.53<v.co.y<197.31 and v.co.z<1.28 for v in o.data.vertices)
 if o in bs:
  assert min(v.co.z for v in o.data.vertices)<-.005
  for i in [2,5,8,11]:
   x,y,z=o.data.vertices[i*6].co
   p,*_=base.ray_cast(Vector((95,y,z)),Vector((1,0,0)),32)
   assert p is not None and .235<x-p.x<.405,(o.name,i,p,x,y,z)
   xx,yy,zz=o.data.vertices[i*6+5].co
   p,*_=base.ray_cast(Vector((95,yy,zz)),Vector((1,0,0)),32)
   assert p is not None
   extent.append(p.x-xx);nsafe+=1
assert max(extent)>2.1
bedbv=[bvh(o) for o in bs]
for o in gs:
 x,y,z=o.data.vertices[0].co
 above=[]
 for b in bedbv:
  p,*_=b.ray_cast(Vector((x,y,2)),Vector((0,0,-1)),5)
  if p is not None:above.append(p.z)
 assert above and max(above)>=z-.002,o.name
print('COLD_WAVE_SHELF',len(ns),nsafe,len(gs),max(extent))
